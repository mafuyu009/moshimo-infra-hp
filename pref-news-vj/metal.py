#!/usr/bin/env python3
"""金属の絵（形と重さの場面）を Blender の Cycles で描く。カメラは本編と同じなので、線画や写真とぴったり重なる。
  python metal.py CAMS.json OUT_DIR SHOT[:a-b] [--size 1.0] [--spp 32] [--step 1]     （python は bpy の入ったもの）
CAMS.json は film.py cams が書き出す。SHOT は下の SHOTS の名前。コマ番号は本編の通し番号。
"""
import json, math, os, sys, time
import numpy as np
import bpy
from mathutils import Matrix
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import ship as sp

W, H, BEAT, FPS = 1080, 1920, .46875, 30
ORG, ICE, SAND = (1.0, .30, .07), (.22, .55, 1.0), (1.0, .62, .20)
ss = lambda x, a=0., b=1.: (lambda u: u * u * (3 - 2 * u))(min(1, max(0, (x - a) / (b - a))))
eio = lambda u: (lambda u: u * u * u * (u * (6 * u - 15) + 10))(min(1, max(0, u)))


# ---------------------------------------------------------------- 材質
def mat(name, base=(.10, .105, .115), rough=.26, metal=1.0, glow=None, bump=0.0, clip=None, attr=None):
    """glow='z': 高さ LEVEL の近くだけ白く光る   clip='X'か'Z': その向きで LEVEL より先を消し、切り口を光らせる   attr: 頂点ごとの値で光らせる"""
    m = bpy.data.materials.new(name); m.use_nodes = True; T = m.node_tree; N, K = T.nodes, T.links; P = N["Principled BSDF"]
    P.inputs["Base Color"].default_value = (*base, 1); P.inputs["Metallic"].default_value = metal; P.inputs["Roughness"].default_value = rough
    if glow or clip:
        g = N.new("ShaderNodeNewGeometry"); x = N.new("ShaderNodeSeparateXYZ"); K.new(g.outputs["Position"], x.inputs[0])
        lv = N.new("ShaderNodeValue"); lv.name = "LEVEL"; sub = N.new("ShaderNodeMath"); sub.operation = "SUBTRACT"; K.new(x.outputs[clip or "Z"], sub.inputs[0]); K.new(lv.outputs[0], sub.inputs[1])
        ab = N.new("ShaderNodeMath"); ab.operation = "ABSOLUTE"; K.new(sub.outputs[0], ab.inputs[0]); mr = N.new("ShaderNodeMapRange"); mr.name = "BAND"; mr.interpolation_type = "SMOOTHERSTEP"
        mr.inputs["From Min"].default_value = 0; mr.inputs["From Max"].default_value = 1.3; mr.inputs["To Min"].default_value = 1; mr.inputs["To Max"].default_value = 0; K.new(ab.outputs[0], mr.inputs["Value"])
        pw = N.new("ShaderNodeMath"); pw.operation = "POWER"; pw.inputs[1].default_value = 3; K.new(mr.outputs[0], pw.inputs[0]); mu = N.new("ShaderNodeMath"); mu.name = "GAIN"; mu.operation = "MULTIPLY"; mu.inputs[1].default_value = 6; K.new(pw.outputs[0], mu.inputs[0])
        P.inputs["Emission Color"].default_value = (.92, .96, 1, 1); K.new(mu.outputs[0], P.inputs["Emission Strength"])
        if clip:
            gt = N.new("ShaderNodeMath"); gt.operation = "GREATER_THAN"; gt.inputs[1].default_value = 0; K.new(sub.outputs[0], gt.inputs[0]); tr = N.new("ShaderNodeBsdfTransparent"); mx = N.new("ShaderNodeMixShader")
            K.new(gt.outputs[0], mx.inputs[0]); K.new(P.outputs[0], mx.inputs[1]); K.new(tr.outputs[0], mx.inputs[2]); K.new(mx.outputs[0], N["Material Output"].inputs["Surface"])
    if attr:
        a = N.new("ShaderNodeAttribute"); a.attribute_name = attr; P.inputs["Emission Color"].default_value = (1.0, .30, .07, 1); attr != "none" and K.new(a.outputs["Fac"], P.inputs["Emission Strength"])
    if bump:
        n = N.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 2.2; n.inputs["Detail"].default_value = 6; tc = N.new("ShaderNodeTexCoord"); K.new(tc.outputs["Object"], n.inputs["Vector"])
        b = N.new("ShaderNodeBump"); b.inputs["Strength"].default_value = bump; b.inputs["Distance"].default_value = .05; K.new(n.outputs[0], b.inputs["Height"]); K.new(b.outputs[0], P.inputs["Normal"])
    return m


