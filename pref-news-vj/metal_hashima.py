"""第3弾: 軍艦島30号棟の金属の絵。道具は metal.py と同じ（使い方も同じ）。
  python metal_hashima.py CAMS.json OUT_DIR SHOT[:a-b] [--size .67] [--spp 12] [--keep]
"""
import os
os.environ["EP"] = "hashima"
import math
import numpy as np
import bpy, bmesh
import metal as mt, hashima30 as sp, relief as rl
from metal import mat, emit, light as light_, place, liquid, setv, ss, eio, obj, tubes, chains, ORG, ICE, SAND, BEAT

GOLD = (1.0, .60, .22); STEEL = (.16, .165, .18); K = .30; B0 = sp.Z0; MID = (0, 0, 14.5)
at = lambda p: (p[0] * K, p[1] * K, p[2] * K + B0 - 5)            # 2本目（高さ92m）の光の置き方を、この建物の大きさに縮めて使う


def light(name, loc, aim, sx, sy, e, col=(1, 1, 1)): return light_(name, at(loc), aim, sx * K, sy * K, e * K * K, col)


def mesh(name, Q, m, thick=0.0, attr=False):
    """四角形のならび (n,4,3) を1つの物体にする"""
    Q = np.asarray(Q, float); o = obj(name, Q.reshape(-1, 3), np.arange(len(Q) * 4).reshape(-1, 4), m, smooth=False)
    if thick: s = o.modifiers.new("t", "SOLIDIFY"); s.thickness = thick; s.offset = -1
    if attr: o.data.attributes.new("front", "FLOAT", "POINT")
    return o


def front(o, v, n=4): o.data.attributes["front"].data.foreach_set("value", np.repeat(v, n).astype(np.float32)); o.data.update()


def tri(name, T, m):
    n = len(T); o = obj(name, T[0], [(0, 1, 2)], m, smooth=False); me = bpy.data.meshes.new(name + "m"); me.vertices.add(3 * n); me.vertices.foreach_set("co", T.astype(np.float32).ravel()); me.loops.add(3 * n); me.loops.foreach_set("vertex_index", np.arange(3 * n, dtype=np.int32)); me.polygons.add(n); me.polygons.foreach_set("loop_start", np.arange(0, 3 * n, 3, dtype=np.int32)); me.update(); me.materials.append(m); o.data = me; return o


def slabq(k, a, b, c, d): z = B0 + sp.FH * k; return [(a, c, z), (b, c, z), (b, d, z), (a, d, z)]


def cells():
    """部屋の間の壁と奥の壁"""
    Q = []
    for x, y, hx, hy, k in sp.rooms():
        z0, z1 = B0 + sp.FH * k, B0 + sp.FH * (k + 1) - .1; hx, hy = hx + .2, hy + .25
        E = [((x - hx, y - hy), (x - hx, y + hy)), ((x + hx, y + hy), (x + hx, y - hy))] if abs(y) > sp.HY - sp.IN else [((x + hx, y - hy), (x - hx, y - hy)), ((x - hx, y + hy), (x + hx, y + hy))]; back = np.sign(y) if abs(y) > sp.HY - sp.IN else np.sign(x)
        E.append(((x - hx, y - back * hy), (x + hx, y - back * hy)) if abs(y) > sp.HY - sp.IN else ((x - back * hx, y - hy), (x - back * hx, y + hy))); Q += [[(*p, z0), (*q, z0), (*q, z1), (*p, z1)] for p, q in E]
    return Q


