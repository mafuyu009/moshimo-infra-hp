"""船の体育館の簡略モデル（線と面）。単位 m、x=長手、y=幅、z=上。

平面の形は OpenStreetMap の輪郭（way 88985734）に合わせた。中央の幅 約53m、両端へ細くなる。
長さ72.8m・高さ19.9m（福井大学 石川研究室）、梁せい8m・大柱4本（BUNGA NET）、客席1300席。
断面の曲線・柱の形・窓の位置は写真を見て近づけたもので、図面からの復元ではない。
"""
import numpy as np

F = np.float32
HULL, EDGE, ROOF, SOFFIT, COLUMN, GLASS, ROD, SUPPORT, DETAIL, FLOOR = range(10)
CX = 19.9                                                      # 柱の位置（スパン39.8mの半分）
zt = lambda s: 10.8 + 9.1 * np.abs(s) ** 2.1
zb = lambda s: 3.0 + 9.6 * np.abs(s) ** 1.9
yh = lambda s, v: 26.55 - 18.1 * np.abs(s) ** 1.97 - (1 - v) * 2.0


def hull(s, v, side):
    s, v = np.broadcast_arrays(np.asarray(s, float), np.asarray(v, float))
    return np.stack([s * (34.4 + 2.0 * v), side * yh(s, v), zb(s) + (zt(s) - zb(s)) * v], -1)


def roof(s, q):
    s, q = np.broadcast_arrays(np.asarray(s, float), np.asarray(q, float))
    return np.stack([s * 36.2, q * (yh(s, 1.0) - .3), zt(s) - .5 + 1.7 * (1 - q * q) * (1 - .69 * s * s)], -1)


def soffit(s, q):
    s, q = np.broadcast_arrays(np.asarray(s, float), np.asarray(q, float))
    return np.stack([s * 34.2, q * yh(s, 0.0), zb(s) - 1.1 * (1 - q * q)], -1)


def column(sx, sy):
    y0 = float(yh(CX / 36.4, .6))
    bot = [(-4.3, y0 - 4.5), (4.3, y0 - 4.5), (.8, y0 + 9.2), (-.8, y0 + 9.2)]
    top = [(-.7, y0 - 1.2), (.7, y0 - 1.2), (.6, y0 + .9), (-.6, y0 + .9)]
    return np.array([(sx * CX + a, sy * b, 0.0) for a, b in bot] + [(sx * CX + a, sy * b, 12.4) for a, b in top], F)


Q5 = [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7)]


def grid(fn, us, vs):
    P = fn(*np.meshgrid(us, vs, indexing="ij")).astype(F)
    a, b, c, d = P[:-1, :-1], P[1:, :-1], P[1:, 1:], P[:-1, 1:]
    return np.concatenate([np.stack([a, b, c], -2).reshape(-1, 3, 3), np.stack([a, c, d], -2).reshape(-1, 3, 3)])


def box(v):
    return np.array([[v[i], v[j], v[k]] for a, b, c, d in Q5 for i, j, k in ((a, b, c), (a, c, d))], F)


