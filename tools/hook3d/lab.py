"""3D cinematic hook kit (Blender, bpy) - secret lab set, chess pieces, containment tubes, lights, camera.
Run: blender -b --python lab.py -- <shot> <out_prefix> [w h fps seconds]
"""
import bpy, math, sys, os, random
from mathutils import Vector

ARGS = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []


def clear():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def mat(name, base=(0.8, 0.8, 0.8), metal=0., rough=.5, emit=None, strength=0., alpha=1., transm=0.):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    p = m.node_tree.nodes['Principled BSDF']
    p.inputs['Base Color'].default_value = (*base, 1)
    p.inputs['Metallic'].default_value = metal
    p.inputs['Roughness'].default_value = rough
    if emit:
        p.inputs['Emission Color'].default_value = (*emit, 1)
        p.inputs['Emission Strength'].default_value = strength
    if alpha < 1:
        p.inputs['Alpha'].default_value = alpha
        m.surface_render_method = 'BLENDED'
    if transm:
        p.inputs['Transmission Weight'].default_value = transm
    return m


def emit_mat(name, col, strength):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    o = nt.nodes.new('ShaderNodeOutputMaterial')
    e = nt.nodes.new('ShaderNodeEmission')
    e.inputs['Color'].default_value = (*col, 1)
    e.inputs['Strength'].default_value = strength
    nt.links.new(e.outputs[0], o.inputs[0])
    return m


def link(ob, m):
    ob.data.materials.clear()
    ob.data.materials.append(m)
    return ob


def lathe(name, prof, segs=48):
    """profile: list of (radius, z) from bottom to top -> solid of revolution"""
    import bmesh
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    rings = []
    for r, z in prof:
        ring = [bm.verts.new((max(r, 1e-4) * math.cos(2 * math.pi * i / segs), max(r, 1e-4) * math.sin(2 * math.pi * i / segs), z)) for i in range(segs)]
        rings.append(ring)
    for a, b in zip(rings, rings[1:]):
        for i in range(segs):
            j = (i + 1) % segs
            bm.faces.new((a[i], a[j], b[j], b[i]))
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(ob)
    for f in me.polygons: f.use_smooth = True
    return ob


PAWN = [(.42, 0), (.42, .08), (.34, .14), (.30, .18), (.33, .22), (.22, .28), (.16, .45), (.13, .62), (.22, .66), (.22, .70), (.12, .73),
        (.17, .78), (.20, .86), (.18, .94), (.12, 1.0), (.04, 1.03), (0, 1.03)]
QUEEN = [(.48, 0), (.48, .09), (.38, .16), (.34, .20), (.37, .25), (.25, .32), (.17, .62), (.14, 1.05), (.27, 1.10), (.27, 1.15), (.16, 1.19),
         (.20, 1.30), (.27, 1.42), (.22, 1.46), (.12, 1.47), (.08, 1.56), (0, 1.58)]
KING = [(.48, 0), (.48, .09), (.38, .16), (.34, .20), (.37, .25), (.25, .32), (.17, .62), (.14, 1.10), (.27, 1.15), (.27, 1.20), (.16, 1.24),
        (.22, 1.38), (.18, 1.48), (.06, 1.52), (0, 1.52)]
ROOK = [(.46, 0), (.46, .09), (.36, .16), (.33, .20), (.36, .25), (.26, .31), (.24, .80), (.30, .84), (.32, 1.02), (.27, 1.02), (.27, .96), (0, .96)]
BISHOP = [(.44, 0), (.44, .09), (.35, .15), (.31, .19), (.34, .24), (.22, .30), (.15, .62), (.13, .86), (.22, .90), (.22, .94), (.12, .97),
          (.17, 1.06), (.19, 1.16), (.15, 1.26), (.08, 1.32), (.05, 1.38), (0, 1.40)]
PROF = dict(P=PAWN, Q=QUEEN, K=KING, R=ROOK, B=BISHOP, N=[(.46, 0), (0, 1.16)])


KNIGHT_BASE = [(.46, 0), (.46, .09), (.36, .16), (.32, .20), (.35, .25), (.24, .32), (.22, .40), (0, .40)]
KNIGHT_HEAD = [(-.24, .36), (.22, .36), (.20, .52), (.30, .66), (.40, .80), (.40, .88), (.30, .93), (.14, .98), (.08, 1.08),
               (.02, 1.16), (-.04, 1.06), (-.16, 1.00), (-.26, .86), (-.30, .66), (-.26, .50)]


