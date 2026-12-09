"""Builds the toon 'baby chick brooder' scene, animates chicks/lamp/camera, saves scene.blend + anchors.json.
Run:  /opt/bvenv/bin/python scene.py"""
import bpy, math, json, os, random
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view

HERE = os.path.dirname(os.path.abspath(__file__))
TEX = os.path.join(HERE, 'tex')
FPS = 30
DUR = 24.69 + 0.8
NF = int(math.ceil(DUR * FPS))
RES = (1080, 1920)

bpy.ops.wm.read_factory_settings(use_empty=True)
S = bpy.context.scene
S.render.fps = FPS
S.frame_start, S.frame_end = 1, NF
S.render.resolution_x, S.render.resolution_y = RES
S.view_settings.view_transform = 'Standard'

COL_NOLINE = bpy.data.collections.new('NoLine')
S.collection.children.link(COL_NOLINE)


def hexc(h):
    h = h.lstrip('#')
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(((x + .055) / 1.055) ** 2.4 if x > .04045 else x / 12.92 for x in c)  # sRGB -> linear


_mats = {}


def mat(name, color=None, tex=None, scale=(1, 1, 1), emit=None, emit_strength=1.0):
    key = (name)
    if key in _mats:
        return _mats[key]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes['Principled BSDF']
    b.inputs['Roughness'].default_value = 1.0
    b.inputs['Specular IOR Level'].default_value = 0.0
    if color:
        b.inputs['Base Color'].default_value = (*hexc(color), 1)
    if tex:
        tc = nt.nodes.new('ShaderNodeTexCoord')
        mp = nt.nodes.new('ShaderNodeMapping')
        mp.inputs['Scale'].default_value = scale
        im = nt.nodes.new('ShaderNodeTexImage')
        im.image = bpy.data.images.load(os.path.join(TEX, tex))
        im.projection = 'BOX'
        im.projection_blend = 0.0
        nt.links.new(tc.outputs['Object'], mp.inputs['Vector'])
        nt.links.new(mp.outputs['Vector'], im.inputs['Vector'])
        nt.links.new(im.outputs['Color'], b.inputs['Base Color'])
    if emit:
        b.inputs['Emission Color'].default_value = (*hexc(emit), 1)
        b.inputs['Emission Strength'].default_value = emit_strength
    _mats[key] = m
    return m


def finish(o, m=None, noline=False, smooth=False, apply=True):
    if m:
        o.data.materials.clear()
        o.data.materials.append(m)
    if apply:
        bpy.context.view_layer.objects.active = o
        o.select_set(True)
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
        o.select_set(False)
    if smooth:
        for p in o.data.polygons:
            p.use_smooth = True
    if noline:
        for c in list(o.users_collection):
            c.objects.unlink(o)
        COL_NOLINE.objects.link(o)
    return o


def cube(name, loc, size, m, noline=False, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=rot)
    o = bpy.context.object
    o.name = name
    o.scale = size
    return finish(o, m, noline)


def cyl(name, loc, r, h, m, verts=32, noline=False, rot=(0, 0, 0), r2=None, smooth=True):
    if r2 is None:
        bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=h, location=loc, rotation=rot)
    else:
        bpy.ops.mesh.primitive_cone_add(vertices=verts, radius1=r, radius2=r2, depth=h, location=loc, rotation=rot)
    o = bpy.context.object
    o.name = name
    finish(o, m, noline, apply=False)
    if smooth:
        # smooth only side faces: mark by normal z
        for p in o.data.polygons:
            p.use_smooth = abs(p.normal.z) < .9
    return o


def sphere(name, loc, r, m, scale=(1, 1, 1), noline=False, seg=24):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=seg // 2, radius=r, location=loc)
    o = bpy.context.object
    o.name = name
    o.scale = scale
    return finish(o, m, noline, smooth=True)


def empty(name, loc=(0, 0, 0)):
    o = bpy.data.objects.new(name, None)
    o.location = loc
    S.collection.objects.link(o)
    return o


def parent(child, par):
    mw = child.matrix_world.copy()
    child.parent = par
    child.matrix_parent_inverse = par.matrix_world.inverted()
    child.matrix_world = mw


