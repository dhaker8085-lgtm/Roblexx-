"""Render preview stills: stills.py SCALE t1 t2 ...  -> qa/s_<t>.png"""
import bpy, sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
bpy.ops.wm.open_mainfile(filepath=os.path.join(HERE, 'scene.blend'))
S = bpy.context.scene
S.render.resolution_percentage = int(args[0])
os.makedirs(os.path.join(HERE, 'qa'), exist_ok=True)
for a in args[1:]:
    f = int(float(a) * S.render.fps) + 1
    S.frame_set(f)
    S.render.filepath = os.path.join(HERE, 'qa', f's_{a}.png')
    bpy.ops.render.render(write_still=True)
