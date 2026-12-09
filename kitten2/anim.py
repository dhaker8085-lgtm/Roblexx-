"""Per-frame animation for the kitten nesting-box video (same beats/timing as the reference).
apply(t) poses everything for time t (closed form). anchors(t) gives world points for the 2D overlay."""
import bpy, math, json, os, re
from mathutils import Vector, Euler, Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
WJ = json.load(open(os.path.join(HERE, 'world.json')))
WT = json.load(open(os.path.join(HERE, 'words_t.json')))
WORDS = WT['words']
DUR = WT['duration']
FPS = 24
O = bpy.data.objects
REST = WJ['rest']
globals().update({k: v for k, v in WJ.items() if k not in ('rest', 'pen')})
BED_Z = 0.03
TW = WJ['T']
X0, X1 = BXc - BW / 2 + T, BXc + BW / 2 - T
Y0, Y1 = BYc - BD / 2 + T, BYc + BD / 2 - T

# ------------------------------------------------------------------ word timing helpers
def _norm(s):
    return re.sub(r"[^a-z0-9']", '', s.lower().replace('’', "'"))


_TOK = [_norm(w['w']) for w in WORDS]


def tw(phrase, after=0.0, end=False):
    p = [_norm(x) for x in phrase.split()]
    for i in range(len(_TOK) - len(p) + 1):
        if _TOK[i:i + len(p)] == p and WORDS[i]['s'] >= after:
            return WORDS[i + len(p) - 1]['e'] if end else WORDS[i]['s']
    raise KeyError(phrase)


SENT = []
for w in WORDS:
    if not SENT or SENT[-1][0] != w['sent']:
        SENT.append((w['sent'], w['s']))
SS = [s for _, s in SENT]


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



def set_rig(name, scale=(1, 1, 1), off=(0, 0, 0), vis=True):
    o = O['Rig_' + name]
    loc, rot, sc = REST[o.name]
    o.location = (loc[0] + off[0], loc[1] + off[1], loc[2] + off[2])
    o.scale = scale
    hide = (not vis) or min(abs(scale[0]), abs(scale[1]), abs(scale[2])) < 0.01
    for c in o.children_recursive:
        c.hide_render = hide


def pop(t, t0, t1=1e9, d=0.32):
    """uniform pop-in with overshoot at t0, quick shrink at t1"""
    if t < t0 or t > t1 + 0.18:
        return 0.0
    s = out_back((t - t0) / d)
    if t > t1:
        s *= 1 - ss((t - t1) / 0.18)
    return s


def rise(t, t0, d=0.4):
    """z-scale grow from the base (walls building up)"""
    if t < t0:
        return 0.0
    return out_back((t - t0) / d, 1.4)


def drop(t, t0, h=0.7, d=0.45):
    """falls in from above with a small bounce: returns z offset"""
    if t < t0:
        return None
    u = clamp((t - t0) / d)
    z = h * (1 - u * u)
    if u >= 1:
        v = (t - t0 - d) / 0.25
        z = 0.03 * math.sin(math.pi * clamp(v)) if v < 1 else 0
    return z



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



def cam_at(t):
    if t <= CAMK[0][0]:
        return CAMK[0][1], CAMK[0][2]
    for a, b in zip(CAMK, CAMK[1:]):
        if a[0] <= t <= b[0]:
            u = ss((t - a[0]) / (b[0] - a[0]))
            u = 0.5 * u + 0.5 * ss(u)
            return vlerp(a[1], b[1], u), vlerp(a[2], b[2], u)
    return CAMK[-1][1], CAMK[-1][2]



CAT = {}
for n in ['Mom', 'K0', 'K1', 'K2', 'K3', 'K4']:
    kit = n != 'Mom'
    s = 0.32 if kit else 1.0
    bz = (0.15 if kit else 0.2) * s
    L = (0.2 if kit else 0.25) * s
    CAT[n] = dict(size=s, body_z=bz, legs=[O[f'{n}_hip{i}'] for i in range(4)],
                  tail=[O[f'{n}_tail{k}'] for k in range(10 if not kit else 5)],
                  tail_base=(-L * 0.95, 0, bz + 0.02 * s),
                  eyes_open=[O[f'{n}_eyeO{sy}'] for sy in (-1, 1)] + [O[f'{n}_pup{sy}'] for sy in (-1, 1)],
                  eyes_closed=[O[f'{n}_eyeC{sy}'] for sy in (-1, 1)])




def pop(t, t0, t1=1e9, d=0.32):
    if t < t0 or t > t1 + 0.18:
        return 0.0
    s = out_back((t - t0) / d)
    if t > t1:
        s *= 1 - ss((t - t1) / 0.18)
    return s


def rise(t, t0, d=0.4):
    return 0.0 if t < t0 else out_back((t - t0) / d, 1.4)


def drop(t, t0, h=0.6, d=0.4):
    if t < t0:
        return None
    u = clamp((t - t0) / d)
    if u >= 1:
        return 0.012 * math.sin(clamp((t - t0 - d) / 0.2) * math.pi) * 0
    return h * (1 - u * u)


def arc(p0, p1, u, h):
    u = clamp(u)
    p = list(vlerp(p0, p1, u))
    p[2] += h * 4 * u * (1 - u)
    return tuple(p)


def seg(t, keys):
    """piecewise: keys [(t0, value-or-fn)], returns the last whose t0 <= t"""
    v = keys[0][1]
    for k, val in keys:
        if t >= k:
            v = val
    return v


# ------------------------------------------------------------------ key times (aligned to the reference timeline)
T = dict(card=1.5, day1=4.8, crawl=6.1, tumble=7.8, floor=9.2, shiver=10.6, warmth=12.8, build=15.5, wooden=16.3, walls=17.2,
         climb=18.0, step=19.4, nbox=21.1, huddle=22.5, week1=26.0, ninety=27.8, lamp=29.2, high=30.6, corner=31.5, closer=34.2,
         farther=35.0, overheat=36.1, lamplbl=37.4, hard=39.2, blanket=41.3, under=42.6, findout=43.8, suff=44.8, fabric=46.4,
         tight=48.3, washed=49.2, bedlbl=50.1, drinks=52.4, bowl=55.3, fall=57.1, outside=58.8, eating=61.0, smallest=63.6,
         pushed=64.6, weigh=65.4, gain=67.9, nurse=69.6, double=71.1, scalelbl=73.4, peeing=74.9, weeks3=75.9, licks=78.8,
         every=80.6, lies=82.7, trapped=84.7, wood=86.7, rail=88.5, inches=90.5, leans=92.3, gap=93.7, safe=94.9, sitting=96.4,
         guard=98.0, day10=99.1, eyes=100.5, week3=102.5, walking=103.9, climbing=104.5, pen=105.9, setup=107.5, penlbl=109.6,
         pee=110.8, bed=112.6, insidepen=113.6, litter=115.3, away=116.6, learn=118.0, sleeping=119.4, bathroom=120.3,
         litterlbl=121.6, week4=123.4, milk=124.7, hiss=126.3, bite=127.5, food=129.3, kfood=131.7, mashed=132.6, dish=133.6,
         mushlbl=134.7, between=136.0, room=140.4, scare=142.9, toys=145.5, hold=147.0, hear=147.8, people=149.8, vet=151.5,
         shots=152.9, week8=154.3, eat=155.3, uselitter=156.3, play=157.4, themselves=159.0, never=161.0, raising=163.8,
         end=167.4)