# ---------------------------------------------------------------- room
M_FLOOR = mat('floor', tex='floor.png', scale=(0.55, 0.55, 0.55))
M_WALL = mat('wall', tex='wall.png', scale=(0.5, 0.5, 0.5))
M_WALL2 = mat('wall2', color='#F3D7C6')
M_WHITE = mat('white', color='#F7F7F5')
M_WOOD = mat('wood', tex='wood.png', scale=(1 / 1.6, 1 / 1.6, 1 / 0.4))
M_WOODDARK = mat('wooddark', color='#D9AD72')
M_SHAV = mat('shavings', tex='shavings.png', scale=(1.2, 1.2, 1.2))

bpy.ops.mesh.primitive_plane_add(size=9, location=(0.6, -1.5, 0))
finish(bpy.context.object, M_FLOOR).name = 'Floor'
cube('BackWall', (0.6, 1.05, 1.3), (5.0, 0.1, 2.6), M_WALL)
cube('LeftWall', (-1.35, -1.5, 1.3), (0.1, 5.2, 2.6), M_WALL2)
cube('BaseB', (0.6, 0.98, 0.05), (5.0, 0.04, 0.1), M_WHITE)
cube('BaseL', (-1.28, -1.5, 0.05), (0.04, 5.0, 0.1), M_WHITE)
# window on back wall
cube('WinFrame', (0.75, 0.99, 1.35), (0.8, 0.03, 0.75), M_WHITE)
M_GLASS = mat('glass', color='#BFE4F4')
cube('WinGlassA', (0.56, 0.975, 1.35), (0.34, 0.01, 0.65), M_GLASS)
cube('WinGlassB', (0.94, 0.975, 1.35), (0.34, 0.01, 0.65), M_GLASS)
cube('WinSill', (0.75, 0.95, 0.95), (0.9, 0.1, 0.035), M_WHITE)
# plant on sill
M_POT = mat('pot', color='#E07A4F')
M_LEAF = mat('leaf', color='#6DBE6A')
cyl('Pot', (0.48, 0.94, 1.01), 0.055, 0.09, M_POT, r2=0.042)
for i, (dx, dz, sx) in enumerate([(-.03, .12, .8), (.03, .14, .9), (0, .18, 1)]):
    sphere(f'Leaf{i}', (0.48 + dx, 0.94, 0.98 + dz), 0.05, M_LEAF, scale=(sx * .7, .7, 1.3))
# shelf with towels on left wall
cube('Shelf', (-1.2, 0.35, 1.25), (0.22, 0.8, 0.03), M_WHITE)
cube('ShelfBr', (-1.27, 0.35, 1.18), (0.03, 0.03, 0.12), M_WHITE)
for i, (c, w) in enumerate([('#F2C94C', .2), ('#56B4A8', .19), ('#F09A8A', .2), ('#9BC4E8', .18)]):
    cube(f'Towel{i}', (-1.2, 0.2, 1.29 + i * 0.05), (w, 0.32, 0.048), mat(f'towel{i}', color=c))
for i, (c, h) in enumerate([('#E9564B', .2), ('#4B8BE9', .16), ('#F7F7F5', .22)]):
    cyl(f'Bottle{i}', (-1.18, 0.55 + i * 0.07, 1.265 + h / 2), 0.028, h, mat(f'bot{i}', color=c))

# ---------------------------------------------------------------- brooder box
BX, BY, BH, T = 1.05, 0.75, 0.3, 0.025
cube('BoxFloor', (0, 0, 0.01), (BX, BY, 0.02), M_WOODDARK)
cube('Shavings', (0, 0, 0.03), (BX - 2 * T, BY - 2 * T, 0.02), M_SHAV)
cube('WallF', (0, -BY / 2 + T / 2, BH / 2), (BX - 0.04, T, BH), M_WOOD)
cube('WallB', (0, BY / 2 - T / 2, BH / 2), (BX - 0.04, T, BH), M_WOOD)
cube('WallL', (-BX / 2 + T / 2, 0, BH / 2), (T, BY - 0.04, BH), M_WOOD)
cube('WallR', (BX / 2 - T / 2, 0, BH / 2), (T, BY - 0.04, BH), M_WOOD)
M_POST = mat('post', color='#E9C690')
for sx in (-1, 1):
    for sy in (-1, 1):
        cube(f'Post{sx}{sy}', (sx * (BX / 2 - 0.02), sy * (BY / 2 - 0.02), BH / 2 + 0.01), (0.045, 0.045, BH + 0.02), M_POST)
