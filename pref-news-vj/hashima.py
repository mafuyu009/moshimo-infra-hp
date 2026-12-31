"""第3弾: 軍艦島 30号棟（長崎県）の場面。カメラ、主役の建物の見せ方、海、場面ごとの図解。共通の描画は film.py。
film.py が読み込み、bind() で描画の道具（draw_lines, text, line など）を渡す。海面が z=0、建物の足元が z=6.4m。
"""
import ctypes, math, os
import numpy as np
from PIL import Image
import hashima30 as sp
import relief as rl

F = np.float32; f = {}
THRU = ("id", "log", "split", "method", "last")                  # 手前の建物を透かす場面
HW, MZ = 17, 15
BOX = [(x, y, z) for x in (-11.5, 11.5) for y in (-13.5, 13.5) for z in (6.4, 23.8)]
# 点=(方位, 仰角, 距離, x, y, z, 画面の中心y, 焦点)   方位は建物の座標で -90=南西 0=南東 90=北東 180=北西（外海）
CUTS = [
    (0, 4, (-90, 84, 9800, 0, 110, 0, 1230, 1500), (-103, 37, 660, 0, 130, 8, 1310, 1500)),
    (4, 8, (-103.4, 36.4, 640, 0, 126, 8, 1310, 1500), (-116, 14, 84, 0, 0, 14, 1262, 1500)),
    (8, 10, (-90, 88, 690, 0, 118, 0, 1190, 1560), (-90, 88, 640, 0, 92, 0, 1190, 1800)),
    (10, 16, (-118, 10, 86, 0, 0, 14, 1262, 1500), (-72, 13, 80, 0, 0, 14, 1262, 1500)),
    (16, 20, (-90, 1.5, 300, 0, 0, 15, 1210, 7400), (-90, 1.5, 292, 0, 0, 15, 1210, 7400)),
    (20, 24, (-62, 7, 300, 0, 0, 15.5, 1215, 6300), (-52, 9, 292, 0, 0, 15.5, 1215, 6300)),
    (24, 28, (-116, 34, 300, 0, 0, 13, 1262, 5700), (-104, 42, 290, 0, 0, 13, 1262, 5700)),
    (28, 31, (-124, 13, 82, 0, 0, 14.5, 1310, 1500), (-112, 11, 74, 0, 0, 14.5, 1310, 1500)),
    (31, 34, (-128, 24, 640, 0, 128, 6, 1335, 1500), (-120, 21, 600, 0, 124, 6, 1335, 1500)),
    (34, 37, (-92, 50, 800, 0, 124, 0, 1190, 1500), (-84, 54, 760, 0, 120, 0, 1190, 1500)),
    (37, 40, (-106, 10, 78, 0, 0, 14, 1310, 1500), (-100, 10, 74, 0, 0, 14, 1310, 1500)),
    (40, 48, (-100, 10, 74, 0, 0, 14, 1310, 1500), (-66, 27, 80, 0, 0, 14.5, 1310, 1500)),
    (48, 60, (-90, 8, 300, 0, 0, 14.5, 1240, 6200), (-90, 12, 290, 0, 0, 14.5, 1240, 6000)),
    (60, 72, (-64, 7, 74, 0, -2, 14.6, 1160, 1750), (-80, 10, 70, 0, -2, 14.6, 1160, 1750)),
    (72, 76, (-100, 60, 300, 0, 60, 0, 1290, 1500), (-116, 27, 580, 0, 132, 4, 1300, 1500)),
    (76, 84, (-116, 27, 580, 0, 132, 4, 1300, 1500), (-106, 23, 540, 0, 132, 4, 1300, 1500)),
    (84, 96, (-114, 11, 80, 0, 0, 14, 1190, 1500), (-98, 30, 1000, 0, 150, 0, 1130, 1500)),
]
SWEEP = {4: 3, 72: 3, 84: 2}
GOLD = (1.0, .72, .38)


def bind(g):
    f.update(g); S = f["SC"]; B = f["BEAT"]; L = S["log"][0]; f.update(CLOSE=L + 3 * B, FALL1=L + 9 * B, FORE=L + 12 * B, FALL2=L + 15 * B)


