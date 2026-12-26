#!/usr/bin/env python3
"""県ごとの時事ネタを、粒子の街の上で見せる縦型リール。第1弾: 船の体育館（香川県）。

  python3 film.py sheet  OUT.jpg 0.0 2.4 ...      指定秒の静止画を1枚に並べる
  python3 film.py still  OUT.png 9.0
  python3 film.py render OUT_DIR [--jobs 4] [--scenes history,now]   全コマ(または指定の場面) → mp4（score.py の音を載せる）
絵は時刻 t だけで決まる（どのコマからでも描き直せる）。
"""
import ctypes, json, math, os, subprocess, sys, time
from functools import lru_cache
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import gaussian_filter, zoom
import world as wd

HERE = os.path.dirname(os.path.abspath(__file__))
W, H, FPS, FOC = 1080, 1920, 30, 1500.0
F = np.float32
TOPIC = json.load(open(os.path.join(HERE, "topic_kagawa.json"), encoding="utf-8"))
BEAT = 60.0 / TOPIC["bpm"]
BAR = 4 * BEAT
SC, _b = {}, 0
for _k, _n in TOPIC["scenes"]:
    SC[_k] = (_b * BAR, (_b + _n) * BAR); _b += _n
DUR = _b * BAR
AMBER, WHITE, SKY, REDC = (1.0, .706, .329), (.96, .975, 1.0), (.50, .82, 1.0), (1.0, .36, .30)

L = ctypes.CDLL(os.path.join(HERE, "engine.so"))
fp = lambda a: a.ctypes.data_as(ctypes.POINTER(ctypes.c_float))


def ss(x, a=0.0, b=1.0):
    x = np.clip((x - a) / (b - a), 0, 1)
    return x * x * (3 - 2 * x)


def eo(x):                                                     # ease-out expo
    x = np.clip(x, 0, 1)
    return np.where(x >= 1, 1.0, 1 - 2.0 ** (-10 * x))


# ---------------------------------------------------------------- 拍 → 波
def build_waves():
    out = []
    for name, (a, b) in SC.items():
        n = int(round((b - a) / BEAT))
        for i in range(n):
            t = a + i * BEAT
            if i == 0:
                k = "hit"
            elif name in ("hook", "title", "last"):
                k = "big" if i % 4 == 0 else None
            elif name == "hard":
                k = "big" if i % 4 == 0 else ("kick" if i % 4 == 2 else None)
            else:
                k = "big" if i % 4 == 0 else "kick"
            if k:
                out.append(dict(t=t, k=k))
    prm = dict(hit=dict(c=175, A=17, p=.17, gl=.34, g=7.0, sA=9.0, sp=.13),
               big=dict(c=175, A=11, p=.11, gl=.26, g=4.2, sA=5.5, sp=.08),
               kick=dict(c=175, A=5, p=.05, gl=.16, g=1.5, sA=2.4, sp=.05))
    return [dict(w, **prm[w["k"]]) for w in out]


WAVES = build_waves()

# ---------------------------------------------------------------- カメラ（秒, 方位, 仰角, 距離, 注視点x, z, 画面上の中心y）
KEYS = [
    (0.00, 52, 27, 205, 0, 8, 1200), (3.75, 66, 21, 178, 0, 9, 1200),
    (4.70, 40, 8, 142, 0, 11, 1130), (7.50, 52, 7, 132, 0, 11, 1130),
    (8.10, 88, 7, 152, 0, 10, 1190), (9.25, 92, 7, 148, 0, 10, 1190),
    (9.95, 62, 4, 92, 17, 10, 1200), (11.10, 56, 4, 86, 18, 10, 1200),
    (11.85, 58, 23, 134, 0, 6, 1190), (13.12, 64, 21, 128, 0, 6, 1190),
    (14.20, 80, 17, 168, 0, 9, 1330), (22.50, 142, 21, 150, 0, 10, 1330),
    (23.50, 90, 17, 150, 0, 9, 1130), (28.12, 90, 20, 144, 0, 9, 1130),
    (29.10, 40, 5, 104, 14, 9, 1200), (33.75, 30, 7, 92, 17, 9, 1200),
    (34.80, 118, 27, 172, 0, 9, 1240), (39.37, 98, 21, 158, 0, 9, 1240),
    (40.60, 64, 5, 122, 0, 11, 1010), (45.00, 50, 9, 205, 0, 11, 1010)]


