"""STONE ATLAS: one 14 s episode, every shot a pure function of time.
Usage: scene.py <assets> <out.png> <t seconds> [percent] [samples] [threads]"""
import bpy, sys, json, math, random
from mathutils import Vector, Quaternion, noise as mnoise
from shapely.geometry import shape, Polygon, MultiPoint, LineString
from shapely.ops import transform, unary_union, voronoi_diagram
A, OUT, T = sys.argv[1], sys.argv[2], float(sys.argv[3])
MACRO = 4 <= T < 6                       # the inserted close-up; every later shot keeps its own clock t
t = T if T < 6 else T - 2
PCT, SPP, THR = [int(a) for a in (sys.argv[4:] + ['33', '24', '4'][len(sys.argv) - 4:])]
SHOT = 0 if MACRO else 1 + sum(t >= x for x in (1.5, 4, 6.5, 9, 11))
ease = lambda a, b, x: (lambda u: u * u * (3 - 2 * u))(min(max((x - a) / (b - a), 0), 1))

bpy.ops.wm.read_factory_settings(use_empty=True)
S = bpy.context.scene; R = S.render
R.engine = 'CYCLES'; S.cycles.device = 'CPU'; S.cycles.samples = SPP; S.cycles.use_denoising = True; S.cycles.max_bounces = 4
S.cycles.sample_clamp_indirect = 3; S.cycles.adaptive_threshold = .04
if SHOT in (0, 2, 3): S.cycles.max_bounces = 1  # no water in frame: extra bounces only cost time
R.threads_mode = 'FIXED'; R.threads = THR; R.resolution_x = 1080; R.resolution_y = 960 if SHOT == 3 else 1920; R.resolution_percentage = PCT
S.view_settings.view_transform = 'AgX'; S.view_settings.look = 'AgX - Punchy'
def world(c, s):
    w = bpy.data.worlds.new('w'); S.world = w; w.use_nodes = True
    b = [n for n in w.node_tree.nodes if n.type == 'BACKGROUND'][0]; b.inputs[0].default_value = (*c, 1); b.inputs[1].default_value = s
def light(loc, at, sx, sy, power, col, glossy=True, roll=0):
    l = bpy.data.lights.new('l', 'AREA'); l.shape = 'RECTANGLE'; l.size = sx; l.size_y = sy; l.energy = power; l.color = col
    o = bpy.data.objects.new('l', l); o.location = loc; o.visible_glossy = glossy; o.visible_camera = False
    o.rotation_euler = ((Vector(at) - Vector(loc)).to_track_quat('-Z', 'Y') @ Quaternion((0, 0, 1), roll)).to_euler(); S.collection.objects.link(o)
def camera(loc, at, lens=50, dof=None):
    c = bpy.data.cameras.new('c'); c.lens = lens; k = bpy.data.objects.new('c', c); k.location = loc
    k.rotation_euler = (Vector(at) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); S.collection.objects.link(k); S.camera = k
    if dof: c.dof.use_dof = True; c.dof.focus_distance = dof[0]; c.dof.aperture_fstop = dof[1]