def raster(img, zb, tri, col, c):
    q = f["view"](tri.reshape(-1, 3), c).reshape(-1, 3, 3); ok = (q[..., 2] > 2).all(1); p = f["ca"](f["scr"](q[ok], c).reshape(-1, 9)); f["L"].raster(len(p), f["fp"](p), f["fp"](f["ca"](col[ok])), f["W"], f["H"], f["fp"](img), f["fp"](zb))


def faces(tri, tc, base=(.030, .032, .037), amt=(.062, .062, .064)):
    n = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]); n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-9
    return np.array(base, F) + (np.abs(n @ np.array([.30, .52, .80], F)) * tc)[:, None] * np.array(amt, F)


def dots(img, zb, P, col, r, c, xray=0, bias=1.2):
    if not len(P): return
    p = f["proj"](P, c); n = len(p); f["L"].grains(n, f["fp"](f["ca"](p)), f["fp"](f["ca"](p)), f["fp"](f["ca"](np.broadcast_to(np.asarray(col, F), (n, 3)))), f["fp"](f["ca"](np.broadcast_to(np.asarray(r, F), (n,)))), f["up"](np.full(n, xray, np.uint8)), f["W"], f["H"], f["fp"](img), f["fp"](zb), ctypes.c_float(bias))


def stage(t):
    """いつの姿か: 0=もとの形 1=2020年3月のあと 2=いま"""
    nm = f["scene"](t); return 0 if nm == "form" or nm == "log" and t < f["FALL1"] else 1 if nm == "log" and t < f["FALL2"] else 2


# ---------------------------------------------------------------- 海（うねりの線。形は演出）
def sea(img, zb, t, c, g, hot=None):
    if "sea" not in f:
        P = []
        for st, r0, r1 in ((11.0, 0, 760), (34.0, 760, 2600)):
            x = np.arange(-r1, r1, st * 1.25); y = np.arange(-r1, r1 + 240, st); X, Y = np.meshgrid(x, y); k = np.maximum(np.abs(X), np.abs(Y - 120)); m = (k[:, :-1] >= r0) & (k[:, :-1] < r1)
            P.append(np.stack([np.stack([X[:, :-1], Y[:, :-1]], -1), np.stack([X[:, 1:], Y[:, 1:]], -1)], -2)[m])
        S = np.concatenate(P).astype(F); import shapely; isle = shapely.Polygon(f["G"]["isle"]).buffer(3); q = S.mean(1); S = S[~shapely.contains_xy(isle, q[:, 0], q[:, 1])]; f["sea"] = S, np.hypot(*S.mean(1).T).astype(F)
    S, r = f["sea"]; X, Y = S[..., 0], S[..., 1]; h = .55 * np.sin(.052 * X + .021 * Y - .9 * t) + .38 * np.sin(-.031 * X + .083 * Y - 1.25 * t + 1.3) + .22 * np.sin(.13 * X + .11 * Y - 1.9 * t); mid = h.mean(1)
    d = np.linalg.norm(np.c_[S.mean(1), np.zeros(len(S))] - c["eye"], axis=1); b = (.10 + .55 * np.clip(.5 + mid, 0, 1.4) ** 3) * np.exp(-np.maximum(d - c["dist"], 0) / (c["dist"] * .9 + 420)) * g * np.clip(11 * c["foc"] / np.maximum(d, 1) / 5, .05, 1)
    col = np.tile(np.array([.36, .50, .66], F), (len(S), 1)) * b[:, None]
    if hot is not None: k = hot(r); col = col + np.array(f["ORG"], F) * (k * .9)[:, None]; h = h + k[:, None] * 5
    k = col.max(1) > .008; f["draw_lines"](img, zb, np.concatenate([S, h[..., None].astype(F)], -1)[k], col[k].astype(F), np.full(int(k.sum()), 1.1, F), c, eps=.8, rel=.003)


