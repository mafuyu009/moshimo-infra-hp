"""第2弾: 中野サンプラザの金属の絵。道具は metal.py と同じ（使い方も同じ）。
  python metal_nakano.py CAMS.json OUT_DIR SHOT[:a-b] [--size .67] [--spp 12] [--keep]
"""
import os
os.environ["EP"] = "nakano"
import math
import numpy as np
import metal as mt, sunplaza as sp
from metal import mat, emit, light, place, liquid, setv, ss, eio, obj, tubes, chains, far, town, ORG, ICE, SAND, BEAT

GOLD = (1.0, .60, .22); STEEL = (.16, .165, .18); MID = (0, 0, 46)


def solid(name, P, y0, y1, m, caps=True, bevel=.25):
    """断面の輪郭を東西に押し出す。caps=False なら外皮だけ"""
    n = len(P); V = [(x, y, z) for y in (y0, y1) for x, z in P]; Fc = [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)]
    if caps: Fc += [tuple(range(n))[::-1], tuple(range(n, 2 * n))]
    return obj(name, V, Fc, m, smooth=False, bevel=bevel if caps else 0)


def panes(name, Q, m):
    """窓の板。4頂点ずつ"""
    Q = np.array(Q, float); o = obj(name, Q.reshape(-1, 3), np.arange(len(Q) * 4).reshape(-1, 4), m, smooth=False); o.data.attributes.new("front", "FLOAT", "POINT"); return o


def panels(sd, m):
    """側面の壁に張る板。1枚ずつわずかに傾けて、光が渡るときに金属らしくきらめかせる"""
    r = np.random.default_rng(7 + sd); V, Fc = [], []; zs = np.arange(1.3, 93.4, 2.45)
    for i, z0 in enumerate(zs):
        z1 = min(z0 + 2.45, 93.5); e = np.arange(sp.SX - .15, -60, -5.2) - (i % 2) * 2.6; e = np.r_[sp.SX - .15, e[e < sp.SX - .5]]
        for a, b in zip(e[1:], e[:-1]):
            xl0, xl1 = max(a, float(sp.fin_x(z0)) + .35), max(a, float(sp.fin_x(z1)) + .35)
            if xl1 > b - .4: continue
            g = .06; q = np.array([(xl0 + g, z0 + g), (b - g, z0 + g), (b - g, z1 - g), (xl1 + g, z1 - g)]); c = q.mean(0); t = r.normal(0, .026, 2); y = sp.Y1 + .16 + (q - c) @ t; n = len(V); V += [(x, sd * yy, z) for (x, z), yy in zip(q, y)]; Fc.append((n, n + 1, n + 2, n + 3)[::-sd])
    return obj(f"pan{sd}", V, Fc, m, smooth=False)


def build(M, inside=False):
    O = {"panW": panels(-1, M.get("west", M["hull"])), "panE": panels(1, M["hull"])}
    for sd, k in ((-1, "west"), (1, "hull")): O[f"fin{sd}"] = solid(f"fin{sd}", sp.FIN, *sorted((sd * sp.Y0, sd * sp.Y1)), M.get(k, M["hull"]))
    O["mid"] = solid("mid", sp.MID, -sp.Y0, sp.Y0, M["roof"], not inside); O["wed"] = solid("wed", sp.WED, -16.6, 16.6, M["wed"] if "wed" in M else M["roof"], not inside, .1)
    s = sp.Ship(); mid = s.seg.mean(1); W = mid[:, 1] < -sp.Y0 + .5
    for nm, k, r in (("edge", sp.EDGE, .26), ("joint", sp.HULL, .09), ("step", sp.ROOF, .10), ("lat", sp.SOFFIT, .10), ("col", sp.COLUMN, .22), ("glass", sp.GLASS, .09)):
        for w, l in ((W, "wline"), (~W, "line")):
            q = s.seg[(s.kind == k) & w]
            if len(q): O[nm + l] = tubes(nm + l, chains(q), r, M.get(l, M["line"]))
    if inside:
        for i, z in enumerate(sp.LEVELS): x0 = float(sp.mid_x(z)) + .5; O[f"fl{i}"] = solid(f"fl{i}", np.array([(x0, z - .45), (24.6, z - .45), (24.6, z), (x0, z)]), -sp.Y0 + .1, sp.Y0 - .1, M["floor"], bevel=0)
        O["inline"] = tubes("inline", chains(s.seg[s.kind == sp.SUPPORT]), .13, M["floor"]); O["rod"] = tubes("rod", chains(s.seg[s.kind == sp.ROD]), .20, M["rod"])
        O["back"] = obj("back", [(-41, 16.9, 0), (12, 16.9, 0), (12, 16.9, 17.6), (-28, 16.9, 17.6), (-41, 16.9, 15)], [(0, 1, 2, 3, 4)], M["floor"], smooth=False); a = np.array([(x, y, z) for z in (.0, .8) for x, y in ((-.30, -.22), (.30, -.22), (.30, .22), (-.30, .22))]); V = (s.seat[:, None] + a).reshape(-1, 3); q = np.array([(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7)]); O["seat"] = obj("seat", V, (np.arange(len(s.seat))[:, None, None] * 8 + q).reshape(-1, 4), M["seat"], smooth=False); O["seat"].data.attributes.new("front", "FLOAT", "POINT")
    return O


