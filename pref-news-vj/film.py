#!/usr/bin/env python3
"""県ごとの時事ネタを、実在の街の線画の上で説明するブリーフィング風の縦型リール。第1弾: 船の体育館（香川県）。

  python3 film.py sheet  OUT.jpg 0.0 2.4 ...                指定秒の静止画を1枚に並べる
  python3 film.py still  OUT.png 9.0
  python3 film.py render OUT_DIR [--jobs 4] [--scenes a,b]   全コマ(または指定の場面) → mp4（OUT_DIR/score.wav を載せる）
絵は時刻 t だけで決まる（どのコマからでも描き直せる）。画面の方位・高度・座標・コマ番号は、仮想カメラの実際の値。
"""
import re, ctypes, json, math, os, subprocess, sys, time
from functools import lru_cache
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import gaussian_filter, zoom
import chart as ch
import looks as lk
import relief as rl
from place import EP, P as PL, ROT, GEO
if EP == "kagawa": import ship as sp
elif EP == "nakano": import sunplaza as sp
else: import hashima30 as sp

HERE = os.path.dirname(os.path.abspath(__file__))
W, H, FPS = 1080, 1920, 30
F = np.float32
D = json.load(open(os.path.join(HERE, PL["topic"]), encoding="utf-8"))
BEAT = 60.0 / D["bpm"]; BAR = 4 * BEAT
SC, _b = {}, 0
for _k, _n in D["scenes"]:
    SC[_k] = (_b * BAR, (_b + _n) * BAR); _b += _n
DUR = _b * BAR; NF = int(round(DUR * FPS)); ORDER = list(SC)
ORG, WHITE, GREY, ICE, SAND = (1.0, .43, .19), (.93, .95, .97), (.52, .56, .61), (.52, .80, 1.0), (1.0, .82, .50)
SOFT, SOFT2, DIM, HEAD = (.80, .84, .88), (.80, .83, .87), (.74, .78, .82), (.80, .90, 1.0)
INK, PLATE, HOT, BOX, SHIP = (.03, .035, .05), (.95, .935, .90), (.16, .075, .04), (.055, .063, .080), (.96, .95, .90)
LINE = np.array([.80, .785, .73], F)
TH = ch.pick(os.environ.get("FILM_THEME") or D["look"].get("theme", "base"))      # 色と演出の表（chart.py）。base は黒地に細線
if TH:
    for _k, _v in D["look"].get("themed", {}).items():                      # テーマを使うときだけの時刻の差し替え
        for _i, _q in _v.items(): D["look"][_k][int(_i)].update(_q)
    globals().update(TH["ui"]); LINE = np.array(TH["line"], F); lk.LINE, lk.ORG = LINE, np.array(ORG, F)
now = [0.0]

L = ctypes.CDLL(os.path.join(HERE, "engine.so"))
fp = lambda a: a.ctypes.data_as(ctypes.POINTER(ctypes.c_float))
up = lambda a: a.ctypes.data_as(ctypes.POINTER(ctypes.c_uint8))
ca = lambda a: np.ascontiguousarray(a, F)


def ss(x, a=0.0, b=1.0):
    x = np.clip((x - a) / (b - a), 0, 1)
    return x * x * (3 - 2 * x)


eo = lambda x: float(1 - 2.0 ** (-10 * min(1, max(0, x)))) if x < 1 else 1.0
h01 = lambda n, s=0: np.random.default_rng([7, s]).random(n).astype(F)


# ---------------------------------------------------------------- カット: (開始拍, 終了拍, 始点, 終点)  点=(方位, 仰角, 距離, x, y, z, 画面の中心y, 焦点)
CUTS = [
    (0, 4, (196, 84, 9800, 0, 0, 0, 1230, 1500), (206, 20, 400, 0, 0, 6, 1230, 1500)),
    (4, 8, (206.4, 19.7, 385, 0, 0, 6, 1230, 1500), (212, 15, 215, 0, 0, 8, 1230, 1500)),
    (8, 10, (-90, 88, 700, 0, 0, 0, 1180, 1560), (-90, 88, 620, 0, 0, 0, 1180, 1900)),
    (10, 16, (226, 8, 150, 0, 0, 9, 1180, 1500), (240, 11, 138, 0, 0, 9, 1180, 1500)),
    (16, 20, (-90, 1.5, 620, 0, 0, 10, 1210, 6900), (-90, 1.5, 600, 0, 0, 10, 1210, 6900)),
    (20, 24, (-62, 3.5, 330, 21, 0, 9, 1200, 5600), (-58, 3.5, 320, 21, 0, 9, 1200, 5600)),
    (24, 28, (-90, 88.5, 640, 0, 0, 0, 1210, 6500), (-86, 80, 620, 0, 0, 0, 1210, 6500)),
    (28, 48, (212, 25, 238, 0, 0, 8, 1310, 1500), (292, 22, 208, 0, 0, 8, 1310, 1500)),
    (48, 60, (-90, 12, 320, 0, 0, 9, 1180, 3150), (-90, 16, 305, 0, 0, 9, 1180, 3150)),
    (60, 72, (-34, 5, 128, 15, 0, 8, 1130, 1700), (-50, 7, 120, 16, 0, 8, 1130, 1700)),
    (72, 76, (2, 30, 380, 0, 0, 0, 1290, 1500), (2, 47, 2850, -600, 50, 0, 1120, 1500)),
    (76, 84, (2, 47, 2850, -600, 50, 0, 1120, 1500), (-3, 46, 2620, -610, 55, 0, 1120, 1500)),
    (84, 96, (205, 12, 190, 0, 0, 9, 1110, 1500), (212, 25, 1500, 0, 0, 0, 1110, 1500)),
]
SWEEP = {72: 3, 84: 2}                                            # この拍のカットは緩急をつけて動く
if EP == "kagawa": X = None
else: import importlib; X = importlib.import_module(EP); CUTS, SWEEP = X.CUTS, X.SWEEP          # 2本目からは、場面ごとの絵と文字を題材のファイルに書く


OPEN = os.environ.get("FILM_OPEN", D.get("open", "site"))                # japan: 日本列島から寄る  site: 現地の上空から始める
if OPEN == "japan": import zoom as zm; zm.retime(D, CUTS[0]); lk.DIVE = True


def cut_at(t):
    b = min(max(t, 0), DUR - 1e-6) / BEAT
    return next(c for c in CUTS if c[0] <= b < c[1])


def cam(t):
    c = cut_at(t); u = min(1, max(0, (t / BEAT - c[0]) / (c[1] - c[0]))); m = SWEEP.get(c[0])
    if m == 3: u = u * u * u * (u * (6 * u - 15) + 10)
    elif m == 2: u = u ** 2.2
    elif c[0] == 0: u = u * u * (3 - 2 * u) if TH else 1 - (1 - u) ** 2.1      # 海図では、高い所から見た塗り地図を少し長く見せてから降りる
    a, b = c[2], c[3]
    az, el, di, x, y, z, cy, foc = zm.pose(c, min(1, max(0, t / BEAT / c[1]))) if OPEN == "japan" and c[0] == 0 else (p + (q - p) * u if i != 2 else p * (q / p) ** u for i, (p, q) in enumerate(zip(a, b)))
    az, el = math.radians(az), math.radians(el)
    tgt = np.array([x, y, z], F); eye = tgt + di * np.array([math.cos(el) * math.cos(az), math.cos(el) * math.sin(az), math.sin(el)], F)
    f = (tgt - eye) / di; r = np.cross(f, [0, 0, 1]); r /= np.linalg.norm(r); v = np.cross(r, f)
    hdg = (90 - (math.degrees(math.atan2(f[1], f[0])) - ROT)) % 360
    return dict(eye=eye.astype(F), M=np.stack([r, v, f]).astype(F), cy=cy, dist=di, foc=foc, hdg=hdg, alt=float(eye[2]))


def view(P, c):
    return (P - c["eye"]) @ c["M"].T


def scr(q, c):
    z = np.maximum(q[..., 2], .01)
    return np.stack([W / 2 + c["foc"] * q[..., 0] / z, c["cy"] - c["foc"] * q[..., 1] / z, q[..., 2]], -1).astype(F)


proj = lambda P, c: scr(view(np.asarray(P, F), c), c)


def draw_lines(img, zb, S, col, w, c, xray=None, near=3.0, eps=.35, rel=.0012):
    """S:(n,2,3) 世界座標。手前の面で切ってから描く"""
    q = view(S.reshape(-1, 3), c).reshape(-1, 2, 3); z = q[..., 2]
    ok = (z > near).any(1)
    q, col, w = q[ok], col[ok], w[ok]; xr = np.zeros(len(q), np.uint8) if xray is None else xray[ok].astype(np.uint8); z = q[..., 2]
    for i in (0, 1):
        m = z[:, i] < near
        if m.any():
            k = (near - z[m, i]) / (z[m, 1 - i] - z[m, i]); q[m, i] += (q[m, 1 - i] - q[m, i]) * k[:, None]
    p = ca(scr(q, c).reshape(-1, 6))
    L.zlines(len(p), fp(p), fp(ca(col)), fp(ca(w)), up(np.ascontiguousarray(xr)), W, H, fp(img), fp(zb), ctypes.c_float(eps), ctypes.c_float(rel))


# ---------------------------------------------------------------- 街
G = {}


