"""The stone world: rock, polished cuts, sea, sky and light, as Blender objects.  Kilometres; z = 0 is 1,000 m above sea level."""
import json, math, os
import bpy, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); DATA = os.environ.get('MONO', HERE + '/data'); CUT = json.load(open(HERE + '/data/cuts.json')); SEA = CUT['sea']
NAMES = ['PLAGIOCLASE', 'PYROXENE', 'IRON OXIDE', 'OLIVINE', 'QUARTZ']
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; S.render.engine = 'CYCLES'; c = S.cycles; c.device = 'CPU'; c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'; c.denoising_prefilter = 'FAST'; c.max_bounces = 3; c.diffuse_bounces = 1; c.glossy_bounces = 2; c.transmission_bounces = 4; c.transparent_max_bounces = 6; c.caustics_reflective = c.caustics_refractive = False; c.sample_clamp_indirect = 4; c.sample_clamp_direct = 20; c.adaptive_threshold = .06; c.adaptive_min_samples = 4; S.render.use_persistent_data = True; S.render.threads_mode = 'FIXED'; S.view_settings.view_transform = 'Raw'; S.render.image_settings.file_format = 'OPEN_EXR'; S.render.image_settings.color_depth = '16'; S.render.film_transparent = False; return S
class T:                                                                                           # a small language for shader nodes: numbers, sockets and the usual arithmetic
    def __init__(s, tree, sock): s.t, s.s = tree, sock
    def _m(s, op, b=None, c=None, flip=False):
        n = s.t.nodes.new('ShaderNodeMath'); n.operation = op
        for i, v in enumerate((b, s, c) if flip else (s, b, c)):
            if v is not None: put(s.t, v, n.inputs[i])
        return T(s.t, n.outputs[0])
    def __add__(s, o): return s._m('ADD', o)
    def __sub__(s, o): return s._m('SUBTRACT', o)
    def __rsub__(s, o): return s._m('SUBTRACT', o, flip=True)
    def __mul__(s, o): return s._m('MULTIPLY', o)
    def __truediv__(s, o): return s._m('DIVIDE', o)
    def __pow__(s, o): return s._m('POWER', o)
    __radd__, __rmul__ = __add__, __mul__
    def f(s, op, b=None, c=None): return s._m(op, b, c)
    def ss(s, a, b): n = s.t.nodes.new('ShaderNodeMapRange'); n.interpolation_type = 'SMOOTHSTEP'; [put(s.t, v, n.inputs[i]) for i, v in enumerate((s, a, b, 0., 1.))]; return T(s.t, n.outputs[0])
def put(tree, v, inp):
    if isinstance(v, T): tree.links.new(v.s, inp)
    elif isinstance(v, (tuple, list)): inp.default_value = tuple(v) + ((1,) if len(v) == 3 and len(inp.default_value) == 4 else ())
    else: inp.default_value = v