def windows(m):
    """側面の細い窓と、北の段の窓。それぞれの高さも返す"""
    Q = []
    for z in sp.LEVELS[2:-1]:
        for x in np.arange(sp.SX - 6, max(float(sp.fin_x(z + 2)), -14) + 2, -5.2):
            for y in (-sp.Y1 - .34, sp.Y1 + .34): Q.append([(x - .45, y, z + .6), (x + .45, y, z + .6), (x + .45, y, z + 2.5), (x - .45, y, z + 2.5)])
    for x, y0, y1, z0, z1 in sp.Ship.north(): Q.append([(x - .3, y0, z0), (x - .3, y1, z0), (x - .3, y1, z1), (x - .3, y0, z1)])
    return panes("win", Q, m), np.array(Q)[:, :, 2].mean(1)


def hero(X, n, turn=0.0, R=420):
    """向き n の面が、カメラに向かって光を映し返す所に光を置く。turn（度）だけ横にずらすと、面の上を光が渡る"""
    n = np.array(n, float); n /= np.linalg.norm(n); v = np.array(X["c"]["eye"], float) - MID; v /= np.linalg.norm(v); r = 2 * (n @ v) * n - v; r[2] = max(r[2], .02); a = math.radians(turn); r = np.array([r[0] * math.cos(a) - r[1] * math.sin(a), r[0] * math.sin(a) + r[1] * math.cos(a), r[2]]); r /= np.linalg.norm(r); place(X["h"], tuple(MID + R * r), MID)


NORTH, EAST = (-.8, 0, .6), (0, 1, 0)                             # 北の斜面と、東の壁の向き


# ---------------------------------------------------------------- 場面
def rise_setup():
    """黒い水面が下がり、三角の頂から金属の建物が現れる"""
    M = dict(hull=mat("hull", STEEL, .20, glow="z"), roof=mat("roof", glow="z", rough=.30), line=mat("line", (.42, .43, .45), .2, glow="z")); O = build(M); q = liquid(mat("liq", (.012, .013, .016), .06, 0.0, bump=.35), 1400)
    light("back", (0, 220, 150), MID, 260, 12, 900000); light("rimL", (-190, 60, 70), MID, 12, 140, 260000); light("rimR", (190, 60, 70), MID, 12, 140, 260000); return dict(M=M, O=O, q=q, k=light("key", (0, -300, 40), MID, 46, 260, 700000), u=light("under", (0, -420, 200), MID, 500, 10, 500000))


def rise(X, b):
    lv = 95 - 96.5 * (1 - (1 - min(1, b / 2.35)) ** 2.0); X["q"].location.z = lv
    for m in X["M"].values(): setv(m, "LEVEL", lv); setv(m, "GAIN", 7 * (1 - ss(b, 1.8, 2.5)), 1); setv(m, "BAND", 3.2, 2)
    place(X["k"], (-240 + 190 * b, -300, 30), (0, 0, 40))