def build(M, st=2, inner=True, gone=()):
    """st: いつの姿か（0=もと 1=2020年のあと 2=いま）。gone: 作らない組"""
    s = sp.Ship(); ok = lambda g: (g == 0 or g > st) and g not in gone; O = {}
    O["wall"] = mesh("wall", [q for Q, g, c, *_ in s.pan if ok(g) and not c for q in Q], M["hull"], .28); O["court"] = mesh("court", [q for Q, g, c, *_ in s.pan if ok(g) and c for q in Q], M.get("court", M["roof"]), .2)
    O["roof"] = mesh("roof", [slabq(*q[:5]) for q in s.slab if ok(q[5]) and q[0] == sp.NF], M["roof"], .32); O["floor"] = mesh("floor", [slabq(*q[:5]) for q in s.slab if ok(q[5]) and q[0] < sp.NF], M.get("floor", M["roof"]), .26)
    if inner: O["cell"] = mesh("cell", cells(), M.get("floor", M["roof"]), .12)
    live = np.array([ok(g) or (g < 0 and -g == st) for g in s.grp]) & ~s.bar
    for nm, k, r in (("edge", sp.EDGE, .11), ("band", sp.HULL, .045), ("win", sp.GLASS, .035), ("det", sp.DETAIL, .06)):
        q = s.seg[(s.kind == k) & live]
        if len(q): O[nm] = tubes(nm, chains(q), r, M["line"])
    q = s.seg[(s.kind == sp.ROD) & live]
    if len(q): O["rod"] = tubes("rod", chains(q), .05, M.get("rod") or emit("rod", ORG, 2.5))
    O["box"] = mesh("box", [f for x, y, a, b, h in ((7.6, 9.2, 1.6, 2.1, 2.05), (-8.0, 8.6, 1.1, 1.4, 1.25)) for z in [B0 + sp.TOP] for f in ([(x - a, y - b, z + h), (x + a, y - b, z + h), (x + a, y + b, z + h), (x - a, y + b, z + h)], *[[(x + i * a, y + j * b, z), (x + k * a, y + l * b, z), (x + k * a, y + l * b, z + h), (x + i * a, y + j * b, z + h)] for (i, j), (k, l) in (((-1, -1), (1, -1)), ((1, -1), (1, 1)), ((1, 1), (-1, 1)), ((-1, 1), (-1, -1)))])], M["roof"])
    return O


def isle(near=False, win=None, sea=.30):
    """島: 建物と護岸（公表の階数と地図の輪郭）、地形（国土地理院の標高）、海。near=True なら、30号棟の手前をふさぐ建物を除く"""
    z = {}; rl.load(z); c = z["cen"]; keep = np.ones(len(c), bool)
    if near: keep = ~((c[:, 1] < 6) & (np.hypot(c[:, 0], c[:, 1]) < 96) & (z["bk"] == 0))
    O = {"town": tri("town", z["T"][keep[z["Tb"]]], mat("town", *(((.10, .104, .115), .36, .7) if near else ((.15, .155, .17), .40, .45)))), "hill": tri("town_h", rl.R["hill"][rl.R["hill"].mean(1)[:, 1] < 9e3], mat("hill", (.050, .052, .058), .55, .7))}
    b = bmesh.new(); b.from_mesh(O["hill"].data); bmesh.ops.remove_doubles(b, verts=b.verts, dist=.01); b.to_mesh(O["hill"].data); b.free(); O["hill"].data.polygons.foreach_set("use_smooth", np.ones(len(O["hill"].data.polygons), bool)); O["hill"].data.update()
    q = liquid(mat("liq", (.012, .015, .020), .17, 0.0, bump=sea), 9000); q.location.z = 0.0; q.active_material.node_tree.nodes["Noise Texture"].inputs["Scale"].default_value = .055; q.active_material.node_tree.nodes["Bump"].inputs["Distance"].default_value = 2.2
    if win:
        P, n = z["win"].copy(), z["wn"]; k = keep[z["wb"]]; P[:, 2] += rl.R["z0"][z["wb"]]; P, n = P[k], n[k]; t = np.c_[-n[:, 1], n[:, 0], 0 * n[:, 0]]; t /= np.linalg.norm(t, axis=1, keepdims=True) + 1e-9; u = np.array([0, 0, 1.0]); C = P + n * .25
        O["win"] = mesh("winq", np.stack([C - t * .75 - u * .7, C + t * .75 - u * .7, C + t * .75 + u * .7, C - t * .75 + u * .7], 1), win, attr=True); O["_win"] = P
    return O


def glowmat(name, col, base=(.02, .02, .02)): m = mat(name, base, .3, attr="front"); m.node_tree.nodes["Principled BSDF"].inputs["Emission Color"].default_value = (*col, 1); return m


def hero(X, n, turn=0.0, R=126):
    n = np.array(n, float); n /= np.linalg.norm(n); v = np.array(X["c"]["eye"], float) - MID; v /= np.linalg.norm(v); r = 2 * (n @ v) * n - v; r[2] = max(r[2], .04); a = math.radians(turn); r = np.array([r[0] * math.cos(a) - r[1] * math.sin(a), r[0] * math.sin(a) + r[1] * math.cos(a), r[2]]); r /= np.linalg.norm(r); place(X["h"], tuple(MID + R * r), MID)


