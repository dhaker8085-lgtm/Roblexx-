import bpy, sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
a = sys.argv[sys.argv.index('--') + 1:]
bpy.ops.wm.open_mainfile(filepath=os.path.join(HERE, 'scene.blend'))
S = bpy.context.scene
S.render.threads_mode = 'FIXED'; S.render.threads = int(a[2])
os.makedirs(os.path.join(HERE, 'frames'), exist_ok=True)
for f in range(int(a[0]), int(a[1]) + 1):
    p = os.path.join(HERE, 'frames', f'f_{f:04d}.png')
    if os.path.exists(p): continue
    S.frame_set(f); S.render.filepath = p
    bpy.ops.render.render(write_still=True)
