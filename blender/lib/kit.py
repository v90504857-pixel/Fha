"""Shared Blender helpers: scene setup, materials, props, 2D-sprite actors, cameras."""
import bpy, bmesh, math, random, os, json
from mathutils import Vector, Euler

FPS = 30
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
SPR = os.path.join(ROOT, 'assets', 'sprites')
CARDS = os.path.join(ROOT, 'assets', 'cards')

def setp(o, k, v):
    try:
        if hasattr(o, k): setattr(o, k, v)
    except Exception: pass

# ------------------------------------------------------------------ context
class Ctx:
    def __init__(s, shot, words, env, preset):
        s.shot, s.words, s.env, s.preset = shot, words, env, preset
        s.t0, s.t1 = shot['t0'], shot['t1']
        s.f0, s.f1 = F(s.t0), F(s.t1) - 1
        s.rng = random.Random(shot['n'] * 77)
        s.cams = []; s.cam = None
    def W(s, word, nth=0, after=None):
        """start time (s) of the nth occurrence of `word` at/after `after` (default: shot start)."""
        after = s.t0 if after is None else after
        hits = [w for w in s.words if w[0] == word and w[1] >= after - 1e-6]
        return hits[nth][1]
    def WE(s, word, nth=0, after=None):
        after = s.t0 if after is None else after
        hits = [w for w in s.words if w[0] == word and w[1] >= after - 1e-6]
        return hits[nth][2]

def F(t): return int(round(t * FPS)) + 1            # seconds -> frame number

# ------------------------------------------------------------------ scene
PRESETS = {
 'draft':    dict(res=(540, 960),  samples=6,  step=2, gtao=False),
 'standard': dict(res=(720, 1280), samples=16, step=1, gtao=True),
 'final':    dict(res=(1080, 1920), samples=24, step=1, gtao=True),
 'test':     dict(res=(270, 480),  samples=3,  step=1, gtao=False),
 'look':     dict(res=(405, 720),  samples=6,  step=1, gtao=False),
}

def reset(preset):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene; sc.render.fps = FPS
    p = PRESETS[preset]; sc.render.resolution_x, sc.render.resolution_y = p['res']; sc.render.resolution_percentage = 100
    engines = [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties['engine'].enum_items]
    sc.render.engine = 'BLENDER_EEVEE_NEXT' if 'BLENDER_EEVEE_NEXT' in engines else 'BLENDER_EEVEE'
    ee = sc.eevee
    setp(ee, 'taa_render_samples', p['samples']); setp(ee, 'use_gtao', p['gtao']); setp(ee, 'use_soft_shadows', True)
    setp(ee, 'shadow_cube_size', '512'); setp(ee, 'shadow_cascade_size', '1024'); setp(ee, 'use_shadow_high_bitdepth', False)
    setp(ee, 'use_taa_reprojection', False)
    sc.view_settings.view_transform = 'Standard'
    sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGB'
    sc.render.film_transparent = False
    return sc

# ------------------------------------------------------------------ materials
def _bsdf(m): return m.node_tree.nodes['Principled BSDF']

def mat(name, col, rough=0.8, metal=0.0, emit=None, estr=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = _bsdf(m)
    b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    if emit is not None:
        for k in ('Emission Color', 'Emission'):
            if k in b.inputs: b.inputs[k].default_value = (*emit, 1); break
        if 'Emission Strength' in b.inputs: b.inputs['Emission Strength'].default_value = estr
    return m

def emit(name, col, strength=1.0):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    e = nt.nodes.new('ShaderNodeEmission'); e.inputs['Color'].default_value = (*col, 1); e.inputs['Strength'].default_value = strength
    o = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(e.outputs[0], o.inputs['Surface']); return m

def noisy(name, c1, c2, scale=1.5, bump=0.4, rough=0.85, wave=False, detail=8, stretch=(1, 1, 1)):
    m = mat(name, c1, rough); nt = m.node_tree; b = _bsdf(m); L = nt.links.new
    tc = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = stretch
    L(tc.outputs['Object'], mp.inputs['Vector'])
    if wave:
        tx = nt.nodes.new('ShaderNodeTexWave'); tx.bands_direction = 'Z'; tx.inputs['Scale'].default_value = scale; tx.inputs['Distortion'].default_value = 2.5
    else:
        tx = nt.nodes.new('ShaderNodeTexNoise'); tx.inputs['Scale'].default_value = scale; tx.inputs['Detail'].default_value = detail
    L(mp.outputs['Vector'], tx.inputs['Vector'])
    cr = nt.nodes.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].color = (*c1, 1); cr.color_ramp.elements[1].color = (*c2, 1)
    L(tx.outputs['Fac'], cr.inputs['Fac']); L(cr.outputs['Color'], b.inputs['Base Color'])
    bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = bump; L(tx.outputs['Fac'], bp.inputs['Height']); L(bp.outputs['Normal'], b.inputs['Normal'])
    return m

