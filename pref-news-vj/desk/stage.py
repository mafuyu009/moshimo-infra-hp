#!/usr/bin/env python3
"""机の上の模型劇: 実写のように見える絵を Blender の Cycles で描く。顔・腕・文字は描かない（あとで act.py が手描き線で載せる）。
  python stage.py OUT_DIR SHOT[:a-b] [--size 1.0] [--spp 64] [--keep]      （python は bpy の入ったもの）
SHOT は下の SHOTS。止め絵は 0 番の1コマだけ。動く場面はコマ番号ごとに描く。
OUT_DIR/SHOT/00000.exr（光の量のまま + 液体の厚みの層）と、線を重ねるための位置の表 OUT_DIR/SHOT.json を書く。
単位は 10cm。建物の模型は 1/500（1m = 0.02）。
"""
import json, math, os, sys, time
import numpy as np
import bpy
from mathutils import Matrix, Vector
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE)); sys.path.insert(0, HERE)
os.environ["EP"] = "nakano"
import sunplaza as sp
import coffee as cf

W, H, SC = 1080, 1920, .02
ss = lambda x, a=0., b=1.: (lambda u: u * u * (3 - 2 * u))(min(1, max(0, (x - a) / (b - a))))
TEAL = (.030, .098, .108); RED = (.60, .060, .018); IVORY = (.62, .56, .43); WHITE = (.80, .79, .76)


# ---------------------------------------------------------------- 材質
def mat(name, col, rough=.5, metal=0., coat=0., sss=0., bump=0., scale=40., alpha=1., trans=0., var=0.):
    """bump: 表面のざらつき   var: 色むら"""
    m = bpy.data.materials.new(name); m.use_nodes = True; T = m.node_tree; N, K = T.nodes, T.links; P = N["Principled BSDF"]
    P.inputs["Base Color"].default_value = (*col, 1); P.inputs["Roughness"].default_value = rough; P.inputs["Metallic"].default_value = metal; P.inputs["Coat Weight"].default_value = coat; P.inputs["Coat Roughness"].default_value = .06
    if sss: P.inputs["Subsurface Weight"].default_value = sss; P.inputs["Subsurface Radius"].default_value = (.08, .05, .03)
    if trans: P.inputs["Transmission Weight"].default_value = trans; P.inputs["IOR"].default_value = 1.3
    if bump or var:
        tc = N.new("ShaderNodeTexCoord"); n = N.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = scale; n.inputs["Detail"].default_value = 5; K.new(tc.outputs["Object"], n.inputs["Vector"])
        if bump: b = N.new("ShaderNodeBump"); b.inputs["Strength"].default_value = bump; b.inputs["Distance"].default_value = .004; K.new(n.outputs[0], b.inputs["Height"]); K.new(b.outputs[0], P.inputs["Normal"])
        if var:
            r = N.new("ShaderNodeMapRange"); r.inputs["To Min"].default_value = 1 - var; r.inputs["To Max"].default_value = 1 + var; K.new(n.outputs[0], r.inputs["Value"]); mx = N.new("ShaderNodeVectorMath"); mx.operation = "SCALE"; mx.inputs[0].default_value = col; K.new(r.outputs[0], mx.inputs["Scale"]); K.new(mx.outputs[0], P.inputs["Base Color"])
    return m


def wood(name, a, b, rough=.38, coat=.25, scale=1.0):
    """木目: 引き伸ばした雑音を2段重ねる"""
    m = mat(name, a, rough, coat=coat); T = m.node_tree; N, K = T.nodes, T.links; P = N["Principled BSDF"]
    tc = N.new("ShaderNodeTexCoord"); mp = N.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (.35 * scale, 5.0 * scale, 5.0 * scale); K.new(tc.outputs["Object"], mp.inputs["Vector"])
    n = N.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 1.3; n.inputs["Detail"].default_value = 9; n.inputs["Roughness"].default_value = .62; n.inputs["Distortion"].default_value = .9; K.new(mp.outputs[0], n.inputs["Vector"])
    f = N.new("ShaderNodeTexNoise"); f.inputs["Scale"].default_value = 14; f.inputs["Detail"].default_value = 4; K.new(mp.outputs[0], f.inputs["Vector"])
    ad = N.new("ShaderNodeMath"); ad.operation = "MULTIPLY_ADD"; ad.inputs[1].default_value = .32; K.new(f.outputs[0], ad.inputs[0]); K.new(n.outputs[0], ad.inputs[2])
    r = N.new("ShaderNodeValToRGB"); r.color_ramp.elements[0].position = .42; r.color_ramp.elements[1].position = .86; r.color_ramp.elements[0].color = (*b, 1); r.color_ramp.elements[1].color = (*a, 1); K.new(ad.outputs[0], r.inputs[0]); K.new(r.outputs[0], P.inputs["Base Color"])
    bp = N.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = .22; bp.inputs["Distance"].default_value = .004; K.new(ad.outputs[0], bp.inputs["Height"]); K.new(bp.outputs[0], P.inputs["Normal"]); return m


