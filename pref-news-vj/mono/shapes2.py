"""はちみつと缶の形。単位は 10cm。shoot2.py（絵）と honey.py / can.py（線）の両方が使う"""
import numpy as np
from shapes import ss, noise1, noise2, smin

# ---------------------------------------------------------------- はちみつのびん
HR, HZ = .42, 1.06                                                   # 胴の半径、口の高さ
JAR = [(.30, 0), (.38, .012), (.412, .05), (HR, .11), (HR, .80), (.405, .86), (.365, .925), (.345, .96), (.345, .985), (.368, 1.0), (.372, 1.03), (.362, HZ)]
_z = np.linspace(0, HZ, 400); _r = np.interp(_z, [z for _, z in JAR], [r for r, _ in JAR]); _r = np.convolve(np.pad(_r, 7, "edge"), np.ones(15) / 15, "valid")
def jr(z): return np.interp(z, _z, _r)                                # その高さでの、びんの外側の半径
DRIP = [(-.47, .034, .46, .22), (-.33, .046, .66, .04), (-.19, .034, .40, .34), (-.05, .050, .78, .0), (.09, .034, .47, .26), (.20, .046, .70, .10), (.34, .036, .52, .30), (.48, .032, .34, .42)]      # 横の位置・太さ・長さ・流れ始め


def flow(m, nx=330, nz=300):
    """口からあふれて、ラベルの上を流れるはちみつ。m: 0 → 1"""
    th = np.linspace(-1.75, 1.75, nx)[:, None]; z = np.linspace(.10, HZ + .012, nz)[None]; R = jr(z); x = th * HR; g = ss(m, 0, .35); D = (HZ - .012 - g * (.085 + .030 * noise1(th * 1.6, 11, 6))) - z + (1 - g) * .06
    for c, w, l, t0 in DRIP:
        L = l * ss(m, t0, t0 + .72) ** .9; cx = c + .010 * np.sin(8 * z + 17 * c); top = HZ - .07; e = top - L; y = np.clip(z, e, top); k = np.clip((top - y) / max(L, 1e-3), 0, 1); ww = w * (1.45 - .72 * k + .62 * np.exp(-((k - 1) / .13) ** 2)) * ss(m, t0, t0 + .12); D = smin(D, np.hypot(x - cx, z - y) - ww, .042)
    q = np.clip(-D / .036, 0, 1); h = .034 * np.sqrt(np.clip(1 - (1 - q) ** 2, 0, 1)) * (1 + .25 * noise2(x, z * .6, 4, 5.)) * ss(m, 0, .06); rr = np.where(h < 1e-4, R - .03, R + .009 + h); return np.stack([rr * np.sin(th), -rr * np.cos(th), z + 0 * th], -1), np.clip(h / .034, 0, 1)


def pool(n=220, k=70, lv=.992, r=.340):
    """びんの口の、はちみつの面。ゆるい渦のあと"""
    a = np.linspace(0, 2 * np.pi, n, endpoint=False)[:, None]; u = np.linspace(.002, 1, k)[None]; z = lv + .010 * np.sin(u * 15 - a) * (1 - u) * ss(u, .02, .3) + .014 * (1 - u) ** 2 - .006 * ss(u, .9, 1.); return np.stack([r * u * np.cos(a), r * u * np.sin(a), z + 0 * a], -1)


# ---------------------------------------------------------------- 牛乳パック
MW, MH, MT, MF = .74, 1.00, 1.30, 1.45                                # 幅、胴の高さ、屋根の上、つまみの上

# ---------------------------------------------------------------- 缶
CR, CZ, CM = .33, 1.215, .250                                        # 胴の半径、ふちの高さ、ふたの半径
CAN = [(1e-3, .055), (.17, .045), (.235, .012), (.250, 0), (.264, .004), (.300, .050), (.322, .085), (CR, .125), (CR, 1.005), (.322, 1.045), (.296, 1.105), (.276, 1.150), (.272, 1.180), (.280, 1.200), (.276, CZ), (.262, CZ), (.253, 1.198), (.250, 1.160), (1e-3, 1.160)]
_cz = np.array([p[1] for p in CAN[7:14]]); _cr = np.array([p[0] for p in CAN[7:14]])
def cr(z): return np.interp(z, _cz, _cr)
HOLE = (0., -.118)                                                   # 飲み口の中心


