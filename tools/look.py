"""Competitor look on a built short.blend: punchier colours, stronger sun, a bit brighter. Run after build.py:
blender -b P/build/short.blend -P tools/look.py      (saves the file in place)"""
import bpy, colorsys
sc = bpy.context.scene
try:
    sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Punchy"
except Exception as e:
    print("look:", e)
sc.view_settings.exposure = 0.2
sun = bpy.data.lights.get("SUN")
if sun and sun.animation_data and sun.animation_data.action:
    for fc in sun.animation_data.action.fcurves:
        if fc.data_path == "energy":
            for k in fc.keyframe_points:
                k.co[1] *= 1.35; k.handle_left[1] *= 1.35; k.handle_right[1] *= 1.35
for m in bpy.data.materials:
    if not m.use_nodes or any(n.type == "TEX_IMAGE" for n in m.node_tree.nodes):
        continue
    for n in m.node_tree.nodes:
        if n.type == "BSDF_PRINCIPLED" and not n.inputs["Base Color"].is_linked:
            r, g, b, a = n.inputs["Base Color"].default_value
            h, s, v = colorsys.rgb_to_hsv(r, g, b)
            n.inputs["Base Color"].default_value = (*colorsys.hsv_to_rgb(h, min(1, s * 1.18), v), a)
bpy.ops.wm.save_mainfile()
print("LOOK OK")