def emit(name, col, s):
    m = bpy.data.materials.new(name); m.use_nodes = True; P = m.node_tree.nodes["Principled BSDF"]; P.inputs["Base Color"].default_value = (0, 0, 0, 1); P.inputs["Emission Color"].default_value = (*col, 1); P.inputs["Emission Strength"].default_value = s; return m


def setv(m, node, v, idx=None):
    n = m.node_tree.nodes[node]
    if idx is None: n.outputs[0].default_value = v
    else: n.inputs[idx].default_value = v


# ---------------------------------------------------------------- 形
def obj(name, V, Fc, m, smooth=True, bevel=0.0):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(map(float, v)) for v in V], [], [tuple(map(int, f)) for f in Fc], shade_flat=not smooth); me.validate(); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); me.materials.append(m)
    if bevel: b = o.modifiers.new("b", "BEVEL"); b.width = bevel; b.segments = 3; b.limit_method = "ANGLE"
    return o


def sheet(name, fn, us, vs, m, thick=0.0):
    P = fn(*np.meshgrid(us, vs, indexing="ij")); n, k = P.shape[:2]; i = np.arange(n * k).reshape(n, k); o = obj(name, P.reshape(-1, 3), np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4), m)
    if thick: s = o.modifiers.new("t", "SOLIDIFY"); s.thickness = thick; s.offset = 0; e = o.modifiers.new("b", "BEVEL"); e.width = thick * .3; e.segments = 2; e.limit_method = "ANGLE"
    return o


def tubes(name, lines, r, m):
    c = bpy.data.curves.new(name, "CURVE"); c.dimensions = "3D"; c.bevel_depth = r; c.bevel_resolution = 2
    for p in lines: s = c.splines.new("POLY"); s.points.add(len(p) - 1); s.points.foreach_set("co", np.c_[p, np.ones(len(p))].astype(np.float32).ravel()); s.use_smooth = True
    c.materials.append(m); o = bpy.data.objects.new(name, c); bpy.context.scene.collection.objects.link(o); return o


def chains(seg):
    """細切れの線分を、つながった線に戻す"""
    out, cur = [], [seg[0, 0], seg[0, 1]]
    for a, b in seg[1:]:
        if np.abs(a - cur[-1]).max() < 1e-4: cur.append(b)
        else: out.append(np.array(cur)); cur = [a, b]
    return out + [np.array(cur)]


def tiles(ns=44, nq=26, gap=.10):
    """屋根の板。1枚ずつ動かせるように、板の中心と向きも返す"""
    se, qe = np.linspace(-.995, .995, ns + 1), np.linspace(-.985, .985, nq + 1); V, Fc, own = [], [], []
    for i in range(ns):
        for j in range(nq):
            ds, dq = (se[i + 1] - se[i]) * gap / 2, (qe[j + 1] - qe[j]) * gap / 2; c = np.array([sp.roof(a, b) for a, b in ((se[i] + ds, qe[j] + dq), (se[i + 1] - ds, qe[j] + dq), (se[i + 1] - ds, qe[j + 1] - dq), (se[i] + ds, qe[j + 1] - dq))]); b = len(V) * 1
            V += [*(c + [0, 0, .10]), *(c - [0, 0, .30])]; Fc += [(b, b + 1, b + 2, b + 3), (b, b + 4, b + 5, b + 1), (b + 1, b + 5, b + 6, b + 2), (b + 2, b + 6, b + 7, b + 3), (b + 3, b + 7, b + 4, b)]; own += [i * nq + j] * 8
    return np.array(V), Fc, np.array(own)


