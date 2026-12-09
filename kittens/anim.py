"""Per-frame animation for the kitten story. apply(t) poses everything for time t (seconds) — closed-form,
so any frame can be rendered independently.  anchors() returns screen anchor points for the 2D overlay."""
import bpy, math, json, os, re
from mathutils import Vector, Euler, Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
WJ = json.load(open(os.path.join(HERE, 'world.json')))
WT = json.load(open(os.path.join(HERE, 'words_t.json')))
WORDS = WT['words']
DUR = WT['duration']
O = bpy.data.objects
REST = WJ['rest']
DRAWER_FLOOR, DRY0, DX = WJ['DRAWER_FLOOR'], WJ['DRY0'], WJ['DX']
BED_TOP, BXc, BYc, BW, BD = WJ['BED_TOP'], WJ['BXc'], WJ['BYc'], WJ['BW'], WJ['BD']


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


# ------------------------------------------------------------------ key times (from the narration)
T = {}
T['morning'] = tw('morning')
T['cantsee'] = tw("can't see")
T['canthear'] = tw("can't hear")
T['warm1'] = tw('warm', after=12)
T['nest'] = tw('nest')
T['crawls'] = tw('crawls')
T['slips'] = tw('slips')
T['drops'] = tw('drops')
T['cold'] = tw('cold')
T['cries'] = tw('cries')
T['build'] = tw('build')
T['base'] = tw('wide base')
T['walls'] = tw('three tall walls')
T['front'] = tw('front wall')
T['doorway'] = tw('low doorway')
T['keepin'] = tw('keep kittens in')
T['step'] = tw('step over')
T['bedding'] = tw('bedding')
T['towel'] = tw('towel')
T['claws'] = tw('snag')
T['swap1'] = tw('swap it')
T['fleece'] = tw('fleece')
T['layer'] = tw('second layer')
T['wash'] = tw('wash it')
T['warmth'] = tw('warmth')
T['pad'] = tw('heating pad')
T['half'] = tw('one half')
T['low'] = tw('set on low')
T['snuggle'] = tw('snuggle')
T['cool'] = tw('cool side')
T['quiet'] = tw('quiet')
T['busy'] = tw('too busy')
T['move'] = tw('move her kittens')
T['fuel'] = tw('mom needs fuel')
T['food'] = tw('kitten food')
T['calories'] = tw('calories')
T['outside'] = tw('just outside')
T['bowl'] = tw('the bowl')
T['skip'] = tw('never skip')
T['weigh'] = tw('weigh every')
T['grams'] = tw('ten to fifteen')
T['stops'] = tw('stops gaining')
T['vet1'] = tw('call your vet')
T['day10'] = tw('around day ten')
T['open'] = tw('start to open')
T['blue'] = tw('blue')
T['week3'] = tw('by week three')
T['wobbly'] = tw('wobbly')
T['climb'] = tw('climbing out')
T['litter'] = tw('litter box')
T['nonclump'] = tw('non clumping')
T['taste'] = tw('taste everything')
T['week4'] = tw('at week four')
T['mush'] = tw('soft mush')
T['faces'] = tw('faces')
T['week6'] = tw('by week six')
T['pounce'] = tw('pouncing')
T['wrestle'] = tw('wrestling')
T['swapbox'] = tw('swap the box')
T['playpen'] = tw('playpen', after=120)
T['week8'] = tw('at week eight')
T['vaccines'] = tw('vaccines')
T['learn'] = tw('learn a lot')
T['twelve'] = tw('twelve weeks')
T['end'] = tw("and that's how")
json.dump(T, open(os.path.join(HERE, 'times.json'), 'w'), indent=0)

# ------------------------------------------------------------------ places
MOM_DRAWER = (DX - 0.03, DRY0 + 0.25)          # lying centre in the drawer
MOM_BOX = (BXc + 0.05, BYc + 0.12)
MOM_PEN = (0.95, 0.62)
BOX_DOOR = (BXc, BYc - BD / 2)


def nurse_spots(cx, cy, z, n=5, spread=0.075, yoff=-0.13):
    return [(cx - 0.16 + k * spread, cy + yoff + 0.012 * math.sin(k * 2.1), z) for k in range(n)]


DRAWER_SPOTS = nurse_spots(MOM_DRAWER[0], MOM_DRAWER[1], DRAWER_FLOOR)
BOX_SPOTS = nurse_spots(MOM_BOX[0], MOM_BOX[1], BED_TOP)


# ------------------------------------------------------------------ prop helpers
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


