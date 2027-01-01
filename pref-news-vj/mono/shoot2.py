#!/usr/bin/env python3
"""はちみつと缶の2本の絵。使い方は shoot.py と同じ（python shoot2.py OUT SHOT[:a-b] …）。材質の部品とカメラまわりも shoot.py のもの"""
import shoot
from shoot import *
import shapes2 as s2


# ================================================================ 3本目: 紫の壁の、夕方のカウンター
def amber(name, mixg=.35, flow=False):
    """はちみつ: 中で光が散る琥珀色と、透けるガラスの混ぜ合わせ"""
    m = mat(name, (.70, .22, .010), .06, coat=1., sss=.75); T = m.node_tree; N, L = T.nodes, T.links; P = N["Principled BSDF"]; P.inputs["Subsurface Radius"].default_value = (.34, .13, .02); g = N.new("ShaderNodeBsdfGlass"); g.inputs["IOR"].default_value = 1.38; g.inputs["Roughness"].default_value = .04; g.inputs["Color"].default_value = (.98, .52, .07, 1); x = N.new("ShaderNodeMixShader"); x.inputs[0].default_value = mixg; L.new(P.outputs[0], x.inputs[1]); L.new(g.outputs[0], x.inputs[2])
    lp = N.new("ShaderNodeLightPath"); t = N.new("ShaderNodeBsdfTransparent"); t.inputs[0].default_value = (.95, .55, .12, 1); y = N.new("ShaderNodeMixShader"); q = N.new("ShaderNodeMath"); q.operation = "MULTIPLY"; q.inputs[1].default_value = .6; L.new(lp.outputs["Is Shadow Ray"], q.inputs[0]); L.new(q.outputs[0], y.inputs[0]); L.new(x.outputs[0], y.inputs[1]); L.new(t.outputs[0], y.inputs[2]); L.new(y.outputs[0], N["Material Output"].inputs[0]); return m
def honey_mat():
    """ラベルの上を流れるはちみつ。下のラベルが琥珀色に透け、厚い所ほど濃い。厚みの層（AOV）も書く"""
    m = amber("hflow", .78); T = m.node_tree; N, L = T.nodes, T.links; attr_ramp(m, "thick", [(0, (.90, .48, .05)), (.5, (.78, .27, .012)), (1, (.60, .155, .004))]); g = next(n for n in N if n.type == "BSDF_GLASS"); c = N.new("ShaderNodeAttribute"); c.attribute_name = "thick"; q = N.new("ShaderNodeValToRGB"); q.color_ramp.elements[0].color = (1., .80, .30, 1); q.color_ramp.elements[1].color = (.93, .40, .030, 1); L.new(c.outputs["Fac"], q.inputs[0]); L.new(q.outputs[0], g.inputs["Color"])
    v = N.new("ShaderNodeOutputAOV"); v.aov_name = "liq"; x = N.new("ShaderNodeMath"); x.operation = "MULTIPLY_ADD"; x.inputs[1].default_value = .6; x.inputs[2].default_value = .35; L.new(c.outputs["Fac"], x.inputs[0]); L.new(x.outputs[0], v.inputs["Value"]); return m


class Counter:
    def __init__(s):
        s.wall = mat("hwall", (.060, .016, .070), .85, bump=.2, scale=8, var=.10); s.table = mat("hstone", (.36, .29, .235), .30, coat=.35, bump=.10, scale=30, var=.10); s.honey = amber("honey", .5); s.flow = honey_mat(); s.label = mat("hlabel", (.86, .80, .66), .7, bump=.12, scale=60); s.line = mat("hline", (.44, .15, .02), .6); s.glass = clear("hglass", 1.46, (.99, .99, .97)); s.milk = mat("hmilk", (.84, .84, .81), .42, coat=.25, bump=.05, scale=30); s.blue = mat("hblue", (.035, .16, .50), .42, coat=.25); s.steel = mat("hsteel", (.80, .80, .80), .24, 1.); s.water = clear("hwater", 1.333, (.97, .99, 1.)); s.wood = wood("hwood", (.46, .24, .09), (.24, .10, .035), .5, .1, 2.); s.oak = wood("hoak", (.36, .17, .07), (.19, .08, .03)); s.lemon = mat("hlemon", (.86, .60, .03), .42, coat=.25, sss=.2, bump=.5, scale=26); s.leaf = mat("hleaf", (.07, .17, .05), .7, bump=.4, var=.3)
        s.white = mat("hwhite", (.66, .60, .52), .5); s.pot = mat("hpot", (.50, .19, .09), .7, bump=.3)


