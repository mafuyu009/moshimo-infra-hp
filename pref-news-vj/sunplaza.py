"""中野サンプラザの簡略モデル（線と面）。単位 m、x=南、y=東、z=上。原点は輪郭の中心、地面が z=0。

外形は国土交通省 PLATEAU（中野区 2025年度）の実測の形: 南北110.6m・東西48.9m・高さ93.7m、北へ約53度の斜面、南は切り立った壁、足元に小さな三角。
窓・目地・床の高さは、写真と日建設計の断面透視図（昭和48年）を見て近づけたもの。中の床とホールの位置は模式で、図面からの復元ではない。
"""
import numpy as np

F = np.float32
HULL, EDGE, ROOF, SOFFIT, COLUMN, GLASS, ROD, SUPPORT, DETAIL, FLOOR = range(10)      # 船のモデルと同じ番号。HULL=側面の横目地 ROOF=北の段と斜面 SOFFIT=足元のガラス COLUMN=南面の柱 GLASS=窓 ROD=ホール SUPPORT=中の床と壁
CX = 0.0; Y0, Y1 = 17.8, 24.4                                  # 側面の厚い壁の内側と外側
TOP, NX, SX, WX = 93.7, -55.3, 26.2, 55.2
FIN = np.array([(NX, 0), (NX, 3.7), (-53.6, 3.7), (14.1, TOP), (SX, TOP), (SX, 0)])                                # 側面の壁（南北, 高さ）
MID = np.array([(-51.5, 0), (-51.5, 4.5), (-47.8, 8.7), (-47.8, 10.6), (-26.5, 38.5), (-21, 38.5), (-21, 42.2), (-16.6, 42.2), (-16.6, 50.5), (-12.2, 50.5), (-12.2, 57.6), (-8.3, 63.3), (.7, 63.3), (.7, 67.4), (7.3, 67.4), (7.3, 84), (12.3, 90.5), (25.5, 90.5), (25.5, 0)])
WED = np.array([(25.5, 0), (25.5, 33.8), (WX, 10.0), (WX, 6.0), (42, 0)])                                        # 足元のガラスの三角
fin_x = lambda z: np.interp(z, [0, 3.7, TOP], [NX, -53.6, 14.1])
_mz = MID[1:-2, 1] + np.arange(len(MID) - 3) * 1e-6
mid_x = lambda z: np.interp(z, _mz, MID[1:-2, 0])              # 高さ z での北の端
HALL = np.array([(-41, 0), (-41, 15.0), (-28, 17.6), (12, 17.6), (12, 9.5), (-2, 5.0), (-27, 0)])                 # 大ホールの断面（模式）
OFF = [22.4, 26.4, 30.2, 34.0, 37.8, 41.6, 45.4, 49.2, 53.0]; HOT = [57.4 + 3.25 * k for k in range(10)]
LEVELS = OFF + HOT                                              # 床の高さ（模式）


def cutpoly(P, z0, z1):
    """断面の輪郭 P（南北, 高さ）を高さ z0〜z1 で切り取る"""
    for z, sg in ((z0, 1), (z1, -1)):
        out = []
        for a, b in zip(P, np.roll(P, -1, 0)):
            ia, ib = sg * (a[1] - z) >= -1e-9, sg * (b[1] - z) >= -1e-9
            if ia: out.append(a)
            if ia != ib: k = (z - a[1]) / (b[1] - a[1]); out.append(a + (b - a) * k)
        P = np.array(out)
    return P


BLOCKS = [("ホール", 0.0, 22.4), ("事務・スポーツ", 22.4, 57.4), ("ホテル", 57.4, TOP)]                                # 3つの用途のおおよその高さ（模式）


def ear(P):
    """輪郭（凹みあり）を三角に割る"""
    P = np.asarray(P, float); cr = lambda a, b, c: (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]); I = list(range(len(P))); out = []
    if sum(a[0] * b[1] - a[1] * b[0] for a, b in zip(P, np.roll(P, -1, 0))) < 0: I.reverse()
    while len(I) > 3:
        for k in range(len(I)):
            a, b, c = P[I[k - 1]], P[I[k]], P[I[(k + 1) % len(I)]]; w = cr(a, b, c)
            if w <= 1e-9 and w > -1e-9: I.pop(k); break                    # 一直線上の点は捨てる
            if w > 0 and not any(cr(a, b, P[q]) >= 0 and cr(b, c, P[q]) >= 0 and cr(c, a, P[q]) >= 0 for q in I if q not in (I[k - 1], I[k], I[(k + 1) % len(I)])): out.append((a, b, c)); I.pop(k); break
        else: break
    return np.array(out + [tuple(P[q] for q in I)])


def prism(P, y0, y1):
    """断面の輪郭を東西に押し出した立体の面"""
    t = ear(P); f = lambda q, y: np.stack([q[..., 0], np.full(q.shape[:-1], y), q[..., 1]], -1); a, b = P, np.roll(P, -1, 0)
    return np.concatenate([f(t, y0), f(t, y1), np.stack([f(a, y0), f(b, y0), f(b, y1)], 1), np.stack([f(a, y0), f(b, y1), f(a, y1)], 1)]).astype(F)