# ------------------------------------------------------------ shader helpers
class Mat:
    def __init__(s, name):
        s.m = bpy.data.materials.new(name); s.m.use_nodes = True; s.T = s.m.node_tree; s.N = s.T.nodes
        s.P = [n for n in s.N if n.type == 'BSDF_PRINCIPLED'][0]
    def put(s, sock, v):
        if isinstance(v, bpy.types.NodeSocket): s.T.links.new(v, sock)
        elif isinstance(v, tuple) and len(v) == 3 and sock.type == 'RGBA': sock.default_value = (*v, 1)
        else: sock.default_value = v
    def nd(s, ty, ins={}, **k):
        n = s.N.new(ty)
        for a, v in k.items(): setattr(n, a, v)
        for a, v in ins.items(): s.put(n.inputs[a], v)
        return n
    def f(s, op, a, b=0.): return s.nd('ShaderNodeMath', {0: a, 1: b}, operation=op).outputs[0]
    def v(s, op, a, b): n = s.nd('ShaderNodeVectorMath', {0: a, 1: b}, operation=op); return n.outputs[1 if op == 'DOT_PRODUCT' else 0]
    def sc(s, a, k): n = s.nd('ShaderNodeVectorMath', {0: a}, operation='SCALE'); s.put(n.inputs['Scale'], k); return n.outputs[0]
    def step(s, x, a, b): return s.nd('ShaderNodeMapRange', {0: x, 1: a, 2: b}, interpolation_type='SMOOTHSTEP').outputs[0]
    def noise(s, co, scale, det=5., dist=0.): return s.nd('ShaderNodeTexNoise', {'Vector': co, 'Scale': scale, 'Detail': det, 'Distortion': dist})
    def vor(s, co, scale, feature='F1'): return s.nd('ShaderNodeTexVoronoi', {'Vector': co, 'Scale': scale}, feature=feature)
    def ramp(s, x, stops):
        n = s.N.new('ShaderNodeValToRGB'); s.put(n.inputs[0], x); r = n.color_ramp
        while len(r.elements) < len(stops): r.elements.new(.5)
        for e, (p, c) in zip(r.elements, stops): e.position = p; e.color = (*c, 1)
        return n.outputs[0]
    def mix(s, k, a, b, ty='RGBA'):
        n = s.N.new('ShaderNodeMix'); n.data_type = ty; i = [x for x in n.inputs if x.enabled]
        for so, v in zip(i, (k, a, b)): s.put(so, v)
        return [x for x in n.outputs if x.enabled][0]
    def obj(s): return s.nd('ShaderNodeTexCoord').outputs['Object']
    def sep(s, c): return s.nd('ShaderNodeSeparateColor', {0: c}).outputs

HUES = [(.10, (.10, .02, .55)), (.26, (.01, .10, .95)), (.42, (.0, .50, .85)), (.55, (.0, .80, .42)), (.66, (.25, .90, .06)), (.78, (1., .52, .02)), (.92, (1., .06, .03))]
def opal(M, co, s=1., gamma=1.):
    """Play of colour: every cell is one flash with its own hue, grain and viewing angle, so it shimmers as the camera moves."""
    warp = M.v('ADD', co, M.sc(M.v('SUBTRACT', M.noise(co, 1.3 * s, 3.).outputs['Color'], (.5, .5, .5)), .55 / s))
    fine = M.v('ADD', warp, M.sc(M.v('SUBTRACT', M.noise(co, 7. * s, 4.).outputs['Color'], (.5, .5, .5)), .10 / s))
    zone = M.noise(co, .75 * s, 2.).outputs[0]; view = M.nd('ShaderNodeNewGeometry').outputs['Incoming']
    total = None
    for scale, edge, gain, thr in ((2.6, .16, 1., .52), (7.5, .10, .8, .50), (21., .08, .5, .56)):
        c = M.vor(fine, scale * s).outputs['Color']; rnd = M.v('SUBTRACT', c, (.5, .5, .5)); r, g, b = M.sep(c)[:3]
        soft = M.step(M.vor(fine, scale * s, 'DISTANCE_TO_EDGE').outputs[0], 0., edge)
        hue = M.f('ADD', M.f('MULTIPLY', r, .78), M.f('SUBTRACT', M.f('MULTIPLY', zone, 1.5), .62))
        grain = M.f('ADD', M.f('MULTIPLY', M.f('SINE', M.f('MULTIPLY', M.v('DOT_PRODUCT', fine, rnd), 95. * s)), .24), .76)
        lobe = M.step(M.f('ADD', g, M.f('MULTIPLY', M.v('DOT_PRODUCT', view, rnd), .9)), thr - .22, thr + .34)
        lay = M.sc(M.ramp(hue, HUES), M.f('MULTIPLY', M.f('MULTIPLY', M.f('MULTIPLY', soft, grain), lobe), gain))
        total = lay if total is None else M.v('ADD', total, lay)
    return M.v('ADD', M.nd('ShaderNodeGamma', {0: total, 1: gamma}).outputs[0], (.004, .016, .045))