def knight(name, m=None):
    import bmesh
    base = lathe(name + '_b', KNIGHT_BASE)
    me = bpy.data.meshes.new(name + '_h')
    bm = bmesh.new()
    th = .17
    fr = [bm.verts.new((x, -th, z)) for x, z in KNIGHT_HEAD]
    bk = [bm.verts.new((x, th, z)) for x, z in KNIGHT_HEAD]
    bm.faces.new(fr); bm.faces.new(list(reversed(bk)))
    n = len(fr)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((fr[i], bk[i], bk[j], fr[j]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me); bm.free()
    head = bpy.data.objects.new(name + '_h', me)
    bpy.context.collection.objects.link(head)
    head.parent = base
    bv = head.modifiers.new('bev', 'BEVEL'); bv.width = .05; bv.segments = 3
    return base, head


def smooth(ob, lv=2):
    sd = ob.modifiers.new('sub', 'SUBSURF'); sd.levels = lv; sd.render_levels = lv
    for f in ob.data.polygons: f.use_smooth = True


def piece(kind, loc, scale=1., m=None, name=None):
    if kind == 'N':
        ob, head = knight(name or 'N', m)
        if m: link(head, m)
        smooth(head, 1)
    else:
        ob = lathe(name or kind, PROF[kind])
    smooth(ob)
    ob.location = loc
    ob.scale = (scale,) * 3
    if m: link(ob, m)
    return ob


def eyes(loc, sep=.09, r=.035, col=(.3, 1, .25), strength=30, name='eye'):
    out = []
    m = emit_mat(name + '_m', col, strength)
    for sx in (-1, 1):
        bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=(loc[0] + sx * sep, loc[1], loc[2]), segments=16, ring_count=8)
        o = bpy.context.object
        o.name = name
        link(o, m)
        out.append(o)
    return out


def light(kind, loc, col, energy, size=.5, rot=None, name='L'):
    d = bpy.data.lights.new(name, kind)
    d.color = col
    d.energy = energy
    if kind == 'AREA': d.size = size
    if kind == 'SPOT': d.spot_size = size; d.spot_blend = .4
    if kind in ('POINT', 'SPOT'): d.shadow_soft_size = .1
    o = bpy.data.objects.new(name, d)
    o.location = loc
    if rot: o.rotation_euler = rot
    bpy.context.collection.objects.link(o)
    return o


def key(ob, path, frame, value, interp='BEZIER'):
    setattr(ob, path, value) if not isinstance(value, (list, tuple)) else setattr(ob, path, value)
    ob.keyframe_insert(data_path=path, frame=frame)
    for fc in (ob.animation_data.action.fcurves if ob.animation_data and ob.animation_data.action else []):
        for kp in fc.keyframe_points:
            if kp.co[0] == frame: kp.interpolation = interp


def camera(loc, look, lens=32):
    d = bpy.data.cameras.new('Cam')
    d.lens = lens
    o = bpy.data.objects.new('Cam', d)
    bpy.context.collection.objects.link(o)
    o.location = loc
    t = bpy.data.objects.new('CamTarget', None)
    bpy.context.collection.objects.link(t)
    t.location = look
    c = o.constraints.new('TRACK_TO')
    c.target = t
    c.track_axis = 'TRACK_NEGATIVE_Z'
    c.up_axis = 'UP_Y'
    bpy.context.scene.camera = o
    return o, t


def setup(w=960, h=540, fps=30, frames=150, engine='EEVEE', samples=8, fog=0, world=(0.004, 0.006, 0.01)):
    s = bpy.context.scene
    s.render.resolution_x, s.render.resolution_y = w, h
    s.render.fps = fps
    s.frame_start, s.frame_end = 1, frames
    if engine == 'EEVEE':
        s.render.engine = 'BLENDER_EEVEE_NEXT'
        s.eevee.taa_render_samples = samples
        s.eevee.use_volumetric_shadows = False
        s.eevee.volumetric_tile_size = '8'
        s.eevee.volumetric_end = 40
    else:
        s.render.engine = 'CYCLES'
        s.cycles.samples = samples
        s.cycles.use_denoising = True
    s.view_settings.view_transform = 'Standard'
    s.view_settings.look = 'Medium High Contrast'
    wd = bpy.data.worlds.new('W')
    s.world = wd
    wd.use_nodes = True
    nt = wd.node_tree
    nt.nodes['Background'].inputs['Color'].default_value = (*world, 1)
    nt.nodes['Background'].inputs['Strength'].default_value = 1
    if fog:
        v = nt.nodes.new('ShaderNodeVolumePrincipled')
        v.inputs['Density'].default_value = fog
        v.inputs['Color'].default_value = (.6, .8, .7, 1)
        nt.links.new(v.outputs[0], nt.nodes['World Output'].inputs['Volume'])
    s.render.image_settings.file_format = 'JPEG'
    s.render.image_settings.quality = 92
    return s


