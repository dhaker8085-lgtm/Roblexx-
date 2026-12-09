"""Builds the static kitten-story world (room, dresser, nesting box, props, mom cat + 5 kittens rigs)
and the toon render setup. Animation is applied per frame by anim.py.  Run: /opt/bvenv/bin/python build.py"""
import bpy, math, os, random, json

HERE = os.path.dirname(os.path.abspath(__file__))
TEX = os.path.join(HERE, 'tex')
bpy.ops.wm.read_factory_settings(use_empty=True)
S = bpy.context.scene
S.render.fps = 24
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


# =============================================================== ROOM (laundry room)
M_FLOOR = mat('floor', tex='floor.png', scale=0.55)
M_WALLB = mat('wallB', tex='wall.png', scale=0.5)
M_PEACH = mat('peach', color='#F2D3C2')
M_WHITE = mat('white', color='#F7F6F2')
M_GREY = mat('grey', color='#B8BEC6')
M_DARK = mat('dark', color='#2E3138')
bpy.ops.mesh.primitive_plane_add(size=12, location=(0.3, -2.0, 0))
_fin(bpy.context.object, M_FLOOR).name = 'Floor'
cube('WallBack', (0.3, 1.3, 1.5), (7, 0.1, 3.0), M_WALLB)
cube('WallLeft', (-1.85, -1.5, 1.5), (0.1, 6.5, 3.0), M_WALLB)
cube('PeachPanel', (-1.3, 1.245, 1.5), (1.1, 0.01, 3.0), M_PEACH)
cube('BaseBack', (0.3, 1.235, 0.04), (7, 0.03, 0.08), M_WHITE)
cube('BaseLeft', (-1.79, -1.5, 0.04), (0.03, 6.5, 0.08), M_WHITE)


def machine(n, x, glass, clothes):
    y0 = 0.93
    cube(n + 'Body', (x, y0, 0.43), (0.6, 0.6, 0.86), M_WHITE, bevel=0.02)
    cube(n + 'Panel', (x, y0 - 0.301, 0.78), (0.56, 0.004, 0.1), M_WHITE)
    cube(n + 'Disp', (x - 0.12, y0 - 0.304, 0.785), (0.1, 0.004, 0.035), M_DARK)
    cyl(n + 'Knob', (x + 0.18, y0 - 0.31, 0.785), 0.028, 0.02, M_GREY, rot=(math.pi / 2, 0, 0))
    cyl(n + 'Ring', (x, y0 - 0.305, 0.4), 0.2, 0.02, M_GREY, verts=48, rot=(math.pi / 2, 0, 0))
    cyl(n + 'Glass', (x, y0 - 0.317, 0.4), 0.155, 0.01, mat(n + 'glass', color=glass), verts=48, rot=(math.pi / 2, 0, 0))
    drum = empty(n + 'Drum', (x, y0 - 0.325, 0.4))
    if clothes:
        for k, c in enumerate(('#E9564B', '#F2C94C', '#7BC6A4', '#C58BE0')):
            a = k * math.tau / 4
            sph(n + f'Cloth{k}', (x + 0.07 * math.cos(a), y0 - 0.324, 0.4 + 0.07 * math.sin(a)), 0.055, mat(f'cloth{k}', color=c),
                scale=(1, 0.08, 0.8), noline=True, par=drum, seg=16)
    return drum


machine('Washer', -1.4, '#6E8FBF', True)
machine('Dryer', -0.76, '#E1E6EC', False)
cube('MachineMat', (-1.08, 0.53, 0.004), (1.25, 0.17, 0.008), mat('stripes', tex='stripes.png', scale=(1 / 1.25, 1 / 0.17, 1)))
cube('Shelf', (-1.25, 1.12, 1.6), (1.0, 0.24, 0.03), M_WHITE)
cube('ShelfBr', (-0.85, 1.2, 1.52), (0.03, 0.06, 0.14), M_WHITE)
for i, (c, h, r) in enumerate([('#4B7BE9', .2, .045), ('#7BC6A4', .16, .03), ('#E9564B', .14, .035), ('#F2F2F2', .22, .04)]):
    cyl(f'Bottle{i}', (-1.62 + i * 0.11, 1.1, 1.615 + h / 2), r, h, mat(f'bottle{i}', color=c))
for i, c in enumerate(('#56B4A8', '#F2C94C', '#E9564B', '#F28FB0')):
    cube(f'Towel{i}', (-1.05, 1.1, 1.64 + i * 0.045), (0.3, 0.2, 0.045), mat(f'towel{i}', color=c), bevel=0.012)