def cols_setup():
    """手前の壁が上から消え、床と大ホール（橙）が現れる"""
    M = dict(hull=mat("hull", STEEL, .24), west=mat("west", STEEL, .20, clip="Z"), roof=mat("roof", STEEL, .30), line=mat("line", (.42, .43, .45), .2), wline=mat("wline", (.42, .43, .45), .2, clip="Z"), floor=mat("floor", (.30, .305, .32), .38), rod=emit("rod", ORG, 3.0), seat=mat("seat", (.5, .3, .2), .3, attr="front")); O = build(M, True); O["mid"].hide_render = False; liquid(mat("liq", (.010, .011, .014), .10, 0.0, bump=.2), 1400).location.z = -.05
    light("front", (-60, -260, 90), (0, 0, 40), 300, 40, 700000); light("side", (120, -200, 20), (0, 0, 30), 20, 160, 300000); light("top", (0, 0, 240), (0, 0, 0), 200, 60, 300000); light("hall", (-10, -15, 14), (-10, 5, 3), 30, 4, 9000, ORG); return dict(M=M, O=O, k=light("key", (0, -300, 40), MID, 40, 260, 500000), x=sp.Ship().seat[:, 0])


def cols(X, b):
    lv = 96 - 98 * (.35 * min(1, max(0, b / 2.2)) + .65 * eio(b / 2.2))
    for n in ("west", "wline"): setv(X["M"][n], "LEVEL", lv); setv(X["M"][n], "BAND", 1.5, 2); setv(X["M"][n], "GAIN", 7, 1)
    place(X["k"], (-200 + 120 * b, -300, 30), MID); k = (np.clip(b * BEAT / .9, 0, 1) * 1.05 > (X["x"] + 26) / 38); X["O"]["seat"].data.attributes["front"].data.foreach_set("value", np.repeat(np.where(k, 5.0, .15), 8).astype(np.float32)); X["O"]["seat"].data.update()


def slice_setup():
    """南から外側が消えていき、床と大ホールだけが残る"""
    c = lambda n, base=STEEL, ro=.20: mat(n, base, ro, clip="X"); M = dict(hull=c("hull"), roof=c("roof"), line=c("line", (.42, .43, .45), .2), floor=mat("floor", (.34, .345, .36), .36), rod=emit("rod", ORG, 4.0), seat=mat("seat", (.5, .3, .2), .3, attr="front")); O = build(M, True); O["seat"].data.attributes["front"].data.foreach_set("value", np.full(len(O["seat"].data.vertices), 2.2, np.float32)); liquid(mat("liq", (.010, .011, .014), .08, 0.0, bump=.3), 1400).location.z = -.05
    light("front", (40, -260, 110), (0, 0, 40), 300, 40, 600000); light("face", (-20, -330, 30), (-20, 0, 40), 90, 200, 500000); light("south", (240, -60, 60), MID, 20, 200, 380000); light("back", (-160, 160, 120), MID, 200, 16, 500000); light("hall", (-10, -15, 14), (-10, 5, 3), 30, 4, 9000, ORG); return dict(M=M, O=O)


def slice_(X, b):
    lv = 57 - 116 * eio((b - .1) / 3.7)
    for n in ("hull", "roof", "line"): setv(X["M"][n], "LEVEL", lv); setv(X["M"][n], "BAND", 1.6, 2); setv(X["M"][n], "GAIN", 9, 1)


def black(win=False):
    M = dict(hull=mat("hull", (.18, .185, .20), .22), roof=mat("roof", (.20, .205, .22), .28), line=mat("line", (.42, .43, .45), .2)); O = build(M); town(mat("town", (.045, .048, .056), .36, .9), 2600); H = light("hero", (0, 0, 80), (0, 0, 0), 90, 180, 1); H["ship"] = 1; liquid(mat("liq", (.012, .013, .016), .16, 0.0, bump=.25), 3000).location.z = -.05; return M, O, H


