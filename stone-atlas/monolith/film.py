"""The seven shots.  film.py <out dir> <width> <samples> [--at 1.2,7.5 | --from s --to s] [--reverse 1] : writes one EXR per frame, skips those already there.  24 frames a second."""
import sys, os, time, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from world import *
from mathutils import Vector
TL = json.load(open(HERE + '/timeline.json')); FPS = TL['fps']; SHOTS = TL['shots']; EX = 1.5; AIR = (.36, .41, .46); rng = np.random.default_rng(5)
cl = lambda x: min(1., max(0., x)); ss = lambda a, b, x: (lambda u: u * u * (3 - 2 * u))(cl((x - a) / (b - a))); heavy = lambda a, b, x: (lambda u: u ** 2.2 / (u ** 2.2 + (1 - u) ** 1.7) if 0 < u < 1 else u)(cl((x - a) / (b - a))); lerp = lambda a, b, k: tuple(p + (q - p) * k for p, q in zip(a, b))
def jolt(t, at, size, f=7.): u = t - at; return (0, 0) if u < 0 else (size * math.exp(-u * 3.4) * math.sin(u * f * 6.28), size * .8 * math.exp(-u * 3.) * math.cos(u * f * .83 * 6.28))
_z = {}
def R(k):
    if not _z: _z['f'] = np.load(DATA + '/rock.npz')
    return _z['f'][k]
def up(o, dz=0., ex=EX): o.scale = (1, 1, ex); o.location = (0, 0, SEA * (1 - ex) + dz); return o
def node(o, name, v): (o.node_tree if hasattr(o, 'node_tree') else o.data.materials[0].node_tree).nodes[name].outputs[0].default_value = v
class Dust:                                                                                        # soft clouds that burst out, grow and settle
    def __init__(s, spots, col=(.30, .27, .25)):
        m = Mat('dust'); a = m.rgb(m.img('dust', 1., vec=m.n('TexCoord', 'UV')))[0] * m.n('ObjectInfo', 'Alpha'); m.done(m.both(a, m.n('BsdfTransparent'), m.n('Emission', Color=m.n('ObjectInfo', 'Color'), Strength=1.))); me = bpy.data.meshes.new('puff'); me.from_pydata([(-1, 0, -1), (1, 0, -1), (1, 0, 1), (-1, 0, 1)], [], [(0, 1, 2, 3)]); uv = me.uv_layers.new(); [setattr(uv.data[i], 'uv', q) for i, q in enumerate(((0, 0), (1, 0), (1, 1), (0, 1)))]; me.materials.append(m.o); s.p = []
        for at, pos, vel, size, peak in spots: o = bpy.data.objects.new('puff', me); bpy.context.collection.objects.link(o); o.visible_shadow = False; o.visible_diffuse = False; s.p.append((o, at, Vector(pos), Vector(vel), size, peak, rng.uniform(0, 6.3), col))
    def at(s, t):
        for o, a, p, v, size, peak, turn, col in s.p: u = t - a; on = 0 < u < 3.2; o.hide_render = not on; k = 1 - math.exp(-max(u, 0) * 1.1); o.location = p + v * k + Vector((0, 0, -.03 * max(u, 0) ** 2)); g = size * (.35 + 1.1 * k); o.scale = (g * 1.5, g, g); o.rotation_euler = (0, turn + .12 * u, 0); o.color = (*col, peak * ss(0, .18, u) * (1 - ss(.5, 3.1, u)) if on else 0)
class Rubble:                                                                                      # broken stone falling from the cuts; slow, because the mountain is large
    def __init__(s, n, src, mat):
        kinds = []
        for k in range(7):
            bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=1); o = bpy.context.object; c = np.empty(len(o.data.vertices) * 3); o.data.vertices.foreach_get('co', c); c = c.reshape(-1, 3)
            for _ in range(9): d = rng.normal(0, 1, 3); d /= np.linalg.norm(d); h = c @ d; lim = rng.uniform(.45, .8); c -= np.outer(np.maximum(h - lim, 0), d)
            c *= rng.uniform(.6, 1.2, 3); o.data.vertices.foreach_set('co', c.ravel()); o.data.materials.append(mat); o.hide_render = True; kinds.append(o.data)
        s.p = []
        for j in range(n): at, pos, out = src(j); o = bpy.data.objects.new('bit', kinds[j % 7]); bpy.context.collection.objects.link(o); g = .008 + .046 * rng.random() ** 4; o.scale = (g, g, g); s.p.append((o, at, pos, out, rng.uniform(-1.6, 1.6, 3), g))
    def at(s, t, g=.10):
        for o, a, p, v, w, size in s.p: u = t - a; q = np.array(p) + np.array(v) * max(u, 0) - np.array([0, 0, .5 * g * max(u, 0) ** 2]); o.hide_render = bool(u < 0 or q[2] < SEA - .05); o.location = q; o.rotation_euler = w * max(u, 0)
