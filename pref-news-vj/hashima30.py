"""軍艦島 30号棟の簡略モデル（線と面）。単位 m、x=南東、y=北東（島の長手方向）、z=上。海面が z=0、建物の足元が z=Z0。

輪郭と中庭（光庭）の位置は OpenStreetMap、7階建て・高さ17.4mは長崎市などの公表値、約140戸は東京大学の公表値。
窓・廊下・部屋の割り方（1階20戸×7）と、崩れた範囲は模式。図面や測量からの復元ではない。
grp: 0=いまも立っている所 1=2020年3月に崩れた所 2=2026年9月までに崩れた所 -1/-2=それぞれ崩れたあとにだけ見える割れ口
"""
import numpy as np

F = np.float32
HULL, EDGE, ROOF, SOFFIT, COLUMN, GLASS, ROD, SUPPORT, DETAIL, FLOOR = range(10)      # HULL=階の帯 EDGE=輪郭 ROOF=屋上 COLUMN=窓のあいだの柱 GLASS=窓 ROD=鉄筋 SUPPORT=中の床と壁 DETAIL=屋上の小物
CX = 0.0; Z0, HX, HY, NF, TOP = 6.4, 11.35, 13.4, 7, 17.4; FH = TOP / NF
CT = (-3.1, 3.1, -5.25, 2.45)                                    # 中庭 x0, x1, y0, y1
IN = 5.6                                                         # 部屋の奥行き（外壁から廊下まで）
rng = np.random.default_rng(30)


def group(k, x, y, face):
    """k 階（0が1階、NF は屋上の床）の、x,y の所がいつ崩れたか。南西の面（y が小さい側）の上の階を中心にする。範囲は模式"""
    s = y < -HY + 3.4 or face == "S"; r = .9 * np.sin(1.7 * x + 2.1 * k) + .6 * np.sin(3.1 * x - k)
    if s and k >= 4 and -8.2 + .8 * r + (NF - k) * 1.1 < x < 4.4 + r - (NF - k) * 1.3: return 1
    if k == NF and -HX + 1.6 + r < x < 5.4 + r and y < -2.4 + 1.8 * np.sin(x * .8 + 1) + (4.6 if x < -5 else 0): return 2
    if k == 6 and (s and -9 < x < 6.2 + r or face == "W" and -9.5 < y < -2.5 + r): return 2
    return 0


def bays():
    """外壁の1区画ずつ: (面, 中心x, 中心y, 幅, 向き)"""
    out = []
    for i in range(7): w = 2 * HX / 7; x = -HX + w * (i + .5); out += [("S", x, -HY, w, (0, -1)), ("N", x, HY, w, (0, 1))]
    for i in range(8): w = 2 * HY / 8; y = -HY + w * (i + .5); out += [("W", -HX, y, w, (-1, 0)), ("E", HX, y, w, (1, 0))]
    return out


def court_bays():
    x0, x1, y0, y1 = CT; out = []
    for i in range(2): w = (x1 - x0) / 2; x = x0 + w * (i + .5); out += [("cS", x, y0, w, (0, 1)), ("cN", x, y1, w, (0, -1))]
    for i in range(3): w = (y1 - y0) / 3; y = y0 + w * (i + .5); out += [("cW", x0, y, w, (1, 0)), ("cE", x1, y, w, (-1, 0))]
    return out


def panel(x, y, n, w, z, h, open_=(.62, .56, .26)):
    """窓の穴があいた壁1枚 → 4つの四角（下・上・左・右）と窓の四隅。open_=(幅の割合, 高さの割合, 下端の割合)"""
    t = np.array([-n[1], n[0]], float); q = lambda u, v: (x + t[0] * u * w, y + t[1] * u * w, z + v * h); a, b, c = open_[0] / 2, open_[2], open_[2] + open_[1]
    return [[q(-.5, 0), q(.5, 0), q(.5, b), q(-.5, b)], [q(-.5, c), q(.5, c), q(.5, 1), q(-.5, 1)], [q(-.5, b), q(-a, b), q(-a, c), q(-.5, c)], [q(a, b), q(.5, b), q(.5, c), q(a, c)]], [q(-a, b), q(a, b), q(a, c), q(-a, c)]