def init():
    if G: return
    z = np.load(os.path.join(HERE, "geo", f"{GEO}_city.npz")); G.update({k: z[k] for k in z.files})
    rl.load(G); G["ship"] = sp.Ship()                                     # 建物は PLATEAU、山と等高線は国土地理院のデータに差し替える
    G["Em"] = G["E"].mean(1); G["Er"] = np.hypot(G["Em"][:, 0], G["Em"][:, 1]); G["Eh"] = h01(len(G["E"]), 1)
    n = np.cross(G["T"][:, 1] - G["T"][:, 0], G["T"][:, 2] - G["T"][:, 0]); n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-9
    G["Tn"] = n; G["near"] = int((np.hypot(*G["cen"][:, :2].T) < 300).sum()) if "near" not in D else D["near"].format(int((G["bk"] == 0).sum()))
    # 車の点の経路を1本の長い線につなぐ
    p, o, acc, base = [], 0, [], 0.0; paths = []
    for k in G["trn"]:
        q = G["tr"][o:o + k]; o += k; s = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]
        paths.append((base, s[-1])); acc.append(s + base); p.append(q); base += s[-1] + 1.0
    if p: G["ps"], G["pp"] = np.concatenate(acc), np.concatenate(p)
    if TH: ch.bind(globals()); ch.init()
    G["ph"] = D["look"]["photos"]; lk.init(G, sp, G["ph"][0]["steps"][0]["src"])
    r = np.random.default_rng(9); a, le, s0, v = [], [], [], []
    for b0, ln in paths:
        m = max(1, int(ln / 26)); a.append(np.full(m, b0)); le.append(np.full(m, ln)); s0.append(r.random(m) * ln); v.append(r.choice([-1, 1], m) * r.uniform(8, 15, m))
    if a: G["ca"], G["cl"], G["cs"], G["cv"] = map(np.concatenate, (a, le, s0, v))


HITS = [(c[0] * BEAT, 1.0) for c in CUTS] + [(b * BEAT, .55) for b in range(0, 96, 4) if b not in [c[0] for c in CUTS]]


def scene(t):
    return next(k for k in ORDER if SC[k][0] <= t < SC[k][1] + (1 if k == ORDER[-1] else 0))


def shot(t):
    """いま写真を見せているか → (写真, 濃さ)"""
    for p in D["look"]["photos"]:
        a = t / BEAT - p["beat"]
        if 0 <= a < p["len"] + p["fade"]: return dict([q for q in p["steps"] if a >= q["at"] - .01][-1], cut=p["beat"], wipe=p.get("wipe")), 1 - float(ss(a, p["len"], p["len"] + max(p["fade"], .001)))
    return None, 0.0


METAL = os.environ.get("FILM_METAL", os.path.join(HERE, "cache", "metal"))


@lru_cache(None)
def drawn(s): return os.path.isdir(f"{METAL}/{s}") or not os.environ.get("FILM_DRAFT")      # 下描き: まだ描いていない金属は線画のまま出す


def steel(t):
    """いま金属の絵（metal.py が描いたもの）を見せているか → (名前, 始まってからの秒, 濃さ)"""
    for p in D["look"].get("metal", []):
        a = t / BEAT - p["beat"]
        if -1e-6 <= a < p["len"] + p["fade"] and drawn(p["shot"]): return p["shot"], a * BEAT, 1 - float(ss(a, p["len"], p["len"] + max(p["fade"], .001)))
    return None, 0.0, 0.0


def plate(shot_, i):
    """金属の絵を読む。post() が全体を明るくするので、明るい面が白く飛ばないよう先に肩を丸める（いちばん明るい色で決めて全色に同じ率をかけ、色味は変えない）"""
    im = Image.open(f"{METAL}/{shot_}/{i:05d}.png").convert("RGB"); x = np.asarray(im if im.size == (W, H) else im.resize((W, H), Image.LANCZOS), F) / 255
    k = next(p for p in D["look"]["metal"] if p["shot"] == shot_); g = k.get("gain", 1.0)
    if "lr" in k: x = x * np.interp(np.arange(W), (W * .4, W * .6), k["lr"]).astype(F)[None, :, None]      # 左右の光を同じ明るさに揃える
    m = np.maximum(x.max(-1, keepdims=True), 1e-4); x = x * (g * .62 * (1 - np.exp(-1.5 * m)) / .777 / m); return ch.metal(x * 1.22, scene(i / FPS), shot_, i / FPS, cam(i / FPS)) if TH else x


JOIN = 9801.0
def photo(img, c, p, al):
    """街と体育館の形に写真を貼る。壁は面の向きで暗くする"""
    if c["dist"] > 16000: img[:] = zm.paint(c, W, H, lk.bil); return zm.lines(img, c, draw_lines)
    zb, sh = np.full((H, W), 1e9, F), np.ones((H, W, 3), F)
    for T, n in ((G["T"], G["Tn"]), (G["ship"].tri, None)) + (((rl.R["hill"], None),) if PL.get("isle") else ()):
        if n is None: n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); n = n / (np.linalg.norm(n, axis=1, keepdims=True) + 1e-9)
        q = view(T.reshape(-1, 3), c).reshape(-1, 3, 3); ok = (q[..., 2] > 2).all(1); s = .42 + .72 * np.abs(n[ok] @ np.array([.30, .52, .80], F)) ** 1.0
        v = ca(scr(q[ok], c).reshape(-1, 9)); L.raster(len(v), fp(v), fp(ca(np.repeat(s[:, None], 3, 1))), W, H, fp(sh), fp(zb))
    im = lk.drape(p["src"], zb, sh, c, W, H, p.get("gain", 1.0)); img += ((ch.tint(im * 1.25) if TH else im) - img) * al
    if c["dist"] > JOIN: k = float(ss(math.log2(c["dist"] / JOIN), .05, .70)); img += (zm.paint(c, W, H, lk.bil) - img) * k; zm.lines(img, c, draw_lines)


def court_a(t):
    """裁判所の場面で波が出てからなら、場面の頭からの秒"""
    a = t - SC["court"][0]; return a if scene(t) == "court" and a > rl.T0 else None