def cam(t):
    ks = KEYS
    i = max(0, min(len(ks) - 2, sum(1 for k in ks if k[0] <= t) - 1))
    a, b = ks[i], ks[i + 1]
    u = (t - a[0]) / (b[0] - a[0])
    fast = b[0] - a[0] < 1.3
    u = float(np.clip(u, 0, 1))
    if fast:
        u = u * u * u * (u * (6 * u - 15) + 10)
    az, el, di, tx, tz, cy = [p + (q - p) * u for p, q in zip(a[1:], b[1:])]
    for w in WAVES:                                              # 拍で少し寄る
        dt = t - w["t"]
        if 0 <= dt < .8 and w["k"] != "kick":
            di *= 1 - (.030 if w["k"] == "hit" else .013) * math.exp(-dt / .16) * min(1, dt / .03)
    az, el = math.radians(az), math.radians(el)
    tgt = np.array([tx, 0, tz], F)
    eye = tgt + di * np.array([math.cos(el) * math.cos(az), math.cos(el) * math.sin(az), math.sin(el)], F)
    f = (tgt - eye) / di
    r = np.cross(f, [0, 0, 1]); r /= np.linalg.norm(r)
    u_ = np.cross(r, f)
    return dict(eye=eye.astype(F), M=np.stack([r, u_, f]).astype(F), cy=cy, dist=di)


def proj(P, c):
    q = (P - c["eye"]) @ c["M"].T
    z = np.maximum(q[..., 2], .01)
    return np.stack([W / 2 + FOC * q[..., 0] / z, c["cy"] - FOC * q[..., 1] / z, q[..., 2]], -1).astype(F)


# ---------------------------------------------------------------- 世界の状態
G = {}


def init(k=1.0):
    if G:
        return
    rng = np.random.default_rng(11)
    G["ship"], G["env"] = s, e = wd.Ship(rng, k), wd.Env(rng, k)
    for o, n in ((s, s.n), (e, e.n)):
        o.h = rng.random(n).astype(F); o.amp = (.35 + .65 * rng.random(n)).astype(F)
        o.dl = (.09 * rng.random(n)).astype(F); o.rv = rng.normal(0, 1, (n, 3)).astype(F)
    s.cr = s.kind == wd.SEAT
    s.outd = s.nrm * .85 + np.array([0, 0, .55], F) + s.rv * .16
    e.dir = np.concatenate([e.pos[:, :2] / np.maximum(e.d, 1)[:, None] * .5, np.full((e.n, 1), .85, F)], 1) + e.rv * .14
    s.dc = np.abs(s.pos[:, 0]) * .9 + np.abs(s.pos[:, 2] - 6) * .5


def sea_mix(t, d):
    """0=街, 1=海。船から外へ、波面として切り替わる"""
    m = 0
    for T, sgn in ((SC["title"][0], 1), (SC["history"][0], -1), (SC["last"][0], 1)):
        m = m + sgn * ss((t - T - d / 260.0) / .85)
    return m


def env_gain(t):
    g = 1.0
    g -= .72 * float(ss(t, SC["form"][0] - .1, SC["form"][0] + .5) - ss(t, SC["history"][0] - .1, SC["history"][0] + .5))
    g -= .62 * float(ss(t, SC["sides"][0], SC["sides"][0] + .5) - ss(t, SC["now"][0] - .1, SC["now"][0] + .5))
    return g


SEA_Z = 2.3


def env_state(t):
    e = G["env"]
    dt_h = e.d
    m = sea_mix(t, dt_h).astype(F)
    x, y = e.sea[:, 0], e.sea[:, 1]
    sea_on = float(m.max()) > 0
    glow = np.zeros(e.n, F); lift = np.zeros(e.n, F); wz = np.zeros(e.n, F)
    dd = e.d * (1 - m) + e.ds * m
    for i, w in enumerate(WAVES):
        dt = t - w["t"]
        if dt <= 0 or dt > 3.4:
            continue
        tau = dt - dd / w["c"] - e.dl
        on = tau > 0
        ta = np.where(on, tau, 0)
        glow += np.where(on, np.exp(-ta / w["gl"]), 0) * w["g"]
        g = ta / .2 * np.exp(1 - ta / .2)
        part = ((e.h + i * .618034) % 1.0) < w["p"]
        lift = np.maximum(lift, np.where(part, w["A"] * g * e.amp, 0) * (1 - m))
        if sea_on:
            wz += np.where(on, w["A"] * .16 * np.sin(ta * 9.0) * np.exp(-ta / .5), 0) * m
    P = e.pos + e.dir * lift[:, None]
    eye = cam(t)["eye"]
    near = ss(np.hypot(e.pos[:, 0] - eye[0], e.pos[:, 1] - eye[1]), 22, 62).astype(F)
    P[:, 2] *= near
    bri = e.bri * (.25 + .75 * near)
    if sea_on:
        sz = (SEA_Z + .55 * np.sin(x * .085 + t * 1.25) + .42 * np.sin(y * .11 - t * 1.0 + x * .03)
              + .25 * np.sin((x + y) * .21 + t * 2.0)) + wz
        S = np.stack([x, y, sz], 1).astype(F)
        mm = m[:, None]
        P = P * (1 - mm) + S * mm
        P[:, 2] += 7 * np.sin(np.pi * m) * e.amp
        crest = np.clip((sz - SEA_Z) * .75 + .42, .06, 2.6)
        bri = bri * (1 - m) + crest * .95 * m
    return P.astype(F), bri * env_gain(t) * (1 + glow), glow


