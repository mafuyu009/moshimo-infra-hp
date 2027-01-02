#!/usr/bin/env python3
"""もち・ケチャップ・みそ汁の3本の絵と、そのサムネ。使い方は shoot.py と同じ（python shoot4.py OUT SHOT[:a-b] …）。材質の部品とカメラまわりも shoot.py のもの"""
from shoot2 import *
from shoot import main, SHOTS
import shapes3 as s3
EL = 12                                                              # もちの場面で、カメラが見おろす角度


def eye(aim, d, el, x=0.): a = rad(el); return (aim[0] + x, aim[1] - d * math.cos(a), aim[2] + d * math.sin(a))
def lens(ppu, d): return ppu * d * 36 / H                             # 1単位（10cm）を何画素で写すか
def cam(aim, d, el, ppu, f, foc, X=None, x=0.): return dict(eye=eye(aim, d, el, x), aim=aim, lens=lens(ppu, d), f=f, foc=foc, X=X)
def thick(m, stops, lo=.35, hi=.6):
    """液の厚みで色を変え、厚みの層（AOV）も書く"""
    attr_ramp(m, "thick", stops); T = m.node_tree; N, L = T.nodes, T.links; a = N.new("ShaderNodeAttribute"); a.attribute_name = "thick"; v = N.new("ShaderNodeOutputAOV"); v.aov_name = "liq"; x = N.new("ShaderNodeMath"); x.operation = "MULTIPLY_ADD"; x.inputs[1].default_value = hi; x.inputs[2].default_value = lo; L.new(a.outputs["Fac"], x.inputs[0]); L.new(x.outputs[0], v.inputs["Value"]); return m
def flat_liq(m, v=.95): T = m.node_tree; a = T.nodes.new("ShaderNodeOutputAOV"); a.aov_name = "liq"; a.inputs["Value"].default_value = v; return m
BALL = [(max(1e-3, math.sin(t)), -math.cos(t)) for t in np.linspace(0, math.pi, 16)]
def balls(name, n, m, par=None, k=14): return [lathe(f"{name}{i}", BALL, m, par, k) for i in range(n)]
def put_balls(D, Q):
    for i, d in enumerate(D):
        on = i < len(Q) and Q[i][3] > 1e-4; d.hide_render = not on
        if on: d.location = Q[i][:3]; d.scale = (Q[i][3],) * 3


# ================================================================ 5本目: 雪の庭の、縁側の七輪
def ember():
    """赤くおこった炭。灰の中で、ひびだけが光る"""
    m = mat("ember", (.045, .038, .034), .95, bump=1., scale=9); T = m.node_tree; N, L = T.nodes, T.links; P = N["Principled BSDF"]; tc = N.new("ShaderNodeTexCoord"); n = N.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 3.2; n.inputs["Detail"].default_value = 7; L.new(tc.outputs["Object"], n.inputs["Vector"]); r = N.new("ShaderNodeValToRGB"); e = r.color_ramp.elements; e[0].position, e[0].color, e[1].position, e[1].color = .44, (0, 0, 0, 1), .66, (1., .20, .025, 1); L.new(n.outputs[0], r.inputs[0]); L.new(r.outputs[0], P.inputs["Emission Color"]); P.inputs["Emission Strength"].default_value = 9.; return m


class Snow:
    def __init__(s):
        s.mochi = attr_ramp(mat("mochi", (.86, .83, .74), .50, sss=.45, bump=.10, scale=26), "bake", [(0, (.86, .83, .74)), (.30, (.80, .66, .42)), (.58, (.50, .24, .070)), (1, (.085, .032, .012))], .34, 6.); s.soy = thick(mat("soy", (.05, .015, .004), .07, coat=1.), [(0, (.30, .095, .016)), (.45, (.085, .022, .005)), (1, (.016, .005, .002))], .45, .5)
        s.clay = mat("clay", (.60, .47, .31), .92, bump=.55, scale=22, var=.10); s.iron = mat("iron", (.030, .030, .032), .45, .7, bump=.2, scale=40); s.ember = ember(); s.net = mat("net", (.40, .38, .36), .35, 1.); s.porc = mat("porc", (.84, .85, .84), .12, coat=.8); s.ai = mat("ai", (.020, .060, .24), .18, coat=.7); s.deck = wood("deck", (.30, .165, .080), (.13, .062, .028), .42, .25, 1.4); s.hinoki = wood("hinoki", (.66, .44, .24), (.48, .28, .13), .5, .1, 2.); s.snow = mat("snow", (.78, .84, .93), .85, sss=.25, bump=.5, scale=14); s.stone = mat("stone", (.14, .15, .16), .9, bump=.8, scale=9, var=.3); s.pine = mat("pine", (.016, .046, .030), .95, bump=1., scale=6, var=.4); s.lamp = glow("slamp", (1., .50, .16), 15.)