def silk(M, co, s=1., phase=0., grain=1., layers=((.35, .95, .30), (1.35, 1.7, .17), (-.55, 2.7, .08), (.85, 4.6, .02))):
    """Close-up opal: stacked sheets of silky strokes. Each sheet has its own direction, depth (parallax) and flash angle."""
    G = M.nd('ShaderNodeNewGeometry').outputs; view = M.nd('ShaderNodeVectorTransform', {0: G['Incoming']}, vector_type='VECTOR', convert_from='WORLD', convert_to='OBJECT').outputs[0]
    milk = M.noise(co, 1.1 * s, 6., .6).outputs[0]
    out = M.mix(M.step(milk, .38, .72), (.002, .006, .022), (.012, .050, .115)); wob = M.sc(M.v('SUBTRACT', M.noise(co, .9 * s, 3.).outputs['Color'], (.5, .5, .5)), .26 / s)
    for i, (ang, sc, deep) in enumerate(layers):
        p = M.v('ADD', M.v('SUBTRACT', co, M.sc(view, deep / s)), wob)
        q = M.nd('ShaderNodeVectorRotate', {'Vector': p, 'Angle': ang}, rotation_type='Z_AXIS').outputs[0]
        stretch = lambda a, b: M.v('MULTIPLY', q, (a * s, b * s, 1. * s))
        ragged = M.f('SUBTRACT', M.noise(stretch(1.6, 34.), 1., 4.).outputs[0], .5); fray = M.f('SUBTRACT', M.noise(stretch(3., 120.), 1., 3.).outputs[0], .5)
        shift = M.nd('ShaderNodeCombineXYZ', {0: M.f('ADD', M.f('MULTIPLY', ragged, .085 / s), M.f('MULTIPLY', fray, .035 / s))}).outputs[0]
        cell = M.v('MULTIPLY', M.v('ADD', q, shift), (.80, 1., .7)); c = M.vor(cell, sc * s).outputs['Color']; r, g, b = M.sep(c)[:3]; rnd = M.v('SUBTRACT', c, (.5, .5, .5))
        edge = M.step(M.vor(cell, sc * s, 'DISTANCE_TO_EDGE').outputs[0], 0., .13)
        across = M.v('DOT_PRODUCT', q, (0., 1., 0.)); turn = M.v('DOT_PRODUCT', view, rnd)
        hue = M.f('ADD', M.f('ADD', M.f('MULTIPLY', r, .74), .06), M.f('ADD', M.f('MULTIPLY', M.f('SINE', M.f('MULTIPLY', across, 5.2 * s)), .11), M.f('ADD', M.f('MULTIPLY', turn, .22), M.f('MULTIPLY', ragged, .10))))
        flash = M.f('MULTIPLY', M.f('SINE', M.f('ADD', M.f('MULTIPLY', b, 6.283), phase * 5.)), .20)
        lobe = M.step(M.f('ADD', M.f('ADD', g, flash), M.f('MULTIPLY', turn, .9)), .42, .80)
        tile = M.sep(M.vor(M.v('ADD', cell, (3.7, 1.3, 0.)), sc * s * 5.5).outputs['Color']); hue = M.f('ADD', hue, M.f('MULTIPLY', M.f('SUBTRACT', tile[0], .5), .13))
        fine = M.f('ADD', M.f('MULTIPLY', M.step(M.noise(stretch(.5, 240.), 1., 1.).outputs[0], .25, .75), .16 * grain), M.f('MULTIPLY', M.step(M.noise(stretch(.35, 62.), 1., 3.).outputs[0], .25, .75), .24 * grain))
        satin = M.f('ADD', M.f('MULTIPLY', M.f('SINE', M.f('ADD', M.f('MULTIPLY', across, 3.4 * s), M.f('ADD', M.f('MULTIPLY', b, 6.283), phase * 1.6))), .24), .80 - .20 * grain)
        lam = M.f('MULTIPLY', M.f('ADD', satin, fine), M.f('ADD', M.f('MULTIPLY', tile[1], .42), .70))
        out = M.mix(M.f('MULTIPLY', M.f('MULTIPLY', edge, lobe), .90), out, M.sc(M.ramp(hue, HUES), M.f('MULTIPLY', lam, 1.15)))
    pin = M.vor(M.v('SUBTRACT', co, M.sc(view, .04 / s)), 46. * s); pr, pg = M.sep(pin.outputs['Color'])[:2]
    spark = M.f('MULTIPLY', M.f('SUBTRACT', 1., M.step(pin.outputs['Distance'], .06, .30)), M.step(M.f('ADD', pg, M.f('MULTIPLY', M.f('SINE', M.f('ADD', M.f('MULTIPLY', pr, 6.283), phase * 7.)), .15)), .88, 1.05))
    return M.v('ADD', out, M.sc(M.ramp(pr, HUES), M.f('MULTIPLY', spark, .9)))