# ---------------------------------------------------------------- 場面
def rise_setup():
    """黒い水面が下がり、屋上から金属の建物が現れる"""
    M = dict(hull=mat("hull", (.20, .205, .22), .24, glow="z"), roof=mat("roof", glow="z", rough=.32), line=mat("line", (.45, .46, .48), .2, glow="z")); O = build(M, 0); q = liquid(mat("liq", (.012, .013, .016), .06, 0.0, bump=.35), 420)
    light("back", (0, 220, 150), MID, 260, 12, 900000); light("rimL", (-190, 60, 70), MID, 12, 140, 260000); light("rimR", (190, 60, 70), MID, 12, 140, 260000); light("fill", (0, -420, 60), MID, 300, 120, 160000); return dict(M=M, O=O, q=q, k=light("key", (0, -300, 40), MID, 46, 260, 900000), u=light("under", (0, -420, 200), MID, 500, 10, 500000))


def rise(X, b):
    lv = min(22.4, 26.6 - 20.3 * (1 - (1 - min(1, b / 2.35)) ** 2.0)); X["q"].location.z = lv      # 水面はカメラ（22.8m）より必ず下。上にすると、沈んでいるはずの建物が丸ごと見える
    for m in X["M"].values(): setv(m, "LEVEL", lv); setv(m, "GAIN", 7 * (1 - ss(b, 1.8, 2.5)), 1); setv(m, "BAND", 1.0, 2)
    place(X["k"], at((-240 + 190 * b, -300, 30)), MID)


def cols_setup():
    """屋上と外の壁が上から消え、140戸の部屋が1つずつ灯る"""
    c = lambda n, base=STEEL, ro=.22: mat(n, base, ro, clip="Z"); M = dict(hull=c("hull", (.20, .205, .22)), roof=c("roof", STEEL, .30), line=c("line", (.45, .46, .48), .2), floor=c("floor", (.2, .2, .21), .4)); O = build(M, 0, False); liquid(mat("liq", (.010, .011, .014), .10, 0.0, bump=.2), 420).location.z = B0 - .02
    R = sp.rooms(); Q = []
    for x, y, a, d, k in R:
        z, h = B0 + sp.FH * k + .28, sp.FH - .72; q = [(x - a, y - d), (x + a, y - d), (x + a, y + d), (x - a, y + d)]; Q.append([(*p, z + h) for p in q]); Q += [[(*q[i], z), (*q[(i + 1) % 4], z), (*q[(i + 1) % 4], z + h), (*q[i], z + h)] for i in range(4)]
    O["room"] = mesh("room", Q, glowmat("room", GOLD, (.30, .305, .32)), attr=True); light("front", (-60, -260, 90), MID, 300, 40, 700000); light("side", (120, -200, 20), MID, 20, 160, 300000); light("top", (0, 0, 240), (0, 0, 14), 200, 60, 500000)
    o = np.argsort(-R[:, 4] * 10 + np.arctan2(R[:, 1], R[:, 0])); r = np.empty(140); r[o] = np.arange(140) / 140; return dict(M=M, O=O, k=light("key", (0, -300, 40), MID, 40, 260, 500000), r=r, j=np.random.default_rng(2).random(140))


def cols(X, b):
    lv = 26.8 - 21 * (.35 * min(1, max(0, b / 1.7)) + .65 * eio(b / 1.7)); lv = 23.1 if 23.1 < lv < 24.4 else lv      # 切り口が屋上と重なるコマは、一面が白く光るので避ける
    for m in X["M"].values(): setv(m, "LEVEL", lv); setv(m, "BAND", .55, 2); setv(m, "GAIN", 7, 1)
    d = .25 + 1.55 * X["r"]; v = np.where(b > d, (.55 + .5 * X["j"]) + 5 * np.exp(-np.maximum(b - d, 0) / .10), .0); front(X["O"]["room"], (v[:, None] * np.array([.22, 1, 1, 1, 1])).ravel()); place(X["k"], at((-200 + 120 * b, -300, 30)), MID)


def far_lights():
    light_("moon", (-900, 500, 620), (0, 150, 0), 520, 260, 6e6); light_("fill", (-500, -900, 700), (0, 150, 0), 1100, 900, 1.8e7, (.75, .86, 1.0))


def sweep_setup():
    """人が暮らしていた島の灯りが、手前から奥へ消えていく（1974年の閉山）"""
    M = dict(hull=mat("hull", (.30, .305, .32), .36, .4), roof=mat("roof", (.28, .285, .30), .3), line=mat("line", (.5, .5, .52), .2)); O = build(M, 0, False); I = isle(win=glowmat("win", GOLD)); far_lights(); s = sp.Ship(); q = np.array([w[0] for w in s.win if not w[2]], float); O["lit"] = mesh("lit", q + .06 * np.array([w[4] for w in s.win if not w[2]])[:, None], glowmat("lit", GOLD), attr=True)
    r = np.random.default_rng(4); return dict(M=M, O=O, I=I, d=np.hypot(I["_win"][:, 0], I["_win"][:, 1]), j=r.random(len(I["_win"])), j2=r.random(len(q)), k=light_("bar", (0, -200, 260), (0, 0, 0), 900, 26, 1.4e7))