def outside(smoothmat, air=.014): return rock(smoothmat, 0, air, AIR)
def slices(k=.014, air=AIR, lines=None):
    out = []
    for i in range(5):
        q = [mesh(f's{i}', R(f's{i}_v'), R(f's{i}_t'), rock(f'r{i}', i, k, air, lines=lines))]
        if i < 4: q.append(mesh(f'c{i}', R(f'c{i}_v'), R(f'c{i}_t'), face(f'f{i}', i, k, air), False))
        if i: q.append(mesh(f'u{i}', R(f'c{i-1}_v'), R(f'c{i-1}_t')[:, ::-1].copy(), face(f'g{i}', i, k, air, rough=.30, spec=.10 if i == 1 else .25), False))
        out.append(q)
    return out
def rim(i):                                                                                        # a point on the near edge of cut i, in world height
    L = R(f'l{i}').mean(1); L = L[L[:, 1] < .3]; p = L[rng.integers(len(L))].copy(); return p
def day(): sky((.40, .385, .375), (.030, .062, .100), (.34, .20, .10), (-.55, .83, .05)); return sun(-97, 20, 7.2, (1., .78, .57)), sun(62, 30, .35, (.5, .7, 1.), 30)
def under(): return sun(12, -30, 1.9, (.86, .93, 1.), 25)                                          # light thrown up from the water, so the cut faces show their colour
# ---------------------------------------------------------------- shots
class Reveal:                                                                                      # the stone mountain, seen from exactly where the photo was taken
    def __init__(s): sky((.30, .31, .33), (.030, .055, .088), (.62, .36, .17), (-.155, .97, .15), tight=70.); sun(-66, 25, 8., (1., .80, .60)); sun(62, 30, .35, (.5, .7, 1.), 30); s.sea = sea(.006, AIR, level=-.03); m = up(mesh('whole', R('whole_v'), R('whole_t'), rock('r', 0, .006, AIR, show=1.25)), 0, .975); m.location.z = 0
    def at(s, t): p, y = .18378, .00209; d = Vector((math.sin(y) * math.cos(p), math.cos(y) * math.cos(p), math.sin(p))); e = Vector((0, -11.46, .0004)); camera(e, e + d, 128.77 * (1 + .06 * ss(0, 3.4, t) * 1.)); node(s.sea, 'time', t)
class Flank:                                                                                       # close over the rock while the light crawls across it
    def __init__(s): s.sun = day()[0]; s.sea = sea(.02, AIR); up(mesh('whole', R('whole_v'), R('whole_t'), rock('r', 0, .02, AIR)))
    def at(s, t, u): k = ss(-.25, 1.25, u); camera(lerp((-.55, -5.15, .98), (-.15, -4.65, 1.85), k), lerp((.02, -2.6, 1.28), (.10, -1.7, 2.35), k), 40, roll=.03 * (1 - k)); a, e = math.radians(-118 + 46 * ss(0, 1, u)), math.radians(15 + 10 * u); s.sun.rotation_euler = Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e))).to_track_quat('Z', 'Y').to_euler(); node(s.sea, 'time', t)