def sweep_setup():
    """黒い金属の街を、光の帯が1本渡る"""
    M, O, h = black(); return dict(M=M, O=O, k=light("bar", (0, 0, 200), (0, 0, 0), 14, 1500, 7e6), d=light("dim", (0, 0, 600), (0, 0, 0), 900, 900, 300000), h=h)


def sweep(X, b, a0=-420, a1=420, n=2.6, face=NORTH, e=1.5e6):
    x = a0 + (a1 - a0) * min(1.2, b / n); place(X["k"], (x, 0, 190), (x * .55, 0, 0)); X["k"].data.energy = 9e6 * (1 - ss(b, n - .5, n + .1)) + 1; X["d"].data.energy = 300000 * (1 - .75 * ss(b, n - .7, n)); hero(X, face, 48 - 96 * min(1.2, b / n)); X["h"].data.energy = e * (1 - ss(b, n - .4, n + .2)) + 1


def tile_setup():
    """窓の灯りが、上から下へ消えていく（閉館）"""
    M, O, h = black(); m = mat("win", (.02, .02, .02), .3, attr="front"); m.node_tree.nodes["Principled BSDF"].inputs["Emission Color"].default_value = (*GOLD, 1); w, z = windows(m); light("low", (-260, -200, 60), MID, 200, 20, 260000); light("dim", (0, 0, 600), (0, 0, 0), 900, 900, 1.6e6); light("moon", (-900, 300, 260), (0, 0, 0), 500, 60, 9e6); r = np.random.default_rng(5); return dict(M=M, O=O, h=h, w=w, z=z, j=r.random(len(z)))


def tile(X, b):
    hero(X, NORTH, 26 - 14 * b); X["h"].data.energy = 300000 * (1 - .6 * ss(b, 1.5, 2.6)); d = (92 - X["z"]) / 80 * 1.75 + .35 + .30 * X["j"]; v = 7.0 * (b < d) + 16 * np.exp(-((b - d) / .06) ** 2); me = X["w"].data; me.attributes["front"].data.foreach_set("value", np.repeat(v, 4).astype(np.float32)); me.update()


def duel_setup():
    """左右から同じ強さの光が当たる。青=中野区、砂色=改修を求める側（本編の色分けと同じ）"""
    M = dict(hull=mat("hull", (.22, .225, .24), .17), roof=mat("roof", (.26, .265, .28), .28), line=mat("line", (.5, .5, .52), .2)); O = build(M); liquid(mat("liq", (.012, .013, .016), .07, 0.0, bump=.35), 1400).location.z = -.05; X = dict(M=M, O=O)
    for s, c, n in ((-1, ICE, "L"), (1, SAND, "R")): X[n] = [light(n + "a", (s * 300, -40, 120), (s * 40, 0, 46), 16, 220, 1, c), light(n + "b", (s * 54, -330, 30), (s * 54, 0, 40), 74, 240, 1, c), light(n + "c", (s * 230, 240, 150), (s * 30, 0, 50), 150, 150, 1, c)]
    light("top", (0, 360, 70), MID, 400, 5, 40000); return X


def duel(X, b):
    for n, t in (("L", 1.2), ("R", 3.2)):
        k = (.06 + .94 * ss(b, t, t + .5)) * (1.3 if n == "L" else 1.0)      # 青は暗く見える色なので、左右が同じ明るさに見えるよう揃える
        for o, e in zip(X[n], (4e5, 6e5, 1.0e6)): o.data.energy = e * k


mt.SHOTS = {"rise": (16, 19, rise_setup, rise), "cols": (24, 27.4, cols_setup, cols), "sweep": (31, 34, sweep_setup, sweep), "tile": (37, 40, tile_setup, tile), "duel": (48, 54.5, duel_setup, duel), "slice": (60, 64.6, slice_setup, slice_), "last": (84, 88, sweep_setup, lambda X, b: sweep(X, b, -380, 480, 3.4, EAST, 1.5e6))}
if __name__ == "__main__": mt.main()