def garden(K, lx=.80):
    """縁側の板と、夕方の雪の庭"""
    for k in range(9): box(f"dk{k}", (0, -3.6 + .96 * k, -1.35), (30, .94, .2), K.deck, None, .02)
    box("sgnd", (0, 44, -1.9), (140, 78, .4), K.snow, None, 0); S.obj("ssky", [(-90, 70, -6), (90, 70, -6), (90, 70, 70), (-90, 70, 70)], [(0, 1, 2, 3)], dusk()); r = np.random.default_rng(4)
    for k in range(11): o = lathe(f"mn{k}", BALL, K.snow, None, 40); s = r.uniform(1.6, 3.6); o.scale = (s * 1.7, s, s * .55); o.location = (-15 + 3.1 * k + r.uniform(-1, 1), r.uniform(15, 30), -1.8)
    for k in range(13):                                                # 雪をかぶった木
        x, y, s = -20 + 3.3 * k + r.uniform(-1, 1), r.uniform(30, 42), r.uniform(3.2, 5.6); o = lathe(f"pn{k}", [(1e-3, 2.3), (.18, 1.7), (.34, 1.25), (.30, 1.2), (.56, .6), (.50, .55), (.78, -.1), (1e-3, -.1)], K.pine, None, 18); o.scale = (s * .8, s * .8, s); o.location = (x, y, -1.6); o = lathe(f"pc{k}", [(1e-3, 2.34), (.15, 1.86), (.20, 1.66), (1e-3, 1.75)], K.snow, None, 18); o.scale = (s * .8, s * .8, s); o.location = (x, y, -1.6)
    e = empty("toro", (lx, 9.0, -1.75)); e.scale = (.74,) * 3; [lathe(f"tr{i}", p, m, e, 24) for i, (p, m) in enumerate((([(1e-3, 0), (.8, 0), (.7, .3), (.30, .5), (.26, 2.0), (.62, 2.25), (.62, 2.45), (1e-3, 2.45)], K.stone), ([(1e-3, 2.45), (.42, 2.45), (.42, 3.15), (1e-3, 3.15)], K.lamp), ([(1e-3, 3.15), (1.05, 3.15), (.95, 3.35), (.25, 3.85), (1e-3, 4.1)], K.stone), ([(1e-3, 3.36), (1.0, 3.36), (.9, 3.62), (.30, 4.05), (1e-3, 4.3)], K.snow)))]; [box(f"tb{q}", (q * .30, -.36, 2.8), (.09, .12, .72), K.stone, e, 0) for q in (-1, 0, 1)]
def dusk():
    m = glow("dsky", (1, 1, 1), 1.); T = m.node_tree; N, L = T.nodes, T.links; tc, sp, r = N.new("ShaderNodeTexCoord"), N.new("ShaderNodeSeparateXYZ"), N.new("ShaderNodeValToRGB"); L.new(tc.outputs["Generated"], sp.inputs[0]); L.new(sp.outputs[2], r.inputs[0]); e = r.color_ramp.elements; e[0].position, e[0].color, e[1].position, e[1].color = .05, (.50, .36, .34, 1), .42, (.030, .060, .17, 1); q = e.new(.20); q.color = (.17, .20, .34, 1); L.new(r.outputs[0], next(n for n in N if n.type == "EMISSION").inputs[0]); return m