# window
cube('WinFrame', (1.55, 1.24, 1.45), (0.8, 0.04, 0.9), M_WHITE)
cube('WinGlass', (1.55, 1.225, 1.45), (0.68, 0.01, 0.78), mat('glass', color='#BFE4F4'))
cube('WinBar', (1.55, 1.215, 1.45), (0.68, 0.01, 0.03), M_WHITE)
cube('WinSill', (1.55, 1.18, 0.99), (0.9, 0.12, 0.03), M_WHITE)
for i in range(3):
    sph(f'Bush{i}', (1.32 + i * 0.22, 1.22, 1.16), 0.14, mat('bush', color='#7CC67A'), scale=(1, .1, 1), noline=True)

# =============================================================== BOXES
BXc, BYc = 0.3, 0.62
BW, BD, BH, T = 1.0, 0.68, 0.30, 0.025
M_WOOD = mat('wood', tex='wood.png', scale=(1 / 1.6, 1 / 1.6, 1 / 0.4))
M_PLY = mat('ply', tex='wood.png', scale=(1 / 1.2, 1 / 1.2, 1 / 1.2))
M_CARD = mat('card', color='#C99A62')


def rig(name, loc):
    return empty('Rig_' + name, loc)


R = {}
# cardboard box
CW, CD, CH = 0.78, 0.56, 0.2
R['cardbase'] = rig('cardbase', (BXc, BYc, 0))
cube('CardBase', (BXc, BYc, 0.006), (CW, CD, 0.012), M_CARD, par=R['cardbase'])
for n, loc, sz in (('B', (BXc, BYc + CD / 2, 0), (CW, 0.012, CH)), ('F', (BXc, BYc - CD / 2, 0), (CW, 0.012, CH)),
                   ('L', (BXc - CW / 2, BYc, 0), (0.012, CD, CH)), ('R', (BXc + CW / 2, BYc, 0), (0.012, CD, CH))):
    R['card' + n] = rig('card' + n, loc)
    cube('CardWall' + n, (loc[0], loc[1], CH / 2), sz, M_CARD, par=R['card' + n])
# wooden nesting box
R['base'] = rig('base', (BXc, BYc, 0))
cube('BoxBase', (BXc, BYc, 0.015), (BW, BD, 0.03), M_PLY, par=R['base'])
R['wallB'] = rig('wallB', (BXc, BYc + BD / 2 - T / 2, 0.03))
cube('BoxWallB', (BXc, BYc + BD / 2 - T / 2, 0.03 + BH / 2), (BW, T, BH), M_WOOD, par=R['wallB'])
R['wallL'] = rig('wallL', (BXc - BW / 2 + T / 2, BYc, 0.03))
cube('BoxWallL', (BXc - BW / 2 + T / 2, BYc, 0.03 + BH / 2), (T, BD - 2 * T, BH), M_WOOD, par=R['wallL'])
R['wallR'] = rig('wallR', (BXc + BW / 2 - T / 2, BYc, 0.03))
cube('BoxWallR', (BXc + BW / 2 - T / 2, BYc, 0.03 + BH / 2), (T, BD - 2 * T, BH), M_WOOD, par=R['wallR'])
R['wallF'] = rig('wallF', (BXc, BYc - BD / 2 + T / 2, 0.03))
cube('BoxWallF', (BXc, BYc - BD / 2 + T / 2, 0.03 + BH / 2), (BW, T, BH), M_WOOD, par=R['wallF'])
for i, (sx, sy) in enumerate(((-1, -1), (1, -1), (-1, 1), (1, 1))):
    cube(f'BoxPost{i}', (BXc + sx * (BW / 2 + 0.012), BYc + sy * (BD / 2 + 0.012), 0.03 + BH / 2 + 0.01), (0.03, 0.03, BH + 0.02),
         M_WOOD, par=R['wallF' if sy < 0 else 'wallB'])
BED_Z = 0.03
IW, ID = BW - 2 * T - 0.005, BD - 2 * T - 0.005
# blanket (loose, green) and washable bedding (blue, stretched tight)
R['blanket'] = rig('blanket', (BXc, BYc, BED_Z))
cube('Blanket', (BXc + 0.2, BYc - 0.14, BED_Z + 0.008), (0.44, 0.3, 0.016), mat('blanket', tex='blanket.png', scale=1.5),
     bevel=0.006, par=R['blanket'], rot=(0, 0, 0.12))
