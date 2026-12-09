"""Per-frame animation for the litter-box demo. apply(t) poses everything (closed form); anchors(t) for the 2D layer."""
import bpy, math, json, os
from mathutils import Vector, Euler

HERE = os.path.dirname(os.path.abspath(__file__))
WT = json.load(open(os.path.join(HERE, 'words_t.json')))
DUR = WT['duration']
FPS = 24
O = bpy.data.objects
WJ = json.load(open(os.path.join(HERE, 'world.json')))
FX, FY = WJ['FX'], WJ['FY']

def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def ss(x):
    x = clamp(x)
    return x * x * (3 - 2 * x)


def ease(t, t0, t1):
    return ss((t - t0) / (t1 - t0)) if t1 > t0 else float(t >= t0)


def out_back(x, c=1.7):
    x = clamp(x)
    return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2


def lerp(a, b, u):
    return a + (b - a) * u


def vlerp(a, b, u):
    return tuple(lerp(a[i], b[i], u) for i in range(len(a)))




def pop(t, t0, t1=1e9, d=0.32):
    """uniform pop-in with overshoot at t0, quick shrink at t1"""
    if t < t0 or t > t1 + 0.18:
        return 0.0
    s = out_back((t - t0) / d)
    if t > t1:
        s *= 1 - ss((t - t1) / 0.18)
    return s



def place_cat(name, pos, yaw, mode='stand', ph=0.0, g=1.0, roll=0.0, pitch=0.0, head=(0, 0, 0), eyes=True,
              mush=False, vis=True, tail_curl=0.6, legs=None):
    """mode: stand | walk | run | lie | loaf | crawl | tuck | jump | stretch"""
    P = CAT[name]
    root = O[name]
    s = P['size']
    bz = P['body_z'] * g
    if not vis:
        for c in root.children_recursive:
            c.hide_render = True
        return
    for c in root.children_recursive:
        c.hide_render = False
    root.scale = (g, g, g)
    body_off = 0.0
    hips = [0.0, 0.0, 0.0, 0.0]
    hipx = [0.0, 0.0, 0.0, 0.0]
    bob = 0.0
    if mode == 'walk':
        a = 0.45
        sw = math.sin(ph)
        hips = [a * sw, -a * sw, -a * sw, a * sw]
        bob = 0.008 * s * abs(math.cos(ph))
    elif mode == 'run':
        a = 0.8
        sw = math.sin(ph)
        hips = [-a * sw, -a * sw * 0.8, a * sw, a * sw * 0.8]
        bob = 0.03 * s * abs(sw)
        pitch += 0.12 * math.cos(ph)
    elif mode in ('lie', 'tuck'):
        hips = [-1.3, -1.3, 1.35, 1.35] if mode == 'tuck' else ([-0.95, -0.6, 0.5, 0.8] if name == 'Mom' else [-0.5, -0.7, 0.45, 0.6])
        if mode == 'tuck':
            body_off = -0.035 * s
    elif mode == 'loaf':
        hips = [-1.4, -1.4, 1.45, 1.45]
        body_off = -0.07 * s
    elif mode == 'crawl':
        hips = [-0.9 + 0.5 * math.sin(ph), -0.9 - 0.5 * math.sin(ph), 1.0 - 0.4 * math.sin(ph), 1.0 + 0.4 * math.sin(ph)]
        hipx = [0.5, -0.5, 0.5, -0.5]
        body_off = -0.05 * s
    elif mode == 'jump':
        hips = [-0.9, -0.9, 0.9, 0.9]
    elif mode == 'stretch':  # front paws up (climbing)
        hips = [-1.2, -1.2, 0.2, 0.2]
    if legs:
        hips = legs
    # root transform
    if mode in ('lie',):
        r = Euler((roll if roll else math.radians(-86), 0, yaw), 'XYZ')
        centre = Vector((pos[0], pos[1], pos[2] + (0.078 if name == 'Mom' else 0.092) * s * g))
        rp = centre - r.to_matrix() @ Vector((0, 0, bz))
        root.location = rp
        root.rotation_euler = r
    else:
        root.location = (pos[0], pos[1], pos[2] + bob)
        root.rotation_euler = Euler((roll, 0, yaw), 'XYZ')
    bp = O[name + '_bodyp']
    bp.location = (0, 0, P['body_z'] + body_off)
    bp.rotation_euler = (0, -pitch, 0)
    for i, pv in enumerate(P['legs']):
        pv.rotation_euler = (hipx[i], hips[i], 0)
    nk = O[name + '_neck']
    nk.rotation_euler = head
    for o in P['eyes_open']:
        o.hide_render = not eyes
    for o in P['eyes_closed']:
        o.hide_render = eyes
    O[name + '_mush'].hide_render = not mush
    # tail (root-local coords)
    bx, by, bzt = P['tail_base']
    n = len(P['tail'])
    segl = (0.034 if name == 'Mom' else 0.03) * s
    ang = math.radians(200)
    x, z, y = bx, bzt, 0.0
    tt = bpy.context.scene.frame_current / 24.0
    for k, o in enumerate(P['tail']):
        ang += tail_curl * 0.35 * (1 if name == 'Mom' else 0.5)
        x += segl * math.cos(ang)
        z += segl * math.sin(ang) * 0.6
        y = 0.02 * s * math.sin(tt * 2 + k * 0.5) * k / n
        o.location = (x, y, z + body_off)