def blended(m):
    setp(m, 'blend_method', 'BLEND'); setp(m, 'surface_render_method', 'BLENDED'); setp(m, 'shadow_method', 'NONE'); setp(m, 'use_backface_culling', False)
    return m

def glow_mat(name, col, strength=2.0, power=2.0):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); L = nt.links.new
    uv = nt.nodes.new('ShaderNodeTexCoord'); d = nt.nodes.new('ShaderNodeVectorMath'); d.operation = 'DISTANCE'
    d.inputs[1].default_value = (0.5, 0.5, 0); L(uv.outputs['UV'], d.inputs[0])
    sc = nt.nodes.new('ShaderNodeMath'); sc.operation = 'MULTIPLY_ADD'; sc.inputs[1].default_value = -2.0; sc.inputs[2].default_value = 1.0; L(d.outputs['Value'], sc.inputs[0])
    cl = nt.nodes.new('ShaderNodeMath'); cl.operation = 'MAXIMUM'; cl.inputs[1].default_value = 0; L(sc.outputs[0], cl.inputs[0])
    pw = nt.nodes.new('ShaderNodeMath'); pw.operation = 'POWER'; pw.inputs[1].default_value = power; L(cl.outputs[0], pw.inputs[0])
    e = nt.nodes.new('ShaderNodeEmission'); e.inputs['Color'].default_value = (*col, 1); e.inputs['Strength'].default_value = strength
    t = nt.nodes.new('ShaderNodeBsdfTransparent'); mx = nt.nodes.new('ShaderNodeMixShader'); L(pw.outputs[0], mx.inputs[0]); L(t.outputs[0], mx.inputs[1]); L(e.outputs[0], mx.inputs[2])
    o = nt.nodes.new('ShaderNodeOutputMaterial'); L(mx.outputs[0], o.inputs['Surface']); return blended(m)

def image_card_mat(name, path, strength=1.0, tint=None):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); L = nt.links.new
    t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(path, check_existing=True); t.extension = 'CLIP'
    e = nt.nodes.new('ShaderNodeEmission'); e.inputs['Strength'].default_value = strength
    if tint:
        mul = nt.nodes.new('ShaderNodeMix'); mul.data_type = 'RGBA'; mul.blend_type = 'MULTIPLY'; mul.inputs[0].default_value = 1.0
        mul.inputs[7].default_value = (*tint, 1); L(t.outputs['Color'], mul.inputs[6]); L(mul.outputs[2], e.inputs['Color'])
    else: L(t.outputs['Color'], e.inputs['Color'])
    tr = nt.nodes.new('ShaderNodeBsdfTransparent'); mx = nt.nodes.new('ShaderNodeMixShader')
    L(t.outputs['Alpha'], mx.inputs[0]); L(tr.outputs[0], mx.inputs[1]); L(e.outputs[0], mx.inputs[2])
    o = nt.nodes.new('ShaderNodeOutputMaterial'); L(mx.outputs[0], o.inputs['Surface']); return blended(m)

# ------------------------------------------------------------------ objects
def _fin(o, m=None, bevel=0.0, smooth=True):
    if m is not None: o.data.materials.append(m)
    if bevel: 
        b = o.modifiers.new('bev', 'BEVEL'); b.width = bevel; b.segments = 2; b.limit_method = 'ANGLE'
    if smooth: 
        for p in o.data.polygons: p.use_smooth = True
    return o

def box(loc, dim, m, rot=(0, 0, 0), bevel=0.0, name='box'):
    bpy.ops.mesh.primitive_cube_add(location=loc, rotation=rot); o = bpy.context.object; o.name = name
    o.scale = (dim[0] / 2, dim[1] / 2, dim[2] / 2); o.data.materials.append(m)
    if bevel:
        bpy.ops.object.transform_apply(scale=True)
        b = o.modifiers.new('bev', 'BEVEL'); b.width = bevel; b.segments = 2
    return o

def cyl(loc, r, h, m, rot=(0, 0, 0), verts=16, r2=None, name='cyl'):
    if r2 is None:
        bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=h, location=loc, rotation=rot)
    else:
        bpy.ops.mesh.primitive_cone_add(vertices=verts, radius1=r, radius2=r2, depth=h, location=loc, rotation=rot)
    o = bpy.context.object; o.name = name; return _fin(o, m)

def sphere(loc, r, m, scale=(1, 1, 1), seg=24, name='sph'):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=max(8, seg // 2), radius=r, location=loc)
    o = bpy.context.object; o.scale = scale; o.name = name; return _fin(o, m)

def between(p0, p1, r, m, verts=8):
    p0, p1 = Vector(p0), Vector(p1); d = p1 - p0
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=d.length, location=(p0 + p1) / 2)
    o = bpy.context.object; o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = d.to_track_quat('Z', 'Y'); o.data.materials.append(m); return o