def hearth(K, x=0., y=.06):
    """七輪と網。網の高さが z=0"""
    e = empty("hearth", (x, y, 0)); R = .96; lathe("hb", [(.62, -1.24), (.70, -1.25), (.80, -1.20), (.86, -.70), (R - .02, -.20), (R, -.10), (R, -.045), (.90, -.035), (.78, -.06), (.72, -.30), (.60, -.62), (1e-3, -.64)], K.clay, e, 120)
    for i, (z0, z1) in enumerate(((-.215, -.115), (-.98, -.90))): z = np.linspace(z0, z1, 4); rr = np.interp(z, [-1.2, -.70, -.20, -.10], [.80, .86, R - .02, R]) + .008; lathe(f"hi{i}", list(zip(rr, z)), K.iron, e, 120)
    box("hw", (0, -.83, -.60), (.44, .09, .26), K.iron, e, .01); box("hv", (.0, -.885, -.60), (.34, .03, .17), mat("hvent", (.10, .022, .008), .9), e, .01); r = np.random.default_rng(12)
    for k in range(46): a, q = r.uniform(0, 6.28), .66 * math.sqrt(r.random()); d, u, v = sh_rock(k); o = grid(f"em{k}", d, K.ember, e, True); o.scale = (r.uniform(.11, .17), r.uniform(.09, .13), r.uniform(.07, .11)); o.location = (q * math.cos(a), q * math.sin(a), -.33 + .10 * r.random()); o.rotation_euler = tuple(r.uniform(0, 6, 3))
    for k, q in enumerate(np.arange(-.91, .92, .14)):                   # 網
        w = math.sqrt(max(0, .955 ** 2 - q * q)); t = np.linspace(-w, w, 24); tube(f"nx{k}", np.stack([t, 0 * t + q, -.016 + .003 * np.sin(t * 22)], 1), .0075, K.net, e, 8); tube(f"ny{k}", np.stack([0 * t + q, t, -.011 - .003 * np.sin(t * 22)], 1), .0075, K.net, e, 8)
    a = np.linspace(0, 2 * np.pi, 120); tube("nr", np.stack([.955 * np.cos(a), .955 * np.sin(a), 0 * a - .014], 1), .018, K.net, e, 10); q = area("coal", (x, y, -.16), (x, y, 2), 1.1, 1.1, 46, (1., .30, .07)); return e
def sh_rock(k): d, a, b = s3.dirs(18, 12); n = 1 + .22 * s3.noise2(d[..., 0] + k, d[..., 1] + d[..., 2], 90 + k, 2.4); p = (np.abs(d) ** 5).sum(-1) ** (-.2); return d * (n * p * .8)[..., None], a, b


def rice_cake(K, loc=(0, 0, 0), yaw=0., name="mochi"): e = empty(name, loc, yaw); P, t = s3.mochi(0); o = grid(name + "_b", P, K.mochi, e, True); o.data.attributes.new("bake", "FLOAT", "POINT"); q = liquid(name + "_s", *s3.soy(0), K.soy, e); return o, q
def cake_step(X, m, f):
    o, q = X; P, t = s3.mochi(m); put(o, P); o.data.attributes["bake"].data.foreach_set("value", t.astype(np.float32).ravel()); q.hide_render = f <= 0
    if f > 0: put(q, *s3.soy(f, m))
def soypot(K, loc, yaw=0.):
    e = empty("pot", loc, yaw); lathe("pb", [(float(s3.pr(z)), float(z)) for z in np.linspace(.002, .482, 60)] + [(.150, .486), (1e-3, .488)], K.porc, e, 120); lathe("pl", [(.162, .482), (.170, .492), (.150, .515), (.09, .545), (.035, .556), (.030, .575), (.042, .595), (.030, .618), (1e-3, .624)], K.porc, e, 80)
    for k, (z0, z1) in enumerate(((.40, .425), (.075, .100), (.055, .062))): z = np.linspace(z0, z1, 4); lathe(f"pk{k}", [(float(s3.pr(q)) + .0025, q) for q in z], K.ai, e, 120)
    t = np.linspace(0, 1, 24)[:, None]; B = np.array([(-.20, 0, .25), (-.38, 0, .27), (-.36, 0, .44), (-.47, 0, .50)]); c = (1 - t) ** 3 * B[0] + 3 * (1 - t) ** 2 * t * B[1] + 3 * (1 - t) * t ** 2 * B[2] + t ** 3 * B[3]; tube("ps", c, np.linspace(.070, .030, 24), K.porc, e, 24); a = np.linspace(-1.25, 1.25, 26); tube("ph", np.stack([.20 + .20 * np.cos(a), 0 * a, .27 + .15 * np.sin(a)], 1), .026, K.porc, e, 14); return e


def yukimi(): world(.20, tint=(.30, .42, .72)); area("sky", (-5, -3, 7), (0, 0, .2), 6, 6, 330, (.56, .70, 1.)); area("room", (4.4, -5.4, 3.0), (0, 0, .2), 2.4, 2.4, 250, (1., .76, .50)); area("rim", (-2.2, 4.6, 3.0), (0, 0, .4), 3.5, 2.2, 260, (.66, .80, 1.))
def grill(K): garden(K); hearth(K); X = rice_cake(K, yaw=0); t = np.linspace(0, 1, 40); st = tube("stream", np.stack([.012 * np.sin(9 * t), 0 * t - .03, .70 + 2.2 * t], 1), .020 + .010 * t, K.soy, None, 14); d = balls("sd", 26, K.soy); yukimi(); return cam((0, 0, .40), 7.6, EL, 930, 3.2, (0, -.30, .36), (X, st, d))
GRILL = [(float(m), 0., 0) for m in np.linspace(0, 1, 18)] + [(1., f, s) for f, s in ((.06, 1), (.14, 1), (.23, 1), (.32, 1), (.42, 1), (.52, 1), (.62, 1), (.72, 0), (.81, 0), (.89, 0), (.95, 0), (1., 0))]
def grill_step(X, i):
    c, st, d = X; m, f, s = GRILL[i]; cake_step(c, m, f); st.hide_render = not s; r = np.random.default_rng(i); put_balls(d, [(q * math.sin(a), -.03 - abs(q * math.cos(a)) * .8, .72 + .16 * r.random() - .5 * q * q, r.uniform(.006, .015)) for a, q in zip(r.uniform(-1.6, 1.6, 26), r.uniform(.05, .36, 26))] if s else [])