class Cut:                                                                                         # red lines run round the rock; a breath; it comes apart
    LIFT = [0, .60, 1.34, 2.05, 2.82]
    def __init__(s):
        day(); under(); s.sea = sea(.014, AIR); s.sea.visible_shadow = False; s.q = slices(lines='laser'); B_ = TL['break']
        def src(j): i = j % 4; p = rim(i); z = SEA + (p[2] - SEA) * EX + s.LIFT[i + 1] * .0; a = B_ + .05 + i * 0 + rng.random() ** 2 * 2.4; n = p[:2] / (np.hypot(*p[:2]) + 1e-6); return a, (p[0], p[1] - .02, z + s.lift(i + 1, a) * .9), (n[0] * rng.uniform(.01, .09), n[1] * rng.uniform(.01, .09), rng.uniform(-.01, .05))
        s.bits = Rubble(640, src, rock('bit', 0, .014, AIR, show=0)); sp = []
        for j in range(54): i = j % 4; p = rim(i); n = p[:2] / (np.hypot(*p[:2]) + 1e-6); sp.append((B_ + rng.random() * .5, (p[0], p[1] - .12, SEA + (p[2] - SEA) * EX), (n[0] * .30, n[1] * .30, rng.uniform(-.06, .05)), rng.uniform(.14, .34), rng.uniform(.10, .30)))
        s.dust = Dust(sp)
    def lift(s, i, t): B_ = TL['break']; crack = .018 * i * ss(B_, B_ + .07, t); d = .10 * (4 - i); return crack + s.LIFT[i] * heavy(B_ + .22 + d * .7, B_ + 3.5 + d * .7, t)
    def at(s, t, u):
        B_ = TL['break']; go = TL['laser']
        for i, q in enumerate(s.q): [up(o, s.lift(i, t)) for o in q]
        for i in range(4): a = go + .20 * (3 - i); [node(q[0], f'go{i}', -99 if t < a or t > B_ + .05 else -4.6 + 9.4 * ss(a, a + 1.0, t)) for q in s.q]
        s.bits.at(t); s.dust.at(t); jx, jz = jolt(t, B_, .016); jz = min(jz, -.004) if .1 < t - B_ < .3 else jz; V_ = TL['wide']                       # never level with the hairline gap, or the sky flashes through it
        if t < B_ - 1e-6: k = cl((t - 6.) / (B_ - 6.)); camera((1.35 - .35 * k, -6.9 + .45 * k, .90 + .05 * k), (.02, 0, 2.52 + .05 * k), 38)                       # the lines run
        elif t < V_ - 1e-6: k = cl((t - B_) / (V_ - B_)); camera((-1.15 + .25 * k + jx, -3.75 - .25 * k, 1.86 + jz), (-.04 + jx * 2, 0, 2.78 + .34 * k + jz * 2), 40, roll=-.035 + .02 * k)                       # right under the joints as they open
        else: k = ss(0, 1, (t - V_) / 3.4); camera((.75 - .70 * k, -9.0 - .9 * k, 1.75 + .30 * k), (.52 + .12 * k, 0, 3.25 + .30 * k), 39)                       # the whole of it, apart
        node(s.sea, 'time', t)
SCALE = 9.4 / 59.1; XS = [-3.35, -1.68, -.02, 1.64, 3.30]; WIDE = 1.16
def pillar(i, h):                                                                                  # a polished block whose height is its share
    w = WIDE / 2; me = bpy.data.meshes.new(f'p{i}'); me.from_pydata([(-w, -w, -h), (w, -w, -h), (w, w, -h), (-w, w, -h), (-w, -w, 0), (w, -w, 0), (w, w, 0), (-w, w, 0)], [], [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7), (3, 2, 1, 0)]); m = Mat(f'pm{i}'); sh, _ = mineral(m, i, vec=m.n('VectorMath', 0, {'operation': 'ADD'}, _0=m.pos(), _1=(1.7 * i, 2.3 * i, 1.1 * i)) if False else None, scale=.21, vein=.155, glow=.55, rough=.07); m.done(sh); me.materials.append(m.o); o = bpy.data.objects.new(f'p{i}', me); bpy.context.collection.objects.link(o); b = o.modifiers.new('b', 'BEVEL'); b.width = min(.035, h * .2); b.segments = 3; return o
def area(pos, at, size, power, col):
    l = bpy.data.lights.new('a', 'AREA'); l.shape = 'RECTANGLE'; l.size, l.size_y = size; l.energy = power; l.color = col; o = bpy.data.objects.new('a', l); o.location = pos; o.rotation_euler = (Vector(pos) - Vector(at)).to_track_quat('Z', 'Y').to_euler(); bpy.context.collection.objects.link(o); return o
class Stones:
    def set(s):
        sky((.075, .092, .108), (.004, .008, .014), (.30, .17, .085), (.16, .98, .03), tight=14.); s.sea = sea(.005, (.085, .095, .105), size=900, level=0., rough=.02, wave=.9, grain=.55); s.p = [pillar(i, SHARE_H[i]) for i in range(5)]; s.key = area((-11, -9, 9), (0, 0, 3.5), (3, 16), 2600, (1., .84, .68)); s.side = area((10, -5, 6), (0, 0, 2), (2, 11), 900, (.55, .75, 1.)); [setattr(a, 'visible_camera', False) for a in (s.key, s.side)]
