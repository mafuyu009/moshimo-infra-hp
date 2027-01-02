"""もち・ケチャップ・みそ汁の形。単位は 10cm。shoot4.py（絵）と mochi.py / ketchup.py / miso.py（線）の両方が使う"""
import numpy as np
from scipy.interpolate import PchipInterpolator
from shapes import ss, noise1, noise2, smin

def prof(P):
    """ろくろの外形（高さ → 半径）。角が立たないようにつなぐ"""
    P = np.array(P, float); f = PchipInterpolator(P[:, 1], P[:, 0]); return lambda z: f(np.clip(z, P[0, 1], P[-1, 1]))

def smax(a, b, k): return -smin(-a, -b, k)
def film(D, tk, edge=.036):
    """縁が丸く盛り上がる液の厚み。D: 縁までの距離（中が負）"""
    q = np.clip(-D / edge, 0, 1); return tk * np.sqrt(np.clip(1 - (1 - q) ** 2, 0, 1))
def drips(x, s, L, m, top, k=.042):
    """top から下へ伸びる流れ。L: [(横の位置, 太さ, 長さ, 流れ始め)]"""
    D = np.full(np.broadcast(x, s).shape, 9.)
    for c, w, l, t0 in L: e = top + l * ss(m, t0, t0 + .72) ** .9; cx = c + .010 * np.sin(8 * s + 17 * c); y = np.clip(s, top, e); u = np.clip((y - top) / max(e - top, 1e-3), 0, 1); ww = w * (1.40 - .70 * u + .60 * np.exp(-((u - 1) / .14) ** 2)) * ss(m, t0, t0 + .12); D = smin(D, np.hypot(x - cx, s - y) - ww, k)
    return D


# ---------------------------------------------------------------- もち（6×4×1.5cm を少し大きく）
MX, MY, MZ = .33, .225, .085                                         # 半分の寸法
def puff_(m): g = ss(m, .0, 1.); return .02 + .255 * g, .07 + .285 * g   # ふくらみの中心の高さ（もちの中心から）と半径
def mochi_r(d, m):
    """中心から d の向きへ、表面までの距離。四角いもちと、その上にふくらむ玉を、なめらかにつなぐ"""
    x, y, z = d[..., 0], d[..., 1], d[..., 2]; g = ss(m); a, b, c = MX * (1 + .05 * g), MY * (1 + .07 * g), MZ * (1 - .10 * g); p = 7 - 2.2 * g; R = (np.abs(x / a) ** p + np.abs(y / b) ** p + np.abs(z / c) ** p) ** (-1 / p)
    h, r = puff_(m); rr = r * (1 + .050 * g * noise2(x * 1.2 + .3, z * 1.1 - y, 21, 2.6) + .012 * noise2(x + y, z, 5, 9.)); B = z * h + np.sqrt(np.maximum(1e-6, (z * h) ** 2 - h * h + rr * rr)); return smax(R, B, .035) + .004 * noise2(x * 1.3 + y, z * 2, 8, 7.)
def dirs(n, k, a0=-np.pi, a1=np.pi, b0=.003, b1=np.pi - .003, loop=True): a = np.linspace(a0, a1, n, endpoint=not loop)[:, None]; b = np.linspace(b0, b1, k)[None]; return np.stack([np.sin(b) * np.sin(a), -np.sin(b) * np.cos(a), np.cos(b) + 0 * a], -1), a, b
def mochi(m, n=260, k=190):
    """もちの表面と、焼き色（0=白 → 1=こげ）"""
    d, a, b = dirs(n, k); R = mochi_r(d, m); P = d * R[..., None]; P[..., 2] += MZ * .93; x, y, z = d[..., 0], d[..., 1], d[..., 2]; g = ss(m); q = .5 + .5 * noise2(x * 2.4 + 2, y * 2.4, 33, 3.0); cap = ss(z + .15 * noise2(x * 1.5 + 1, y * 1.5, 12, 2.4), .58, .92); ring = np.exp(-((z - .16) / .12) ** 2) * (np.abs(y) > .1); t = cap * (.30 + .42 * ss(q, .30, .80)) * g + .62 * ring * g * ss(noise2(x * 2, y * 2, 4, 3.), -.5, .7) + .55 * ss(P[..., 2], .030, .005) * g + .10 * g; return P, np.clip(t, 0, 1)