def lathe(profile, loc, m, steps=28, scale=1.0, name='lathe'):
    me = bpy.data.meshes.new(name); me.from_pydata([(x * scale, 0, z * scale) for x, z in profile], [(i, i + 1) for i in range(len(profile) - 1)], [])
    o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o); o.location = loc
    sm = o.modifiers.new('screw', 'SCREW'); sm.axis = 'Z'; sm.steps = steps; sm.render_steps = steps; sm.angle = math.tau; sm.use_normal_calculate = True
    me.materials.append(m)
    bpy.context.view_layer.objects.active = o; bpy.ops.object.modifier_apply(modifier='screw')
    for p in me.polygons: p.use_smooth = True
    return o

def prism(loc, w, d, h, m, name='roof'):
    """gable roof: ridge along X, w wide (x), d deep (y), h tall (z)."""
    v = [(-w/2, -d/2, 0), (w/2, -d/2, 0), (w/2, d/2, 0), (-w/2, d/2, 0), (-w/2, 0, h), (w/2, 0, h)]
    f = [(0, 1, 5, 4), (2, 3, 4, 5), (0, 4, 3), (1, 2, 5), (3, 2, 1, 0)]
    me = bpy.data.meshes.new(name); me.from_pydata(v, [], f); me.update()
    o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o); o.location = loc; me.materials.append(m); return o

def ribbon(pts_top, z_bottom, m, y, name='hills'):
    """flat silhouette strip in the XZ plane at depth y (pts_top = [(x,z),...])."""
    v = []; f = []
    for i, (x, z) in enumerate(pts_top):
        v += [(x, y, z_bottom), (x, y, z)]
        if i: f.append((2*i-2, 2*i, 2*i+1, 2*i-1))
    me = bpy.data.meshes.new(name); me.from_pydata(v, [], f); me.update()
    o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o); me.materials.append(m); return o

def plane(loc, w, h, m, rot=(math.radians(90), 0, 0), name='plane'):
    bpy.ops.mesh.primitive_plane_add(size=1, location=loc, rotation=rot); o = bpy.context.object; o.scale = (w, h, 1); o.name = name
    o.data.materials.append(m); return o

def beam(p0, p1, w0, w1, col, strength=0.5, name='beam'):
    p0, p1 = Vector(p0), Vector(p1); d = (p1 - p0).normalized(); side = d.cross(Vector((0, 0, 1)))
    if side.length < 1e-3: side = Vector((1, 0, 0))
    side.normalize(); v = [p0 - side * w0 / 2, p0 + side * w0 / 2, p1 + side * w1 / 2, p1 - side * w1 / 2]
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(x) for x in v], [], [(0, 1, 2, 3)]); me.update()
    uv = me.uv_layers.new(); 
    for l, c in zip(me.polygons[0].loop_indices, [(0, 0), (1, 0), (1, 1), (0, 1)]): uv.data[l].uv = c
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); L = nt.links.new
    tc = nt.nodes.new('ShaderNodeTexCoord'); sp = nt.nodes.new('ShaderNodeSeparateXYZ'); L(tc.outputs['UV'], sp.inputs[0])
    edge = nt.nodes.new('ShaderNodeMath'); edge.operation = 'PINGPONG'; edge.inputs[1].default_value = 0.5; L(sp.outputs['X'], edge.inputs[0])
    e2 = nt.nodes.new('ShaderNodeMath'); e2.operation = 'MULTIPLY'; e2.inputs[1].default_value = 2.0; L(edge.outputs[0], e2.inputs[0])
    fade = nt.nodes.new('ShaderNodeMath'); fade.operation = 'SUBTRACT'; fade.inputs[0].default_value = 1.0; L(sp.outputs['Y'], fade.inputs[1])
    a = nt.nodes.new('ShaderNodeMath'); a.operation = 'MULTIPLY'; L(e2.outputs[0], a.inputs[0]); L(fade.outputs[0], a.inputs[1])
    em = nt.nodes.new('ShaderNodeEmission'); em.inputs['Color'].default_value = (*col, 1); em.inputs['Strength'].default_value = strength
    t = nt.nodes.new('ShaderNodeBsdfTransparent'); mx = nt.nodes.new('ShaderNodeMixShader'); L(a.outputs[0], mx.inputs[0]); L(t.outputs[0], mx.inputs[1]); L(em.outputs[0], mx.inputs[2])
    o2 = nt.nodes.new('ShaderNodeOutputMaterial'); L(mx.outputs[0], o2.inputs['Surface']); blended(m)
    me.materials.append(m); o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o); return o