R['lump'] = rig('lump', (0, 0, 0))
sph('BlanketLump', (0, 0, 0), 0.045, mat('blanket'), scale=(1.4, 1, 0.55), par=R['lump'])
R['bedding'] = rig('bedding', (BXc, BYc, BED_Z))
cube('Bedding', (BXc, BYc, BED_Z + 0.01), (IW, ID, 0.02), mat('bedding', tex='bedding.png', scale=1.3), bevel=0.004,
     par=R['bedding'])
BED_TOP = BED_Z + 0.02
# guard rail: bars along back, left, right walls on little blocks, 3 in (0.075) above bed
R['rail'] = rig('rail', (BXc, BYc, 0))
RZ = BED_TOP + 0.075
RO = 0.055
cube('RailB', (BXc, BYc + BD / 2 - T - RO, RZ), (BW - 2 * T - 0.02, 0.025, 0.03), M_PLY, par=R['rail'])
cube('RailL', (BXc - BW / 2 + T + RO, BYc, RZ), (0.025, BD - 2 * T - 0.02, 0.03), M_PLY, par=R['rail'])
cube('RailR', (BXc + BW / 2 - T + -RO, BYc, RZ), (0.025, BD - 2 * T - 0.02, 0.03), M_PLY, par=R['rail'])
k = 0
for x in (-0.35, 0.0, 0.35):
    cube(f'RailBlk{k}', (BXc + x, BYc + BD / 2 - T - RO / 2, RZ), (0.03, RO, 0.026), M_PLY, par=R['rail']); k += 1
for sx in (-1, 1):
    for y in (-0.15, 0.15):
        cube(f'RailBlk{k}', (BXc + sx * (BW / 2 - T - RO / 2), BYc + y, RZ), (RO, 0.03, 0.026), M_PLY, par=R['rail']); k += 1
# heat lamp on a floor stand, over the back-left corner
LX, LY = BXc - BW / 2 + 0.17, BYc + BD / 2 - 0.15
R['lamp'] = rig('lamp', (-0.32, 1.05, 0))
cyl('LampBase', (-0.32, 1.05, 0.012), 0.13, 0.024, M_DARK, par=R['lamp'])
cyl('LampPole', (-0.32, 1.05, 0.62), 0.012, 1.22, M_DARK, verts=12, par=R['lamp'])
ax = math.atan2(LY - 1.05, LX + 0.32)
al = math.dist((LX, LY), (-0.32, 1.05))
cyl('LampArm', ((LX - 0.32) / 2, (LY + 1.05) / 2, 1.22), 0.01, al, M_DARK, verts=12, rot=(0, math.pi / 2, ax), par=R['lamp'])
cyl('LampWire', (LX, LY, 1.06), 0.005, 0.32, M_DARK, verts=8, par=R['lamp'])
cyl('LampShade', (LX, LY, 0.86), 0.16, 0.12, mat('shade', color='#E4E8EC'), r2=0.03, verts=32, par=R['lamp'])
sph('LampBulb', (LX, LY, 0.8), 0.045, mat('bulb', color='#FF7A4A', emit='#FF7A4A'), par=R['lamp'], noline=True)
R['glow'] = rig('glow', (LX, LY, BED_TOP + 0.003))
cyl('Glow', (LX, LY, BED_TOP + 0.003), 0.32, 0.001, mat('glow', color='#FFC890', emit='#F7A868'), verts=48, noline=True, par=R['glow'])
# measuring tape (lamp height + wall height)
R['tape'] = rig('tape', (LX + 0.18, LY - 0.05, 0))
cube('TapeV', (LX + 0.18, LY - 0.05, 0.44), (0.012, 0.012, 0.86), mat('tape', color='#F2C94C'), par=R['tape'])
# water bowl INSIDE the box (first), then food+water outside on a red mat
M_STEEL = mat('steel', color='#E7ECF0')
M_WATER = mat('water', color='#A6DAF5')
R['bowlin'] = rig('bowlin', (BXc + 0.3, BYc + 0.14, BED_TOP))
cyl('BowlIn', (BXc + 0.3, BYc + 0.14, BED_TOP + 0.03), 0.11, 0.06, M_STEEL, r2=0.085, verts=40, par=R['bowlin'])
cyl('BowlInW', (BXc + 0.3, BYc + 0.14, BED_TOP + 0.055), 0.095, 0.004, M_WATER, verts=40, noline=True, par=R['bowlin'])
FX, FY = 1.18, 0.62
R['feed'] = rig('feed', (FX, FY, 0))
cube('FeedMat', (FX, FY, 0.004), (0.3, 0.52, 0.008), mat('redmat', color='#E2553F'), par=R['feed'])
cyl('FeedFood', (FX, FY - 0.12, 0.025), 0.09, 0.05, M_STEEL, r2=0.075, verts=40, par=R['feed'])
cyl('FeedKib', (FX, FY - 0.12, 0.048), 0.075, 0.004, mat('kibble', color='#9A6136'), verts=32, noline=True, par=R['feed'])
cyl('FeedWater', (FX, FY + 0.12, 0.025), 0.09, 0.05, M_STEEL, r2=0.075, verts=40, par=R['feed'])
cyl('FeedWaterW', (FX, FY + 0.12, 0.048), 0.075, 0.004, M_WATER, verts=32, noline=True, par=R['feed'])
# playpen: blue wire panels (left side, front, right side; back = wall)
PX0, PX1, PY0, PY1, PH = -0.38, 1.6, -0.85, 1.22, 0.5
M_PEN = mat('pen', color='#3F63C4')
R['pen'] = []