def floor_stripes(name='floor', size=40):
    bpy.ops.mesh.primitive_plane_add(size=size, location=(0, 0, 0))
    f = bpy.context.object
    f.name = name
    m = bpy.data.materials.new('floor_m')
    m.use_nodes = True
    nt = m.node_tree
    p = nt.nodes['Principled BSDF']
    p.inputs['Base Color'].default_value = (.025, .03, .035, 1)
    p.inputs['Roughness'].default_value = .18
    p.inputs['Metallic'].default_value = .3
    # hazard stripes down the corridor edges
    tc = nt.nodes.new('ShaderNodeTexCoord')
    sep = nt.nodes.new('ShaderNodeSeparateXYZ')
    nt.links.new(tc.outputs['Object'], sep.inputs[0])
    wave = nt.nodes.new('ShaderNodeTexWave')
    wave.bands_direction = 'DIAGONAL'
    wave.inputs['Scale'].default_value = 1.6
    wave.wave_profile = 'SAW'
    ramp = nt.nodes.new('ShaderNodeValToRGB')
    ramp.color_ramp.interpolation = 'CONSTANT'
    ramp.color_ramp.elements[0].color = (.02, .02, .02, 1)
    ramp.color_ramp.elements[1].position = .5
    ramp.color_ramp.elements[1].color = (.9, .6, .02, 1)
    nt.links.new(wave.outputs['Fac'], ramp.inputs[0])
    absx = nt.nodes.new('ShaderNodeMath'); absx.operation = 'ABSOLUTE'
    nt.links.new(sep.outputs['X'], absx.inputs[0])
    band = nt.nodes.new('ShaderNodeMapRange')
    band.interpolation_type = 'STEPPED'
    nt.links.new(absx.outputs[0], band.inputs['Value'])
    band.inputs['From Min'].default_value = 1.55
    band.inputs['From Max'].default_value = 1.85
    band.inputs['Steps'].default_value = 1
    win = nt.nodes.new('ShaderNodeMath'); win.operation = 'LESS_THAN'
    nt.links.new(absx.outputs[0], win.inputs[0]); win.inputs[1].default_value = 1.85
    both = nt.nodes.new('ShaderNodeMath'); both.operation = 'MULTIPLY'
    nt.links.new(band.outputs[0], both.inputs[0]); nt.links.new(win.outputs[0], both.inputs[1])
    mix = nt.nodes.new('ShaderNodeMix'); mix.data_type = 'RGBA'
    nt.links.new(both.outputs[0], mix.inputs['Factor'])
    mix.inputs['A'].default_value = (.025, .03, .035, 1)
    nt.links.new(ramp.outputs[0], mix.inputs['B'])
    nt.links.new(mix.outputs['Result'], p.inputs['Base Color'])
    link(f, m)
    return f


def tube(loc, label_col=(.25, 1, .3), liquid=(.15, .9, .25), strength=1.6, h=3.0, r=.75, name='tube'):
    x, y, z = loc
    parts = []
    metal = mat(name + '_metal', (.12, .13, .15), metal=1, rough=.35)
    bpy.ops.mesh.primitive_cylinder_add(radius=r + .12, depth=.35, location=(x, y, z + .175), vertices=48)
    parts.append(link(bpy.context.object, metal))
    bpy.ops.mesh.primitive_cylinder_add(radius=r + .12, depth=.35, location=(x, y, z + h + .175), vertices=48)
    parts.append(link(bpy.context.object, metal))
    ring = emit_mat(name + '_ring', label_col, 4)
    for zz in (z + .37, z + h - .02):
        bpy.ops.mesh.primitive_torus_add(major_radius=r + .1, minor_radius=.025, location=(x, y, zz), major_segments=48)
        parts.append(link(bpy.context.object, ring))
    # glowing liquid column (seen through the glass)
    liq = bpy.data.materials.new(name + '_liq')
    liq.use_nodes = True
    nt = liq.node_tree
    nt.nodes.clear()
    o = nt.nodes.new('ShaderNodeOutputMaterial')
    e = nt.nodes.new('ShaderNodeEmission'); e.inputs['Color'].default_value = (*liquid, 1); e.inputs['Strength'].default_value = strength
    tr = nt.nodes.new('ShaderNodeBsdfTransparent')
    mx = nt.nodes.new('ShaderNodeMixShader'); mx.inputs[0].default_value = .35
    nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(e.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], o.inputs[0])
    liq.surface_render_method = 'BLENDED'
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=h - .35, location=(x, y, z + .35 + (h - .35) / 2), vertices=48)
    lq = link(bpy.context.object, liq)
    lq.name = name + '_liquid'
    parts.append(lq)
    l = light('POINT', (x, y + .9, z + 1.4), liquid, 60, name=name + '_glow')
    parts.append(l)
    return parts