# ---------------------------------------------------------------- 主役の建物
def fallen(P, h, u, g=11.0):
    """崩れ落ちる線: P=(n,2,3)、h=線ごとの乱数、u=崩れ始めてからの秒 → 位置と明るさ"""
    m = P.mean(1); p = np.maximum(u - .55 * h, 0); o = np.c_[np.sin(h * 91) * 1.6, -1.8 - 2.2 * np.cos(h * 57) ** 2, np.zeros(len(h))]; z = m[:, 2] - .5 * g * p ** 2; on = z > sp.Z0 + .3; a = p * (1.5 + 3 * h) * on; R = P - m[:, None]; q = R.copy(); q[..., 0] = R[..., 0] * np.cos(a)[:, None] + R[..., 2] * np.sin(a)[:, None]; q[..., 2] = -R[..., 0] * np.sin(a)[:, None] + R[..., 2] * np.cos(a)[:, None]
    tf = np.sqrt(np.maximum(m[:, 2] - sp.Z0, 0) * 2 / g); c = m + o * np.minimum(p, tf)[:, None]; c[:, 2] = np.maximum(z, sp.Z0 + .2 + 1.1 * h); q[..., 2] *= np.where(on, 1, .15)[:, None]; return (q + c[:, None]).astype(F), np.where(on, 1.25, .5 * np.exp(-np.maximum(p - tf, 0) / .9)) * 1.0


def subject(img, zb, t, c, nm, lg=1.0):
    s = f["G"]["ship"]; ss, BEAT, BAR, SC = f["ss"], f["BEAT"], f["BAR"], f["SC"]; cu = f["cut_at"](t); u = t - cu[0] * BEAT; K = s.kind; mid = s.seg.mean(1); b = s.bri.copy(); far = c["dist"] > 250 and c["foc"] < 3000; w = s.w * (1.0 if far else 1.3); a = t - SC[nm][0]; st = stage(t)
    if cu[0] == 20: return recast(img, zb, u, c)
    ORG, ICE, SAND = (np.array(f[k], F) for k in ("ORG", "ICE", "SAND")); C = np.tile(np.array(f["SHIP"], F), (len(b), 1)); g, tg = s.grp, s.tg; seg = s.seg; fall = (1, t - f["FALL1"]) if st == 1 else (2, t - f["FALL2"]) if nm == "log" and st == 2 else (0, 9)
    live = (g == 0) | (g > st) | (g == -st if st else False); drop = (g == fall[0]) & (fall[0] > 0) & (fall[1] < 3.2); b = b * (live | drop)
    if fall[0]: m = g == -st; b[m] *= float(ss(fall[1], .15, .7))
    if fall[0] == 2: b[g == -1] = 0
    k = (tg == 0) | (tg > st); raster(img, zb, s.tri[k], faces(s.tri[k], s.tc[k]), c); b[s.bar] = 0; xr = np.zeros(len(b), np.uint8); G = K == sp.GLASS; low = nm == "method"
    if far: b[np.isin(K, (sp.HULL, sp.COLUMN, sp.SUPPORT))] *= .45
    b[K == sp.SUPPORT] *= .75; b[(K == sp.ROD) & ~s.bar] *= 1.1; C[(K == sp.ROD) & ~s.bar] = ORG
    if nm == "log" and t < f["CLOSE"]: C[G] = np.array(GOLD, F); b[G] *= 1.5 * np.clip((u - .15 - .5 * s.hit[G]) / .12, 0, 1)              # 完成したころ: 窓に灯りがともる
    elif nm != "id": b[G] *= .78
    if nm == "id":                                                       # 下から上へ走査して描き上げる
        fr = 5 + 21 * min(1.2, u / 1.4); b *= mid[:, 2] < fr; hot = np.exp(-np.maximum(fr - mid[:, 2], 0) / .9); C += (ORG - C) * hot[:, None]; b = b + (b > 0) * hot * .5
    if nm == "log" and cu[0] == 34: C[:] = ORG; b = np.minimum(b * 3, 1.2)
    if nm == "log" and f["FORE"] <= t < f["FALL2"]: b *= 1 - .35 * float(ss(t - f["FORE"], 0, .3) * (1 - ss(t - f["FORE"], 1.0, 1.4)))
    if nm == "split":
        left = mid[:, 0] < 0; q = a / BEAT; C[left] = ICE; C[~left] = SAND; b[left] *= .30 + .85 * float(ss(q, 1.4, 1.8)); b[~left] *= .30 + .85 * float(ss(q, 3.4, 3.8))
    if low: b[~s.bar] *= .52; m = s.bar & (mid[:, 1] < -9) & (np.abs(mid[:, 0]) < 11.4); C[m] = ORG; b[m] = .85 * (.55 + .75 * np.exp(-np.mod((mid[m, 2] - 6) / 18 - a * .7, 1.0) * 3.2)) * float(ss(a, .2, .7)) * (mid[m, 2] < 17); xr[m] = 1
    if cu[0] and nm != "id": b *= f["h01"](len(b), 3) < .35 + u / .22
    if drop.any(): q, e = fallen(seg[drop], s.hit[drop], fall[1]); seg = seg.copy(); seg[drop] = q; b[drop] *= e; hot = np.exp(-fall[1] / .7); C[drop] += (ORG * 1.3 - C[drop]) * hot
    k = b > .004; f["draw_lines"](img, zb, seg[k], C[k] * (np.minimum(b[k], 1.3) * lg)[:, None], w[k], c, xr[k], eps=.12, rel=.0008)