def honeypot(K, loc=(0, 0, 0), yaw=0.):
    """はちみつのびん。ふたは無く、口まで入っている"""
    e = empty("honey", loc, yaw); R = s2.HR; body = [(r, z) for z in np.linspace(.0, .955, 60) for r in [float(s2.jr(z))]]; lathe("hb", [(1e-3, .0)] + body + [(.33, .965), (1e-3, .965)], K.honey, e, 200)
    lathe("hneck", [(.335, .95), (.348, .955), (.350, .985), (.370, 1.0), (.374, 1.03), (.364, s2.HZ), (.350, s2.HZ + .002), (.341, 1.045), (.338, .96)], K.glass, e, 200); grid("hpool", s2.pool(), K.honey, e, True)
    a = np.linspace(-1.12, 1.12, 60)[:, None]; z = np.linspace(.17, .755, 14)[None]; r = R + .006; grid("hl", np.stack([r * np.sin(a) + 0 * z, -r * np.cos(a) + 0 * z, z + 0 * a], -1), K.label, e)
    for k, (q, w) in enumerate(((.195, .009), (.730, .009))): z = np.linspace(q - w, q + w, 3)[None]; r = R + .0075; grid(f"hk{k}", np.stack([r * np.sin(a) + 0 * z, -r * np.cos(a) + 0 * z, z + 0 * a], -1), K.line, e)
    return e
def milk(K, loc, yaw=0.):
    """牛乳パック。模様は青い帯だけ"""
    e = empty("milk", loc, yaw); w, h, t, f = s2.MW / 2, s2.MH, s2.MT, s2.MF; box("mb", (0, 0, h / 2), (2 * w, 2 * w, h), K.milk, e, .018)
    obj_ = S.obj("mr", [(-w, -w, h), (w, -w, h), (w, w, h), (-w, w, h), (-w, 0, t), (w, 0, t), (-w * .42, 0, t - .02), (w * .42, 0, t - .02)], [(0, 1, 5, 4), (2, 3, 4, 5), (1, 2, 7), (0, 6, 3), (1, 7, 5), (2, 5, 7), (0, 4, 6), (3, 6, 4)], K.blue, e, bevel=.006); box("mf", (0, 0, (t + f) / 2), (2 * w, .035, f - t + .02), K.milk, e, .008); box("ms", (0, 0, .11), (2 * w + .004, 2 * w + .004, .15), K.blue, e, .018); return e


def spoon(K, loc=(0, 0, 0), yaw=0., tilt=0.):
    """ぬれたスプーン。原点は先"""
    e = empty("spoon", loc, yaw, tilt); a = np.linspace(0, 2 * np.pi, 72, endpoint=False)[:, None]; u = np.linspace(.001, 1, 26)[None]; w = .125 * (1 + .10 * np.sin(a)) ; x = w * np.cos(a) * u; z = .185 + .185 * np.sin(a) * u; y = .052 * (1 - u ** 2); o = grid("sb", np.stack([x + 0 * y, y + 0 * x, z + 0 * y], -1), K.steel, e, True); o.modifiers.new("t", "SOLIDIFY").thickness = .012
    q = np.linspace(0, 1, 40); tube("sh", np.stack([0 * q, .006 + .05 * np.sin(q * np.pi) * .5, .355 + 2.6 * q], 1), .030 + .030 * ss_(q, .25, 1.) + .014 * np.exp(-(q / .04) ** 2), K.steel, e, 20, .36); r = np.random.default_rng(6)
    for k in range(17):                                                # 水のしずく
        b = r.uniform(0, 6.28); c = np.sqrt(r.random()) * .86; s = r.uniform(.011, .028); z = .185 + .185 * math.sin(b) * c; d = lathe(f"wd{k}", [(max(1e-3, math.sin(t)), -math.cos(t)) for t in np.linspace(0, math.pi, 12)], K.water, e, 20); d.location = (.125 * math.cos(b) * c, .052 * (1 - c ** 2) - .012, z); d.scale = (s, s * .7, s * 1.15)
    d = lathe("wtip", [(max(1e-3, math.sin(t) * (1 - .45 * (1 - math.cos(t)) / 2)), -math.cos(t)) for t in np.linspace(0, math.pi, 18)], K.water, e, 28); d.location = (0, 0, -.030); d.scale = (.034, .034, .050); return e
