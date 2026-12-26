"""形: 船の体育館(公表寸法をもとにした簡略モデル) と、周りの架空の街、海。単位は m。

寸法の根拠: 屋根の上部長さ72.8m・高さ19.9m・スパン39.8m(福井大学 石川研究室)、
梁せい8m・跳ね出し最大約23m・大柱4本・HP曲面 約66x45m(小西泰孝氏の解説, BUNGA NET)、
客席1300席。曲線の形・窓の位置は写真を見て近づけたもので、図面からの復元ではない。
"""
import numpy as np

F = np.float32
CREAM = np.array([1.00, 0.72, 0.38], F)
CREAM_HI = np.array([1.00, 0.84, 0.60], F)
COOL = np.array([0.62, 0.78, 1.00], F)
RED = np.array([1.00, 0.20, 0.16], F)
CYAN = np.array([0.35, 0.85, 1.00], F)

HULL, EDGE, ROOF, SOFFIT, COLUMN, GLASS, SEAT, FLOOR, ROD, SUPPORT, ENV, DUST = range(12)


def zt(s):
    return 10.8 + 9.1 * np.abs(s) ** 2.1


def zb(s):
    return 3.0 + 9.6 * np.abs(s) ** 1.9


def yh(s, v):
    return (22.2 - 2.6 * s * s) - (1 - v) * 1.6


def hull(s, v, side):
    x = s * (34.4 + 2.0 * v)
    return np.stack([x, side * yh(s, v), zb(s) + (zt(s) - zb(s)) * v], -1)


def roof(s, q):
    return np.stack([s * 36.2, q * (yh(s, 1.0) - 0.25), zt(s) - 0.5 + 1.6 * (1 - q * q) * (1 - .69 * s * s)], -1)


def soffit(s, q):
    return np.stack([s * 34.2, q * yh(s, 0.0), zb(s) - 0.9 * (1 - q * q)], -1)


COL_X, COL_TOP = 18.0, 12.4


def column_verts(sx, sy):
    y0 = float(yh(0.5, 0.6))
    top = [(-0.7, y0 - 1.0), (0.7, y0 - 1.0), (0.7, y0 + 1.1), (-0.7, y0 + 1.1)]
    bot = [(-4.4, y0 - 5.0), (4.4, y0 - 5.0), (3.4, y0 + 7.6), (-3.4, y0 + 7.6)]
    v = [(sx * COL_X + a, sy * b, 0.0) for a, b in bot] + [(sx * COL_X + a, sy * b, COL_TOP) for a, b in top]
    return np.array(v, F)


def quad_grid(fn, us, vs):
    """fn(u,v)->xyz の格子を三角形に割る"""
    U, V = np.meshgrid(us, vs, indexing="ij")
    P = fn(U, V).astype(F)
    a, b, c, d = P[:-1, :-1], P[1:, :-1], P[1:, 1:], P[:-1, 1:]
    return np.concatenate([np.stack([a, b, c], -2).reshape(-1, 3, 3), np.stack([a, c, d], -2).reshape(-1, 3, 3)])