def recast(img, zb, u, c):
    """1953年: 上の3階を残したまま、下の4階を打ち直す（手順は模式）。下の壁が消えて鉄筋が現れ、下から新しいコンクリートで埋まる"""
    s = f["G"]["ship"]; B = f["BEAT"]; ss = f["ss"]; H4 = sp.Z0 + 4 * sp.FH; mid = s.seg.mean(1); low = mid[:, 2] < H4 + .05; ORG, ICE = np.array(f["ORG"], F), np.array(f["ICE"], F); C = np.tile(np.array(f["SHIP"], F), (len(mid), 1)); base = (s.grp >= 0) & ~s.bar & (s.kind != sp.SUPPORT)
    out = float(ss(u, .7 * B, 1.3 * B)); fr = sp.Z0 + (H4 - sp.Z0 + .6) * f["eo"](max(0, u - 1.9 * B) / (1.5 * B)) if u > 1.9 * B else 0.0; b = s.bri * base; new = mid[:, 2] < fr; b[low] *= np.where(new[low], 1.0, 1 - out); hot = np.exp(-np.maximum(fr - mid[:, 2], 0) / 1.1) * new * low; C += (np.array(GOLD, F) * 1.3 - C) * hot[:, None]; b = b + hot * base * .6; b[~low & base] *= 1 - .35 * out
    m = s.bar & (s.seg[..., 2].min(1) < H4 - .1); sg = s.seg.copy(); sg[m, :, 2] = np.minimum(sg[m][:, :, 2], H4); new = np.where(m, sg.mean(1)[:, 2] < fr, new); C[m] = ORG; b[m] = .9 * out * np.where(new[m], .12, 1.0); tz = s.tri.mean(1)[:, 2]; k = (tz > H4 - .02) | (tz < fr) | (out < .5); col = faces(s.tri[k], s.tc[k]); q = np.exp(-np.maximum(fr - tz[k], 0) / 2.2) * (tz[k] < min(fr, H4)); raster(img, zb, s.tri[k], col + np.array(GOLD, F) * (q * .10)[:, None], c)
    app = f["h01"](len(b), 3) < .35 + u / .22; b = b * app; k = b > .004; f["draw_lines"](img, zb, sg[k], C[k] * np.minimum(b[k], 1.3)[:, None], s.w[k] * 1.3, c, m[k].astype(np.uint8), eps=.12, rel=.0008)


def floor(img, zb, c):
    S = np.array([[(x, 30, 6.4), (x, 30, 30.4)] for x in range(-20, 21, 4)] + [[(-20, 30, z), (20, 30, z)] for z in np.arange(6.4, 31, 4)] + [[(x, -20, 6.4), (x, 30, 6.4)] for x in range(-20, 21, 4)], F); f["draw_lines"](img, zb, S, np.tile(np.array([.12, .15, .19], F), (len(S), 1)), np.full(len(S), 1.0, F), c)


def over(img, zb, t, c): pass


def arc(S, k):
    """30号棟の屋上から、島の岩山を越えて学校の屋上へ弧を描く"""
    S = S.copy(); S[:, 2] = 24 + 2 * k + 60 * np.sin(math.pi * np.clip(k, 0, 1)); return S