def path_interp(keys, t):
    """keys: [(t, x, y, z)], returns pos, velocity dir, moving"""
    if t <= keys[0][0]:
        return keys[0][1:], None, False
    for a, b in zip(keys, keys[1:]):
        if a[0] <= t <= b[0]:
            u = (t - a[0]) / (b[0] - a[0])
            p = vlerp(a[1:], b[1:], u)
            d = (b[1] - a[1], b[2] - a[2])
            mv = math.hypot(*d) > 1e-4
            return p, d if mv else None, mv
    return keys[-1][1:], None, False


def arc(p0, p1, u, h):
    p = list(vlerp(p0, p1, ss(u) * 0 + u))
    p[2] += h * 4 * u * (1 - u)
    return tuple(p)




CAT = {}
for n in ['Mom', 'K1']:
    kit = n != 'Mom'
    s = 0.32 if kit else 1.0
    bz = (0.15 if kit else 0.2) * s
    L = (0.2 if kit else 0.25) * s
    CAT[n] = dict(size=s, body_z=bz, legs=[O[f'{n}_hip{i}'] for i in range(4)],
                  tail=[O[f'{n}_tail{k}'] for k in range(10 if not kit else 5)],
                  tail_base=(-L * 0.95, 0, bz + 0.02 * s),
                  eyes_open=[O[f'{n}_eyeO{sy}'] for sy in (-1, 1)] + [O[f'{n}_pup{sy}'] for sy in (-1, 1)],
                  eyes_closed=[O[f'{n}_eyeC{sy}'] for sy in (-1, 1)])





# ------------------------------------------------------------------ beat times (voice starts at 0.5 s)
T = dict(two=2.46, crazy=4.03, why=5.59, picky=6.43, dirty=8.93, hold=11.81, sofa=14.78, rule=15.87, plus=19.0,
         onecat=20.67, twocats=22.77, three=23.8, where=24.52, never=27.16, food=28.83, eat=30.11, side=32.75,
         both=33.39, count=37.87, big=38.66, washer=40.18, bang=43.38, trust=46.02, quiet=47.62, diff=50.0,
         scoop=51.65, doit=53.21, happy=54.57, fewer=56.0, works=57.29, end=60.0)
json.dump(T, open(os.path.join(HERE, 'times.json'), 'w'))

# rest offsets of the rigs (rig origin -> visual centre)
def _off(rig, child):
    return Vector(O[child].matrix_world.translation) - Vector(O[rig].location)
PEE_OFF = _off('Rig_pee0', 'Pee0')

def put(rig, pos, s=1.0, rz=0.0, vis=True):
    o = O[rig]
    o.location = pos
    o.scale = (s, s, s)
    o.rotation_euler = (0, 0, rz)
    hide = (not vis) or s < 0.01
    for c in o.children_recursive:
        c.hide_render = hide

def path(keys, t):
    """keys [(t,x,y)] -> (x,y), yaw, moving, travelled distance"""
    dist = 0.0
    if t <= keys[0][0]:
        return keys[0][1:], None, False, 0.0
    for a, b in zip(keys, keys[1:]):
        seg = math.hypot(b[1] - a[1], b[2] - a[2])
        if t <= b[0]:
            u = (t - a[0]) / max(1e-6, b[0] - a[0])
            p = (lerp(a[1], b[1], u), lerp(a[2], b[2], u))
            yaw = math.atan2(b[2] - a[2], b[1] - a[1]) if seg > 1e-4 else None
            return p, yaw, seg > 1e-4, dist + seg * u
        dist += seg
    return keys[-1][1:], None, False, dist