json.dump(T, open(os.path.join(HERE, 'times.json'), 'w'), indent=0)

MOM_C = (0.22, 0.70)          # nursing position (centre of lying body)
MOM_WALL = (0.32, Y1 - 0.135)  # lying with her back to the back wall
MOM_RAIL = (0.32, Y1 - RO - 0.0125 - 0.105)
KZ_CARD = 0.012


def floor_z(t, x=None, y=None):
    """surface height of the bed in the box"""
    if t < T['build'] + 0.4:
        return KZ_CARD
    if t < T['fabric'] + 0.5:
        return BED_Z
    return BED_TOP


def mom_pos(t):
    if t < T['lies'] - 0.5:
        return MOM_C
    if t < T['leans']:
        return MOM_WALL
    return MOM_RAIL


def spots(t, n=5):
    cx, cy = mom_pos(t)
    z = floor_z(t)
    g = growth(t)
    sp = 0.075 * min(g, 1.5)
    return [(cx - 0.15 * min(g, 1.4) + k * sp, cy - 0.12 - 0.015 * (g - 1) + 0.012 * math.sin(k * 2.1), z) for k in range(n)]


def growth(t):
    return 1.0 + 0.15 * ease(t, T['day10'], T['day10'] + 2) + 0.2 * ease(t, T['week3'] - 0.6, T['week3'] + 0.4) + \
        0.2 * ease(t, T['week4'] - 0.6, T['week4'] + 0.4) + 0.25 * ease(t, T['food'], T['mushlbl']) + \
        0.15 * ease(t, T['week8'] - 0.6, T['week8'] + 0.4)


# ------------------------------------------------------------------ props
def props(t):
    # cardboard box: sheet under mom from the start, walls fold up, gone in a poof when you build
    gone = T['build'] - 0.05
    sb = 1.0 if t < gone else 0.0
    set_rig('cardbase', (sb, sb, sb))
    for i, n in enumerate('BLRF'):
        r = rise(t, T['card'] - 0.1 + 0.12 * i) * (t < gone)
        set_rig('card' + n, (1, 1, r))
    # wooden box: base pops, walls rise one by one
    sb = pop(t, T['build'] + 0.25)
    set_rig('base', (sb, sb, max(sb, 0.0)))
    for i, n in enumerate(('wallB', 'wallL', 'wallR', 'wallF')):
        set_rig(n, (1, 1, rise(t, T['wooden'] + 0.25 * i)))
    # bedding
    z = drop(t, T['blanket'] - 0.1, 0.4)
    bl = 1.0 if (z is not None and t < T['fabric']) else 0.0
    set_rig('blanket', (bl, bl, bl), (0, 0, z or 0))
    z = drop(t, T['fabric'] + 0.1, 0.4)
    set_rig('bedding', (1, 1, 1) if z is not None else (0, 0, 0), (0, 0, z or 0))
    # heat lamp drops in from above, glow pops on the corner
    z = drop(t, T['lamp'], 1.2, 0.5)
    set_rig('lamp', (1, 1, 1) if z is not None else (0, 0, 0), (0, 0, z or 0))
    g = pop(t, T['corner'] - 0.2)
    set_rig('glow', (g, g, 1))
    tp = pop(t, T['high'] - 0.1, T['corner'] + 0.2)
    set_rig('tape', (tp, tp, tp))
    # water bowl inside -> food & water outside
    s = pop(t, T['drinks'] - 0.4, T['outside'])
    set_rig('bowlin', (s, s, s))
    z = drop(t, T['outside'] + 0.1)
    set_rig('feed', (1, 1, 1) if z is not None else (0, 0, 0), (0, 0, z or 0))
    # rail
    r = pop(t, T['rail'] + 0.1)
    set_rig('rail', (r, r, r))
    # playpen panels rise one after the other
    for i, n in enumerate(WJ['pen']):
        r = rise(t, T['setup'] - 0.3 + i * 0.1)
        O[n].scale = (1, 1, r)
        for c in O[n].children_recursive:
            c.hide_render = r < 0.01
    # pee puddles
    for i, t0 in enumerate((T['pee'] + 0.7, T['bed'] + 0.2)):
        p = pop(t, t0, T['learn'] - 0.2)
        set_rig(f'pee{i}', (p, p, 1))
    # litter box, food bag, jug, mush dish, toys
    z = drop(t, T['litter'])
    set_rig('litter', (1, 1, 1) if z is not None else (0, 0, 0), (0, 0, z or 0))
    b = pop(t, T['food'] + 1.2)
    set_rig('bag', (b, b, b) if t < T['mushlbl'] + 0.4 else (0, 0, 0))
    j = pop(t, T['mashed'] - 0.5, T['mushlbl'] - 0.3)
    o = O['Rig_jug']
    set_rig('jug', (j, j, j))
    o.rotation_euler = (0, math.radians(100) * ease(t, T['mashed'] - 0.2, T['mashed'] + 0.3) * (1 - ease(t, T['dish'] + 0.3, T['dish'] + 0.6)), 0)
    m = pop(t, T['kfood'] - 0.2)
    set_rig('mush', (m, m, m))
    O['MushMilk'].hide_render = not (T['mashed'] < t < T['mushlbl'])
    ty = pop(t, T['toys'] + 0.5)
    set_rig('toys', (ty, ty, ty))
    # washing machine drum
    sp = 9.0 if T['hear'] < t < T['people'] + 0.4 else 0.0
    O['WasherDrum'].rotation_euler = (0, t * sp, 0)
    # people
    pa = T['hold'] - 0.3 < t < T['hear'] + 0.3
    pb = T['people'] - 0.2 < t < T['vet'] - 0.1
    pr = O['Rig_PersonA']
    pr.location = (-0.92, -0.45, 0)
    pr.rotation_euler = (0, 0, 0)
    for c in pr.children_recursive:
        c.hide_render = not pa
    pr = O['Rig_PersonB']
    pr.location = (1.98, -0.42, 0)
    pr.rotation_euler = (0, 0, math.pi + 0.25)
    for c in pr.children_recursive:
        c.hide_render = not pb
    # cold halo under the fallen kitten
    sc = pop(t, T['floor'] + 0.2, T['build'] - 0.2)
    p = kitten_state(0, t)['pos']
    o = O['Rig_cold']
    o.location = (p[0], p[1], 0.002)
    o.scale = (sc, sc, 1)
    for c in o.children_recursive:
        c.hide_render = sc < 0.01
    # blanket lump (hidden kitten)
    lu = 1.0 if T['under'] + 0.9 < t < T['fabric'] else 0.0
    lp = kitten_lump(t)
    o = O['Rig_lump']
    o.location = lp
    o.scale = (lu, lu, lu)
    for c in o.children_recursive:
        c.hide_render = lu < 0.01