ss_ = sh.ss


def evening():
    """左の窓からの低い光。壁に窓の影が落ちる"""
    world(.16); sun("sun1", (.74, .52, -.42), 4.6, (1., .74, .46), 1.2); area("sky", (-7, -7, 6), (0, 0, .6), 5, 6, 190, (.72, .78, 1.)); area("rim", (5.5, 4.5, 4.2), (0, 0, .6), 3, 4, 340, (1., .66, .40)); area("back", (-.8, 4.2, 1.6), (0, 0, .5), 3.2, 1.8, 90, (1., .72, .42))
def hroom(K, far=7.):
    box("htop", (0, 2, -.2), (30, 11.5, .4), K.table, None, .05); box("hwallb", (0, far + .9, 6), (50, .2, 30), K.wall, None, 0)
    for k, (x, y, s) in enumerate(((-1.55, 1.9, .30), (-2.05, 2.3, .27), (1.75, 2.6, .29))): o = lathe(f"lem{k}", [(max(1e-3, math.sin(t) ** 1.0 * .78 + .05 * math.sin(3 * t)), -math.cos(t) * (1.16 if abs(math.cos(t)) > .9 else 1.08)) for t in np.linspace(0, math.pi, 30)], K.lemon, None, 60); o.scale = (s,) * 3; o.location = (x, y, s * .78); o.rotation_euler = (rad(86), rad(20 * k), rad(35 + 70 * k))
    box("hshelf", (0, far, 3.45), (9, 1.1, .16), K.oak, None, .02); r = np.random.default_rng(8); C = [K.white, mat("h1", (.62, .22, .06), .4), mat("h2", (.66, .47, .14), .4), mat("h3", (.30, .07, .16), .4), K.pot]
    for i, x in enumerate(np.linspace(-3.4, 3.4, 8)): h, w = r.uniform(.6, 1.25), r.uniform(.26, .42); o = lathe(f"hj{i}", [(1e-3, 0), (w, 0), (w, h * .8), (w * .7, h), (1e-3, h)], C[i % 5]); o.location = (x + r.uniform(-.1, .1), far, 3.53)


def hook(K): hroom(K); e = honeypot(K); q = liquid("hf", *s2.flow(0), K.flow, e); evening(); return dict(eye=(.0, -7.4, 1.95), aim=(0, 0, .80), lens=128, f=3.2, foc=(0, -.42, .6), X=q)
HOOK = [0.] + [float(x) for x in np.linspace(.20, 1., 20)]
def hook_step(q, i): put(q, *s2.flow(HOOK[i])); q.hide_render = HOOK[i] == 0


PAIR = [(None, 0), (1.95, 0), (1.62, 0), (1.34, 0), (1.18, 0), (1.10, 0), (.70, .05), (.62, .16), (.62, .30), (.62, .44), (.62, .58)]         # スプーンの先の高さ、あふれぐあい
def pair(K): hroom(K); milk(K, (-.52, .12, 0), 9); e = honeypot(K, (.50, 0, 0), -4); q = liquid("hf", *s2.flow(0), K.flow, e); d = spoon(K, (.50, 0, 3), 0, 0); evening(); return dict(eye=(.0, -9.6, 2.30), aim=(.0, 0, .92), lens=94, f=2.8, foc=(.3, -.35, .6), X=(q, d))
def pair_step(X, i):
    q, d = X; z, m = PAIR[i]; on = z is not None; [setattr(c, "hide_render", not on) for c in d.children]
    if on: d.location = (.50 + .05, -.02, z); d.rotation_euler = (rad(-3), rad(5), rad(6))
    put(q, *s2.flow(m)); q.hide_render = m == 0