def dup(o, loc=None, rot=None, scale=None):
    n = o.copy(); bpy.context.collection.objects.link(n)
    if loc is not None: n.location = loc
    if rot is not None: n.rotation_euler = rot
    if scale is not None: n.scale = scale
    return n

def parent(child, par):
    child.parent = par

def empty(loc=(0, 0, 0), name='empty'):
    o = bpy.data.objects.new(name, None); bpy.context.collection.objects.link(o); o.location = loc; return o

# ------------------------------------------------------------------ lights
def light(kind, loc, color=(1, 1, 1), power=100, size=0.5, rot=None, spot=None, shadow=True, name='light'):
    d = bpy.data.lights.new(name, kind); d.color = color; d.energy = power
    if kind in ('POINT', 'SPOT'): d.shadow_soft_size = size
    if kind == 'SUN': d.angle = size
    if kind == 'AREA': d.size = size
    if kind == 'SPOT': d.spot_size = spot or math.radians(60); d.spot_blend = 0.4
    setp(d, 'use_shadow', shadow)
    o = bpy.data.objects.new(name, d); bpy.context.collection.objects.link(o); o.location = loc
    if rot is not None: o.rotation_euler = rot
    return o

def aim(o, target):
    d = Vector(target) - Vector(o.location); o.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()

def flicker(o, f0, f1, base, amp=0.15, step=2, seed=1):
    r = random.Random(seed); d = o.data
    for f in range(f0, f1 + 1, step):
        d.energy = base * (1 + r.uniform(-amp, amp)); d.keyframe_insert('energy', frame=f)

# ------------------------------------------------------------------ world
def sky(ctx, horizon, zenith, stars=0.0, strength=1.0):
    sc = bpy.context.scene; w = bpy.data.worlds.new('sky'); sc.world = w; w.use_nodes = True; nt = w.node_tree; L = nt.links.new
    bg = nt.nodes['Background']; bg.inputs['Strength'].default_value = strength
    tc = nt.nodes.new('ShaderNodeTexCoord'); sp = nt.nodes.new('ShaderNodeSeparateXYZ'); L(tc.outputs['Generated'], sp.inputs[0])
    cr = nt.nodes.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].position = 0.0; cr.color_ramp.elements[1].position = 0.75
    cr.color_ramp.elements[0].color = (*horizon, 1); cr.color_ramp.elements[1].color = (*zenith, 1); L(sp.outputs['Z'], cr.inputs['Fac'])
    out = cr.outputs['Color']
    if stars > 0:
        nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 420; nz.inputs['Detail'].default_value = 0; L(tc.outputs['Generated'], nz.inputs['Vector'])
        sr = nt.nodes.new('ShaderNodeValToRGB'); sr.color_ramp.elements[0].position = 0.80; sr.color_ramp.elements[1].position = 0.83; L(nz.outputs['Fac'], sr.inputs['Fac'])
        zc = nt.nodes.new('ShaderNodeMath'); zc.operation = 'MAXIMUM'; zc.inputs[1].default_value = 0.0; L(sp.outputs['Z'], zc.inputs[0])
        hz = nt.nodes.new('ShaderNodeMath'); hz.operation = 'MULTIPLY'; L(sr.outputs['Color'], hz.inputs[0]); L(zc.outputs[0], hz.inputs[1])
        sm = nt.nodes.new('ShaderNodeMath'); sm.operation = 'MULTIPLY'; sm.inputs[1].default_value = stars * 6; L(hz.outputs[0], sm.inputs[0])
        ad = nt.nodes.new('ShaderNodeMix'); ad.data_type = 'RGBA'; ad.blend_type = 'ADD'; ad.inputs[0].default_value = 1.0
        L(out, ad.inputs[6]); L(sm.outputs[0], ad.inputs[7]); out = ad.outputs[2]
    L(out, bg.inputs['Color'])

def moon(loc, r=6, col=(0.85, 0.9, 1.0), halo=5.0, strength=4.0, cam=None):
    m = sphere(loc, r, emit('moon', col, strength), seg=32, name='moon')
    g = glow_card(loc, r * halo, (0.55, 0.65, 1.0), 1.2, 'moonhalo', cam); g.location.y += 0.5
    return m

def glow_card(loc, size, col, strength=2.0, name='glow', cam=None, power=2.0):
    o = plane(loc, size, size, glow_mat(name, col, strength, power), name=name)
    if cam is not None:
        c = o.constraints.new('TRACK_TO'); c.target = cam; c.track_axis = 'TRACK_Z'; c.up_axis = 'UP_Y'
    return o

