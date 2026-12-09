"""Builds the static kitten-story world (room, dresser, nesting box, props, mom cat + 5 kittens rigs)
and the toon render setup. Animation is applied per frame by anim.py.  Run: /opt/bvenv/bin/python build.py"""
import bpy, math, os, random, json

HERE = os.path.dirname(os.path.abspath(__file__))
TEX = os.path.join(HERE, 'tex')
bpy.ops.wm.read_factory_settings(use_empty=True)
S = bpy.context.scene
S.render.fps = 30
S.render.resolution_x, S.render.resolution_y = 1080, 1920
S.view_settings.view_transform = 'Standard'
NOLINE = bpy.data.collections.new('NoLine')
S.collection.children.link(NOLINE)


def hexc(h):
    h = h.lstrip('#')
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(((x + .055) / 1.055) ** 2.4 if x > .04045 else x / 12.92 for x in c)


_M = {}


def mat(name, color=None, tex=None, scale=1.0, emit=None):
    if name in _M:
        return _M[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes['Principled BSDF']
    b.inputs['Roughness'].default_value = 1
    b.inputs['Specular IOR Level'].default_value = 0
    if color:
        b.inputs['Base Color'].default_value = (*hexc(color), 1)
    if tex:
        tc = nt.nodes.new('ShaderNodeTexCoord')
        mp = nt.nodes.new('ShaderNodeMapping')
        mp.inputs['Scale'].default_value = scale if isinstance(scale, tuple) else (scale,) * 3
        im = nt.nodes.new('ShaderNodeTexImage')
        im.image = bpy.data.images.load(os.path.join(TEX, tex))
        im.projection = 'BOX'
        nt.links.new(tc.outputs['Object'], mp.inputs['Vector'])
        nt.links.new(mp.outputs['Vector'], im.inputs['Vector'])
        nt.links.new(im.outputs['Color'], b.inputs['Base Color'])
    if emit:
        b.inputs['Emission Color'].default_value = (*hexc(emit), 1)
        b.inputs['Emission Strength'].default_value = 1
    _M[name] = m
    return m


def _fin(o, m, noline=False, smooth=False, apply=True):
    if m:
        o.data.materials.append(m)
    if apply:
        bpy.context.view_layer.objects.active = o
        for x in bpy.context.selected_objects:
            x.select_set(False)
        o.select_set(True)
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
        o.select_set(False)
    if smooth:
        for p in o.data.polygons:
            p.use_smooth = True
    if noline:
        for c in list(o.users_collection):
            c.objects.unlink(o)
        NOLINE.objects.link(o)
    return o


def cube(n, loc, size, m, noline=False, rot=(0, 0, 0), par=None, bevel=0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=rot)
    o = bpy.context.object
    o.name = n
    o.scale = size
    _fin(o, m, noline)
    if bevel:
        b = o.modifiers.new('b', 'BEVEL')
        b.width, b.segments = bevel, 2
    if par:
        parent(o, par)
    return o


def cyl(n, loc, r, h, m, verts=32, rot=(0, 0, 0), r2=None, noline=False, par=None, scale=None):
    if r2 is None:
        bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=h, location=loc, rotation=rot)
    else:
        bpy.ops.mesh.primitive_cone_add(vertices=verts, radius1=r, radius2=r2, depth=h, location=loc, rotation=rot)
    o = bpy.context.object
    o.name = n
    if scale:
        o.scale = scale
    _fin(o, m, noline, apply=bool(scale))
    for p in o.data.polygons:
        p.use_smooth = abs(p.normal.z) < .9 if not scale else True
    if par:
        parent(o, par)
    return o