def ironstone(M, co, s=1.):
    a = M.noise(co, 3.2 * s, 8., .4).outputs[0]; b = M.noise(co, 15 * s, 8.).outputs[0]
    c = M.ramp(a, [(.30, (.022, .013, .011)), (.46, (.120, .044, .022)), (.60, (.270, .100, .042)), (.76, (.44, .230, .110))])
    return M.mix(M.step(b, .35, .7), M.sc(c, .45), c), M.f('ADD', M.f('MULTIPLY', a, 1.), M.f('MULTIPLY', b, .35))
def finish(M, co, mask, s=1., glow=.55, bump=.09, gamma=1.25, look=silk):
    """mask 1 = polished opal, 0 = raw ironstone"""
    P = M.P; op = opal(M, co, s, gamma) if look is opal else M.nd('ShaderNodeGamma', {0: silk(M, co, s, t * .5), 1: gamma}).outputs[0]; ir, h = ironstone(M, co, s); inv = M.f('SUBTRACT', 1., mask)
    M.put(P.inputs['Base Color'], M.mix(mask, ir, M.sc(op, .55))); M.put(P.inputs['Roughness'], M.f('ADD', M.f('MULTIPLY', inv, .68), .14))
    M.put(P.inputs['Coat Weight'], mask); P.inputs['Coat Roughness'].default_value = .09
    M.put(P.inputs['Emission Color'], op); M.put(P.inputs['Emission Strength'], M.f('MULTIPLY', mask, glow))
    b = M.nd('ShaderNodeBump', {'Height': h, 'Distance': bump / s, 'Strength': inv}); M.put(P.inputs['Normal'], b.outputs[0]); return M.m
def glow_mat(col, k):
    M = Mat('glow'); M.put(M.P.inputs['Base Color'], (0., 0., 0.)); M.put(M.P.inputs['Emission Color'], col); M.P.inputs['Emission Strength'].default_value = k; return M.m
def water(rough=.05):
    bpy.ops.mesh.primitive_plane_add(size=90); o = bpy.context.object; M = Mat('water')
    M.put(M.P.inputs['Base Color'], (.003, .006, .009)); M.P.inputs['Roughness'].default_value = rough
    co = M.v('ADD', M.obj(), (0., 0., t * .12)); b = M.nd('ShaderNodeBump', {'Height': M.noise(co, 60., 3.).outputs[0], 'Distance': .05, 'Strength': .035})
    M.put(M.P.inputs['Normal'], b.outputs[0]); o.data.materials.append(M.m)
def slab(polys, depth, bevel, mat, name='slab'):
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '2D'; cu.fill_mode = 'BOTH'; cu.extrude = depth; cu.bevel_depth = bevel; cu.bevel_resolution = 2
    for p in polys:
        for ring in [p.exterior, *p.interiors]:
            c = list(ring.coords)[:-1]
            if len(c) < 3: continue
            sp = cu.splines.new('POLY'); sp.points.add(len(c) - 1); sp.use_cyclic_u = True
            for q, (x, y) in zip(sp.points, c): q.co = (x, y, 0, 1)
    cu.materials.append(mat); o = bpy.data.objects.new(name, cu); S.collection.objects.link(o); return o