# thermometer strip on inner left wall
cube('Thermo', (-BX / 2 + T + 0.004, -0.12, 0.17), (0.006, 0.03, 0.16), M_WHITE)
cube('ThermoRed', (-BX / 2 + T + 0.008, -0.12, 0.14), (0.004, 0.008, 0.09), mat('red', color='#E2463A'))

# water dish with pebbles
DISH = (0.3, 0.16)
M_DISH = mat('dish', color='#E9EEF2')
M_WATER = mat('water', color='#8FCDF0')
cyl('Dish', (DISH[0], DISH[1], 0.052), 0.085, 0.026, M_DISH, verts=40, r2=0.07)
cyl('Water', (DISH[0], DISH[1], 0.0665), 0.072, 0.004, M_WATER, verts=40)
rp = random.Random(3)
for i in range(9):
    a = i / 9 * math.tau + rp.uniform(-.2, .2)
    rr = rp.uniform(0.0, 0.05) if i else 0
    g = rp.choice(['#9AA3AA', '#B9B2A8', '#7F8A93', '#C7C0B4'])
    sphere(f'Pebble{i}', (DISH[0] + rr * math.cos(a), DISH[1] + rr * math.sin(a), 0.068), 0.016, mat(f'peb{g}', color=g),
           scale=(1.1, 1, .55), seg=12)

# feeder trough
FEED = (0.12, -0.2)
M_FEEDER = mat('feeder', color='#E0503F')
cube('Feeder', (FEED[0], FEED[1], 0.055), (0.28, 0.07, 0.03), M_FEEDER)
cube('FeedCrumbs', (FEED[0], FEED[1], 0.071), (0.25, 0.05, 0.004), mat('crumb', color='#E8B44A'), noline=True)
cube('FeederRidge', (FEED[0], FEED[1], 0.09), (0.28, 0.012, 0.012), M_FEEDER)
for sx in (-1, 1):
    cube(f'FeederEnd{sx}', (FEED[0] + sx * 0.135, FEED[1], 0.075), (0.01, 0.07, 0.03), M_FEEDER)

# feed bag on floor
M_BAG = mat('bag', tex='feedbag.png', scale=(1 / 0.3, 1 / 0.3, 1 / 0.4))
bpy.ops.mesh.primitive_cube_add(size=1, location=(0.85, 0.7, 0.2), rotation=(0, 0, math.radians(-12)))
bag = bpy.context.object
bag.name = 'FeedBag'
bag.scale = (0.3, 0.14, 0.4)
finish(bag, M_BAG)
bv = bag.modifiers.new('bev', 'BEVEL')
bv.width, bv.segments = 0.02, 3
cube('BagTop', (0.85, 0.7, 0.41), (0.29, 0.05, 0.03), mat('bagtop', color='#D6604A'), rot=(0, 0, math.radians(-12)))

# ---------------------------------------------------------------- heat lamp (rig slides up the pole)
POLE = (-0.72, 0.52)
LAMPXY = (-0.27, 0.06)
M_LAMPMETAL = mat('lampmetal', color='#3F4650')
M_SHADE = mat('shade', color='#E2583E')
cyl('LampBase', (POLE[0], POLE[1], 0.012), 0.13, 0.024, M_LAMPMETAL, verts=40)
cyl('LampPole', (POLE[0], POLE[1], 0.75), 0.012, 1.5, M_LAMPMETAL, verts=16)
rig = empty('LampRig', (0, 0, 0))
arm_len = math.dist(POLE, LAMPXY)
ang = math.atan2(LAMPXY[1] - POLE[1], LAMPXY[0] - POLE[0])
H0 = 0.98
mid = ((POLE[0] + LAMPXY[0]) / 2, (POLE[1] + LAMPXY[1]) / 2, H0)
arm = cyl('LampArm', mid, 0.01, arm_len, M_LAMPMETAL, verts=16, rot=(0, math.pi / 2, ang))
clamp = cyl('LampClamp', (POLE[0], POLE[1], H0), 0.022, 0.05, M_LAMPMETAL, verts=16)
cord = cyl('LampCord', (LAMPXY[0], LAMPXY[1], H0 - 0.1), 0.006, 0.2, M_LAMPMETAL, verts=12)
shade = cyl('LampShade', (LAMPXY[0], LAMPXY[1], H0 - 0.25), 0.13, 0.13, M_SHADE, verts=40, r2=0.045)
shade_top = cyl('LampCap', (LAMPXY[0], LAMPXY[1], H0 - 0.18), 0.045, 0.03, M_SHADE, verts=24)
M_BULB = mat('bulb', color='#FFB347', emit='#FF8A3D', emit_strength=1.0)
bulb = sphere('Bulb', (LAMPXY[0], LAMPXY[1], H0 - 0.3), 0.05, M_BULB, noline=True)
M_GLOW = mat('glow', color='#FFD79A')
glow = cyl('Glow', (LAMPXY[0], LAMPXY[1], 0.0405), 0.2, 0.001, M_GLOW, verts=48, noline=True)
glow2 = cyl('Glow2', (LAMPXY[0], LAMPXY[1], 0.041), 0.12, 0.001, mat('glow2', color='#FFC77A'), verts=48, noline=True)
for o in (arm, clamp, cord, shade, shade_top, bulb):
    parent(o, rig)