def sph(n, loc, r, m, scale=(1, 1, 1), noline=False, seg=24, par=None):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=max(8, seg // 2), radius=r, location=loc)
    o = bpy.context.object
    o.name = n
    o.scale = scale
    _fin(o, m, noline, smooth=True)
    if par:
        parent(o, par)
    return o


def empty(n, loc=(0, 0, 0), par=None):
    o = bpy.data.objects.new(n, None)
    o.location = loc
    S.collection.objects.link(o)
    if par:
        bpy.context.view_layer.update()
        parent(o, par)
    return o


def parent(c, p):
    mw = c.matrix_world.copy()
    c.parent = p
    c.matrix_parent_inverse = p.matrix_world.inverted()
    c.matrix_world = mw


# =============================================================== ROOM
M_FLOOR = mat('floor', tex='floor.png', scale=0.55)
M_WALLB = mat('wallB', tex='wall.png', scale=0.5)
M_WALLL = mat('wallL', color='#F4DCC8')
M_WHITE = mat('white', color='#F7F6F2')
bpy.ops.mesh.primitive_plane_add(size=10, location=(0.3, -2.5, 0))
_fin(bpy.context.object, M_FLOOR).name = 'Floor'
cube('WallBack', (0.3, 1.25, 1.4), (6, 0.1, 2.8), M_WALLB)
cube('WallLeft', (-1.75, -2.0, 1.4), (0.1, 6.5, 2.8), M_WALLL)
cube('BaseBack', (0.3, 1.18, 0.05), (6, 0.04, 0.1), M_WHITE)
cube('BaseLeft', (-1.68, -2.0, 0.05), (0.04, 6.4, 0.1), M_WHITE)
# window with curtains on left wall
cube('WinFrame', (-1.69, -0.2, 1.35), (0.03, 0.75, 0.85), M_WHITE)
cube('WinGlass', (-1.675, -0.2, 1.35), (0.01, 0.65, 0.75), mat('glass', color='#BFE4F4'))
cube('WinBar', (-1.665, -0.2, 1.35), (0.01, 0.03, 0.75), M_WHITE)
for s in (-1, 1):
    cube(f'Curtain{s}', (-1.64, -0.2 + s * 0.45, 1.3), (0.04, 0.2, 1.05), mat('curtain', color='#F2B8A0'), bevel=0.01)
cube('CurtainRod', (-1.62, -0.2, 1.86), (0.02, 1.25, 0.02), mat('rod', color='#8C6A4E'))
# picture frame on back wall + shelf (mom jumps from here)
cube('Frame', (0.55, 1.19, 1.55), (0.42, 0.03, 0.32), mat('frame', color='#8C6A4E'))
cube('FramePic', (0.55, 1.175, 1.55), (0.34, 0.01, 0.24), mat('pic', color='#9DD2E6'))
sph('PicSun', (0.66, 1.165, 1.6), 0.04, mat('sun', color='#F7D44C'), scale=(1, .2, 1), noline=True)
cube('PicHill', (0.5, 1.165, 1.47), (0.3, 0.01, 0.07), mat('hill', color='#8CC97A'), noline=True)
cube('Shelf', (-0.6, 1.07, 1.45), (0.7, 0.24, 0.03), M_WHITE)
for i, (c, h) in enumerate([('#E9564B', .2), ('#4B8BE9', .24), ('#F2C94C', .18), ('#56B4A8', .22)]):
    cube(f'Book{i}', (-0.88 + i * 0.045, 1.1, 1.465 + h / 2), (0.04, 0.16, h), mat(f'book{i}', color=c))
cyl('ShelfPot', (-0.4, 1.08, 1.52), 0.05, 0.11, mat('pot', color='#E07A4F'), r2=0.04)
for i, (dx, dz) in enumerate([(-.03, .1), (.03, .12), (0, .16)]):
    sph(f'ShelfLeaf{i}', (-0.4 + dx, 1.08, 1.5 + dz), 0.045, mat('leaf', color='#6DBE6A'), scale=(.7, .7, 1.3))
# floor plant in corner
cyl('PlantPot', (-1.45, 0.95, 0.16), 0.14, 0.32, mat('pot2', color='#F0EDE6'), r2=0.11)
for i in range(6):
    a = i / 6 * math.tau
    sph(f'PlantLeaf{i}', (-1.45 + 0.1 * math.cos(a), 0.95 + 0.1 * math.sin(a), 0.5 + 0.08 * (i % 2)), 0.09,
        mat('leaf2', color='#5FB36B'), scale=(.6, .6, 1.5))
# rug


# =============================================================== DRESSER (middle drawer open)
DX, DW, DD, DH = -0.6, 0.9, 0.45, 0.82
DFRONT = 1.2 - DD
M_DRESS = mat('dresser', color='#F2ECE2')
M_KNOB = mat('knob', color='#B9875A')
M_DRAWIN = mat('drawerin', tex='wood.png', scale=(1 / 1.2, 1 / 1.2, 1 / 0.3))
cube('DresserTop', (DX, 1.2 - DD / 2, DH - 0.02), (DW + 0.04, DD + 0.03, 0.04), M_DRESS)
cube('DresserL', (DX - DW / 2 + 0.02, 1.2 - DD / 2, DH / 2), (0.04, DD, DH), M_DRESS)
cube('DresserR', (DX + DW / 2 - 0.02, 1.2 - DD / 2, DH / 2), (0.04, DD, DH), M_DRESS)
cube('DresserBase', (DX, 1.2 - DD / 2, 0.03), (DW, DD, 0.06), mat('dbase', color='#D9D1C4'))
cube('DresserBack', (DX, 1.19, DH / 2), (DW, 0.02, DH), M_DRESS)
for i, z in enumerate((0.07, 0.57)):  # closed drawers (bottom, top)
    cube(f'DrawerFront{i}', (DX, DFRONT + 0.01, z + 0.11), (DW - 0.1, 0.03, 0.22), M_DRESS)
    sph(f'DrawerKnob{i}', (DX, DFRONT - 0.015, z + 0.12), 0.022, M_KNOB, scale=(1, .7, 1))
# middle drawer, pulled out OPEN by 0.42
OPEN = 0.42
DZ0 = 0.31   # drawer bottom
DRY0 = DFRONT - OPEN  # front panel y
cube('DrawerFrontM', (DX, DRY0 - 0.0, DZ0 + 0.075), (DW - 0.1, 0.03, 0.15), M_DRESS)
sph('DrawerKnobM', (DX, DRY0 - 0.025, DZ0 + 0.08), 0.022, M_KNOB, scale=(1, .7, 1))
cube('DrawerBottom', (DX, DRY0 + 0.22, DZ0 + 0.01), (DW - 0.14, 0.44, 0.02), M_DRAWIN)
for s in (-1, 1):
    cube(f'DrawerSide{s}', (DX + s * (DW / 2 - 0.08), DRY0 + 0.22, DZ0 + 0.065), (0.02, 0.44, 0.13), M_DRAWIN)
# soft cloth in drawer (old t-shirt)
cube('DrawerCloth', (DX, DRY0 + 0.21, DZ0 + 0.03), (DW - 0.2, 0.38, 0.02), mat('shirt', color='#B9C7E6'), bevel=0.01)
DRAWER_FLOOR = DZ0 + 0.04

# =============================================================== NESTING BOX (built piece by piece)
BXc, BYc = 0.55, 0.38
BW, BD, BH, T = 0.84, 0.62, 0.30, 0.025
DOOR_W, DOOR_H = 0.26, 0.11
M_WOOD = mat('wood', tex='wood.png', scale=(1 / 1.6, 1 / 1.6, 1 / 0.4))
M_PLY = mat('ply', color='#E6C28E')


def rig(name, loc):
    return empty('Rig_' + name, loc)


R = {}
R['base'] = rig('base', (BXc, BYc, 0))
cube('BoxBase', (BXc, BYc, 0.015), (BW, BD, 0.03), M_PLY, par=R['base'])
R['wallB'] = rig('wallB', (BXc, BYc + BD / 2 - T / 2, 0.03))
cube('BoxWallB', (BXc, BYc + BD / 2 - T / 2, 0.03 + BH / 2), (BW, T, BH), M_WOOD, par=R['wallB'])
R['wallL'] = rig('wallL', (BXc - BW / 2 + T / 2, BYc, 0.03))
cube('BoxWallL', (BXc - BW / 2 + T / 2, BYc, 0.03 + BH / 2), (T, BD - 2 * T, BH), M_WOOD, par=R['wallL'])
R['wallR'] = rig('wallR', (BXc + BW / 2 - T / 2, BYc, 0.03))
cube('BoxWallR', (BXc + BW / 2 - T / 2, BYc, 0.03 + BH / 2), (T, BD - 2 * T, BH), M_WOOD, par=R['wallR'])
R['wallF'] = rig('wallF', (BXc, BYc - BD / 2 + T / 2, 0.03))
fy = BYc - BD / 2 + T / 2
seg = (BW - DOOR_W) / 2
for s in (-1, 1):
    cube(f'BoxWallF{s}', (BXc + s * (DOOR_W / 2 + seg / 2), fy, 0.03 + BH / 2), (seg, T, BH), M_WOOD, par=R['wallF'])
cube('BoxSill', (BXc, fy, 0.03 + DOOR_H / 2), (DOOR_W, T, DOOR_H), M_WOOD, par=R['wallF'])
BED_Z = 0.03
# bedding variants
R['towel'] = rig('towel', (BXc, BYc, BED_Z))
cube('Towel', (BXc, BYc, BED_Z + 0.012), (BW - 2 * T - 0.01, BD - 2 * T - 0.01, 0.024), mat('towel', tex='towel.png', scale=1.4),
     bevel=0.008, par=R['towel'])
R['fleece2'] = rig('fleece2', (BXc, BYc, BED_Z))
cube('Fleece2', (BXc, BYc, BED_Z + 0.01), (BW - 2 * T - 0.01, BD - 2 * T - 0.01, 0.02), mat('fleece2', tex='fleece2.png'),
     bevel=0.006, par=R['fleece2'])
R['fleece'] = rig('fleece', (BXc, BYc, BED_Z + 0.02))
cube('Fleece', (BXc - 0.012, BYc - 0.012, BED_Z + 0.033), (BW - 2 * T - 0.04, BD - 2 * T - 0.04, 0.026), mat('fleece', tex='fleece.png', scale=1.6),
     bevel=0.008, par=R['fleece'])
BED_TOP = BED_Z + 0.046
# warm zone glow (left half) + heating pad sliding in from the left
R['warm'] = rig('warm', (BXc - BW / 4, BYc, BED_TOP + 0.001))
cube('WarmZone', (BXc - BW / 4 + 0.01, BYc, BED_TOP + 0.002), (BW / 2 - 0.06, BD - 0.1, 0.001), mat('warmz', color='#FBC58A'), noline=True,
     par=R['warm'], bevel=0)
R['pad'] = rig('pad', (BXc - BW / 4, BYc, 0))
cube('HeatPad', (BXc - BW / 4 - 0.05, BYc, 0.008), (BW / 2 + 0.08, BD - 0.12, 0.016), mat('pad', color='#9AA4B5'), par=R['pad'], bevel=0.005)
cube('HeatPadCtl', (BXc - BW / 2 - 0.2, BYc - 0.12, 0.02), (0.09, 0.06, 0.04), mat('padctl', color='#4A5160'), par=R['pad'], bevel=0.008)
sph('HeatPadLed', (BXc - BW / 2 - 0.2, BYc - 0.15, 0.03), 0.01, mat('led', color='#FF9A3D', emit='#FF9A3D'), par=R['pad'], noline=True)
cube('HeatPadCord', (BXc - BW / 2 - 0.11, BYc - 0.06, 0.006), (0.16, 0.012, 0.012), mat('cord', color='#3A3F4A'), par=R['pad'],
     rot=(0, 0, math.radians(-35)))

# =============================================================== OTHER PROPS
M_BOWL = mat('bowl', color='#F0F3F6')
R['food'] = rig('food', (0.18, -0.2, 0))
cyl('FoodBowl', (0.18, -0.2, 0.025), 0.075, 0.05, mat('bowlR', color='#E85B4B'), r2=0.06, par=R['food'])
cyl('FoodIn', (0.18, -0.2, 0.051), 0.058, 0.004, mat('kibble', color='#B5763F'), par=R['food'], noline=True)
cyl('FoodCan', (0.31, -0.28, 0.055), 0.04, 0.11, mat('can', tex='can.png', scale=(1 / 0.12,) * 3), par=R['food'])
R['water'] = rig('water', (-0.02, -0.12, 0))
cyl('WaterBowl', (-0.02, -0.12, 0.025), 0.075, 0.05, mat('bowlB', color='#5B9BE8'), r2=0.06, par=R['water'])
cyl('WaterIn', (-0.02, -0.12, 0.051), 0.058, 0.004, mat('water', color='#A6DAF5'), par=R['water'], noline=True)
# kitchen scale
R['scale'] = rig('scale', (-0.2, 0.05, 0))
cube('ScaleBody', (-0.2, 0.05, 0.03), (0.22, 0.2, 0.06), M_WHITE, par=R['scale'], bevel=0.015)
cube('ScaleLCD', (-0.2, -0.051, 0.032), (0.1, 0.004, 0.03), mat('lcd', color='#B9E3C6'), par=R['scale'])
cyl('ScaleDish', (-0.2, 0.06, 0.07), 0.1, 0.02, mat('dish', color='#5CC5B4'), r2=0.085, par=R['scale'])
# litter tray
R['litter'] = rig('litter', (1.02, -0.22, 0))
cube('LitterTray', (1.02, -0.22, 0.03), (0.34, 0.26, 0.06), mat('tray', color='#7BC6A4'), par=R['litter'], bevel=0.01)
cube('LitterSand', (1.02, -0.22, 0.058), (0.3, 0.22, 0.006), mat('litter', tex='litter.png', scale=4), par=R['litter'])
# mush plate (week 4)
R['mush'] = rig('mush', (0.55, -0.2, 0))
cyl('MushPlate', (0.55, -0.2, 0.01), 0.13, 0.02, M_BOWL, r2=0.12, par=R['mush'])
sph('MushFood', (0.55, -0.2, 0.024), 0.08, mat('mush', color='#B07A4A'), scale=(1, 1, .25), par=R['mush'])
# playpen: 8 wire panels around the area
R['pen'] = []
PX0, PX1, PY0, PY1, PH = -0.2, 1.3, -0.55, 1.0, 0.45
M_PEN = mat('pen', color='#5D7FD6')


def pen_panel(i, a, b):
    r = rig(f'pen{i}', ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, 0))
    L = math.dist(a, b)
    ang = math.atan2(b[1] - a[1], b[0] - a[0])
    mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
    for z in (0.02, PH):
        cyl(f'PenRail{i}_{z}', (mx, my, z), 0.01, L, M_PEN, verts=8, rot=(0, math.pi / 2, ang), par=r)
    n = 8
    for k in range(n + 1):
        u = k / n
        cyl(f'PenBar{i}_{k}', (a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u, PH / 2 + 0.01), 0.006 if 0 < k < n else 0.012,
            PH, M_PEN, verts=6, par=r)
    R['pen'].append(r)