def slabs():
    """床の板を升目に割る（中庭は抜く）: (階, x0, x1, y0, y1)。k=0 は1階の床、NF は屋上"""
    gx = np.r_[np.linspace(-HX, CT[0], 5), np.linspace(CT[0], CT[1], 4)[1:], np.linspace(CT[1], HX, 5)[1:]]; gy = np.r_[np.linspace(-HY, CT[2], 5), np.linspace(CT[2], CT[3], 4)[1:], np.linspace(CT[3], HY, 6)[1:]]
    return [(k, a, b, c, d) for k in range(NF + 1) for a, b in zip(gx, gx[1:]) for c, d in zip(gy, gy[1:]) if not (a >= CT[0] - .01 and b <= CT[1] + .01 and c >= CT[2] - .01 and d <= CT[3] + .01)]


def rooms():
    """140戸の部屋の床（中心x, y, 半幅x, 半幅y, 階）。1階20戸: 南北に各7、東西に各3"""
    out = []
    for k in range(NF):
        for i in range(7): w = 2 * HX / 7; x = -HX + w * (i + .5); out += [(x, -HY + IN / 2, w / 2 - .22, IN / 2 - .3, k), (x, HY - IN / 2, w / 2 - .22, IN / 2 - .3, k)]
        for i in range(3): w = 2 * (HY - IN) / 3; y = -HY + IN + w * (i + .5); out += [(-HX + IN / 2, y, IN / 2 - .3, w / 2 - .22, k), (HX - IN / 2, y, IN / 2 - .3, w / 2 - .22, k)]
    return np.array(out, F)


def rebar():
    """鉄筋（位置は模式）: 外壁の柱に縦4本ずつ、階ごとに横筋"""
    out = []; e = .16
    for f, x, y, w, n in bays():
        t = np.array([-n[1], n[0]], float); c = np.array([x, y]) - t * w / 2 - np.array(n) * .30
        for a, b in ((-e, -e), (e, -e), (e, e), (-e, e)): p = c + t * a + np.array(n) * b; out.append(((*p, Z0), (*p, Z0 + TOP)))
        for k in range(NF): out += [((*(np.array([x, y]) - t * w / 2 - np.array(n) * .3), Z0 + FH * k + z), (*(np.array([x, y]) + t * w / 2 - np.array(n) * .3), Z0 + FH * k + z)) for z in (.12, .5, 2.2)]
    return np.array(out, F)