glow_rig = empty('GlowRig', (LAMPXY[0], LAMPXY[1], 0.0))
for o in (glow, glow2):
    parent(o, glow_rig)

# lamp enters at "Hang" (8.66 s): drops from above, settles; rises at "raise the lamp" (21.1 s)
def lamp_h(t):
    def ease(x):
        x = min(1, max(0, x))
        return x * x * (3 - 2 * x)
    def back(x):  # overshoot settle
        x = min(1, max(0, x))
        c = 1.6
        return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2
    z = 0.0
    z = 0.45 * (1 - back((t - 8.5) / 0.6))
    z += 0.13 * ease((t - 21.05) / 0.9)
    return z


def glow_s(t):
    x = min(1, max(0, (t - 8.9) / 0.4))
    base = x * x * (3 - 2 * x)
    y = min(1, max(0, (t - 21.1) / 0.9))
    return base * (1 + 0.22 * y * y * (3 - 2 * y))


for f in range(1, NF + 1):
    t = (f - 1) / FPS
    rig.location.z = lamp_h(t)
    rig.keyframe_insert('location', index=2, frame=f)
    s = max(glow_s(t), 0.001)
    glow_rig.scale = (s, s, 1)
    glow_rig.keyframe_insert('scale', frame=f)
f_show = int(8.5 * FPS) + 1
for o in (arm, clamp, cord, shade, shade_top, bulb, glow, glow2):
    o.hide_render = True
    o.keyframe_insert('hide_render', frame=1)
    o.hide_render = False
    o.keyframe_insert('hide_render', frame=f_show)

# ---------------------------------------------------------------- chicks
M_EYE = mat('eye', color='#1E1A1A')
M_BEAK = mat('beak', color='#F39A3A')
M_LEG = mat('leg', color='#F0A04B')
M_CHEEK = mat('cheek', color='#F7A9A0')


def make_chick(name, body_hex, wing_hex):
    root = empty(name)
    mb = mat('chick_' + body_hex, color=body_hex)
    mw = mat('wing_' + wing_hex, color=wing_hex)
    body = sphere(name + '_body', (0, 0, 0.042), 0.04, mb, scale=(1.15, 0.95, 0.92))
    tail = sphere(name + '_tail', (-0.042, 0, 0.055), 0.014, mb, scale=(1.2, 0.8, 0.8), seg=12)
    wl = sphere(name + '_wingL', (-0.004, 0.036, 0.045), 0.022, mw, scale=(1.2, 0.35, 0.8), seg=16)
    wr = sphere(name + '_wingR', (-0.004, -0.036, 0.045), 0.022, mw, scale=(1.2, 0.35, 0.8), seg=16)
    for o in (body, tail, wl, wr):
        parent(o, root)
    for sy in (-1, 1):
        lg = cyl(name + f'_leg{sy}', (0.004, sy * 0.014, 0.008), 0.004, 0.018, M_LEG, verts=8)
        ft = cube(name + f'_foot{sy}', (0.012, sy * 0.014, 0.0015), (0.02, 0.012, 0.003), M_LEG)
        parent(lg, root)
        parent(ft, root)
    neck = empty(name + '_neck', (0.03, 0, 0.065))
    parent(neck, root)
    head = sphere(name + '_head', (0.045, 0, 0.088), 0.03, mb)
    beak = cyl(name + '_beak', (0.078, 0, 0.086), 0.009, 0.018, M_BEAK, verts=12, r2=0.0, rot=(0, math.pi / 2, 0))
    tuft = sphere(name + '_tuft', (0.04, 0, 0.12), 0.01, mb, scale=(1.4, 0.6, 1), seg=12)
    parts = [head, beak, tuft]
    for sy in (-1, 1):
        e = sphere(name + f'_eye{sy}', (0.064, sy * 0.018, 0.096), 0.0055, M_EYE, seg=12, noline=True)
        ck = sphere(name + f'_cheek{sy}', (0.06, sy * 0.022, 0.082), 0.006, M_CHEEK, scale=(1, .4, .7), seg=10, noline=True)
        parts += [e, ck]
    for o in parts:
        parent(o, neck)
    return root, neck, (wl, wr)