def duo(K): garden(K, 3.0); hearth(K); X = rice_cake(K, yaw=4); box("stand", (1.36, .05, -.66), (.74, .74, 1.2), K.hinoki, None, .02); soypot(K, (1.30, .0, -.06), -4); yukimi(); return cam((.60, 0, .30), 9.4, EL - 1, 415, 3.0, (.5, -.28, .3), X)
DUO = [(1., 0.), (1., 1.), (0., 0.), (.16, 0.), (.28, 0.), (.40, 0.)]
def duo_step(X, i): cake_step(X, *DUO[i])
def cov_mochi(K): garden(K); hearth(K); c = rice_cake(K); cake_step(c, 1., .80); yukimi(); return cam((0, 0, .633), 7.6, EL, 1060, 3.2, (0, -.30, .36))


# ================================================================ 6本目: 赤い壁の洋食屋
class Diner:
    def __init__(s):
        s.wall = mat("rwall", (.17, .010, .009), .8, bump=.2, scale=8, var=.10); s.wains = mat("rwain", (.70, .62, .48), .5, bump=.1, scale=30); s.table = picture("dg", gingham(64, (.60, .050, .030)), mat("dtab", (.5, .5, .5), .8, bump=.25, scale=110), .44); s.plate = mat("dplate", (.84, .84, .82), .12, coat=.7); s.blue = mat("dblue", (.05, .12, .30), .2, coat=.6); s.egg = egg_mat(); s.ket = thick(mat("ket", (.50, .012, .005), .20, coat=.8, sss=.12), [(0, (.40, .012, .004)), (.6, (.52, .014, .005)), (1, (.58, .020, .008))], .55, .45); s.kb = flat_liq(mat("ketb", (.52, .014, .005), .18, coat=.8, sss=.1))
        s.red = mat("kred", (.56, .016, .008), .28, coat=.5); s.cap = mat("kcap", (.84, .83, .80), .34, coat=.3); s.label = mat("klabel", (.88, .80, .60), .55, coat=.2); s.green = mat("kgreen", (.10, .26, .04), .6, bump=.4, var=.3); s.oak = wood("doak", (.34, .17, .07), (.17, .075, .03)); s.brass = mat("dbrass", (.72, .46, .16), .25, 1.); s.bulb = glow("dbulb", (1., .68, .34), 9.); s.glass = mat("dgl", (.16, .30, .20), .1, coat=.8)
def egg_mat(): m = mat("egg", (.90, .55, .075), .34, coat=.35, sss=.35, bump=.16, scale=7, var=.06); return m


def parlor(K, far=5.6):
    box("dtop", (0, 1.4, -.34), (26, 9.6, .4), K.table, None, .05); box("dwall", (0, far + .2, 6), (40, .2, 24), K.wall, None, 0); box("dwain", (0, far, -.6), (40, .2, 1.9), K.wains, None, .02); box("drail", (0, far - .12, .40), (40, .22, .12), K.oak, None, .02); r = np.random.default_rng(3)
    for k, (x, z, w, h, c) in enumerate(((-2.1, 4.6, 1.3, 1.7, (.50, .36, .18)), (2.3, 4.9, 1.5, 1.2, (.16, .24, .22)))): box(f"fr{k}", (x, far - .02, z), (w, .10, h), K.oak, None, .02); box(f"fp{k}", (x, far - .08, z), (w - .22, .04, h - .22), mat(f"fq{k}", c, .7, bump=.3, scale=5, var=.5), None, 0)
    for k, x in enumerate((-3.4, 3.7)): tube(f"dw{k}", [(x, far - 1.6, 12), (x, far - 1.6, 4.3)], .02, K.oak, None, 8); lathe(f"ds{k}", [(.10, 4.35), (.55, 3.85), (.52, 3.85)], K.brass).location = (x, far - 1.6, 0); o = lathe(f"db{k}", BALL, K.bulb, None, 20); o.scale = (.20,) * 3; o.location = (x, far - 1.6, 3.85)