def slide(keys, t):
    """eased piecewise moves: keys [(t0,t1,(x,y))] starting from keys[0] position"""
    p = keys[0][2]
    for t0, t1, q in keys[1:]:
        if t >= t1:
            p = q
        elif t > t0:
            u = ss((t - t0) / (t1 - t0))
            return (lerp(p[0], q[0], u), lerp(p[1], q[1], u))
    return p

# ------------------------------------------------------------------ props
A0, B0, C0 = (0.2, -0.3), (0.95, -0.3), (-0.55, -0.3)
A_FOOD = (FX + 0.62, FY - 0.03)
A_Q, B_Q = (1.2, -0.85), (-0.75, -1.05)
B_SIDE = (0.83, -0.3)
B_WASH = (-1.4, 0.37)
SOFA = (1.42, 0.3)
PEE = (1.12, 0.95)

def boxA(t):
    return slide([(0, 0, A0), (T['never'] - 0.1, T['never'] + 0.5, A_FOOD), (T['eat'] + 0.9, T['eat'] + 1.3, (0.75, 0.25)),
                  (T['eat'] + 1.3, T['side'] - 0.2, A0), (T['quiet'] + 0.2, T['quiet'] + 1.2, A_Q)], t)

def boxB(t):
    return slide([(0, 0, B0), (T['both'] - 0.2, T['both'] + 0.4, B_SIDE), (T['washer'] - 0.3, T['washer'] + 0.7, (-0.5, -0.1)),
                  (T['washer'] + 0.7, T['washer'] + 1.4, B_WASH), (T['quiet'] + 0.5, T['quiet'] + 1.6, B_Q)], t)

def props(t):
    put('Rig_BoxA', (*boxA(t), 0), pop(t, 0.0) if t < 1 else 1.0)
    put('Rig_BoxB', (*boxB(t), 0), pop(t, T['two'] - 0.1))
    put('Rig_BoxC', (*C0, 0), pop(t, T['three'] - 0.1, T['where'] + 0.6))
    dirtyA = (T['dirty'] - 0.3 <= t < T['rule'] + 0.2) or (T['diff'] + 0.6 <= t < T['scoop'] + 0.55)
    O['BoxAPoop'].scale = (1, 1, 1) if dirtyA else (0.001,) * 3
    for c in O['BoxAPoop'].children:
        c.hide_render = not dirtyA
    for c in O['BoxBPoop'].children:
        c.hide_render = True
    for c in O['BoxCPoop'].children:
        c.hide_render = True
    put('Rig_sofa', (*SOFA, 0))
    # pee puddle behind the sofa
    s = pop(t, T['sofa'] - 0.2, T['rule'] + 1.5, d=0.5)
    o = O['Rig_pee0']
    o.location = Vector((PEE[0], PEE[1], 0.004)) - Vector((PEE_OFF.x, PEE_OFF.y, PEE_OFF.z - 0.0)) + Vector((0, 0, PEE_OFF.z))
    o.location.z = 0.0
    for c in o.children_recursive:
        c.hide_render = s < 0.05
    # scoop
    t0 = T['scoop'] - 0.35
    if t0 <= t <= t0 + 1.6:
        u = (t - t0) / 1.6
        ax, ay = A_Q
        x = ax - 0.18 + 0.36 * ss(u)
        z = 0.32 - 0.22 * math.sin(math.pi * clamp(u * 1.2)) if u < 0.83 else 0.1 + 0.6 * (u - 0.83)
        put('Rig_scoop', (x, ay + 0.02, z), out_back(clamp(u * 5)) if u < 0.9 else 1 - (u - 0.9) * 10, rz=0.2)
    else:
        put('Rig_scoop', (0, 0, -5), 0.0)
    # washing machine: drum spin + shake before/at the bang
    ws = 0.0
    if T['washer'] + 1.4 <= t <= T['bang'] + 0.9:
        k = clamp((t - T['washer'] - 1.4) / 0.8)
        big = 1.0 if T['bang'] - 0.05 <= t <= T['bang'] + 0.5 else 0.0
        ws = (0.004 * k + 0.02 * big) * math.sin(t * 70)
    for o in O:
        if o.name.startswith('Washer') and o.parent is None:
            if 'wrest' not in o:
                o['wrest'] = list(o.location)
            r = o['wrest']
            o.location = (r[0] + ws, r[1], r[2] + abs(ws) * 0.5)
    O['WasherDrum'].rotation_euler = (0, t * (9 if t > T['washer'] + 1.0 else 1.5), 0)