def kind_gain(t):
    """船の部位ごとの明るさ"""
    g = np.ones(12, F)
    a, b = SC["form"]
    seg = lambda i: float(ss(t, a + i * BAR - .05, a + i * BAR + .3) - ss(t, a + (i + 1) * BAR - .15, a + (i + 1) * BAR + .25))
    dim = seg(1) * .55 + seg(2) * .72
    g[[wd.HULL, wd.EDGE, wd.ROOF, wd.SOFFIT, wd.GLASS, wd.FLOOR]] *= 1 - dim
    g[wd.SOFFIT] += seg(1) * 1.4
    g[wd.COLUMN] *= 1 - .45 * seg(1); g[wd.COLUMN] += 2.4 * seg(2)
    h0, h1 = SC["hard"]
    on = float(ss(t, h0, h0 + .5) - ss(t, h1 - .2, h1 + .2))
    g[wd.ROD] = 2.4 * on
    g[wd.ROOF] += .9 * on
    g[[wd.HULL]] *= 1 - .45 * on
    k = float(ss(t, h0 + BAR * .75, h0 + BAR * 1.5) - ss(t, h1 - .2, h1 + .2))
    g[wd.SUPPORT] = k
    return g


T_DEMO = SC["history"][0] + 12 * BEAT                          # 「2026.4 解体工事はじまる」


def ship_state(t):
    s = G["ship"]
    disp = np.zeros(s.n, F); glow = np.zeros(s.n, F)
    for i, w in enumerate(WAVES):
        dt = t - w["t"]
        if dt <= 0 or dt > 2.4:
            continue
        tau = dt - s.dc / 95.0 - s.dl
        on = tau > 0
        ta = np.where(on, tau, 0)
        glow += np.where(on, np.exp(-ta / .30), 0) * dict(hit=1.0, big=.62, kick=.30)[w["k"]]
        g = ta / .17 * np.exp(1 - ta / .17)
        part = ((s.h + i * .618034) % 1.0) < w["sp"]
        disp = np.maximum(disp, np.where(part, w["sA"] * g * s.amp, 0))
    P = s.pos + s.outd * disp[:, None]
    kg = kind_gain(t)
    bri = s.bri * kg[s.kind] * (1 + glow)
    col = s.col.copy()
    xray = np.zeros(s.n, np.uint8)
    f0 = SC["form"][0] + 2 * BAR
    if f0 - .1 < t < SC["form"][1] + .2:
        xray[s.kind == wd.COLUMN] = 1
    # 鋼棒: 梁に沿って流れる光
    rod = s.kind == wd.ROD
    if kg[wd.ROD] > 0:
        ph = np.mod(np.abs(s.pos[rod, 0]) / 13.0 - t * 1.5 + s.pos[rod, 2] * .0, 1.0)
        bri[rod] = kg[wd.ROD] * (.25 + 1.6 * np.exp(-ph * 5.0))
    else:
        bri[rod] = 0
    # 支保工: 下から組み上がる仮の線。未着手なので点滅させて「検討中」に見せる
    sup = s.kind == wd.SUPPORT
    if kg[wd.SUPPORT] > 0:
        z = s.pos[sup, 2]
        blink = .55 + .45 * math.cos((t % (2 * BEAT)) / (2 * BEAT) * 2 * math.pi)
        dash = (np.mod(z * .9 + s.pos[sup, 1] * .9 + s.pos[sup, 0] * .9, 1.0) < .55)
        bri[sup] = dash * 1.05 * blink * (z < kg[wd.SUPPORT] * 13)
    else:
        bri[sup] = 0
    # 内装: 解体開始の拍で客席の粒が上へ抜ける。以後、本体の殻だけが残る
    seat = s.cr | (s.kind == wd.FLOOR)
    td = t - T_DEMO - s.h[seat] * .7
    pre = float(ss(t, T_DEMO - 3 * BEAT, T_DEMO - .1))
    go = np.clip(td, 0, 4)
    P[seat, 2] += 26 * go ** 1.35
    P[seat, :2] += s.rv[seat, :2] * go[:, None] * 5
    fade = np.exp(-go * 1.5)
    on_x = float(t < T_DEMO + 3.5)
    bri[seat] = s.bri[seat] * (.0 + 1.9 * pre * fade) * on_x
    xray[seat] = 1 if pre > 0 and on_x else 0
    # 争点の場面: 左右で色を分ける（どちらも同じ明るさ）。境目は拍で揺れる
    a, b = SC["sides"]
    k = float(ss(t, a, a + .45) - ss(t, b - .1, b + .35))
    if k > 0:
        ed = 3.2 * math.sin((t - a) / BEAT * math.pi / 2) * math.exp(-((t - a) % (2 * BEAT)) * .8)
        sd = ss(P[:, 0], ed - 1.0, ed + 1.0)[:, None]            # 画面左が +x になる向きから見ている
        two = np.array(AMBER, F) * (1 - sd) + np.array([.42, .74, 1.0], F) * sd
        lum = np.ones((s.n, 1), F)
        col = col * (1 - k) + two.astype(F) * lum * k
        seam = np.exp(-((P[:, 0] - ed) / .8) ** 2) * 1.6 * k
        bri = bri * (1 + seam)
    return P.astype(F), bri, col, xray