SOY = [(-.30, .020, .40, .30), (-.21, .030, .62, .06), (-.11, .022, .40, .36), (.0, .032, .80, .0), (.10, .024, .46, .28), (.19, .034, .70, .10), (.29, .022, .44, .34)]
def soy(f, m=1., nx=300, nz=300):
    """もちの上を流れるしょうゆ。f: 0 → 1"""
    d, a, b = dirs(nx, nz, -1.75, 1.75, .003, 2.15, False); R = mochi_r(d, m); P = d * R[..., None]; s = np.concatenate([0 * a, np.cumsum(np.linalg.norm(np.diff(P, axis=1), axis=-1), axis=1)], 1); x = P[..., 0] * np.where(s < .2, 1, 1); g = ss(f, 0, .30); D = smin(s - g * (.20 + .03 * noise1(a * 2, 12, 6)) + (1 - g) * .05, drips(x, s, SOY, f, .12), .05)
    h = film(D, .016, .024) * ss(f, 0, .06); rr = np.where(h < 1e-4, R - .03, R + .004 + h); Q = d * rr[..., None]; Q[..., 2] += MZ * .93; return Q, np.clip(h / .016, 0, 1)


# ---------------------------------------------------------------- しょうゆ差し（白い磁器）
PR, PH = .27, .50
POT = [(1e-3, .0), (.15, .0), (.17, .012), (.175, .035), (.235, .10), (.265, .18), (PR, .26), (.255, .36), (.205, .44), (.165, .475), (.150, .49), (1e-3, .495)]
pr = prof(POT[2:11])


# ---------------------------------------------------------------- オムライス
OX, OY, OZ = .66, .46, .42
def omu_r(d):
    """レモン形の卵。両はしを少しとがらせる"""
    x, y, z = d[..., 0], d[..., 1], d[..., 2]; R = 1 / np.sqrt((x / OX) ** 2 + (y / OY) ** 2 + (z / OZ) ** 2); return R * (1 + .07 * np.abs(x) ** 6) * (1 + .012 * noise2(x * 1.1, z + y, 14, 3.)) * (1 - .05 * np.exp(-((z + .1 * x - .05) / .05) ** 2) * (y > .2))
def omu(n=260, k=130): d, a, b = dirs(n, k, b1=np.pi * .62); P = d * omu_r(d)[..., None]; P[..., 2] = np.maximum(P[..., 2], -.12); return P
def on_egg(nx=480, nz=300, span=np.pi, low=1.75):
    """卵の面: 向き、半径、点、てっぺんから広げた地図の横と縦（縦は手前が正）"""
    d, a, b = dirs(nx, nz, -span, span, .003, low, False); R = omu_r(d); P = d * R[..., None]; s = np.concatenate([0 * a, np.cumsum(np.linalg.norm(np.diff(P, axis=1), axis=-1), axis=1)], 1); return d, R, P, s * np.sin(a), s * np.cos(a)
KET = [(-.35, .030, .22, .30), (-.24, .046, .44, .06), (-.10, .030, .24, .40), (.03, .040, .36, .16), (.13, .028, .20, .44), (.25, .050, .47, .02), (.37, .030, .20, .34)]
_eg = None
def egg_layer(D, R, d, tk, edge): h = film(D, tk, edge); rr = np.where(h < 1e-4, R - .03, R + .005 + h); return d * rr[..., None], np.clip(h / tk, 0, 1)
def splat(m, seed=3):
    """顔にぶつかって広がり、垂れるケチャップ"""
    global _eg; _eg = _eg or on_egg(); d, R, P, x, s = _eg; z = -s; g = ss(m, 0, .22); c = np.array([.02, -.33]); q = np.arctan2(z - c[1], x - c[0]); rad = .06 + g * (.245 + .05 * noise1(np.cos(q) * 2 + np.sin(q) * 3.1, 51, 9) + .10 * np.maximum(0, np.sin(6 * q + 1.1 + .8 * np.sin(2 * q))) ** 3); D = np.hypot((x - c[0]) * .80, z - c[1]) - rad; D = smin(D, drips(x, s, KET, ss(m, .1, 1.), .42, .05), .06)
    r = np.random.default_rng(seed)
    for k in range(13): a, b = r.uniform(0, 6.28), r.uniform(.38, .58) * g; D = np.minimum(D, np.hypot(x - c[0] - b * 1.2 * np.cos(a), z - c[1] - b * .9 * np.sin(a)) - r.uniform(.017, .034) * ss(m, .08, .2))
    return egg_layer(D + (m <= 0) * 9, R, d, .046 * (1 + .25 * noise2(x, z, 6, 7.)), .050)