def coffee_mat():
    """ミルク入りのコーヒー。厚みの層（AOV）も書き、線画の側で顔をうっすら透かす"""
    m = mat("coffee", (.56, .27, .105), .16, coat=.5, sss=.25); T = m.node_tree; N, K = T.nodes, T.links; P = N["Principled BSDF"]; P.inputs["IOR"].default_value = 1.36
    a = N.new("ShaderNodeAttribute"); a.attribute_name = "thick"; r = N.new("ShaderNodeValToRGB"); r.color_ramp.elements[0].color = (.30, .115, .035, 1); r.color_ramp.elements[1].color = (.66, .37, .175, 1); r.color_ramp.elements[0].position = .0; r.color_ramp.elements[1].position = .75; K.new(a.outputs["Fac"], r.inputs[0])
    K.new(r.outputs[0], P.inputs["Base Color"]); v = N.new("ShaderNodeOutputAOV"); v.aov_name = "liq"; x = N.new("ShaderNodeMath"); x.operation = "MULTIPLY_ADD"; x.inputs[1].default_value = .6; x.inputs[2].default_value = .4; K.new(a.outputs["Fac"], x.inputs[0]); K.new(x.outputs[0], v.inputs["Value"]); return m


# ---------------------------------------------------------------- 形
def link(o, par=None):
    bpy.context.scene.collection.objects.link(o)
    if par: o.parent = par
    return o


def obj(name, V, Fc, m, par=None, smooth=False, bevel=0., seg=3):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(map(float, v)) for v in V], [], [tuple(map(int, f)) for f in Fc], shade_flat=not smooth); me.validate(); me.materials.append(m); o = link(bpy.data.objects.new(name, me), par)
    if bevel: b = o.modifiers.new("b", "BEVEL"); b.width = bevel; b.segments = seg; b.limit_method = "ANGLE"; b.harden_normals = True
    return o


def grid(name, P, m, par=None, wrap=False):
    n, k = P.shape[:2]; i = np.arange(n * k).reshape(n, k); j = np.vstack([i, i[:1]]) if wrap else i
    return obj(name, P.reshape(-1, 3), np.stack([j[:-1, :-1], j[1:, :-1], j[1:, 1:], j[:-1, 1:]], -1).reshape(-1, 4), m, par, True)


def box(name, c, d, m, par=None, bevel=.01, rot=0.):
    x, y, z = np.array(d) / 2; V = [(sx * x, sy * y, sz * z) for sz in (-1, 1) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; o = obj(name, V, [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], m, par, bevel=bevel); o.location = c; o.rotation_euler[2] = rot; return o


def prism(name, P, y0, y1, m, par=None, bevel=.004):
    n = len(P); V = [(x, y, z) for y in (y0, y1) for x, z in P]; return obj(name, V, [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)] + [tuple(range(n))[::-1], tuple(range(n, 2 * n))], m, par, bevel=bevel)


def lathe(name, P, m, par=None, n=160):
    a = np.linspace(0, 2 * np.pi, n, endpoint=False)[:, None]; P = np.array(P, float); return grid(name, np.stack([P[None, :, 0] * np.cos(a), P[None, :, 0] * np.sin(a), np.repeat(P[None, :, 1], n, 0)], -1), m, par, True)


def tube(name, P, r, m, par=None, n=20, flat=1.0):
    """線 P に沿う管。r は太さ（点ごとでもよい）"""
    P = np.array(P, float); t = np.gradient(P, axis=0); t /= np.linalg.norm(t, axis=1)[:, None]; up = np.array([0, 1., 0]) if abs(t[:, 1]).max() < .9 else np.array([1., 0, 0]); u = np.cross(t, up); u /= np.linalg.norm(u, axis=1)[:, None]; v = np.cross(t, u); a = np.linspace(0, 2 * np.pi, n, endpoint=False); r = np.broadcast_to(r, len(P))
    return grid(name, np.stack([P + r[:, None] * (u * math.cos(k) + v * flat * math.sin(k)) for k in a]), m, par, True)


def empty(name, loc=(0, 0, 0), yaw=0., tilt=0., s=1.):
    o = link(bpy.data.objects.new(name, None)); o.matrix_world = Matrix.Translation(loc) @ Matrix.Rotation(math.radians(yaw), 4, "Z") @ Matrix.Rotation(math.radians(-tilt), 4, "X") @ Matrix.Scale(s, 4); return o


def text(name, s, c, size, m, par, depth=.002):
    cu = bpy.data.curves.new(name, "FONT"); cu.body = s; cu.size = size; cu.align_x = cu.align_y = "CENTER"; cu.extrude = depth; cu.materials.append(m); o = link(bpy.data.objects.new(name, cu), par); o.location = c; o.rotation_euler[0] = math.pi / 2; return o