def surf(K): hroom(K); box("hcloth", (0, 5.9, .012), (30, 10.2, .024), mat("hclothm", (.060, .016, .070), .9, bump=.5, scale=60), None, .01); honeypot(K); evening(); return dict(eye=(.0, -5.4, 3.75), aim=(0, 0, .70), lens=116, f=3.4, foc=(0, -.25, .98), X=None)
def gauge(K): hroom(K); honeypot(K, (-.37, 0, 0), 4); evening(); return dict(eye=(.0, -8.4, 2.05), aim=(0, 0, .74), lens=104, f=2.8, foc=(-.42, -.42, .6), X=None)


# ================================================================ 4本目: 青空の下の缶
def foam_mat():
    """細かい泡のきめ。白く光が散る"""
    m = mat("foam", (.90, .87, .78), .55, sss=.6); T = m.node_tree; N, L = T.nodes, T.links; P = N["Principled BSDF"]; P.inputs["Subsurface Radius"].default_value = (.06, .05, .035); tc = N.new("ShaderNodeTexCoord"); h = None
    for sc, st in ((30, .55), (75, .6)):
        v = N.new("ShaderNodeTexVoronoi"); v.inputs["Scale"].default_value = sc; L.new(tc.outputs["Object"], v.inputs["Vector"]); b = N.new("ShaderNodeBump"); b.invert = True; b.inputs["Strength"].default_value = st; b.inputs["Distance"].default_value = .45 / sc; L.new(v.outputs[0], b.inputs["Height"])
        if h: L.new(h.outputs[0], b.inputs["Normal"])
        h = b
    L.new(h.outputs[0], P.inputs["Normal"]); v = N.new("ShaderNodeOutputAOV"); v.aov_name = "liq"; v.inputs["Value"].default_value = .95; return m


class Picnic:
    def __init__(s):
        s.body = mat("cbody", (.90, .47, .030), .26, .35, coat=.5); s.alu = mat("calu", (.74, .74, .75), .20, 1.); s.band = mat("cband", (.84, .82, .76), .3, .1, coat=.4); s.red = mat("cred", (.62, .045, .025), .3, .1, coat=.4); s.hole = mat("chole", (.006, .005, .004), .6); s.foam = foam_mat(); s.cloth = picture("cg", gingham(64, (.62, .060, .035)), mat("ccloth", (.5, .5, .5), .85, bump=.3, scale=110), .62); s.grass = mat("cgrass", (.095, .22, .030), .95, bump=.9, scale=14, var=.35); s.mug = mat("cmug", (.80, .80, .76), .16, coat=.7); s.rim = mat("crim", (.022, .085, .30), .2, coat=.6); s.tree = mat("ctree", (.030, .105, .022), .95, bump=1., scale=6, var=.5); s.cloud = glow("ccloud", (1., .99, .96), 1.5); s.plain = mat("cplain", (.60, .085, .035), .7, bump=.15, scale=30, var=.06)


def sky_wall():
    """下ほど明るい青空の板"""
    m = glow("csky", (1, 1, 1), 1.); T = m.node_tree; N, L = T.nodes, T.links; tc, sp, r = N.new("ShaderNodeTexCoord"), N.new("ShaderNodeSeparateXYZ"), N.new("ShaderNodeValToRGB"); L.new(tc.outputs["Generated"], sp.inputs[0]); L.new(sp.outputs[2], r.inputs[0]); e = r.color_ramp.elements; e[0].position, e[0].color, e[1].position, e[1].color = 0., (.085, .33, .66, 1), .34, (.010, .080, .30, 1); q = next(n for n in N if n.type == "EMISSION"); L.new(r.outputs[0], q.inputs[0]); return m