def heart(m=1.):
    """ゆっくり描いたハート"""
    global _eg; _eg = _eg or on_egg(); d, R, P, x, s = _eg; t = np.linspace(0, 2 * np.pi * m, 90); hx, hy = .0092 * 16 * np.sin(t) ** 3, .0112 * (13 * np.cos(t) - 5 * np.cos(2 * t) - 2 * np.cos(3 * t) - np.cos(4 * t)); D = np.full(x.shape, 9.)
    for a, b in zip(hx, hy): D = np.minimum(D, np.hypot(x - a, s - .185 + b) - .021)
    return egg_layer(D, R, d, .030, .020)
def jet(m, A, B, seed=0):
    """口（A）から顔（B）へ飛ぶかたまりとしずく: (中心, 半径) の列"""
    r = np.random.default_rng(70 + seed); A, B = np.array(A, float), np.array(B, float); out = []; on = 1 - ss(m, .34, .52)
    for k in range(70): u = r.random(); g = u < ss(m, -.25, .08); w = .030 + .030 * u + .012 * np.sin(17 * u + 40 * m); p = A + (B - A) * u + r.normal(0, .016 + .018 * u, 3) + [0, 0, -.10 * u * (1 - u)]; out.append((*p, w * r.uniform(.55, 1.1) * on * g))
    for k in range(120):
        a, e = r.uniform(0, 6.28), r.uniform(-.2, 1.1); v = r.uniform(.5, 2.0); t = m * .62 - .10 * r.random(); q = v * t; x, y, z = B[0] + q * np.cos(a) * np.cos(e), B[1] - .05 - abs(q * np.sin(a) * np.cos(e)) * .8, B[2] + q * np.sin(e) - 3.4 * t * t; out.append((x, y, z, r.uniform(.008, .032) * (t > .01) * (z > -.35)))
    return np.array(out)


# ---------------------------------------------------------------- ケチャップの入れ物（ふたが下）
KR, KH, KC = .30, 1.50, .23                                          # 胴の半径、高さ、ふたの高さ
KB = [(1e-3, KC), (.20, KC), (.215, KC + .03), (.255, KC + .10), (KR - .004, KC + .20), (KR, KC + .30), (KR, KH - .16), (KR - .018, KH - .07), (.235, KH - .015), (.12, KH), (1e-3, KH)]
KCAP = [(1e-3, .0), (.155, .0), (.170, .012), (.205, KC - .03), (.205, KC - .005), (.195, KC), (1e-3, KC)]


# ---------------------------------------------------------------- おわんと、ごはん茶わん
BR, BH, FR, FH = .58, .60, .29, .075                                 # 口の半径、高さ、高台の半径、高台の高さ
BOUT = [(FR - .035, 0), (FR, 0), (FR + .006, .01), (FR - .002, FH), (.36, .100), (.455, .165), (.525, .265), (.560, .38), (.574, .50), (BR, BH)]
br = prof(BOUT[3:])
SP = [(-.47, .030, .18, .34), (-.36, .050, .40, .04), (-.20, .026, .16, .44), (-.05, .034, .26, .24), (.10, .060, .45, .0), (.27, .026, .15, .40), (.40, .044, .34, .12), (.53, .028, .16, .42)]
def spill(f, nx=340, nz=240):
    """ふちをこえて、おわんの外を流れるみそ汁。f: 0 → 1"""
    th = np.linspace(-1.7, 1.7, nx)[:, None]; z = np.linspace(.09, BH + .006, nz)[None]; R = br(z); x = th * .52; s = BH - z; g = ss(f, 0, .3); D = smin(s - g * (.095 + .050 * noise1(th * 1.3, 15, 6)) + (1 - g) * .05, drips(x, s, SP, f, .05), .045); h = film(D, .020, .030) * (1 + .2 * noise2(x, z * .6, 4, 5.)) * ss(f, 0, .06); rr = np.where(h < 1e-4, R - .03, R + .006 + h); return np.stack([rr * np.sin(th), -rr * np.cos(th), z + 0 * th], -1), np.clip(h / .020, 0, 1)
CR2, CH2 = .52, .50                                                  # ごはん茶わん
COUT = [(.20, 0), (.225, 0), (.228, .01), (.215, .06), (.30, .085), (.40, .15), (.470, .25), (.505, .37), (CR2, CH2)]
cr2 = prof(COUT[3:])