# ---------------------------------------------------------------- 小道具
class Kit:
    """使う材質をまとめて作る"""
    def __init__(s):
        s.white = mat("white", WHITE, .55, bump=.10, scale=60, var=.03); s.pane = mat("pane", (.10, .15, .17), .18); s.line = mat("groove", (.36, .37, .37), .6); s.base = mat("base", (.23, .25, .25), .7, bump=.3, scale=90); s.green = mat("green", (.10, .19, .055), .9, bump=.9, scale=70, var=.4); s.steel = mat("steel", (.55, .55, .55), .25, 1.)
        s.red = mat("mug", RED, .16, coat=.6); s.inner = mat("inner", (.78, .75, .68), .2, coat=.5); s.paper = mat("paper", (.80, .78, .72), .8, bump=.12, scale=50, var=.03); s.blue = mat("blue", (.035, .11, .30), .75, bump=.1); s.folder = mat("folder", (.62, .40, .16), .7, bump=.2, var=.08, scale=20)
        s.ivory = mat("ivory", IVORY, .42, bump=.12, scale=160); s.key = mat("key", (.055, .058, .06), .4, bump=.1, scale=160); s.kred = mat("kred", (.62, .10, .03), .4); s.kgray = mat("kgray", (.27, .27, .25), .4); s.ink = mat("ink", (.85, .84, .8), .5); s.lcd = mat("lcd", (.33, .40, .27), .22, coat=.8); s.black = mat("black", (.012, .012, .013), .35)
        s.acr = mat("acr", (.20, .42, .50), .22, coat=.3, trans=.0); s.acrd = mat("acrd", (.05, .13, .17), .4); s.oak = wood("oak", (.52, .29, .125), (.27, .125, .045)); s.dark = wood("dark", (.13, .06, .03), (.05, .022, .012)); s.wall = mat("wall", TEAL, .85, bump=.2, scale=8, var=.10); s.brass = mat("brass", (.70, .42, .14), .28, 1.); s.coffee = coffee_mat()


def sunplaza(K, loc=(0, 0, 0), yaw=0., base=True):
    """建物の模型。外形は ../sunplaza.py（PLATEAU の外形に合わせた簡略モデル）と同じ"""
    e = empty("sun", loc, yaw, 0, SC); z0 = 0; b = .12
    for sd in (-1, 1): prism(f"fin{sd}", sp.FIN, *sorted((sd * sp.Y0, sd * sp.Y1)), K.white, e, b)
    prism("mid", sp.MID, -sp.Y0, sp.Y0, K.white, e, b); prism("wed", sp.WED, -16.6, 16.6, K.pane, e, .1)
    Q = [[(x - .25, y0, a), (x - .25, y1, a), (x - .25, y1, c), (x - .25, y0, c)] for x, y0, y1, a, c in sp.Ship.north()]; by = np.linspace(-16.6, 16.6, 13)
    for z in sp.HOT[:-1]: Q += [[(25.75, a + .35, z + .8), (25.75, b_ - .35, z + .8), (25.75, b_ - .35, z + 2.7), (25.75, a + .35, z + 2.7)] for a, b_ in zip(by[:-1], by[1:])]
    Q += [[(25.7, a + .5, 35), (25.7, c - .5, 35), (25.7, c - .5, 56), (25.7, a + .5, 56)] for a, c in zip(np.linspace(-16.8, 16.8, 7)[:-1], np.linspace(-16.8, 16.8, 7)[1:])]
    for z in sp.LEVELS[2:-1]:                                              # 側面の細い縦窓。顔を描く所は空けておく
        for x in np.arange(sp.SX - 3.4, max(float(sp.fin_x(z + 3)), -30) + 3, -5.2):
            if z > 68 or x > 20: Q += [[(x - .55, y, z + .4), (x + .55, y, z + .4), (x + .55, y, z + 2.7), (x - .55, y, z + 2.7)] for y in (-sp.Y1 - .13, sp.Y1 + .13)]
    for y in (-sp.Y1 - .12, sp.Y1 + .12):                                 # 側面の横目地
        for z in np.arange(6.2, 92, 4.9): Q.append([(sp.fin_x(z) + .6, y, z), (sp.SX - .3, y, z), (sp.SX - .3, y, z + .22), (sp.fin_x(z + .22) + .6, y, z + .22)])
    n = len(Q); nj = 2 * len(np.arange(6.2, 92, 4.9)); Q = np.array(Q, float); obj("win", Q[:n - nj].reshape(-1, 3), np.arange((n - nj) * 4).reshape(-1, 4), K.pane, e); obj("joint", Q[n - nj:].reshape(-1, 3), np.arange(nj * 4).reshape(-1, 4), K.line, e)
    for x in np.linspace(25.6, 55, 9): z = 33.8 - 23.8 * (x - 25.5) / 29.7; box(f"mul{x:.0f}", (x, 0, z + .15), (.35, 33.4, .3), K.white, e, 0)
    for y in np.linspace(-16.6, 16.6, 10): tube(f"rib{y:.0f}", [(25.5, y, 34.0), (40, y, 22.4), (55.2, y, 10.2), (55.2, y, 6)], .2, K.white, e, 6)
    if base:
        box("bd", (0, 0, -1.8), (150, 74, 3.6), K.base, e, .5); r = np.random.default_rng(3)
        for i, (x, y) in enumerate([(-66, -28), (-58, -31), (-49, -30), (-68, 12), (-66, 26), (62, -30), (69, -22), (66, 10), (68, 24), (48, -31), (34, -32)]): s = r.uniform(3.2, 5.2); tube(f"tr{i}", [(x, y, 0), (x, y, s * 1.2)], .4, K.dark, e, 6); o = lathe(f"tb{i}", [(max(1e-3, s * math.sin(a) * (1 + .08 * math.sin(9 * a + i))), s * 1.9 - s * 1.1 * math.cos(a)) for a in np.linspace(0, math.pi, 14)], K.green, e, 20); o.location = (x, y, 0)
    return e