# ---------------------------------------------------------------- 描画
def render_linear(t, shutter=.5):
    init()
    s, e = G["ship"], G["env"]
    img, zbuf = np.zeros((H, W, 3), F), np.full((H, W), 1e9, F)
    c0, c1, cm = cam(t - shutter / FPS / 2), cam(t + shutter / FPS / 2), cam(t)
    # 面
    m = np.clip(sea_mix(t + .22, e.td) * 1.5, 0, 1) if t < SC["form"][0] or t > SC["now"][0] else np.clip(sea_mix(t - .25, e.td) * 1.2, 0, 1)
    near = ss(np.hypot(e.tcen[:, 0] - cm["eye"][0], e.tcen[:, 1] - cm["eye"][1]), 22, 62)   # カメラの目の前の家は低くする
    flat = (1 - m) ** 1.5 * near
    tri = e.tri.copy(); tri[..., 2] *= flat[:, None]
    tri = tri[flat > .04]
    if len(tri):
        n = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]); n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-9
        ctr = tri.mean(1); vd = cm["eye"] - ctr; dist = np.linalg.norm(vd, axis=1)
        n *= np.sign((n * vd).sum(1, keepdims=True))
        lit = np.clip(n @ np.array([.35, .45, .82], F), 0, 1) * .8 + .2
        col = (lit * np.exp(-dist / 210) * .026 * (.35 + .65 * env_gain(t)))[:, None] * np.array([.42, .62, 1.0], F)
        L.raster(len(tri), fp(np.ascontiguousarray(proj(tri, cm).reshape(-1, 9))), fp(np.ascontiguousarray(col.astype(F))), W, H, fp(img), fp(zbuf))
    tri = s.tri
    n = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]); n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-9
    vd = cm["eye"] - tri.mean(1); n *= np.sign((n * vd).sum(1, keepdims=True))
    lit = np.clip(n @ np.array([.30, .50, .80], F), 0, 1) * .85 + .15
    k = float(ss(t, SC["sides"][0], SC["sides"][0] + .45) - ss(t, SC["sides"][1] - .1, SC["sides"][1] + .35))
    base = s.tcol.copy()
    if k > 0:
        lu = base.mean(1, keepdims=True); left = (tri.mean(1)[:, :1] > 0)
        two = np.where(left, np.array([[.42, .74, 1.0]], F), np.array([AMBER], F)) * lu * 1.3
        base = base * (1 - k) + two * k
    kg = kind_gain(t)
    col = base * (lit * .24 * (.35 + .65 * min(1.0, float(kg[wd.EDGE]))))[:, None]
    L.raster(len(tri), fp(np.ascontiguousarray(proj(tri, cm).reshape(-1, 9))), fp(np.ascontiguousarray(col.astype(F))), W, H, fp(img), fp(zbuf))
    # 粒
    h = shutter / FPS / 2
    for kind in ("env", "ship"):
        if kind == "env":
            P0, b, gw = env_state(t - h); P1, _, _ = env_state(t + h)
            a_ = np.clip(gw * .34, 0, .92)[:, None]; col = wd.COOL * (1 - a_) + np.array([1.0, .62, .25], F) * a_; xr = np.zeros(e.n, np.uint8); sz = .085
        else:
            P0, b, col, xr = ship_state(t - h); P1 = ship_state(t + h)[0]; sz = .070
        p0, p1 = proj(P0, c0), proj(P1, c1)
        z = np.maximum(p0[:, 2], 1)
        coc = np.abs(1 / z - 1 / cm["dist"]) * 520
        rad = np.clip(sz * FOC / z, .75, 4.5) + coc
        att = np.clip(cm["dist"] / z, .25, 1.9) ** 1.1 * np.exp(-np.maximum(z - cm["dist"], 0) / 230)
        c = (col * (b * att)[:, None] * (.62 if kind == 'env' else .44)).astype(F)
        L.grains(len(P0), fp(np.ascontiguousarray(p0)), fp(np.ascontiguousarray(p1)), fp(np.ascontiguousarray(c)),
                 fp(np.ascontiguousarray(rad.astype(F))), xr.ctypes.data_as(ctypes.POINTER(ctypes.c_uint8)), W, H,
                 fp(img), fp(zbuf), ctypes.c_float(.9))
    f = 0.0
    for w in WAVES:
        dt = t - w["t"]
        if 0 <= dt < .5:
            f += dict(hit=.50, big=.30, kick=.13)[w["k"]] * math.exp(-dt / .09)
    return img * (1 + f), cm