corners = [(PX0, PY0), (PX1, PY0), (PX1, PY1), (PX0, PY1)]
idx = 0
for c in range(4):
    a, b = corners[c], corners[(c + 1) % 4]
    m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
    for p, q in ((a, m), (m, b)):
        if c == 3 and p == m:
            pass
        pen_panel(idx, p, q)
        idx += 1
# mat inside playpen (fleece stays as play mat)
# cold-floor halo + scale halo discs (noline)
R['cold'] = rig('cold', (0, 0, 0.002))
cyl('ColdHalo', (0, 0, 0.002), 0.16, 0.001, mat('cold', color='#BFDDF3'), verts=48, noline=True, par=R['cold'])

# =============================================================== CATS
EYE_G = mat('eyeG', color='#9BC95A')
EYE_B = mat('eyeB', color='#7CC0F0')
BLACK = mat('black', color='#1E1A1A')
PINK = mat('pink', color='#F4A0A8')
CWHITE = mat('cwhite', color='#FBF8F2')


def make_cat(name, size, body_mat, belly_mat, eye_mat, kitten=False):
    """Rig: root (ground, facing +X) -> body; head pivot; 4 leg pivots; tail spheres; eye open/closed sets."""
    s = size
    root = empty(name)
    P = dict(root=root, size=s)
    body_z = 0.17 * s if not kitten else 0.15 * s
    bodyp = empty(name + '_bodyp', (0, 0, body_z), par=root)
    P['bodyp'] = bodyp
    L = 0.23 * s if not kitten else 0.2 * s
    sph(name + '_body', (0, 0, body_z), 0.1 * s, body_mat, scale=(2.2 if not kitten else 1.7, 1.0, 0.95), par=bodyp)
    sph(name + '_chest', (L * 0.55, 0, body_z - 0.01 * s), 0.075 * s, belly_mat, scale=(1, 1.05, 1.05), par=bodyp)
    # head
    hp = empty(name + '_neck', (L * 0.75, 0, body_z + 0.06 * s), par=bodyp)
    P['neck'] = hp
    hs = 0.078 * s if not kitten else 0.092 * s
    hc = (L * 0.75 + 0.05 * s, 0, body_z + 0.1 * s)
    sph(name + '_head', hc, hs, body_mat, scale=(1, 1.08, 0.95), par=hp)
    sph(name + '_muzzle', (hc[0] + hs * 0.75, 0, hc[2] - hs * 0.3), hs * 0.45, belly_mat, scale=(0.8, 1.3, 0.8), par=hp)
    sph(name + '_nose', (hc[0] + hs * 1.02, 0, hc[2] - hs * 0.12), hs * 0.12, PINK, scale=(0.7, 1, 0.8), par=hp, seg=12)
    for sy in (-1, 1):
        ear = cyl(name + f'_ear{sy}', (hc[0] - hs * 0.1, sy * hs * 0.55, hc[2] + hs * 0.8), hs * 0.42, hs * 0.75, body_mat, verts=12,
                  r2=0.0, rot=(-sy * 0.35, -0.1, 0), par=hp)
        cyl(name + f'_earin{sy}', (hc[0] - hs * 0.02, sy * hs * 0.53, hc[2] + hs * 0.76), hs * 0.25, hs * 0.5, PINK, verts=10,
            r2=0.0, rot=(-sy * 0.35, -0.1, 0), par=hp, noline=True)
        # open eye (ellipsoid + pupil)
        eo = sph(name + f'_eyeO{sy}', (hc[0] + hs * 0.78, sy * hs * 0.42, hc[2] + hs * 0.12), hs * 0.2, eye_mat,
                 scale=(0.5, 0.9, 1.1), par=hp, seg=12)
        pu = sph(name + f'_pup{sy}', (hc[0] + hs * 0.86, sy * hs * 0.42, hc[2] + hs * 0.12), hs * 0.1, BLACK,
                 scale=(0.5, 0.6 if not kitten else 0.9, 1.1), par=hp, seg=10, noline=True)
        # closed eye (dark slit)
        ec = sph(name + f'_eyeC{sy}', (hc[0] + hs * 0.8, sy * hs * 0.42, hc[2] + hs * 0.1), hs * 0.16, BLACK,
                 scale=(0.4, 1.2, 0.25), par=hp, seg=10, noline=True)
        P.setdefault('eyes_open', []).extend([eo, pu])
        P.setdefault('eyes_closed', []).append(ec)
    # mush blob on face (week 4)
    mb = sph(name + '_mush', (hc[0] + hs * 0.95, 0, hc[2] - hs * 0.45), hs * 0.3, mat('mush', color='#B07A4A'), scale=(0.6, 1.2, 0.7),
             par=hp, seg=12)
    P['mushblob'] = mb
    # legs
    legs = []
    for i, (lx, ly) in enumerate([(L * 0.55, 1), (L * 0.55, -1), (-L * 0.6, 1), (-L * 0.6, -1)]):
        pv = empty(name + f'_hip{i}', (lx, ly * 0.05 * s, body_z - 0.02 * s), par=bodyp)
        ll = body_z - 0.02 * s - 0.012 * s
        cyl(name + f'_leg{i}', (lx, ly * 0.05 * s, body_z - 0.02 * s - ll / 2), 0.022 * s, ll, body_mat, verts=12, par=pv)
        sph(name + f'_paw{i}', (lx + 0.008 * s, ly * 0.05 * s, 0.014 * s), 0.026 * s, belly_mat, scale=(1.3, 1, 0.7), par=pv, seg=12)
        legs.append(pv)
    P['legs'] = legs
    # tail: chain of spheres (positions set per frame)
    tail = []
    nseg = 10 if not kitten else 5
    for k in range(nseg):
        r = (0.03 - 0.012 * k / nseg) * s if not kitten else (0.028 - 0.01 * k / nseg) * s
        tail.append(sph(name + f'_tail{k}', (0, 0, 0), r, body_mat, par=bodyp, seg=12))
    P['tail'] = tail
    P['tail_base'] = (-L * 0.95, 0, body_z + 0.02 * s)
    P['L'] = L
    P['body_z'] = body_z
    return P