def mug(K, loc=(0, 0, 0), yaw=0.):
    e = empty("mug", loc, yaw); zs = np.linspace(.03, cf.MH - .012, 40); out = [(cf.ro(z), z) for z in zs]; rim = [(cf.ro(cf.MH) - .016 + .016 * math.cos(a), cf.MH - .012 + .014 * math.sin(a)) for a in np.linspace(.2, math.pi, 8)]; inn = [(cf.ro(z) - .034, z) for z in np.linspace(cf.MH - .02, .10, 30)]
    lathe("mugo", [(1e-3, .022), (.26, .022), (.29, .0), (.315, .0), (.335, .012), *out, *rim[:4]], K.red, e); lathe("mugi", [*rim[3:], *inn, (.2, .06), (1e-3, .055)], K.inner, e)
    a = np.linspace(0, 1, 40); cz = .775 - .56 * a + .03 * np.sin(np.pi * a); cx = -(cf.ro(cz) - .012) - .37 * np.sin(np.pi * a) ** .72; tube("handle", np.stack([cx, 0 * a, cz], 1), .052, K.red, e, 20, 1.35); return e


def calc(K, loc=(0, 0, 0), yaw=0., tilt=14.):
    """電卓。表の面が y=0、下の端が z=0。上から、表示の窓・顔の場所・ボタン"""
    e = empty("calc", loc, yaw, tilt); x, z, r = .52, 1.52, .09; P = [(cx + r * math.cos(a), cz + r * math.sin(a)) for cx, cz, a0 in ((x - r, z - r, 0), (-x + r, z - r, 90), (-x + r, r, 180), (x - r, r, 270)) for a in np.radians(np.linspace(a0, a0 + 90, 8))]
    prism("body", P[::-1], 0, .20, K.ivory, e, .03); box("bez", (0, -.002, 1.29), (.88, .03, .30), K.black, e, .012); box("lcd", (0, -.0205, 1.29), (.80, .006, .225), K.lcd, e, .002)
    lab = ["7", "8", "9", "÷", "4", "5", "6", "×", "1", "2", "3", "−", "0", ".", "=", "+"]
    for i, s in enumerate(lab): cx, cz = -.345 + .23 * (i % 4), .575 - .148 * (i // 4); m = K.kred if s == "=" else K.kgray if i % 4 == 3 else K.key; box(f"k{i}", (cx, -.022, cz), (.185, .07, .108), m, e, .018); text(f"t{i}", s, (cx, -.0585, cz), .085, K.ink, e)
    tube("prop", [(0, .2, .95), (0, .2 + .95 * math.tan(math.radians(34)), -.02)], .022, K.steel, e, 10); return e


def tower(K, loc, yaw=0.):
    """白紙になった計画の塔。61階・262m。幅と見た目は模式"""
    e = empty("tower", loc, yaw, 0, SC); O = []; h = 262 / 61
    for k in range(61): o = box(f"f{k}", (0, 0, h * (k + .5)), (54, 48, h * .74), K.acr, e, .15); c = box(f"c{k}", (0, 0, h * (k + .5)), (49, 43, h * 1.0), K.acrd, e, 0); O.append((o, c))
    return e, O


def blocks(K):
    """3つの用途の積み木。高さの分け方は ../sunplaza.py の BLOCKS と同じ（模式）"""
    C = [mat("b0", (.66, .17, .055), .55, bump=.1), mat("b1", (.70, .45, .10), .55, bump=.1), mat("b2", (.13, .37, .33), .55, bump=.1)]; out = []
    for i, (_, z0, z1) in enumerate(sp.BLOCKS):
        e = empty(f"blk{i}", (0, 0, 0), 0, 0, SC); f = sp.cutpoly(sp.FIN, z0, z1); g = sp.cutpoly(sp.MID, z0, z1)
        for sd in (-1, 1): prism(f"bf{i}{sd}", f, *sorted((sd * sp.Y0, sd * sp.Y1)), C[i], e, .2)
        prism(f"bm{i}", g, -sp.Y0, sp.Y0, C[i], e, .2)
        if i == 0: prism("bw", sp.WED, -16.6, 16.6, C[i], e, .2)
        out.append(e)
    return out


def books(K, loc, spec, yaw=0.):
    z = loc[2]; r = np.random.default_rng(len(spec))
    for i, (w, d, h, col) in enumerate(spec):
        a = math.radians(yaw + r.uniform(-7, 7)); m = mat(f"bk{loc[0]:.1f}{i}", col, .6, bump=.2, scale=30); c = (loc[0] + r.uniform(-.06, .06), loc[1], z + h / 2)
        box(f"bp{i}", c, (w - .05, d - .05, h - .05), K.paper, None, .004, a); [box(f"bc{i}{q}", (c[0], c[1], c[2] + q * (h / 2 - .014)), (w, d, .028), m, None, .006, a) for q in (-1, 1)]; ca, sa = math.cos(a), math.sin(a); box(f"bs{i}", (c[0] + sa * d / 2, c[1] - ca * d / 2, c[2]), (w, .03, h), m, None, .012, a); z += h
    return z


def back(K, frames=True):
    """机・壁・奥の小物"""
    box("desk", (0, 2, -.2), (26, 13, .4), K.oak, None, .05); box("wallb", (0, 12, 6), (40, .2, 24), K.wall, None, 0)
    books(K, (-2.9, 6.3, 0), [(1.9, 1.4, .32, (.30, .06, .03)), (1.8, 1.3, .26, (.55, .42, .24)), (1.7, 1.25, .36, (.05, .11, .15)), (1.6, 1.2, .22, (.62, .55, .42))], 12)
    pot = lathe("pot", [(1e-3, 0), (.42, 0), (.55, .85), (.5, .85), (.47, .7), (1e-3, .7)], mat("pot", (.55, .22, .11), .8, bump=.3)); pot.location = (2.75, 6.6, 0); r = np.random.default_rng(8)
    for i in range(26):
        a, l, up = r.uniform(0, 6.28), r.uniform(1.1, 2.3), r.uniform(.8, 1.9); t = np.linspace(0, 1, 9); q = np.stack([math.cos(a) * l * .62 * t ** 1.4, math.sin(a) * l * .62 * t ** 1.4, .7 + up * t * 1.5 - .9 * t ** 3], 1) + np.array([2.75, 6.6, 0]); tube(f"leaf{i}", q, .13 * np.sin(np.pi * np.clip(t * .93 + .06, 0, 1)) ** .8 + .006, K.green, None, 8, .12)
    for x, z, w, h, c in () if not frames else ((-1.1, 5.6, 1.7, 2.2, (.55, .36, .20)), (1.3, 6.3, 1.3, 1.6, (.62, .55, .45))): box("fr", (x, 11.8, z), (w, .12, h), K.dark, None, .02); box("pic", (x, 11.72, z), (w - .25, .06, h - .25), mat("pic", c, .7, var=.6, scale=2.), None, 0)
    cup = lathe("pencup", [(1e-3, 0), (.36, 0), (.36, 1.0), (.33, 1.0), (.33, .1), (1e-3, .1)], K.blue); cup.location = (.55, 5.6, 0)
    for i, c in enumerate(((.65, .10, .03), (.70, .42, .05), (.04, .16, .28), (.10, .25, .12))): tube(f"pen{i}", [(.55 + .1 * (i - 1.5), 5.6, .1), (.55 + .27 * (i - 1.5), 5.6 + .1 * (i % 2), 1.75 + .13 * (i % 3))], .04, mat(f"pen{i}", c, .4), None, 6)


def lights(kind="day", bar=12.35):
    """窓からの日差しと、窓枠の影、部屋の回り込みの光"""
    w = bpy.data.worlds.new("w"); bpy.context.scene.world = w; w.use_nodes = True; T = w.node_tree; N, L = T.nodes, T.links; bg = N["Background"]; im = N.new("ShaderNodeTexEnvironment"); im.image = bpy.data.images.load(os.path.join(bpy.utils.system_resource("DATAFILES"), "studiolights", "world", "interior.exr")); mp = N.new("ShaderNodeMapping"); mp.inputs["Rotation"].default_value = (0, 0, math.radians(200)); tc = N.new("ShaderNodeTexCoord"); L.new(tc.outputs["Generated"], mp.inputs[0]); L.new(mp.outputs[0], im.inputs[0]); L.new(im.outputs[0], bg.inputs[0]); day = kind == "day"; bg.inputs[1].default_value = .20 if day else .10
    def sun(name, d, e, col, ang):
        q = bpy.data.lights.new(name, "SUN"); q.energy, q.color, q.angle = e, col, math.radians(ang); o = link(bpy.data.objects.new(name, q)); o.rotation_mode = "QUATERNION"; o.rotation_quaternion = Vector(d).to_track_quat("-Z", "Y")
    def area(name, loc, aim, sx, sy, e, col):
        q = bpy.data.lights.new(name, "AREA"); q.shape = "RECTANGLE"; q.size, q.size_y, q.energy, q.color = sx, sy, e, col; o = link(bpy.data.objects.new(name, q)); o.location = loc; o.rotation_mode = "QUATERNION"; o.rotation_quaternion = (Vector(aim) - Vector(loc)).to_track_quat("-Z", "Y"); return o
    fr = mat("frame", (.02, .02, .02), .9)                                # 窓枠（画面の外）。影だけが机と壁に落ちる
    if day: [box("gv", (-11, y, 10), (.1, w, 30), fr, None, 0) for y, w in ((-14.5, 6), (-5.9, .5), (-.6, .55), (3.9, .5), (9.5, 3.2))]; [box("gh", (-11, 0, z), (.1, 40, w), fr, None, 0) for z, w in ((6.2, 2.4), (bar, .5), (19, 3))]
    if day: sun("daylight", (.80, .62, -.62), 5.2, (1.0, .82, .58), 1.5); area("sky", (-9, -5, 6), (0, 0, 1), 5, 6, 130, (.66, .84, 1.0)); area("rim", (7, 6, 5), (0, 0, 1), 3, 5, 190, (1.0, .80, .58))
    else: sun("daylight", (.93, .52, -.24), 3.4, (1.0, .43, .15), 1.2); area("sky", (-9, -5, 6), (0, 0, 1), 5, 6, 200, (.42, .56, 1.0)); area("rim", (6, 7, 4), (0, 0, 1), 3, 5, 260, (1.0, .52, .22))


# ---------------------------------------------------------------- 場面
# 目の位置, 見る点, 画角（36mm縦のレンズ mm）, 絞り
def hook(K): sunplaza(K, (.08, 0, .07), 15); return dict(eye=(-1.9, -8.6, 2.0), aim=(.0, 0, 1.52), lens=72, f=1.6)
def wide(K):
    z = books(K, (.08, 1.25, 0), [(3.0, 2.0, .30, (.07, .17, .20)), (2.8, 1.95, .24, (.58, .44, .26)), (2.6, 1.85, .28, (.33, .07, .035))], 4); sunplaza(K, (.02, 1.25, z + .07), 13); mug(K, (-.80, -1.0, 0), 20); calc(K, (.94, -.95, .02), 13); return dict(eye=(0, -11.6, 3.3), aim=(0, .3, 1.76), lens=64, f=1.6)
def even(K): return wide(K)
def form(K): sunplaza(K, (.0, 0, .07), 9); return dict(eye=(-.9, -9.6, 1.7), aim=(-.12, 0, 1.46), lens=70, f=1.8)
def solid(K): sunplaza(K, (.0, 0, .07), 9); return dict(eye=(-.9, -12.4, 4.6), aim=(.02, -.35, 1.02), lens=84, f=2.4)
def calc1(K): calc(K, (0, 0, .02), 7); books(K, (-2.0, 2.6, 0), [(1.9, 1.4, .3, (.07, .17, .20)), (1.7, 1.3, .24, (.58, .44, .26))], -20); return dict(eye=(.25, -6.3, 1.65), aim=(0, 0, .92), lens=72, f=1.4)
def mug1(K): mug(K, (.05, 0, 0), 14); return dict(eye=(.1, -5.6, 1.62), aim=(-.03, 0, .82), lens=72, f=1.4)
def tow(K): sunplaza(K, (-.62, -.4, .07), 10); box("tb", (1.02, 1.5, .03), (1.9, 1.5, .06), K.base, None, .01); return dict(eye=(-.6, -15.8, 2.5), aim=(.12, 0, 2.62), lens=70, f=1.8)
def split(K):
    sunplaza(K, (.0, 0, .07), 9)
    for s in (-1, 1): x = s * .80; box(f"card{s}", (x, 1.0, 2.86), (1.42, .02, 1.50), K.paper, None, .004); box(f"foot{s}", (x, 1.03, .09), (.5, .36, .18), K.dark, None, .02); tube(f"wire{s}", [(x, 1.03, .1), (x, 1.03, 2.2)], .016, K.brass, None, 8); box(f"clip{s}", (x, 1.02, 2.13), (.16, .07, .09), K.brass, None, .01)
    return dict(eye=(0, -11.4, 2.35), aim=(0, 0, 1.92), lens=70, f=2.8)
def duo(K):
    mug(K, (-.62, -.05, 0), 16); calc(K, (.66, 0, .02), 13); a = np.linspace(0, 2.6 * 2 * np.pi, 160); z = np.array([0, 1.66]); R = .16 + .0045 * a; roll = np.stack([np.stack([R * np.cos(a), R * np.sin(a), np.full_like(a, q)], -1) for q in z], 1); m = grid("roll", roll, K.paper); m.location = (-1.02, 1.25, 0); m.rotation_euler = (math.radians(-5), math.radians(7), 0); s = m.modifiers.new("t", "SOLIDIFY"); s.thickness = .004
    o = box("fold", (1.0, 1.35, .98), (1.75, .02, 1.9), K.folder, None, .01); o.rotation_euler[0] = math.radians(-10); o = box("fold2", (1.02, 1.27, .84), (1.75, .02, 1.62), K.folder, None, .01); o.rotation_euler[0] = math.radians(-6); return dict(eye=(0, -8.4, 1.95), aim=(0, 0, 1.24), lens=70, f=2.0)


CW, CHH = 1.30, 1.18                                                  # めくりカレンダーの紙の幅と丈
def cal(K, loc, yaw):
    e = empty("cal", loc, yaw, 0); t = math.radians(17); h = 1.32
    for s in (-1, 1): o = box(f"cb{s}", (0, s * math.sin(t) * .66, h / 2), (CW + .12, .035, h), K.dark, e, .01); o.rotation_euler[0] = -s * t if s < 0 else -t; o.rotation_euler[0] = t if s > 0 else -t
    for i in range(17): x = -CW / 2 + .06 + (CW - .12) * i / 16; a = np.linspace(0, 2 * np.pi, 18); tube(f"ring{i}", np.stack([0 * a + x, .055 * np.cos(a), h - .01 + .055 * np.sin(a)], 1), .009, K.steel, e, 6)
    return e
def page(K, e, name, u):
    """めくる途中の紙。u=0 手前に垂れている、u=1 向こう側へ倒れた"""
    t = math.radians(17); s = np.linspace(0, CHH, 30); q = t + (2 * math.pi - 2 * t) * u - 1.9 * math.sin(math.pi * u) * (s / CHH) ** 1.2      # 真下から測った角度。手前が正。先のほうが遅れてついてくる
    D = np.stack([-np.sin(q), -np.cos(q)], 1); P = np.vstack([[0, 0], np.cumsum((D[1:] + D[:-1]) / 2 * (s[1] - s[0]), 0)]); V = np.stack([np.stack([np.full(len(s), x), P[:, 0] - .06 * (1 - 2 * u), P[:, 1] + 1.32], 1) for x in np.linspace(-CW / 2, CW / 2, 12)])
    o = grid(name, V, K.paper, e); k = o.modifiers.new("t", "SOLIDIFY"); k.thickness = .004; return o
def wait(K):
    sunplaza(K, (-.30, .75, .07), 13); e = cal(K, (.74, -1.55, 0), 13); e.scale = (.74,) * 3; page(K, e, "p0", 0.0); return dict(eye=(.0, -10.8, 2.6), aim=(.06, 0, 1.40), lens=70, f=2.2)


SETS = dict(hook=hook, wide=wide, even=even, form=form, solid=solid, stack=solid, calc1=calc1, mug1=mug1, pour=mug1, drip=mug1, tow=tow, build=tow, split=split, duo=duo, wait=wait, flip=wait)


# ---- 動くところ。戻り値は、描く範囲（画面の左・上・右・下。0〜1）
def bounce(u): return 1 - (1 - u) ** 3 if u < 1 else 1.


STACK = 27                                                          # 15コマ/秒
def stack_init(K): [bpy.data.objects.remove(o, do_unlink=True) for o in list(bpy.data.objects) if o.parent and o.parent.name == "sun" and o.name != "bd" and not o.name.startswith("t")]; return blocks(K)
def stack_step(B, i):
    """3つの積み木が、離れた所から跳ねて重なる"""
    home = [(0, 0, 0), (-.42, -1.75, 0), (.62, -1.80, 0)]; rot = [0, 14, -16]; t0 = [0, 7, 14]; z0 = [b[1] * SC for b in sp.BLOCKS]
    for k, e in enumerate(B):
        u = min(1, max(0, (i - t0[k]) / 6)); v = ss(u); hx, hy, _ = home[k]; g = -z0[k] if k else 0; ox = 0
        p = (hx * (1 - v) + ox * (1 - v), hy * (1 - v), .07 + (g - .02) * (1 - v) + (.55 + .35 * k) * math.sin(math.pi * min(1, u * 1.02)) * (1 - .25 * v)); w = [.0, .10, -.10, .05, 0][min(4, max(0, i - t0[k] - 6))] if u >= 1 else 0
        e.matrix_world = Matrix.Translation(p) @ Matrix.Rotation(math.radians(9 + rot[k] * (1 - v)), 4, "Z") @ Matrix.Rotation(w * .5, 4, "Y") @ Matrix.Diagonal((SC * (1 + abs(w)), SC * (1 + abs(w)), SC * (1 - abs(w)), 1))


BUILD = 18                                                          # 0=何もない, 17=完成
def build_init(K): return tower(K, (1.02, 1.5, .06), 5)[1]
def build_step(O, i):
    n = 61 * ss(i / 15) ** .9 if i < 16 else 61
    for k, (a, c) in enumerate(O):
        on = k < n; a.hide_render = c.hide_render = not on
        if on: f = max(0, k - (n - 7)) / 7 if i < 15 else 0; a.location.z = 262 / 61 * (k + .5) + f * f * 26; c.location.z = a.location.z; a.rotation_euler[2] = f * .5 * (1 if k % 2 else -1)


FLIP = 9
def flip_init(K): return K
def flip_step(K, i):
    for o in [o for o in bpy.data.objects if o.name.startswith("pf")]: bpy.data.objects.remove(o, do_unlink=True)
    page(K, bpy.data.objects["cal"], "pf", (i + .5) / FLIP)


def pour_init(K):
    e = bpy.data.objects["mug"]; o = {}
    for nm, P in (("film", cf.film(0)[0]), ("pool", cf.pool(0)[0]), ("jet", cf.jet(0)[0])): q = grid("liq_" + nm, P, K.coffee, e if nm == "film" else None, True); q.data.attributes.new("thick", "FLOAT", "POINT"); o[nm] = q
    return o
def pour_step(O, i):
    t = i / 30; m = bpy.data.objects["mug"].matrix_world.translation
    for nm, fn in (("film", cf.film), ("pool", cf.pool), ("jet", cf.jet)):
        P, h = fn(t); P = P + (np.array([m.x, m.y, 0]) if nm != "film" else 0); me = O[nm].data; me.vertices.foreach_set("co", P.astype(np.float32).ravel()); me.attributes["thick"].data.foreach_set("value", h.astype(np.float32).ravel()); me.update()


ANIM = dict(stack=(STACK, stack_init, stack_step), build=(BUILD, build_init, build_step), flip=(FLIP, flip_init, flip_step), pour=(cf.FRAMES, pour_init, pour_step))
BORDER = dict(stack=(0, .22, 1, .97), build=(.40, 0, 1, .95), flip=(.25, .30, 1, .95), pour=(.12, 0, .97, .90))


def main():
    a = sys.argv[1:]; opt = lambda k, d: type(d)(a[a.index(k) + 1]) if k in a else d; out = a[0]; nm, _, rg = a[1].partition(":")
    bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; s.render.engine = "CYCLES"; c = s.cycles; c.device = "CPU"; c.samples = opt("--spp", 64); c.use_adaptive_sampling = True; c.adaptive_threshold = opt("--thr", .03); c.use_denoising = True; c.denoiser = "OPENIMAGEDENOISE"; c.max_bounces = 6; c.diffuse_bounces = 3; c.glossy_bounces = 3; c.transmission_bounces = 4; c.caustics_reflective = c.caustics_refractive = False; c.sample_clamp_indirect = 6; s.render.use_persistent_data = True
    k = opt("--size", 1.0); s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = W, H, int(round(k * 100)); f = s.render.image_settings; f.media_type = "MULTI_LAYER_IMAGE"; f.file_format = "OPEN_EXR_MULTILAYER"; f.color_depth = "16"; f.exr_codec = "DWAA"
    v = s.view_layers[0].aovs.add(); v.name = "liq"; v.type = "VALUE"
    K = Kit(); back(K, nm in ("hook", "wide", "even"));                 # 額縁は、文字と重ならない場面だけに掛ける
    lights("even" if nm == "even" else "day", 15.2 if nm == "split" else 12.35); C = SETS[nm](K); cd = bpy.data.cameras.new("c"); cam = link(bpy.data.objects.new("c", cd)); s.camera = cam; cd.sensor_fit = "VERTICAL"; cd.sensor_height = 36; cd.lens = C["lens"]; q = (Vector(C["aim"]) - Vector(C["eye"])).to_track_quat("-Z", "Y"); cam.matrix_world = Matrix.Translation(C["eye"]) @ q.to_matrix().to_4x4()
    foc = {"hook": (0, -.49, 1), "wide": (0, -.3, 1), "even": (0, -.3, 1), "mug1": (0, -.4, .6), "pour": (0, -.4, .6), "calc1": (0, 0, .8), "split": (0, .1, 1.6), "duo": (0, -.25, .8), "wait": (0, -.8, 1), "flip": (0, -.8, 1), "tow": (0, -.4, 1), "build": (0, -.4, 1)}.get(nm, (0, -.49, 1)); cd.dof.use_dof = True; cd.dof.aperture_fstop = C["f"] * .1; cd.dof.focus_distance = -(cam.matrix_world.inverted() @ Vector(foc)).z
    n, init, step = ANIM.get(nm, (1, lambda K: None, lambda X, i: None)); X = init(K); bpy.context.view_layer.update()
    def border(i):
        x0, y0, x1, y1 = (.24, 0, .87, .53) if nm == "pour" and i / 30 < cf.SPILL - .04 else BORDER[nm]; s.render.use_border = True; s.render.border_min_x, s.render.border_max_x, s.render.border_min_y, s.render.border_max_y = x0, x1, 1 - y1, 1 - y0
    P = np.array(cam.matrix_world.inverted()); f_ = cd.lens / 36 * H; J = {"view": P.tolist(), "f": f_, "obj": {o.name: np.array(o.matrix_world).tolist() for o in bpy.data.objects if o.type == "EMPTY"}}; os.makedirs(f"{out}/{nm}", exist_ok=True); json.dump(J, open(f"{out}/{nm}.json", "w"))
    fr = range(n)
    if rg: p, _, q = rg.partition("-"); fr = range(int(p), int(q or p) + 1, opt("--step", 1))
    for i in fr:
        p = f"{out}/{nm}/{i:05d}.exr"
        if "--keep" in a and os.path.exists(p): continue
        if nm in BORDER and "--full" not in a: border(i)
        T = time.time(); step(X, i); s.render.filepath = h = f"{out}/{nm}/.{i:05d}.exr"; bpy.ops.render.render(write_still=True); os.replace(h, p); print("FRAME", nm, i, round(time.time() - T, 1), "s", flush=True)


if __name__ == "__main__": main()