def hills(img, zb, c, g, col, hot=None):
    """山: 黒い面に、標高から画素ごとに求めた等高線（10mごと。50mごとを明るく）"""
    q = view(rl.R["hc"], c); m = (q[:, 2] > PL.get("hill_near", 30)) & (np.abs(q[:, 0]) * c["foc"] < (W * .56 + 90) * np.maximum(q[:, 2], 1)) & (np.abs(q[:, 1] * c["foc"] / np.maximum(q[:, 2], 1) - (c["cy"] - H / 2)) < H * .56 + 90)
    if not m.any(): return
    v = ca(scr(view(rl.R["hill"][m].reshape(-1, 3), c), c).reshape(-1, 9)); L.raster(len(v), fp(v), fp(ca(np.tile(np.array([.017, .020, .026], F), (len(v), 1)))), W, H, fp(img), fp(zb)); k = np.flatnonzero(zb.ravel() < 1e8)
    if not len(k): return
    z = zb.ravel()[k]; P = c["eye"] + (((k % W + .5 - W / 2) / c["foc"])[:, None] * c["M"][0] + ((c["cy"] - k // W - .5) / c["foc"])[:, None] * c["M"][1] + c["M"][2]) * z[:, None]
    h = rl.height(P[:, 0], P[:, 1], c["dist"] / c["foc"]).astype(F); a = np.full(W * H, np.nan, F); a[k] = h; gy, gx = np.gradient(a.reshape(H, W)); gr = np.nan_to_num(np.hypot(gx, gy).ravel()[k], nan=1e3) + 1e-4; ln = np.zeros(len(k), F)
    for S, wd, al in PL.get("contour", ((10.0, .10, .42), (50.0, .55, 1.0))): n = np.round(h / S); ln = np.maximum(ln, np.clip(wd + 1 - np.abs(h - n * S) / gr, 0, 1) * al * ss(S / gr, 2.4, 6.0) * (n > 0))
    b = g * np.exp(-np.maximum(z - c["dist"], 0) / (c["dist"] * 1.1 + 4000)) * ln; b = b if hot is None else b * (1 + hot(np.hypot(P[:, 0], P[:, 1]))); img.reshape(-1, 3)[k] += np.array(col, F) * b[:, None]


def front(nm="method"):
    """工法の場面で、体育館の手前に重なる建物。面を塗らずに透かして、柱と仮の支えを隠さない（場面を通して同じ建物を選ぶ）"""
    if ("front", nm) not in G:
        o = np.zeros(len(G["cen"]), bool)
        for t in np.arange(SC[nm][0], SC[nm][1], .25):
            c = cam(t); q = (rl.R["mid"] - c["eye"]) @ c["M"].T; s = (np.array([0, 0, X.MZ if X else 8]) - c["eye"]) @ c["M"].T; z = np.maximum(q[:, 2], .1); o |= (q[:, 2] > 0) & (q[:, 2] < s[2]) & (np.abs(q[:, 0] / z - s[0] / s[2]) < (X.HW if X else 44) / s[2] + rl.R["rad"] / z)
        G["front", nm] = o
    return G["front", nm]


def city(img, zb, t, c, gain, solid=True):
    v = rl.seen(c, W, H); kt, ke = v[G["Tb"]], v[G["Eb"]]; sn = scene(t); fr = front(sn) if sn in (X.THRU if X else ("method",)) else None; kt = kt if fr is None else kt & ~fr[G["Tb"]]; T, E, Eb, w = G["T"][kt], G["E"][ke], G["Eb"][ke], court_a(t)
    if w:                                                                 # 波が通った建物は跳ね上がり、元の高さに戻る
        k = rl.crest(rl.since(rl.R["rc"], w, float(np.hypot(*G["court"])))); f = rl.leap(G["cen"][:, 2], k)
        for P, z, i in ((T, rl.R["Tz"][kt], G["Tb"][kt]), (E, rl.R["Ez"][ke], Eb)): m = k[i] > .004; P[m, :, 2] = z[m] * f[i[m]][:, None] + rl.R["z0"][i[m]][:, None]
    # 面（ほぼ黒）で奥の線を隠す
    if solid:
        q = view(T.reshape(-1, 3), c).reshape(-1, 3, 3)
        ok = (q[..., 2] > 2).all(1); ctr = T[:, 0]
        n = G["Tn"][kt][ok]; vd = c["eye"] - ctr[ok]
        lit = np.abs(n @ np.array([.30, .52, .80], F)) * np.exp(-np.linalg.norm(vd, axis=1) / (c["dist"] * 3 + 600))
        col = np.array([.020, .022, .027], F) + lit[:, None] * np.array([.030, .030, .032], F) * min(1, gain * 1.4)
        if TH: col = ch.faces(n, G["cen"][G["Tb"][kt]][ok], vd, c, scene(t), t)
        p = ca(scr(q[ok], c).reshape(-1, 9)); L.raster(len(p), fp(p), fp(ca(col)), W, H, fp(img), fp(zb))
    cu = cut_at(t); u = t - cu[0] * BEAT; er = G["Er"][ke]
    app = np.ones(len(E), F) if cu[0] == 0 else (G["Eh"][ke] < .25 + u / .28).astype(F)   # カット直後は線が散らばって揃う
    dz = np.linalg.norm(G["Em"][ke] - c["eye"], axis=1)
    fog = np.exp(-np.maximum(dz - c["dist"], 0) / (c["dist"] * 1.2 + 700))
    px = np.linalg.norm(E[:, 1] - E[:, 0], axis=1) * c["foc"] / np.maximum(dz, 1)
    b = np.array([.92, .66, .22], F)[G["Ek"][ke]] * fog * np.clip(px / 9, .08, 1) * app * gain * (1 if fr is None else np.where(fr[Eb], .5, 1).astype(F))
    col = (ch.pal(scene(t), "line") * ch.pal(scene(t), "edge") if TH else LINE) * b[:, None]
    # 走査の輪: 拍で体育館から広がり、通った線がオレンジに光る
    for t0, a in HITS:
        dt = t - t0
        if 0 < dt < 2.2 and scene(t) != "court":
            r = 40 + 620 * dt * (1 + .35 * (c["dist"] > 800) * 3); w_ = 14 + r * .05
            k = np.exp(-np.maximum(r - er, 0) / (w_ * 2.2)) * (er <= r) * math.exp(-dt / .8) * a * gain ** .5
            col = col + (np.array(ORG, F) * .95 - col) * (np.clip(k, 0, 1) * .85 * np.clip(px / 5, .2, 1))[:, None]
    k = col.max(1) > .010; draw_lines(img, zb, E[k], col[k], np.full(int(k.sum()), 1.15, F), c); return T, G["Tn"][kt], G["Tb"][kt]


def rasterid(p, i, w, h):
    ib, z = np.full((h, w), -1, np.int32), np.full((h, w), 1e9, F); q = lambda a: a.ctypes.data_as(ctypes.POINTER(ctypes.c_int32)); L.rasterid(len(p), fp(p), q(i), w, h, q(ib), fp(z)); return ib, z


def turn(img, zb, t, c, faces):
    """裁判所の場面: 波が通った所から、街を金属の絵に替える。波の先頭は線の先と同じ速さで進む"""
    w = court_a(t); Lc = float(np.hypot(*G["court"])); rf = rl.reach(w) * Lc; d = (np.arange(W, dtype=F) + .5 - W / 2)[None, :, None] / c["foc"] * c["M"][0] + (c["cy"] - np.arange(H, dtype=F) - .5)[:, None, None] / c["foc"] * c["M"][1] + c["M"][2]
    z = np.minimum(zb, np.where(d[..., 2] < -1e-3, -c["eye"][2] / np.minimum(d[..., 2], -1e-3), 1e9)); X, Y = c["eye"][0] + d[..., 0] * z, c["eye"][1] + d[..., 1] * z; r = np.where(z < 6e4, np.hypot(X, Y), 1e6).astype(F); hill = (zb < 1e8) & (rl.height(X, Y, c["dist"] / c["foc"]) > rl.LOW + 4)
    m = ss(rf - r, 0, 30 + .012 * rf) * ~hill; 
    if "shd" not in rl.R: rl.shade_map(G, rasterid)
    T, n, tb = faces; ib, zi = rasterid(ca(scr(view(T.reshape(-1, 3), c), c).reshape(-1, 9)), np.arange(len(T), dtype=np.int32), W, H); M = np.empty_like(img); y = np.clip((c["cy"] - np.arange(H)) / 900, 0, 1)[:, None, None]; M[:] = np.array([.010, .012, .017], F) * (1 - .6 * y); k = np.flatnonzero((ib.ravel() >= 0) & (zi.ravel() <= zb.ravel() + .5) & (m.ravel() > 0)); j = ib.ravel()[k]; P = np.stack([X.ravel()[k], Y.ravel()[k], c["eye"][2] + d[..., 2].ravel()[k] * z.ravel()[k]], 1).astype(F); V = d.reshape(-1, 3)[k]; V = V / np.linalg.norm(V, axis=1, keepdims=True); u = (w - 2.5) / 3.1; xb = 900 - 4600 * u
    M.reshape(-1, 3)[k] = rl.steel(P, V, n[j], tb[j], P[:, 2] - rl.R["z0"][tb[j]], w, .42 * float(ss(u, 0, .1)) * np.exp(-((P[:, 0] - xb) / 150) ** 2)) * np.exp(-np.maximum(z.ravel()[k] - c["dist"], 0) / (c["dist"] * 1.6 + 700))[:, None]
    q = rl.since(r, w, Lc); cr = rl.crest(q); M.reshape(-1, 3)[k] += np.array(ORG, F) * (cr.ravel()[k] * np.clip(P[:, 2] / 40, .12, 1) * .8)[:, None]; img += (M - img) * m[..., None]; k = rl.crest(q) * (r < 9000)
    img += np.array(ORG, F) * (np.exp(-np.abs(rf - r) / (5 + .006 * rf)) * (r < 9000) * .75 + k * .045)[..., None]
    hot = lambda x: 1.0 * ss(rf - x, 0, 60) + 1.6 * rl.crest(rl.since(x, w, Lc)); relief_lines(img, zb, c, 1.0, hot, rf); return hot


def relief_lines(img, zb, c, g, hot=None, only=None):
    """街の等高線（1mごと。5mごとを明るく）"""
    S, l = rl.R["cs"], rl.R["cl"]; mid = S.mean(1); d = np.linalg.norm(mid - c["eye"], axis=1); r = np.hypot(mid[:, 0], mid[:, 1]); i5 = l % 5 == 0; b = g * np.exp(-np.maximum(d - c["dist"], 0) / (c["dist"] * 1.1 + 500)) * np.where(i5, .62, .34 * (1 - float(ss(c["dist"], 4200, 8000)))); col = np.tile(np.array([.74, .76, .74], F), (len(b), 1))
    if hot is not None: h = hot(r); b = b * h * .8; col = col + (np.array([1.0, .62, .38], F) - col) * np.clip(h - 1, 0, 1)[:, None]
    k = (b > .012) & (d < 9000); draw_lines(img, zb, S[k], col[k] * b[k][:, None].astype(F), np.where(i5[k], 1.5, 1.0).astype(F), c, eps=1.2, rel=.004)


def flat(img, zb, S, color, g, w, c, L0=1.0):
    d = np.linalg.norm(S.mean(1) - c["eye"], axis=1)
    b = g * np.exp(-np.maximum(d - c["dist"], 0) / (c["dist"] * 1.1 + 500 * L0))
    draw_lines(img, zb, S, np.array(color, F) * b[:, None], np.full(len(S), w, F), c, eps=1.2, rel=.004)


def ground(img, zb, t, c, g):
    if TH: return ground_th(img, zb, t, c, g)
    flat(img, zb, G["hatch"], (.30, .52, .78), .46 * g, 1.0, c)
    flat(img, zb, G["shore"], ICE, .95 * g, 1.8, c); flat(img, zb, G["coast"], ICE, .45 * g, 1.2, c, 6)
    flat(img, zb, G["minor"], (.60, .62, .66), .30 * g, 1.0, c); flat(img, zb, G["road"], (.66, .74, .84), .78 * g, 1.3, c)
    flat(img, zb, G["rail"], ORG, .60 * g, 1.6, c)
    relief_lines(img, zb, c, g)
    if hasattr(X, "sea"): X.sea(img, zb, t, c, g)
    cars(img, zb, t, c, g)


def cars(img, zb, t, c, g):
    if "cs" not in G: return
    s = np.mod(G["cs"] + G["cv"] * t, G["cl"]) + G["ca"]                    # 車の光（演出）
    P = np.stack([np.interp(s, G["ps"], G["pp"][:, 0]), np.interp(s, G["ps"], G["pp"][:, 1]), np.full(len(s), 1.0)], 1).astype(F)
    p = proj(P, c); z = np.maximum(p[:, 2], 1)
    r = np.clip(1.7 * c["foc"] / z, 1.0, 3.6); b = np.exp(-np.maximum(z - c["dist"], 0) / (c["dist"] + 500)) * g
    col = np.where((G["cv"] > 0)[:, None], np.array([.95, .97, 1.0], F), np.array([1.0, .80, .60], F)) * (b * np.clip(r * r * 1.5, .9, 9))[:, None]
    L.grains(len(p), fp(ca(p)), fp(ca(p)), fp(ca(col)), fp(ca(r)), up(np.zeros(len(p), np.uint8)), W, H, fp(img), fp(zb), ctypes.c_float(2.0))


def ground_th(img, zb, t, c, g):
    q = lambda k: tuple(ch.pal(scene(t), k)); hi = 1 - .7 * float(ss(c["dist"], 900, 3500))                                        # 高い所では細い道を抑える
    flat(img, zb, G["shore"], q("shore"), g, 2.4, c); flat(img, zb, G["coast"], q("shore"), .9 * g, 1.8, c, 6)
    flat(img, zb, G["minor"], q("minor"), .62 * g * hi, 1.0, c); flat(img, zb, G["road"], q("road"), .80 * g * (.45 + .55 * hi), 1.3, c)
    flat(img, zb, G["rail"], ORG, .95 * g, 1.8, c); flat(img, zb, G["contour"], q("shore"), .62 * g, 1.0, c, 8); cars(img, zb, t, c, g)


def grid(img, zb, c, plane, g):
    a = np.arange(-60, 61, 10.0); S = []
    if plane == "xz":
        for x in a: S.append([(x, 60, 0), (x, 60, 40)])
        for z in np.arange(0, 41, 10.0): S.append([(-60, 60, z), (60, 60, z)])
    else:
        for x in a: S += [[(x, -60, -.5), (x, 60, -.5)], [(-60, x, -.5), (60, x, -.5)]]
    S = np.array(S, F); draw_lines(img, zb, S, np.tile((ch.pal("form", "grid") * .30 if TH else np.array([.20, .25, .31], F)) * g, (len(S), 1)), np.full(len(S), 1.0, F), c)


T_DEMO = SC["log"][0] + 12 * BEAT


def the_ship(img, zb, t, c, nm, lg=1.0):
    if X: return X.subject(img, zb, t, c, nm, lg)
    s = G["ship"]; cu = cut_at(t); u = t - cu[0] * BEAT
    solid = nm != "method"
    q = view(s.tri.reshape(-1, 3), c).reshape(-1, 3, 3); n = np.cross(s.tri[:, 1] - s.tri[:, 0], s.tri[:, 2] - s.tri[:, 0]); n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-9
    lit = np.abs(n @ np.array([.30, .52, .80], F))
    col = np.array([.030, .032, .037], F) + (lit * s.tc)[:, None] * np.array([.062, .062, .064], F)
    if TH: col = ch.pal(nm, "ship_face") + (lit * s.tc)[:, None] * ch.pal(nm, "ship_lit")
    acc = ch.pal(nm, "accent") if TH and ch.pal(nm, "accent") is not None else ORG
    if solid:
        p = ca(scr(q, c).reshape(-1, 9)); L.raster(len(p), fp(p), fp(ca(col)), W, H, fp(img), fp(zb))
    K = s.kind; mid = s.seg.mean(1); b = s.bri.copy(); w = s.w * (1.0 if c["dist"] > 350 and c["foc"] < 2000 else 1.25); xr = np.zeros(len(b), np.uint8)
    if c["dist"] > 350 and c["foc"] < 2000: b[np.isin(K, (sp.ROOF, sp.HULL, sp.SOFFIT, sp.GLASS))] *= .45
    C = np.tile(np.array(SHIP, F), (len(b), 1))
    b[np.isin(K, (sp.ROD, sp.SUPPORT, sp.FLOOR))] = 0
    if nm == "id":                                                       # 長手方向に走査して描き上げる
        fr = -38 + 80 * min(1.2, u / 1.5); b *= (mid[:, 0] < fr); hot = np.exp(-np.maximum(fr - mid[:, 0], 0) / 2.2)
        C += (np.array(ORG, F) - C) * hot[:, None]; b = b + (b > 0) * hot * .5
    if nm == "form":
        j = min(2, int((t - SC["form"][0]) / BAR + 1e-6))
        if j == 1:
            m = (np.isin(K, (sp.EDGE, sp.SOFFIT, sp.HULL)) & (mid[:, 0] > sp.CX)); b[~m] *= .45; b[m & (K == sp.EDGE)] = 1
        if j == 2:
            m = K == sp.COLUMN; b[~m] *= .38; xr[m] = 1; C[m] = ORG
            k = np.floor((np.arctan2(mid[:, 1], mid[:, 0]) + np.pi) / (np.pi / 2)); o = np.array([0, 1, 2, 3])[np.clip(k, 0, 3).astype(int)]
            b[m] *= (u > .08 + o[m] * BEAT * .5)
    if nm == "split":
        left = mid[:, 0] < 0; C[left] = ICE; C[~left] = SAND
        a = (t - SC["split"][0]) / BEAT; b[left] *= .30 + .85 * float(ss(a, 1.4, 1.8)); b[~left] *= .30 + .85 * float(ss(a, 3.4, 3.8))
    if nm == "method":
        b[np.isin(K, (sp.HULL, sp.ROOF, sp.DETAIL))] *= .55; b[mid[:, 1] > 6] *= .45
        a = t - SC["method"][0]; m = K == sp.ROD
        ph = np.mod(np.abs(mid[m, 0]) / 15 - a * 1.1, 1.0); b[m] = float(ss(a, .2, .7)) * (.34 + .95 * np.exp(-ph * 4)); C[m] = acc
        m = K == sp.SUPPORT; on = float(ss(a, BAR, BAR * 1.9)); bl = .62 + .38 * math.cos(a / BEAT * math.pi)
        idx = np.arange(m.sum()); b[m] = s.bri[m] * (idx % 2 == 0) * bl * (mid[m, 2] < on * 14) * .95; C[m] = ICE
    if cu[0] and nm != "id":
        b *= (h01(len(b), 3) < .35 + u / .22)
    draw_lines(img, zb, s.seg, C * (np.minimum(b, 1.15) * lg)[:, None], w, c, xr, eps=.22, rel=.0008)
    if nm == "log":                                                      # 客席 = 内装だけが先に外される
        a = t - T_DEMO; pre = float(ss(a, -2.6 * BEAT, -.2)); go = np.clip(a - s.sh * .55, 0, 4)
        if pre > 0 and a < 3.2:
            P = s.seat + np.stack([s.sr[:, 0] * go * 4, s.sr[:, 1] * go * 4, 20 * go ** 1.3], 1).astype(F)
            p = proj(P, c); v = pre * np.exp(-go * 1.3)
            L.grains(len(p), fp(ca(p)), fp(ca(p)), fp(ca(np.array(ORG, F) * (v * 6.5)[:, None])), fp(np.full(len(p), 2.3, F)), up(np.ones(len(p), np.uint8)), W, H, fp(img), fp(zb), ctypes.c_float(.5))


@lru_cache(1)
def back():
    y = np.linspace(0, 1, H, dtype=F)[:, None, None]
    return np.array([.012, .016, .026], F) + np.array([.004, .010, .022], F) * np.exp(-((y - .5) / .3) ** 2) + np.zeros((H, W, 3), F)


def render3d(t):
    init(); nm = scene(t); c = cam(t)
    img, zb = back().copy() if not TH else ch.field(nm, c) if nm == "form" else None, np.full((H, W), 1e9, F); now[0] = t
    ms, _, ma = steel(t)
    if ma >= 1 and not lk.state(D["look"]["grains"], BEAT, t)[0]:
        img = plate(ms, int(round(t * FPS)))
        if X: X.over(img, None, t, c)
        return img, c, nm
    g = dict(hook=1.0, id=.52, form=0, log=.80, split=.34, method=.26, court=.95, last=1.0)[nm]
    if img is None: img, gx, gy, gz = ch.ground(t, c, nm); ch.hills(img, zb, c, nm); g = dict(hook=1.0, id=.75, log=.90, split=.55, method=.62, court=1.0, last=1.0)[nm]
    if not TH and nm != "form" and shot(t)[1] < 1: hills(img, zb, c, (.42 if nm in ("split", "method") else .70) * g, (.74, .76, .74), None if not court_a(t) else lambda x: 1.2 * ss(rl.reach(court_a(t)) * float(np.hypot(*G["court"])) - x, 0, 200))
    if nm == "form":
        X.floor(img, zb, c) if X else grid(img, zb, c, "xy" if cut_at(t)[0] == 24 else "xz", 1.0)
    else:
        if nm == "court": g *= 1 - .25 * float(ss(t - SC["court"][0], .6, 1.6))
        kd, a, lc, ls = lk.state(D["look"]["grains"], BEAT, t); p, al = shot(t); lc, ls = (lc, ls) if p and p.get("wipe") else (lc * (1 - al), ls * (1 - al))
        if al < 1:
            fc = city(img, zb, t, c, g * lc); ground(img, zb, t, c, g * lc)
            if court_a(t): (X.turn if hasattr(X, "turn") else lambda *a: turn(*a, fc))(img, zb, t, c)
            if TH: ch.names(img, gx, gy, gz, c, cut_at(t)[0], .85)
            the_ship(img, zb, t, c, nm, ls)
        if al > 0:
            if p.get("wipe") and al < 1: base = img.copy(); photo(img, c, p, 1.0); ch.wipe(img, base, al)
            else: photo(img, c, p, al)
        if ma > 0: img += (plate(ms, int(round(t * FPS))) - img) * ma
        if X and kd: X.grains(kd, a, img, zb, c)
        if X and ma > 0: X.over(img, zb, t, c)
        if kd: lk.grains(kd, a, img, zb if al < 1 else np.full((H, W), 1e9, F), c, proj, lambda p0, p1, col, r, im, z: L.grains(len(p0), fp(ca(p0)), fp(ca(p1)), fp(ca(col)), fp(ca(r)), up(np.zeros(len(p0), np.uint8)), W, H, fp(im), fp(z), ctypes.c_float(1.6)), W, H)
        return img, c, nm
    the_ship(img, zb, t, c, nm)
    if ma > 0: img += (plate(ms, int(round(t * FPS))) - img) * ma
    return img, c, nm


@lru_cache(1)
def lens():
    y, x = np.mgrid[0:H, 0:W].astype(F)
    v = 1 - .38 * np.clip(((x / W - .5) / .66) ** 2 + ((y / H - .56) / .70) ** 2, 0, 1)
    s = np.where((np.arange(H) % 4) < 2, 1.0, .90).astype(F)[:, None]
    return (v * s)[..., None]


def post(img, t, i):
    if TH: return ch.finish(img, t, i)
    sm = img.reshape(H // 4, 4, W // 4, 4, 3).mean((1, 3)); bl = np.stack([gaussian_filter(sm[..., q], 2.6) * .30 + gaussian_filter(sm[..., q], 9) * .16 for q in range(3)], -1)
    img = img * 1.22 + np.stack([zoom(bl[..., q], 4, order=1) for q in range(3)], -1)
    # カットの瞬間だけ、走査線のずれと色ずれ
    u = t - cut_at(t)[0] * BEAT; ms, mu, _ = steel(t); u = min(u, mu) if ms else u; r = np.random.default_rng([3, i])
    k = max(0.0, 1 - u / (.07 if shot(t)[1] > .5 else .20)) if t > .2 else 0.0
    dx = 1 + int(round(k * 9)); out = img.copy(); out[:, dx:, 0] = img[:, :-dx, 0]; out[:, :-dx, 2] = img[:, dx:, 2]
    if k > 0:
        for _ in range(int(4 + 16 * k)):
            y = int(r.integers(0, H - 20)); h = int(r.integers(4, 90)); out[y:y + h] = np.roll(out[y:y + h], int(r.normal(0, 150 * k)), 1) * (1 + .5 * k)
    return (out * lens() + r.normal(0, .009, (H, W, 1)).astype(F)).astype(F)


# ---------------------------------------------------------------- 文字
# 書体の役割: s=Orbitron（英単語の見出し・札） n=Michroma 少し太らせる（寸法・日付の数字。Orbitron の 7 は 1 に見えるので、事実の数字には使わない） m=Michroma（計器の小さな表示） j=IBM Plex Sans JP 太字（見出し） k=同 中字（本文・字幕）
# 日本語の文に混ざる英単語は Michroma（l）で組む。数字だけの所は日本語の書体のまま。横に広い書体なので、呼び出し側の px に倍率をかけて高さを揃える
FN = {"j": ("IBMPlexSansJP_700Bold.ttf", 1, 0), "k": ("IBMPlexSansJP_500Medium.ttf", 1, 0), "m": ("Michroma_400Regular.ttf", .84, 0), "n": ("Michroma_400Regular.ttf", .84, .013), "s": ("Orbitron_700Bold.ttf", .94, 0), "l": ("Michroma_400Regular.ttf", .80, 0)}
LATIN = re.compile(r"[!-~©](?:[ -~©]*[!-~])?")


@lru_cache(None)
def font(k, px): return ImageFont.truetype(os.path.join(HERE, "fonts", FN[k][0]), round(px * FN[k][1]))


@lru_cache(4096)
def kinds(txt, k):
    r = [k] * len(txt)
    if k in "jk":
        for m in LATIN.finditer(txt):
            if re.search("[A-Za-z©]", m[0]): r[m.start():m.end()] = "l" * len(m[0])
    return tuple(r)


@lru_cache(4096)
def layout(txt, k, px, tr):
    x, xs, ja, ks = 0.0, [], k in "jk", kinds(txt, k)
    for i, ch in enumerate(txt):
        a = font(ks[i], px).getlength(ch)
        if ja and ch in "「（": x -= px * .44; xs.append(x); x += a
        elif ja and ch in "」、。）" and i < len(txt) - 1: xs.append(x); x += a - px * .42
        elif ch == "　": xs.append(x); x += a * .55
        else: xs.append(x); x += a
        x += tr * px
    w = x - tr * px
    if ja and txt and txt[-1] in "。、」": w -= px * .42
    return tuple(xs), w


def fit(txt, k, px, room, tr=0.0):                                       # room に収まる大きさ
    while layout(txt, k, px, tr)[1] > room: px -= 1
    return px


@lru_cache(4096)
def glyph(ch, k, px):
    f = font(k, px); a, d = f.getmetrics(); im = Image.new("L", (int(f.getlength(ch)) + 9, a + d + 8), 0)
    ImageDraw.Draw(im).text((4, 4), ch, fill=255, font=f, stroke_width=px * FN[k][2])
    return np.asarray(im, F) / 255, a


@lru_cache(4096)
def junk(ch, k, px):                                                     # 解読中に出す字: 元の字の幅に収まるものだけ
    a = font(k, px).getlength(ch); return [q for q in SCR if font(k, px).getlength(q) <= a * 1.12] or [ch]


def blit(img, g, x, y, col, al):
    x, y = int(round(x)), int(round(y)); a, b = max(0, y), min(H, y + g.shape[0]); p, q = max(0, x), min(W, x + g.shape[1])
    if a < b and p < q:
        s = img[a:b, p:q]; s += (np.array(col, F) - s) * (g[a - y:b - y, p - x:q - x, None] * al)


def rect(img, x0, y0, x1, y1, col, al=1.0):
    a, b, p, q = max(0, int(y0)), min(H, int(y1)), max(0, int(x0)), min(W, int(x1))
    if a < b and p < q and al > 0: s = img[a:b, p:q]; s += (np.array(col, F) - s) * al


SCR = "0123456789ABCDEFGHKLMNPRSTVXYZ/<>+-"


def text(img, txt, x, y, px, k="m", col=WHITE, al=1.0, tr=0.0, align="l", u=9.0, cps=60.0, seed=0):
    """y はベースライン。u=出始めてからの秒。英数字は解読、日本語は1字ずつ現れて先頭に四角のカーソル"""
    if al <= .003 or u <= 0: return 0
    xs, w = layout(txt, k, px, tr); x -= w if align == "r" else w / 2 if align == "c" else 0
    n = u * cps; r = np.random.default_rng([11, seed, int(u * 30)]); ks = kinds(txt, k)
    for i, ch in enumerate(txt):
        if ch in " 　" or i > n: continue
        lead = n - i
        if k in "jk":
            if lead < 1.6: rect(img, x + xs[i] + 2, y - px * .82, x + xs[i] + font(ks[i], px).getlength(ch) * .9, y + px * .08, col, al * .9); continue
        elif lead < 5: q = junk(ch, k, px); ch = q[int(r.integers(len(q)))]
        g, a = glyph(ch, ks[i], px); blit(img, g, x + xs[i] - 4, y - a - 4, col, al)
    return w


def line(img, a, b, w, col, al=1.0):
    if al > .003:
        c = np.array(col, F); L.aaline(*(ctypes.c_float(float(v)) for v in (a[0], a[1], b[0], b[1], w)), fp(c), ctypes.c_float(al), W, H, fp(img))


def plates(img, parts, x, y, px, u, cps=34.0):
    """部分ごとに白い板に黒文字(1) / 白文字(0)"""
    for tx, inv in parts:
        w = layout(tx, "j", px, .01)[1]
        if inv:
            k = eo(u / .28); rect(img, x, y - px * .98, x + (w + px * .34) * k, y + px * .24, PLATE, 1.0 if u > 0 else 0)
            if u > .06: text(img, tx, x + px * .17, y, px, "j", INK, 1, .01, u=u - .06, cps=cps * 2)
            x += w + px * .46
        else:
            text(img, tx, x, y, px, "j", WHITE, 1, .01, u=u, cps=cps); x += w + px * .16
        u -= len(tx) / cps * .7


def shade(img, y0, y1, al, soft=120):
    if TH: return ch.shade(img, y0, y1, al, soft)
    y = np.arange(H, dtype=F); m = np.clip((y - y0 + soft) / soft, 0, 1) * np.clip((y1 + soft - y) / soft, 0, 1)
    img *= 1 - (m * m * (3 - 2 * m))[:, None, None] * al


def bracket(img, x0, y0, x1, y1, col, al, n=26, w=3):
    for x, sx in ((x0, 1), (x1, -1)):
        for y, sy in ((y0, 1), (y1, -1)): line(img, (x, y), (x + sx * n, y), w, col, al); line(img, (x, y), (x, y + sy * n), w, col, al)


# ---------------------------------------------------------------- 画面
def hud(img, t, i, c, nm):
    if TH: return ch.hud(img, t, i, c, nm)
    X0, X1 = 60, 1020; b = t / BEAT; u0 = 9 if t < 1 else 9
    ph = shot(t)[1]; shade(img, -200, 380 + 160 * ph, .50 + .12 * ph, 200); shade(img, 1600, 2200, .38, 150)
    P = D["pref"]
    text(img, f"PREF.{P['code']}", X0, 262, 26, "m", GREY); text(img, P["en"], X0 - 3, 326, 70, "s", HEAD)
    text(img, P["city"] + " / JP", X0, 368, 26, "m", GREY)
    # 右上: コマ番号・場面・座標。日付は出さない（年表と概要の行にあり、情報の時点は最後の出典の欄に出す）。左の県名と高さを揃える
    text(img, f"FR {i:06d} / {NF:06d}", X1, 262, 26, "m", GREY, align="r")
    no = [k for k, _ in D["agenda"]]; k = no.index(nm) + 1 if nm in no else 0
    lab = {**dict(hook="OVERVIEW", id="IDENTIFY", form="GEOMETRY", log="TIMELINE", split="ISSUE", method="METHOD", court="COURT", last="OPEN QUESTION"), **D.get("labels", {})}[nm]
    uu = t - SC[nm][0] if t > .5 else 9
    text(img, f"{k:02d}/{len(no):02d} {lab}" if k else lab, X1, 320, 30, "s", ORG, align="r", u=uu, seed=2)
    text(img, f"{D['obj']['lat']:.4f} N {D['obj']['lon']:.4f} E", X1, 368, 26, "m", DIM, align="r")
    text(img, f"HDG {c['hdg'] if c['hdg'] < 359.95 else 0:05.1f}", X1, 404, 26, "m", DIM, align="r")
    if nm in ("hook", "last", "court"): text(img, f"BLDG {G['near']} IN 300 M" if "near" not in D else G["near"], X1, 440, 26, "m", DIM, align="r")
    # 左の高度計: 仮想カメラの高さ
    if nm in ("hook", "id", "log", "last"):
        top = 1000 if c["alt"] > 330 else 200 if c["alt"] < 130 else 400; y0, y1 = 1380, 1070
        yp = y0 + (y1 - y0) * min(1.04, c["alt"] / top)
        for q in range(0, 5):
            y = y0 + (y1 - y0) * q / 4
            if c["alt"] >= 9990 or -14 < yp - y < 44 or X and nm == "last" and q == 0: continue
            line(img, (X0 - 22, y), (X0 - 6, y), 2, GREY, .8); text(img, f"{int(top * q / 4)}" if q else "0 GL", X0, y + 8, 22, "m", GREY, .85)
        y = yp; line(img, (X0 - 26, y), (X0 + 62, y), 3, ORG); text(img, f"ALT {c['alt']:06.1f} M" if c["alt"] < 9990 else f"ALT {c['alt'] / 1000:,.0f} KM", X0, y - 12, 24, "m", ORG)
    # 左下: 進行表
    if ph < .3 and nm not in ("last", "log", "court") and not (nm == "form" and t - SC["form"][0] > (.26 if X else .45)):
        y = 1540; text(img, "BRIEFING", X0, y - 6, 24, "m", GREY); line(img, (X0, y + 8), (X0 + 420, y + 8), 1.4, GREY, .6)
        for q, (key, ja) in enumerate(D["agenda"]):
            cx, cy = X0 + (q % 2) * 226, y + 46 + (q // 2) * 40; now = key == nm; done = ORDER.index(key) < ORDER.index(nm)
            cc = ORG if now else (.40, .43, .47) if done else (.72, .75, .79)
            if now: rect(img, cx - 12, cy - 24, cx - 7, cy + 6, ORG)
            text(img, f"{q + 1:02d}", cx, cy, 26, "s", cc); text(img, ja, cx + 50, cy, 27, "k", cc)


VO = json.load(open(os.path.join(HERE, PL["talk"]), encoding="utf-8")); _e = os.path.join(HERE, "vo_env.json"); ENV = json.load(open(_e)) if os.path.exists(_e) else {}


def caption(img, t):
    """掛け合いの字幕: 話者の札、声の波形、台詞。長い台詞は句点で2行。冒頭と締めは大きな文字が台詞なので、札と波形だけ。cap は字幕を出す時刻の指定（場面の切り替わりをまたぐ行）"""
    for n, l in enumerate(VO["lines"]):
        nx = VO["lines"][n + 1]["start"] if n + 1 < len(VO["lines"]) else DUR; a, z = l.get("cap", l["start"] - .10), min(l["limit"] + .45, nx - .10)
        if not a <= t < z: continue
        who = l["id"][-1]; u = t - a; col = ORG if who == "M" else SOFT2; tag = VO["roles"][who]["tag"]; rows = [l["say"]]
        if layout(l["say"], "k", 46, 0)[1] > 790: q = l["say"].index("。") + 1; rows = [l["say"][:q], l["say"][q:]]
        y = l.get("y") or dict(log=1610, court=1650).get(scene(t), 1462); big = scene(l["start"]) in ("hook", "last"); y0 = y - 62 * (len(rows) - 1); k = eo(u / .20); w = max(layout(r, "k", 46, 0)[1] for r in rows) + 52
        if big: y0 = y
        else: rect(img, 60, y0 - 58, 60 + w * k, y + 24, BOX, .93); rect(img, 60, y0 - 58, 66, y + 24, col)
        tw = layout(tag, "s", 25, 0)[1] + 28; rect(img, 60, y0 - 98, 60 + tw * k, y0 - 62, col); text(img, tag, 74, y0 - 71, 25, "s", INK, u=u + .1)
        e = ENV.get(l["id"], []); j = int((t - l["start"]) * 30)
        for b in range(26):                                               # いま鳴っている声の波形（右端が現在）
            v = e[j - 25 + b] if 0 <= j - 25 + b < len(e) else 0; h = 2 + 15 * min(1, v / 1.5); x = 60 + tw + 14 + b * 8; rect(img, x, y0 - 80 - h, x + 4, y0 - 80 + h, col, (.30 + .70 * b / 25) * k)
        for r, tx in enumerate([] if big else rows): text(img, tx, 86, y0 + r * 62, 46, "k", WHITE, u=u - .06 - r * .25, cps=34)


def dim(img, a, b, col=ORG, w=3.5, k=1.0, tick=20):
    m = (a + b) / 2; a, b = m + (a - m) * k, m + (b - m) * k; d = b[:2] - a[:2]; n = np.array([-d[1], d[0]]) / (np.hypot(*d) + 1e-6)
    line(img, a, b, w, col)
    for q in (a, b): line(img, q[:2] - n * tick, q[:2] + n * tick, w, col)


def ship_box(c):
    v = np.array(X.BOX if X else [(x, y, z) for x in (-37, 37) for y in (-29, 29) for z in (0, 20)], F); p = proj(v, c)
    return p[:, 0].min() - 16, p[:, 1].min() - 16, p[:, 0].max() + 16, p[:, 1].max() + 16


def overlay(img, t, i, c, nm):
    if TH and nm == "log": tx_ = ch.timeline(img, t)
    hud(img, t, i, c, nm); a = t - SC[nm][0]; P = lambda *p: proj(np.array(p, F), c)
    if nm == "hook":
        shade(img, 600, 900, .58, 150); h = D["hook"]
        plates(img, h["a"], 60, 690, 88, 9 if t < 2 * BAR else 0); plates(img, h["b"], 60, 822, 88, 9)
        if a > 4 * BEAT: plates(img, h["c"], 60, 954, 72, a - 4 * BEAT)
        x0, y0, x1, y1 = ship_box(c); e = eo((a % BAR) / .35); g = 60 * (1 - e) if t > .3 else 0
        bracket(img, x0 - g, y0 - g, x1 + g, y1 + g, ORG, 1.0, min(26, (x1 - x0) * .3) if OPEN == "japan" else 26, 4 if TH else 3)
        if TH: rect(img, x1 + 10, y0 - 6, x1 + 152, y0 + 26, ORG)
        w = layout("SUBJECT", "s", 24, 0)[1]; r = x1 + 12 + w <= 1018 or EP != "hashima"; (c["alt"] > 9990 or OPEN == "japan" and t < CUTS[0][1] * BEAT) and rect(img, x1 + 4 if r else x1 - w - 8, y0 - 10 if r else y0 - 40, x1 + 20 + w if r else x1 + 8, y0 + 28 if r else y0 - 2, INK, .72); text(img, "SUBJECT", x1 + (18 if TH else 12) if r else x1, y0 + 18 if r else y0 - 12, 24, "s", INK if TH else ORG, align="l" if r else "r")
    if nm == "id": a -= 2 * BEAT
    if nm == "id" and a > 0:
        d = D["id"]; shade(img, 560, 900, .42, 130)
        text(img, d["tag"], 60, 612, 44, "j", SOFT, u=a - .1, cps=30); plates(img, [[d["name"], 1]], 60, 742, 112, a - .1)
        for r, (k, v) in enumerate(d["rows"]):
            y = 826 + r * 58; u = a - .38 - r * .11
            text(img, k, 62, y, 32, "j", HEAD if TH else ORG, u=u); text(img, v, 166, y, 40, "k", WHITE, u=u - .05, cps=40)
        if TH:                                                            # いま見た4枚を、記録の帯として残す
            for r, q in enumerate(D["look"]["photos"][1]["steps"]): ch.window(img, 60 + r * 212, 1556, 200, 118, q["src"], 0, 0, 95, q["by"].split()[0], None, a - .5 - r * BEAT / 2, zoom_=.25)
    if nm == "form":
        j = min(2, int(a / BAR + 1e-6)); u = a - j * BAR; d = D["form"][j]; e = lambda dl, n=.6: eo((u - dl) / n)
        if TH and j == 2: ch.compass(img, c, u)
        text(img, d["k"], 62, 612, 50, "j", HEAD if TH else ORG, u=u, cps=30); x = 60
        if d["pre"]: x += text(img, d["pre"], x, 800, 58, "j", WHITE, u=u) + 14
        v = float(d["num"]) * min(1, e(.02, .7) * 1.0005); show = lambda q: f"{q:.1f}" if "." in d["num"] else f"{round(q):,}"; text(img, show(v), x, 800, 196, "n", WHITE); w = layout(show(float(d["num"])), "n", 196, 0.0)[1]
        text(img, d["unit"], x + w + 26, 800, 84, "s" if d["unit"].isascii() else "j", WHITE, u=u)
        if X: X.form(img, t, c, j, u, P)
        elif j == 0:
            dim(img, P(-36.4, 0, 25), P(36.4, 0, 25), k=e(.05, .8)); q0, q1 = P(41, 0, 0), P(41, 0, 19.9); dim(img, q0, q1, SOFT, 2.5, e(.4), 12)
            text(img, "19.9 m", q0[0] + 16, q0[1] + 46, 34, "n", SOFT, align="r", u=u - .5)
            for sx in (-1, 1): q = P(sx * sp.CX, 0, 0); line(img, q, q + np.array([0, 60, 0]), 2, GREY, e(.5))
            dim(img, P(-sp.CX, 0, 0) + np.array([0, 60, 0]), P(sp.CX, 0, 0) + np.array([0, 60, 0]), SOFT, 2.5, e(.6), 12)
            text(img, "SPAN 39.8 m", 540, P(0, 0, 0)[1] + 108, 34, "n", SOFT, align="c", u=u - .7)
        if j == 1 and not X:
            s = np.linspace(sp.CX / 34.4, 1, 24); s = s[: max(2, int(24 * e(.1, .8)))]; q = proj(sp.hull(s, 0, -1) - np.array([0, 2.2, 1.6]), c)
            for m in range(len(q) - 1): line(img, q[m], q[m + 1], 5, ORG)
            for m in (0, -1): line(img, q[m][:2] - [0, 20], q[m][:2] + [0, 20], 4, ORG)
        if j == 2 and not X:
            for n, (sx, sy) in enumerate(((-1, -1), (1, -1), (1, 1), (-1, 1))):
                q = P(sx * (sp.CX + 9.5), sy * (20 if TH else 28), 0); k = u - .08 - n * BEAT * .5
                if k > 0: text(img, str(n + 1), q[0], q[1] + 26, 72, "n", WHITE, align="c")
    if nm == "log":
        shade(img, 560, 1000, .50 if TH else .60, 120); cur = max([n for n, e in enumerate(D["log"]) if a >= e["beat"] * BEAT - .02] + [0])
        for n, e in enumerate(D["log"]):
            u = a - e["beat"] * BEAT; y = 620 + n * 76
            if u < -.02: continue
            hot = n == cur; al = 1.0 if hot else .62
            if hot: rect(img, 60, y - 48, 60 + 960 * eo(u / .25), y + 18, HOT, .85); rect(img, 60, y - 48, 66, y + 18, ORG)
            text(img, e["d"], 84, y - 1, 34, "n", (HEAD if TH else ORG) if hot else WHITE, al, u=u + .02, cps=60, seed=n); text(img, e["t"], 284, y, 43, "k", WHITE, al, u=u - .04, cps=48)
        if TH: ch.timeruler(img, t, tx_)
        if X: X.log(img, t, a, c, P)
    if nm == "split":
        shade(img, 560, 900, .5, 120); d = D["split"]; plates(img, [[d["head"], 0]], 60, 636, 82, a)
        for x, q, col, dl in ((60, d["a"], ICE, 1.4), (556, d["b"], SAND, 3.4)):
            u = a - dl * BEAT
            if u <= 0: continue
            rect(img, x, 682, x + (layout(q["name"], "j", 44, 0)[1] + 32) * eo(u / .25), 744, col); text(img, q["name"], x + 16, 730, 44, "j", INK, u=u)
            for r, tx in enumerate(q["t"]): text(img, tx, x, 806 + r * 60, 45, "k", WHITE, u=u - .15 - r * .16, cps=40)
        text(img, d["note"], 60, 992, 34, "k", DIM, u=a - 6 * BEAT)
        q = P(0, 0, 9)[0]; line(img, (q, 1016), (q, 1016 + 330 * eo(a / .6)), 2, WHITE, .55)
    if nm == "method":
        shade(img, 560, 800, .5, 120); d = D["method"]; acc = tuple(ch.pal(nm, "accent")) if TH and ch.pal(nm, "accent") is not None else ORG; plates(img, [[d["head"], 0]], 60, 636, 82, a)
        for r, (k, v) in enumerate(d["rows"]):
            y = 712 + r * 62; u = a - BEAT * (5 + r * 2); w = layout(k, "j", 36, 0)[1]; text(img, k, 62, y, 36, "j", acc, u=u); text(img, v, 262, y, 44, "k", WHITE, u=u - .05)
        if X: X.method(img, a, c, P)
    if nm == "method" and not X:
        q = P(*(sp.hull(.72, .60, -1) - np.array([0, .3, 0]))); u = a - BEAT * 1.2
        if u > 0:
            e = np.array([q[0] - 70, 868]); line(img, q, q[:2] + (e - q[:2]) * eo(u / .3), 2.5, acc); text(img, d["rod"], min(e[0] + 20, 1010), 852, 36, "j", acc, align="r", u=u - .15)
        q = P(27, -13, 3.0); u = a - BAR * 1.2
        if u > 0:
            e = np.array([q[0] - 40, 1352]); line(img, q, q[:2] + (e - q[:2]) * eo(u / .3), 2.5, ICE); text(img, d["sup"], 900, 1386, 34, "j", ICE, align="r", u=u - .15)
    if nm == "court":
        shade(img, 560, 800, .45, 140); d = D["court"]; ct = G["court"]; A, B = np.array([0, 0, 0], F), np.array([ct[0], ct[1], 0], F)
        k = min(1.0, rl.reach(a)); S = A + (B - A) * np.linspace(0, k, 30)[:, None]; S = X.arc(S, np.linspace(0, k, 30)) if hasattr(X, "arc") else S; q = proj(S, c)
        for m in range(len(q) - 1):
            if m % 2 == 0:
                if TH: line(img, q[m], q[m + 1], 10, INK, .75)
                line(img, q[m], q[m + 1], 5 if TH else 4, ORG)
        pa, pb = P(0, 0, 20), P(ct[0], ct[1], 0) if not hasattr(X, "arc") else q[-1]
        if not TH: rect(img, pa[0] + 24, pa[1] + 4, pa[0] + 34 + layout(d["from"], "j", 38, 0)[1] + 12, pa[1] + 54, INK, .72 * float(ss(a, 1.75, 2.1)))      # 明るい金属の上でも読めるように
        text(img, d["from"], pa[0] + 34, pa[1] + 40, 38, "j", WHITE, u=a - .5)
        if k > .98:
            u = a - 1.75; r = 16 + 40 * (1 - eo(u / .4)); bracket(img, pb[0] - r, pb[1] - r, pb[0] + r, pb[1] + r, ORG, 1, 12, 3); text(img, d["to"], pb[0] + 34, pb[1] + 12, 38, "j", WHITE, u=u)
            m = q[len(q) // 2]; rect(img, m[0] + 14, m[1] - 32, m[0] + 176, m[1] + 12, INK, .72 * min(1, max(0, u) * 4)); text(img, f"{math.hypot(*ct) / 1000:.2f} km" if math.hypot(*ct) > 500 else f"{math.hypot(*ct):.0f} m", m[0] + 24, m[1], 30, "n", ORG, u=u - .1)
        if TH:                                                            # 二つの地点を実際の写真で
            ch.window(img, 60, 950, 250, 176, ["photo_now"], float(ct[0]), float(ct[1]), 85, d["to"], "2021年度 国土地理院", a - 1.9, pb, .2); ch.window(img, 60, 1260, 250, 176, ["photo_now", "photo_now_c"], 0, 0, 85, d["from"], "2021年度 国土地理院", a - .55, P(0, 0, 0), .2)
        u = a - BAR
        text(img, d["k"], 62, 616, 46, "j", HEAD if TH else ORG, u=u, cps=34); text(img, d["date"], 56, 762, fit(d["date"], "n", 156, 900), "n", WHITE, u=u - .08, cps=26, seed=5); "unit" in d and text(img, d["unit"], 56 + layout(d["date"], "n", 156, 0)[1] + 24, 762, 84, "j", WHITE, u=u - .3); text(img, d["note"], 62, 834, 36, "k", SOFT, u=u - BAR * .9)
    if nm == "last":
        d = D["last"]; shade(img, 560, 800, .5, 130)
        plates(img, [[d["a"], 1]], 60, 690, fit(d["a"], "j", 96, 890), a - .1); text(img, d["q"], 64, 802, 60, "j", WHITE, u=a - 4 * BEAT, cps=26); u = a - 2 * BEAT
        shade(img, 1390, 2200, .62 * min(1, max(0, u) * 2), 130); text(img, f"SOURCE  AS OF {D['as_of']}", 60, 1398, 25, "n", ORG, u=u)
        for r, tx in enumerate(d["src"]): text(img, tx, 60, 1440 + r * 39, fit(tx, "k", 27, 838), "k", SOFT2, u=u - .1 - r * .08, cps=80)
    p, al = shot(t)
    if p and al > .5:
        if p.get("big"): shade(img, 660, 830, .42, 90)
        y = 930 if nm == "hook" else 640; q = p["by"]; w = layout(p["tag"], "s", 27, 0)[1] + 30
        rect(img, 60, y - 32, 60 + w, y + 12, PLATE); text(img, p["tag"], 75, y, 27, "s", INK); rect(img, 60 + w, y - 32, 60 + w + layout(q, "k", 27, 0)[1] + 32, y + 12, INK, .82); text(img, q, 60 + w + 16, y, 27, "k", WHITE)
        if p.get("big"): text(img, p["big"], 56, 812, fit(p["big"], "n", 170, 900), "n", WHITE)
        if nm == "id": x0, y0, x1, y1 = ship_box(c); bracket(img, x0 - 26, y0 - 26, x1 + 26, y1 + 26, ORG, 1.0, 34, 4)
    caption(img, t)
    if t > DUR - .35: img *= .15 + .85 * max(0, (DUR - t) / .35)


def frame(i):
    t = i / FPS; img, c, nm = render3d(t)
    if OPEN == "japan" and t < CUTS[0][1] * BEAT: img = zm.blur(img, [cam(min(max(0, t + q / FPS), CUTS[0][1] * BEAT - 1e-4)) for q in (-.30, -.15, 0, .15, .30)], c, L, i)      # 降りている間だけ、動きのぶれ
    img = np.ascontiguousarray(post(img, t, i)); overlay(img, t, i, c, nm)
    return Image.fromarray((np.clip(img, 0, 1) * 255 + .5).astype(np.uint8))


def work(a):
    frame(a[0]).save(a[1], quality=95, subsampling=0); return a[0]


def encode(out, wav, dst):
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", f"{out}/frames/%05d.jpg", "-i", wav, "-vf", "scale=out_color_matrix=bt709:out_range=tv",
           "-c:v", "libx264", "-preset", "medium", "-crf", "23", "-maxrate", "9M", "-bufsize", "18M", "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
           "-c:a", "aac", "-b:a", "256k", "-shortest", "-movflags", "+faststart", dst]
    subprocess.run(cmd, check=True)


def events():
    """画面で起きた出来事を時刻つきで書き出す（sfx_add.py が効果音に使う）。文字・板・寸法線は実際の描画命令から、線と粒は形の計算から拾う"""
    init(); g, out, seen, now, cnt = globals(), [], set(), [0.0], {}; keep = {k: g[k] for k in ("text", "rect", "line", "shade", "bracket", "caption", "plates", "dim")}
    pan = lambda x: round(float(np.clip((x - W / 2) / (W / 2), -1, 1)), 2)

    def put(k, t0, key, **v):
        q = (k,) + (key if key[0] == "cut" else (round(t0, 2),) + key)
        if q not in seen: seen.add(q); out.append(dict(k=k, t=round(t0, 3), **v))

    def text_(img, txt, x, y, px, k="m", col=WHITE, al=1.0, tr=0.0, align="l", u=9.0, cps=60.0, seed=0):
        w = layout(txt, k, px, tr)[1]; x0 = x - w if align == "r" else x - w / 2 if align == "c" else x
        if 0 < u < 5 and al > .003 and now[0] - u > .02: put("type" if k in "jk" else "decode", now[0] - u, (txt,), n=sum(ch not in " 　" for ch in txt), cps=cps, px=px, pan=pan(x0 + w / 2))
        if k == "n" and px == 196 and cnt.get("v") != txt: cnt["v"] = txt; put("count", now[0], (txt,), v=float(txt), pan=pan(x + w / 2))      # 数え上がる数字: 表示が変わったコマごと
        return w

    def plates_(img, parts, x, y, px, u, cps=34.0):
        for tx, inv in parts:
            if inv and 0 < u < 5 and now[0] - u > .02: put("plate", now[0] - u, (tx,), px=px, pan=pan(x + 200))
            u -= len(tx) / cps * .7
        keep["plates"](img, parts, x, y, px, u + sum(len(q[0]) for q in parts) / cps * .7, cps)

    def dim_(img, a, b, col=ORG, w=3.5, k=1.0, tick=20):
        if 0 < k < .999: put("dim", now[0], ("cut", int(cut_at(now[0])[0]), w, round((a[0] + b[0] - W) / W)), pan=pan((a[0] + b[0]) / 2), len=round(float(np.hypot(*(b[:2] - a[:2])) / W), 2))

    g.update(text=text_, plates=plates_, dim=dim_, rect=lambda *a, **k: None, line=lambda *a, **k: None, shade=lambda *a, **k: None, bracket=lambda *a, **k: None, caption=lambda *a, **k: None); z = np.zeros((4, 4, 3), F)
    for i in range(NF): now[0] = i / FPS; nm = scene(now[0]); overlay(z, now[0], i, cam(now[0]), nm)
    g.update(keep); s = G["ship"]; mid = s.seg.mean(1)
    for q, *_ in CUTS:
        if shot(q * BEAT + .01)[1] < .5 and scene(q * BEAT) != "form": out.append(dict(k="assemble", t=round(q * BEAT, 3), len=.28))        # カット直後、散らばった線が揃う
    for t0, a in HITS:
        if g_ring(t0): out.append(dict(k="ring", t=round(t0, 3), a=a))
    # 船が長手方向に描き上がる: 線の本数の分布
    h, _ = np.histogram(mid[~np.isin(s.kind, (sp.ROD, sp.SUPPORT, sp.FLOOR)), 0], np.linspace(-38, 38, 41)); out.append(dict(k="trace", t=round(SC["id"][0] + 2 * BEAT, 3), len=round(76 / 80 * 1.5, 3), d=[round(float(v), 3) for v in h / h.max()]))
    # 支えが下から組み上がる
    a = np.linspace(BAR, BAR * 1.9, 41); z0 = mid[s.kind == sp.SUPPORT, 2]; h = np.diff([(z0 < float(ss(v, BAR, BAR * 1.9)) * 14).sum() for v in a]); out.append(dict(k="rise", t=round(SC["method"][0] + BAR, 3), len=round(BAR * .9, 3), d=[round(float(v), 3) for v in h / max(1, h.max())]))
    # 鋼棒を中央から両端へ流れる光
    out += [dict(k="pulse", t=round(SC["method"][0] + m / 1.1, 3), len=round(36 / 15 / 1.1, 3)) for m in range(1, int(3 * BAR * 1.1) - 1)]
    # 裁判所への点線
    v = np.linspace(0, 1.75, 700); k = np.array([min(1.0, rl.reach(q)) for q in v]); out += [dict(k="dash", t=round(SC["court"][0] + float(v[np.searchsorted(k, min(.999, (m + .5) / 15))]), 3), i=m) for m in range(15)]
    # 粒: 速さ・浮き・着地の量・画面での広がりを 1/60 秒ごとに
    r = np.random.default_rng(5); FR = 60
    for e in D["look"]["grains"]:
        t0 = e["beat"] * BEAT; n = int({"form": 1.9, "burst": 2.3}.get(e["kind"], DUR - t0) * FR); rec = dict(k="grains", kind=e["kind"], t=round(t0, 3), fps=FR)
        for w in ("c", "s"):
            N_ = len(lk.Q[w]["T"]); near = np.flatnonzero(lk.Q[w]["r"] < 420); sel = np.sort(r.choice(near, 2500, replace=False)); T_ = lk.Q[w]["T"][sel]; last = None; sp_, up_, ln, px, sd = [], [], [], [], []
            for j in range(n + 1):
                P, _, al = lk.place(e["kind"], w, j / FR, sel); d = np.linalg.norm(P - T_, axis=1)
                if last is not None:
                    c = cam(min(DUR - .01, t0 + j / FR)); q = proj(P, c); ok = (q[:, 2] > 5) & (q[:, 0] > 0) & (q[:, 0] < W); v = np.linalg.norm(P - last[0], axis=1) * FR
                    sp_.append(float((v * al).mean())); up_.append(float(np.median(d))); ln.append(float(((last[1] > .6) & (d <= .6)).mean())); px.append(float((q[ok, 0].mean() - W / 2) / (W / 2)) if ok.any() else 0); sd.append(float(q[ok, 0].std() / (W / 2)) if ok.any() else 0)
                last = (P, d)
            rec[w] = {k: [round(float(x), 3) for x in v] for k, v in dict(speed=sp_, lift=up_, land=ln, pan=px, wide=sd).items()}
        out.append(rec)
    return sorted(out, key=lambda e: e["t"])


def g_ring(t): return scene(min(t, DUR - .01)) != "form" and shot(t + .3)[1] < .5


if X: X.bind(globals())
if __name__ == "__main__":
    from multiprocessing import Pool
    cmd, out = sys.argv[1], sys.argv[2]
    if cmd == "cams":                                                     # metal.py に渡すカメラ
        json.dump([{k: (v.tolist() if hasattr(v, "tolist") else float(v)) for k, v in cam(i / FPS).items() if k in ("eye", "M", "cy", "foc", "dist")} for i in range(NF)], open(out, "w"))
    elif cmd == "events":
        ev = events(); json.dump(ev, open(out, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":")); from collections import Counter; print(Counter(e["k"] for e in ev), os.path.getsize(out), "bytes")
    elif cmd == "still":
        t0 = time.time(); init(); t1 = time.time(); frame(int(round(float(sys.argv[3]) * FPS))).save(out); print(f"init {t1 - t0:.1f}s frame {time.time() - t1:.2f}s")
    elif cmd == "sheet":
        ts = [float(x) for x in sys.argv[3:]]; d = out + ".d"; os.makedirs(d, exist_ok=True)
        with Pool(4) as p: p.map(work, [(min(NF - 1, int(round(x * FPS))), f"{d}/{n}.jpg") for n, x in enumerate(ts)], chunksize=1)
        w, h, cols = 480, 853, min(4, len(ts)); sh = Image.new("RGB", (w * cols, h * -(-len(ts) // cols)))
        for n in range(len(ts)): sh.paste(Image.open(f"{d}/{n}.jpg").resize((w, h), Image.LANCZOS), ((n % cols) * w, (n // cols) * h))
        sh.save(out, quality=90); print("sheet", sh.size)
    elif cmd == "render":
        jobs = int(sys.argv[sys.argv.index("--jobs") + 1]) if "--jobs" in sys.argv else 4
        if not os.path.exists(f"{out}/mix.wav"): sys.exit(f"音がありません: {out}/mix.wav を置いてから描いてください")      # 全コマ描いたあとで変換に失敗しないように
        fr = os.path.join(out, "frames"); os.makedirs(fr, exist_ok=True); t0 = time.time(); todo = range(NF)
        if "--scenes" in sys.argv:
            ks = sys.argv[sys.argv.index("--scenes") + 1].split(","); todo = [i for i in todo if scene(i / FPS) in ks]
        if "--metal" in sys.argv: todo = [i for i in todo if steel(i / FPS)[0]]                # 金属の場面だけ描き直す（ほかのコマは frames/ に置いてあるものを使う）
        with Pool(jobs) as p:
            for q, _ in enumerate(p.imap_unordered(work, [(i, f"{fr}/{i:05d}.jpg") for i in todo], chunksize=4)):
                if q % 150 == 149: print(f"{q + 1}/{len(todo)} {(time.time() - t0) / (q + 1):.2f}s/frame", flush=True)
        encode(out, f"{out}/mix.wav", f"{out}/film.mp4"); print("done", f"{time.time() - t0:.0f}s", flush=True)