# ------------------------------------------------------------------ cats
MOM_START = (-0.3, -0.95)
def walkpose(keys, t, speed=9.0, run=False):
    p, yaw, mv, d = path(keys, t)
    return p, yaw, mv, d * speed

def mom_state(t):
    st = dict(pos=(0, 0, 0), yaw=0.0, mode='stand', head=(0, 0, 0))
    def W(keys, end_yaw, run=False):
        p, yaw, mv, ph = walkpose(keys, t, 7.0 if run else 9.0)
        st['pos'] = (p[0], p[1], 0)
        st['yaw'] = yaw if (mv and yaw is not None) else end_yaw
        if mv:
            st['mode'] = 'run' if run else 'walk'
            st['ph'] = ph
        return st
    if t < T['picky'] - 0.4:
        W([(0, *MOM_START), (0.1, *MOM_START)], 0.35)
        st['head'] = (0, 0, 0.25 * ss((t - T['two'] + 0.2) / 0.4) - 0.25 * ss((t - T['crazy']) / 0.5))
        return st
    if t < T['dirty'] + 1.8:
        W([(T['picky'] - 0.4, *MOM_START), (T['picky'] + 1.4, -0.3, -0.33)], 0.0)
        if t > T['dirty'] - 0.2:
            st['head'] = (0, 0.45 * ease(t, T['dirty'] - 0.2, T['dirty'] + 0.3) * (1 - ease(t, T['dirty'] + 1.2, T['dirty'] + 1.6)), 0)
        return st
    if t < T['sofa'] - 0.4:
        W([(T['dirty'] + 1.8, -0.3, -0.33), (T['dirty'] + 2.2, -0.25, -0.05), (T['dirty'] + 3.4, 0.45, 0.55),
           (T['dirty'] + 4.4, 0.55, 0.92), (T['sofa'] - 0.4, 1.3, 0.95)], 0.0)
        return st
    if t < T['rule'] + 0.3:
        st.update(pos=(1.3, 0.95, 0), yaw=0.0, mode='tuck')
        return st
    if t < T['where'] + 0.3:
        W([(T['rule'] + 0.3, 1.3, 0.95), (T['rule'] + 1.2, 0.6, 0.85), (T['rule'] + 2.0, 0.45, 0.0), (T['rule'] + 3.0, 0.3, -1.0)], -math.pi / 2)
        return st
    if t < T['eat'] - 0.1:
        W([(T['where'] + 0.3, 0.3, -1.0), (T['where'] + 1.0, 0.05, -0.5), (T['where'] + 2.0, 0.05, 0.47)], math.pi / 2)
        if t > T['where'] + 2.0:
            st['head'] = (0, 0.5 * ease(t, T['where'] + 2.0, T['where'] + 2.4), 0)
        if t > T['never'] + 0.6:
            st['head'] = (0, 0.5 * (1 - ease(t, T['never'] + 0.6, T['never'] + 1.0)), -0.7 * ease(t, T['never'] + 0.6, T['never'] + 1.0))
        return st
    if t < T['side'] - 0.3:
        W([(T['eat'] - 0.1, 0.05, 0.47), (T['eat'] + 0.6, 0.05, 0.3)], math.pi / 2)
        st['head'] = (0, 0.5 * ease(t, T['eat'] + 1.4, T['eat'] + 1.8), 0)
        if t < T['eat'] + 0.6:
            st['mode'] = 'walk'; st['ph'] = -t * 9; st['yaw'] = math.pi / 2
        return st
    if t < T['washer'] + 0.2:
        W([(T['side'] - 0.3, 0.05, 0.3), (T['side'] + 0.4, -0.35, 0.0), (T['side'] + 1.2, -0.3, -0.85), (T['side'] + 2.0, 0.5, -0.85)], -math.pi / 2)
        return st
    jin, jout = T['washer'] + 1.6, T['bang'] + 0.05
    if t < jin:
        W([(T['washer'] + 0.2, 0.5, -0.85), (T['washer'] + 0.9, -0.5, -0.5), (jin - 0.25, -1.4, -0.1)], math.pi / 2)
        return st
    if t < jin + 0.35:
        u = (t - jin) / 0.35
        p = vlerp((-1.4, -0.1, 0), (-1.4, 0.37, 0.03), u)
        st.update(pos=(p[0], p[1], p[2] + 0.18 * 4 * u * (1 - u)), yaw=math.pi / 2, mode='jump')
        return st
    if t < jout:
        st.update(pos=(-1.4, 0.37, 0.03), yaw=-math.pi / 2 + 0.3 * ease(t, jin + 0.4, jin + 0.8), mode='tuck')
        return st
    if t < jout + 0.45:
        u = (t - jout) / 0.45
        p = vlerp((-1.4, 0.37, 0.03), (-0.9, -0.25, 0), u)
        st.update(pos=(p[0], p[1], p[2] + 0.3 * 4 * u * (1 - u)), yaw=-0.9, mode='jump', head=(0, 0, 0))
        st['eyes'] = True
        return st
    if t < T['doit'] - 0.3:
        W([(jout + 0.45, -0.9, -0.25), (jout + 1.5, 0.2, -0.9), (jout + 2.1, 0.75, -1.15)], math.pi / 2 + 0.4,
          run=t < jout + 2.1)
        if t > jout + 2.1:
            st['head'] = (0, 0, -0.5 * ease(t, jout + 2.2, jout + 2.6) * (1 - ease(t, T['quiet'] + 0.5, T['quiet'] + 1.0)))
        return st
    jin2 = T['happy'] - 0.6
    if t < jin2:
        W([(T['doit'] - 0.3, 0.75, -1.15), (jin2 - 0.1, 0.78, -0.88)], 0.0)
        return st
    if t < jin2 + 0.35:
        u = (t - jin2) / 0.35
        p = vlerp((0.78, -0.88, 0), (A_Q[0], A_Q[1], 0.03), u)
        st.update(pos=(p[0], p[1], p[2] + 0.16 * 4 * u * (1 - u)), yaw=0.0, mode='jump')
        return st
    st.update(pos=(A_Q[0], A_Q[1], 0.03), yaw=-ease(t, jin2 + 0.4, jin2 + 1.0) * math.pi / 2, mode='tuck',
              eyes=not (T['happy'] + 0.3 < t < T['happy'] + 1.6))
    return st