def dinner(): world(.13, tint=(1., .74, .52)); area("key", (-3.8, -4.6, 5.0), (0, 0, .3), 2.6, 2.6, 330, (1., .88, .70)); area("win", (5.4, -2.0, 4.0), (0, 0, .3), 3, 4, 190, (.80, .88, 1.)); area("rim", (1.6, 4.0, 4.2), (0, 0, .5), 4, 2, 210, (1., .66, .38))
PZ = -.14                                                            # 皿の面
def omelet(K, loc=(0, 0, 0), yaw=0., plate=True):
    e = empty("omu", loc, yaw); grid("ob", s3.omu(), K.egg, e, True); q = liquid("ok", *s3.splat(0), K.ket, e); lathe("pl", [(1e-3, PZ + .03), (.66, PZ + .03), (.72, PZ + .035), (.98, PZ + .12), (1.0, PZ + .135), (.985, PZ + .145), (.72, PZ + .06), (.66, PZ), (.60, PZ - .03), (1e-3, PZ - .02)], K.plate, e, 160); z = lathe("pk", [(.945, PZ + .1285), (.965, PZ + .1365)], K.blue, e, 160); r = np.random.default_rng(5)
    for k in range(26): a = r.uniform(0, 6.28); d = r.uniform(.0, .17); o = lathe(f"ps{k}", BALL, K.green, e, 10); o.scale = (r.uniform(.03, .06), r.uniform(.03, .06), r.uniform(.02, .05)); o.location = (-.60 + d * math.cos(a), .42 + d * math.sin(a) * .8, PZ + .08 + .22 * r.random() * (1 - d / .2)); o.rotation_euler = tuple(r.uniform(0, 3, 3))
    return e, q
def bottle(K, loc=(0, 0, 0), yaw=0., M=None, seal=True):
    e = empty("ketch", loc, yaw); M is not None and setattr(e, "matrix_world", M); o = lathe("kb", s3.KB, K.red, e, 160); lathe("kc", s3.KCAP, K.cap, e, 120); a = np.linspace(-1.20, 1.20, 60)[:, None]; z = np.linspace(.62, 1.30, 16)[None]; r = s3.KR + .004; l = grid("kl", np.stack([r * np.sin(a) + 0 * z, -r * np.cos(a) + 0 * z, z + 0 * a], -1), K.label, e); [grid(f"kg{k}", np.stack([(r + .002) * np.sin(a) + 0 * q, -(r + .002) * np.cos(a) + 0 * q, q + 0 * a], -1), K.green, e) for k, q in enumerate((np.linspace(.645, .665, 3)[None], np.linspace(1.255, 1.275, 3)[None]))]; return e
SPLAT = [0., .03, .06, .10, .14, .18, .23, .28, .34, .40, .47, .54, .61, .68, .75, .82, .88, .93, .97, 1.]
NOZ, HIT = (.43, -.62, .80), (.03, -.40, .30)                        # 口の先と、当たる所
def splat(K):
    parlor(K); e, q = omelet(K); A = Vector(NOZ); d = (Vector(HIT) - A).normalized(); X = d.to_track_quat("-Z", "Y").to_matrix().to_4x4(); bottle(K, M=Matrix.Translation(A) @ X); mb = bpy.data.metaballs.new("kjet"); mb.resolution, mb.render_resolution = .03, .013; mb.materials.append(K.kb); jo = link(bpy.data.objects.new("kjet", mb)); [mb.elements.new() for _ in range(70)]; b = balls("kj", 120, K.kb, e); dinner(); return cam((.02, 0, .42), 7.4, 14, 800, 3., (0, -.44, .2), (q, b, jo))