def sweep(X, b):
    y = -140 + 640 * min(1.1, b / 2.5); place(X["k"], (0, y, 230), (0, y * .9 + 20, 0)); X["k"].data.energy = 1.1e7 * (1 - ss(b, 2.0, 2.7)) + 1; g = lambda d, j: (lambda e: 9.0 * (b < e) + 26 * np.exp(-((b - e) / .06) ** 2))(.42 + 1.75 * d / 330 + .30 * j)
    front(X["I"]["win"], g(X["d"], X["j"]) * (X["j"] * 7 % 1 < .9)); front(X["O"]["lit"], .30 * g(np.zeros(len(X["j2"])), X["j2"]))


def dusk(X):
    X["h"] = light_("hero", (0, 0, 80), MID, 26, 60, 1); light_("moon", (-60, 90, 70), MID, 60, 20, 60000); light_("low", (-60, -100, 34), MID, 90, 40, 60000); light_("sky", (0, 60, 260), (0, 60, 0), 260, 260, 260000, (.75, .86, 1.0)); return X


def tile_setup():
    """2020年3月: 南西の面の壁と床が落ちる（落ち方は模式）"""
    M = dict(hull=mat("hull", (.27, .275, .29), .32, .5), roof=mat("roof", (.20, .205, .22), .32), line=mat("line", (.45, .46, .48), .2), floor=mat("floor", (.13, .135, .15), .45)); O = build(M, 1); I = isle(True); s = sp.Ship(); P = [np.array(Q) for Q, g, c, *_ in s.pan if g == 1] + [np.array([slabq(*q[:5])], float) for q in s.slab if q[5] == 1]
    own = np.repeat(np.arange(len(P)), [len(p) * 4 for p in P]); V = np.concatenate([p.reshape(-1, 3) for p in P]); o = mesh("drop", V.reshape(-1, 4, 3), glowmat("drop", ORG, (.24, .245, .26)), .24, True); c = np.array([p.reshape(-1, 3).mean(0) for p in P]); return dusk(dict(M=M, O=O, I=I, o=o, V=V, own=own, cen=c, r=np.random.default_rng(6).random((len(P), 4))))


def tile(X, b):
    hero(X, (0, -1, 0), 34 - 22 * b); X["h"].data.energy = 60000; V, own, c, r = X["V"], X["own"], X["cen"], X["r"]; u = b * BEAT; d = .06 + .42 * r[:, 0] + .16 * (1 - (c[:, 2] - c[:, 2].min()) / np.ptp(c[:, 2])); p = np.maximum(u - d, 0); g = 11.0; z1 = B0 + .4 + 1.6 * r[:, 1]; tf = np.sqrt(np.maximum(c[:, 2] - z1, .1) * 2 / g); q = np.minimum(p, tf); th = (r[:, 2] - .3) * 3.2 * q; ph = (r[:, 3] - .5) * 3.0 * q
    L = V - c[own]; C, S = np.cos(th)[own], np.sin(th)[own]; y, z = L[:, 1] * C - L[:, 2] * S, L[:, 1] * S + L[:, 2] * C; C, S = np.cos(ph)[own], np.sin(ph)[own]; Q = np.stack([L[:, 0] * C + z * S, y, -L[:, 0] * S + z * C], 1)
    c2 = c + np.stack([(r[:, 3] - .5) * 2.4 * q, -(1.6 + 2.6 * r[:, 1]) * q, -.5 * g * q ** 2], 1); X["o"].data.vertices.foreach_set("co", (Q + c2[own]).astype(np.float32).ravel()); front(X["o"], (1.7 * np.exp(-p / .12) * (p > 0))[own], 1)


