"""Renders the small inset pictures used on cards (kitten on a kitchen scale, kitten seen from behind)."""
import bpy, sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
bpy.ops.wm.open_mainfile(filepath=os.path.join(HERE, 'world.blend'))
import anim
S = bpy.context.scene
O = bpy.data.objects
os.makedirs(os.path.join(HERE, 'insets'), exist_ok=True)
anim.apply(0.1)
for o in O:
    if o.type == 'MESH' and not o.name.startswith(('K', 'Floor')):
        o.hide_render = True
for n in ('Mom',):
    for c in O[n].children_recursive:
        c.hide_render = True
for i in range(5):
    for c in O[f'K{i}'].children_recursive:
        c.hide_render = True


def m(name, col):
    mt = bpy.data.materials.new(name)
    mt.use_nodes = True
    b = mt.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = col
    b.inputs['Roughness'].default_value = 1
    return mt


X = 20.0
bpy.ops.mesh.primitive_cube_add(size=1, location=(X, 0, 0.04))
body = bpy.context.object; body.scale = (0.26, 0.24, 0.08); body.data.materials.append(m('sc_w', (0.92, 0.92, 0.9, 1)))
bpy.ops.mesh.primitive_cylinder_add(radius=0.13, depth=0.025, location=(X, 0.01, 0.095), vertices=48)
dish = bpy.context.object; dish.data.materials.append(m('sc_t', (0.12, 0.5, 0.45, 1)))
bpy.ops.mesh.primitive_plane_add(size=6, location=(X, 0, 0.0))
bg = bpy.context.object; bg.data.materials.append(m('sc_bg', (0.85, 0.83, 0.8, 1)))
S.render.resolution_x = S.render.resolution_y = 600
S.render.resolution_percentage = 100
cam = O['Cam']; tgt = O['CamTarget']


def shot(name, k, g, pos, yaw, mode, loc, look, scale_vis=True, eyes=False):
    for i in range(5):
        for c in O[f'K{i}'].children_recursive:
            c.hide_render = True
    anim.place_cat(k, pos=pos, yaw=yaw, mode=mode, g=g, eyes=eyes, head=(0, -0.1, 0))
    for o in (body, dish):
        o.hide_render = not scale_vis
    cam.location = loc; tgt.location = look
    bpy.context.view_layer.update()
    S.render.filepath = os.path.join(HERE, 'insets', name + '.png')
    bpy.ops.render.render(write_still=True)


top = 0.108
shot('scale_ok', 'K3', 1.0, (X - 0.02, 0.01, top), 0.3, 'tuck', (X + 0.25, -0.42, 0.42), (X, 0.0, 0.08))
shot('scale_low', 'K4', 0.86, (X - 0.02, 0.01, top), 0.3, 'tuck', (X + 0.25, -0.42, 0.42), (X, 0.0, 0.08))
shot('scale_big', 'K3', 1.6, (X - 0.03, 0.01, top), 0.3, 'tuck', (X + 0.25, -0.42, 0.42), (X, 0.0, 0.08))
shot('back', 'K1', 1.6, (X, 0.0, 0.0), math.pi / 2, 'loaf', (X, -0.45, 0.22), (X, 0.0, 0.1), scale_vis=False, eyes=True)
print('INSETS OK')