class Mat:
    def __init__(s, name, world=False):
        if world: s.o = bpy.data.worlds.new(name); bpy.context.scene.world = s.o
        else: s.o = bpy.data.materials.new(name); s.o.cycles.emission_sampling = 'NONE'                     # or millions of glowing triangles get sorted as lamps, every frame
        s.o.use_nodes = True; s.t = s.o.node_tree; s.t.nodes.clear(); s.out = s.t.nodes.new('ShaderNodeOutputWorld' if world else 'ShaderNodeOutputMaterial'); s._c = {}
    def n(s, kind, out=0, set={}, **inp):
        n = s.t.nodes.new('ShaderNode' + kind); [setattr(n, k, v) for k, v in set.items()]
        for k, v in inp.items(): put(s.t, v, n.inputs[int(k[1:])] if k[0] == '_' and k[1:].isdigit() else n.inputs[k.replace('_', ' ')])
        return T(s.t, n.outputs[out])
    def pos(s, which='Object'): return s._c.setdefault(which, s.n('TexCoord', which))
    def val(s, name, v=0.): n = s.t.nodes.new('ShaderNodeValue'); n.name = name; n.outputs[0].default_value = v; return T(s.t, n.outputs[0])
    def xyz(s, v): n = s.t.nodes.new('ShaderNodeSeparateXYZ'); put(s.t, v, n.inputs[0]); return [T(s.t, n.outputs[i]) for i in range(3)]
    def vec(s, x, y, z): return s.n('CombineXYZ', _0=x, _1=y, _2=z)
    def img(s, name, scale, box=False, data=True, at=(0, 0, 0), vec=None, rot=0.):
        im = bpy.data.images.get(name + '.png') or bpy.data.images.load(f'{DATA}/{name}.png'); im.colorspace_settings.name = 'Non-Color'; v = s.n('Mapping', _0=vec or s.pos(), _1=at, _2=(0, 0, rot), _3=(scale,) * 3); st = {'image': im, 'interpolation': 'Linear'}
        if box: st.update(projection='BOX', projection_blend=.12)
        return s.n('TexImage', 0, st, _0=v)
    def rgb(s, c): n = s.t.nodes.new('ShaderNodeSeparateColor'); put(s.t, c, n.inputs[0]); return [T(s.t, n.outputs[i]) for i in range(3)]
    def mix(s, f, a, b): n = s.t.nodes.new('ShaderNodeMix'); n.data_type = 'RGBA'; put(s.t, f, n.inputs[0]); put(s.t, a, n.inputs[6]); put(s.t, b, n.inputs[7]); return T(s.t, n.outputs[2])
    def tint(s, c, k): n = s.t.nodes.new('ShaderNodeMix'); n.data_type = 'RGBA'; n.blend_type = 'MULTIPLY'; n.inputs[0].default_value = 1; put(s.t, c, n.inputs[6]); g = s.n('CombineColor', _0=k, _1=k, _2=k) if isinstance(k, T) else k; put(s.t, g, n.inputs[7]); return T(s.t, n.outputs[2])
    def bump(s, h, dist, strength=1., normal=None): kw = {'Strength': strength, 'Distance': dist, 'Height': h}; kw.update({'Normal': normal} if normal else {}); return s.n('Bump', **kw)
    def both(s, f, a, b): return s.n('MixShader', _0=f, _1=a, _2=b)
    def done(s, sh): s.t.links.new(sh.s, s.out.inputs[0]); return s.o
def haze(m, sh, k, col):                                                                         # air between the camera and things, thicker low over the water
    d = m.n('CameraData', 'View Distance'); z = m.xyz(m.n('NewGeometry', 'Position'))[2]; f = 1 - (d * -k).f('EXPONENT'); f = f * (((z - SEA) * -1.1).f('EXPONENT')).f('MINIMUM', 1.); return m.both(f, sh, m.n('Emission', Color=col, Strength=1.))
GOLD = (1.0, .60, .17)
def mineral(m, i, vec=None, scale=.27, vein=.19, glow=.25, rough=.07, spec=.5):
    box = vec is None; c = m.img(f'm{i}', scale, data=False, vec=vec, box=box, rot=.4 * i); v, thin, halo = m.rgb(m.img('veins', vein, vec=vec, box=box, at=(.13 * i, .31 * i, 0), rot=.5 * i)); g = v.ss(.42, .80); hair = thin.ss(.35, .9) * .7; c = m.tint(c, 1 - halo * .45); k = g.f('MAXIMUM', hair); grit = m.rgb(m.img('rock', scale * 2.6, data=False, vec=vec, box=box))
    stone = dict(Roughness=rough + grit[1] * .10, Specular_IOR_Level=spec, Metallic=.55 if i == 2 else 0.)
    if i >= 3: stone.update(Subsurface_Weight=.4, Subsurface_Radius=(.22, .3, .12) if i == 3 else (.3, .33, .36), Subsurface_Scale=.25)
    a = m.n('BsdfPrincipled', Base_Color=c, **stone); b = m.n('BsdfPrincipled', Base_Color=GOLD, Metallic=1., Roughness=.20 + grit[0] * .28, Emission_Color=(1., .40, .06), Emission_Strength=glow, Normal=m.bump(v + grit[0] * .25, .012)); return m.both(k, a, b), halo