geoms = lambda g: list(g.geoms) if hasattr(g, 'geoms') else [g]

def outline(width=2.95):
    g = shape(json.load(open(A + '/AUS.json')))
    ps = [p for p in g.geoms if p.area > .35 and 112 < p.centroid.x < 154.5 and -44.5 < p.centroid.y < -9]
    lon0 = (min(p.bounds[0] for p in ps) + max(p.bounds[2] for p in ps)) / 2
    g = transform(lambda x, y: ([(a - lon0) * math.cos(math.radians(b)) for a, b in zip(x, y)], list(y)), unary_union(ps))
    b = g.bounds; s = width / (b[2] - b[0]); cx, cy = (b[0] + b[2]) / 2, (b[1] + b[3]) / 2
    g = transform(lambda x, y: ([(a - cx) * s for a in x], [(q - cy) * s for q in y]), g)
    return g.buffer(.012).buffer(-.02).buffer(.012).simplify(.004)
def face_mask(M):  # polished front, raw sides
    return M.step(M.nd('ShaderNodeSeparateXYZ', {0: M.nd('ShaderNodeTexCoord').outputs['Normal']}).outputs[2], .82, .97)
YAW = math.radians(-20)
def upright(o, z): o.location = (0, 0, z); o.rotation_euler = (math.radians(90), 0, YAW)
def shards(region, n, seed, hole=None):
    rnd = random.Random(seed); b = region.bounds
    pts = [(rnd.uniform(b[0], b[2]), rnd.uniform(b[1], b[3])) for _ in range(n)]
    for c in geoms(voronoi_diagram(MultiPoint(pts), envelope=region.envelope.buffer(1))):
        c = c.intersection(region)
        if hole is not None: c = c.difference(hole)
        for q in geoms(c):
            if q.geom_type == 'Polygon' and q.area > .003: yield q, rnd
def rough_edge(p, amp, sd):  # give straight cuts a broken-rock edge
    L = p.exterior.length; n = max(12, int(L / .035)); out = []
    for i in range(n):
        q = p.exterior.interpolate(i / n, normalized=True); d = mnoise.noise_vector(Vector((q.x * 5, q.y * 5, sd))) * amp; out.append((q.x + d.x, q.y + d.y))
    q = Polygon(out); return q if q.is_valid else p

# ------------------------------------------------------------ shots
CRACK = (-1.7, 2.6, 4.4)  # which fracture pattern the boulder shows
if SHOT == 0:  # close-up: drifting over the polished surface while the flashes turn on and off
    u = (T - 4) / 2; world((.04, .06, .08), .45)
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=260, y_subdivisions=360, size=1); o = bpy.context.object
    for v in o.data.vertices:
        x, y = v.co.x * 3.2, v.co.y * 4.6; n = mnoise.noise(Vector((x * .8, y * .8, 2))); v.co = (x, y, -.16 * x * x - .055 * y * y + .055 * n)
    bpy.ops.object.shade_smooth(); M = Mat('silk'); co = M.obj(); op = M.nd('ShaderNodeGamma', {0: silk(M, co, 1.9, u, 1.75), 1: 1.4}).outputs[0]; P = M.P
    M.put(P.inputs['Base Color'], M.sc(op, .45)); M.put(P.inputs['Emission Color'], op); P.inputs['Emission Strength'].default_value = 1.6
    P.inputs['Roughness'].default_value = .22; P.inputs['Coat Weight'].default_value = 1.; P.inputs['Coat Roughness'].default_value = .05
    b = M.nd('ShaderNodeBump', {'Height': M.noise(co, 90., 4.).outputs[0], 'Distance': .004, 'Strength': .10}); M.put(P.inputs['Normal'], b.outputs[0]); o.data.materials.append(M.m)
    light((-2.6 + 1.5 * u, 3.6, 2.5), (0, .2, 0), 2.2, 5., 14, (1, .93, .84), True, .5); light((2.8, -1.5, 2.6), (0, 0, 0), 1, 2, 60, (.65, .82, 1), False)
    e = u + .0; camera((-.30 + .60 * e, -1.55 + .22 * e, 2.05 - .12 * e), (-.12 + .34 * e, .06 + .10 * e, 0), 62, (2.52 - .12 * e, 2.6))