def ship_mesh():
    s = np.linspace(-1, 1, 49)
    tris, base = [], []

    def add(t, c):
        tris.append(t); base.append(np.tile(np.array(c, F), (len(t), 1)))
    for side in (-1, 1):
        add(quad_grid(lambda u, v: hull(u, v, side), s, np.linspace(0, 1, 5)), (.30, .20, .105))
    add(quad_grid(roof, s, np.linspace(-1, 1, 13)), (.13, .15, .19))
    add(quad_grid(soffit, s, np.linspace(-1, 1, 9)), (.10, .065, .035))
    for e in (-1, 1):
        def wall(q, v, e=e):
            a, b = soffit(np.full_like(q, .93 * e), q), roof(np.full_like(q, .93 * e), q)
            return a + (b - a) * v[..., None]
        add(quad_grid(wall, np.linspace(-1, 1, 9), np.linspace(0, 1, 3)), (.12, .08, .045))
    q8 = [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7)]
    for sx in (-1, 1):
        for sy in (-1, 1):
            v = column_verts(sx, sy)
            add(np.array([[v[i], v[j], v[k]] for a, b, c, d in q8 for i, j, k in ((a, b, c), (a, c, d))], F), (.26, .18, .10))
    gx, gy = 15.5, 15.0
    c = np.array([(x, y, z) for z in (0, 3.6) for x, y in ((-gx, -gy), (gx, -gy), (gx, gy), (-gx, gy))], F)
    add(np.array([[c[i], c[j], c[k]] for a, b, cc, d in q8 for i, j, k in ((a, b, cc), (a, cc, d))], F), (.03, .035, .045))
    return np.concatenate(tris), np.concatenate(base)