def ground(y_center, w, d, m, amp=0.25, res=120, z=0):
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=res, y_subdivisions=res, size=1, location=(0, y_center, z)); g = bpy.context.object
    g.scale = (w, d, 1); bpy.ops.object.transform_apply(scale=True)
    tex = bpy.data.textures.new('lumps', 'CLOUDS'); tex.noise_scale = 1.8
    dm = g.modifiers.new('disp', 'DISPLACE'); dm.texture = tex; dm.strength = amp; dm.mid_level = 0.5
    g.data.materials.append(m); 
    for p in g.data.polygons: p.use_smooth = True
    return g

def hills(y, col, base, amp, seed, x0=-80, x1=80, freq=0.07):
    r = random.Random(seed); ph = [r.uniform(0, 6) for _ in range(3)]
    pts = [(x, base + amp * (0.55 * math.sin(x * freq + ph[0]) + 0.3 * math.sin(x * freq * 2.7 + ph[1]) + 0.15 * math.sin(x * freq * 6 + ph[2]))) for x in [x0 + i * 2 for i in range(int((x1 - x0) / 2) + 1)]]
    return ribbon(pts, base - 40, emit('hill%d' % seed, col, 1.0), y)

def mist(y, z0, z1, col, alpha=0.5, w=200, name='mist'):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); L = nt.links.new
    tc = nt.nodes.new('ShaderNodeTexCoord'); sp = nt.nodes.new('ShaderNodeSeparateXYZ'); L(tc.outputs['UV'], sp.inputs[0])
    pp = nt.nodes.new('ShaderNodeMath'); pp.operation = 'PINGPONG'; pp.inputs[1].default_value = 0.5; L(sp.outputs['Y'], pp.inputs[0])
    mu = nt.nodes.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'; mu.inputs[1].default_value = 2 * alpha; L(pp.outputs[0], mu.inputs[0])
    e = nt.nodes.new('ShaderNodeEmission'); e.inputs['Color'].default_value = (*col, 1); t = nt.nodes.new('ShaderNodeBsdfTransparent'); mx = nt.nodes.new('ShaderNodeMixShader')
    L(mu.outputs[0], mx.inputs[0]); L(t.outputs[0], mx.inputs[1]); L(e.outputs[0], mx.inputs[2]); o2 = nt.nodes.new('ShaderNodeOutputMaterial'); L(mx.outputs[0], o2.inputs['Surface']); blended(m)
    return plane((0, y, (z0 + z1) / 2), w, z1 - z0, m, name=name)

# ------------------------------------------------------------------ compositor
def grade(vig=0.45, glare=True, sepia=0.0, glare_thr=0.85, contrast=0.0):
    sc = bpy.context.scene; sc.use_nodes = True; nt = sc.node_tree; nt.nodes.clear(); L = nt.links.new
    rl = nt.nodes.new('CompositorNodeRLayers'); out = rl.outputs['Image']
    if glare:
        g = nt.nodes.new('CompositorNodeGlare'); g.glare_type = 'FOG_GLOW'; g.quality = 'MEDIUM'; g.threshold = glare_thr; g.size = 7; g.mix = -0.3
        L(out, g.inputs['Image']); out = g.outputs['Image']
    if sepia > 0:
        cb = nt.nodes.new('CompositorNodeColorBalance'); cb.correction_method = 'LIFT_GAMMA_GAIN'
        cb.lift = (1.0 + .05 * sepia, 1.0, 1.0 - .08 * sepia); cb.gamma = (1.0 + .10 * sepia, 1.0, 1.0 - .22 * sepia); cb.gain = (1.0 + .12 * sepia, 1.0, 1.0 - .3 * sepia)
        hs = nt.nodes.new('CompositorNodeHueSat'); hs.inputs['Saturation'].default_value = 1.0 - .55 * sepia
        L(out, hs.inputs['Image']); L(hs.outputs['Image'], cb.inputs['Image']); out = cb.outputs['Image']
    if vig > 0:
        el = nt.nodes.new('CompositorNodeEllipseMask'); el.width = 0.95; el.height = 0.95; el.x = 0.5; el.y = 0.5
        bl = nt.nodes.new('CompositorNodeBlur'); bl.filter_type = 'GAUSS'; bl.size_x = int(sc.render.resolution_x * 0.28); bl.size_y = int(sc.render.resolution_y * 0.28)
        L(el.outputs['Mask'], bl.inputs['Image'])
        ma = nt.nodes.new('CompositorNodeMath'); ma.operation = 'MULTIPLY_ADD'; ma.inputs[1].default_value = vig; ma.inputs[2].default_value = 1 - vig; L(bl.outputs['Image'], ma.inputs[0])
        mx = nt.nodes.new('CompositorNodeMixRGB'); mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = 1.0; L(out, mx.inputs[1]); L(ma.outputs[0], mx.inputs[2]); out = mx.outputs['Image']
    co = nt.nodes.new('CompositorNodeComposite'); L(out, co.inputs['Image'])