elif SHOT == 1:  # raw boulder, colour leaking from the crack
    k = .35 * ease(-.25, .16, t) + .40 * ease(.10, .55, t) + .25 * ease(.5, 1.5, t); world((.05, .08, .11), .5)  # light strikes on frame 0, wide open by 0.5 s
    flash = math.exp(-t * 5.5)
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=7, radius=1); o = bpy.context.object
    o.scale = (1.28, .95, 1.12); o.location = (0, 0, .78); o.rotation_euler = (0, 0, .5); bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
    for ty, size, st in (('VORONOI', .95, .50), ('CLOUDS', .45, .26), ('CLOUDS', .10, .05)):
        x = bpy.data.textures.new('x', ty); x.noise_scale = size; m = o.modifiers.new('d', 'DISPLACE'); m.texture = x; m.strength = st; m.mid_level = .5
    bpy.ops.object.shade_smooth(); M = Mat('boulder'); co = M.obj()
    w = M.v('ADD', co, M.sc(M.v('SUBTRACT', M.noise(co, 1.7, 7.).outputs['Color'], (.5, .5, .5)), .62))
    w = M.v('ADD', w, CRACK); e = M.vor(w, .78, 'DISTANCE_TO_EDGE').outputs[0]; wd = M.f('MULTIPLY', M.step(M.noise(co, 1.1, 2.).outputs[0], .34, .62), .008 + .076 * k)
    mask = M.f('SUBTRACT', 1., M.step(M.f('SUBTRACT', e, wd), 0., .010)); o.data.materials.append(finish(M, co, mask, 1.9, .75 + .75 * k, .12, 1.45))
    z = M.sep(co)[2]; zf = .82 - 4.4 * t; run = M.step(z, zf - .12, zf + .10)  # the strike runs down the cracks from the top
    hot = M.f('MULTIPLY', mask, M.f('ADD', M.f('MULTIPLY', M.f('SUBTRACT', 1., M.step(M.f('ABSOLUTE', M.f('SUBTRACT', z, zf)), 0., .55)), 12.), 5. * flash))
    base = M.P.inputs['Emission Strength'].links[0].from_socket; lit = M.f('MULTIPLY', run, M.f('ADD', base, hot)); M.put(M.P.inputs['Emission Strength'], lit)
    water(); light((3.4, 2.2, 3.4), (0, 0, .9), 1.5, 2.5, 900, (1, .66, .40), False); light((-3.6, -2.2, 3.2), (0, 0, .8), 1, 3, 520, (.60, .78, 1), False); light((1.6, -6.5, 1.6), (.2, 0, .5), 2.5, 2.5, 150, (.85, .80, .78), False)
    j = .05 * flash; camera((j * math.sin(t * 71), -7.5 + .75 * ease(-.3, 1.5, t), 1.35 + j * math.sin(t * 93 + 1)), (0, 0, .92))