def pen_panel(i, a, b):
    r = rig(f'pen{i}', ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, 0))
    L = math.dist(a, b)
    ang = math.atan2(b[1] - a[1], b[0] - a[0])
    mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
    for z in (0.03, PH):
        cyl(f'PenRail{i}_{z}', (mx, my, z), 0.009, L, M_PEN, verts=8, rot=(0, math.pi / 2, ang), par=r)
    n = max(4, int(L / 0.07))
    for k in range(n + 1):
        u = k / n
        cyl(f'PenBar{i}_{k}', (a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u, PH / 2 + 0.01), 0.005 if 0 < k < n else 0.012,
            PH, M_PEN, verts=6, par=r)
    R['pen'].append(r)


pts = [(PX0, PY1), (PX0, 0.2), (PX0, PY0), (0.2, PY0), (0.8, PY0), (PX1, PY0), (PX1, 0.2), (PX1, PY1)]
for i, (a, b) in enumerate(zip(pts, pts[1:])):
    pen_panel(i, a, b)
# litter box away from the bed, kitten mush dish, food bag, water jug
LBX, LBY = 1.22, -0.5
R['litter'] = rig('litter', (LBX, LBY, 0))
cube('LitterTray', (LBX, LBY, 0.03), (0.4, 0.3, 0.06), mat('tray', color='#7BC6A4'), par=R['litter'], bevel=0.01)
cube('LitterSand', (LBX, LBY, 0.058), (0.36, 0.26, 0.006), mat('litter', tex='litter.png', scale=4), par=R['litter'])
MX, MY = 0.35, -0.42
R['mush'] = rig('mush', (MX, MY, 0))
cyl('MushDish', (MX, MY, 0.012), 0.17, 0.024, M_STEEL, r2=0.155, verts=48, par=R['mush'])
cyl('MushFood', (MX, MY, 0.026), 0.135, 0.008, mat('mushf', color='#9A6136'), verts=48, par=R['mush'])
cyl('MushMilk', (MX, MY, 0.031), 0.05, 0.003, mat('mushw', color='#E9E2D6'), verts=32, noline=True, par=R['mush'])
R['bag'] = rig('bag', (MX + 0.28, MY + 0.12, 0))
cube('FoodBag', (MX + 0.28, MY + 0.12, 0.13), (0.18, 0.09, 0.26), mat('bag', color='#E9564B'), bevel=0.02, par=R['bag'])
cube('FoodBagLbl', (MX + 0.28, MY + 0.074, 0.14), (0.12, 0.004, 0.1), M_WHITE, par=R['bag'])
R['jug'] = rig('jug', (MX - 0.2, MY, 0.25))
cyl('Jug', (MX - 0.2, MY, 0.25), 0.06, 0.16, mat('jug', color='#CFE6F5'), verts=24, par=R['jug'])
# toys
R['toys'] = rig('toys', (0.0, -0.3, 0))
sph('ToyBall', (-0.05, -0.55, 0.03), 0.03, mat('ball', color='#E9564B'), par=R['toys'])
sph('ToyYarn', (0.95, -0.25, 0.04), 0.04, mat('yarn', color='#C58BE0'), par=R['toys'])
cube('ToyMouse', (0.7, -0.65, 0.015), (0.06, 0.03, 0.03), mat('mouse', color='#9AA4B5'), bevel=0.01, par=R['toys'])
# cold-floor halo
R['cold'] = rig('cold', (0, 0, 0.002))
cyl('ColdHalo', (0, 0, 0.002), 0.13, 0.001, mat('cold', color='#BFDDF3'), verts=48, noline=True, par=R['cold'])

