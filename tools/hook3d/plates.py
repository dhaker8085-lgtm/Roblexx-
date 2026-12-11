"""Cinematic 3D background plates for the MUTANTS hook (rendered once as stills; the 2D engine animates on top).
blender -b --python plates.py -- <outdir> <plate|all> [W H samples]
Writes <outdir>/<plate>.jpg and <outdir>/<plate>.json (screen positions of named points, 0..1 from top-left)."""
import bpy, math, sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lab as L
from lab import mat, emit_mat, link, piece, eyes, light, camera, tube, floor_stripes, PROF
from bpy_extras.object_utils import world_to_camera_view

ARGS = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
GREEN, YEL, TEAL, ORANGE, PURPLE, RED = (.25, 1, .2), (.85, 1, .15), (.15, 1, .75), (1, .5, .1), (.65, .25, 1), (1, .08, .04)
SPEC_COLS = [GREEN, YEL, TEAL, ORANGE, PURPLE]
POINTS = {}


EYES = True


def mark(name, loc):
    POINTS[name] = tuple(loc)


def text(body, loc, size, col, strength=0., rot=(math.radians(90), 0, math.pi), name='txt', extrude=.0, align='CENTER', base=None):
    cu = bpy.data.curves.new(name, 'FONT')
    cu.body = body
    cu.size = size
    cu.align_x = align
    cu.align_y = 'CENTER'
    cu.extrude = extrude
    ob = bpy.data.objects.new(name, cu)
    bpy.context.collection.objects.link(ob)
    ob.location = loc
    ob.rotation_euler = rot
    m = emit_mat(name + '_m', col, strength) if strength else mat(name + '_m', col, rough=.5)
    ob.data.materials.append(m)
    return ob


def bloom(strength=.6, size=7, thr=.8):
    s = bpy.context.scene
    s.use_nodes = True
    nt = s.node_tree
    for n in list(nt.nodes): nt.nodes.remove(n)
    rl = nt.nodes.new('CompositorNodeRLayers')
    g = nt.nodes.new('CompositorNodeGlare')
    g.glare_type = 'FOG_GLOW'
    g.quality = 'HIGH'
    g.size = size
    g.threshold = thr
    g.mix = -1 + strength
    vg = nt.nodes.new('CompositorNodeEllipseMask')
    vg.width, vg.height = .95, .95
    bl = nt.nodes.new('CompositorNodeBlur')
    bl.size_x = bl.size_y = 200
    bl.use_relative = False
    mx = nt.nodes.new('CompositorNodeMixRGB')
    mx.blend_type = 'MULTIPLY'
    mx.inputs[0].default_value = .55
    out = nt.nodes.new('CompositorNodeComposite')
    nt.links.new(rl.outputs['Image'], g.inputs['Image'])
    nt.links.new(vg.outputs['Mask'], bl.inputs['Image'])
    nt.links.new(g.outputs['Image'], mx.inputs[1])
    nt.links.new(bl.outputs['Image'], mx.inputs[2])
    nt.links.new(mx.outputs['Image'], out.inputs['Image'])


def walls(depth=40, width=8.4, height=6.2, col=(.03, .04, .05)):
    wallm = mat('wall', col, metal=.6, rough=.45)
    panel = mat('panel', (.05, .06, .07), metal=.7, rough=.3)
    for sx in (-1, 1):
        bpy.ops.mesh.primitive_cube_add(size=1, location=(sx * width / 2, -depth / 2 + 6, height / 2), scale=(.2, depth, height))
        link(bpy.context.object, wallm)
        for k in range(int(depth / 3)):   # wall ribs + pipes
            bpy.ops.mesh.primitive_cube_add(size=1, location=(sx * (width / 2 - .15), 6 - k * 3, height / 2), scale=(.15, .25, height))
            link(bpy.context.object, panel)
        for z in (4.6, 5.0):
            bpy.ops.mesh.primitive_cylinder_add(radius=.08, depth=depth, location=(sx * (width / 2 - .3), -depth / 2 + 6, z),
                                                rotation=(math.radians(90), 0, 0))
            link(bpy.context.object, panel)
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, -depth / 2 + 6, height), scale=(width, depth, .2))
    link(bpy.context.object, wallm)
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, -depth + 6, height / 2), scale=(width, .2, height))
    link(bpy.context.object, wallm)
    strip = emit_mat('strip', (.75, .9, 1), 2.5)
    for yy in range(-30, 6, 4):
        bpy.ops.mesh.primitive_cube_add(size=1, location=(0, yy, height - .12), scale=(1.6, .12, .03))
        link(bpy.context.object, strip)


