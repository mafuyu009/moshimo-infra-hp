"""第2弾: 中野サンプラザ（東京都）の場面。カメラ、主役の建物の見せ方、場面ごとの図解。共通の描画は film.py。
film.py が読み込み、bind() で描画の道具（draw_lines, text, line など）を渡す。
"""
import ctypes, math
import numpy as np
import sunplaza as sp

F = np.float32; f = {}
THRU = ("split", "method")                                       # 手前の建物を透かす場面
HW, MZ = 62, 45                                                  # 費用の場面で、手前の建物を透かす範囲（半幅, 高さの中心）
BOX = [(x, y, z) for x in (-55, 55) for y in (-24, 24) for z in (0, 34)] + [(x, y, 94) for x in (10, 26) for y in (-24, 24)]
# 点=(方位, 仰角, 距離, x, y, z, 画面の中心y, 焦点)   方位は建物の座標で 0=南 90=東 -90=西 180=北
CUTS = [
    (0, 4, (76, 84, 9800, 0, 0, 0, 1230, 1500), (60, 21, 560, 0, 0, 40, 1270, 1500)),
    (4, 8, (59.7, 20.6, 548, 0, 0, 40, 1270, 1500), (53, 13, 350, 4, 0, 44, 1275, 1500)),
    (8, 10, (0, 88, 640, 0, 0, 0, 1180, 1560), (0, 88, 560, 0, 0, 0, 1180, 1900)),
    (10, 16, (56, 8, 350, 4, 0, 44, 1262, 1500), (74, 12, 330, 0, 0, 44, 1262, 1500)),
    (16, 20, (-90, 1.5, 1000, 0, 0, 46, 1192, 6000), (-90, 1.5, 980, 0, 0, 46, 1192, 6000)),
    (20, 24, (-90, 1.5, 980, 0, 0, 46, 1192, 6000), (-90, 3.0, 960, 0, 0, 46, 1192, 6000)),
    (24, 28, (-96, 7, 900, 0, 0, 34, 1290, 5500), (-88, 12, 850, 0, 0, 30, 1310, 5900)),
    (28, 48, (204, 17, 520, 0, 0, 52, 1330, 1500), (256, 13, 470, 0, 0, 52, 1330, 1500)),
    (48, 60, (-90, 8, 900, 0, 0, 46, 1236, 3900), (-90, 12, 870, 0, 0, 46, 1236, 3750)),
    (60, 72, (-70, 7, 330, 0, 0, 44, 1190, 1950), (-88, 10, 318, 0, 0, 44, 1190, 1950)),
    (72, 76, (228, 34, 420, 0, 0, 20, 1290, 1500), (230, 21, 760, -60, -60, 0, 1330, 1500)),
    (76, 84, (230, 21, 760, -60, -60, 0, 1330, 1500), (234, 12, 860, -40, -40, 0, 1330, 1500)),
    (84, 96, (66, 13, 385, 0, 0, 46, 1180, 1500), (52, 26, 1700, 0, 0, 0, 1130, 1500)),
]
SWEEP = {72: 3, 84: 2}
GOLD = (1.0, .72, .38)                                          # 灯りの点いた窓
TINT = [("ホール", (1.0, .43, .19)), ("事務・スポーツ", (.52, .80, 1.0)), ("ホテル", (1.0, .82, .50))]


def bind(g):
    f.update(g); S = f["SC"]; B = f["BEAT"]; f["CLOSE"] = S["log"][0] + 9 * B; f["PLAN"] = S["log"][0] + 6 * B; f["VOID"] = S["log"][0] + 12 * B


def raster(img, zb, tri, col, c):
    q = f["view"](tri.reshape(-1, 3), c).reshape(-1, 3, 3); ok = (q[..., 2] > 2).all(1); p = f["ca"](f["scr"](q[ok], c).reshape(-1, 9)); f["L"].raster(len(p), f["fp"](p), f["fp"](f["ca"](col[ok])), f["W"], f["H"], f["fp"](img), f["fp"](zb))


def faces(tri, tc, base=(.030, .032, .037), amt=(.062, .062, .064)):
    n = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]); n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-9
    return np.array(base, F) + (np.abs(n @ np.array([.30, .52, .80], F)) * tc)[:, None] * np.array(amt, F)