for i, (x, y, z) in enumerate(((0.95, -0.28, 0.003), (0.62, 0.45, 0.053))):
    R[f'pee{i}'] = rig(f'pee{i}', (x, y, z))
    sph(f'Pee{i}', (x, y, z), 0.07, mat('pee', color='#F6D85A'), scale=(1.3, 1, 0.04), noline=True, par=R[f'pee{i}'])
# =============================================================== PEOPLE (simple toon figures)
BLACK = mat('black', color='#1E1A1A')
SKIN = mat('skin', color='#E7B48F')
SKIN2 = mat('skin2', color='#8A5A3C')
HAIR = mat('hair', color='#5A3A24')
JEANS = mat('jeans', color='#3E5A8C')
SHOE = mat('shoe', color='#F4F4F4')


def limb(n, a, b, r, m, par):
    a, b = Vector(a), Vector(b)
    d = b - a
    o = cyl(n, tuple((a + b) / 2), r, d.length, m, verts=12, par=None)
    o.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
    bpy.context.view_layer.update()
    parent(o, par)
    sph(n + 'J', tuple(b), r, m, par=par, seg=12)
    return o


def person(n, shirt, skin, crouch):
    root = empty('Rig_' + n, (0, 0, 0))
    if crouch:  # squatting, arms forward holding something at (0.32, 0, 0.62)
        hip, knee = (0, 0, 0.42), (0.22, 0, 0.45)
        sph(n + 'Pelvis', hip, 0.11, JEANS, scale=(1.1, 1.3, 0.8), par=root)
        for s in (-1, 1):
            limb(n + f'Thigh{s}', (0, s * 0.09, 0.42), (0.24, s * 0.1, 0.42), 0.065, JEANS, root)
            limb(n + f'Shin{s}', (0.24, s * 0.1, 0.42), (0.16, s * 0.1, 0.06), 0.055, JEANS, root)
            sph(n + f'Shoe{s}', (0.2, s * 0.1, 0.04), 0.06, SHOE, scale=(1.6, 0.9, 0.6), par=root)
        chest = (0.06, 0, 0.78)
        limb(n + 'Torso', (0, 0, 0.45), chest, 0.13, shirt, root)
        sph(n + 'Head', (0.12, 0, 1.02), 0.1, skin, scale=(1, 0.95, 1.1), par=root)
        sph(n + 'Hair', (0.1, 0, 1.06), 0.103, HAIR, scale=(1, 0.97, 0.95), par=root)
        sph(n + 'Eye', (0.2, -0.05, 1.03), 0.012, BLACK, par=root, seg=8)
        sph(n + 'Nose', (0.215, 0, 1.0), 0.02, skin, par=root, seg=8)
        for s in (-1, 1):
            limb(n + f'UArm{s}', (0.06, s * 0.15, 0.82), (0.22, s * 0.14, 0.66), 0.045, shirt, root)
            limb(n + f'FArm{s}', (0.22, s * 0.14, 0.66), (0.4, s * 0.07, 0.66), 0.038, skin, root)
    else:  # standing
        sph(n + 'Pelvis', (0, 0, 0.9), 0.11, JEANS, scale=(0.9, 1.3, 0.8), par=root)
        for s in (-1, 1):
            limb(n + f'Leg{s}', (0, s * 0.08, 0.9), (0, s * 0.08, 0.08), 0.06, JEANS, root)
            sph(n + f'Shoe{s}', (0.04, s * 0.08, 0.04), 0.06, SHOE, scale=(1.6, 0.9, 0.6), par=root)
        limb(n + 'Torso', (0, 0, 0.95), (0, 0, 1.38), 0.14, shirt, root)
        sph(n + 'Head', (0.02, 0, 1.6), 0.1, skin, scale=(1, 0.95, 1.1), par=root)
        sph(n + 'Hair', (0.0, 0, 1.64), 0.103, HAIR, scale=(1, 0.97, 0.95), par=root)
        for s_ in (-1, 1):
            sph(n + f'Eye{s_}', (0.11, s_ * 0.04, 1.61), 0.012, BLACK, par=root, seg=8)
        for s in (-1, 1):
            limb(n + f'Arm{s}', (0, s * 0.17, 1.42), (0.03, s * 0.2, 0.95), 0.042, shirt if False else skin, root)
            sph(n + f'Sleeve{s}', (0, s * 0.17, 1.38), 0.06, shirt, par=root)
    return root