def rock(name, i, k=0., air=(.3, .36, .42), show=1.1, fine=(.9, 4.3), lines=None):                    # raw outside: basalt, a white crust high up, windows where the mineral shows through.  lines: red light along the cuts, or gold in the joints
    m = Mat(name); ra, rb = (m.rgb(m.img('rock', s, box=True, data=False)) for s in fine); at = m.n('Attribute', 'Vector', {'attribute_name': 'skin'}); white, gem, _ = m.xyz(at); h = ra[0] * .68 + rb[0] * .32; n = m.bump(h, .05, .85)
    col = m.mix((ra[1] * .35 + h * .75).ss(.25, .85), (.0135, .0130, .0145), (.105, .092, .086)); white = (white + (rb[0] - .5) * .5).ss(.38, .66); col = m.mix(white, col, (.74, .76, .79)); wet = ra[2].ss(.5, .85); body = m.n('BsdfPrincipled', Base_Color=col, Roughness=(.74 - wet * .36) * (1 - white) + white * .6, Specular_IOR_Level=.5, Normal=n)
    if show: w = (gem + (rb[0] - .5) * .22 - white * .5).ss(show, show + .05); g, _ = mineral(m, i, glow=.5, rough=.14, scale=.5, vein=.42); body = m.both(w, body, g)
    if lines:
        x, y, z = m.xyz(m.pos()); along = x + y * .12; on = glow = None
        for j, (ax, ay, c) in enumerate(CUT['cuts']):
            go = m.val(f'go{j}', -99.); d = (z - c - x * ax - y * ay).f('ABSOLUTE'); past = go - along; live = past.f('GREATER_THAN', 0.)
            if lines == 'laser': hit = (d - .0062).f('LESS_THAN', 0.) * live; lit = (past * -4.).f('EXPONENT') * live * (d * -16.).f('EXPONENT')
            else: v = m._c.get('net') or m._c.setdefault('net', m.rgb(m.img('veins', .31, box=True))); reach = (past * .30).f('MINIMUM', .42) * (ra[1] * 1.5); hit = ((d - .0035 - rb[0] * .009).f('LESS_THAN', 0.) + v[0].ss(.34, .6) * (reach - d).ss(0., .06)) * live; hit = hit.f('MINIMUM', 1.); lit = (past * -2.4).f('EXPONENT') * live * hit
            on = hit if on is None else on.f('MAXIMUM', hit); glow = lit if glow is None else glow + lit
        if lines == 'laser': body = m.both(on, body, m.n('Emission', Color=(1., .035, .018), Strength=7. + glow * 26)); body = m.n('AddShader', _0=body, _1=m.n('Emission', Color=(1., .03, .015), Strength=glow * .35))
        else: body = m.both(on, body, m.n('BsdfPrincipled', Base_Color=GOLD, Metallic=1., Roughness=.24, Emission_Color=(1., .40, .06), Emission_Strength=m.val('warm', .5) + glow * 9))
    return m.done(haze(m, body, k, air) if k else body)
def face(name, i, k=0., air=(.3, .36, .42), **kw): m = Mat(name); sh, _ = mineral(m, i, vec=m.pos(), **kw); return m.done(haze(m, sh, k, air) if k else sh)
def mesh(name, v, t, mat, smooth=True):
    me = bpy.data.meshes.new(name); me.vertices.add(len(v)); me.vertices.foreach_set('co', v[:, :3].ravel())
    if v.shape[1] > 3 and smooth: a = me.attributes.new('skin', 'FLOAT_VECTOR', 'POINT'); a.data.foreach_set('vector', np.c_[v[:, 3:5], 0 * v[:, 0]].astype(np.float32).ravel())
    me.loops.add(t.size); me.loops.foreach_set('vertex_index', t.ravel()); me.polygons.add(len(t)); me.polygons.foreach_set('loop_start', np.arange(0, t.size, 3, dtype=np.int32)); me.polygons.foreach_set('use_smooth', np.full(len(t), smooth)); me.update(); me.materials.append(mat); o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o); return o
