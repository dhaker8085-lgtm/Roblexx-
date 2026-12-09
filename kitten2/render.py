"""render.py OUTDIR PERCENT f0 f1 [step]   or   render.py OUTDIR PERCENT t=1.5,t=20 ...  (times in seconds)
Writes OUTDIR/f_####.png and OUTDIR/a_####.json (2D anchors)."""
import bpy, sys, os, json, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
a = sys.argv[sys.argv.index('--') + 1:]
bpy.ops.wm.open_mainfile(filepath=os.path.join(HERE, 'world.blend'))
import anim
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector
S = bpy.context.scene
FPS = float(os.environ.get('FPS', '24'))
if os.environ.get('LINE'): S.view_layers[0].freestyle_settings.linesets[0].linestyle.thickness = float(os.environ['LINE'])
out = os.path.join(HERE, a[0]); os.makedirs(out, exist_ok=True)
S.render.resolution_percentage = int(a[1])
if a[2].startswith('t='):
    frames = [int(round(float(x[2:]) * FPS)) + 1 for x in a[2:]]
else:
    f0, f1 = int(a[2]), int(a[3]); step = int(a[4]) if len(a) > 4 else 1
    frames = list(range(f0, f1 + 1, step))
for f in frames:
    p = os.path.join(out, f'f_{f:04d}.png')
    if os.path.exists(p): continue
    t = (f - 1) / FPS
    anim.apply(t)
    anc = {}
    for k, v in anim.anchors(t).items():
        c = world_to_camera_view(S, S.camera, Vector(v))
        anc[k] = [round(c.x * 1080, 1), round((1 - c.y) * 1920, 1), round(c.z, 3)]
    json.dump(anc, open(os.path.join(out, f'a_{f:04d}.json'), 'w'))
    S.render.filepath = p
    bpy.ops.render.render(write_still=True)