def sstep(x):
    x = min(1, max(0, x))
    return x * x * (3 - 2 * x)


# behaviour: list of (t, x, y). Between keys with different positions the chick walks (smooth);
# 'peck' = pecking rate when idle (0 = sleepy), yaw0 initial heading (deg)
CHICKS = [
    dict(n='C1', body='#F7D44C', wing='#EFC23A', yaw0=20, peck=1.0, keys=[
        (0, -0.26, 0.02), (2.0, -0.26, 0.02), (3.0, -0.12, -0.06), (9.0, -0.12, -0.06), (10.0, -0.22, 0.0), (13.3, -0.22, 0.0),
        (14.8, 0.08, -0.04), (16.2, 0.08, -0.04), (17.0, 0.19, 0.12), (20.2, 0.19, 0.12), (21.6, 0.0, 0.02)]),
    dict(n='C2', body='#F3E3A8', wing='#E6D08A', yaw0=200, peck=0.0, keys=[(0, -0.33, 0.13), (21.4, -0.33, 0.13), (22.6, -0.2, 0.2)]),
    dict(n='C3', body='#B47A45', wing='#8E5A2E', yaw0=-80, peck=1.3, keys=[
        (0, -0.02, -0.13), (15.8, -0.02, -0.13), (16.8, 0.37, 0.27), (24, 0.37, 0.27)]),
    dict(n='C4', body='#F9DA5A', wing='#EFC23A', yaw0=60, peck=0.8, keys=[
        (0, -0.12, -0.2), (1.0, -0.12, -0.2), (2.4, 0.15, 0.02), (4.0, 0.15, 0.02), (5.4, -0.18, 0.18), (12.9, -0.18, 0.18),
        (14.6, 0.32, -0.06), (17.4, 0.32, -0.06), (18.4, 0.42, 0.08), (24, 0.42, 0.08)]),
    dict(n='C5', body='#F7D44C', wing='#EBBE34', yaw0=-90, peck=1.6, keys=[
        (0, 0.24, -0.11), (24, 0.24, -0.11)]),
    dict(n='C6', body='#F3E3A8', wing='#E6D08A', yaw0=150, peck=0.5, keys=[
        (0, -0.36, -0.1), (13.6, -0.36, -0.1), (15.2, -0.05, 0.22), (24, -0.05, 0.22)]),
]


def chick_state(c, t):
    k = c['keys']
    if t <= k[0][0]:
        return k[0][1], k[0][2], False
    for (t0, x0, y0), (t1, x1, y1) in zip(k, k[1:]):
        if t0 <= t <= t1:
            if (x0, y0) == (x1, y1):
                return x0, y0, False
            u = sstep((t - t0) / (t1 - t0))
            return x0 + (x1 - x0) * u, y0 + (y1 - y0) * u, True
    return k[-1][1], k[-1][2], False