@lru_cache(1)
def backdrop():
    y, x = np.mgrid[0:H, 0:W].astype(F)
    v = y / H
    top, bot = np.array([.0030, .0050, .0110], F), np.array([.0100, .0165, .0330], F)
    b = top + (bot - top) * (np.exp(-((v - .60) / .22) ** 2))[..., None]
    return b


@lru_cache(1)
def vignette():
    y, x = np.mgrid[0:H, 0:W].astype(F)
    return (1 - .42 * np.clip(((x / W - .5) / .62) ** 2 + ((y / H - .55) / .72) ** 2, 0, 1))[..., None]


def grade(lin, i):
    lin = lin + backdrop()
    sm = lin[: H // 4 * 4, : W // 4 * 4].reshape(H // 4, 4, W // 4, 4, 3).mean((1, 3))
    bl = np.zeros_like(sm)
    for sg, wt in ((1.4, .20), (5, .13), (18, .11)):
        bl += wt * np.stack([gaussian_filter(sm[..., q], sg) for q in range(3)], -1)
    bl = np.stack([zoom(bl[..., q], 4, order=1) for q in range(3)], -1)
    x = (lin + bl) * vignette()
    m = x.max(-1, keepdims=True) + 1e-6                          # 色相を保つトーンマップ。強い所だけ白へ
    y = 1 - np.exp(-1.35 * m)
    x = x / m * y
    x = x + (y - x) * (.42 * np.clip((m - 1.1) / 3.2, 0, 1))
    x = np.clip(x, 0, 1) ** (1 / 2.2)
    rng = np.random.default_rng(1000 + i)
    return (x + rng.normal(0, .010, (H, W, 1)).astype(F)).astype(F)


# ---------------------------------------------------------------- 文字
FN = {"b": "ZenKakuGothicNew_900Black.ttf", "m": "ZenKakuGothicNew_700Bold.ttf",
      "n": "BarlowCondensed_700Bold.ttf", "s": "BarlowCondensed_600SemiBold.ttf"}


@lru_cache(None)
def font(k, px):
    return ImageFont.truetype(os.path.join(HERE, "fonts", FN[k]), px)


@lru_cache(512)
def glyphs(txt, k, px, tr=0.0):
    """文字列 → アルファ(float)。約物の空きは詰める"""
    f = font(k, px); x, xs = 0.0, []
    for i, ch in enumerate(txt):
        adv = f.getlength(ch)
        if k in "bm" and ch in "「（":
            x -= px * (.42 if i else .46); xs.append(x); x += adv
        elif k in "bm" and ch in "」、。）" and i < len(txt) - 1:
            xs.append(x); x += adv - px * .40
        elif ch == "　":
            xs.append(x); x += adv * .5
        else:
            xs.append(x); x += adv
        x += tr * px
    asc, desc = f.getmetrics()
    pad = 8
    im = Image.new("L", (int(x) + pad * 2 + 4, asc + desc + pad * 2), 0)
    d = ImageDraw.Draw(im)
    for ch, xx in zip(txt, xs):
        d.text((pad + xx, pad), ch, fill=255, font=f)
    return np.asarray(im, F) / 255.0, pad, asc


def put(img, txt, x, y, px, k="b", col=WHITE, al=1.0, tr=0.0, align="l", wipe=1.0, dy=0.0):
    """y はベースライン。wipe<1 で下からせり上がる(マスクつき)"""
    if al <= .003 or wipe <= .003:
        return 0
    g, pad, asc = glyphs(txt, k, px, tr)
    gw = g.shape[1] - 2 * pad
    x0 = int(round(x - (gw if align == "r" else gw / 2 if align == "c" else 0))) - pad
    off = int(round((1 - wipe) * px * 1.05))
    y0 = int(round(y + dy)) - asc - pad
    a = g
    if off:
        a = np.zeros_like(g)
        if off < g.shape[0]:
            a[off:] = g[: g.shape[0] - off]
    ya, yb, xa, xb = max(0, y0), min(H, y0 + g.shape[0]), max(0, x0), min(W, x0 + g.shape[1])
    if ya >= yb or xa >= xb:
        return gw
    A = a[ya - y0: yb - y0, xa - x0: xb - x0, None] * al
    img[ya:yb, xa:xb] += (np.array(col, F) - img[ya:yb, xa:xb]) * A
    return gw


def line(img, a, b, w, col, al):
    if al > .003:
        c = np.array(col, F)
        L.aaline(*(ctypes.c_float(float(v)) for v in (a[0], a[1], b[0], b[1], w)), fp(c), ctypes.c_float(al), W, H, fp(img))


@lru_cache(64)
def scrim_mask(y0, y1, soft):
    y = np.arange(H, dtype=F)
    m = np.clip((y - y0 + soft) / soft, 0, 1) * np.clip((y1 + soft - y) / soft, 0, 1)
    return (m * m * (3 - 2 * m))[:, None, None]


def scrim(img, y0, y1, al, soft=300):
    img *= 1 - scrim_mask(y0, y1, soft) * al


class S:
    """場面の中での経過秒 → 出入りの係数"""
    def __init__(self, t, name):
        self.a, self.b = SC[name]; self.t = t; self.u = t - self.a
        self.live = self.a - .02 <= t < self.b

    def i(self, d=0.0, n=.5):
        return float(eo((self.u - d) / n))

    def out(self, n=.2):
        return float(np.clip((self.b - self.t) / n, 0, 1))


def overlay(img, t, c):
    D = TOPIC
    s = S(t, "hook")
    if s.live:
        o = s.out(); d = D["hook"]
        scrim(img, -400, 820, .50 * o)
        put(img, d["kicker"], 102, 330, 42, "m", AMBER, o, .04)
        put(img, d["a"][0], 100, 450, 92, "b", WHITE, o)
        put(img, d["a"][1], 100, 566, 92, "b", WHITE, o)
        put(img, d["b"][0], 100, 706, 92, "b", AMBER, o, wipe=s.i(4 * BEAT - .06))
        put(img, d["b"][1], 100, 822, 92, "b", AMBER, o, wipe=s.i(4 * BEAT + .04))
    s = S(t, "title")
    if s.live:
        o = s.out(); d = D["title"]
        scrim(img, -400, 660, .42 * o)
        put(img, d["sub"], 104, 366, 56, "m", WHITE, o, .03, wipe=s.i(.22))
        put(img, d["main"], 96, 540, 176, "b", AMBER, o, wipe=s.i(.05, .6))
        line(img, (104, 590), (104 + 872 * s.i(.35, .8), 590), 3, WHITE, .75 * o)
        put(img, d["meta"], 104, 660, 46, "m", WHITE, o, .02, wipe=s.i(.5))
    s = S(t, "form")
    if s.live:
        j = min(2, int(s.u / BAR + 1e-6)); u = s.u - j * BAR; d = D["form"][j]
        i = lambda dl=0., n=.45: float(eo((u - dl) / n))
        o = min(1.0, float(np.clip((BAR - u) / .14, 0, 1)))
        scrim(img, -400, 600, .42)
        v = float(d["num"]) * min(1.0, i(.02, .7) * 1.0005)
        txt = f"{v:.1f}" if "." in d["num"] else f"{int(round(v))}"
        px = 96 + (put(img, d["pre"], 100, 560, 104, "b", WHITE, o, wipe=i(0, .35)) + 14 if "pre" in d else 0)
        w = put(img, txt, px, 560, 300, "n", WHITE, o, wipe=i(0, .35))
        put(img, d["unit"], px + w + 22, 560, 112, "b" if d["unit"] == "本" else "n", WHITE, o, wipe=i(.05))
        put(img, d["label"], 104, 316, 52, "m", AMBER, o, .02, wipe=i(.06))
        P = lambda *p: proj(np.array(p, F), c)
        if j == 0:
            k = i(.05, .8)
            a, m, b = P(-36.4, 22, 23.4), P(0, 22, 23.4), P(36.4, 22, 23.4)
            a, b = m + (a - m) * k, m + (b - m) * k
            line(img, a, b, 4, AMBER, .95 * o)
            for q in (a, b):
                line(img, (q[0], q[1] - 20), (q[0], q[1] + 20), 4, AMBER, .95 * o)
        elif j == 1:
            k = i(.15, .8)
            a, b = P(13.4, 22, .4), P(13.4 + 23 * k, 22, .4)
            line(img, a, b, 5, AMBER, .95 * o)
            top = P(13.4 + 23 * k, 21.0, float(wd.zb(np.array(min(1, (13.4 + 23 * k) / 36.4)))))
            line(img, b, top, 2.5, AMBER, .8 * o)
            line(img, (a[0], a[1] - 18), (a[0], a[1] + 18), 5, AMBER, .95 * o)
        else:
            for n, (sx, sy) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))):
                q = P(18 * sx, 26.5 * sy, 0)
                k = i(.08 + n * BEAT * .5, .35)
                put(img, str(n + 1), q[0], q[1] + 104, 92, "n", WHITE, o * min(1, k * 1.2), align="c", dy=(1 - k) * 26)
    s = S(t, "history")
    if s.live:
        o = s.out()
        scrim(img, -400, 890, .58 * o)
        ev = D["history"]; cur = max([n for n, e in enumerate(ev) if s.u >= e["beat"] * BEAT - .05] + [0])
        for n, e in enumerate(ev):
            u = s.u - e["beat"] * BEAT
            if u < -.05:
                continue
            k = float(eo((u + .05) / .4)); y = 338 + n * 104
            hot = 1.0 if n == cur else 0.0
            if cur > n:
                hot = 1 - float(ss(s.u - ev[n + 1]["beat"] * BEAT, 0, .25))
            al = o * (.60 + .40 * hot)
            red = n == 4
            put(img, e["y"], 100, y, 78, "n", (REDC if red else AMBER) if hot > .5 else WHITE, al, wipe=k)
            put(img, e["t"], 316, y - 5, 46, "b", WHITE, al, wipe=float(eo((u - .02) / .4)))
            line(img, (100, y + 26), (100 + 880 * k, y + 26), 1.6, WHITE, .22 * o)
    s = S(t, "sides")
    if s.live:
        o = s.out(); d = D["sides"]
        scrim(img, -400, 790, .52 * o)
        put(img, d["head"], 96, 372, 106, "b", WHITE, o, wipe=s.i(0))
        for x, q, col, dl in ((100, d["left"], SKY, BEAT * 2), (560, d["right"], AMBER, BEAT * 4)):
            k = s.i(dl)
            line(img, (x, 440), (x + 410 * k, 440), 5, col, o * min(1, k * 2))
            put(img, q["name"], x, 512, 52, "b", col, o, wipe=k)
            for r, tx in enumerate(q["t"]):
                put(img, tx, x, 588 + r * 62, 45, "m", WHITE, o, wipe=s.i(dl + .10 + r * .07))
        scrim(img, 1540, 2400, .55 * o * s.i(BEAT * 6), 200)
        put(img, d["foot"], 100, 1540, 41, "m", WHITE, o * s.i(BEAT * 6))
    s = S(t, "hard")
    if s.live:
        o = s.out(); d = D["hard"]
        scrim(img, -400, 700, .52 * o)
        put(img, d["head"], 96, 372, 102, "b", WHITE, o, wipe=s.i(0))
        for r, tx in enumerate(d["t"]):
            put(img, tx, 100, 474 + r * 74, 50, "m", WHITE, o, wipe=s.i(BEAT * (1 + r * 2.6)))
        k = s.i(BAR * 1.1)
        q = proj(np.array([33.5, 18.2, 3.0], F), c)
        if k > .01:
            scrim(img, 1460, 2400, .55 * o * k, 260)
            put(img, d["tag"], 100, 1490, 46, "b", SKY, o * k)
            w = put(img, d["tag2"], 100, 1550, 40, "m", WHITE, o * k)
            line(img, (100, 1428), (100 + 360 * k, 1428), 3, SKY, o * k)
            line(img, (100 + 360 * k, 1428), (100 + 360 * k + (q[0] - 460) * k * .9, 1428 + (q[1] - 1428) * k * .9), 3, SKY, .9 * o * k)
        put(img, d["foot"], 100, 1628, 42, "m", AMBER, o * s.i(BAR * 2))
    s = S(t, "now")
    if s.live:
        o = s.out(); d = D["now"]
        scrim(img, -400, 980, .52 * o)
        put(img, d["kicker"], 102, 322, 46, "m", AMBER, o, .02, wipe=s.i(0))
        put(img, d["head"][0], 98, 440, 96, "b", WHITE, o, wipe=s.i(.08))
        put(img, d["head"][1], 98, 556, 96, "b", WHITE, o, wipe=s.i(.18))
        k = s.i(BAR, .5)
        put(img, d["label"], 104, 682, 46, "m", AMBER, o, .02, wipe=s.i(BAR - .1))
        put(img, d["date"], 96, 890, 246, "n", WHITE, o, wipe=k)
        put(img, d["foot"], 104, 972, 44, "m", WHITE, o, wipe=s.i(BAR * 2))
    s = S(t, "last")
    if s.live:
        o = float(np.clip((DUR - t) / .5, 0, 1)) ** .7; d = D["last"]
        scrim(img, -400, 620, .42 * o)
        put(img, d["head"], 96, 420, 112, "b", WHITE, o, wipe=s.i(.05, .6))
        put(img, d["q"], 102, 540, 66, "m", AMBER, o, wipe=s.i(BEAT * 4))
        k = s.i(BEAT * 2, .8)
        scrim(img, 1380, 2400, .66 * o * k, 300)
        for r, tx in enumerate(d["src"]):
            put(img, tx, 100, 1370 + r * 54 + (10 if r else 0), 30 if r else 36, "m", WHITE, o * k * (.95 if r else 1))
        if o < 1:
            img *= .25 + .75 * o