def seats():
    """大ホールの客席 2,222席（配置は模式）: 1階 31列、2階 16列"""
    out = []
    for n, x0, dx, z0, dz, w0, w1 in ((31, -25.5, .95, .5, .15, 11.0, 16.2), (16, -4.0, .98, 8.6, .52, 15.6, 16.4)):
        for r in range(n): hw = w0 + (w1 - w0) * min(1, r / (n * .6)); y = np.arange(-hw, hw + .01, .62); out.append(np.stack([x0 + r * dx + .05 * (np.abs(y) / 4) ** 2 * (1 if n == 31 else 0), y, np.full(len(y), z0 + r * dz + (.0 if n != 31 else .004 * r * r))], 1))
    s = np.concatenate(out); k = np.sort(np.random.default_rng(1).permutation(len(s))[:2222]) if len(s) >= 2222 else None; assert k is not None, len(s); return s[k].astype(F)


class Ship:
    @staticmethod
    def north():
        """北の段に並ぶ窓（位置は模式）: 南北, 東西の両端, 下端, 上端"""
        return [(float(min(mid_x(z + .9), mid_x(z + 2.5))), y + .4, y + 2.3, z + .9, z + 2.5) for z in LEVELS[1:-1] for y in np.linspace(-Y0, Y0, 14)[:-1]]

    def __init__(self):
        rng = np.random.default_rng(4); S, K, B, Wd = [], [], [], []

        def pl(p, kind, b=.6, w=1.4):
            p = np.asarray(p, F); n = len(p) - 1; S.append(np.stack([p[:-1], p[1:]], 1)); K.append(np.full(n, kind, "u1")); B.append(np.full(n, b, F)); Wd.append(np.full(n, w, F))
        ln = lambda a, b, kind, br, w, n=2: pl(np.linspace(a, b, n), kind, br, w)
        for sd in (-1, 1):
            for y in (Y0, Y1):                                          # 側面の壁の輪郭
                p = np.array([(x, sd * y, z) for x, z in np.vstack([FIN, FIN[:1]])]); br = 1.0 if y == Y1 else .8
                for a, b in zip(p[:-1], p[1:]): ln(a, b, EDGE, br, 2.5 if y == Y1 else 1.8, 25 if np.linalg.norm(b - a) > 40 else 5)
            for x, z in FIN[1:5]: ln((x, sd * Y0, z), (x, sd * Y1, z), EDGE, .9, 2.0)
            for z in np.arange(6.2, 92, 2.45): ln((fin_x(z), sd * Y1, z), (SX, sd * Y1, z), HULL, .26, 1.0, 13)           # 横目地
            for z in np.arange(8.6, 90, 4.9):                               # 斜面のふちの段
                ln((fin_x(z), sd * Y0, z), (fin_x(z), sd * Y1, z), HULL, .30, 1.0)
            for z in LEVELS[2:-1]:                                          # 側面の細い縦窓
                for x in np.arange(SX - 6, max(fin_x(z + 2), -14) + 2, -5.2): ln((x, sd * Y1, z + .7), (x, sd * Y1, z + 2.4), GLASS, .55, 1.4)
        for a, b in zip(MID[1:-1], MID[2:-1]):                             # 北の段: 角の線と、細かい縦の桟
            ln((a[0], -Y0, a[1]), (a[0], Y0, a[1]), ROOF, .62, 1.6, 9); n = 13
            for y in np.linspace(-Y0, Y0, n): ln((a[0], y, a[1]), (b[0], y, b[1]), ROOF, .24 if 0 < abs(y) < Y0 - .1 else .7, 1.0, 3)
        for x, y0, y1, z0, z1 in self.north(): ln((x - .15, y0, (z0 + z1) / 2), (x - .15, y1, (z0 + z1) / 2), GLASS, .62, 1.7)
        ln((25.5, -Y0, 90.5), (25.5, Y0, 90.5), EDGE, .9, 2.0, 9); ln((25.5, -Y0, 56.6), (25.5, Y0, 56.6), EDGE, .8, 2.0, 9)
        for z in np.arange(12.5, 38, 3.1): ln((mid_x(z), -Y0, z), (mid_x(z), Y0, z), ROOF, .26, 1.0, 9)
        # 南の壁: 上はホテルの細かい窓、下は大きなガラスと柱
        by = np.linspace(-16.6, 16.6, 13)
        for z in HOT[:-1]:
            for a, b in zip(by[:-1], by[1:]): p = [(25.6, a + .35, z + .8), (25.6, b - .35, z + .8), (25.6, b - .35, z + 2.7), (25.6, a + .35, z + 2.7), (25.6, a + .35, z + .8)]; pl(p, GLASS, .66, 1.3)
        for z in OFF[3:] + [56.6]: ln((24.2, -Y0, z), (24.2, Y0, z), GLASS, .42, 1.3, 9)
        for y in np.linspace(-16.8, 16.8, 7): ln((25.5, y, 34), (25.5, y, 56.6), COLUMN, .85, 2.0, 5)
        for y in np.linspace(-14, 14, 11): ln((24.2, y, 34), (24.2, y, 56.6), GLASS, .22, 1.0, 5)
        # 足元のガラスの三角
        q = [(25.5, 33.8), (WX, 10.0), (WX, 6.0), (42, 0)]
        for sd in (-1, 1):
            for a, b in zip(q[:-1], q[1:]): ln((a[0], sd * 16.6, a[1]), (b[0], sd * 16.6, b[1]), EDGE, .95, 2.2, 7)
        for x, z in q: ln((x, -16.6, z), (x, 16.6, z), EDGE, .95, 2.2, 7)
        for y in np.linspace(-16.6, 16.6, 15)[1:-1]: ln((25.5, y, 33.8), (WX, y, 10.0), SOFFIT, .34, 1.1, 5)
        for u in np.linspace(0, 1, 10)[1:-1]: x, z = 25.5 + (WX - 25.5) * u, 33.8 - 23.8 * u; ln((x, -16.6, z), (x, 16.6, z), SOFFIT, .34, 1.1, 5)
        # 中身（断面の場面だけに出す。模式）
        for z in LEVELS:
            x0, x1 = float(mid_x(z)) + .4, 24.8
            for y in (-Y0, 0, Y0): ln((x0, y, z), (x1, y, z), SUPPORT, .95 if y == -Y0 else .4, 1.8 if y == -Y0 else 1.1, 9)
            for x in np.linspace(x0, x1, 7): ln((x, -Y0, z), (x, Y0, z), SUPPORT, .28, 1.0, 5)
        for x in (14.0, 24.8):
            for y in (-Y0, Y0): ln((x, y, 0), (x, y, 90.4), SUPPORT, .9, 1.8, 15)
        for x, z in ((-4.0, 57.0), (-18, 38.0), (-30, 26.4)):
            for y in (-Y0, Y0): ln((x, y, 17.6), (x, y, z), SUPPORT, .6, 1.4, 7)
        for y in (-16.8, 16.8): pl([(x, y, z) for x, z in np.vstack([HALL, HALL[:1]])], ROD, 1.0, 2.4)
        for x, z in HALL: ln((x, -16.8, z), (x, 16.8, z), ROD, .8, 1.8, 7)
        self.seg = np.concatenate(S); self.kind = np.concatenate(K); self.bri = np.concatenate(B); self.w = np.concatenate(Wd)
        T, C = [], []
        def add(t, c): T.append(t); C.append(np.full(len(t), c, F))
        for sd in (-1, 1): add(prism(FIN, *sorted((sd * Y0, sd * Y1))), 1.15)
        add(prism(MID, -Y0, Y0), .7); add(prism(WED, -16.6, 16.6), .5)
        self.tri, self.tc = np.concatenate(T), np.concatenate(C)
        T, C = [], []                                                    # 断面用の面: 東の壁、床
        add(prism(FIN, Y0, Y1), .8)
        for z in LEVELS: x0 = float(mid_x(z)) + .4; add(prism(np.array([(x0, z - .35), (24.8, z - .35), (24.8, z), (x0, z)]), -Y0, Y0), .9)
        self.ctri, self.ctc = np.concatenate(T), np.concatenate(C)
        self.seat = seats(); self.sr = rng.normal(0, 1, (len(self.seat), 3)).astype(F); self.sh = rng.random(len(self.seat)).astype(F)
        # 白紙になった計画の塔（61階・約250m）。幅と位置は模式
        S, K, B, Wd = [], [], [], []; hx, hy, ox, oy, h = 27.0, 24.0, -4.0, 0.0, 250.0; c4 = [(ox - hx, oy - hy), (ox + hx, oy - hy), (ox + hx, oy + hy), (ox - hx, oy + hy)]
        for i, (a, b) in enumerate(zip(c4, c4[1:] + c4[:1])):
            ln((*a, 0), (*a, h), EDGE, 1.0, 2.2, 61); m = [(a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u) for u in np.linspace(0, 1, 8)[1:-1]]
            for x, y in m: ln((x, y, 0), (x, y, h), HULL, .20, 1.0, 41)
            for k in range(62): z = h * k / 61; ln((*a, z), (*b, z), HULL if k % 61 else EDGE, 1.0 if k % 61 == 0 else .55 if k % 10 == 0 else .26, 2.2 if k % 61 == 0 else 1.1, 4)
        self.ghost = np.concatenate(S); self.gb = np.concatenate(B); self.gw = np.concatenate(Wd)


if __name__ == "__main__": m = Ship(); print("線", len(m.seg), "面", len(m.tri), "客席", len(m.seat), "範囲", m.seg.min((0, 1)), m.seg.max((0, 1)), "塔の線", len(m.ghost))