class Gems(Stones):                                                                                # past the polished faces, one mineral at a time
    def __init__(s): s.set(); s.key.data.size, s.key.data.size_y, s.key.data.energy = 3.2, 16, 620; s.side.data.energy = 420; [bpy.data.objects.remove(o) for o in s.p]; s.p = [pillar(i, 9.) for i in range(5)]
    def at(s, t, u):
        n = 5; c = min(n - 1, int(u * n)); v = u * n - c
        for i, o in enumerate(s.p): o.location = ((i - c) * 1.62, 0, 8.4); o.hide_render = False
        side = 1 if c % 2 == 0 else -1; z = 4.4 + .9 * c * .3; camera((side * (-1.05 + .34 * v), -2.55 + .10 * v, z - .25 + .42 * v), (side * (.02 + .05 * v), -.3, z + .20 * v), 50, roll=side * .05, focus=2.05, stop=.9); s.key.location = (side * (4.6 - 5.2 * v), -8.5, z + .4); s.key.rotation_euler = (math.radians(90), 0, 0); s.key.rotation_euler.rotate_axis('Z', side * .42); node(s.sea, 'time', t)
class Bars(Stones):                                                                                # the five shares, standing side by side, the mountain they came from behind them
    def __init__(s): s.set(); m = mesh('far', R('whole_v'), R('whole_t'), rock('far', 0, .0125, (.085, .095, .105), show=0)); m.scale = (4.6, 4.6, 6.9); m.location = (12.5, 78, -SEA * 6.9)
    def at(s, t, u):
        for i, o in enumerate(s.p): o.location = (XS[i], 0, SHARE_H[i] * grown(i, t) - (.02 if grown(i, t) <= 0 else 0)); o.hide_render = grown(i, t) <= 0
        k = ss(0, .8, u); camera((-1.6 + 1.6 * k, -20.2 - .9 * k, 2.3 + .5 * k), (0, 0, 4.0), 72); node(s.sea, 'time', t)
SHARE_H = [x * SCALE for x in CUT['share']]
def grown(i, t): a = TL['bars'] + .10 * (4 - i); u = cl((t - a) / (1.0 + 1.5 * (CUT['share'][i] / 59.1) ** .5)); return u ** 1.45 / (u ** 1.45 + (1 - u) ** 1.9) if 0 < u < 1 else u
class Close:                                                                                       # the slices come down on each other; gold runs into the joints
    GAP = [0, .20, .24, .24, .28]
    def __init__(s):
        day(); under(); s.sea = sea(.018, AIR); s.sea.visible_shadow = False; s.q = slices(.018, lines='gold'); sp = []
        for i in range(4):
            for _ in range(11): p = rim(i); n = p[:2] / (np.hypot(*p[:2]) + 1e-6); sp.append((TL['shut'][i] + rng.random() * .06, (p[0], p[1] - .1, SEA + (p[2] - SEA) * EX), (n[0] * .34, n[1] * .34, rng.uniform(-.05, .04)), rng.uniform(.10, .24), rng.uniform(.12, .34)))
        s.dust = Dust(sp); s.bits = Rubble(160, lambda j: (lambda i, p: (TL['shut'][i] + rng.random() * .25, (p[0], p[1] - .03, SEA + (p[2] - SEA) * EX), (rng.uniform(-.05, .05), -rng.uniform(.02, .12), rng.uniform(0, .07))))(j % 4, rim(j % 4)), rock('bit', 0, .018, AIR, show=0))
    def at(s, t, u):
        gap = [0] + [s.GAP[i + 1] * (1 - cl((t - TL['shut'][i] + .62) / .62) ** 2.4) for i in range(4)]; lift = np.cumsum(gap)
        for i, q in enumerate(s.q): [up(o, float(lift[i])) for o in q]
        for i in range(4): a = TL['gold'] + .13 * i; [node(q[0], f'go{i}', -99 if t < a else -3.6 + 7.8 * ss(a, a + 1.35, t)) for q in s.q]
        jx = sum(jolt(t, a, .010, 8)[0] for a in TL['shut']); jz = sum(jolt(t, a, .012, 8)[1] for a in TL['shut']); s.dust.at(t); s.bits.at(t); camera((-1.5 + .5 * u + jx, -6.9 + .25 * u, .92 + .10 * u + jz), (-.25 + .2 * u + jx, 0, 2.52 + jz), 40); node(s.sea, 'time', t)