# ------------------------------------------------------------------ camera
class Cam:
    def __init__(s, ctx, name='cam', lens=28):
        d = bpy.data.cameras.new(name); d.lens = lens; d.clip_start = 0.05; d.clip_end = 900; d.sensor_fit = 'HORIZONTAL'; d.sensor_width = 36
        s.obj = bpy.data.objects.new(name, d); bpy.context.collection.objects.link(s.obj)
        s.tgt = empty((0, 5, 1), name + '_tgt'); c = s.obj.constraints.new('TRACK_TO'); c.target = s.tgt; c.track_axis = 'TRACK_NEGATIVE_Z'; c.up_axis = 'UP_Y'
        ctx.cams.append(s)
        if ctx.cam is None: ctx.cam = s.obj; bpy.context.scene.camera = s.obj
    def key(s, t, pos, look, lens=None, ease='BEZIER'):
        f = F(t); s.obj.location = pos; s.tgt.location = look
        s.obj.keyframe_insert('location', frame=f); s.tgt.keyframe_insert('location', frame=f)
        if lens is not None: s.obj.data.lens = lens; s.obj.data.keyframe_insert('lens', frame=f)
        for o in (s.obj, s.tgt):
            if o.animation_data and o.animation_data.action:
                for fc in o.animation_data.action.fcurves:
                    for k in fc.keyframe_points:
                        if k.co[0] == f: k.interpolation = ease
        if s.obj.data.animation_data and s.obj.data.animation_data.action:
            for fc in s.obj.data.animation_data.action.fcurves:
                for k in fc.keyframe_points:
                    if k.co[0] == f: k.interpolation = ease
    def shake(s, t0, t1, amp=0.03, step=2, seed=3):
        r = random.Random(seed); 
        for f in range(F(t0), F(t1) + 1, step):
            bpy.context.scene.frame_set(f)
            for o in (s.obj,):
                pass
        # shake is applied through the look-at target (cheap and robust)
        base = {}
        a = s.tgt.animation_data
        for f in range(F(t0), F(t1) + 1, step):
            bpy.context.scene.frame_set(f); p = s.tgt.matrix_world.translation.copy()
            s.tgt.location = (p.x + r.uniform(-amp, amp), p.y, p.z + r.uniform(-amp, amp)); s.tgt.keyframe_insert('location', frame=f)
    def dof(s, dist, fstop=2.0, t=None):
        d = s.obj.data; d.dof.use_dof = True; d.dof.aperture_fstop = fstop; d.dof.focus_distance = dist
        if t is not None: d.dof.keyframe_insert('focus_distance', frame=F(t))

def cut(ctx, cam, t):
    m = bpy.context.scene.timeline_markers.new('cut%d' % F(t), frame=F(t)); m.camera = cam.obj

def finish_markers(ctx):
    """make the first camera active from the shot start (markers handle later cuts)."""
    sc = bpy.context.scene
    if ctx.cams:
        m = sc.timeline_markers.new('start', frame=ctx.f0); m.camera = ctx.cams[0].obj

# ------------------------------------------------------------------ keyframe helpers
def kf(o, path, t, val, idx=None, interp=None):
    f = F(t)
    if idx is None: setattr(o, path, val); o.keyframe_insert(path, frame=f)
    else: getattr(o, path)[idx] = val; o.keyframe_insert(path, index=idx, frame=f)
    if interp and o.animation_data:
        for fc in o.animation_data.action.fcurves:
            for k in fc.keyframe_points:
                if k.co[0] == f: k.interpolation = interp

def show(o, t0, t1=None):
    """visible only between t0 and t1 (seconds)."""
    ons = [(t0, True)] + ([(t1, False)] if t1 is not None else [])
    o.hide_render = o.hide_viewport = True; o.keyframe_insert('hide_render', frame=1); o.keyframe_insert('hide_viewport', frame=1)
    for t, on in ons:
        o.hide_render = o.hide_viewport = not on; o.keyframe_insert('hide_render', frame=F(t)); o.keyframe_insert('hide_viewport', frame=F(t))
    for fc in (o.animation_data.action.fcurves if o.animation_data else []):
        if fc.data_path in ('hide_render', 'hide_viewport'):
            for k in fc.keyframe_points: k.interpolation = 'CONSTANT'

def swing(o, t0, t1, amp0, amp1, period, axis=1, f_step=1, phase=0.0):
    for f in range(F(t0), F(t1) + 1, f_step):
        t = (f - 1) / FPS; u = (t - t0) / max(1e-6, t1 - t0); a = amp0 + (amp1 - amp0) * u
        o.rotation_euler[axis] = math.radians(a) * math.sin(math.tau * (t - t0) / period + phase); o.keyframe_insert('rotation_euler', index=axis, frame=f)