# ---------------------------------------------------------------- 粒
def grains(kind, a, img, zb, c):
    """余命の予測: 建物が粒になって崩れる。線は残り、建物は立ったまま"""
    if kind != "burst": return
    if "gp" not in f:
        r = np.random.default_rng(31); s = f["G"]["ship"]; m = (s.grp == 0) | (s.grp == 2); m &= ~s.bar & (s.kind != sp.SUPPORT); S = s.seg[m]; w = np.linalg.norm(S[:, 1] - S[:, 0], axis=1) * (.3 + s.bri[m]); k = r.choice(len(S), 80000, p=w / w.sum()); f["gp"] = (S[k, 0] + (S[k, 1] - S[k, 0]) * r.random((80000, 1)).astype(F), r.random((80000, 3)).astype(F))
    T, h = f["gp"]; d = .04 + .55 * (1 - (T[:, 2] - sp.Z0) / sp.TOP) + .25 * h[:, 0]
    def at(a):
        import looks as lk
        p = np.maximum(a - d, 0)[:, None]; o = np.c_[T[:, 0], T[:, 1] - 4, 0 * T[:, 0]]; o /= np.linalg.norm(o, axis=1, keepdims=True) + 1
        Q = T + (o * (3 + 7 * h[:, 1:2]) + lk.flow(T * 7, a * 1.8) * 2.2) * (1 - np.exp(-1.7 * p)); Q[:, 2] = np.maximum(Q[:, 2] - 9.5 * p[:, 0] ** 2 * (.45 + h[:, 2]), sp.Z0 + .1 + .5 * h[:, 0]); return Q.astype(F), p[:, 0]
    P, p = at(a); P1, _ = at(a + 1 / 60); al = np.exp(-p * 1.25) * (1 - f["ss"](a, 1.05, 1.42)); ICE, ORG = np.array(f["ICE"], F), np.array(f["ORG"], F); hot = np.exp(-((p - .06) / .10) ** 2)[:, None] * (p > 0)[:, None]; col = ICE * .8 + (ORG * 2.2 - ICE * .8) * hot
    q, q1 = f["proj"](P, c), f["proj"](P1, c); z = np.maximum(q[:, 2], 1); r = np.clip(.075 * c["foc"] / z, 1.0, 2.6); k = al > .012; n = int(k.sum())
    if n: f["L"].grains(n, f["fp"](f["ca"](q[k])), f["fp"](f["ca"](q1[k])), f["fp"](f["ca"](col[k] * (al[k] * .62)[:, None])), f["fp"](f["ca"](r[k])), f["up"](np.zeros(n, np.uint8)), f["W"], f["H"], f["fp"](img), f["fp"](zb), ctypes.c_float(.6))


# ---------------------------------------------------------------- 島の金属の絵: 3コマに1枚だけ描き、間のコマは奥行きを使って前後の絵から作る
def plate(i, c, d, z):
    W, H = f["W"], f["H"]; D = f"{f['METAL']}/city"; out, tot = None, 0.0
    if "isle_n" not in f: f["isle_n"] = sorted(int(n[:-4]) for n in os.listdir(D) if n[0].isdigit()) if os.path.isdir(D) else []; f["isle_c"] = {}
    N = f["isle_n"]
    if not N: return None
    def img_(n):
        if n not in f["isle_c"]:
            if len(f["isle_c"]) > 3: f["isle_c"].pop(min(f["isle_c"]))
            im = Image.open(f"{D}/{n:05d}.png").convert("RGB"); f["isle_c"][n] = np.asarray(im if im.size == (W, H) else im.resize((W, H), Image.LANCZOS), F) / 255
        return f["isle_c"][n]
    if i in N: return img_(i)
    lo, hi = max([n for n in N if n < i], default=None), min([n for n in N if n > i], default=None); P = d * np.minimum(z, 3e4)[..., None]      # 目からの位置（世界の向き）
    for n in (lo, hi):
        if n is None or abs(n - i) > 6: continue
        k = f["cam"](n / f["FPS"]); q = P + (c["eye"] - k["eye"]); w = np.maximum(q @ k["M"][2], 1e-3); u, v = q @ k["M"][0] / w * k["foc"] + W / 2 - .5, k["cy"] - q @ k["M"][1] / w * k["foc"] - .5; u, v = np.clip(u, 0, W - 1.001), np.clip(v, 0, H - 1.001); a, b = u.astype(int), v.astype(int); u, v = (u - a)[..., None].astype(F), (v - b)[..., None].astype(F); g = img_(n)
        y = (g[b, a] * (1 - u) + g[b, a + 1] * u) * (1 - v) + (g[b + 1, a] * (1 - u) + g[b + 1, a + 1] * u) * v; e = 1 / abs(n - i); out = y * e if out is None else out + y * e; tot += e
    return None if out is None else out / tot