def shot_corridor(out, frames=150, w=960, h=540):
    clear()
    s = setup(w, h, frames=frames)
    floor_stripes()
    wallm = mat('wall', (.03, .04, .05), metal=.6, rough=.45)
    for sx in (-1, 1):
        bpy.ops.mesh.primitive_cube_add(size=1, location=(sx * 4.2, -10, 3), scale=(.2, 30, 6))
        link(bpy.context.object, wallm)
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, -10, 6.2), scale=(9, 30, .2))
    link(bpy.context.object, wallm)
    # ceiling light strips
    strip = emit_mat('strip', (.75, .9, 1), 3)
    for yy in range(-22, 4, 4):
        bpy.ops.mesh.primitive_cube_add(size=1, location=(0, yy, 6.05), scale=(1.6, .12, .03))
        link(bpy.context.object, strip)
    # tubes left and right, each with a dark piece silhouette and glowing eyes
    shade = mat('silhouette', (.01, .012, .01), rough=.6)
    kinds = ['P', 'B', 'R', 'K', 'Q']
    cols = [(.2, 1, .3), (.9, 1, .2), (.2, 1, .8), (1, .5, .1), (.7, .3, 1)]
    for i, k in enumerate(kinds):
        sx = -1 if i % 2 == 0 else 1
        y = -2 - i * 3.2
        x = sx * 2.6
        tube((x, y, 0), cols[i], cols[i], name=f'tube{i}')
        sc = 1.6 if k != 'Q' else 1.7
        p = piece(k, (x, y, .35), sc, shade, name=f'spec{i}')
        top = max(zz for _, zz in PROF[k]) * sc + .35
        eyes((x - sx * .0, y + .3 * 1, top * .78), sep=.11, r=.04, col=(1, .15, .1) if k == 'Q' else (.6, 1, .3), strength=60, name=f'eye{i}')
    # red alarm beacon at the far end
    red = light('SPOT', (0, -20, 5.5), (1, .1, .05), 1500, size=math.radians(55), rot=(math.radians(70), 0, 0), name='alarm')
    red.rotation_euler = (math.radians(70), 0, 0)
    for f in range(1, frames + 1, 1):
        red.rotation_euler[2] = math.radians(f * 12)
        red.keyframe_insert('rotation_euler', frame=f)
    fill = light('AREA', (0, 4, 5), (.6, .8, 1), 300, size=6, rot=(math.radians(-60), 0, 0), name='fill')
    cam, tgt = camera((0, 6, 1.7), (0, -6, 1.6), lens=30)
    cam.keyframe_insert('location', frame=1)
    cam.location = (0, -3, 1.9)
    cam.keyframe_insert('location', frame=frames)
    tgt.keyframe_insert('location', frame=1)
    tgt.location = (0, -16, 2.4)
    tgt.keyframe_insert('location', frame=frames)
    s.render.filepath = out
    return s


if __name__ == '__main__' and ARGS:
    shot = ARGS[0]
    out = ARGS[1]
    w, h = (int(ARGS[2]), int(ARGS[3])) if len(ARGS) > 3 else (960, 540)
    frames = int(ARGS[4]) if len(ARGS) > 4 else 150
    still = len(ARGS) > 5 and ARGS[5] == 'still'
    s = globals()['shot_' + shot](out, frames, w, h)
    if still:
        for f in (1, frames // 2, frames):
            s.frame_set(f)
            s.render.filepath = f'{out}{f:04d}.jpg'
            bpy.ops.render.render(write_still=True)
    else:
        bpy.ops.render.render(animation=True)