class Ship:
    def __init__(self):
        S, K, B, Wd, G = [], [], [], [], []

        def pl(p, kind, b=.6, w=1.4, g=0, close=False):
            p = np.asarray(p, F); p = np.vstack([p, p[:1]]) if close else p; n = len(p) - 1; S.append(np.stack([p[:-1], p[1:]], 1)); K.append(np.full(n, kind, "u1")); B.append(np.full(n, b, F)); Wd.append(np.full(n, w, F)); G.append(np.full(n, g, "i1"))
        T, TC, TG, self.pan, self.slab, self.win = [], [], [], [], [], []

        def quad(q, c, g): q = np.asarray(q, F); T.append(np.stack([q[[0, 1, 2]], q[[0, 2, 3]]])); TC.append(np.full(2, c, F)); TG.append(np.full(2, g, "i1"))
        for court, L in ((0, bays()), (1, court_bays())):
            for f, x, y, w, n in L:
                t = np.array([-n[1], n[0]]) * w / 2
                for k in range(NF):
                    z = Z0 + FH * k; g = group(k, x, y, f); semi = k == 0 and not court; Q, o = panel(x, y, n, w, z, FH, (.62, .30, .58) if semi else (.66, .60, .22) if not court else (.74, .62, .30))
                    for q in Q: quad(q, .95 if not court else .6, g)
                    self.pan.append((np.array(Q, F), g, court, k, (*n, 0.0))); self.win.append((np.array(o, F), g, court, k, (*n, 0.0)))
                    pl(o, GLASS, .62 if not court else .34, 1.4, g, True); m = (np.array(o[0]) + o[1]) / 2, (np.array(o[2]) + o[3]) / 2; pl(m, GLASS, .40 if not court else .2, 1.0, g)
                    pl([(x - t[0], y - t[1], z + FH), (x + t[0], y + t[1], z + FH)], HULL if k < NF - 1 else EDGE, (.42 if k < NF - 1 else 1.0) * (1 if not court else .8), 1.3 if k < NF - 1 else 2.4, g)
                    pl([(x - t[0], y - t[1], z), (x - t[0], y - t[1], z + FH)], COLUMN, .26 if not court else .18, 1.0, g)
        for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            for k in range(NF): pl([(sx * HX, sy * HY, Z0 + FH * k), (sx * HX, sy * HY, Z0 + FH * (k + 1))], EDGE, 1.0, 2.4, max(group(k, sx * HX, sy * HY, "S" if sy < 0 else "N"), 0))
        pl([(sx * HX, sy * HY, Z0) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))], EDGE, .8, 2.0, 0, True)
        cells = {}
        for k, a, b, c, d in slabs():
            g = group(k, (a + b) / 2, (c + d) / 2, "slab"); z = Z0 + FH * k; cells[k, round(a, 2), round(c, 2)] = g; quad([(a, c, z), (b, c, z), (b, d, z), (a, d, z)], 1.0 if k == NF else .8, g); self.slab.append((k, a, b, c, d, g))
            if k == NF: pl([(a, c, z), (b, c, z)], ROOF, .20, 1.0, g); pl([(a, c, z), (a, d, z)], ROOF, .20, 1.0, g)
        # 中の壁（崩れた所と、断面の場面で見える）
        for x, y, hx, hy, k in rooms():
            z = Z0 + FH * k; s = "S" if y < -HY + IN else "W" if x < -HX + IN else "x"; g = group(k, x, y, s); a = 0 if abs(y) > HY - IN else 1; q = [(x - hx, y - hy, z + .05), (x + hx, y - hy, z + .05), (x + hx, y + hy, z + .05), (x - hx, y + hy, z + .05)]; pl(q, SUPPORT, .55, 1.2, g, True)
            for e in (q[0], q[1], q[2], q[3]): pl([e, (e[0], e[1], z + FH - .1)], SUPPORT, .34, 1.0, g)
        # 割れ口: 残った所と崩れた所の境目に、ぎざぎざの線
        gx = sorted({(a, b) for _, a, b, *_ in self.slab}); gy = sorted({(c, d) for *_, c, d, _ in self.slab})
        for st in (1, 2):
            gone = lambda k, a, c: 0 < cells.get((k, round(a, 2), round(c, 2)), 0) <= st
            for k in range(1, NF + 1):
                z = Z0 + FH * k
                for i, (a, b) in enumerate(gx):
                    for j, (c, d) in enumerate(gy):
                        if not gone(k, a, c): continue
                        for (p, q), nb in ((((a, c), (a, d)), (gx[i - 1][0], c) if i else None), (((b, c), (b, d)), (gx[i + 1][0], c) if i + 1 < len(gx) else None), (((a, c), (b, c)), (a, gy[j - 1][0]) if j else None), (((a, d), (b, d)), (a, gy[j + 1][0]) if j + 1 < len(gy) else None)):
                            if nb is None or (k, round(nb[0], 2), round(nb[1], 2)) not in cells or gone(k, *nb): continue
                            u = np.linspace(0, 1, 6)[:, None]; p, q = np.array(p), np.array(q); r = p + (q - p) * u; r[1:-1] += rng.normal(0, .28, (4, 2)); pl(np.c_[r, np.full(6, z)], EDGE, .95, 1.9, -st)
                            for m in r[1:-1:2]: e = m + (np.array([(a + b) / 2, (c + d) / 2]) - m) * rng.uniform(.15, .55); pl([(*m, z - .1), (*e, z - rng.uniform(.3, 1.1))], ROD, .9, 1.3, -st)      # 飛び出した鉄筋
        # 屋上の小物
        for x, y, a, b, h in ((7.6, 9.2, 1.7, 2.2, 2.1), (-8.0, 8.6, 1.2, 1.5, 1.3)):
            for z in (TOP, TOP + h): pl([(x + i * a, y + j * b, Z0 + z) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))], DETAIL, .7, 1.4, 0, True)
            for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1)): pl([(x + i * a, y + j * b, Z0 + TOP), (x + i * a, y + j * b, Z0 + TOP + h)], DETAIL, .7, 1.4)
        r = rebar(); S.append(r); K.append(np.full(len(r), ROD, "u1")); B.append(np.full(len(r), .8, F)); Wd.append(np.full(len(r), 1.5, F)); G.append(np.zeros(len(r), "i1"))
        self.seg, self.kind, self.bri, self.w, self.grp = map(np.concatenate, (S, K, B, Wd, G)); self.tri, self.tc, self.tg = map(np.concatenate, (T, TC, TG)); self.tall = self.tri, self.tc
        self.bar = np.zeros(len(self.seg), bool); self.bar[-len(r):] = True                                  # 壁の中の鉄筋
        self.room = rooms(); self.hit = np.random.default_rng(8).random(len(self.seg)).astype(F)


if __name__ == "__main__": m = Ship(); print("線", len(m.seg), "面", len(m.tri), "部屋", len(m.room), "範囲", m.seg.min((0, 1)), m.seg.max((0, 1)), "崩れた線", {int(g): int((m.grp == g).sum()) for g in np.unique(m.grp)})