class Ship:
    def __init__(self, rng, k=1.0):
        P, N, C, B, K, S = [], [], [], [], [], []

        def add(p, n, col, b, kind, soft=0.0):
            m = len(p)
            P.append(np.asarray(p, F)); N.append(np.broadcast_to(np.asarray(n, F), (m, 3)).copy())
            C.append(np.tile(col, (m, 1)).astype(F)); B.append(np.full(m, b, F)); K.append(np.full(m, kind, np.uint8))
            S.append(np.full(m, soft, F))
        n_ = lambda x: int(x * k)
        ports = np.array([-.43, -.26, -.088, .088, .26, .43])
        for side in (-1, 1):
            nrm = (0, side, .12)
            s, v = rng.uniform(-1, 1, n_(52000)), rng.random(n_(52000))
            p = hull(s, v, side)
            hole = np.zeros(len(s), bool)
            for ps in ports:
                c = hull(np.array([ps]), np.array([.42]), side)[0]
                hole |= (p[:, 0] - c[0]) ** 2 + (p[:, 2] - c[2]) ** 2 < .95 ** 2
            add(p[~hole], nrm, CREAM, .34, HULL)
            for v0, w, m in ((0, 1.25, 9000), (1, 1.5, 11000), (.2, .42, 4200), (.4, .42, 4200), (.6, .42, 4200), (.8, .42, 4200)):
                s = rng.uniform(-1, 1, n_(m))
                add(hull(s, np.full_like(s, v0), side), nrm, CREAM_HI if v0 in (0, 1) else CREAM, w, EDGE)
            for s0 in np.linspace(-1, 1, 15):                          # 縦の目地と、船首・船尾の縁
                m = n_(1500 if abs(s0) == 1 else 420)
                v = rng.random(m)
                add(hull(np.full(m, s0), v, side), nrm, CREAM_HI if abs(s0) == 1 else CREAM, 1.3 if abs(s0) == 1 else .42, EDGE)
            for ps in ports:                                          # 丸窓
                c = hull(np.array([ps]), np.array([.42]), side)[0]
                a = rng.random(n_(420)) * 2 * np.pi
                add(np.stack([c[0] + .9 * np.cos(a), np.full_like(a, c[1] + side * .05), c[2] + .9 * np.sin(a)], 1), nrm, CREAM_HI, 1.2, EDGE)
            for s0 in np.r_[np.linspace(-.92, -.12, 13), np.linspace(.12, .92, 13)]:   # 上端の細長い切り欠き
                m = n_(90)
                add(hull(s0 + rng.uniform(-.018, .018, m), np.full(m, .9), side), nrm, CREAM_HI, .9, EDGE)
            m = n_(1500)                                              # 中央の雨水の落とし口
            u, w = rng.random(m), rng.integers(0, 4, m)
            y0 = float(yh(0, .3))
            add(np.stack([np.where(w % 2, .9, -.9) + 0 * u, side * (y0 + 3.4 * u), 5.6 - .6 * u + np.where(w < 2, 0, 1.3 * (1 - u))], 1), nrm, CREAM_HI, .9, EDGE)
        # 屋根: 1.2m 間隔の格子線 + 面 + 天窓
        m = n_(34000)
        s, q = rng.uniform(-1, 1, m), rng.uniform(-1, 1, m)
        half = m // 2
        s[:half] = np.round(s[:half] * 36.2 / 1.2) * 1.2 / 36.2
        q[half:] = np.round(q[half:] * 21 / 1.2) * 1.2 / 21
        s, q = np.clip(s, -1, 1), np.clip(q, -1, 1)
        add(roof(s, q), (0, 0, 1), COOL, .38, ROOF)
        for i, x in enumerate(np.linspace(-.72, .72, 9)):
            for y in ((-.62, -.2, .2, .62) if i % 2 else (-.42, 0, .42)):
                a, r = rng.random(n_(70)) * 6.283, .55 * np.sqrt(rng.random(n_(70)))
                c = roof(np.array([x]), np.array([y]))[0]
                add(np.stack([c[0] + r * np.cos(a), c[1] + r * np.sin(a), np.full_like(a, c[2] + .2)], 1), (0, 0, 1), CREAM_HI, 1.0, ROOF)
        # 船底: 斜め格子のリブ
        m = n_(160000)
        s, q = rng.uniform(.40, 1, m) * rng.choice([-1, 1], m), rng.uniform(-1, 1, m)
        p = soffit(s, q)
        rib = (np.mod(p[:, 0] * .30 + p[:, 1] * .20, 1) < .13) | (np.mod(p[:, 0] * .30 - p[:, 1] * .20, 1) < .13)
        add(p[rib], (0, 0, -1), CREAM, .55, SOFFIT)
        for e in (-1, 1):                                             # 妻側の壁の縁
            q = rng.uniform(-1, 1, n_(2600))
            add(roof(np.full_like(q, .985 * e), q), (e, 0, .3), CREAM_HI, .9, EDGE)
            add(soffit(np.full_like(q, .99 * e), q), (e, 0, -.3), CREAM_HI, .9, EDGE)
        for sx in (-1, 1):                                            # 4本の大柱
            for sy in (-1, 1):
                v = column_verts(sx, sy)
                for a, b in ((0, 1), (1, 2), (2, 3), (3, 0), (4, 5), (5, 6), (6, 7), (7, 4), (0, 4), (1, 5), (2, 6), (3, 7)):
                    m = n_(60 * np.linalg.norm(v[a] - v[b]))
                    u = rng.random((m, 1))
                    add(v[a] + (v[b] - v[a]) * u, (sx * .3, sy, .1), CREAM_HI, 1.15, COLUMN)
                for a, b, c, d in ((0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)):
                    m = n_(2300)
                    u, w = rng.random((m, 1)), rng.random((m, 1))
                    add((v[a] * (1 - u) + v[b] * u) * (1 - w) + (v[d] * (1 - u) + v[c] * u) * w, (sx * .3, sy, .1), CREAM, .45, COLUMN)
        for y in (-15.0, 15.0):                                       # 1階のガラスの桟
            for x in np.arange(-15.5, 15.6, 2.2):
                z = rng.random(n_(130)) * 3.6
                add(np.stack([np.full_like(z, x), np.full_like(z, y), z], 1), (0, np.sign(y), 0), COOL, .5, GLASS)
        for x in (-15.5, 15.5):
            for y in np.arange(-15, 15.1, 2.2):
                z = rng.random(n_(130)) * 4.0
                add(np.stack([np.full_like(z, x), np.full_like(z, y), z], 1), (np.sign(x), 0, 0), COOL, .5, GLASS)
        for e in (-1, 1):                                             # 客席 13段x50席x2 = 1300席
            r, c = np.meshgrid(np.arange(13), np.arange(50), indexing="ij")
            sx_ = np.repeat((16.2 + r.ravel() * 1.15) * e, n_(12))
            sy_ = np.repeat((c.ravel() - 24.5) * .60, n_(12))
            sz_ = np.repeat(6.6 + r.ravel() * .66, n_(12))
            j = rng.normal(0, .13, (len(sx_), 3))
            add(np.stack([sx_, sy_, sz_], 1) + j, (.2 * e, 0, 1), RED, .75, SEAT)
        m = n_(5000)
        x, y = rng.uniform(-15, 15, m), rng.uniform(-15, 15, m)
        snap = rng.random(m) < .6
        y = np.where(snap, np.round(y / 7.5) * 7.5, y)
        add(np.stack([x, y, np.full(m, 6.2)], 1), (0, 0, 1), CREAM, .35, FLOOR)
        for side in (-1, 1):                                          # 梁の中の鋼棒(PC鋼棒)。流れる光にする
            m = n_(7000)
            s = rng.uniform(-1, 1, m)
            v = rng.choice([.72, .78, .84, .90], m)
            p = hull(s, v, side); p[:, 1] += side * .12
            add(p, (0, side, 0), CYAN, 0.0, ROD)
        for e in (-1, 1):                                             # 支保工(検討中の仮の支え)
            xs, ys = np.arange(20.5, 33.6, 2.6), np.arange(-18.2, 18.3, 2.6)
            for x in xs:
                top = float(zb(np.array(x / 34.2))) - .4
                for y in ys:
                    z = rng.random(n_(95)) * top
                    add(np.stack([np.full_like(z, x * e), np.full_like(z, y), z], 1), (e, 0, 0), CYAN, 0.0, SUPPORT)
                for z in np.arange(1.8, top, 1.9):
                    y = rng.uniform(-18.2, 18.2, n_(520))
                    add(np.stack([np.full_like(y, x * e), y, np.full_like(y, z)], 1), (e, 0, 0), CYAN, 0.0, SUPPORT)
            for y in ys[::2]:
                for z in np.arange(1.8, 11, 1.9):
                    x = rng.uniform(20.5, 33.5, n_(260))
                    keep = zb(x / 34.2) - .4 > z
                    add(np.stack([x[keep] * e, np.full(keep.sum(), y), np.full(keep.sum(), z)], 1), (e, 0, 0), CYAN, 0.0, SUPPORT)
        self.pos, self.col = np.concatenate(P), np.concatenate(C)
        n = np.concatenate(N); self.nrm = n / np.linalg.norm(n, axis=1, keepdims=True)
        self.bri, self.kind = np.concatenate(B), np.concatenate(K)
        self.n = len(self.pos)
        self.tri, self.tcol = ship_mesh()