def build(M):
    """M: 材質の辞書 hull roof line col glass → オブジェクトの辞書"""
    O = {}; u = np.linspace(-1, 1, 97)
    for sd in (-1, 1): O[f"hull{sd}"] = sheet(f"hull{sd}", lambda a, b, sd=sd: sp.hull(a, b, sd), u, np.linspace(0, 1, 9), M["hull"], .5)
    O["deck"] = sheet("deck", lambda a, b: sp.roof(a, b) - np.array([0, 0, .55]), u, np.linspace(-1, 1, 25), M["hull"]); O["soffit"] = sheet("soffit", sp.soffit, u, np.linspace(-1, 1, 17), M["hull"], .3)
    for e in (-1, 1): O[f"end{e}"] = sheet(f"end{e}", lambda y, v, e=e: sp.soffit(np.full_like(y, .93 * e), y) + (sp.roof(np.full_like(y, .93 * e), y) - sp.soffit(np.full_like(y, .93 * e), y)) * v[..., None], np.linspace(-1, 1, 17), np.linspace(0, 1, 5), M["hull"], .3)
    V, Fc, own = tiles(); O["tiles"] = obj("tiles", V, Fc, M["roof"], smooth=False); O["_tiles"] = (V, own)
    for i, (sx, sy) in enumerate(((-1, -1), (1, -1), (1, 1), (-1, 1))): O[f"col{i}"] = obj(f"col{i}", sp.column(sx, sy), sp.Q5, M["col"], smooth=False, bevel=.35)
    s = sp.Ship(); s_ = lambda k: chains(s.seg[s.kind == k])
    O["edge"] = tubes("edge", s_(sp.EDGE), .26, M["line"]); O["rib"] = tubes("rib", s_(sp.HULL), .07, M["line"]); O["det"] = tubes("det", s_(sp.DETAIL), .11, M["line"]); O["lat"] = tubes("lat", s_(sp.SOFFIT), .13, M["line"]); O["glass"] = tubes("glass", s_(sp.GLASS), .10, M["line"])
    if "rod" in M: O["rod"] = tubes("rod", s_(sp.ROD), .15, M["rod"])
    return O


def light(name, loc, aim, size, sy, e, col=(1, 1, 1), spread=math.pi):
    L = bpy.data.lights.new(name, "AREA"); L.shape = "RECTANGLE"; L.size, L.size_y, L.energy, L.color, L.spread = size, sy, e, col, spread; o = bpy.data.objects.new(name, L); bpy.context.scene.collection.objects.link(o); place(o, loc, aim); return o


def place(o, loc, aim, roll=(0, 0, 1)):
    from mathutils import Vector
    d = (Vector(aim) - Vector(loc)); q = d.to_track_quat("-Z", "Y"); o.rotation_mode = "QUATERNION"; o.rotation_quaternion = q; o.location = loc


def liquid(m, r=900): return obj("liq", [(-r, -r, 0), (r, -r, 0), (r, r, 0), (-r, r, 0)], [(0, 1, 2, 3)], m, smooth=False)


def only(o, objs):
    """この光は objs だけを照らす（水面に光の形が映り込むのを防ぐ）"""
    c = bpy.data.collections.new(o.name); [c.objects.link(q) for q in objs]; o.light_linking.receiver_collection = c; o.light_linking.blocker_collection = c


def far(o, c, ang, el, R=130, aim=(0, 0, 11)):
    """カメラの反対側に光を置く。屋根のような上向きの金属は、そこにある光を映す（ang=横のずれ、el=高さ、度）"""
    a = math.atan2(-c["eye"][1], -c["eye"][0]) + math.radians(ang); e = math.radians(el); place(o, (R * math.cos(e) * math.cos(a), R * math.cos(e) * math.sin(a), R * math.sin(e)), aim)


def parts(O): return [v for k, v in O.items() if not k.startswith("_")]