def duel_setup():
    """左右から同じ強さの光が当たる。青=長崎市、砂色=元島民（本編の色分けと同じ）"""
    M = dict(hull=mat("hull", (.26, .265, .28), .24), roof=mat("roof", (.28, .285, .30), .3), line=mat("line", (.5, .5, .52), .2), floor=mat("floor", (.16, .165, .18), .45), rod=mat("rod", (.5, .5, .52), .3)); O = build(M); liquid(mat("liq", (.012, .013, .016), .07, 0.0, bump=.35), 420).location.z = B0 - .02; X = dict(M=M, O=O)
    for s, c, n in ((-1, ICE, "L"), (1, SAND, "R")): X[n] = [light(n + "a", (s * 300, -40, 120), (s * 12, 0, 14), 16, 220, 1, c), light_(n + "b", (s * 6.2, -90, 27), (s * 6.2, 0, 14.5), 11.5, 34, 1, c), light(n + "c", (s * 230, 240, 150), (s * 9, 0, 16), 150, 150, 1, c)]
    light("top", (0, 360, 70), MID, 400, 5, 40000); return X


def duel(X, b):
    for n, t in (("L", 1.2), ("R", 3.2)):
        k = (.06 + .94 * ss(b, t, t + .5)) * (1.3 if n == "L" else 1.0) * K * K      # 青は暗く見える色なので、左右が同じ明るさに見えるよう揃える
        for o, e in zip(X[n], (4e5, 1.1e5, 1.0e6)): o.data.energy = e * k


def slice_setup():
    """外の壁が端から消え、さびた鉄筋だけが残る（鉄筋の位置は模式）"""
    c = lambda n, base=STEEL, ro=.24: mat(n, base, ro, clip="X"); M = dict(hull=c("hull", (.20, .205, .22)), roof=mat("roof", (.17, .175, .19), .34), line=c("line", (.45, .46, .48), .2), floor=mat("floor", (.10, .104, .115), .5)); O = build(M); I = isle(True); s = sp.Ship(); q = s.seg[s.bar]; m = q.mean(1); keep = (m[:, 1] < -9) | (np.abs(m[:, 0]) > 9.5); up = np.array([sp.group(int(min(6, (z - B0) / sp.FH)), x, y, "S" if y < -12 else "x") == 0 for x, y, z in m]); q = q[keep & up]; v = np.abs(q[:, 0, 2] - q[:, 1, 2]) > 5
    r = np.random.default_rng(3); L = []
    for a, b in q[v]: t = np.linspace(0, 1, 30)[:, None]; p = a + (b - a) * t; p[1:-1, :2] += r.normal(0, .025, (28, 2)); L.append(p)
    O["bar"] = tubes("bar", L + [np.array(x) for x in q[~v]], .055, emit("bar", (1.0, .26, .05), 3.0)); return dusk(dict(M=M, O=O, I=I))


def slice_(X, b):
    hero(X, (0, -1, 0), 18 - 8 * b); X["h"].data.energy = 26000; lv = 13.4 - 27.4 * eio((b - .1) / 3.6); lv = 11.0 if 11.0 < lv < 11.8 else lv      # 横の壁と重なるコマも同じ
    for n in ("hull", "line"): setv(X["M"][n], "LEVEL", lv); setv(X["M"][n], "BAND", .5, 2); setv(X["M"][n], "GAIN", 8, 1)
    X["O"]["bar"].data.materials[0].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 2.6 + 2.2 * math.exp(-(b % 1) * 3)


def city_setup():
    """波が通ったあとの島（灯りは本編で重ねる）"""
    M = dict(hull=mat("hull", (.42, .425, .44), .36, .3), roof=mat("roof", (.40, .405, .42), .4, .4), line=mat("line", (.55, .55, .57), .2)); O = build(M); isle(); far_lights(); light_("rim", (300, 900, 260), (0, 150, 0), 900, 60, 3e6); return dict(M=M, O=O)


def last_setup():
    """いまの30号棟を、光が1本渡る"""
    M = dict(hull=mat("hull", (.27, .275, .29), .30, .5), roof=mat("roof", (.24, .245, .26), .32), line=mat("line", (.45, .46, .48), .2), floor=mat("floor", (.13, .135, .15), .45)); O = build(M); I = isle(True); return dusk(dict(M=M, O=O, I=I))


def last(X, b): hero(X, (-.5, -1, 0), 52 - 104 * min(1.1, b / 3.2)); X["h"].data.energy = 60000 * (1 - ss(b, 2.9, 3.6)) + 1


mt.SHOTS = {"rise": (16, 19, rise_setup, rise), "cols": (24, 27.8, cols_setup, cols), "sweep": (31, 34, sweep_setup, sweep), "tile": (37, 40, tile_setup, tile), "duel": (48, 54.5, duel_setup, duel), "slice": (60, 64.6, slice_setup, slice_), "city": (73.4934, 84, city_setup, lambda X, b: None), "last": (84, 88, last_setup, last)}
if __name__ == "__main__": mt.main()