def arc(o, t0, t1, p0, p1, h, n=8):
    for i in range(n + 1):
        u = i / n; t = t0 + (t1 - t0) * u
        o.location = (p0[0] + (p1[0] - p0[0]) * u, p0[1] + (p1[1] - p0[1]) * u, p0[2] + (p1[2] - p0[2]) * u + 4 * h * u * (1 - u)); o.keyframe_insert('location', frame=F(t))

# ------------------------------------------------------------------ 2D sprite actors
class Actor:
    PH = 384.0 / 327.0                      # plane height / character height (cell geometry)
    def __init__(s, ctx, kind, loc, height=1.75, flip=False, tint=(1, 1, 1), rim=(0.55, 0.65, 1.0), rim_k=0.9, shadow=True):
        s.ctx, s.kind, s.h, s.flip, s.tint, s.rim, s.rim_k = ctx, kind, height, flip, tint, rim, rim_k
        s.root = empty(loc, kind); s.planes = {}; s.cur = None; s.base = Vector(loc)
        if shadow:
            sh = plane((0, 0, 0.02), height * 0.42, height * 0.12, glow_mat('shadow', (0, 0, 0), 0.0, 1.0), rot=(0, 0, 0)); sh.parent = s.root; sh.location = (0, 0.0, 0.02)
            sh.data.materials.clear(); sh.data.materials.append(_shadow_mat()); s.shadow = sh
    def _plane(s, key, path, w_ratio):
        ph = s.h * Actor.PH; pw = ph * w_ratio
        o = plane((0, 0, 0), pw * (-1 if s.flip else 1), ph, sprite_mat(path, s.tint, s.rim, s.rim_k), name=s.kind + key)
        o.parent = s.root; o.location = (0, 0, ph / 2 - ph * 22 / 384.0); o.rotation_euler = (math.radians(90), 0, 0)
        o.hide_render = o.hide_viewport = True; s.planes[key] = o; return o
    def key_of(s, pose, expr, talk=False):
        return f"{pose}-{expr}{'-t' if talk else ''}"
    def get(s, pose, expr, talk=False):
        k = s.key_of(pose, expr, talk); p = os.path.join(SPR, f"{s.kind}__{k}.png")
        if not os.path.exists(p):                      # fall back to the closest drawn variant instead of crashing
            import glob
            cands = sorted(glob.glob(os.path.join(SPR, f"{s.kind}__*.png")))
            want = [c for c in cands if (f"__{pose}-" in c) and (c.endswith('-t.png') == talk)] or [c for c in cands if (f"-{expr}" in c) and (c.endswith('-t.png') == talk)] or cands
            print('WARN sprite missing, using', os.path.basename(want[0]), 'for', k); p = want[0]
            k = os.path.basename(p).split('__')[1][:-4]
        if k not in s.planes: s._plane(k, p, 256 / 384.0)
        return k
    def set(s, t, pose, expr, talk=False):
        k = s.get(pose, expr, talk); f = F(t)
        if s.cur == k: return
        for kk, o in s.planes.items():
            on = (kk == k); 
            if o.hide_render == (not on) and s.cur is not None and kk != s.cur and kk != k: continue
            o.hide_render = o.hide_viewport = not on
            o.keyframe_insert('hide_render', frame=f); o.keyframe_insert('hide_viewport', frame=f)
            if o.animation_data:
                for fc in o.animation_data.action.fcurves:
                    for kp in fc.keyframe_points: kp.interpolation = 'CONSTANT'
        s.cur = k
    def talk(s, t0, t1, pose, expr, thr=0.28):
        """mouth flaps with the real voice-over loudness between t0..t1 (seconds)."""
        env = s.ctx.env; state = None
        for f in range(F(t0), F(t1) + 1):
            i = f - 1; a = env[i] if i < len(env) else 0
            st = a > thr
            if st != state: s.set((f - 1) / FPS, pose, expr, st); state = st
        s.set(t1, pose, expr, False)
    def move(s, t, loc=None, rot=None, scale=None, interp='BEZIER'):
        if loc is not None: kf(s.root, 'location', t, loc, interp=interp)
        if rot is not None: kf(s.root, 'rotation_euler', t, rot, interp=interp)
        if scale is not None: kf(s.root, 'scale', t, scale, interp=interp)
    def alive(s, t0, t1, bob=0.012, twos=3, seed=5):
        """hand-drawn 'boil': tiny stepped wobble every `twos` frames + breathing bob."""
        r = random.Random(seed + hash(s.kind) % 50); base = s.root.location.copy()
        for f in range(F(t0), F(t1) + 1, twos):
            t = (f - 1) / FPS
            s.root.rotation_euler[1] = math.radians(r.uniform(-0.8, 0.8)); s.root.keyframe_insert('rotation_euler', index=1, frame=f)
            s.root.scale = (1 + r.uniform(-.008, .008), 1, 1 + r.uniform(-.008, .008)); s.root.keyframe_insert('scale', frame=f)
        for fc in (s.root.animation_data.action.fcurves if s.root.animation_data else []):
            if fc.data_path in ('rotation_euler', 'scale'):
                for k in fc.keyframe_points: k.interpolation = 'CONSTANT'