CATS = {}
mom_body = mat('momfur', tex='tabby_orange.png', scale=(3, 3, 3))
CATS['mom'] = make_cat('Mom', 1.0, mom_body, CWHITE, EYE_G)
KCOL = [('K0', mat('kfur0', tex='tabby_orange.png', scale=(8,) * 3), CWHITE),
        ('K1', mat('kfur1', tex='tabby_grey.png', scale=(8,) * 3), CWHITE),
        ('K2', mat('kfur2', color='#3A3436'), CWHITE),
        ('K3', mat('kfur3', color='#F1E2C6'), mat('kbel3', color='#FBF6EC')),
        ('K4', mat('kfur4', color='#FBF8F2'), mat('kbel4', color='#FBF8F2'))]
for n, bm, wm in KCOL:
    CATS[n] = make_cat(n, 0.32, bm, wm, EYE_B, kitten=True)
# black-white kitten: black head patch
sph('K4_patch', (0, 0, 0), 0.03, mat('kfur2'), par=bpy.data.objects['K4_head'], seg=12)

# =============================================================== light/world/camera
bpy.ops.object.light_add(type='SUN', rotation=(math.radians(40), math.radians(-16), math.radians(-30)))
sun = bpy.context.object
sun.data.energy = 3
sun.data.angle = math.radians(1.5)
w = bpy.data.worlds.new('W')
S.world = w
w.use_nodes = True
w.node_tree.nodes['Background'].inputs[1].default_value = 0
cd = bpy.data.cameras.new('Cam')
cd.lens = 30
cd.sensor_fit = 'VERTICAL'
cd.sensor_height = 36
cam = bpy.data.objects.new('Cam', cd)
S.collection.objects.link(cam)
S.camera = cam
tgt = empty('CamTarget')
tc = cam.constraints.new('TRACK_TO')
tc.target = tgt
tc.track_axis, tc.up_axis = 'TRACK_NEGATIVE_Z', 'UP_Y'