def frame(i, t=None):
    t = i / FPS if t is None else t
    lin, c = render_linear(t)
    img = grade(lin, i).copy(order="C")
    overlay(img, t, c)
    return Image.fromarray((np.clip(img, 0, 1) * 255 + .5).astype(np.uint8))


def work(a):
    i, path = a
    frame(i).save(path, quality=95, subsampling=0)
    return i


if __name__ == "__main__":
    cmd, out = sys.argv[1], sys.argv[2]
    if cmd == "still":
        t0 = time.time(); init(); t1 = time.time()
        frame(int(float(sys.argv[3]) * FPS)).save(out); print(f"init {t1 - t0:.1f}s frame {time.time() - t1:.2f}s")
    elif cmd == "sheet":
        from multiprocessing import Pool
        ts = [float(x) for x in sys.argv[3:]]
        d = out + ".d"; os.makedirs(d, exist_ok=True)
        with Pool(4) as p:
            p.map(work, [(int(round(x * FPS)), f"{d}/{n}.jpg") for n, x in enumerate(ts)], chunksize=1)
        w, h, cols = 480, 853, min(4, len(ts)); rows = -(-len(ts) // cols)
        sh = Image.new("RGB", (w * cols, h * rows))
        for n in range(len(ts)):
            sh.paste(Image.open(f"{d}/{n}.jpg").resize((w, h), Image.LANCZOS), ((n % cols) * w, (n // cols) * h))
        sh.save(out, quality=90); print("sheet", sh.size)
    elif cmd == "render":
        from multiprocessing import Pool
        jobs = int(sys.argv[sys.argv.index("--jobs") + 1]) if "--jobs" in sys.argv else 4
        fr = os.path.join(out, "frames"); os.makedirs(fr, exist_ok=True)
        n = int(round(DUR * FPS)); t0 = time.time(); todo = range(n)
        if "--scenes" in sys.argv:                                # 直した場面だけ描き直す
            ks = sys.argv[sys.argv.index("--scenes") + 1].split(",")
            todo = [i for i in range(n) if any(SC[k][0] - .02 <= i / FPS < SC[k][1] for k in ks)]
        with Pool(jobs) as p:
            for q, _ in enumerate(p.imap_unordered(work, [(i, f"{fr}/{i:05d}.jpg") for i in todo], chunksize=4)):
                if q % 150 == 149:
                    print(f"{q + 1}/{n} {(time.time() - t0) / (q + 1):.2f}s/frame", flush=True)
        wav = os.path.join(out, "score.wav")
        cmdl = ["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", f"{fr}/%05d.jpg"]
        if os.path.exists(wav):
            cmdl += ["-i", wav, "-c:a", "aac", "-b:a", "256k", "-shortest"]
        cmdl += ["-vf", "scale=out_color_matrix=bt709:out_range=tv", "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
                 "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-movflags", "+faststart", os.path.join(out, "film.mp4")]
        subprocess.run(cmdl, check=True); print("done", f"{time.time() - t0:.0f}s")