class Dawn:                                                                                        # first sunrise, straight behind the summit
    def __init__(s):
        s.w = sky((.20, .085, .045), (.010, .018, .038), (2.0, .60, .13), (0, .95, .3), curve=.42, tight=22.); t = s.w.node_tree; s.dot = [n for n in t.nodes if n.type == 'VECT_MATH'][0]; bg = [n for n in t.nodes if n.type == 'BACKGROUND'][0]; src = bg.inputs[0].links[0].from_socket; d = t.nodes.new('ShaderNodeMath'); d.operation = 'GREATER_THAN'; t.links.new(s.dot.outputs['Value'], d.inputs[0]); d.inputs[1].default_value = math.cos(math.radians(1.25)); mx = t.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; t.links.new(d.outputs[0], mx.inputs[0]); t.links.new(src, mx.inputs[6]); mx.inputs[7].default_value = (60, 34, 14, 1); t.links.new(mx.outputs[2], bg.inputs[0]); s.bg = bg
        s.back = sun(180, 19, 5., (1., .62, .33), 1.5); sun(-60, 24, .9, (1., .72, .55), 12); sun(55, 35, .35, (.5, .68, 1.), 30); s.sea = sea(.012, (.16, .105, .085), wave=.30); s.m = up(mesh('whole', R('whole_v'), R('whole_t'), rock('r', 0, .012, (.16, .105, .085), lines='gold')))
    def at(s, t, u):
        eye, at = lerp((.02, -9.3, 1.02), (.0, -8.7, 1.05), ss(0, 1, u)), (.02, 0, 2.95); k = ss(TL['sun'], TL['sun'] + 2.6, t); el = math.radians(15.6 + 4.2 * k); d = (0.004, math.cos(el), math.sin(el)); s.dot.inputs[1].default_value = d; s.back.rotation_euler = Vector(d).to_track_quat('Z', 'Y').to_euler(); s.back.data.energy = .6 + 7 * k; s.bg.inputs[1].default_value = .42 + .58 * ss(TL['sun'] - .6, TL['sun'] + 2., t)
        [node(s.m, f'go{i}', 50) for i in range(4)]; node(s.m, 'warm', 2.6 - 1.6 * ss(0, .6, u))
        camera(eye, at, 36); node(s.sea, 'time', t)
def tags(name, now, t):                                                                            # where the words belong, as fractions of the picture
    from bpy_extras.object_utils import world_to_camera_view as see
    if name == 'Cut': p = [(1.02 * [3.2, 2.5, 1.45, 1.2, .95][i], -.4, SEA + ([1.0, 1.55, 2.12, 2.35, 2.62][i] - SEA) * EX + now.lift(i, t)) for i in range(5)]
    elif name == 'Bars': p = [(XS[i], -WIDE / 2, SHARE_H[i] * grown(i, t)) for i in range(5)] + [(0, -WIDE / 2, 0)]
    else: return {}
    bpy.context.view_layer.update(); S = bpy.context.scene; return {'p': [[round(c, 5) for c in see(S, S.camera, Vector(q))[:2]] for q in p], 'n': [round(grown(i, t), 5) for i in range(5)] if name == 'Bars' else []}
def main():
    out, W, spp = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); a = dict(zip(sys.argv[4::2], sys.argv[5::2])); os.makedirs(out, exist_ok=True); N = round(SHOTS[-1]['to'] * FPS)
    fr = [round(float(x) * FPS) for x in a['--at'].split(',')] if '--at' in a else list(range(round(float(a.get('--from', 0)) * FPS), min(N, round(float(a.get('--to', 1e9)) * FPS)) if '--to' in a else N)); built, now = None, None; t0 = time.time(); k = 0; fr = fr[::-1] if '--reverse' in a else fr
    for f in fr:
        path = f'{out}/{f:05d}.exr'; t = f / FPS; sh = next(s for s in SHOTS if s['from'] <= t + 1e-6 < s['to'])
        if os.path.exists(path) or t < TL['stone'] - 1e-6: continue
        if built != sh['name']: S = reset(); S.cycles.samples = spp; S.render.threads = int(a.get('--threads', 4)); S.render.resolution_x = W; S.render.resolution_y = W * 16 // 9; S.cycles.transparent_max_bounces = 14; now = globals()[sh['name']](); built = sh['name']; print('built', built, round(time.time() - t0, 1), flush=True)
        u = (t - sh['from']) / (sh['to'] - sh['from']); now.at(t) if built == 'Reveal' else now.at(t, u); S.cycles.seed = f; json.dump(tags(built, now, t), open(path[:-4] + '.json', 'w')); S.render.filepath = path[:-4] + f'.part{os.getpid()}.exr'; bpy.ops.render.render(write_still=True); os.replace(path[:-4] + f'.part{os.getpid()}.exr', path); k += 1; print('frame', f, round(time.time() - t0, 1), flush=True)
    print('done', k, round(time.time() - t0, 1))
if __name__ == '__main__': main()