def grey_state(t):
    t0 = T['twocats'] - 0.6
    if t < t0 or t > T['where'] + 2.2:
        return dict(pos=(0, 0, -3), yaw=0, vis=False)
    if t < T['where'] + 0.6:
        p, yaw, mv, d = path([(t0, 2.4, -1.3), (t0 + 1.2, 0.9, -1.0)], t)
        st = dict(pos=(p[0], p[1], 0), yaw=yaw if mv else -math.pi / 2, mode='walk' if mv else 'stand', g=3.0)
        if mv: st['ph'] = d * 9 / 3
        return st
    p, yaw, mv, d = path([(T['where'] + 0.6, 0.9, -1.0), (T['where'] + 2.2, 2.6, -1.5)], t)
    return dict(pos=(p[0], p[1], 0), yaw=yaw, mode='walk', ph=d * 3, g=3.0)

# ------------------------------------------------------------------ camera (reference style: high, looking down)
def cam_keys():
    K = []
    def k(t, loc, tgt): K.append((t, loc, tgt))
    k(0.0, (0.25, -2.4, 1.45), (0.1, -0.55, 0.12))
    k(T['why'], (0.2, -2.25, 1.4), (0.05, -0.55, 0.12))
    k(T['picky'] + 0.6, (0.05, -1.35, 1.3), (0.0, -0.35, 0.05))
    k(T['dirty'] + 1.6, (0.05, -1.3, 1.25), (0.0, -0.35, 0.05))
    k(T['dirty'] + 3.4, (0.75, -0.9, 1.7), (0.85, 0.6, 0.05))
    k(T['sofa'] - 0.6, (1.05, 0.2, 1.9), (1.2, 0.92, 0.05))
    k(T['rule'] + 0.4, (1.05, 0.22, 1.85), (1.2, 0.92, 0.05))
    k(T['rule'] + 1.6, (0.4, -2.5, 1.7), (0.35, -0.6, 0.18))
    k(T['three'] - 0.5, (0.35, -2.6, 1.75), (0.3, -0.6, 0.18))
    k(T['three'] + 0.3, (0.25, -3.3, 2.2), (0.2, -0.6, 0.15))
    k(T['where'] + 0.2, (0.25, -3.3, 2.2), (0.2, -0.6, 0.15))
    k(T['where'] + 1.6, (0.35, -0.75, 1.55), (0.3, 0.65, 0.05))
    k(T['eat'] + 1.6, (0.35, -0.7, 1.5), (0.3, 0.55, 0.05))
    k(T['side'] + 0.6, (0.6, -2.3, 1.5), (0.52, -0.55, 0.15))
    k(T['washer'] - 0.1, (0.6, -2.35, 1.5), (0.52, -0.55, 0.15))
    k(T['washer'] + 1.4, (-0.75, -0.95, 1.45), (-1.25, 0.3, 0.25))
    k(T['bang'] + 0.3, (-0.7, -0.95, 1.45), (-1.2, 0.3, 0.25))
    k(T['bang'] + 1.8, (0.0, -2.2, 1.95), (-0.25, -0.35, 0.1))
    k(T['quiet'] - 0.1, (0.05, -2.3, 2.0), (-0.2, -0.4, 0.1))
    k(T['quiet'] + 1.2, (0.25, -3.5, 2.6), (0.22, -0.75, 0.1))
    k(T['diff'] + 0.6, (0.25, -3.5, 2.6), (0.22, -0.75, 0.1))
    k(T['scoop'] - 0.4, (1.2, -1.7, 1.15), (1.2, -0.82, 0.05))
    k(T['doit'], (1.2, -1.7, 1.15), (1.2, -0.82, 0.05))
    k(T['happy'], (1.05, -2.0, 1.4), (1.0, -0.85, 0.1))
    k(T['fewer'], (1.05, -2.05, 1.45), (1.0, -0.85, 0.1))
    k(T['works'] + 0.2, (0.3, -3.3, 2.9), (0.15, -0.3, 0.15))
    k(DUR + 1, (0.3, -3.45, 3.0), (0.15, -0.3, 0.15))
    out = []
    for t, loc, tgt in K:
        dx, dy, dz = loc[0] - tgt[0], loc[1] - tgt[1], loc[2] - tgt[2]
        h = math.hypot(dx, dy); r = math.sqrt(h * h + dz * dz)
        el, az = math.atan2(dz, h), math.atan2(dy, dx)
        emax = math.radians(72 if T['sofa'] - 1 <= t <= T['rule'] + 0.5 else 40)
        el = min(el, emax)
        out.append((t, (tgt[0] + r * math.cos(el) * math.cos(az), tgt[1] + r * math.cos(el) * math.sin(az), tgt[2] + r * math.sin(el)), tgt))
    return out