def dots(img, zb, P, col, r, c, xray=0):
    p = f["proj"](P, c); n = len(p); f["L"].grains(n, f["fp"](f["ca"](p)), f["fp"](f["ca"](p)), f["fp"](f["ca"](np.broadcast_to(np.asarray(col, F), (n, 3)))), f["fp"](np.full(n, r, F)), f["up"](np.full(n, xray, np.uint8)), f["W"], f["H"], f["fp"](img), f["fp"](zb), ctypes.c_float(1.2))


def lit(t):
    """窓の灯り。閉館（2023年7月）のあとは消えている"""
    return 0.0 if t >= f["CLOSE"] + 2.4 * f["BEAT"] else 1.0


# ---------------------------------------------------------------- 主役の建物
def subject(img, zb, t, c, nm, lg=1.0):
    s = f["G"]["ship"]; ss, BEAT, BAR, SC = f["ss"], f["BEAT"], f["BAR"], f["SC"]; cu = f["cut_at"](t); u = t - cu[0] * BEAT; K = s.kind; mid = s.seg.mean(1); b = s.bri.copy(); far = c["dist"] > 700 and c["foc"] < 2000; w = s.w * (1.0 if far else 1.25)
    C = np.tile(np.array(f["SHIP"], F), (len(b), 1)); ORG, ICE, SAND = (np.array(f[k], F) for k in ("ORG", "ICE", "SAND")); xr = np.zeros(len(b), np.uint8); inner = np.isin(K, (sp.SUPPORT, sp.ROD)); cutaway = nm == "method" or cu[0] == 24; a = t - SC[nm][0]
    if cu[0] == 20: return blocks(img, zb, u, c)
    if far: b[np.isin(K, (sp.HULL, sp.SOFFIT, sp.GLASS))] *= .45
    if cutaway:                                                          # 西の壁を外して、床とホールを見せる
        raster(img, zb, s.ctri, faces(s.ctri, s.ctc, (.022, .024, .028), (.040, .041, .043)), c); west = (mid[:, 1] < -sp.Y0 + .5) & ~inner
        b[west] *= np.where(np.isin(K[west], (sp.EDGE,)), .55, 0); b[~west & ~inner] *= .40; m = K == sp.ROD; C[m] = ORG; b[m] *= 1.0 if cu[0] == 24 else .85
        if cu[0] == 24: b[K == sp.SUPPORT] *= .62
    else:
        raster(img, zb, s.tri, faces(s.tri, s.tc), c); b[inner] = 0
    g = K == sp.GLASS; on = lit(t) * (.9 if nm == "log" else 0)
    if on: C[g] = np.array(GOLD, F); b[g] = b[g] * (1 + .5 * on)
    elif nm in ("log", "split", "last", "hook"): b[g] *= .62
    if nm == "id":                                                       # 下から上へ走査して描き上げる
        fr = -2 + 98 * min(1.2, u / 1.5); b *= mid[:, 2] < fr; hot = np.exp(-np.maximum(fr - mid[:, 2], 0) / 2.6); C += (ORG - C) * hot[:, None]; b = b + (b > 0) * hot * .5
    if nm == "split":
        left = mid[:, 0] < 0; q = a / BEAT; C[left] = ICE; C[~left] = SAND; b[left] *= .30 + .85 * float(ss(q, 1.4, 1.8)); b[~left] *= .30 + .85 * float(ss(q, 3.4, 3.8))
    if nm == "method": m = K == sp.SUPPORT; b[m] *= .55 + .75 * np.exp(-np.mod(mid[m, 2] / 60 - a * .75, 1.0) * 3.2) * float(ss(a, .2, .7))
    if cu[0] and nm != "id": b *= f["h01"](len(b), 3) < .35 + u / .22
    k = b > .004; f["draw_lines"](img, zb, s.seg[k], C[k] * (np.minimum(b[k], 1.15) * lg)[:, None], w[k], c, xr[k], eps=.30, rel=.0010)
    if cutaway:                                                          # 客席 2,222席。1点が1席
        on = np.clip((a - 2 * BAR) / .9, 0, 1) * 1.05 if cu[0] == 24 else 1.0; m = (s.seat[:, 0] + 26) / 38 < on; dots(img, zb, s.seat[m] + np.array([0, 0, .5], F), ORG * (2.6 if cu[0] == 24 else 1.3), 2.3 if cu[0] == 24 else 1.5, c, 1)
    if nm == "log" and f["PLAN"] <= t < f["VOID"] + .06: tower(img, zb, t, c)