elif SHOT == 2:  # the rind lifts off, opal fills the frame
    k = ease(.55, 3.75, t); world((.05, .07, .09), .5)
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=220, y_subdivisions=360, size=1); o = bpy.context.object; o.scale = (5, 8, 1)
    bpy.ops.object.transform_apply(scale=True); x = bpy.data.textures.new('x', 'CLOUDS'); x.noise_scale = 1.4; m = o.modifiers.new('d', 'DISPLACE'); m.texture = x; m.strength = .34
    bpy.ops.object.shade_smooth(); M = Mat('opal'); o.data.materials.append(finish(M, M.obj(), 1., .80, 1.0))
    region = Polygon([(-2.3, -3.8), (2.3, -3.8), (2.3, 3.8), (-2.3, 3.8)]); M2 = Mat('rind'); rm = finish(M2, M2.nd('ShaderNodeNewGeometry').outputs['Position'], 0., .9, 0., .16)
    for i, (p, r) in enumerate(shards(region, 74, 5)):
        c = p.centroid; q = rough_edge(transform(lambda a, b: ([v - c.x for v in a], [v - c.y for v in b]), p).buffer(-.012), .035, i)
        d = math.hypot(c.x * 1.35, c.y * .8) + r.uniform(-.35, .35); u = max(0, k * 4.3 - d * 1.05); ob = slab([q], .10, .025, rm)
        dirv = Vector((c.x, c.y, 0)).normalized() if d > .01 else Vector((1, 0, 0))
        ob.location = Vector((c.x, c.y, .30)) + dirv * u * .62 + Vector((0, 0, u * 1.15)); ob.rotation_euler = (r.uniform(-1, 1) * u * 1.1, r.uniform(-1, 1) * u * 1.1, r.uniform(-1, 1) * u * .5)
    light((-4.2, 2.5, 3.6), (0, 0, 0), 1.2, 4, 760, (1, .84, .66), False); light((4, -3, 3), (0, 0, 0), 1, 3, 260, (.55, .78, 1), False)
    camera((0, -1.1 + .5 * k, 7.6 - .8 * k), (0, 0, .2), 50, (7.3, 1.6))
elif SHOT == 3:  # upper half: a vein whose shape is the real shoreline, mirrored; pushes in, anchored on the split line
    world((.06, .07, .08), .6); W, H = 2.25, 2.0
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=560, y_subdivisions=500, size=1); o = bpy.context.object; o.scale = (W, H, 1); bpy.ops.object.transform_apply(scale=True)
    img = bpy.data.images.load(A + '/AUS_mask.png'); img.colorspace_settings.name = 'Non-Color'; o.scale = (1, -1, 1)
    uv = o.data.uv_layers.active.name; x = bpy.data.textures.new('m', 'IMAGE'); x.image = img
    md = o.modifiers.new('d', 'DISPLACE'); md.texture = x; md.texture_coords = 'UV'; md.uv_layer = uv; md.strength = -.10; md.mid_level = 0
    x = bpy.data.textures.new('n', 'CLOUDS'); x.noise_scale = .22; x.noise_depth = 5; md = o.modifiers.new('n', 'DISPLACE'); md.texture = x; md.strength = .035
    bpy.ops.object.shade_smooth(); M = Mat('vein'); im = M.nd('ShaderNodeTexImage', {0: M.nd('ShaderNodeTexCoord').outputs['UV']}); im.image = img; im.extension = 'EXTEND'
    o.data.materials.append(finish(M, M.obj(), M.step(im.outputs[0], .35, .65), 2.0, 1.0, .10))
    light((-2.6, 1.6, 1.5), (0, 0, 0), .6, 2, 300, (1, .76, .55), False); light((2, -2, 2.5), (0, 0, 0), 1, 2, 130, (1, .85, .7), False)
    c = bpy.data.cameras.new('c'); c.type = 'ORTHO'; zoom = 1 + .048 * (t - 4); c.ortho_scale = 2.23 / zoom; k = bpy.data.objects.new('c', c); k.location = (0, (2.23 / zoom - 2.23) * 4 / 9, 5); S.collection.objects.link(k); S.camera = k