CAMK = cam_keys()

def cam_at(t):
    if t <= CAMK[0][0]:
        return CAMK[0][1], CAMK[0][2]
    for a, b in zip(CAMK, CAMK[1:]):
        if a[0] <= t <= b[0]:
            u = ss((t - a[0]) / (b[0] - a[0]))
            return vlerp(a[1], b[1], u), vlerp(a[2], b[2], u)
    return CAMK[-1][1], CAMK[-1][2]

def apply(t):
    sc = bpy.context.scene
    sc.frame_current = int(round(t * FPS)) + 1
    props(t)
    place_cat('Mom', **mom_state(t))
    place_cat('K1', **grey_state(t))
    loc, tgt = cam_at(t)
    O['Cam'].location = loc
    O['CamTarget'].location = tgt
    bpy.context.view_layer.update()

def anchors(t):
    m = mom_state(t)['pos']
    g = grey_state(t)['pos']
    a, b = boxA(t), boxB(t)
    return {'mom': (m[0], m[1], m[2] + 0.45), 'momc': (m[0], m[1], m[2] + 0.2), 'grey': (g[0], g[1], 0.5),
            'boxA': (a[0], a[1], 0.25), 'boxB': (b[0], b[1], 0.25), 'boxC': (C0[0], C0[1], 0.25),
            'boxAB': ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, 0.3), 'feed': (FX, FY, 0.15), 'pee': (PEE[0], PEE[1], 0.02),
            'sofa': (SOFA[0], SOFA[1], 0.75), 'washer': (-1.4, 0.93, 0.95), 'boxAin': (a[0], a[1], 0.1),
            'mid': (0.2, -0.5, 0.3)}