def hazard_sign(loc, w, h, lines, rot=(math.radians(90), 0, 0), col=(.95, .75, .05)):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=rot, scale=(w, h, .04))
    link(bpy.context.object, mat('sign', col, rough=.6))
    x, y, z = loc
    for i, (t, sz) in enumerate(lines):
        text(t, (x, y + .03, z + h * .28 - i * h * .3), sz, (.02, .02, .02), name=f'sign{i}')


def specimens(shatter5=False, glow_k=1., red_only=False):
    shade = mat('silhouette', (.01, .012, .01), rough=.6)
    kinds = ['P', 'N', 'B', 'R', 'Q']
    for i, k in enumerate(kinds):
        sx = -1 if i % 2 == 0 else 1
        y = -2 - i * 3.2 - (1.6 if i == 4 else 0)
        x = sx * 2.6 if i < 4 else 0.
        col = SPEC_COLS[i] if not red_only else (.25, .9, .2)
        if not (shatter5 and i == 4):
            tube((x, y, 0), col, col, strength=1.6 * glow_k, name=f'tube{i}')
        sc = 1.6 if k != 'Q' else 1.7
        loose = shatter5 and i == 4                     # specimen 05 is out: standing on the floor in front of its broken tube
        px, py, pz = (x + .9, y + 3.4, 0.) if loose else (x, y, .35)
        piece(k, (px, py, pz), sc, shade, name=f'spec{i}')
        top = max(zz for _, zz in PROF[k]) * sc + pz
        if EYES:
            eyes((px, py + .45, top * (.84 if k == 'N' else .8)), sep=.11, r=.045, col=(1, .15, .1) if k == 'Q' else (.6, 1, .3), strength=80, name=f'eye{i}')
        mark(f'tube{i}', (px, py, top * .8))
        mark(f'tube{i}_top', (x, y, 3.2))
        mark(f'tube{i}_base', (x, y, 0))
        # label plate on each tube base
        text(f'SPECIMEN 0{i + 1}', (x, y + .9, .18), .16, col, 6, name=f'lab{i}')


def camera_points(cam):
    s = bpy.context.scene
    out = {}
    for k, v in POINTS.items():
        p = world_to_camera_view(s, cam, __import__('mathutils').Vector(v))
        out[k] = (round(p.x, 4), round(1 - p.y, 4), round(p.z, 3))
    return out


# ---------------------------------------------------------------- plates
def plate_hall():
    L.clear(); L.setup(W, H, frames=1, samples=SAMPLES)
    floor_stripes(); walls()
    specimens()
    al = light('SPOT', (0, -24, 5.5), RED, 2500, size=math.radians(60), rot=(math.radians(75), 0, math.radians(20)), name='alarm')
    light('AREA', (0, 4, 5), (.6, .8, 1), 250, size=6, rot=(math.radians(-60), 0, 0), name='fill')
    cam, tgt = camera((0, 6.5, 1.8), (0, -8, 1.9), lens=28)
    bloom()
    return cam


def plate_breach():
    L.clear(); L.setup(W, H, frames=1, samples=SAMPLES, world=(.01, .002, .002))
    floor_stripes(); walls(col=(.05, .02, .02))
    specimens(shatter5=True, glow_k=.7)
    # tube 5 is broken: jagged glass ring at the bottom, spilled glowing goo, the queen silhouette in front of it
    x, y = 0., -2 - 4 * 3.2 - 1.6
    bpy.ops.mesh.primitive_cylinder_add(radius=.9, depth=.4, location=(x, y, .2), vertices=48)
    link(bpy.context.object, mat('m5', (.12, .13, .15), metal=1, rough=.35))
    goo = emit_mat('goo', PURPLE, 1.4)
    bpy.ops.mesh.primitive_circle_add(radius=2.6, location=(x + .8, y + 2.2, .01), fill_type='NGON', vertices=40)
    link(bpy.context.object, goo)
    for k in range(14):   # glass shards
        import random
        rr = random.Random(k)
        bpy.ops.mesh.primitive_cone_add(vertices=3, radius1=.12 + rr.random() * .12, depth=.3 + rr.random() * .5,
                                        location=(x + rr.uniform(-1.6, 2.4), y + rr.uniform(-.5, 3.5), .05),
                                        rotation=(rr.uniform(0, 3), rr.uniform(0, 3), rr.uniform(0, 3)))
        link(bpy.context.object, mat(f'glass{k}', (.7, .9, 1), rough=.05, alpha=.5))
    for i in range(3):   # red rotating alarms
        light('SPOT', (-3 + 3 * i, -6 - i * 6, 5.8), RED, 4000, size=math.radians(70), rot=(math.radians(60), 0, math.radians(-30 + 30 * i)), name=f'al{i}')
    light('POINT', (x + .5, y + 1.5, 1.2), PURPLE, 900, name='goo_glow')
    cam, tgt = camera((-.6, -4.5, .55), (x + .3, y, 2.2), lens=24)
    bloom(.8)
    return cam