# =============================================================== toon render setup
S.render.engine = 'CYCLES'
S.cycles.samples = 3
S.cycles.use_adaptive_sampling = False
S.cycles.use_denoising = False
S.cycles.max_bounces = 0
S.cycles.diffuse_bounces = 0
vl = S.view_layers[0]
vl.use_pass_diffuse_color = vl.use_pass_diffuse_direct = vl.use_pass_emit = True
S.render.use_freestyle = True
S.render.line_thickness_mode = 'ABSOLUTE'
fs = vl.freestyle_settings
fs.as_render_pass = True
fs.crease_angle = math.radians(134)
ls = fs.linesets[0] if len(fs.linesets) else fs.linesets.new('L')
ls.select_by_visibility = ls.select_by_edge_types = True
ls.select_silhouette = ls.select_border = ls.select_crease = True
ls.select_by_collection = True
ls.collection = NOLINE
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

# remember rest transforms of rigs (anim scales/moves them relative to these)
rest = {o.name: [list(o.location), list(o.rotation_euler), list(o.scale)] for o in bpy.data.objects}
json.dump(dict(rest=rest, DRAWER_FLOOR=DRAWER_FLOOR, DRY0=DRY0, DX=DX, BED_TOP=BED_TOP, BXc=BXc, BYc=BYc, BW=BW, BD=BD,
               DOOR_H=DOOR_H, pen=[r.name for r in R['pen']]), open(os.path.join(HERE, 'world.json'), 'w'))
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, 'world.blend'))
print('BUILD OK', len(bpy.data.objects), 'objects')