def sea(k=0., air=(.3, .36, .42), size=90., level=SEA, rough=.03, wave=.45, grain=1.):
    m = Mat('sea'); p = m.pos(); t = m.val('time'); near = (m.n('CameraData', 'View Distance') * -.05).f('EXPONENT'); w = lambda sc, dx, dy, a: m.rgb(m.img('wave', sc * grain, data=False, at=m.vec(t * dx, t * dy, 0.), rot=a))[0]
    h = w(.14, .004, .012, 0.) * .62 + w(.37, -.010, .016, .35) * .26 + w(1.5, .03, .03, -.3) * .05; n = m.bump(h * wave, .05, .7 * near)
    sh = m.n('BsdfPrincipled', Base_Color=(.004, .010, .014), Roughness=rough, IOR=1.33, Specular_IOR_Level=.5, Normal=n); me = bpy.data.meshes.new('sea'); s = size; me.from_pydata([(-s, -s, 0), (s, -s, 0), (s, s, 0), (-s, s, 0)], [], [(0, 1, 2, 3)]); me.materials.append(m.done(haze(m, sh, k, air) if k else sh)); o = bpy.data.objects.new('sea', me); o.location.z = level; bpy.context.collection.objects.link(o); return o
def sky(low, high, glow=None, at=(0, 1, .02), power=1., curve=.45, tight=9.):                                   # a plain studio sky: warm near the horizon, steel above
    m = Mat('sky', world=True); d = m.n('TexCoord', 'Generated'); x, y, z = m.xyz(d); c = m.mix(z.f('MAXIMUM', 0.) ** curve, low, high)
    if glow: q = m.n('VectorMath', 'Value', {'operation': 'DOT_PRODUCT'}, _0=d, _1=at); q = q.f('MAXIMUM', 0.) ** tight; n = m.t.nodes.new('ShaderNodeMix'); n.data_type = 'RGBA'; n.blend_type = 'ADD'; n.inputs[0].default_value = 1; put(m.t, c, n.inputs[6]); put(m.t, m.tint(glow, q), n.inputs[7]); c = T(m.t, n.outputs[2])
    return m.done(m.n('Background', Color=c, Strength=power))
def sun(az, el, power, col, size=1.2):                                                               # az: 0 = from behind the camera, 90 = from the right
    l = bpy.data.lights.new('sun', 'SUN'); l.energy = power; l.color = col; l.angle = math.radians(size); o = bpy.data.objects.new('sun', l); a, e = math.radians(az), math.radians(el); d = np.array([math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)]); from mathutils import Vector; o.rotation_euler = Vector(d).to_track_quat('Z', 'Y').to_euler(); bpy.context.collection.objects.link(o); return o
def camera(eye, at, lens, roll=0., focus=None, stop=0.):
    from mathutils import Vector, Quaternion
    S = bpy.context.scene; o = S.camera
    if not o: c = bpy.data.cameras.new('cam'); o = S.camera = bpy.data.objects.new('cam', c); bpy.context.collection.objects.link(o); c.sensor_fit = 'HORIZONTAL'; c.sensor_width = 36; c.clip_start = .0005; c.clip_end = 400
    d = Vector(at) - Vector(eye); q = d.to_track_quat('-Z', 'Y'); o.location = eye; o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = q @ Quaternion((0, 0, 1), roll); o.data.lens = lens; o.data.dof.use_dof = bool(focus)
    if focus: o.data.dof.focus_distance = focus; o.data.dof.aperture_fstop = stop
    return o