class Env:
    """架空の街(箱と切妻)。同じ粒が海面にもなる。"""
    def __init__(self, rng, k=1.0, R=300.0):
        P, B, tris, tb, tc = [], [], [], [], []
        pitch = 15.0
        g = np.arange(-int(R / pitch), int(R / pitch) + 1)
        for i in g:
            for j in g:
                if i % 5 == 0 or j % 6 == 0:                           # 道路
                    continue
                cx, cy = i * pitch + rng.uniform(-1.5, 1.5), j * pitch + rng.uniform(-1.5, 1.5)
                r = np.hypot(cx, cy)
                if r > R or (abs(cx) < 56 and abs(cy) < 44):
                    continue
                w, d = rng.uniform(8, 12.5, 2)
                mid = rng.random() < (.10 if r > 95 else .03)
                h = rng.uniform(15, 38) if mid else rng.uniform(4.5, 8)
                x0, x1, y0, y1 = cx - w / 2, cx + w / 2, cy - d / 2, cy + d / 2
                v = np.array([(x0, y0, 0), (x1, y0, 0), (x1, y1, 0), (x0, y1, 0), (x0, y0, h), (x1, y0, h), (x1, y1, h), (x0, y1, h)], F)
                ed = [(0, 4), (1, 5), (2, 6), (3, 7), (4, 5), (5, 6), (6, 7), (7, 4)]
                qs = [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7)]
                T = [[v[a], v[b], v[c]] for q in qs for a, b, c in ((q[0], q[1], q[2]), (q[0], q[2], q[3]))]
                if not mid:                                           # 切妻屋根
                    rh = h + rng.uniform(1.6, 2.6)
                    if w > d:
                        a, b = np.array((x0, cy, rh), F), np.array((x1, cy, rh), F)
                        T += [[v[4], v[5], b], [v[4], b, a], [v[7], v[6], b], [v[7], b, a], [v[4], v[7], a], [v[5], v[6], b]]
                        E2 = [(a, b), (v[4], a), (v[7], a), (v[5], b), (v[6], b)]
                    else:
                        a, b = np.array((cx, y0, rh), F), np.array((cx, y1, rh), F)
                        T += [[v[4], v[7], b], [v[4], b, a], [v[5], v[6], b], [v[5], b, a], [v[4], v[5], a], [v[7], v[6], b]]
                        E2 = [(a, b), (v[4], a), (v[5], a), (v[7], b), (v[6], b)]
                else:
                    E2 = []
                tris.append(np.array(T, F)); tb.append(np.full((len(T), 2), (cx, cy), F))
                for a, b in [(v[a], v[b]) for a, b in ed] + E2:
                    m = max(2, int(k * 3.4 * np.linalg.norm(b - a)))
                    P.append(a + (b - a) * rng.random((m, 1))); B.append(np.full(m, .62, F))
                if mid:                                               # 中層ビルは階ごとの筋
                    for z in np.arange(3.2, h, 3.2):
                        m = int(k * 26)
                        t = rng.random(m); sd = rng.integers(0, 4, m)
                        x = np.where(sd < 2, x0 + t * w, np.where(sd == 2, x0, x1)); y = np.where(sd < 2, np.where(sd == 0, y0, y1), y0 + t * d)
                        P.append(np.stack([x, y, np.full(m, z)], 1)); B.append(np.full(m, .34, F))
        m = int(26000 * k)                                            # 道路の筋
        a = rng.uniform(-R, R, m); on = rng.integers(0, 2, m)
        gx = np.round(rng.uniform(-R, R, m) / (5 * pitch)) * 5 * pitch + rng.choice([-4.5, 4.5], m)
        gy = np.round(rng.uniform(-R, R, m) / (6 * pitch)) * 6 * pitch + rng.choice([-4.5, 4.5], m)
        p = np.stack([np.where(on, gx, a), np.where(on, a, gy), np.zeros(m)], 1)
        ok = (np.hypot(p[:, 0], p[:, 1]) < R) & ~((np.abs(p[:, 0]) < 52) & (np.abs(p[:, 1]) < 40))
        P.append(p[ok]); B.append(np.full(ok.sum(), .30, F))
        self.pos = np.concatenate(P).astype(F); self.bri = np.concatenate(B)
        n = self.n = len(self.pos)
        r = 330 * np.sqrt(rng.random(n)); a = rng.random(n) * 2 * np.pi
        sx, sy = r * np.cos(a), r * np.sin(a)
        row = rng.random(n) < .78                                     # 海は等間隔の列にそろえ、波の断面を見せる
        sy = np.where(row, np.round(sy / 3.0) * 3.0 + rng.normal(0, .07, n), sy)
        self.sea = np.stack([sx, sy], 1).astype(F)
        r = np.hypot(sx, sy)
        self.d = np.hypot(self.pos[:, 0], self.pos[:, 1]).astype(F)
        self.ds = r.astype(F)
        self.tri, self.tcen = np.concatenate(tris), np.concatenate(tb)
        self.td = np.hypot(self.tcen[:, 0], self.tcen[:, 1])