from mathutils import Vector
R['personA'] = person('PersonA', mat('shirtA', color='#E9564B'), SKIN, True)
R['personB'] = person('PersonB', mat('shirtB', color='#F2C94C'), SKIN2, False)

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
    body_z = 0.2 * s if not kitten else 0.15 * s
    bodyp = empty(name + '_bodyp', (0, 0, body_z), par=root)
    P['bodyp'] = bodyp
    L = 0.25 * s if not kitten else 0.2 * s
    if kitten:
        sph(name + '_body', (0, 0, body_z), 0.1 * s, body_mat, scale=(1.7, 1.0, 0.95), par=bodyp)
        sph(name + '_chest', (L * 0.55, 0, body_z - 0.01 * s), 0.075 * s, belly_mat, scale=(1, 1.05, 1.05), par=bodyp)
    else:
        # slim adult: long torso + haunch + narrow chest, small white bib
        sph(name + '_body', (0, 0, body_z), 0.1 * s, body_mat, scale=(2.55, 0.78, 0.78), par=bodyp)
        sph(name + '_haunch', (-L * 0.62, 0, body_z - 0.005 * s), 0.085 * s, body_mat, scale=(1.15, 0.92, 0.98), par=bodyp)
        sph(name + '_shoulder', (L * 0.55, 0, body_z + 0.004 * s), 0.078 * s, body_mat, scale=(1.05, 0.9, 1.0), par=bodyp)
        sph(name + '_chest', (L * 0.78, 0, body_z - 0.035 * s), 0.045 * s, belly_mat, scale=(1, 1.05, 1.1), par=bodyp)
    # head
    hp = empty(name + '_neck', (L * 0.75, 0, body_z + 0.06 * s), par=bodyp)
    P['neck'] = hp
    hs = 0.07 * s if not kitten else 0.092 * s
    hc = (L * 0.75 + 0.06 * s, 0, body_z + 0.09 * s) if not kitten else (L * 0.75 + 0.05 * s, 0, body_z + 0.1 * s)
    if not kitten:
        cyl(name + '_neckc', (L * 0.75 + 0.03 * s, 0, body_z + 0.045 * s), 0.042 * s, 0.09 * s, body_mat, verts=14,
            rot=(0, 0.7, 0), par=hp)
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
        if kitten:
            cyl(name + f'_leg{i}', (lx, ly * 0.05 * s, body_z - 0.02 * s - ll / 2), 0.022 * s, ll, body_mat, verts=12, par=pv)
            sph(name + f'_paw{i}', (lx + 0.008 * s, ly * 0.05 * s, 0.014 * s), 0.026 * s, belly_mat, scale=(1.3, 1, 0.7), par=pv, seg=12)
        else:
            # tapered leg: thigh/upper + slim lower + white sock paw
            top = 0.03 * s if i >= 2 else 0.026 * s
            cyl(name + f'_leg{i}', (lx, ly * 0.045 * s, body_z - 0.02 * s - ll / 2), 0.016 * s, ll, body_mat, verts=14,
                r2=top, par=pv)
            sph(name + f'_paw{i}', (lx + 0.01 * s, ly * 0.045 * s, 0.013 * s), 0.02 * s, belly_mat, scale=(1.5, 1, 0.7), par=pv, seg=12)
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
json.dump(dict(rest=rest, BED_TOP=BED_TOP, BXc=BXc, BYc=BYc, BW=BW, BD=BD, BH=BH, T=T, LX=LX, LY=LY, FX=FX, FY=FY, MX=MX, MY=MY,
               LBX=LBX, LBY=LBY, RZ=RZ, RO=RO, CW=CW, CD=CD, CH=CH, PX0=PX0, PX1=PX1, PY0=PY0, PY1=PY1,
               pen=[r.name for r in R['pen']]), open(os.path.join(HERE, 'world.json'), 'w'))
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, 'world.blend'))
print('BUILD OK', len(bpy.data.objects), 'objects')