_SMAT = {}
def _shadow_mat():
    if 'shadow' not in _SMAT:
        m = glow_mat('contact', (0, 0, 0), 1.0, 1.0)
        nt = m.node_tree; e = [n for n in nt.nodes if n.type == 'EMISSION'][0]; e.inputs['Strength'].default_value = 0.0
        tr = [n for n in nt.nodes if n.type == 'BSDF_TRANSPARENT'][0]; mx = [n for n in nt.nodes if n.type == 'MIX_SHADER'][0]
        # black with soft alpha: mix transparent<->black emission(0)
        e.inputs['Color'].default_value = (0, 0, 0, 1); _SMAT['shadow'] = m
    return _SMAT['shadow']

def sprite_mat(path, tint, rim, rim_k):
    key = ('sp', path, tint, rim, rim_k)
    if key in _SMAT: return _SMAT[key]
    m = bpy.data.materials.new(os.path.basename(path)); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); L = nt.links.new
    img = bpy.data.images.load(path, check_existing=True)
    tc = nt.nodes.new('ShaderNodeTexCoord')
    def tex(dx, dy):
        mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Location'].default_value = (dx, dy, 0); L(tc.outputs['UV'], mp.inputs['Vector'])
        t = nt.nodes.new('ShaderNodeTexImage'); t.image = img; t.extension = 'CLIP'; L(mp.outputs['Vector'], t.inputs['Vector']); return t
    main = tex(0, 0); acc = None; n = 0
    for r in (0.012, 0.026):
        for k in range(8):
            a = math.tau * k / 8; t = tex(math.cos(a) * r * 0.667, math.sin(a) * r)
            if acc is None: acc = t.outputs['Alpha']
            else:
                ad = nt.nodes.new('ShaderNodeMath'); ad.operation = 'ADD'; L(acc, ad.inputs[0]); L(t.outputs['Alpha'], ad.inputs[1]); acc = ad.outputs[0]
            n += 1
    dv = nt.nodes.new('ShaderNodeMath'); dv.operation = 'MULTIPLY'; dv.inputs[1].default_value = rim_k * 1.5 / n; L(acc, dv.inputs[0])
    mxa = nt.nodes.new('ShaderNodeMath'); mxa.operation = 'MAXIMUM'; L(dv.outputs[0], mxa.inputs[0]); L(main.outputs['Alpha'], mxa.inputs[1])
    cl = nt.nodes.new('ShaderNodeMath'); cl.operation = 'MINIMUM'; cl.inputs[1].default_value = 1.0; L(mxa.outputs[0], cl.inputs[0])
    mul = nt.nodes.new('ShaderNodeMix'); mul.data_type = 'RGBA'; mul.blend_type = 'MULTIPLY'; mul.inputs[0].default_value = 1.0; mul.inputs[7].default_value = (*tint, 1); L(main.outputs['Color'], mul.inputs[6])
    cm = nt.nodes.new('ShaderNodeMix'); cm.data_type = 'RGBA'; cm.inputs[7].default_value = (rim[0] * 2.2, rim[1] * 2.2, rim[2] * 2.2, 1); L(main.outputs['Alpha'], cm.inputs[0]); L(mul.outputs[2], cm.inputs[7]); cm.inputs[6].default_value = (rim[0] * 2.2, rim[1] * 2.2, rim[2] * 2.2, 1)
    e = nt.nodes.new('ShaderNodeEmission'); e.inputs['Strength'].default_value = 1.0; L(cm.outputs[2], e.inputs['Color'])
    tr = nt.nodes.new('ShaderNodeBsdfTransparent'); mx = nt.nodes.new('ShaderNodeMixShader'); L(cl.outputs[0], mx.inputs[0]); L(tr.outputs[0], mx.inputs[1]); L(e.outputs[0], mx.inputs[2])
    o = nt.nodes.new('ShaderNodeOutputMaterial'); L(mx.outputs[0], o.inputs['Surface']); blended(m); _SMAT[key] = m; return m

def card(ctx, name, loc, w, h, face_cam=False, tint=None, strength=1.0, rot=(math.radians(90), 0, 0)):
    p = os.path.join(CARDS, name + '.png'); o = plane(loc, w, h, image_card_mat(name, p, strength, tint), rot=rot, name=name)
    if face_cam:
        c = o.constraints.new('TRACK_TO'); c.target = ctx.cam; c.track_axis = 'TRACK_Z'; c.up_axis = 'UP_Y'
    return o