def seats(m):
    s = sp.Ship().seat; a = np.array([(x, y, z) for z in (-.05, .75) for x, y in ((-.36, -.2), (.36, -.2), (.36, .2), (-.36, .2))]); V = (s[:, None] + a).reshape(-1, 3); q = np.array([(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7)]); return obj("seat", V, (np.arange(len(s))[:, None, None] * 8 + q).reshape(-1, 4), m, smooth=False)


def town(m, rmax=1500, top=1.0):
    """実在の街の建物（Overture Maps）。頂点と、建物ごとの番号を返す"""
    z = np.load(f"{HERE}/geo/takamatsu_city.npz"); T, b, cen = z["T"], z["Tb"], z["cen"]; ok = np.hypot(*T[:, 0, :2].T) < rmax; T, b = T[ok], b[ok]; V = T.reshape(-1, 3).astype(np.float32); o = obj("town", V[:3], [(0, 1, 2)], m, smooth=False)
    me = bpy.data.meshes.new("townm"); n = len(T); me.vertices.add(3 * n); me.vertices.foreach_set("co", V.ravel()); me.loops.add(3 * n); me.loops.foreach_set("vertex_index", np.arange(3 * n, dtype=np.int32)); me.polygons.add(n); me.polygons.foreach_set("loop_start", np.arange(0, 3 * n, 3, dtype=np.int32)); me.update(); me.materials.append(m); o.data = me
    return o, V, np.repeat(b, 3), cen, z


# ---------------------------------------------------------------- 場面  名前: (開始拍, 終了拍, 準備, コマごとの設定)
def rise_setup():
    """黒い水面が下がり、船首と船尾から金属の船が現れる"""
    M = dict(hull=mat("hull", (.16, .165, .18), .22, glow="z"), roof=mat("roof", glow="z", rough=.30), line=mat("line", (.42, .43, .45), .20, glow="z"), col=mat("col", (.16, .165, .18), .22, glow="z")); O = build(M); q = liquid(mat("liq", (.012, .013, .016), .06, 0.0, bump=.35))
    light("top", (0, 60, 90), (0, 0, 8), 150, 5, 90000); light("rimL", (-95, 25, 30), (0, 0, 8), 6, 60, 36000); light("rimR", (95, 25, 30), (0, 0, 8), 6, 60, 36000); k = light("key", (0, -120, -30), (0, 0, 9), 26, 90, 170000); u = light("under", (0, -160, 70), (0, 0, 9), 200, 4, 90000)
    return dict(M=M, O=O, q=q, k=k)


def rise(X, b):
    lv = 21.5 - 22.2 * (1 - (1 - min(1, b / 2.35)) ** 2.2); X["q"].location.z = lv
    for m in X["M"].values(): setv(m, "LEVEL", lv); setv(m, "GAIN", 7 * (1 - ss(b, 1.8, 2.5)), 1)
    place(X["k"], (-90 + 72 * b, -120, -30), (0, 0, 9))


def cols_setup():
    """真上から見て、上から順に輪切りにしていく。最後に4本の柱だけが立って残る"""
    c = lambda n, base=(.16, .165, .18), ro=.24: mat(n, base, ro, clip="Z"); M = dict(hull=c("hull"), roof=c("roof"), line=c("line", (.42, .43, .45), .2), col=mat("col", (.95, .27, .06), .42, .25, attr="none")); O = build(M); O["seat"] = seats(c("seat", (.5, .5, .52), .25))
    liquid(mat("liq", (.010, .011, .014), .10, 0.0, bump=.2)).location.z = -.05
    light("a", (-70, 60, 40), (0, 0, 6), 8, 120, 60000); light("b", (80, -50, 34), (0, 0, 6), 8, 120, 36000); light("c", (0, 0, 160), (0, 0, 6), 90, 90, 60000); k = light("key", (0, 0, 120), (0, 0, 6), 7, 150, 26000); return dict(M=M, O=O, k=k)


