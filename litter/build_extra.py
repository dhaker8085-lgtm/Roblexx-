"""Builds litter/world.blend from kitten2/world.blend: keeps the laundry room, washer, feed mat and the cats,
removes the nesting-box props, adds 3 big litter boxes (with poop), a sofa, a scoop and a pee puddle.
Run: /opt/bvenv/bin/python build_extra.py"""
import bpy, math, os, json
HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, '..', 'kitten2', 'build.py')
code = open(SRC).read()
a = code.index('def hexc'); b = code.index('# =============================================================== ROOM')
bpy.ops.wm.open_mainfile(filepath=os.path.join(HERE, '..', 'kitten2', 'world.blend'))
S = bpy.context.scene
TEX = os.path.join(HERE, 'tex')
NOLINE = bpy.data.collections['NoLine']
exec(code[a:b])

D = bpy.data.objects
def kill(o):
    for c in list(o.children_recursive):
        bpy.data.objects.remove(c, do_unlink=True)
    bpy.data.objects.remove(o, do_unlink=True)
keep_rigs = {'Rig_feed', 'Rig_pee0'}
names = [o.name for o in D if o.name.startswith('Rig_') and o.name not in keep_rigs and o.parent is None]
names += ['K0', 'K2', 'K3', 'K4']
for n in names:
    if n in D: kill(D[n])
for n in [o.name for o in D if o.name.startswith(('Lamp', 'Person', 'Tape'))]:
    if n in D: bpy.data.objects.remove(D[n], do_unlink=True)

# move feed mat near the back wall, centre
fd = D['Rig_feed']; FX0, FY0 = 1.18, 0.62
FX, FY = 0.05, 0.95
fd.rotation_euler = (0, 0, math.pi / 2)
# rotate about its own children positions: children are in world coords relative to rig at (FX0,FY0)
fd.location = (FX - FX0 * 0 , FY, 0)
bpy.context.view_layer.update()
# recentre: compute child centre and shift so it sits at (FX,FY)
mat_o = D['FeedMat']; c = mat_o.matrix_world.translation
fd.location.x += FX - c.x; fd.location.y += FY - c.y

M_TRAY = mat('tray2', color='#5BB9C9'); M_TRAYD = mat('tray2d', color='#3F9DB0')
M_SAND = mat('sand2', tex='litter.png', scale=4)
M_POOP = mat('poop', color='#7A4B2A')
def tray(n, cols):
    r = empty('Rig_' + n, (0, 0, 0))
    W, Dp, H, t = 0.62, 0.46, 0.13, 0.025
    cube(n + 'Base', (0, 0, 0.01), (W, Dp, 0.02), M_TRAY, par=r, bevel=0.008)
    for k, (x, y, sx, sy) in enumerate([(0, Dp / 2 - t / 2, W, t), (0, -Dp / 2 + t / 2, W, t), (W / 2 - t / 2, 0, t, Dp), (-W / 2 + t / 2, 0, t, Dp)]):
        cube(n + f'Wall{k}', (x, y, H / 2), (sx, sy, H), M_TRAY, par=r, bevel=0.008)
    cube(n + 'Lip', (0, -Dp / 2 + t / 2, H + 0.006), (W + 0.01, t + 0.012, 0.012), M_TRAYD, par=r)
    cube(n + 'Sand', (0, 0, 0.075), (W - 2 * t, Dp - 2 * t, 0.012), M_SAND, par=r)
    pp = empty(n + 'Poop', (0, 0, 0), par=r)
    for k, (x, y) in enumerate([(-0.12, 0.08), (0.1, -0.05), (0.02, 0.1), (-0.05, -0.09), (0.16, 0.09)][:cols]):
        sph(n + f'P{k}', (x, y, 0.09), 0.026, M_POOP, scale=(1.6, 0.8, 0.7), par=pp, seg=12)
    return r
for i, n in enumerate(['BoxA', 'BoxB', 'BoxC']):
    tray(n, 5 if i == 0 else 3)

# sofa (freestanding, facing -y)
M_SOFA = mat('sofa', color='#6C8FD6'); M_SOFAD = mat('sofad', color='#5577C0'); M_LEG = mat('sofaleg', color='#6B4A2E')
so = empty('Rig_sofa', (0, 0, 0))
cube('SofaSeat', (0, 0, 0.2), (1.25, 0.6, 0.2), M_SOFA, par=so, bevel=0.03)
cube('SofaBack', (0, 0.24, 0.42), (1.25, 0.14, 0.5), M_SOFAD, par=so, bevel=0.04)
for sx in (-1, 1):
    cube(f'SofaArm{sx}', (sx * 0.58, 0, 0.36), (0.14, 0.6, 0.32), M_SOFAD, par=so, bevel=0.04)
for k, x in enumerate((-0.25, 0.25)):
    cube(f'SofaCush{k}', (x, -0.03, 0.33), (0.48, 0.5, 0.08), M_SOFA, par=so, bevel=0.03)
for k, (x, y) in enumerate([(-0.55, -0.24), (0.55, -0.24), (-0.55, 0.24), (0.55, 0.24)]):
    cyl(f'SofaLeg{k}', (x, y, 0.05), 0.025, 0.1, M_LEG, verts=12, par=so)
cube('SofaPillow', (0.38, 0.12, 0.46), (0.26, 0.08, 0.22), mat('pillow', color='#F2C94C'), par=so, bevel=0.04)

# scoop
sc = empty('Rig_scoop', (0, 0, 0))
cube('ScoopHead', (0, 0, 0), (0.13, 0.11, 0.012), mat('scoop', color='#F28FB0'), par=sc, bevel=0.004)
cube('ScoopHandle', (0, -0.13, 0.03), (0.035, 0.18, 0.015), mat('scoop'), par=sc, rot=(0.3, 0, 0))
# room rug in the living side
cube('Rug', (1.0, -0.55, 0.003), (1.5, 1.0, 0.006), mat('rug', color='#E8C9A8'), noline=True)

for o in D:
    if o.name.startswith(('Rig_Box', 'Rig_sofa', 'Rig_scoop')):
        o.location = (0, 0, -5)
json.dump({'FX': FX, 'FY': FY}, open(os.path.join(HERE, 'world.json'), 'w'))
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, 'world.blend'))
print('EXTRA OK', len(D))