def tower(img, zb, t, c):
    """白紙になった計画の塔。下から立ち上がる（形は模式）"""
    s = f["G"]["ship"]; u = t - f["PLAN"]; top = 250 * f["eo"](u / 1.5) + .1; m = s.ghost.mean(1)[:, 2] < top; z = s.ghost[m].mean(1)[:, 2]; hot = np.exp(-(top - z) / 9) * (u < 1.4); ICE, ORG = np.array(f["ICE"], F), np.array(f["ORG"], F)
    col = (ICE + (ORG - ICE) * hot[:, None]) * (s.gb[m] * (.95 + hot))[:, None]; y = f["proj"](s.ghost[m].mean(1), c)[:, 1]; col *= (.16 + .84 * f["ss"](y, 780, 1000))[:, None]; f["draw_lines"](img, zb, s.ghost[m], col, s.gw[m], c, eps=.30, rel=.0010)


def ease(x): x = min(1, max(0, x)); return x * x * x * (x * (6 * x - 15) + 10)


def blocks(img, zb, u, c):
    """別々に建てるはずだった3棟が、1つの三角にまとまる"""
    B = f["BEAT"]; start = ((-58.0, 46, 22), (0.0, 40, 30), (58.0, 34, 40))                            # 別々のときの 中心x, 幅, 高さ
    ends = [np.array(q, float) for q in (np.vstack([[(sp.NX, 0), (sp.NX, 3.7), (-53.6, 3.7)], [(float(sp.fin_x(22.4)), 22.4), (sp.SX, 22.4), (sp.SX, 0)]]), [(float(sp.fin_x(22.4)), 22.4), (float(sp.fin_x(40)), 40), (float(sp.fin_x(57.4)), 57.4), (sp.SX, 57.4), (sp.SX, 40), (sp.SX, 22.4)], [(float(sp.fin_x(57.4)), 57.4), (float(sp.fin_x(75)), 75), (14.1, sp.TOP), (sp.SX, sp.TOP), (sp.SX, 75), (sp.SX, 57.4)])]
    for n, ((x, w, h), E, (nm, col)) in enumerate(zip(start, ends, TINT)):
        k = ease((u - B * (1.0 + .25 * n)) / (B * 1.5)); l, r = x - w / 2, x + w / 2; A = np.array([(l, 0), (l, h * .5), (l, h), (r, h), (r, h * .5), (r, 0)], float); P = A + (E - A) * k; P[:, 1] += math.sin(math.pi * k) * (4, 14, 24)[n]; y = sp.Y1; app = min(1, u / .18 - n * .5) if u < .5 else 1
        if app <= 0: continue
        col = np.array(col, F); tri = sp.prism(P, -y, y); raster(img, zb, tri, np.tile(col * .085 * app, (len(tri), 1)), c); f.setdefault("bl", {})[n] = P.mean(0)
        q = np.array([[(a[0], sd * y, a[1]), (b[0], sd * y, b[1])] for sd in (-1, 1) for a, b in zip(P, np.roll(P, -1, 0))] + [[(a[0], -y, a[1]), (a[0], y, a[1])] for a in P], F); f["draw_lines"](img, zb, q, np.tile(col * app, (len(q), 1)), np.full(len(q), 3.0, F), c, eps=.4, rel=.001)
        lv = np.linspace(P[:, 1].min(), P[:, 1].max(), max(3, int((P[:, 1].max() - P[:, 1].min()) / 3.6)))[1:-1]; S = []
        for z in lv:                                                     # 階の線
            xs = [a[0] + (b[0] - a[0]) * (z - a[1]) / (b[1] - a[1]) for a, b in zip(P, np.roll(P, -1, 0)) if (a[1] - z) * (b[1] - z) < 0]
            if len(xs) >= 2: S.append([(min(xs), -y, z), (max(xs), -y, z)])
        S = np.array(S, F); f["draw_lines"](img, zb, S, np.tile(col * .34 * app, (len(S), 1)), np.full(len(S), 1.2, F), c, eps=.4, rel=.001)
    if u > 2.6 * B:                                                      # まとまったあと、足元のガラスの三角が付いて完成
        s = f["G"]["ship"]; m = s.seg.mean(1)[:, 0] > 26.5; k = float(f["ss"](u, 2.6 * B, 3.3 * B)); f["draw_lines"](img, zb, s.seg[m], np.array(f["SHIP"], F) * (s.bri[m] * k)[:, None], s.w[m], c, eps=.3, rel=.001)