BL_C = (BXc + 0.2, BYc - 0.14)   # blanket centre (front right)


def kitten_lump(t):
    u = ease(t, T['under'] + 0.9, T['findout'] + 0.3)
    x = lerp(BL_C[0] - 0.12, BL_C[0] + 0.02, u) + 0.02 * math.sin(t * 3)
    y = lerp(BL_C[1] + 0.06, BL_C[1] - 0.02, u) + 0.015 * math.sin(t * 2.3)
    return (x, y, BED_Z + 0.014)


# ------------------------------------------------------------------ mom
def mom_state(t):
    z = floor_z(t)
    lie = lambda p, **kw: dict(dict(pos=(p[0], p[1], z), yaw=0.0, mode='lie'), **kw)
    stand = lambda p, yaw=0.0, **kw: dict(dict(pos=(p[0], p[1], z), yaw=yaw, mode='stand'), **kw)
    OUT1 = (0.05, 0.1, 0.0)
    OUT2 = (1.12, 0.22, 0.0)
    # --- intro, build, step over
    if t < T['walls'] + 0.6:
        h = (0, 0, 0)
        if T['floor'] < t < T['build']:  # looks toward the cries
            h = (0, 0.25 * ease(t, T['floor'], T['floor'] + 0.6), -0.4 * ease(t, T['floor'], T['floor'] + 0.6))
        return lie(MOM_C, head=h)
    if t < T['climb'] + 0.1:
        return stand(MOM_C, yaw=-0.6, head=(0, 0.2, 0))
    if t < T['climb'] + 0.8:
        u = (t - T['climb'] - 0.1) / 0.7
        return dict(pos=arc((MOM_C[0], MOM_C[1], z), OUT1, u, 0.42), yaw=-1.3, mode='jump')
    if t < T['step'] - 0.1:
        return dict(pos=OUT1, yaw=1.2, mode='stand', head=(0, -0.1, 0.0))
    if t < T['step'] + 0.6:
        u = (t - T['step'] + 0.1) / 0.7
        return dict(pos=arc(OUT1, (MOM_C[0] + 0.05, MOM_C[1] - 0.05, z), u, 0.42), yaw=1.0, mode='jump')
    if t < T['nbox'] + 0.9:
        if t < T['step'] + 1.2:
            return stand((MOM_C[0] + 0.05, MOM_C[1] - 0.05), yaw=0.3)
        return lie(MOM_C)
    # --- out of the box while the kittens pile up (week 1)
    if t < T['huddle'] + 0.2:
        u = (t - T['nbox'] - 0.9) / (T['huddle'] + 0.2 - T['nbox'] - 0.9)
        return dict(pos=arc((MOM_C[0], MOM_C[1], z), OUT2, u, 0.45), yaw=-0.3, mode='jump')
    if t < T['overheat'] - 0.6:
        return dict(pos=OUT2, yaw=math.pi / 2, mode='lie')
    if t < T['overheat']:
        u = (t - T['overheat'] + 0.6) / 0.6
        return dict(pos=arc(OUT2, (BXc + 0.3, BYc + 0.05, z), u, 0.45), yaw=math.pi, mode='jump')
    if t < T['hard'] - 0.4:
        return dict(pos=(BXc + 0.3, BYc + 0.05, z), yaw=math.pi, mode='loaf', head=(0, -0.1, 0.25 * math.sin(t * 0.8)))
    if t < T['lies'] - 1.6:
        h = (0, 0, 0)
        if T['drinks'] - 0.1 < t < T['bowl'] - 0.3:  # drinking from the bowl inside
            k = ease(t, T['drinks'] - 0.1, T['drinks'] + 0.3) * (1 - ease(t, T['bowl'] - 0.8, T['bowl'] - 0.3))
            h = (0, 0.15 * k, (0.75 + 0.06 * math.sin(t * 14)) * k)
        if T['licks'] - 0.2 < t < T['every']:
            k = ease(t, T['licks'] - 0.2, T['licks'] + 0.2) * (1 - ease(t, T['every'] - 0.4, T['every']))
            h = (0, 0.35 * k, (0.9 + 0.12 * math.sin(t * 12)) * k)
        return lie(MOM_C, head=h)
    # --- lies against the wall (kitten trapped), then the rail
    if t < T['lies'] - 0.5:
        if t < T['lies'] - 1.1:
            return stand(MOM_C, yaw=0.0)
        p, d, mv = path_interp([(T['lies'] - 1.1, MOM_C[0], MOM_C[1], z), (T['lies'] - 0.5, MOM_WALL[0], MOM_WALL[1] - 0.04, z)], t)
        return dict(pos=p, yaw=0.3, mode='walk', ph=t * 9)
    if t < T['rail'] - 0.2:
        return lie(MOM_WALL)
    if t < T['leans'] + 0.1:
        A = (MOM_WALL[0], MOM_WALL[1] - 0.04)
        B = (BXc + 0.05, BYc - 0.12)
        if t < T['rail'] + 0.4:
            return stand(A)
        if t < T['inches'] - 0.2:
            p, d, mv = path_interp([(T['rail'] + 0.4, *A, z), (T['inches'] - 0.2, *B, z)], t)
            return dict(pos=p, yaw=math.atan2(B[1] - A[1], B[0] - A[0]), mode='walk', ph=t * 9)
        if t < T['leans'] - 0.6:
            return stand(B, yaw=-0.2, head=(0, 0.1, 0.4))
        p, d, mv = path_interp([(T['leans'] - 0.6, *B, z), (T['leans'] + 0.1, MOM_RAIL[0], MOM_RAIL[1] - 0.04, z)], t)
        return dict(pos=p, yaw=1.0, mode='walk', ph=t * 9)
    h = (0, 0, 0)
    if T['hiss'] - 0.1 < t < T['food'] - 0.3:
        k = ease(t, T['hiss'] - 0.1, T['hiss'] + 0.25) * (1 - ease(t, T['food'] - 0.8, T['food'] - 0.3))
        h = (0, 0.5 * k, 0.9 * k)
    return lie(MOM_RAIL, head=h)