# ---------------------------------------------------------------- 記憶の場面: 波が島を渡り、金属に変わり、窓に灯りがともる
def turn(img, zb, t, c):
    W, H = f["W"], f["H"]; w = f["court_a"](t); G = f["G"]; Lc = float(np.hypot(*G["court"])); rf = rl.reach(w) * Lc
    d = (np.arange(W, dtype=F) + .5 - W / 2)[None, :, None] / c["foc"] * c["M"][0] + (c["cy"] - np.arange(H, dtype=F) - .5)[:, None, None] / c["foc"] * c["M"][1] + c["M"][2]; z = np.minimum(zb, np.where(d[..., 2] < -1e-3, -c["eye"][2] / np.minimum(d[..., 2], -1e-3), 1e9)); X, Y = c["eye"][0] + d[..., 0] * z, c["eye"][1] + d[..., 1] * z; r = np.where(z < 6e4, np.hypot(X, Y), 1e6).astype(F); m = f["ss"](rf - r, 0, 30 + .02 * rf)
    q = rl.since(r, w, Lc); k = rl.crest(q) * (r < 5000); x = plate(int(round(t * f["FPS"])), c, d, z)
    if x is not None:
        v = np.maximum(x.max(-1, keepdims=True), 1e-4); x = x * (.62 * (1 - np.exp(-1.5 * v)) / .777 / v) * 1.22; wet = (zb > 1e8) & (z < 6e4); x = np.where(wet[..., None], x + img * .8, x); img += (x - img) * m[..., None]          # 海の上は、うねりの線を残す
    img += np.array(f["ORG"], F) * (np.exp(-np.abs(rf - r) / (3 + .008 * rf)) * (r < 5000) * .8 + k * .05)[..., None]
    P, n, b = G["win"].copy(), G["wn"], G["wb"]; P[:, 2] += rl.R["z0"][b]; wr = np.hypot(P[:, 0], P[:, 1]); q = rl.since(wr, w, Lc) - .10 - .55 * f["h01"](len(P), 5); on = np.clip(q / .08, 0, 1) * (f["h01"](len(P), 6) < .86); fl = 1 + 2.2 * np.exp(-np.maximum(q, 0) / .16); face = ((c["eye"] - P) * n).sum(1) > 0; k = (on > .01) & face; dd = np.linalg.norm(P - c["eye"], axis=1); tw = .75 + .5 * f["h01"](len(P), 7)
    dots(img, zb, P[k], np.array(GOLD, F) * (on * fl * tw * 2.6 * np.exp(-np.maximum(dd - c["dist"], 0) / (c["dist"] * 1.4)))[k][:, None], np.clip(1.15 * c["foc"] / dd[k], 1.1, 3.4), c, 0, 1.6)
    s = G["ship"]; o = np.array([q[0].mean(0) for q in s.win if q[2] == 0 and q[1] == 0], F); on = float(f["ss"](w, rl.T0 + .05, rl.T0 + .35)); dots(img, zb, o, np.array(GOLD, F) * (3.0 * on), 2.0, c, 0, 1.2)