def props(t):
    box_gone = T['swapbox'] + 0.35
    # nesting box pieces
    sb = pop(t, T['base'] - 0.15, box_gone)
    set_rig('base', (sb, sb, max(sb, 0.0)))
    for i, (n, t0) in enumerate([('wallB', T['walls']), ('wallL', T['walls'] + 0.3), ('wallR', T['walls'] + 0.6),
                                 ('wallF', T['front'])]):
        r = rise(t, t0)
        if t > box_gone:
            r *= 1 - ss((t - box_gone) / 0.18)
        set_rig(n, (1, 1, r))
    # bedding
    z = drop(t, T['towel'] - 0.1, 0.4)
    st = 1.0 if z is not None and t < T['swap1'] + 0.35 else 0.0
    if T['swap1'] + 0.2 < t < T['swap1'] + 0.4:
        st = 1 - ss((t - T['swap1'] - 0.2) / 0.2)
    set_rig('towel', (st, st, st), (0, 0, z or 0))
    for n, t0 in (('fleece2', T['fleece'] - 0.3), ('fleece', T['fleece'])):
        z = drop(t, t0, 0.4)
        s = 1.0 if z is not None else 0.0
        if t > box_gone:  # fleece stays as a play mat, lowered to the floor
            set_rig(n, (s, s, s), (0, 0, -0.03 if n == 'fleece2' else -0.03))
        else:
            set_rig(n, (s, s, s), (0, 0, z or 0))
    # heating pad slides in from the left, warm zone pops
    if t < T['pad']:
        set_rig('pad', vis=False)
    else:
        u = ease(t, T['pad'], T['pad'] + 0.7)
        set_rig('pad', (1, 1, 1) if t < box_gone else (0, 0, 0), (-0.7 * (1 - u), 0, 0))
    sw = pop(t, T['half'], box_gone)
    set_rig('warm', (sw, sw, 1))
    # bowls, scale, litter, mush
    for n, t0, t1 in (('food', T['food'] - 0.2, 1e9), ('water', T['outside'] - 0.1, 1e9), ('scale', T['weigh'] - 0.2, T['day10'] - 0.6),
                      ('litter', T['litter'] - 0.1, 1e9), ('mush', T['mush'] - 0.6, T['swapbox'] + 0.35)):
        z = drop(t, t0)
        if z is None or t > t1 + 0.2:
            set_rig(n, vis=False)
        else:
            s = 1.0 if t < t1 else 1 - ss((t - t1) / 0.2)
            set_rig(n, (s, s, s), (0, 0, z))
    # playpen panels rise one by one
    for i, n in enumerate(WJ['pen']):
        r = rise(t, T['playpen'] - 0.5 + i * 0.12)
        o = O[n]
        o.scale = (1, 1, r)
        for c in o.children_recursive:
            c.hide_render = r < 0.01
    # cold halo under the fallen kitten
    sc = pop(t, T['cold'], T['keepin'] - 0.1)
    p = kitten_state(0, t)['pos']
    o = O['Rig_cold']
    o.location = (p[0], p[1], 0.002)
    o.scale = (sc, sc, 1)
    for c in o.children_recursive:
        c.hide_render = sc < 0.01


# ------------------------------------------------------------------ cat posing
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
        hips = [-1.3, -1.3, 1.35, 1.35] if mode == 'tuck' else [-0.5, -0.7, 0.45, 0.6]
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
        r = Euler((roll if roll else math.radians(-82), 0, yaw), 'XYZ')
        centre = Vector((pos[0], pos[1], pos[2] + 0.092 * s * g))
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
    tt = bpy.context.scene.frame_current / 30.0
    for k, o in enumerate(P['tail']):
        ang += tail_curl * 0.35 * (1 if name == 'Mom' else 0.5)
        x += segl * math.cos(ang)
        z += segl * math.sin(ang) * 0.6
        y = 0.02 * s * math.sin(tt * 2 + k * 0.5) * k / n
        o.location = (x, y, z + body_off)


# ------------------------------------------------------------------ mom track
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