# ------------------------------------------------------------------ kittens
def kitten_state(i, t):
    g = growth(t) * (0.86 if i == 4 else 1.0)
    eyes = t > T['eyes'] + 0.1 * i
    base = dict(g=g, eyes=eyes)
    z = floor_z(t)
    SP = spots(t)
    order = [0, 1, 2, 3, 4]
    if T['pushed'] - 0.1 < t < T['nurse'] + 0.4:
        order = [0, 1, 2, 3, None]
    if t >= T['nurse'] + 0.4:
        order = [0, 1, 4, 3, 2]
    nurse_i = order.index(i) if i in order else None

    def nursing(extra=0.0):
        sp = SP[nurse_i if nurse_i is not None else i]
        return dict(base, pos=sp, yaw=math.pi / 2, mode='tuck', head=(0, -0.15 + 0.1 * math.sin(t * 4 + i + extra), 0))

    # ---------- intro: kittens drop in one by one
    t_in = 0.35 + 0.16 * i
    if t < t_in:
        return dict(base, vis=False, pos=(0, 0, 0), yaw=0, mode='tuck')
    if t < t_in + 0.35:
        sp = SP[i]
        u = (t - t_in) / 0.35
        return dict(base, pos=(sp[0], sp[1], sp[2] + 0.55 * (1 - u * u)), yaw=math.pi / 2, mode='tuck')
    # ---------- day one: K0 crawls away and tumbles out of the cardboard box onto the cold floor
    if i == 0 and T['crawl'] - 0.1 < t < T['build']:
        sp = SP[0]
        wall = (sp[0] + 0.03, BYc - CD / 2 + 0.035, KZ_CARD)
        top = (sp[0] + 0.03, BYc - CD / 2, CH + 0.02)
        fl = (sp[0] + 0.05, BYc - CD / 2 - 0.13, 0.0)
        if t < T['tumble'] - 0.3:
            p, d, mv = path_interp([(T['crawl'] - 0.1, *sp), (T['tumble'] - 0.3, *wall)], t)
            return dict(base, pos=p, yaw=-math.pi / 2, mode='crawl', ph=t * 8, head=(0, -0.1, 0.2 * math.sin(t * 3)))
        if t < T['tumble'] + 0.25:
            u = ease(t, T['tumble'] - 0.3, T['tumble'] + 0.25)
            return dict(base, pos=vlerp(wall, top, u), yaw=-math.pi / 2, mode='stretch', pitch=0.9 * u)
        if t < T['floor']:
            u = clamp((t - T['tumble'] - 0.25) / (T['floor'] - T['tumble'] - 0.25))
            p = arc(top, fl, u, 0.04)
            return dict(base, pos=(p[0], p[1], max(0.0, p[2] - 0.0)), yaw=-math.pi / 2, mode='tuck', roll=u * 2 * math.pi)
        sh = 0.008 * math.sin(t * 55)
        cry = 0.3 * abs(math.sin((t - T['floor']) * 3)) if t > T['floor'] + 0.4 else 0
        return dict(base, pos=(fl[0] + sh, fl[1], 0.0), yaw=-math.pi / 2 + 0.5, mode='crawl', ph=t * 1.5, head=(0, -0.2 - cry, 0.1 * math.sin(t * 2)))
    # ---------- build: kittens nurse while box is built; mom away -> pile up and cry
    if t < T['huddle'] + 0.2:
        return nursing()
    if t < T['closer'] - 0.2:
        cx, cy = BXc, BYc - 0.02
        a = i * math.tau / 4.3
        r = 0.0 if i == 2 else 0.065
        p = (cx + r * math.cos(a), cy + r * math.sin(a), z + (0.035 if i == 2 else 0.0))
        u = ease(t, T['huddle'] + 0.2, T['huddle'] + 1.2)
        sp = SP[i]
        p = vlerp(sp, p, u)
        cry = 0.35 * abs(math.sin(t * 3 + i)) if t > T['huddle'] + 1.6 else 0
        return dict(base, pos=p, yaw=a + math.pi, mode='tuck', head=(0, -0.2 - cry, 0.2 * math.sin(t + i)))
    # ---------- heat lamp: some move closer, some farther away
    if t < T['hard'] - 0.3:
        cx, cy = BXc, BYc - 0.02
        a = i * math.tau / 4.3
        r = 0.0 if i == 2 else 0.065
        p0 = (cx + r * math.cos(a), cy + r * math.sin(a), z)
        dst = [(LX + 0.12, LY - 0.08), (LX + 0.04, LY - 0.17), (LX + 0.18, LY - 0.2), (BXc + 0.15, BYc - 0.17), (BXc + 0.28, BYc - 0.2)][i]
        t0 = T['closer'] - 0.2 if i < 3 else T['farther'] - 0.2
        p, d, mv = path_interp([(t0, *p0), (t0 + 1.2, dst[0], dst[1], z)], t)
        yaw = math.atan2(dst[1] - p0[1], dst[0] - p0[0])
        return dict(base, pos=p, yaw=yaw, mode='crawl' if mv else 'tuck', ph=t * 8, head=(0, -0.1, 0))
    if t < T['hard'] + 0.6:
        dst = [(LX + 0.12, LY - 0.08), (LX + 0.04, LY - 0.17), (LX + 0.18, LY - 0.2), (BXc + 0.15, BYc - 0.17), (BXc + 0.28, BYc - 0.2)][i]
        p, d, mv = path_interp([(T['hard'] - 0.3, dst[0], dst[1], z), (T['hard'] + 0.6, *SP[i])], t)
        return dict(base, pos=p, yaw=math.atan2(SP[i][1] - dst[1], SP[i][0] - dst[0]), mode='crawl', ph=t * 8)
    # ---------- blanket: K3 crawls underneath (hidden; the lump moves)
    if i == 3 and T['under'] - 0.1 < t < T['fabric']:
        edge = (BL_C[0] - 0.2, BL_C[1] + 0.06, z)
        if t < T['under'] + 0.9:
            p, d, mv = path_interp([(T['under'] - 0.1, *SP[3]), (T['under'] + 0.9, *edge)], t)
            return dict(base, pos=p, yaw=math.atan2(edge[1] - SP[3][1], edge[0] - SP[3][0]), mode='crawl', ph=t * 8)
        return dict(base, vis=False, pos=edge, yaw=0, mode='tuck')
    # ---------- water bowl: K2 climbs in
    if i == 2 and T['fall'] - 0.5 < t < T['outside']:
        bx, by = BXc + 0.3, BYc + 0.14
        rim = (bx - 0.1, by - 0.08, z + 0.06)
        if t < T['fall'] + 0.3:
            p, d, mv = path_interp([(T['fall'] - 0.5, *SP[nurse_i]), (T['fall'] + 0.3, *rim)], t)
            return dict(base, pos=p, yaw=math.atan2(by - SP[nurse_i][1], bx - SP[nurse_i][0]), mode='stretch', pitch=0.5)
        u = ease(t, T['fall'] + 0.3, T['fall'] + 0.7)
        p = arc(rim, (bx, by, z + 0.022), u, 0.04)
        return dict(base, pos=p, yaw=0.8, mode='crawl', ph=t * 20, head=(0, -0.4, 0.2 * math.sin(t * 9)))
    # ---------- smallest one gets pushed out, then put on to nurse first
    if i == 4 and T['pushed'] - 0.1 < t < T['nurse'] + 0.4:
        out = (SP[4][0] + 0.12, SP[4][1] - 0.12, z)
        if t < T['nurse'] - 0.3:
            p, d, mv = path_interp([(T['pushed'] - 0.1, *SP[4]), (T['pushed'] + 0.4, *out)], t)
            return dict(base, pos=p, yaw=math.pi / 2 + 0.6, mode='tuck', head=(0, -0.25 - 0.2 * abs(math.sin(t * 3)), 0))
        p = arc(out, SP[2], ease(t, T['nurse'] - 0.3, T['nurse'] + 0.4), 0.12)
        return dict(base, pos=p, yaw=math.pi / 2, mode='tuck')
    # ---------- mom goes to the wall; K1 squeezed behind her
    if T['every'] + 0.6 < t < T['leans'] + 1.0:
        if i == 1:
            dst = (MOM_WALL[0] - 0.05, Y1 - 0.03, z)
            if t < T['lies'] - 0.6:
                p, d, mv = path_interp([(T['every'] + 0.6, *spots(T['every'])[1]), (T['lies'] - 0.6, *dst)], t)
                return dict(base, pos=p, yaw=1.2, mode='crawl', ph=t * 8)
            if t < T['rail'] + 0.5:
                return dict(base, pos=dst, yaw=0.0, mode='tuck', head=(0, -0.3 - 0.25 * abs(math.sin(t * 3)), 0.3))
            safe = (MOM_RAIL[0] - 0.04, Y1 - 0.025, z)
            p, d, mv = path_interp([(T['rail'] + 0.5, *dst), (T['inches'], *safe)], t)
            return dict(base, pos=p, yaw=0.0, mode='crawl' if mv else 'tuck', ph=t * 8)
        if T['rail'] - 0.2 < t < T['leans'] + 0.6:  # huddle at the front while mom moves
            sp = (BXc - 0.25 + 0.08 * i, BYc - 0.2, z)
            return dict(base, pos=sp, yaw=math.pi / 2 + 0.3 * math.sin(i), mode='tuck', head=(0, -0.15 + 0.1 * math.sin(t * 4 + i), 0))
        if i != 1:
            return nursing()
    if i == 1 and T['leans'] + 1.0 <= t < T['guard'] + 0.6:
        return dict(base, pos=(MOM_RAIL[0] - 0.04, Y1 - 0.025, z), yaw=0.0, mode='tuck', head=(0, -0.1, 0.2 * math.sin(t)))
    if t < T['day10'] - 0.3:
        return nursing()
    # ---------- day 10: eyes open (K3 faces the camera)
    if T['day10'] - 0.3 < t < T['week3'] - 0.2:
        if i == 3:
            return dict(base, pos=(BXc + 0.06, BYc - 0.2, z), yaw=-math.pi / 2 - 0.25, mode='tuck',
                        head=(0, -0.25 + 0.05 * math.sin(t * 2), 0.15 * math.sin(t * 1.3)))
        return nursing()
    # ---------- week 3: wobbly walking, K0 climbs over the front wall
    if T['week3'] - 0.2 <= t < T['pen'] + 0.2:
        wob = 0.15 * math.sin(t * 6 + i * 1.7)
        walk = [((BXc - 0.25, BYc - 0.1), (BXc - 0.05, BYc - 0.18)), ((BXc + 0.25, BYc - 0.05), (BXc + 0.05, BYc - 0.02)),
                ((BXc - 0.1, BYc + 0.05), (BXc + 0.15, BYc + 0.0)), ((BXc + 0.3, BYc - 0.15), (BXc + 0.2, BYc - 0.2)),
                ((BXc, BYc - 0.12), (BXc - 0.2, BYc - 0.05))][i]
        if i == 0 and t > T['climbing'] - 0.3:
            wall = (BXc + 0.02, Y0 + 0.03, z)
            top = (BXc + 0.02, Y0 - 0.0, BH + 0.03)
            fl = (BXc + 0.04, Y0 - 0.16, 0.0)
            if t < T['climbing'] + 0.4:
                p, d, mv = path_interp([(T['climbing'] - 0.3, *walk[1], z), (T['climbing'] + 0.4, *wall)], t)
                return dict(base, pos=p, yaw=-math.pi / 2, mode='walk', ph=t * 9)
            if t < T['climbing'] + 0.9:
                u = ease(t, T['climbing'] + 0.4, T['climbing'] + 0.9)
                return dict(base, pos=vlerp(wall, top, u), yaw=-math.pi / 2, mode='stretch', pitch=1.0 * u)
            u = ease(t, T['climbing'] + 0.9, T['climbing'] + 1.3)
            return dict(base, pos=arc(top, fl, u, 0.03), yaw=-math.pi / 2, mode='jump' if u < 1 else 'stand', pitch=-0.4 * (1 - u))
        u = 0.5 + 0.5 * math.sin((t - T['week3']) * 0.7 + i)
        p = vlerp((*walk[0], z), (*walk[1], z), u)
        yaw = math.atan2(walk[1][1] - walk[0][1], walk[1][0] - walk[0][0]) + (0 if math.cos((t - T['week3']) * 0.7 + i) > 0 else math.pi)
        return dict(base, pos=p, yaw=yaw, mode='walk', ph=t * 7, roll=wob)
    # ---------- playpen: kittens explore, pee, litter box
    if T['pen'] + 0.2 <= t < T['week4'] - 0.3:
        trips = {
            0: [(T['pen'] + 0.2, BXc + 0.04, Y0 - 0.16, 0.0), (T['setup'] + 1.2, 0.55, -0.35, 0.0), (T['pee'] + 0.3, 0.88, -0.25, 0.0),
                (T['learn'], 0.88, -0.25, 0.0), (T['learn'] + 1.5, 0.95, -0.6, 0.0), (T['week4'], 0.6, -0.5, 0.0)],
            2: [(T['pen'] + 0.2, BXc - 0.3, BYc - 0.1, z), (T['setup'] - 0.4, -0.05, 0.05, 0.0), (T['penlbl'], -0.15, -0.3, 0.0),
                (T['bathroom'] - 1.2, 1.0, -0.4, 0.0), (T['bathroom'] - 0.2, LBX, LBY, 0.06), (T['week4'], LBX, LBY, 0.06)],
            3: [(T['pen'] + 0.2, BXc + 0.25, BYc - 0.1, z), (T['bed'] - 0.2, BXc + 0.35, BYc - 0.15, z), (T['learn'], BXc + 0.35, BYc - 0.15, z)],
        }
        if i in trips:
            p, d, mv = path_interp(trips[i], t)
            yaw = math.atan2(d[1], d[0]) if d else (-math.pi / 2 if i != 2 else math.pi / 2)
            if i == 2 and t > T['bathroom'] - 0.2:
                return dict(base, pos=p, yaw=-2.4, mode='loaf', head=(0, -0.1, 0))
            if not mv and i == 3 and t > T['learn']:
                return dict(base, pos=p, yaw=math.pi / 2, mode='tuck', eyes=False)
            return dict(base, pos=p, yaw=yaw, mode='walk' if mv else 'stand', ph=t * 8)
        # K1, K4 sleep in the bed (box)
        return dict(nursing(), eyes=t < T['sleeping'] - 0.3)
    # ---------- week 4: nursing, bigger kittens
    if T['week4'] - 0.3 <= t < T['dish'] + 0.9:
        return nursing()
    # ---------- kitten mush and the rest: around the dish, then playing
    ring = lambda k, r=0.2: (MX + (r + 0.04 * (g - 1)) * math.cos(k * math.tau / 5 + 0.4), MY + (r + 0.04 * (g - 1)) * math.sin(k * math.tau / 5 + 0.4), 0.0)
    if t < T['room']:
        p = ring(i)
        return dict(base, pos=p, yaw=math.atan2(MY - p[1], MX - p[0]), mode='stand', head=(0, 0.5 + 0.08 * math.sin(t * 8 + i), 0))
    # roaming in the pen
    if t < T['week8'] - 0.3:
        if i == 2 and T['hold'] - 0.3 < t < T['hear'] + 0.3:
            pa = (-0.92 + 0.4, -0.45, 0.6)
            return dict(base, pos=pa, yaw=0.3, mode='lie', legs=[0.3, 0.3, -0.3, -0.3], head=(0, 0, 0.3))
        if i == 1 and T['hear'] - 0.4 < t < T['people'] + 0.6:
            return dict(base, pos=(-0.22, 0.25, 0.0), yaw=math.pi - 0.2, mode='loaf', head=(0, 0.0, 0.15 * math.sin(t * 2)))
        if i == 3 and T['people'] - 0.6 < t < T['vet']:
            p, d, mv = path_interp([(T['people'] - 0.6, 1.0, -0.1, 0.0), (T['people'] + 0.4, 1.45, -0.35, 0.0)], t)
            return dict(base, pos=p, yaw=-0.5, mode='walk' if mv else 'stand', ph=t * 8, head=(0, -0.3, 0))
        if i == 3 and T['vet'] <= t:
            return dict(base, pos=(0.7, -0.42, 0.0), yaw=-math.pi / 2 - 0.2, mode='loaf', head=(0, -0.2, 0.1 * math.sin(t)))
        if i == 0 and t > T['toys']:  # pounces on the ball
            bx, by = -0.05, -0.85 + 0.3  # ball (toys rig offset)
            hop = max(0.0, math.sin((t - T['toys']) * 5)) * 0.05
            return dict(base, pos=(bx - 0.12, by + 0.05, hop), yaw=-0.3, mode='jump' if hop > 0.01 else 'stand', ph=t * 8)
        cen = [(0.2, -0.2), (0.9, 0.1), (0.4, -0.6), (1.2, -0.2), (0.75, -0.25)][i]
        a = (t - T['room']) * 0.6 + i * 1.3
        p = (cen[0] + 0.18 * math.cos(a), cen[1] + 0.12 * math.sin(a), 0.0)
        return dict(base, pos=p, yaw=a + math.pi / 2, mode='walk', ph=t * 8)
    # ---------- week 8: eat on their own, litter box, play away from mom
    if i in (0, 3):
        p = ring(i, 0.22)
        return dict(base, pos=p, yaw=math.atan2(MY - p[1], MX - p[0]), mode='stand', head=(0, 0.5 + 0.08 * math.sin(t * 8 + i), 0))
    if i == 2:
        return dict(base, pos=(LBX, LBY, 0.06), yaw=-2.4, mode='loaf')
    a = (t - T['week8']) * 2.2 + (0 if i == 1 else math.pi)
    p = (1.05 + 0.12 * math.cos(a), 0.05 + 0.1 * math.sin(a), max(0.0, 0.04 * math.sin(t * 6 + i)))
    return dict(base, pos=p, yaw=a + math.pi / 2, mode='run', ph=t * 10)