def floor(img, zb, c):
    S = np.array([[(x, 26, 0), (x, 26, 100)] for x in range(-80, 81, 20)] + [[(-80, 26, z), (80, 26, z)] for z in range(0, 101, 20)], F); f["draw_lines"](img, zb, S, np.tile(np.array([.13, .16, .20], F), (len(S), 1)), np.full(len(S), 1.0, F), c)


def over(img, zb, t, c):
    """金属の絵の上に、計画の塔を重ねる"""
    if not f["PLAN"] <= t < f["VOID"]: return
    if zb is None: s = f["G"]["ship"]; zb = np.full((f["H"], f["W"]), 1e9, F); raster(np.zeros_like(img), zb, s.tri, np.zeros((len(s.tri), 3), F), c)      # 建物の裏に回る線を隠す
    tower(img, zb, t, c)


# ---------------------------------------------------------------- 粒
def grains(kind, a, img, zb, c):
    """計画の塔が、上から粒になって崩れ、消える"""
    if kind != "burst": return
    if "gp" not in f:
        r = np.random.default_rng(31); s = f["G"]["ship"]; w = np.linalg.norm(s.ghost[:, 1] - s.ghost[:, 0], axis=1) * (.4 + s.gb); k = r.choice(len(s.ghost), 90000, p=w / w.sum()); f["gp"] = (s.ghost[k, 0] + (s.ghost[k, 1] - s.ghost[k, 0]) * r.random((90000, 1)).astype(F), r.random((90000, 3)).astype(F))
    T, h = f["gp"]; d = .05 + .75 * (1 - T[:, 2] / 250) + .22 * h[:, 0]
    def at(a):
        p = np.maximum(a - d, 0)[:, None]; o = np.c_[T[:, 0], T[:, 1], 0 * T[:, 0]]; o /= np.linalg.norm(o, axis=1, keepdims=True) + 1; import looks as lk
        Q = T + (o * (16 + 34 * h[:, 1:2]) + lk.flow(T * 1.6, a * 1.6) * 13) * (1 - np.exp(-1.7 * p)); Q[:, 2] = np.maximum(Q[:, 2] - 62 * p[:, 0] ** 2 * (.5 + h[:, 2]), .3); return Q.astype(F), p[:, 0]
    P, p = at(a); P1, _ = at(a + 1 / 60); al = np.exp(-p * 1.55) * (1 - f["ss"](a, 1.5, 2.2)); ICE, ORG = np.array(f["ICE"], F), np.array(f["ORG"], F); hot = np.exp(-((p - .06) / .10) ** 2)[:, None] * (p > 0)[:, None]; col = ICE * .8 + (ORG * 2.2 - ICE * .8) * hot
    q, q1 = f["proj"](P, c), f["proj"](P1, c); z = np.maximum(q[:, 2], 1); r = np.clip(.42 * c["foc"] / z, 1.0, 2.6); k = al > .012; n = int(k.sum())
    f["L"].grains(n, f["fp"](f["ca"](q[k])), f["fp"](f["ca"](q1[k])), f["fp"](f["ca"](col[k] * (al[k] * .95)[:, None])), f["fp"](f["ca"](r[k])), f["up"](np.zeros(n, np.uint8)), f["W"], f["H"], f["fp"](img), f["fp"](zb), ctypes.c_float(1.6))