def cols(X, b):
    lv = 21.5 - 22.5 * (.6 * min(1, max(0, b / 2.45)) + .4 * eio(b / 2.45))
    for n, m in X["M"].items():
        if n != "col": setv(m, "LEVEL", lv); setv(m, "BAND", .9, 2); setv(m, "GAIN", 5, 1)
    setv(X["O"]["seat"].data.materials[0], "LEVEL", lv); setv(X["O"]["seat"].data.materials[0], "GAIN", 3, 1); place(X["k"], (-60 + 45 * b, 0, 120), (0, 0, 6)); P = X["M"]["col"].node_tree.nodes["Principled BSDF"].inputs; P["Emission Color"].default_value = (*ORG, 1); P["Emission Strength"].default_value = .10 * ss(b, 1.0, 2.0)


def slice_setup():
    """端から金属が消えていき、梁の中の鋼棒だけが光って残る（鋼棒の位置は模式）"""
    c = lambda n, base=(.16, .165, .18), ro=.24: mat(n, base, ro, clip="X"); M = dict(hull=c("hull"), roof=c("roof"), line=c("line", (.42, .43, .45), .2), col=mat("col", (.30, .30, .32), .24), rod=emit("rod", ORG, 7)); O = build(M); O["seat"] = seats(c("seat", (.5, .5, .52), .25)); q = liquid(mat("liq", (.010, .011, .014), .07, 0.0, bump=.3)); q.location.z = -.05
    light("top", (0, 0, 75), (0, 0, 8), 110, 8, 50000); light("side", (60, -110, 25), (5, 0, 8), 6, 60, 60000); light("back", (-80, 70, 40), (0, 0, 8), 90, 6, 60000); k = light("key", (110, 0, 40), (10, 0, 8), 50, 5, 30000); return dict(M=M, O=O)


def slice_(X, b):
    lv = 38.5 - 46 * eio((b - .15) / 3.6)
    for n, m in X["M"].items():
        if n in ("hull", "roof", "line"): setv(m, "LEVEL", lv); setv(m, "BAND", .7, 2); setv(m, "GAIN", 9, 1)
    m = X["O"]["seat"].data.materials[0]; setv(m, "LEVEL", lv); setv(m, "GAIN", 4, 1); X["M"]["rod"].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 5 + 4 * math.exp(-(b % 1) * 3)


def black(roofglow=None):
    M = dict(hull=mat("hull", (.16, .165, .18), .22), roof=mat("roof", (.20, .205, .22), .26, attr=roofglow), line=mat("line", (.42, .43, .45), .2), col=mat("col", (.18, .185, .2), .24)); O = build(M); T = town(mat("town", (.045, .048, .056), .36, .9)); H = light("hero", (0, 0, 80), (0, 0, 0), 26, 70, 1); H["ship"] = 1; liquid(mat("liq", (.012, .013, .016), .16, 0.0, bump=.25)).location.z = -.05; return M, O, H


def sweep_setup():
    """黒い金属の街を、光の帯が1本渡る。通り過ぎると灯が落ちる"""
    M, O, h = black(); k = light("bar", (0, 0, 80), (0, 0, 0), 5, 700, 700000); d = light("dim", (0, 0, 300), (0, 0, 0), 400, 400, 60000); return dict(M=M, O=O, k=k, d=d, h=h)


def sweep(X, b, a0=-150, a1=190, n=2.6):
    x = a0 + (a1 - a0) * min(1.2, b / n); place(X["k"], (x, 0, 62), (x * .55, 0, 0)); X["k"].data.energy = 900000 * (1 - ss(b, n - .5, n + .1)) + 1; X["d"].data.energy = 60000 * (1 - .75 * ss(b, n - .7, n)); far(X["h"], X["c"], 75 - 150 * min(1.2, b / n), 30); X["h"].data.energy = 120000 * (1 - ss(b, n - .4, n + .2)) + 1


def tile_setup():
    """屋根の板が波のように起き上がり、また納まる"""
    M, O, h = black("front"); me = O["tiles"].data; me.attributes.new("front", "FLOAT", "POINT"); V, own = O["_tiles"]; n = own.max() + 1; cen = np.stack([np.bincount(own, V[:, i]) / np.bincount(own) for i in range(3)], 1); light("bar", (-60, 0, 90), (0, 0, 8), 30, 200, 160000); light("low", (90, 120, 20), (0, 0, 12), 60, 8, 90000); light("dim", (0, 0, 300), (0, 0, 0), 400, 400, 60000)
    return dict(M=M, O=O, h=h, V=V, own=own, cen=cen, j=np.random.default_rng(5).random(n))