def beer(K, loc=(0, 0, 0), yaw=0., name="can", opened=False, par=None):
    e = empty(name, loc, yaw); R = s2.CR; lathe(name + "_a", s2.CAN, K.alu, e, 120)
    for k, (z0, z1, m) in enumerate(((.13, 1.00, K.body), (.15, .205, K.red), (.925, .980, K.red), (.222, .236, K.band), (.894, .908, K.band))): z = np.linspace(z0, z1, 6); lathe(f"{name}_{k}", [(R + .0012 * (1 + (k > 0)), q) for q in z], m, e, 120)
    hx, hy = s2.HOLE; a = np.linspace(0, 2 * np.pi, 40)
    if opened: o = lathe(name + "_h", [(1e-3, 0), (1., 0)], K.hole, e, 40); o.scale = (.082, .066, 1); o.location = (hx, hy, 1.164)
    tube(name + "_s", np.stack([hx + .086 * np.cos(a), hy + .070 * np.sin(a), 0 * a + 1.163], 1), .004, K.alu, e, 8); tb = empty(name + "_t", (0, 0, 0)); tb.parent = e; tb.location = (0, -.030, 1.176); tb.rotation_euler[0] = rad(-52 if opened else 0)
    tube(name + "_u", np.stack([.055 * np.cos(a), .085 + .088 * np.sin(a), 0 * a], 1), .012, K.alu, tb, 10); box(name + "_v", (0, .01, 0), (.075, .07, .014), K.alu, tb, .006); return e


def mug2(K, loc, yaw=0.):
    """ほうろうのマグ"""
    e = empty("mug", loc, yaw); R, h = s2.GMR, s2.GMH; lathe("gb", [(1e-3, .01), (R - .05, .0), (R - .01, .02), (R, .07), (R, h - .02), (R + .012, h), (R - .004, h + .004), (R - .02, h - .02), (R - .02, .06), (1e-3, .05)], K.mug, e); a = np.linspace(0, 2 * np.pi, 120); tube("gr", np.stack([(R + .004) * np.cos(a), (R + .004) * np.sin(a), 0 * a + h], 1), .017, K.rim, e, 10); b = np.linspace(-1.45, 1.45, 30); o = tube("gh", np.stack([R - .02 + .21 * np.cos(b), 0 * b, h * .53 + .24 * np.sin(b)], 1), .036, K.mug, e, 14); return e


def noon(k=1.): world(.30, 120); sun("sun1", (.50, .62, -.72), 4.6 * k, (1., .93, .80), 1.0); area("sky", (-7, -7, 7), (0, 0, .8), 6, 6, 260, (.72, .86, 1.)); area("rim", (6, 4.5, 5), (0, 0, .8), 3, 5, 330, (1., .92, .78))
def lawn(K, cloth=True, trees=True):
    box("lawn", (0, 30, -.55), (160, 90, .2), K.grass, None, 0); S.obj("sky", [(-90, 74, -4), (90, 74, -4), (90, 74, 80), (-90, 74, 80)], [(0, 1, 2, 3)], sky_wall())
    if cloth: box("ctop", (0, 2, -.2), (26, 9.5, .4), K.cloth, None, .05)
    r = np.random.default_rng(3); B = [(max(1e-3, math.sin(t)), -math.cos(t)) for t in np.linspace(0, math.pi, 18)]
    for k in range(17 if trees else 0): o = lathe(f"tr{k}", B, K.tree, None, 28); s = r.uniform(2.2, 4.4); o.scale = (s * r.uniform(.9, 1.4), s, s); o.location = (-26 + 3.3 * k + r.uniform(-1, 1), 46 + r.uniform(-4, 4), .5)
    for k, (x, z, s) in enumerate(((-9.5, 17.5, 1.5), (-7.6, 18.0, 2.0), (-5.6, 17.4, 1.4), (7.4, 24.5, 1.5), (9.3, 25.2, 2.1), (11.3, 24.6, 1.5))): o = lathe(f"cl{k}", B, K.cloud, None, 24); o.scale = (s * 1.5, s, s * .8); o.location = (x, 70, z)


def froth(K, name, par, seed=0):
    """泡の玉と、飛びちるしずく"""
    d = bpy.data.metaballs.new(name); d.resolution = d.render_resolution = .0115; d.threshold = .6; d.materials.append(K.foam); o = link(bpy.data.objects.new(name, d), par); B = [(max(1e-3, math.sin(t)), -math.cos(t)) for t in np.linspace(0, math.pi, 12)]; D = [lathe(f"{name}d{k}", B, K.foam, par, 12) for k in range(190)]; return o, D, seed