else:
    g = outline(); H = g.bounds[3] - g.bounds[1]; z = 1.5; world((.05, .08, .11), .55); dim = 1.
    back = lambda k=1.: light((2.6, 3.4, 3.4), (0, 0, z), 2, 3, 560 * k, (1, .60, .32), False)
    if SHOT == 4:  # gold runs the coastline, the waste rock drops away
        tr = ease(6.4, 7.7, t); fall = max(0, t - 7.45)
        M = Mat('blank'); co = M.obj(); fm = face_mask(M)
        vein = M.step(M.noise(co, 1.25, 7., 1.2).outputs[0], .50, .60); inner = finish(M, co, M.f('MULTIPLY', fm, M.mix(ease(7.2, 8.4, t), vein, 1., 'FLOAT')), 1.7, 1.45, .09, 1.65)
        upright(slab(geoms(g), .24, .02, inner), z)
        M = Mat('waste'); co = M.nd('ShaderNodeTexCoord').outputs['Object']; outer = finish(M, co, M.f('MULTIPLY', face_mask(M), M.step(M.noise(co, 1.25, 7., 1.2).outputs[0], .60, .68)), 1.25, .3, .14)
        ring = Polygon([((1.72 + .16 * mnoise.noise(Vector((math.cos(a) * 1.6, math.sin(a) * 1.6, 3)))) * math.cos(a), (2.02 + .34 * mnoise.noise(Vector((math.cos(a) * 1.9, math.sin(a) * 1.9, 9)))) * math.sin(a)) for a in [i * math.tau / 90 for i in range(90)]])
        piv = bpy.data.objects.new('piv', None); S.collection.objects.link(piv); upright(piv, z)
        for i, (p, r) in enumerate(shards(ring, 40, 11, g.buffer(.016))):
            c = p.centroid; q = transform(lambda a, b: ([v - c.x for v in a], [v - c.y for v in b]), p).buffer(-.010); q = [x for x in geoms(q) if x.geom_type == 'Polygon' and x.area > .002]
            if not q: continue
            ob = slab(q, .21, .015, outer); ob.parent = piv; u = max(0, fall - r.uniform(0, .28)); dv = Vector((c.x, c.y)).normalized()
            ob.location = (c.x + dv.x * u * 1.5, c.y + dv.y * u * 1.1 - 3.6 * u * u, -u * r.uniform(.7, 1.7)); ob.rotation_euler = [r.uniform(-1, 1) * u * 1.7 for _ in range(3)]
        cu = bpy.data.curves.new('gold', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = .013 * (1 - ease(8.35, 8.95, t)); cu.bevel_resolution = 1
        for p in geoms(g):
            c = list(p.exterior.coords); c = c[:max(2, int(len(c) * tr))]; sp = cu.splines.new('POLY'); sp.points.add(len(c) - 1)
            for q, (x, y) in zip(sp.points, c): q.co = (x, y, .268, 1)
        cu.materials.append(glow_mat((1, .34, .035), 3.6)); o = bpy.data.objects.new('gold', cu); S.collection.objects.link(o); upright(o, z)
        back(); m = ease(7.6, 8.95, t); cam = (0, -8.9 + .3 * m, 1.9 - .15 * m); key = 640 - 240 * m; aim = 1.72 - .10 * m  # settles into the next shot
    else:
        close = ease(11., 12., t); z = 1.5 + .03 * math.sin((t - 9) * 1.6); dim = 1 - .86 * close
        M = Mat('country'); co = M.obj(); mask = face_mask(M)
        if close > 0:  # the rind grows back until only the cracks glow
            w = M.v('ADD', co, M.sc(M.v('SUBTRACT', M.noise(co, 2.2, 7.).outputs['Color'], (.5, .5, .5)), .5))
            e = M.vor(w, 1.5, 'DISTANCE_TO_EDGE').outputs[0]; keep = .42 * (1 - close) ** 1.6 + .012
            mask = M.f('MULTIPLY', mask, M.f('SUBTRACT', 1., M.step(e, keep, keep + .02)))
        upright(slab(geoms(g), .24, .02, finish(M, co, mask, 1.7, 1.45 + .5 * close, .09, 1.65)), z); back(dim); key, aim = 400, 1.62; cam = (0, -8.6 - .25 * ease(9, 11, t), 1.75)
        if close > 0: S.world.node_tree.nodes['Background'].inputs[1].default_value = .55 * (.25 + .75 * dim)
    water(); light((3.4, -3.4, 5.2), (0, 0, z), 1.4, 1.4, key * dim, (1, .86, .70), False)
    sw = -5.9 + 3.6 * ease(8.6, 11.2, t); light((sw, -4.7, z + .3), (0, 0, z), .8, 9, 26 * dim, (.80, .90, 1), True, .55); light((-4.5, -1.5, 2.4), (0, 0, z), .8, 4, 120 * dim, (.6, .8, 1), False)
    camera(cam, (0, 0, aim))
R.filepath = OUT; bpy.ops.render.render(write_still=True)
