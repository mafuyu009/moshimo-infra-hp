"""あふれるコーヒーの形。時刻 t（秒）から、毎回同じ形を式で出す（流体の計算はしない）。
カップの表面を平らに広げた面の上で、縁の帯としずくをつないだ模様を作り、厚みの分だけ外へ押し出す。
厚みが0の所はカップの内側に沈めるので、ふちの切れ目が自然に出る。単位は 10cm。
"""
import numpy as np
from scipy.ndimage import gaussian_filter1d

MH = .95                                                          # カップの高さ
RISE, SPILL, STOP, FRAMES = 1.35, 1.45, 2.75, 96                    # 満ちる / あふれ始める / 注ぐのが止まる（秒）、コマ数
ss = lambda x, a=0., b=1.: (lambda u: u * u * (3 - 2 * u))(np.clip((x - a) / (b - a), 0, 1))
ro = lambda z: .325 + .112 * np.sin(np.pi / 2 * np.clip(np.asarray(z) / .80, 0, 1)) ** 1.1 + .004 * np.asarray(z)
_r = np.random.default_rng(21); ND = 22
_th = np.linspace(-np.pi, np.pi, ND, endpoint=False) + _r.uniform(-.11, .11, ND); _t0 = _r.uniform(0, .55, ND); _v = _r.uniform(.65, 1.75, ND); _w = _r.uniform(.017, .042, ND); _ph = _r.uniform(0, 6.28, ND); _ln = _r.uniform(.55, 1.5, ND)


def noise1(x, seed, n=6):
    r = np.random.default_rng(seed); return sum(r.uniform(.5, 1) / k ** .7 * np.sin(k * x + r.uniform(0, 6.28)) for k in range(1, n + 1)) / 2.2


def level(t): return .58 + (MH - .58) * ss(t, 0, RISE) ** .9
def smin(a, b, k): h = np.clip(.5 + .5 * (b - a) / k, 0, 1); return b + (a - b) * h - k * h * (1 - h)


def film(t, nt=560, nr=26, nw=190):
    """液面と、外側へ垂れる膜"""
    th = np.linspace(-np.pi, np.pi, nt)[:, None]; R = float(ro(MH)) - .016; o = max(0., t - SPILL); lv = level(t); up = ss(t, RISE - .15, SPILL + .1)
    r = np.linspace(0, R, nr)[None]; x, y = r * np.sin(th), -r * np.cos(th); jx, jy = .07, .02; d = np.hypot(x - jx, y - jy); on = 1 - ss(t, STOP + .05, STOP + .5)
    z = lv + up * (.030 * (1 - (r / R) ** 2) + .014) + on * (.012 * np.sin(38 * d - 30 * t) * np.exp(-d * 7) + .03 * np.exp(-(d / .055) ** 2)) + .004 * np.sin(9 * x + 5 * t) * np.sin(8 * y - 4 * t) + .006 * noise1(th * 3 + r * 9, 5) * up
    A = np.stack([x, y, z * np.ones_like(x)], -1); hA = np.full(x.shape, .85)
    s = np.linspace(0, 1.02, nw)[None]; u = th * .41; b = .24 * ss(o, 0, 1.0) + .17 * ss(o, .5, 2.0) + .05 * ss(o, 0, .2) - .05; bd = s - (b * (1 + .55 * noise1(th, 9)) + .02 * noise1(th * 5, 4)); D = bd
    for k in range(ND):
        a = o - _t0[k]
        if a <= 0: continue
        L = min(1.1 * _ln[k], _v[k] * (a ** 1.25) * .95 + .05); c = _th[k] * .41 + .012 * np.sin(5 * s + _ph[k]); du = u - c; du = (du + np.pi * .41) % (2 * np.pi * .41) - np.pi * .41
        g = s / max(L, 1e-3); w = _w[k] * (1.75 - 1.15 * np.clip(g * 1.35, 0, 1) + .62 * np.exp(-((g - .97) / (.045 / max(L, .1))) ** 2)); D = smin(D, np.hypot(du, np.maximum(0, s - L)) - w, .035)
    q = np.clip(-D / .030, 0, 1); h = np.sqrt(np.clip(1 - (1 - q) ** 2, 0, 1)); deep = np.clip(-D / .12, 0, 1)
    T = h * (.017 + .012 * np.exp(-(bd / .05) ** 2)) * (1 + .22 * np.sin(26 * th + 9 * s + 1.5 * np.sin(7 * th)) * deep) * ss(o, 0, .10)
    rh = .016; ar = rh * np.pi / 2; cu = np.clip(s / ar, 0, 1) * np.pi / 2; zz = np.where(s < ar, MH - rh + rh * np.cos(cu), MH - rh - (s - ar)); zz = np.maximum(zz, .004); rr = np.where(s < ar, float(ro(MH)) - rh + rh * np.sin(cu), ro(zz)); off = T - .010 * (T < 1e-4) - .002; R2 = rr + off * np.sin(cu); Z2 = zz + off * np.cos(cu)
    if o > 0: k0 = ss(o, 0, .1); Z2 = Z2 + (1 - s / ar).clip(0, 1) * .010 * k0
    B = np.stack([R2 * np.sin(th), -R2 * np.cos(th), np.broadcast_to(Z2, R2.shape)], -1); return np.concatenate([A, B], 1), np.concatenate([hA, np.clip(T / .030, 0, 1) * (.35 + .65 * deep)], 1)


def pool(t, nt=720, nr=60):
    """机に広がるたまり。網目を輪郭に沿わせ、縁ほど細かくして段差を出さない"""
    th = np.linspace(-np.pi, np.pi, nt)[:, None]; o = max(0., t - SPILL - .50); g = ss(o, 0, 2.2) ** .8; n = .5 + .5 * noise1(th, 31, 7); edge = .30 + g * (.30 + .62 * np.clip(n, 0, 1.2) ** 1.4 + .12 * np.maximum(0, np.cos(th)) + .05 * noise1(th * 4, 8)); edge = gaussian_filter1d(edge, 11, axis=0, mode="wrap"); edge[-1] = edge[0]; r = .27 + (edge + .004 - .27) * (1 - (1 - np.linspace(0, 1, nr)[None]) ** 1.8); q = np.clip((edge - r) / .055, 0, 1); h = .026 * np.sqrt(np.clip(1 - (1 - q) ** 2, 0, 1)) * (o > 0)
    return np.stack([r * np.sin(th), -r * np.cos(th), h - .004 * (h < 1e-4) + 0 * th], -1), np.clip(h / .034, 0, 1)


def jet(t, na=28, nz=150):
    """上から落ちてくる流れ"""
    a = np.linspace(-np.pi, np.pi, na)[:, None]; top, bot = 5.2, level(t) - .01; head = max(bot, top - 26 * max(0, t - .02) ** 1.1 * 1.0); tail = max(bot, top - 24 * max(0, t - STOP) ** 1.15); k = np.linspace(0, 1, nz)[None]; z = head + (tail - head) * k; f = np.clip((z - .95) / 3, 0, 1.5); w = (.040 + .020 * f) * (1 + .13 * np.sin(5 * z + 34 * t) + .10 * np.sin(11 * z + 55 * t + 2 * a) + .05 * np.sin(23 * z + 80 * t))
    e = np.minimum(1, np.minimum(k, 1 - k) / .02) ** .5; w = w * np.where(tail - head < .05, 0, e); cx = .07 + .16 * f ** 1.7 + .006 * np.sin(4 * z + 21 * t); return np.stack([cx + w * np.cos(a), .02 + w * np.sin(a) * .8, z + 0 * a], -1), np.full((na, nz), .30)