def edge_(th, m, seed=0):
    """胴を流れた泡の、下のふちまでの長さ"""
    g = ss(m, .18, 1.); k = noise1(th * 2.1 + seed * 1.7, 41 + seed, 7); d = np.maximum(0, np.sin(th * 4.3 + .6 + seed)) ** 3; return g * np.clip(.37 + .17 * k + .40 * d, .07, .98)
def foam(m, seed=0):
    """ふき出した泡を、大小たくさんの玉（中心と半径）で表す。m: 0 → 1"""
    r = np.random.default_rng(100 + seed); B = []; hx, hy = HOLE; up = ss(m, 0, .10) * (1 - ss(m, .24, .80)); cap = ss(m, .03, .30); z0 = 1.185
    for k in range(int(230 * (up > .02))):                             # 飲み口から吹き出す、先の広がった根もと
        u = r.random() ** 1.5; a = r.uniform(0, 6.28); q = (.050 + .17 * u) * np.sqrt(r.random()); B.append((hx + q * np.cos(a), hy + q * np.sin(a) * .8, 1.16 + .27 * u * up, r.uniform(.026, .050) * (1.1 - .55 * u)))
    for k in range(260):                                               # ふたの上の、もこもこの山
        a = r.uniform(0, 6.28); q = np.sqrt(r.random()) * .285 * cap; top = (.185 - .06 * ss(m, .5, 1.)) * cap * np.sqrt(max(0, 1 - (q / .33) ** 2)); B.append((q * np.cos(a), q * np.sin(a) + hy * (1 - cap), z0 + top * (r.random() ** .5), r.uniform(.024, .066) * (.45 + .55 * cap)))
    for k in range(1500):                                              # 胴に沿って垂れる泡
        th = r.uniform(-2.3, 2.3); L = float(edge_(th, m, seed)); v = r.random() ** .8; s = L * v
        if L < .03 or k > 1500 * (.25 + .75 * ss(m, .1, .8)): continue
        z = 1.195 - s; R = cr(min(z, 1.19)) if z > .125 else CR; f = r.uniform(.018, .050) * (1.12 - .25 * v) * (1 + .35 * (v > .86)); q = R + f * r.uniform(-.1, .75); B.append((q * np.sin(th), -q * np.cos(th), max(z, .02), f))
    for k in range(int(90 * ss(m, .70, 1.))): a = r.uniform(-2.6, 2.6); d = CR - .02 + r.uniform(0, .20) * ss(m, .7, 1.); B.append((d * np.sin(a), -d * np.cos(a), .012, r.uniform(.022, .055)))             # 足もとのたまり
    return np.array(B)
def spray(m, seed=0, n=190):
    """飛びちるしずく。はじめは四方へ伸びる筋、やがて放物線を描いて落ちる"""
    r = np.random.default_rng(200 + seed); t = m * 1.15; out = []
    for k in range(n):
        j = k % 15; a = j * 2.4 + seed + r.normal(0, .10); tilt = np.clip(.14 + .60 * (j / 14) ** .8 + r.normal(0, .04), .05, 1.); v = (2.7 - .9 * j / 14) * r.uniform(.45, 1.1); t1 = t - .30 * r.random() ** 1.3; q = v * np.sin(tilt) * t1; x, y, z = HOLE[0] + q * np.cos(a), HOLE[1] + q * np.sin(a), 1.17 + v * np.cos(tilt) * t1 - 3.6 * t1 * t1; on = t1 > .004 and z > .02 and not (z < 1.1 and np.hypot(x, y) < CR + .16); out.append((x, y, z, r.uniform(.008, .026) * (1 - .4 * ss(t1, .1, .5)) if on else 0.))
    return np.array(out)


# ---------------------------------------------------------------- マグ
GMR, GMH = .40, .84


def army(n=1031, cols=19, d=.90, dy=1.45):
    """ちょうど n 本を、互いちがいに並べる。手前の列から"""
    out = []; row = 0
    while len(out) < n:
        k = min(cols - row % 2, n - len(out)); out += [((i - (cols - row % 2 - 1) / 2) * d, row * dy) for i in range(k)]; row += 1
    return np.array(out)