rng = random.Random(11)
for c in CHICKS:
    root, neck, wings = make_chick(c['n'], c['body'], c['wing'])
    c['root'] = root
    yaw = math.radians(c['yaw0'])
    phase = rng.uniform(0, 3)
    px, py, _ = chick_state(c, 0)
    for f in range(1, NF + 1):
        t = (f - 1) / FPS
        x, y, moving = chick_state(c, t)
        nx, ny, _ = chick_state(c, t + 1 / FPS)
        if math.hypot(nx - x, ny - y) > 1e-4:
            target = math.atan2(ny - y, nx - x)
            d = (target - yaw + math.pi) % math.tau - math.pi
            yaw += d * 0.35
        z = 0.04
        pitch_body = 0
        if moving:
            z += 0.008 * abs(math.sin(t * math.pi * 7 + phase))
        root.location = (x, y, z)
        root.rotation_euler = (0, pitch_body, yaw)
        root.keyframe_insert('location', frame=f)
        root.keyframe_insert('rotation_euler', frame=f)
        # head: peck when idle
        hp = 0.0
        if not moving and c['peck'] > 0:
            per = 1.6 / c['peck']
            u = ((t + phase) % per) / per
            if u < 0.22:
                hp = math.sin(u / 0.22 * math.pi) * math.radians(50)
        elif not moving and c['peck'] == 0:
            hp = math.radians(12) + math.radians(3) * math.sin(t * 2)  # sleepy nod
        neck.rotation_euler = (0, hp, 0.15 * math.sin(t * 1.3 + phase) if not moving else 0)
        neck.keyframe_insert('rotation_euler', frame=f)
        for i, w in enumerate(wings):
            flap = math.radians(18) * abs(math.sin(t * 12 + phase)) if moving else 0
            w.rotation_euler = ((1 if i == 0 else -1) * flap, 0, 0)
            w.keyframe_insert('rotation_euler', frame=f)

# ---------------------------------------------------------------- lights / world
bpy.ops.object.light_add(type='SUN', rotation=(math.radians(38), math.radians(-18), math.radians(-35)))
sun = bpy.context.object
sun.data.energy = 3.0
sun.data.angle = math.radians(1.5)
w = bpy.data.worlds.new('W')
S.world = w
w.use_nodes = True
w.node_tree.nodes['Background'].inputs[1].default_value = 0.0

# ---------------------------------------------------------------- camera (smooth continuous moves)
cam_d = bpy.data.cameras.new('Cam')
cam_d.lens = 30
cam_d.sensor_fit = 'VERTICAL'
cam_d.sensor_height = 36
cam = bpy.data.objects.new('Cam', cam_d)
S.collection.objects.link(cam)
S.camera = cam
tgt = empty('CamTarget')
tc = cam.constraints.new('TRACK_TO')
tc.target = tgt
tc.track_axis, tc.up_axis = 'TRACK_NEGATIVE_Z', 'UP_Y'

# (time, cam location, target, lens)
SHOTS = [
    (0.0, (1.02, -1.28, 1.5), (0.0, 0.03, 0.06), 30),
    (3.6, (0.92, -1.15, 1.32), (0.0, 0.0, 0.06), 30),
    (8.2, (0.55, -1.5, 1.4), (0.0, 0.0, 0.1), 30),
    (9.3, (0.32, -1.0, 1.3), (-0.28, 0.08, 0.32), 30),
    (12.8, (0.2, -0.88, 1.22), (-0.27, 0.07, 0.28), 30),
    (13.5, (0.06, -0.62, 1.5), (0.02, 0.03, 0.03), 30),
    (15.6, (0.08, -0.56, 1.42), (0.04, 0.03, 0.03), 30),
    (16.5, (0.55, -0.3, 0.62), (0.3, 0.16, 0.05), 30),
    (19.8, (0.52, -0.26, 0.56), (0.3, 0.16, 0.05), 30),
    (20.8, (0.9, -1.45, 1.25), (-0.15, 0.05, 0.42), 30),
    (25.5, (1.05, -1.65, 1.35), (-0.12, 0.03, 0.4), 30),
]


def cam_at(t):
    if t <= SHOTS[0][0]:
        return SHOTS[0]
    for a, b in zip(SHOTS, SHOTS[1:]):
        if a[0] <= t <= b[0]:
            u = (t - a[0]) / (b[0] - a[0])
            u = u * u * (3 - 2 * u)
            u = 0.5 * u + 0.5 * (u * u * (3 - 2 * u))
            L = [a[1][i] + (b[1][i] - a[1][i]) * u for i in range(3)]
            T_ = [a[2][i] + (b[2][i] - a[2][i]) * u for i in range(3)]
            return t, L, T_, a[3] + (b[3] - a[3]) * u
    return SHOTS[-1]


for f in range(1, NF + 1):
    t = (f - 1) / FPS
    _, L, T_, lens = cam_at(t)
    cam.location = L
    tgt.location = T_
    cam_d.lens = lens
    cam.keyframe_insert('location', frame=f)
    tgt.keyframe_insert('location', frame=f)
    cam_d.keyframe_insert('lens', frame=f)