# ---------------------------------------------------------------- 文字と寸法
def form(img, t, c, j, u, P):
    e = lambda dl, n=.6: f["eo"]((u - dl) / n); dim, text, line, ORG, SOFT, GREY = (f[k] for k in ("dim", "text", "line", "ORG", "SOFT", "GREY")); D = f["D"]
    if j == 0:
        a, b = P(62, -24, 0), P(62, -24, sp.TOP); line(img, P(27, -24, sp.TOP), P(27, -24, sp.TOP) + (b - P(27, -24, sp.TOP)) * e(.2, .4), 2, GREY, .8); dim(img, a, b, k=e(.05, .8), tick=18)
        q0, q1 = P(sp.NX, -24, 0) + np.array([0, 44, 0]), P(sp.WX, -24, 0) + np.array([0, 44, 0]); dim(img, q0, q1, SOFT, 2.5, e(.4), 12)
        for x in (sp.NX, sp.WX): q = P(x, -24, 0); line(img, q, q + np.array([0, 44, 0]), 2, GREY, e(.5))
        text(img, "111 m", 540, q0[1] - 12, 32, "n", SOFT, align="c", u=u - .7)
        q = P(-53.6, -24, 3.7); r = 96; v = [q[:2] + r * np.array([math.cos(math.radians(k)), -math.sin(math.radians(k))]) for k in np.linspace(0, 53 * e(.6, .5), 16)]
        for m in range(15): line(img, v[m], v[m + 1], 3, ORG)
        line(img, q, q + np.array([r + 24, 0, 0]), 2, ORG, e(.6)); text(img, "53°", q[0] + r + 16, q[1] - 34, 40, "n", ORG, u=u - .8)
    if j == 1:
        B = f["BEAT"]; done = u > 2.75 * B
        for n, (nm, col) in enumerate(TINT):
            if n not in f.get("bl", {}): continue
            m = f["bl"][n]
            if not done: q = P(m[0], -24, 0); text(img, nm, q[0], q[1] + 50, 36, "j", col, align="c", u=u - .1 - n * .1, al=1 - float(f["ss"](u, .9 * B, 1.3 * B)))
            else:
                z = (11, 40, 73)[n]; q = P(float(sp.fin_x(z)), -24, z); x1 = (150, 214, 330)[n]; k = f["eo"]((u - 2.75 * B - n * .08) / .3); line(img, q, q + (np.array([x1, q[1], 0]) - q) * k, 2.5, col); w = f["layout"](nm, "j", 34, 0)[1]; text(img, nm, max(62, x1 - w + 40), q[1] - 14, 34, "j", col, u=u - 2.8 * B - n * .08)
    if j == 2:
        q = P(-41, -17, 16.2); line(img, q, q + np.array([-34 * e(.3), 0, 0]), 2.5, ORG); text(img, "HALL", 62, q[1] + 10, 30, "s", ORG, u=u - .5)


def log(img, t, a, c, P):
    if f["PLAN"] + .5 < t < f["CLOSE"]:
        g = f["D"]["ghost"]; u = t - f["PLAN"] - .5; q = P(23, -24, 128); x = min(float(q[0]) + 24, 560); f["line"](img, q, np.array([x + 20, q[1], 0]), 2.5, f["ICE"], min(1, u * 5)); w = f["layout"](g["t"], "j", 36, 0)[1]; f["rect"](img, x + 20, q[1] - 40, x + 50 + w, q[1] + 58, f["INK"], .66 * min(1, u * 5)); f["text"](img, g["t"], x + 34, q[1], 36, "j", f["ICE"], u=u); f["text"](img, g["n"], x + 34, q[1] + 42, 30, "k", f["SOFT"], u=u - .15)


def method(img, a, c, P):
    d = f["D"]["method"]; B, BAR = f["BEAT"], f["BAR"]; text, line, eo = f["text"], f["line"], f["eo"]
    q = P(float(sp.mid_x(57.4)) + 4, -18, 57.4); u = a - B * 1.2
    if u > 0: e = np.array([410, 864]); line(img, q, q[:2] + (e - q[:2]) * eo(u / .3), 2.5, f["ICE"]); text(img, d["a"], 62, 874, 38, "j", f["ICE"], u=u - .12)
    q = P(-38, -17, 12); u = a - B * 3.4
    if u > 0: e = np.array([250, 1030]); line(img, q, q[:2] + (e - q[:2]) * eo(u / .3), 2.5, f["ORG"]); text(img, d["b"], 62, 1012, 38, "j", f["ORG"], u=u - .12)
    text(img, d["src"], 1018, 1548, 27, "k", f["GREY"], align="r", u=a - BAR * 1.6)