# ------------------------------------------------------------------ camera
def cam_keys():
    K = []

    def k(t, loc, tgt):
        K.append((t, loc, tgt))
    B = (BXc, BYc, 0.05)
    k(0.0, (1.55, -1.85, 1.75), (-0.35, 0.55, 0.25))
    k(1.2, (1.35, -1.55, 1.55), (-0.1, 0.55, 0.15))
    k(2.8, (0.95, -0.75, 1.15), (0.25, 0.62, 0.05))
    k(4.5, (0.85, -0.55, 1.0), (0.25, 0.6, 0.05))
    k(6.0, (0.75, -0.6, 0.95), (0.3, 0.45, 0.05))
    k(T['floor'] + 0.2, (0.75, -0.55, 0.75), (0.32, 0.25, 0.02))
    k(T['warmth'] - 0.2, (0.72, -0.5, 0.78), (0.3, 0.3, 0.02))
    k(T['warmth'] + 0.6, (0.7, -0.35, 0.95), (0.25, 0.6, 0.05))
    k(T['build'] - 0.2, (0.95, -1.05, 1.25), (0.0, 0.55, 0.1))
    k(T['wooden'] + 0.8, (0.95, -1.0, 1.2), (0.2, 0.55, 0.1))
    k(T['climb'] - 0.2, (0.95, -0.85, 0.85), (0.15, 0.4, 0.15))
    k(T['step'] + 0.6, (1.0, -0.85, 0.9), (0.2, 0.45, 0.15))
    k(T['nbox'], (0.65, -0.5, 0.62), (0.3, 0.4, 0.15))
    k(T['huddle'] - 0.1, (0.6, -0.35, 0.7), (0.3, 0.45, 0.1))
    k(T['huddle'] + 0.8, (0.32, 0.25, 1.0), (BXc, BYc, 0.0))
    k(T['ninety'] + 0.6, (0.32, 0.28, 0.85), (BXc, BYc, 0.0))
    k(T['lamp'] + 0.3, (1.15, -1.05, 1.3), (0.05, 0.6, 0.45))
    k(T['corner'] + 0.3, (0.95, -0.85, 1.2), (0.05, 0.62, 0.35))
    k(T['closer'] - 0.3, (0.7, -0.35, 1.15), (0.2, 0.62, 0.05))
    k(T['overheat'] - 0.4, (0.85, -0.55, 1.15), (0.3, 0.6, 0.15))
    k(T['lamplbl'] + 0.4, (0.95, -0.75, 1.15), (0.15, 0.62, 0.35))
    k(T['hard'] - 0.1, (0.55, -0.12, 0.75), (0.2, 0.55, 0.05))
    k(T['blanket'] + 0.3, (0.7, -0.05, 1.15), (0.4, 0.5, 0.02))
    k(T['findout'], (0.68, 0.02, 0.95), (0.48, 0.48, 0.02))
    k(T['suff'] + 0.8, (0.66, 0.05, 0.9), (0.5, 0.48, 0.02))
    k(T['fabric'] + 0.4, (0.75, -0.35, 0.9), (0.3, 0.55, 0.02))
    k(T['washed'] - 0.2, (0.85, -0.5, 1.0), (0.25, 0.6, 0.05))
    k(T['washed'] + 0.6, (0.95, -1.0, 1.25), (-0.2, 0.62, 0.3))
    k(T['bedlbl'] + 0.8, (0.85, -0.65, 1.05), (0.2, 0.62, 0.1))
    k(T['drinks'] + 0.3, (0.95, -0.15, 0.75), (0.5, 0.7, 0.05))
    k(T['bowl'], (0.78, 0.35, 0.42), (0.6, 0.76, 0.02))
    k(T['fall'] + 1.0, (0.78, 0.38, 0.4), (0.6, 0.76, 0.02))
    k(T['outside'] + 0.1, (1.5, -0.6, 1.0), (0.9, 0.55, 0.05))
    k(T['outside'] + 1.6, (1.45, -0.55, 0.95), (0.95, 0.55, 0.05))
    k(T['eating'] + 0.3, (0.55, 0.05, 0.75), (0.25, 0.6, 0.05))
    k(T['smallest'], (0.4, 0.18, 0.55), (0.22, 0.6, 0.02))
    k(T['scalelbl'] + 0.6, (0.4, 0.2, 0.55), (0.22, 0.6, 0.02))
    k(T['peeing'] + 0.3, (0.38, 0.22, 0.5), (0.22, 0.6, 0.02))
    k(T['licks'] + 0.2, (0.5, 0.25, 0.45), (0.38, 0.6, 0.05))
    k(T['every'] + 0.1, (1.15, -0.95, 1.3), (0.2, 0.62, 0.1))
    k(T['lies'] + 0.4, (0.85, -0.25, 0.95), (0.3, 0.78, 0.05))
    k(T['trapped'] - 0.1, (0.42, 0.42, 1.0), (0.3, 0.86, 0.05))
    k(T['wood'] + 0.6, (0.42, 0.44, 0.98), (0.3, 0.86, 0.05))
    k(T['rail'] + 0.2, (0.85, -0.2, 0.85), (0.3, 0.7, 0.05))
    k(T['inches'] - 0.3, (0.8, -0.3, 0.9), (0.3, 0.75, 0.08))
    k(T['leans'] + 0.2, (0.85, -0.15, 0.8), (0.3, 0.75, 0.05))
    k(T['gap'] + 0.3, (0.42, 0.42, 0.98), (0.3, 0.86, 0.05))
    k(T['sitting'] - 0.2, (0.45, 0.4, 0.95), (0.3, 0.86, 0.05))
    k(T['guard'] + 0.3, (0.95, -0.45, 1.05), (0.3, 0.7, 0.05))
    k(T['day10'] + 0.3, (0.4, 0.14, 0.75), (0.36, 0.42, 0.05))
    k(T['week3'] - 0.3, (0.4, 0.14, 0.75), (0.36, 0.42, 0.05))
    k(T['week3'] + 0.5, (0.8, -0.35, 1.15), (0.3, 0.5, 0.05))
    k(T['climbing'] + 0.2, (0.7, -0.6, 0.6), (0.33, 0.2, 0.1))
    k(T['pen'] + 0.3, (0.75, -0.7, 0.62), (0.35, 0.1, 0.05))
    k(T['setup'] + 0.3, (2.4, -2.3, 2.1), (0.5, 0.2, 0.1))
    k(T['penlbl'] + 0.6, (2.3, -2.2, 2.0), (0.5, 0.15, 0.1))
    k(T['pee'] + 0.4, (1.3, -0.95, 0.9), (0.85, -0.2, 0.02))
    k(T['bed'], (1.05, -0.4, 0.9), (0.6, 0.45, 0.05))
    k(T['insidepen'] + 0.2, (1.85, -1.6, 1.4), (0.9, -0.2, 0.05))
    k(T['away'], (1.8, -1.5, 1.35), (0.9, -0.1, 0.05))
    k(T['sleeping'] - 0.2, (1.0, -0.4, 1.0), (0.4, 0.55, 0.05))
    k(T['bathroom'] - 0.1, (1.55, -1.05, 0.9), (1.15, -0.45, 0.05))
    k(T['litterlbl'] + 0.7, (1.55, -1.05, 0.9), (1.15, -0.45, 0.05))
    k(T['week4'] - 0.1, (0.65, 0.2, 0.62), (0.3, 0.65, 0.05))
    k(T['hiss'] + 1.0, (0.6, 0.25, 0.55), (0.35, 0.68, 0.08))
    k(T['food'] + 0.2, (1.0, -0.7, 1.0), (0.4, 0.1, 0.05))
    k(T['kfood'], (0.7, -0.78, 0.95), (0.35, -0.4, 0.02))
    k(T['mushlbl'] + 0.8, (0.7, -0.8, 0.98), (0.35, -0.4, 0.02))
    k(T['between'] + 0.5, (1.25, -1.45, 1.15), (0.4, -0.1, 0.05))
    k(T['room'] - 0.1, (1.4, -1.6, 1.3), (0.4, -0.05, 0.05))
    k(T['room'] + 0.8, (2.6, -2.6, 2.3), (0.1, 0.2, 0.3))
    k(T['toys'] - 0.2, (2.5, -2.5, 2.2), (0.1, 0.2, 0.3))
    k(T['toys'] + 0.6, (0.7, -1.3, 0.8), (0.0, -0.45, 0.1))
    k(T['hold'] - 0.2, (0.1, -1.75, 1.05), (-0.55, -0.4, 0.55))
    k(T['hear'] + 0.2, (0.1, -1.75, 1.05), (-0.55, -0.4, 0.55))
    k(T['hear'] + 0.8, (0.2, -0.75, 0.75), (-0.9, 0.6, 0.4))
    k(T['people'] - 0.3, (0.3, -0.7, 0.75), (-0.9, 0.6, 0.4))
    k(T['people'] + 0.2, (0.6, -1.9, 1.3), (1.6, -0.2, 0.6))
    k(T['vet'] - 0.2, (0.65, -1.85, 1.25), (1.6, -0.2, 0.6))
    k(T['vet'] + 0.3, (0.75, -0.85, 0.32), (0.7, -0.42, 0.1))
    k(T['week8'] - 0.2, (0.75, -0.85, 0.32), (0.7, -0.42, 0.1))
    k(T['week8'] + 0.4, (0.85, -1.1, 0.8), (0.4, -0.35, 0.05))
    k(T['uselitter'] - 0.1, (1.6, -1.1, 0.85), (1.15, -0.4, 0.05))
    k(T['play'] - 0.1, (1.45, -0.7, 0.75), (1.05, 0.05, 0.05))
    k(T['themselves'] + 0.3, (2.3, -2.3, 2.0), (0.5, 0.1, 0.1))
    k(T['never'] + 0.3, (0.75, 0.1, 0.8), (0.32, 0.72, 0.05))
    k(T['raising'] - 0.2, (0.75, 0.12, 0.78), (0.32, 0.72, 0.05))
    k(T['raising'] + 0.6, (0.62, 0.3, 0.55), (0.3, 0.88, 0.08))
    k(T['end'] - 0.2, (0.62, 0.32, 0.55), (0.3, 0.88, 0.08))
    k(T['end'] + 0.9, (1.55, -1.85, 1.75), (-0.35, 0.55, 0.25))
    k(DUR + 1, (1.6, -1.9, 1.8), (-0.35, 0.55, 0.25))
    K.sort(key=lambda x: x[0])
    # reference look: high, looking down on the box, wider framing
    close = [(T['bowl'] - 0.1, T['outside']), (T['trapped'] - 0.2, T['rail']), (T['gap'], T['guard']),
             (T['day10'], T['week3']), (T['kfood'] - 0.1, T['between']), (T['vet'], T['uselitter'] - 0.2)]
    people = [(T['hold'] - 0.3, T['vet'] - 0.05)]
    climb = [(T['climb'] - 0.3, T['nbox'] - 0.1)]
    inw = lambda t, W: any(a <= t <= b for a, b in W)
    out = []
    for t, loc, tgt in K:
        dx, dy, dz = (loc[0] - tgt[0], loc[1] - tgt[1], loc[2] - tgt[2])
        h = math.hypot(dx, dy)
        r = math.sqrt(h * h + dz * dz)
        el = math.atan2(dz, h)
        az = math.atan2(dy, dx)
        if inw(t, people):
            emin, rr = math.radians(28), r
        elif inw(t, [(T['trapped'] - 0.2, T['rail']), (T['gap'], T['guard'])]):
            emin, rr = math.radians(76), r * 1.1
        elif inw(t, close):
            emin, rr = math.radians(58), r * 1.05
        elif inw(t, climb):
            emin, rr = math.radians(40), max(r * 1.1, 1.1)
        elif r > 2.2:
            emin, rr = math.radians(46), r
        else:
            emin, rr = math.radians(54), max(r * 1.12, 1.05)
        el = max(el, emin)
        nl = (tgt[0] + rr * math.cos(el) * math.cos(az), tgt[1] + rr * math.cos(el) * math.sin(az), tgt[2] + rr * math.sin(el))
        out.append((t, nl, tgt))
    return out