def froth_step(X, m):
    o, D, seed = X; E = o.data.elements; E.clear(); o.hide_render = m <= 0
    for x, y, z, r in s2.foam(m, seed) if m > 0 else []: q = E.new(type="BALL"); q.co = (x, y, z); q.radius = r / .575
    for d, (x, y, z, r) in zip(D, s2.spray(m, seed)): d.hide_render = bool(m <= 0 or r == 0); d.location = (x, y, z); d.scale = (max(r, 1e-3),) * 3


BURST = [0., .035, .07, .105, .14, .175, .21, .25, .29, .34, .39, .45, .51, .57, .64, .71, .78, .86, .93, 1.]
def burst(K): lawn(K); e = beer(K, opened=True); q = froth(K, "foam", e); noon(); return dict(eye=(.0, -7.4, 1.98), aim=(0, 0, 1.17), lens=122, f=3.2, foc=(0, -.33, .8), X=q)
def burst_step(q, i): froth_step(q, BURST[i])


DUEL = [0, .05, .10, .16, .23, .31, .41, .53, .68, .85]
def duel(K): lawn(K); a, b = beer(K, (-.50, 0, 0), 5, "can", True), beer(K, (.50, 0, 0), -5, "can2", True); q = froth(K, "foama", a, 0), froth(K, "foamb", b, 7); noon(); return dict(eye=(.0, -9.4, 2.35), aim=(0, 0, .96), lens=92, f=3., foc=(0, -.33, .7), X=q)
def duel_step(q, i): [froth_step(x, DUEL[i]) for x in q]


def talk(K): lawn(K); beer(K, (-.50, 0, 0), 5); noon(); mug2(K, (.47, .05, 0), 38); return dict(eye=(.0, -9.4, 2.35), aim=(0, 0, .97), lens=92, f=3., foc=(0, -.33, .6), X=None)


def crowd(K):
    """ほんとうに 1,031本。実験と同じ数"""
    lawn(K, False, False); box("ground", (0, 30, -.25), (160, 90, .5), K.grass, None, 0); B = [(max(1e-3, math.sin(t)), -math.cos(t)) for t in np.linspace(0, math.pi, 60)]; [setattr(o, "scale", s) or setattr(o, "location", p) for o, s, p in ((lathe("h1", B, K.grass, None, 90), (34, 14, 5.2), (-20, 66, 0)), (lathe("h2", B, K.tree, None, 90), (30, 10, 7.5), (22, 72, 0)))]; e = beer(K, (0, 0, 0), 0, "one"); c = bpy.data.collections.new("canc"); bpy.context.scene.collection.children.link(c)
    for o in [e] + list(e.children_recursive): bpy.context.scene.collection.objects.unlink(o); c.objects.link(o)
    bpy.context.view_layer.layer_collection.children["canc"].exclude = True; r = np.random.default_rng(1)
    for i, (x, y) in enumerate(s2.army()): o = link(bpy.data.objects.new(f"n{i:04d}", None)); o.instance_type = "COLLECTION"; o.instance_collection = c; o.location = (x, y, 0); o.rotation_euler[2] = rad(r.uniform(-16, 16))
    noon(); return dict(eye=(.0, -15.5, 7.4), aim=(0, 6., 2.9), lens=42, f=6., foc=(0, 3, .6), X=None)


A, B = dict(clear=True), dict()
SHOTS.update(hook=dict(kit=Counter, build=hook, step=hook_step, n=len(HOOK), border=(.06, .36, .94, .92), **A), pair=dict(kit=Counter, build=pair, step=pair_step, n=len(PAIR), border=(.47, .0, 1., 1.), **A), surf=dict(kit=Counter, build=surf, step=None, n=1, **A), gauge=dict(kit=Counter, build=gauge, step=None, n=1, **A),
    burst=dict(kit=Picnic, build=burst, step=burst_step, n=len(BURST), border=(.0, .08, 1., 1.)), duel=dict(kit=Picnic, build=duel, step=duel_step, n=len(DUEL), border=(.0, .22, 1., .84)), talk=dict(kit=Picnic, build=talk, step=None, n=1), crowd=dict(kit=Picnic, build=crowd, step=None, n=1, res=(2160, 3840)))
if __name__ == "__main__": main()