def mom_state(t):
    """returns kwargs for place_cat('Mom', ...)"""
    lie_drawer = dict(pos=(MOM_DRAWER[0], MOM_DRAWER[1], DRAWER_FLOOR), yaw=0.0, mode='lie', eyes=True)
    shelf = (-0.82, 1.06, 1.465)
    top = (-0.42, 0.97, 0.82)
    edge = (-0.42, 0.68, 0.82)
    if t < 0.35:
        return dict(pos=shelf, yaw=0.0, mode='stand')
    if t < 1.0:
        u = (t - 0.35) / 0.65
        return dict(pos=arc(shelf, top, u, 0.12), yaw=-0.2, mode='jump')
    if t < 1.9:
        p, d, _ = path_interp([(1.0, *top), (1.9, *edge)], t)
        return dict(pos=p, yaw=-math.pi / 2, mode='walk', ph=t * 9, head=(0, 0.35, 0))
    if t < 2.55:
        u = (t - 1.9) / 0.65
        dst = (MOM_DRAWER[0] + 0.05, MOM_DRAWER[1] - 0.02, DRAWER_FLOOR)
        return dict(pos=arc(edge, dst, u, 0.1), yaw=-math.pi / 2 + u * (math.pi / 2), mode='jump')
    # lying in the drawer
    t_up = T['keepin'] - 0.9
    if t < t_up:
        look = 0.0
        if T['cries'] - 0.3 < t < T['build']:
            look = ease(t, T['cries'] - 0.3, T['cries'] + 0.3) * (1 - ease(t, T['build'] - 0.4, T['build']))
        k = dict(lie_drawer)
        k['head'] = (math.radians(55) + look * 0.5, -0.2 - look * 0.3, look * 0.6)
        k['eyes'] = not (T['morning'] < t < T['nest']) or (int(t * 2) % 7 == 0)
        if t < 3.3:
            k['roll'] = math.radians(-82) * ease(t, 2.55, 3.3) + 1e-4
        return k
    # get up, jump down, walk to the box door, step over, lie down
    j0 = t_up + 0.5
    floor_pt = (MOM_DRAWER[0] + 0.25, DRY0 - 0.22, 0.0)
    door_out = (BOX_DOOR[0], BOX_DOOR[1] - 0.22, 0.0)
    door_in = (BOX_DOOR[0], BOX_DOOR[1] + 0.16, BED_TOP)
    t_step = T['step']
    if t < j0:
        return dict(pos=(MOM_DRAWER[0], MOM_DRAWER[1] - 0.05, DRAWER_FLOOR), yaw=-0.6, mode='stand')
    if t < j0 + 0.55:
        u = (t - j0) / 0.55
        return dict(pos=arc((MOM_DRAWER[0], MOM_DRAWER[1] - 0.05, DRAWER_FLOOR), floor_pt, u, 0.1), yaw=-0.6, mode='jump')
    if t < t_step - 0.05:
        p, d, mv = path_interp([(j0 + 0.55, *floor_pt), (t_step - 0.6, *door_out), (t_step - 0.05, *door_out)], t)
        yaw = math.atan2(d[1], d[0]) if d else math.pi / 2
        if not d:
            yaw = math.pi / 2
        return dict(pos=p, yaw=yaw, mode='walk' if mv else 'stand', ph=t * 9)
    if t < t_step + 0.6:
        u = (t - t_step + 0.05) / 0.65
        return dict(pos=arc(door_out, door_in, u, 0.13), yaw=math.pi / 2, mode='jump')
    lie_box = dict(pos=(MOM_BOX[0], MOM_BOX[1], BED_TOP), yaw=0.0, mode='lie')
    if t < t_step + 1.5:
        p, d, mv = path_interp([(t_step + 0.6, *door_in), (t_step + 1.2, MOM_BOX[0] - 0.05, MOM_BOX[1] - 0.06, BED_TOP)], t)
        if t < t_step + 1.2:
            return dict(pos=p, yaw=math.pi / 2 - 1.2 * ease(t, t_step + 0.6, t_step + 1.2), mode='walk', ph=t * 9)
        k = dict(lie_box)
        k['roll'] = math.radians(-82) * ease(t, t_step + 1.2, t_step + 1.5) + 1e-4
        return k
    # carry a kitten when the room is busy
    if T['busy'] + 0.3 < t < T['fuel'] + 0.15:
        t0 = T['busy'] + 0.3
        kp = BOX_SPOTS[2]
        stand_pt = (kp[0] - 0.02, kp[1] + 0.15, BED_TOP)
        out_pt = (BOX_DOOR[0], BOX_DOOR[1] + 0.12, BED_TOP)
        if t < t0 + 0.6:
            return dict(pos=stand_pt, yaw=-math.pi / 2, mode='stand', head=(0, 0.5 * ease(t, t0, t0 + 0.6), 0))
        if t < t0 + 1.2:
            return dict(pos=stand_pt, yaw=-math.pi / 2, mode='stand', head=(0, 0.5 * (1 - ease(t, t0 + 0.9, t0 + 1.2)), 0))
        p, d, mv = path_interp([(t0 + 1.2, *stand_pt), (t0 + 2.6, *out_pt)], t)
        return dict(pos=p, yaw=-math.pi / 2, mode='walk' if mv else 'stand', ph=t * 8)
    # eat outside the box
    food_pt = (0.3, -0.16, 0.0)
    if T['food'] + 0.2 < t < T['skip'] + 0.3:
        t0 = T['food'] + 0.2
        start = (MOM_BOX[0], MOM_BOX[1] - 0.06, BED_TOP)
        inside = (BOX_DOOR[0], BOX_DOOR[1] + 0.15, BED_TOP)
        outside = (BOX_DOOR[0], BOX_DOOR[1] - 0.2, 0.0)
        if t < t0 + 0.7:
            p, d, mv = path_interp([(t0, *start), (t0 + 0.7, *inside)], t)
            return dict(pos=p, yaw=-math.pi / 2, mode='walk', ph=t * 9)
        if t < t0 + 1.25:
            return dict(pos=arc(inside, outside, (t - t0 - 0.7) / 0.55, 0.1), yaw=-math.pi / 2, mode='jump')
        if t < t0 + 2.0:
            p, d, mv = path_interp([(t0 + 1.25, *outside), (t0 + 2.0, *food_pt)], t)
            return dict(pos=p, yaw=math.atan2(-0.06, -0.25), mode='walk', ph=t * 9)
        bob = 0.08 * math.sin(t * 7)
        return dict(pos=food_pt, yaw=math.atan2(-0.06, -0.25), mode='stand', head=(0, 0.75 + bob, 0))
    if t < T['swapbox'] + 0.2:
        k = dict(lie_box)
        k['head'] = (math.radians(55), -0.2 + 0.05 * math.sin(t * 0.8), 0)
        k['eyes'] = (t % 6) > 0.25
        return k
    # playpen: mom loafs in the corner, watching
    k = dict(pos=(MOM_PEN[0], MOM_PEN[1], 0.0), yaw=-2.3, mode='loaf', head=(0, -0.1, 0.25 * math.sin(t * 0.7)))
    if t > T['learn']:
        k = dict(pos=(0.75, 0.42, 0.0), yaw=math.pi, mode='lie', head=(math.radians(55), -0.2, 0))
    return k