def tile(X, b):
    far(X["h"], X["c"], 8, 34); X["h"].data.size = 60; X["h"].data.energy = 26000
    V, own, c, j = X["V"], X["own"], X["cen"], X["j"]; d = (c[:, 0] + 36) / 72 * 1.45 + .12 * j; a = np.clip((b - d) / 1.0, 0, 1); e = np.sin(math.pi * a ** .7) ** 1.3; th = (e * 1.15)[own]; L = V - c[own]; P = V.copy()
    P[:, 0] = c[own, 0] + L[:, 0] * np.cos(th) + L[:, 2] * np.sin(th); P[:, 2] = c[own, 2] - L[:, 0] * np.sin(th) + L[:, 2] * np.cos(th) + (e * (1.6 + 1.2 * j))[own]
    me = X["O"]["tiles"].data; me.vertices.foreach_set("co", P.astype(np.float32).ravel()); me.attributes["front"].data.foreach_set("value", (1.9 * np.exp(-((a - .16) / .13) ** 2) * (a > 0))[own].astype(np.float32)); me.update()


def duel_setup():
    """左右から同じ強さの光が当たる。青=香川県、砂色=再生委員会（本編の色分けと同じ）"""
    M = dict(hull=mat("hull", (.22, .225, .24), .24), roof=mat("roof", (.26, .265, .28), .28), line=mat("line", (.5, .5, .52), .2), col=mat("col", (.26, .265, .28), .24)); O = build(M); q = liquid(mat("liq", (.012, .013, .016), .07, 0.0, bump=.35)); q.location.z = -.05; X = dict(M=M, O=O)
    for s, c, n in ((-1, ICE, "L"), (1, SAND, "R")): X[n] = [light(n + "a", (s * 105, -30, 40), (s * 8, 0, 9), 8, 90, 1, c), light(n + "b", (s * 62, -120, -26), (s * 20, 0, 9), 50, 60, 1, c), light(n + "c", (s * 95, 100, 60), (s * 16, 0, 12), 60, 60, 1, c)]
    light("top", (0, 160, 26), (0, 0, 12), 170, 2, 5000); return X


def duel(X, b):
    for n, t in (("L", 1.2), ("R", 3.2)):
        k = (.06 + .94 * ss(b, t, t + .5)) * (1.3 if n == "L" else 1.0)      # 青は暗く見える色なので、左右が同じ明るさに見えるよう揃える
        for o, e in zip(X[n], (200000, 260000, 230000)): o.data.energy = e * k


def city_setup():
    """平らな街から、体育館と裁判所を結ぶ道に沿って建物がせり上がる"""
    m = mat("town", (.20, .205, .22), .30, .95, attr="front"); o, V, b, cen, z = town(m, 5200); o.data.attributes.new("front", "FLOAT", "POINT"); liquid(mat("liq", (.014, .015, .02), .20, 0.0), 9000).location.z = -.2; g = z["court"].astype(float); L = np.hypot(*g); e = g / L; s = cen[:, :2] @ e; off = np.hypot(cen[:, 0] * e[1] - cen[:, 1] * e[0], np.maximum(-s, 0) + np.maximum(s - L, 0))
    light("bar", (-5200, 300, 4200), (-900, 0, 0), 2600, 5200, 9e7); light("rim", (-800, 4200, 1500), (-700, 0, 0), 4200, 300, 9e7); light("rim2", (-800, -4200, 1500), (-700, 0, 0), 4200, 300, 5e7); return dict(o=o, V=V, b=b, d=np.clip(s, 0, L) / L * 1.6 + off / 1150, h=cen[:, 2] if cen.shape[1] > 2 else None)