def splat_step(X, i):
    q, b, jo = X; m = SPLAT[i]; q.hide_render = m <= 0; m > 0 and put(q, *s3.splat(m)); J = s3.jet(m, NOZ, HIT, i // 3); put_balls(b, J[70:]); jo.hide_render = not (J[:70, 3] > 1e-3).any()
    for el, (x, y, z, r) in zip(jo.data.elements, J): el.co = (x, y, z) if r > 1e-3 else (0, 30, 0); el.radius = max(r, .004) / .575
def table(K): parlor(K); e, q = omelet(K, (.46, .0, 0), -3); b = bottle(K, (-.62, .10, PZ), 7); dinner(); return cam((.14, 0, .56), 9.4, 12, 415, 3., (0, -.3, .3), (q, b))
def table_step(X, i):
    q, b = X; put(q, *(s3.splat(1.) if i == 0 else s3.heart())); q.hide_render = i == 2
    o = next(c for c in b.children if c.name == "kb"); L = [c for c in b.children if c.name[:2] in ("kl", "kg")]
    for c in [o] + L:                                                  # 3番: 横から押されてへこむ
        P = np.array(c.get("org") or [v for p in c.data.vertices for v in p.co]).reshape(-1, 3)
        if "org" not in c: c["org"] = P.ravel().tolist()
        k = (.24 * np.exp(-((P[:, 2] - .92) / .26) ** 2))[:, None] if i == 3 else 0; c.data.vertices.foreach_set("co", (P * (1 - k * np.array([[1, -.45, 0]]))).astype(np.float32).ravel()); c.data.update()
def cov_ketchup(K): parlor(K); e, q = omelet(K); put(q, *s3.splat(.86)); dinner(); return cam((0, 0, .482), 7.4, 14, 830, 3., (0, -.44, .2))


# ================================================================ 7本目: 緑の壁の、黒いぬりの卓
def soup_mat():
    """みそがもやもや沈む、にごった汁"""
    m = mat("soup", (.44, .245, .080), .10, coat=.9, sss=.2); T = m.node_tree; N, L = T.nodes, T.links; tc = N.new("ShaderNodeTexCoord"); n = N.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 3.0; n.inputs["Detail"].default_value = 5; n.inputs["Distortion"].default_value = 2.2; r = N.new("ShaderNodeValToRGB"); e = r.color_ramp.elements; e[0].position, e[0].color, e[1].position, e[1].color = .36, (.30, .135, .030, 1), .66, (.56, .34, .13, 1); L.new(tc.outputs["Object"], n.inputs["Vector"]); L.new(n.outputs[0], r.inputs[0]); L.new(r.outputs[0], N["Principled BSDF"].inputs["Base Color"]); return m
class Zen:
    def __init__(s):
        s.wall = mat("zwall", (.018, .088, .058), .85, bump=.3, scale=9, var=.14); s.table = mat("ztab", (.010, .009, .009), .10, coat=1., bump=.03, scale=30); s.shu = mat("shu", (.47, .020, .008), .14, coat=1.); s.kuro = mat("kuro", (.012, .010, .010), .14, coat=1.); s.gold = mat("zgold", (.80, .52, .16), .25, 1.); s.soup = soup_mat(); s.spill = thick(mat("spl", (.5, .28, .09), .13, coat=.7, sss=.25), [(0, (.30, .135, .035)), (.5, (.42, .225, .080)), (1, (.50, .295, .125))], .42, .5); s.tofu = mat("tofu", (.84, .80, .68), .45, sss=.4, bump=.15, scale=20); s.waka = mat("waka", (.010, .050, .018), .18, coat=.8); s.negi = mat("negi", (.20, .42, .06), .4, coat=.2); s.porc = mat("zporc", (.80, .82, .80), .12, coat=.8); s.ai = mat("zai", (.022, .065, .25), .2, coat=.7); s.rice = mat("rice", (.86, .85, .80), .35, coat=.3, sss=.35); s.wet = mat("zwet", (.010, .010, .010), .02, coat=1.); s.oak = wood("zoak", (.20, .095, .040), (.085, .036, .015)); s.paper = glow("zpaper", (1., .66, .34), 3.4); s.bam = mat("bam", (.10, .20, .05), .45, coat=.3, var=.2)


def washitsu(K, far=6.2, wet=True):
    box("ztop", (0, -1.0, -.2), (24, 14.6, .4), K.table, None, .06); box("zwall", (0, far + .3, 6), (40, .2, 26), K.wall, None, 0); box("zbeam", (0, far + .1, 5.9), (40, .3, .34), K.oak, None, .02); [box(f"zp{k}", (x, far + .1, 5), (.34, .3, 14), K.oak, None, .02) for k, x in enumerate((-3.3, 4.4))]
    lathe("zl", [(1e-3, 1.25), (.50, 1.25), (.62, 1.6), (.66, 2.1), (.62, 2.6), (.50, 2.95), (1e-3, 2.95)], K.paper, None, 60).location = (2.55, far - 1.2, -.1); [tube(f"zr{k}", np.stack([(.60 + .07 * math.sin(math.pi * k / 7)) * np.cos(a), (.60 + .07 * math.sin(math.pi * k / 7)) * np.sin(a), 0 * a + 1.25 + .243 * k], 1), .012, K.oak, None, 6).__setattr__("location", (2.55, far - 1.2, -.1)) for a in [np.linspace(0, 6.2832, 50)] for k in range(8)]
    for k, (x, h) in enumerate(((-2.35, 9), (-2.0, 9), (-1.55, 9))): tube(f"zb{k}", [(x, far - .9 + .2 * k, z) for z in np.linspace(0, h, 20)], .085 + .012 * (np.arange(20) % 4 == 0), K.bam, None, 16)
    r = np.random.default_rng(17)
    for k in range(64 if wet else 0): s = r.uniform(.012, .055); o = lathe(f"zd{k}", BALL, K.wet, None, 20); o.scale = (s * r.uniform(1, 1.5), s, s * .34); o.location = (r.uniform(-1.5, 1.5), r.uniform(-1.0, .9), .0)
def ochawan(): world(.10, tint=(.86, .94, .90)); area("key", (-3.6, -4.2, 5.2), (0, 0, .3), 2.6, 2.6, 320, (1., .90, .76)); area("win", (5.2, -2.6, 3.6), (0, 0, .3), 2.4, 4, 190, (.80, .92, 1.)); area("rim", (.8, 4.2, 7.0), (0, 0, .5), 4, 2, 480, (1., .74, .46))


def owan(K, loc=(0, 0, 0), yaw=0.):
    """朱のおわん。豆腐とわかめのみそ汁"""
    e = empty("wan", loc, yaw); B = [(s3.FR - .035, 0), (s3.FR, 0), (s3.FR + .006, .01), (s3.FR - .002, s3.FH)] + [(float(s3.br(z)), float(z)) for z in np.linspace(s3.FH + .004, s3.BH - .008, 46)]; lathe("wb", [(1e-3, .035), (s3.FR - .05, .035)] + B + [(s3.BR - .004, s3.BH + .004), (s3.BR - .020, s3.BH)], K.shu, e, 200); lathe("wi", [(s3.BR - .020, s3.BH), (s3.BR - .030, s3.BH - .04), (.50, .30), (.30, .12), (1e-3, .10)], K.kuro, e, 200); lathe("wg", [(s3.BR + .0006, s3.BH - .020), (s3.BR + .0012, s3.BH - .004), (s3.BR - .002, s3.BH + .0055), (s3.BR - .014, s3.BH + .004)], K.kuro, e, 200)
    lv = .535; grid("ws", np.stack([(a := np.linspace(0, 6.2832, 160, endpoint=False)[:, None], u := np.linspace(.002, .557, 40)[None]) and u * np.cos(a), u * np.sin(a), lv + .004 * np.sin(u * 30 + 2 * a) * (1 - u)], -1), K.soup, e, True); r = np.random.default_rng(23)
    for k, (x, y, s) in enumerate(((-.24, -.10, .15), (-.02, .22, .14), (.25, .03, .15), (.06, -.24, .13), (-.30, .18, .13))): box(f"wt{k}", (x, y, lv + .012), (s, s, .10), K.tofu, e, .012, r.uniform(0, 1.5))
    for k in range(7): x, y = r.uniform(-.34, .34, 2); t = np.linspace(0, 1, 26); a = r.uniform(0, 6.28); w = np.linspace(-1, 1, 5)[None]; c = np.stack([x + .30 * (t - .5) * math.cos(a) + .04 * np.sin(9 * t), y + .30 * (t - .5) * math.sin(a) + .04 * np.cos(8 * t), lv + .010 + .012 * np.sin(12 * t + k)], 1)[:, None]; grid(f"wk{k}", c + np.stack([-w * .040 * math.sin(a), w * .040 * math.cos(a), .010 * np.cos(5 * w + 9 * t[:, None])], -1) if 0 else c + np.stack([0 * t[:, None] - w * .040 * math.sin(a), 0 * t[:, None] + w * .040 * math.cos(a), .010 * np.cos(5 * w + 9 * t[:, None])], -1), K.waka, e).modifiers.new("t", "SOLIDIFY").thickness = .006
    for k in range(15): a, q = r.uniform(0, 6.28), .48 * math.sqrt(r.random()); b = np.linspace(0, 6.2832, 18); tube(f"wn{k}", np.stack([.024 * np.cos(b), .024 * np.sin(b), 0 * b], 1), .0075, K.negi, e, 6).location = (q * math.cos(a), q * math.sin(a), lv + .008)
    q = liquid("wf", *s3.spill(0), K.spill, e); t = np.linspace(0, 1, 30)[:, None]; w = np.linspace(-1, 1, 6)[None]; z = .55 - .25 * t; R = s3.br(z) + .032 + .006 * np.sin(11 * t + 2 * w); th = .47 + .05 * np.sin(5 * t) + w * (.050 + .012 * np.sin(9 * t)); k = grid("wkf", np.stack([R * np.sin(th), -R * np.cos(th), z + 0 * w], -1), K.waka, e); k.modifiers.new("t", "SOLIDIFY").thickness = .006; return e, q, k
def wan_step(X, f): e, q, k = X; q.hide_render = k.hide_render = f <= 0; f > 0 and put(q, *s3.spill(f)); k.hide_render = f < .3
def gohan(K, loc, yaw=0.):
    """ごはん茶わん。米は1粒ずつ"""
    e = empty("gohan", loc, yaw); R, h = s3.CR2, s3.CH2; lathe("gb", [(1e-3, .03), (.19, .03), (.20, 0), (.225, 0), (.228, .01), (.215, .055)] + [(float(s3.cr2(z)), float(z)) for z in np.linspace(.064, h - .006, 40)] + [(R - .004, h + .003), (R - .018, h), (.44, .28), (1e-3, .12)], K.porc, e, 200)
    for k, (z0, z1) in enumerate(((h - .055, h - .030), (.095, .112), (.125, .131))): lathe(f"gk{k}", [(float(s3.cr2(z)) + .0022, z) for z in np.linspace(z0, z1, 4)], K.ai, e, 200)
    dome = lambda q: h - .035 + .25 * math.sqrt(max(0, 1 - (q / .505) ** 2)); lathe("gm", [(max(1e-3, q), dome(q) - .016) for q in np.linspace(.50, 0, 24)], K.rice, e, 80); me = lathe("gr0", [(max(1e-3, math.sin(t)), -math.cos(t)) for t in np.linspace(0, math.pi, 8)], K.rice, e, 8).data; bpy.data.objects.remove(bpy.data.objects["gr0"]); r = np.random.default_rng(2)
    for k in range(1500): a, q = r.uniform(0, 6.28), .50 * math.sqrt(r.random()); o = link(bpy.data.objects.new(f"gr{k}", me), e); o.location = (q * math.cos(a), q * math.sin(a), dome(q) + r.uniform(-.012, .006)); o.scale = (.0135, .0135, .034); o.rotation_euler = (r.uniform(1.1, 2.0), r.uniform(-.4, .4), r.uniform(0, 6.28))
    return e


SLIDE = [(x, 0.) for x in (-.66, -.56, -.46, -.37, -.28, -.20, -.13, -.07, -.03, 0.)] + [(0., f) for f in (.08, .18, .30, .44, .58, .72, .86, 1.)] + [(x, 0.) for x in (.05, .13, .24, .38, .55, .75, .98, 1.25, 1.55)]
def slide(K): washitsu(K); X = owan(K); ochawan(); return cam((0, 0, .44), 7.4, 19, 800, 3., (0, -.50, .3), X)
def slide_step(X, i): x, f = SLIDE[i]; X[0].location[0] = x; wan_step(X, f)
def pair2(K): washitsu(K); X = owan(K, (-.60, 0, 0), 5); gohan(K, (.62, .06, 0), -5); ochawan(); wan_step(X, 0); return cam((0, 0, .60), 9.4, 17, 385, 3., (0, -.45, .3), X)
def pair2_step(X, i): [setattr(o, "hide_render", i == 1) for o in bpy.data.objects if o.name.startswith("zd")]                       # 1番: 机をふいたあと
def cov_miso(K): washitsu(K); X = owan(K); wan_step(X, .80); ochawan(); return cam((0, 0, .604), 7.4, 19, 860, 3., (0, -.50, .3))


BIG = (1620, 2880)
SHOTS.update(grill=dict(kit=Snow, build=grill, step=grill_step, n=len(GRILL), border=(.08, .0, .92, .78)), duo=dict(kit=Snow, build=duo, step=duo_step, n=len(DUO), border=(.0, .28, .56, .72), res=BIG), cov_mochi=dict(kit=Snow, build=cov_mochi, step=None, n=1),
    splat=dict(kit=Diner, build=splat, step=splat_step, n=len(SPLAT), border=(.0, .20, 1., .90)), table=dict(kit=Diner, build=table, step=table_step, n=4, border=(.02, .26, 1., .76), res=BIG), cov_ketchup=dict(kit=Diner, build=cov_ketchup, step=None, n=1),
    slide=dict(kit=Zen, build=slide, step=slide_step, n=len(SLIDE), border=(.0, .30, 1., 1.)), pair2=dict(kit=Zen, build=pair2, step=pair2_step, n=2, border=(.0, .40, 1., .88), res=BIG), cov_miso=dict(kit=Zen, build=cov_miso, step=None, n=1))
if __name__ == "__main__": main()