# ------------------------------------------------------------------ kittens
def growth(t):
    g = 1.0
    g += 0.2 * ease(t, T['day10'], T['week3'] + 1)
    g += 0.15 * ease(t, T['week3'] + 1, T['week4'] + 1)
    g += 0.3 * ease(t, T['week4'] + 1, T['week6'] + 0.4)
    g += 0.1 * ease(t, T['week6'] + 0.4, T['week8'])
    return g


PEN_C = (0.5, 0.15)


def run_state(i, t, base):
    u = ease(t, T['swapbox'], T['playpen'] + 1.0)
    cx, cy = lerp(0.5, 0.55, u), lerp(-0.36, 0.25, u)
    rx, ry = lerp(0.48, 0.45, u) + 0.04 * (i % 2), lerp(0.12, 0.3, u)
    w = 1.0 + 0.12 * i
    a = i * 1.26 + w * (t - T['week6'])
    p = (cx + rx * math.cos(a), cy + ry * math.sin(a), 0.0)
    hop = 0.0
    if T['pounce'] < t < T['pounce'] + 0.9 and i in (0, 3):
        hop = 0.1 * math.sin(math.pi * clamp((t - T['pounce']) / 0.6))
    if T['wrestle'] - 0.2 < t < T['swapbox'] + 0.3 and i in (1, 2):
        p = (0.3 + (0.05 if i == 1 else -0.05) + 0.02 * math.sin(t * 12), -0.42, 0.0)
        return dict(base, pos=p, yaw=(0 if i == 2 else math.pi), mode='stand', roll=0.3 * math.sin(t * 10 + i),
                    head=(0, 0.2 * math.sin(t * 9), 0))
    dx, dy = -rx * math.sin(a), ry * math.cos(a)
    return dict(base, pos=(p[0], p[1], hop), yaw=math.atan2(dy, dx), mode='run', ph=t * 14 + i, pitch=-0.2 if hop > 0.02 else 0)