CAMK = cam_keys()




def apply(t):
    sc = bpy.context.scene
    sc.frame_current = int(round(t * FPS)) + 1
    props(t)
    place_cat('Mom', **mom_state(t))
    for i in range(5):
        place_cat(f'K{i}', **kitten_state(i, t))
    loc, tgt = cam_at(t)
    O['Cam'].location = loc
    O['CamTarget'].location = tgt
    bpy.context.view_layer.update()


def anchors(t):
    def kp(i, dz=0.06):
        p = kitten_state(i, t)['pos']
        return (p[0], p[1], p[2] + dz * growth(t))
    m = mom_state(t)['pos']
    return {
        'box': (BXc, BYc, 0.5), 'box_mid': (BXc, BYc, 0.08), 'box_front': (BXc, Y0 - TW, BH * 0.6),
        'card_mid': (BXc, BYc, 0.05), 'wall_l': (BXc - 0.15, Y0 - TW, BH + 0.04), 'wall_top': (BXc - 0.15, Y0 - TW, BH + 0.03),
        'mom': (m[0], m[1], m[2] + 0.3), 'mom_head': tuple(O['Mom_head'].matrix_world.translation),
        'k0': kp(0), 'k1': kp(1), 'k2': kp(2), 'k3': kp(3), 'k4': kp(4), 'k3head': tuple(O['K3_head'].matrix_world.translation),
        'pile': (BXc, BYc - 0.02, 0.06), 'lamp': (LX, LY, 0.95), 'lamp_mid': (LX + 0.18, LY - 0.05, 0.45),
        'glow': (LX + 0.1, LY - 0.1, 0.06), 'lump': kitten_lump(t), 'bed_c': (BXc, BYc - 0.05, BED_TOP),
        'bed_l': (X0 + 0.05, BYc - 0.05, BED_TOP), 'bed_r': (X1 - 0.05, BYc - 0.05, BED_TOP),
        'bed_f': (BXc, Y0 + 0.04, BED_TOP), 'bed_b': (BXc + 0.1, Y1 - 0.05, BED_TOP),
        'bowlin': (BXc + 0.3, BYc + 0.14, 0.12), 'feed': (FX, FY, 0.1), 'feed_food': (FX, FY - 0.12, 0.1),
        'rail': (BXc + 0.1, Y1 - RO, RZ + 0.02), 'rail_gap': (MOM_RAIL[0] - 0.04, Y1 - 0.025, BED_TOP + 0.03),
        'trapped': (MOM_WALL[0] - 0.05, Y1 - 0.03, BED_TOP + 0.05), 'pen': (0.6, 0.0, 0.55), 'pee0': (0.95, -0.28, 0.0),
        'pee1': (0.62, 0.45, 0.05), 'litter': (LBX, LBY, 0.15), 'mush': (MX, MY, 0.08), 'washer': (-1.4, 0.6, 0.45),
        'personA': (-0.8, -0.45, 1.1),
    }