# ---------------------------------------------------------------- render setup (Cycles + toon compositing + Freestyle)
S.render.engine = 'CYCLES'
S.cycles.samples = 3
S.cycles.use_denoising = False
S.cycles.max_bounces = 0
S.cycles.diffuse_bounces = 0
S.cycles.device = 'CPU'
S.render.film_transparent = False
vl = S.view_layers[0]
vl.use_pass_diffuse_color = True
vl.use_pass_diffuse_direct = True
vl.use_pass_emit = True
S.render.use_freestyle = True
S.render.line_thickness_mode = 'ABSOLUTE'
fs = vl.freestyle_settings
fs.as_render_pass = True
fs.crease_angle = math.radians(134)
ls = fs.linesets[0] if len(fs.linesets) else fs.linesets.new('L')
ls.select_by_visibility = True
ls.select_by_edge_types = True
ls.select_silhouette = True
ls.select_border = True
ls.select_crease = True
ls.select_by_collection = True
ls.collection = COL_NOLINE
ls.collection_negation = 'EXCLUSIVE'
ls.linestyle = bpy.data.linestyles.new('LS')
ls.linestyle.color = hexc('#1B1717')
ls.linestyle.thickness = 3.0

g = bpy.data.node_groups.new('Toon', 'CompositorNodeTree')
S.compositing_node_group = g
g.interface.new_socket('Image', in_out='OUTPUT', socket_type='NodeSocketColor')
N, Lk = g.nodes, g.links
rl = N.new('CompositorNodeRLayers')
bw = N.new('CompositorNodeRGBToBW')
Lk.new(rl.outputs['Diffuse Direct'], bw.inputs[0])
gt = N.new('ShaderNodeMath')
gt.operation = 'GREATER_THAN'
gt.inputs[1].default_value = 0.1
Lk.new(bw.outputs[0], gt.inputs[0])
ma = N.new('ShaderNodeMath')
ma.operation = 'MULTIPLY_ADD'
ma.inputs[1].default_value = 0.16
ma.inputs[2].default_value = 0.84
Lk.new(gt.outputs[0], ma.inputs[0])
mx = N.new('ShaderNodeMix')
mx.data_type, mx.blend_type = 'RGBA', 'MULTIPLY'
mx.inputs[0].default_value = 1
Lk.new(rl.outputs['Diffuse Color'], mx.inputs[6])
Lk.new(ma.outputs[0], mx.inputs[7])
ad = N.new('ShaderNodeMix')
ad.data_type, ad.blend_type = 'RGBA', 'ADD'
ad.inputs[0].default_value = 1
Lk.new(mx.outputs[2], ad.inputs[6])
Lk.new(rl.outputs['Emission'], ad.inputs[7])
ao = N.new('CompositorNodeAlphaOver')
Lk.new(ad.outputs[2], ao.inputs['Background'])
Lk.new(rl.outputs['Freestyle'], ao.inputs['Foreground'])
out = N.new('NodeGroupOutput')
Lk.new(ao.outputs[0], out.inputs[0])

S.render.image_settings.file_format = 'PNG'
S.render.filepath = os.path.join(HERE, 'frames', 'f_')

# ---------------------------------------------------------------- anchors for 2D overlays
ANCH = {
    'box_fl': lambda f: Vector((-BX / 2, -BY / 2, BH + 0.01)),
    'box_fr': lambda f: Vector((BX / 2, -BY / 2, BH + 0.01)),
    'box_top': lambda f: Vector((0, BY / 2, BH + 0.08)),
    'lamp': lambda f: Vector((LAMPXY[0], LAMPXY[1], H0 - 0.18 + lamp_h((f - 1) / FPS))),
    'glow': lambda f: Vector((LAMPXY[0], LAMPXY[1], 0.05)),
    'cool': lambda f: Vector((0.3, -0.08, 0.05)),
    'dish': lambda f: Vector((DISH[0], DISH[1], 0.075)),
}
anchors = {}
for f in range(1, NF + 1):
    S.frame_set(f)
    d = {}
    for k, fn in ANCH.items():
        v = world_to_camera_view(S, cam, fn(f))
        d[k] = [round(v.x * RES[0], 1), round((1 - v.y) * RES[1], 1), round(v.z, 3)]
    anchors[f] = d
json.dump(dict(fps=FPS, nf=NF, anchors=anchors), open(os.path.join(HERE, 'anchors.json'), 'w'))
S.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, 'scene.blend'))
print('SCENE OK frames', NF)