def city(X, b):
    a = b - .1 - X["d"]; k = np.clip(a / .9, 0, 1); g = (1 - (1 - k) ** 3) * (1 + 2.2 * np.sin(math.pi * k) * (1 - k) ** .5); P = X["V"].copy(); P[:, 2] *= (.02 + .98 * g[X["b"]]) * 1.25; me = X["o"].data; me.vertices.foreach_set("co", P.astype(np.float32).ravel()); me.attributes["front"].data.foreach_set("value", (1.9 * np.exp(-((a - .12) / .11) ** 2) * (a > 0))[X["b"]].astype(np.float32)); me.update()


def last_setup():
    X = sweep_setup(); light("rim", (120, 140, 40), (0, 0, 10), 160, 8, 160000); return X


SHOTS = {"rise": (16, 19, rise_setup, rise), "cols": (24, 27.4, cols_setup, cols), "sweep": (31, 34, sweep_setup, sweep), "tile": (37, 40, tile_setup, tile), "duel": (48, 54.5, duel_setup, duel), "slice": (60, 64.6, slice_setup, slice_), "city": (75.6, 80, city_setup, city), "last": (84, 88, last_setup, lambda X, b: sweep(X, b, -120, 150, 3.4))}


def main():
    a = sys.argv[1:]; opt = lambda k, d: type(d)(a[a.index(k) + 1]) if k in a else d; C = json.load(open(a[0])); out = a[1]; nm, _, rg = a[2].partition(":"); b0, b1, setup, step = SHOTS[nm]
    bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; s.render.engine = "CYCLES"; s.cycles.device = "CPU"; s.cycles.samples = opt("--spp", 32); s.cycles.use_adaptive_sampling = True; s.cycles.adaptive_threshold = .06; s.cycles.use_denoising = True; s.cycles.denoiser = "OPENIMAGEDENOISE"
    s.cycles.max_bounces = 4; s.cycles.glossy_bounces = 3; s.cycles.diffuse_bounces = 1; s.cycles.transparent_max_bounces = 12; s.cycles.caustics_reflective = False; s.cycles.sample_clamp_indirect = 4; s.render.use_persistent_data = True; s.render.threads_mode = "AUTO"
    k = opt("--size", 1.0); s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = W, H, int(round(k * 100)); s.render.image_settings.file_format = "PNG"; s.view_settings.view_transform = "AgX"; s.view_settings.look = "AgX - Medium High Contrast"
    w = bpy.data.worlds.new("w"); s.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (.010, .013, .020, 1); w.node_tree.nodes["Background"].inputs[1].default_value = .25
    cd = bpy.data.cameras.new("c"); cam = bpy.data.objects.new("c", cd); s.collection.objects.link(cam); s.camera = cam; cd.sensor_fit = "HORIZONTAL"; cd.sensor_width = 36; cd.clip_end = 30000; cd.clip_start = 1
    X = setup(); q = [o for o in s.objects if o.type in ("MESH", "CURVE") and not o.name.startswith("liq")]; [only(o, [x for x in q if not ("ship" in o and x.name == "town")]) for o in s.objects if o.type == "LIGHT"]; os.makedirs(f"{out}/{nm}", exist_ok=True); f0, f1 = math.ceil(b0 * BEAT * FPS), math.ceil(b1 * BEAT * FPS); fr = range(f0, f1, opt("--step", 1))
    if rg: p, _, q = rg.partition("-"); fr = range(int(p), int(q or p) + 1, opt("--step", 1))
    for i in fr:
        p = f"{out}/{nm}/{i:05d}.png"
        if os.path.exists(p) and "--keep" in a: continue
        T = time.time(); c = C[i]; r, v, f = c["M"]; cam.matrix_world = Matrix(((r[0], v[0], -f[0], c["eye"][0]), (r[1], v[1], -f[1], c["eye"][1]), (r[2], v[2], -f[2], c["eye"][2]), (0, 0, 0, 1)))
        cd.lens = c["foc"] / W * 36; cd.shift_y = (c["cy"] - H / 2) / W; X["c"] = c; step(X, i / FPS / BEAT - b0); s.render.filepath = p; bpy.ops.render.render(write_still=True); print("FRAME", nm, i, round(time.time() - T, 1), "s", flush=True)


if __name__ == "__main__": main()