def kitten_state(i, t):
    g = growth(t)
    name = f'K{i}'
    eyes = t > T['open'] + 0.3 * i
    mush = T['faces'] - 0.1 + 0.15 * i < t < T['swapbox'] + 0.35
    base = dict(g=g, eyes=eyes, mush=mush)
    if t < T['morning']:
        return dict(base, vis=False, pos=(0, 0, 0), yaw=0, mode='tuck')
    # ---------------- drawer
    if t < T['keepin']:
        sp = DRAWER_SPOTS[i]
        bobh = 0.12 * math.sin(t * 5 + i)
        k = dict(base, pos=sp, yaw=math.pi / 2, mode='tuck', head=(0, -0.15 + bobh, 0))
        if i == 0 and t > T['crawls'] - 0.2:
            edge = (sp[0] + 0.03, DRY0 + 0.05, DRAWER_FLOOR)
            t1 = T['slips'] + 0.2
            if t < t1:
                p, d, mv = path_interp([(T['crawls'] - 0.2, *sp), (t1, *edge)], t)
                return dict(base, pos=p, yaw=-math.pi / 2, mode='crawl', ph=t * 8, head=(0, -0.1, 0.2 * math.sin(t * 3)))
            fall_end = T['drops'] + 0.35
            floor_p = (edge[0] + 0.02, DRY0 - 0.12, 0.0)
            if t < fall_end:
                u = (t - t1) / (fall_end - t1)
                p = (lerp(edge[0], floor_p[0], u), lerp(edge[1], floor_p[1], u), lerp(edge[2], 0.0, u * u) + 0.03 * math.sin(math.pi * u))
                return dict(base, pos=p, yaw=-math.pi / 2, mode='tuck', roll=u * 2.2, head=(0, 0, 0))
            # on the cold floor: shiver + cry
            shiver = 0.01 * math.sin(t * 60)
            cry = 0.0
            if t > T['cries']:
                cry = 0.35 * abs(math.sin((t - T['cries']) * 3))
            return dict(base, pos=(floor_p[0] + shiver, floor_p[1], 0.0), yaw=-math.pi / 2 + 0.4, mode='crawl', ph=t * 2,
                        head=(0, -0.2 - cry, 0.15 * math.sin(t * 2)))
        return k
    # ---------------- nesting box (huddle until mom lies down, then nurse)
    box_end = T['swapbox'] + 0.35
    if T['week6'] + 0.3 < t < T['week8']:
        return run_state(i, t, base)
    if t < box_end:
        sp = BOX_SPOTS[i]
        k = dict(base, pos=sp, yaw=math.pi / 2, mode='tuck', head=(0, -0.15 + 0.1 * math.sin(t * 4 + i), 0))
        if t < T['step'] + 1.5:  # waiting in a pile
            k['pos'] = (BXc - 0.05 + 0.06 * (i % 3), BYc - 0.02 + 0.06 * (i // 3), BED_TOP)
            k['yaw'] = i * 1.3
        # heating pad: some kittens go to the warm side, one to the cool side
        if T['snuggle'] - 0.3 < t < T['skip']:
            warm_spots = {0: (BXc - 0.27, BYc - 0.12), 1: (BXc - 0.2, BYc - 0.17), 3: (BXc - 0.3, BYc - 0.02)}
            cool_spots = {4: (BXc + 0.3, BYc - 0.17)}
            dst = warm_spots.get(i) or cool_spots.get(i)
            if dst:
                t0 = T['snuggle'] - 0.3 if i in warm_spots else T['cool'] - 0.2
                dst3 = (dst[0], dst[1], BED_TOP)
                p, d, mv = path_interp([(t0, *sp), (t0 + 1.4, *dst3)], t)
                k = dict(base, pos=p, yaw=math.atan2(dst[1] - sp[1], dst[0] - sp[0]) if mv else (math.pi if i in warm_spots else 0),
                         mode='crawl' if mv else 'tuck', ph=t * 8, head=(0, 0, 0))
        # mom carries kitten 2 by the scruff
        if i == 2 and T['busy'] + 1.2 < t < T['fuel'] + 0.15:
            ms = mom_state(t)
            mp = ms['pos']
            yaw = ms['yaw']
            fx, fy = math.cos(yaw), math.sin(yaw)
            return dict(base, pos=(mp[0] + fx * 0.33, mp[1] + fy * 0.33, mp[2] + 0.12), yaw=yaw + math.pi / 2, mode='tuck',
                        legs=[0.2, 0.2, -0.2, -0.2], head=(0, 0.2, 0))
        # weigh kitten 3 on the scale
        if i == 3 and T['weigh'] + 0.3 < t < T['day10'] - 0.6:
            return dict(base, pos=(-0.2, 0.06, 0.08), yaw=-0.6, mode='tuck', head=(0, -0.1 + 0.15 * math.sin(t * 3), 0.2 * math.sin(t)))
        if T['day10'] - 0.4 < t < T['week3'] - 0.3:
            eye_spots = [(BXc - 0.2, BYc - 0.12), (BXc - 0.09, BYc - 0.17), (BXc + 0.02, BYc - 0.19), (BXc + 0.13, BYc - 0.16),
                         (BXc + 0.23, BYc - 0.11)]
            p = (eye_spots[i][0], eye_spots[i][1], BED_TOP)
            return dict(base, pos=p, yaw=-math.pi / 2 + 0.25 * (i - 2) / 2, mode='tuck',
                        head=(0, -0.25 + 0.05 * math.sin(t * 2 + i), 0.15 * math.sin(t * 1.3 + i)))
        # week 3: standing on wobbly legs, one climbs at the doorway
        if t > T['week3'] - 0.3:
            wob = 0.18 * math.sin(t * 6 + i * 1.7)
            stand_spots = [(BXc - 0.22, BYc - 0.12), (BXc - 0.08, BYc - 0.18), (BXc + 0.12, BYc - 0.14), (BXc + 0.25, BYc - 0.08),
                           (BXc + 0.02, BYc - 0.05)]
            p = (stand_spots[i][0], stand_spots[i][1], BED_TOP)
            k = dict(base, pos=p, yaw=-math.pi / 2 + 0.4 * math.sin(i), mode='stand', roll=wob * (1 - ease(t, T['week4'], T['week4'] + 1)),
                     head=(0, 0, 0.3 * math.sin(t * 1.5 + i)))
            if i == 1 and t > T['climb'] - 0.4:
                dp = (BOX_DOOR[0], BOX_DOOR[1] + 0.07, BED_TOP)
                k = dict(base, pos=dp, yaw=-math.pi / 2, mode='stretch', pitch=0.55, head=(0, -0.3, 0))
            if i == 1 and t > T['taste'] - 1.2:
                lp = (0.98, -0.14, 0.06)
                pth = [(T['taste'] - 1.2, BOX_DOOR[0], BOX_DOOR[1] + 0.07, BED_TOP), (T['taste'] - 0.6, BOX_DOOR[0], BOX_DOOR[1] - 0.12, 0.0),
                       (T['taste'] + 0.6, *lp)]
                p, d, mv = path_interp(pth, t)
                yaw = math.atan2(d[1], d[0]) if d else -0.4
                k = dict(base, pos=p, yaw=yaw, mode='walk' if mv else 'stand', ph=t * 12,
                         head=(0, 0.6 if not mv else 0, 0))
            # week 4: everybody out to the mush plate
            if t > T['week4'] + 0.6:
                ang = -math.pi / 2 + (i - 2) * 0.62
                plate = (0.55, -0.2)
                dst = (plate[0] + 0.16 * math.cos(ang + math.pi) * -1, plate[1] + 0.16 * math.sin(ang + math.pi) * -1, 0.0)
                dst = (plate[0] - 0.17 * math.cos(ang), plate[1] - 0.17 * math.sin(ang), 0.0)
                t0 = T['week4'] + 0.6 + 0.15 * i
                door_in = (BOX_DOOR[0], BOX_DOOR[1] + 0.08, BED_TOP)
                door_out = (BOX_DOOR[0], BOX_DOOR[1] - 0.12, 0.0)
                startp = k['pos']
                pth = [(t0, *startp), (t0 + 0.6, *door_in), (t0 + 1.0, *door_out), (t0 + 1.6, *dst)]
                p, d, mv = path_interp(pth, t)
                yaw = math.atan2(d[1], d[0]) if d else math.atan2(plate[1] - dst[1], plate[0] - dst[0])
                k = dict(base, pos=p, yaw=yaw, mode='walk' if mv else 'stand', ph=t * 12,
                         head=(0, 0 if mv else 0.55 + 0.1 * math.sin(t * 8 + i), 0))
        return k
    # ---------------- playpen (week 6+): run, pounce, wrestle; week 8 eat; then cuddle mom
    if t < T['week8']:
        ph0 = i * 1.26
        rx, ry = 0.42 + 0.06 * (i % 2), 0.3
        w = 0.9 + 0.12 * i
        tt = t - box_end
        a = ph0 + w * tt
        p = (PEN_C[0] + rx * math.cos(a), PEN_C[1] + ry * math.sin(a), 0.0)
        hop = 0.0
        if T['pounce'] < t < T['pounce'] + 1.0 and i in (0, 3):
            hop = 0.12 * math.sin(math.pi * clamp((t - T['pounce']) / 0.6))
        if T['wrestle'] - 0.2 < t < T['swapbox'] and i in (1, 2):
            p = (0.2 + (0.05 if i == 1 else -0.05) + 0.02 * math.sin(t * 12), 0.0, 0.0)
            return dict(base, pos=p, yaw=(0 if i == 2 else math.pi), mode='stand', roll=0.3 * math.sin(t * 10 + i),
                        head=(0, 0.2 * math.sin(t * 9), 0))
        return dict(base, pos=(p[0], p[1], hop), yaw=a + math.pi / 2, mode='run', ph=t * 14 + i, pitch=-0.2 if hop > 0.02 else 0)
    if t < T['learn']:
        spots = [((0.18, -0.2), -1.1), ((0.18, -0.2), 0.0), ((0.18, -0.2), 1.1), ((-0.02, -0.12), math.pi - 0.55),
                 ((-0.02, -0.12), math.pi + 0.55)]
        (bx, by), ang = spots[i]
        dst = (bx + 0.19 * math.cos(ang), by + 0.19 * math.sin(ang), 0.0)
        return dict(base, pos=dst, yaw=ang + math.pi, mode='stand', head=(0, 0.55 + 0.08 * math.sin(t * 8 + i), 0))
    # cuddle with mom
    mx, my = 0.75, 0.42
    spots = [(mx - 0.26, my + 0.2), (mx - 0.12, my + 0.23), (mx + 0.02, my + 0.24), (mx + 0.16, my + 0.22), (mx + 0.3, my + 0.18)]
    return dict(base, pos=(spots[i][0], spots[i][1], 0.0), yaw=-math.pi / 2 + 0.3 * (i - 2) / 2, mode='tuck',
                head=(0, -0.1 + 0.08 * math.sin(t * 3 + i), 0))


# ------------------------------------------------------------------ camera
def cam_keys():
    K = []
    def k(t, loc, tgt):
        K.append((t, loc, tgt))
    DCX, DCY = DX, DRY0 + 0.2
    k(0.0, (0.55, -1.05, 1.55), (-0.55, 0.75, 0.75))
    k(2.4, (0.35, -0.85, 1.3), (-0.6, 0.55, 0.5))
    k(T['morning'] - 0.3, (0.0, -0.45, 1.35), (DCX, DCY, 0.33))
    k(T['cantsee'] - 0.2, (-0.42, -0.08, 1.0), (DCX - 0.05, DCY - 0.05, 0.34))
    k(T['nest'] - 0.6, (-0.3, -0.12, 1.02), (DCX + 0.05, DCY - 0.05, 0.34))
    k(T['nest'] + 0.4, (0.25, -0.55, 1.15), (DCX, DCY - 0.1, 0.3))
    k(T['slips'] - 0.2, (0.1, -0.45, 0.95), (DCX, DRY0, 0.25))
    k(T['drops'] + 0.6, (-0.05, -0.55, 0.5), (DCX + 0.05, DRY0 - 0.1, 0.06))
    k(T['build'] - 0.4, (0.0, -0.6, 0.45), (DCX + 0.05, DRY0 - 0.08, 0.08))
    k(T['build'] + 0.6, (1.05, -0.85, 1.15), (BXc, BYc - 0.05, 0.1))
    k(T['front'], (1.1, -0.75, 1.1), (BXc, BYc - 0.05, 0.12))
    k(T['doorway'] + 0.8, (0.75, -0.65, 0.55), (BXc, BYc - 0.25, 0.08))
    k(T['keepin'] - 0.6, (0.75, -1.25, 1.2), (0.0, 0.3, 0.12))
    k(T['step'] + 1.6, (0.95, -0.8, 1.15), (BXc, BYc, 0.08))
    k(T['bedding'] + 0.5, (0.65, -0.32, 1.35), (BXc, BYc + 0.02, 0.0))
    k(T['claws'] + 0.6, (0.62, -0.22, 1.05), (BXc - 0.05, BYc, 0.0))
    k(T['layer'], (0.8, -0.45, 1.25), (BXc, BYc, 0.0))
    k(T['warmth'] + 0.2, (0.2, -0.75, 1.05), (BXc - 0.2, BYc, 0.02))
    k(T['cool'] + 1.0, (0.65, -0.45, 1.4), (BXc, BYc, 0.0))
    k(T['quiet'] - 0.2, (0.7, -0.6, 1.35), (BXc, BYc, 0.05))
    k(T['quiet'] + 1.6, (1.5, -1.9, 1.9), (0.0, 0.5, 0.3))
    k(T['busy'] + 0.6, (1.0, -0.85, 1.1), (BXc, BYc - 0.05, 0.08))
    k(T['fuel'], (1.0, -0.8, 1.05), (BXc, BYc, 0.1))
    k(T['food'] + 0.8, (0.75, -0.95, 0.85), (0.3, -0.05, 0.08))
    k(T['bowl'], (0.55, -0.95, 0.8), (0.1, -0.1, 0.05))
    k(T['skip'] + 0.3, (0.65, -0.55, 0.95), (BXc - 0.05, BYc - 0.05, 0.05))
    k(T['weigh'] + 0.3, (0.15, -0.55, 0.55), (-0.18, 0.05, 0.08))
    k(T['day10'] - 0.6, (0.1, -0.5, 0.52), (-0.18, 0.05, 0.08))
    k(T['day10'] + 0.2, (0.56, -0.2, 0.62), (BXc, BYc - 0.12, 0.08))
    k(T['blue'] + 1.2, (0.55, -0.12, 0.56), (BXc, BYc - 0.14, 0.08))
    k(T['week3'] + 0.4, (0.95, -0.75, 0.95), (BXc, BYc - 0.1, 0.08))
    k(T['climb'] + 0.4, (0.7, -0.65, 0.55), (BXc, BYc - 0.25, 0.1))
    k(T['litter'] + 0.4, (1.25, -0.95, 0.9), (0.85, -0.1, 0.05))
    k(T['week4'] + 0.3, (1.15, -1.05, 1.0), (0.6, -0.05, 0.05))
    k(T['faces'] - 0.4, (0.75, -0.75, 0.55), (0.55, -0.2, 0.05))
    k(T['week6'] - 0.4, (0.72, -0.72, 0.52), (0.55, -0.2, 0.05))
    k(T['week6'] + 0.6, (1.4, -1.7, 1.7), (0.5, 0.2, 0.05))
    k(T['wrestle'] + 0.3, (0.75, -0.75, 0.75), (0.2, 0.05, 0.05))
    k(T['playpen'] - 0.3, (1.55, -1.85, 1.65), (0.5, 0.2, 0.05))
    k(T['week8'] + 0.3, (0.45, -0.62, 1.05), (0.1, -0.12, 0.05))
    k(T['learn'] - 0.5, (0.5, -0.66, 1.08), (0.1, -0.12, 0.05))
    k(T['learn'] + 0.2, (1.1, -0.55, 1.0), (0.72, 0.5, 0.08))
    k(T['end'] - 0.2, (1.15, -0.5, 1.0), (0.72, 0.5, 0.08))
    k(T['end'] + 2.0, (1.6, -2.2, 1.8), (0.1, 0.4, 0.3))
    k(DUR + 1, (1.75, -2.45, 1.95), (0.1, 0.4, 0.3))
    K.sort(key=lambda x: x[0])
    return K


CAMK = cam_keys()


def cam_at(t):
    if t <= CAMK[0][0]:
        return CAMK[0][1], CAMK[0][2]
    for a, b in zip(CAMK, CAMK[1:]):
        if a[0] <= t <= b[0]:
            u = ss((t - a[0]) / (b[0] - a[0]))
            u = 0.5 * u + 0.5 * ss(u)
            return vlerp(a[1], b[1], u), vlerp(a[2], b[2], u)
    return CAMK[-1][1], CAMK[-1][2]


# ------------------------------------------------------------------ cat rig descriptions (from build)
CAT = {}
for n in ['Mom', 'K0', 'K1', 'K2', 'K3', 'K4']:
    kit = n != 'Mom'
    s = 0.32 if kit else 1.0
    bz = (0.15 if kit else 0.17) * s
    L = (0.2 if kit else 0.23) * s
    CAT[n] = dict(size=s, body_z=bz, legs=[O[f'{n}_hip{i}'] for i in range(4)],
                  tail=[O[f'{n}_tail{k}'] for k in range(10 if not kit else 5)],
                  tail_base=(-L * 0.95, 0, bz + 0.02 * s),
                  eyes_open=[O[f'{n}_eyeO{sy}'] for sy in (-1, 1)] + [O[f'{n}_pup{sy}'] for sy in (-1, 1)],
                  eyes_closed=[O[f'{n}_eyeC{sy}'] for sy in (-1, 1)])


def apply(t):
    sc = bpy.context.scene
    sc.frame_current = int(round(t * 30)) + 1
    props(t)
    ms = mom_state(t)
    place_cat('Mom', **ms)
    for i in range(5):
        st = kitten_state(i, t)
        place_cat(f'K{i}', **st)
    loc, tgt = cam_at(t)
    O['Cam'].location = loc
    O['CamTarget'].location = tgt
    bpy.context.view_layer.update()


def anchors(t):
    """named world points for the overlay (projected by the renderer)"""
    k0 = kitten_state(0, t)['pos']
    k3 = kitten_state(3, t)['pos']
    ms = mom_state(t)['pos']
    head = O['K1_head'].matrix_world.translation
    return {
        'drawer': (DX, DRY0 + 0.2, DRAWER_FLOOR + 0.18),
        'drawer_front': (DX, DRY0, DRAWER_FLOOR + 0.1),
        'kits_drawer': (DX - 0.03, DRY0 + 0.12, DRAWER_FLOOR + 0.05),
        'k0': (k0[0], k0[1], k0[2] + 0.06),
        'box': (BXc, BYc, 0.45),
        'box_mid': (BXc, BYc, 0.08),
        'door': (BXc, BYc - BD / 2, 0.16),
        'box_fl': (BXc - BW / 2, BYc - BD / 2, 0.33),
        'box_fr': (BXc + BW / 2, BYc - BD / 2, 0.33),
        'warm': (BXc - BW / 4, BYc - 0.1, 0.06),
        'cool': (BXc + BW / 4, BYc - 0.1, 0.06),
        'pad': (BXc - BW / 2 - 0.2, BYc - 0.12, 0.06),
        'mom': (ms[0], ms[1], ms[2] + 0.3),
        'food': (0.22, -0.24, 0.12),
        'water': (-0.02, -0.12, 0.1),
        'scale': (-0.2, 0.05, 0.22),
        'k3': (k3[0], k3[1], k3[2] + 0.1),
        'k1head': tuple(head),
        'litter': (1.02, -0.22, 0.12),
        'mush': (0.55, -0.2, 0.1),
        'pen': (0.55, 0.2, 0.5),
        'floor_c': (0.0, 0.0, 0.0),
    }