# ---------------------------------------------------------------- 文字と寸法
def form(img, t, c, j, u, P):
    e = lambda dl, n=.6: f["eo"]((u - dl) / n); dim, text, line, ORG, SOFT, GREY, ICE = (f[k] for k in ("dim", "text", "line", "ORG", "SOFT", "GREY", "ICE")); X, Y, Z0, T = sp.HX, sp.HY, sp.Z0, sp.TOP
    if j == 0:
        off = np.array([46, 0, 0]); a, b = P(X, -Y, Z0) + off, P(X, -Y, Z0 + T) + off
        for q in (a, b): line(img, q - off * .8, q, 2, GREY, .8 * e(.2, .4))
        dim(img, a, b, k=e(.05, .8), tick=16); q0, q1 = P(-X, -Y, Z0) + np.array([0, 44, 0]), P(X, -Y, Z0) + np.array([0, 44, 0]); dim(img, q0, q1, SOFT, 2.5, e(.4), 12); text(img, "22.7 m", 540, q0[1] + 46, 32, "n", SOFT, align="c", u=u - .7)
        for k in range(7): q = P(-X, -Y, Z0 + sp.FH * (k + .5)); text(img, f"{k + 1}F", q[0] - 18, q[1] + 9, 24, "m", ORG if u > .5 + k * .06 else GREY, align="r", u=u - .4 - k * .06)
    if j == 1:
        a, b, m = P(X, -Y, Z0 + 4 * sp.FH), P(X, -Y, Z0 + T), P(X, -Y, Z0); o = np.array([34, 0, 0])
        for p, q, tx, col, dl in ((a, b, "残した 3階分", ICE, .4), (m, a, "打ち直した 4階分", ORG, 1.0)): line(img, p + o, q + o + (p - q) * (1 - e(dl, .4)), 4, col); g = (p + q) / 2; w = f["layout"](tx, "j", 32, 0)[1]; x = min(g[0] + 60, 1018 - w); f["rect"](img, x - 14, g[1] - 26, x + w + 14, g[1] + 26, f["INK"], .82 * min(1, max(0, (u - dl) * 5))); text(img, tx, x, g[1] + 12, 32, "j", col, u=u - dl - .1)
    if j == 2: q = P(0, -1.4, Z0 + T); line(img, q, np.array([800, 960, 0]) * e(.3) + q * (1 - e(.3)), 2.5, ORG); text(img, "中庭（光庭）", 1018, 946, 34, "j", ORG, align="r", u=u - .5)


def log(img, t, a, c, P):
    d = f["D"]["marks"]; text, line, rect = f["text"], f["line"], f["rect"]; u = t - f["CLOSE"] - 3 * f["BEAT"]
    if 0 < u < 3 * f["BEAT"]:                                            # 2015年: 対象の護岸（青）と、対象外の30号棟（橙）
        S = f["G"]["isle"]; k = f["eo"](u / .9); n = max(2, int(len(S) * k)); q = f["proj"](np.c_[S[:n], np.full(n, 7.0)].astype(F), c)
        for i in range(n - 1): line(img, q[i], q[i + 1], 5, f["ICE"], .95)
        text(img, d["in"], 1018, 880, 32, "j", f["ICE"], align="r", u=u - .15)
        q = P(0, 0, 24); r = 30 + 40 * (1 - f["eo"](u / .4)); f["bracket"](img, q[0] - r, q[1] - r, q[0] + r, q[1] + r, f["ORG"], 1, 14, 4); w = f["layout"](d["out"], "j", 32, 0)[1]; rect(img, q[0] + 44, q[1] - 28, q[0] + 64 + w, q[1] + 22, f["INK"], .72 * min(1, u * 4)); text(img, d["out"], q[0] + 54, q[1] + 10, 32, "j", f["ORG"], u=u - .3)
    u = t - f["FORE"]
    if 0 < u < 3 * f["BEAT"]: rect(img, 742, 1040, 1030, 1128, f["INK"], .7 * min(1, u * 4)); text(img, d["fore"], 1018, 1078, 34, "j", f["ICE"], align="r", u=u - .1); text(img, d["foren"], 1018, 1116, 26, "k", f["SOFT"], align="r", u=u - .3)


def method(img, a, c, P):
    d = f["D"]["method"]; B, BAR = f["BEAT"], f["BAR"]; text, line, eo = f["text"], f["line"], f["eo"]
    q = P(9.5, -sp.HY - 1.0, sp.Z0 + .2); u = a - B * 1.2
    if u > 0: e = np.array([840, 1498]); line(img, q, q[:2] + (e - q[:2]) * eo(u / .3), 2.5, f["ICE"]); text(img, d["a"], 1018, 1542, 36, "j", f["ICE"], align="r", u=u - .12)
    q = P(-4.86, -sp.HY + .3, sp.Z0 + 3.6 * sp.FH); u = a - B * 3.4
    if u > 0: e = np.array([330, 902]); line(img, q, q[:2] + (e - q[:2]) * eo(u / .3), 2.5, f["ORG"]); text(img, d["b"], 62, 884, 38, "j", f["ORG"], u=u - .12)
    text(img, d["src"], 62, 812, 25, "k", f["GREY"], u=a - BAR * 1.6)