class Ship:
    def __init__(self):
        rng = np.random.default_rng(4)
        S, K, B, Wd = [], [], [], []

        def pl(p, kind, b=.6, w=1.4):
            p = np.asarray(p, F)
            S.append(np.stack([p[:-1], p[1:]], 1)); n = len(p) - 1
            K.append(np.full(n, kind, "u1")); B.append(np.full(n, b, F)); Wd.append(np.full(n, w, F))
        u = np.linspace(-1, 1, 81)
        for sd in (-1, 1):
            pl(hull(u, 0, sd), EDGE, 1.0, 2.4); pl(hull(u, 1, sd), EDGE, 1.0, 2.6)
            for v in (.22, .43, .64, .85): pl(hull(u, v, sd), HULL, .34, 1.2)
            for s in np.linspace(-1, 1, 17): pl(hull(s, np.linspace(0, 1, 6), sd), EDGE if abs(s) == 1 else HULL, 1.0 if abs(s) == 1 else .34, 2.4 if abs(s) == 1 else 1.2)
            for s in (-.43, -.26, -.088, .088, .26, .43):                # 丸窓
                c = hull(s, .42, sd); a = np.linspace(0, 2 * np.pi, 21)
                pl(np.stack([c[0] + .95 * np.cos(a), np.full(21, c[1] + sd * .06), c[2] + .95 * np.sin(a)], 1), DETAIL, .95, 1.8)
            for s in np.r_[np.linspace(-.92, -.12, 13), np.linspace(.12, .92, 13)]:
                pl(np.concatenate([hull(np.array([s - .02, s + .02]), .92, sd), hull(np.array([s + .02, s - .02, s - .02]), np.array([.89, .89, .92]), sd)]), DETAIL, .6, 1.2)
            y0 = float(yh(0, .3))                                       # 雨水の落とし口
            for x in (-.9, .9):
                pl([(x, sd * y0, 6.9), (x, sd * (y0 + 3.6), 5.0), (x, sd * (y0 + 3.6), 4.5), (x, sd * y0, 5.6)], DETAIL, .8, 1.6)
            pl([(-.9, sd * (y0 + 3.6), 5.0), (.9, sd * (y0 + 3.6), 5.0)], DETAIL, .8, 1.6)
        q = np.linspace(-1, 1, 15)
        for s in np.linspace(-1, 1, 41): pl(roof(s, q), EDGE if abs(s) == 1 else ROOF, .95 if abs(s) == 1 else .24, 2.2 if abs(s) == 1 else 1.0)
        for y in np.linspace(-1, 1, 25)[1:-1]: pl(roof(u[::2], y), ROOF, .24, 1.0)
        for i, x in enumerate(np.linspace(-.72, .72, 9)):              # 天窓
            for y in ((-.62, -.2, .2, .62) if i % 2 else (-.42, 0, .42)):
                c = roof(x, y); a = np.linspace(0, 2 * np.pi, 9)
                pl(np.stack([c[0] + .6 * np.cos(a), c[1] + .6 * np.sin(a), np.full(9, c[2] + .25)], 1), DETAIL, .7, 1.4)
        for e in (-1, 1):                                              # 船底の斜め格子と、妻側の壁
            for k in np.arange(-7, 8):
                for sg in (-1, 1):
                    s = np.linspace(.40, 1, 25); y = k * .25 + sg * (s - .4) * 1.9; m = np.abs(y) <= 1
                    if m.sum() > 2: pl(soffit(s[m] * e, y[m]), SOFFIT, .46, 1.4)
            pl(soffit(np.full(15, .995 * e), q), EDGE, .95, 2.2)
            a, b = soffit(np.full(9, .93 * e), np.linspace(-1, 1, 9)), roof(np.full(9, .93 * e), np.linspace(-1, 1, 9))
            for i in range(9): pl([a[i], b[i]], HULL, .30, 1.2)
        for sx in (-1, 1):
            for sy in (-1, 1):
                v = column(sx, sy)
                for i, j in ((0, 1), (1, 2), (2, 3), (3, 0), (4, 5), (5, 6), (6, 7), (7, 4), (0, 4), (1, 5), (2, 6), (3, 7)):
                    pl(v[i] + (v[j] - v[i]) * np.linspace(0, 1, 7)[:, None], COLUMN, 1.0, 2.4)
        gx, gy = 15.0, 15.5                                             # 1階のガラスと床
        for x in np.arange(-gx, gx + .1, 2.5):
            for y in (-gy, gy): pl([(x, y, 0), (x, y, 3.6)], GLASS, .42, 1.2)
        for y in np.arange(-gy, gy + .1, 2.58):
            for x in (-gx, gx): pl([(x, y, 0), (x, y, 4.0)], GLASS, .42, 1.2)
        for z in (0, 3.6): pl([(-gx, -gy, z), (gx, -gy, z), (gx, gy, z), (-gx, gy, z), (-gx, -gy, z)], GLASS, .5, 1.4)
        fl = [(-15, -14, 6.3), (15, -14, 6.3), (15, 14, 6.3), (-15, 14, 6.3), (-15, -14, 6.3)]
        for a, b in zip(fl[:-1], fl[1:]): pl(np.linspace(a, b, 9), FLOOR, .8, 1.8)
        pl(np.linspace((0, -14, 6.3), (0, 14, 6.3), 9), FLOOR, .8, 1.6)
        for sd in (-1, 1):                                              # 梁の中の鋼棒（位置は模式）
            for v in (.18, .34, .50, .66, .80):
                pl(hull(u, v, sd) - np.array([0, sd * .5, 0]), ROD, 1.0, 2.0)
        for e in (-1, 1):                                              # 支保工（検討中のもの。配置は模式）
            xs = np.arange(21.0, 33.1, 3.0)
            for x in xs:
                s = x / 34.2; yy = np.arange(-6, 7) * 3.0; yy = yy[np.abs(yy) < yh(s, 0) - .8]
                top = [float(soffit(s, y / yh(s, 0))[2]) - .2 for y in yy]
                for y, z in zip(yy, top): pl(np.linspace((x * e, y, 0), (x * e, y, z), 8), SUPPORT, .9, 1.5)
                for z in np.arange(2, min(top), 2.0): pl(np.linspace((x * e, yy[0], z), (x * e, yy[-1], z), 14), SUPPORT, .7, 1.2)
            for y in np.arange(-4, 5) * 3.0:
                for z in np.arange(2, 12, 2.0):
                    m = xs[(zb(xs / 34.2) - 1.3 > z) & (yh(xs / 34.2, 0) - .8 > abs(y))]
                    if len(m) > 1: pl(np.linspace((m[0] * e, y, z), (m[-1] * e, y, z), 10), SUPPORT, .7, 1.2)
        self.seg = np.concatenate(S); self.kind = np.concatenate(K); self.bri = np.concatenate(B); self.w = np.concatenate(Wd)
        # 面
        s = np.linspace(-1, 1, 49); T, C = [], []
        def add(t, c): T.append(t); C.append(np.full(len(t), c, F))
        for sd in (-1, 1): add(grid(lambda a, b: hull(a, b, sd), s, np.linspace(0, 1, 5)), 1.0)
        add(grid(roof, s, np.linspace(-1, 1, 13)), .8); add(grid(soffit, s, np.linspace(-1, 1, 9)), .5)
        for e in (-1, 1):
            add(grid(lambda y, v: soffit(np.full_like(y, .93 * e), y) + (roof(np.full_like(y, .93 * e), y) - soffit(np.full_like(y, .93 * e), y)) * v[..., None],
                     np.linspace(-1, 1, 9), np.linspace(0, 1, 3)), .4)
        for sx in (-1, 1):
            for sy in (-1, 1): add(box(column(sx, sy)), 1.1)
        add(box(np.array([(x, y, z) for z in (0, 3.6) for x, y in ((-gx, -gy), (gx, -gy), (gx, gy), (-gx, gy))], F)), .25)
        self.tri, self.tc = np.concatenate(T), np.concatenate(C)
        # 客席: 両端に 13段×50席 = 1300席
        seat = []
        for e in (-1, 1):
            for r in range(13):
                x = 17.2 + r * 1.15; hw = min(14.0, float(yh(x / 36.4, .5)) - 2.2)
                seat.append(np.stack([np.full(50, x * e), np.linspace(-hw, hw, 50), np.full(50, 6.6 + r * .62)], 1))
        self.seat = np.concatenate(seat).astype(F); self.sr = rng.normal(0, 1, (len(self.seat), 3)).astype(F); self.sh = rng.random(len(self.seat)).astype(F)