def plate_gate():
    L.clear(); L.setup(W, H, frames=1, samples=SAMPLES, world=(.004, .006, .012))
    bpy.ops.mesh.primitive_plane_add(size=60, location=(0, 0, 0))
    link(bpy.context.object, mat('ground', (.03, .035, .04), rough=.3, metal=.2))
    # concrete bunker wall + huge blast door with hazard stripes
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, -6, 4), scale=(26, 1.5, 8))
    link(bpy.context.object, mat('concrete', (.12, .12, .13), rough=.85))
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, -5.2, 2.6), scale=(7, .3, 5.2))
    link(bpy.context.object, mat('door', (.22, .24, .27), metal=.9, rough=.35))
    stripe_a, stripe_b = mat('hz_y', (.95, .7, .02), rough=.5), mat('hz_k', (.02, .02, .02), rough=.5)
    for k in range(16):
        bpy.ops.mesh.primitive_cube_add(size=1, location=(-3.5 + k * .45 + .22, -5.0, .35), rotation=(0, math.radians(45), 0), scale=(.3, .05, .3))
        link(bpy.context.object, stripe_a if k % 2 else stripe_b)
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, -5.02, 2.6), scale=(.06, .05, 5.2))
    link(bpy.context.object, mat('seam', (.01, .01, .01)))
    hazard_sign((5.6, -5.2, 3.3), 3.2, 2.0, [('SECTOR 7', .42), ('RESTRICTED AREA', .26), ('NO ENTRY', .26)])
    text('BIOHAZARD', (0, -5.0, 5.6), .55, (1, .15, .1), 25, name='bio')
    for sx in (-1, 1):   # warning lamps beside the door
        bpy.ops.mesh.primitive_uv_sphere_add(radius=.28, location=(sx * 4.1, -5.0, 5.4))
        link(bpy.context.object, emit_mat(f'lamp{sx}', RED, 40))
        light('POINT', (sx * 4.1, -4.4, 5.4), RED, 600, name=f'lampL{sx}')
    light('SPOT', (0, 2, 9), (.8, .9, 1), 5000, size=math.radians(40), rot=(math.radians(35), 0, 0), name='search')
    light('AREA', (0, 6, 2), (.3, .5, .9), 200, size=10, rot=(math.radians(-80), 0, 0), name='fill')
    mark('door', (0, -5, 2.6)); mark('ground_mid', (0, 0, 0)); mark('sign', (5.6, -5, 3.3))
    cam, tgt = camera((0, 9, 1.6), (0, -5, 3.2), lens=26)
    bloom(.7)
    return cam


def plate_tube5():
    L.clear(); L.setup(W, H, frames=1, samples=SAMPLES)
    floor_stripes(); walls()
    tube((0, 0, 0), PURPLE, PURPLE, strength=2.2, name='t5', r=1.0, h=3.6)
    shade = mat('silhouette', (.01, .012, .01), rough=.6)
    piece('Q', (0, 0, .35), 2.0, shade, name='q5')
    eyes((0, .5, 2.75), sep=.14, r=.06, col=(1, .12, .08), strength=120, name='q5eye')
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 1.15, .55), scale=(1.5, .05, .45))
    link(bpy.context.object, mat('plate5', (.9, .9, .85), rough=.4))
    text('SPECIMEN 05', (0, 1.19, .65), .2, (.02, .02, .02), name='p5a')
    text('DO NOT OPEN', (0, 1.19, .42), .2, (.8, .02, .02), name='p5b')
    light('SPOT', (2.5, 3, 5.5), RED, 3000, size=math.radians(45), rot=(math.radians(50), 0, math.radians(40)), name='al')
    light('AREA', (-3, 4, 3), (.5, .7, 1), 150, size=4, rot=(math.radians(-70), 0, math.radians(-30)), name='fill')
    mark('glass_c', (0, 1.0, 1.9)); mark('eyes', (0, .5, 2.75)); mark('glass_top', (0, 1, 3.4)); mark('glass_bot', (0, 1, .5))
    cam, tgt = camera((0, 7.2, 1.5), (0, 0, 1.75), lens=35)
    bloom(.8)
    return cam


def plate_monitor():
    L.clear(); L.setup(W, H, frames=1, samples=SAMPLES)
    floor_stripes(); walls()
    specimens(glow_k=.8)
    # desk + monitor in the foreground
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 4.2, 1.0), scale=(4, 1.6, .12))
    link(bpy.context.object, mat('desk', (.08, .09, .1), metal=.5, rough=.4))
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 4.0, 1.95), scale=(2.4, .12, 1.5))
    link(bpy.context.object, mat('bezel', (.05, .05, .06), metal=.3, rough=.5))
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 4.07, 1.97), rotation=(math.radians(90), 0, 0), scale=(2.2, 1.32, 1))
    link(bpy.context.object, emit_mat('screen', (.02, .06, .12), 2))
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 4.0, 1.12), scale=(.3, .2, .2))
    link(bpy.context.object, mat('stand', (.05, .05, .06)))
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 4.7, 1.1), scale=(1.6, .5, .05))
    link(bpy.context.object, mat('kb', (.07, .07, .08)))
    for c_ in ('tl', 'tr', 'bl', 'br'):
        mark('scr_' + c_, (-1.1 if 'l' in c_ else 1.1, 4.08, 1.97 + (.66 if 't' in c_ else -.66)))
    light('AREA', (0, 6.5, 2.2), (.4, .6, 1), 60, size=3, rot=(math.radians(-90), 0, 0), name='scr_light')
    light('SPOT', (0, -24, 5.5), RED, 2500, size=math.radians(60), rot=(math.radians(75), 0, 0), name='alarm')
    cam, tgt = camera((0, 8.6, 2.2), (0, 3.6, 1.9), lens=32)
    bloom(.6)
    return cam


def plate_board():
    L.clear(); L.setup(W, H, frames=1, samples=SAMPLES)
    floor_stripes(); walls()
    # lab table with a chessboard; white pieces with glowing green eyes vs black pieces
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, .9), scale=(6, 6, .2))
    link(bpy.context.object, mat('table', (.06, .07, .08), metal=.6, rough=.35))
    lt, dk = mat('sq_l', (.88, .86, .74), rough=.35), mat('sq_d', (.38, .55, .27), rough=.35)
    for i in range(8):
        for j in range(8):
            bpy.ops.mesh.primitive_cube_add(size=1, location=(-2.1 + i * .6, -2.1 + j * .6, 1.02), scale=(.6, .6, .04))
            link(bpy.context.object, lt if (i + j) % 2 else dk)
    white, black = mat('wp', (.85, .9, .82), rough=.35), mat('bp', (.03, .03, .035), rough=.25, metal=.2)
    back = ['R', 'N', 'B', 'Q', 'K', 'B', 'N', 'R']
    for i in range(8):
        x = -2.1 + i * .6
        for kind, y, m, s in ((back[i], 2.1, black, .5), ('P', 1.5, black, .42), (back[i], -2.1, white, .5), ('P', -1.5, white, .42)):
            p = piece(kind, (x, y, 1.04), s, m)
            if m is white:
                top = max(zz for _, zz in PROF[kind]) * s + 1.04
                eyes((x, y + .2, top - .12 * s * 2), sep=.05, r=.02, col=(.5, 1, .2), strength=60, name='we')
    light('AREA', (0, 6, 3.5), (.4, .6, 1), 500, size=6, rot=(math.radians(-70), 0, 0), name='rim')
    light('SPOT', (0, 0, 7), (.9, .95, 1), 1300, size=math.radians(50), rot=(0, 0, 0), name='key')
    light('POINT', (0, -2.4, 2.2), GREEN, 180, name='toxic')
    light('SPOT', (0, -24, 5.5), RED, 2000, size=math.radians(60), rot=(math.radians(75), 0, 0), name='alarm')
    cam, tgt = camera((0, -7.2, 3.6), (0, 0, 1.1), lens=35)
    bloom(.7)
    return cam


def plate_hall_dark():
    global EYES
    EYES = False
    try:
        return plate_hall()
    finally:
        EYES = True


PLATES = dict(hall=plate_hall, hall_dark=plate_hall_dark, breach=plate_breach, gate=plate_gate, tube5=plate_tube5, monitor=plate_monitor, board=plate_board)

if __name__ == '__main__' and ARGS:
    outdir = ARGS[0]
    which = ARGS[1]
    W, H = (int(ARGS[2]), int(ARGS[3])) if len(ARGS) > 3 else (2400, 1350)
    SAMPLES = int(ARGS[4]) if len(ARGS) > 4 else 16
    os.makedirs(outdir, exist_ok=True)
    for name in (PLATES if which == 'all' else which.split(',')):
        POINTS.clear()
        cam = PLATES[name]()
        s = bpy.context.scene
        s.render.filepath = os.path.join(outdir, name + '.jpg')
        bpy.ops.render.render(write_still=True)
        json.dump(camera_points(cam), open(os.path.join(outdir, name + '.json'), 'w'), indent=1)
        print('PLATE', name)
