"""トースト・バター・氷の形。時刻や進み具合から、毎回同じ形を式で出す。単位は 10cm。shoot.py（絵）と toast.py / ice.py（線）の両方が使う"""
import numpy as np

ss = lambda x, a=0., b=1.: (lambda u: u * u * (3 - 2 * u))(np.clip((x - a) / (b - a), 0, 1))
def noise1(x, seed, n=6): r = np.random.default_rng(seed); return sum(r.uniform(.5, 1) / k ** .7 * np.sin(k * x + r.uniform(0, 6.28)) for k in range(1, n + 1)) / 2.2
def noise2(x, y, seed, f=6., n=9): r = np.random.default_rng(seed); return sum(np.sin(f * r.uniform(.5, 1.6) * (x * np.cos(q) + y * np.sin(q)) + r.uniform(0, 6.28)) for q in r.uniform(0, 6.28, n)) / n ** .5


# ---------------------------------------------------------------- トースト（厚さ2cm）
TH = .20; HALF = [(0, -.60), (.30, -.605), (.47, -.585), (.545, -.50), (.555, -.25), (.55, .0), (.55, .14), (.60, .24), (.628, .36), (.585, .50), (.44, .59), (.22, .625), (0, .632)]
BX, BZ = .03, .335                                                   # バターを置く所（おでこ）


def outline(n=240):
    P = np.array(HALF + [(-x, z) for x, z in HALF[-2:0:-1]]); Q = np.vstack([P[-1], P, P[0], P[1]]); t = np.linspace(0, 1, 16, endpoint=False)[:, None]; C = np.vstack([.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (3 * b - a - 3 * c + d) * t ** 3) for a, b, c, d in zip(Q[:-3], Q[1:-2], Q[2:-1], Q[3:])]); C = np.vstack([C, C[:1]]); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]; u = np.linspace(0, L[-1], n, endpoint=False); return np.stack([np.interp(u, L, C[:, k]) for k in (0, 1)], 1)


def slice_(n=240):
    """食パン1枚。戻り値: 面の点と、耳らしさ（0=まんなか 1=耳）"""
    O = outline(n); rr = .055; s = np.r_[np.linspace(0, .90, 24), np.linspace(.915, 1, 9)]; e = np.clip((s - .90) / .10, 0, 1); y = -TH / 2 + rr * (1 - np.sqrt(1 - e ** 2 * .98)); S = np.r_[s, [1.004] * 5, s[::-1]]; Y = np.r_[y, np.linspace(y[-1], -y[-1], 7)[1:-1], -y[::-1]]; c = ss(s, .74, 1.0); C = np.r_[c, [1.] * 5, c[::-1]]
    X, Z = O[:, :1] * S, O[:, 1:] * S; bump = noise2(X, Z, 3, 9) * .006 * (1 - C); sg = np.sign(Y); return np.stack([X, Y[None] + sg * bump * (np.abs(Y) > .05), Z], -1), np.broadcast_to(C, X.shape) * .92 + .10 * noise2(X, Z, 8, 4) * (1 - C)


def pat(m, n=96):
    """四角いバター。m=0 角ばった四角 → 1 平たくゆるんだ島"""
    w, h = .215 * (1 + .34 * m), .135 * (1 - .74 * ss(m)); p = 9 - 6.4 * ss(m, 0, .7); a = np.linspace(-np.pi, np.pi, n, endpoint=False)[:, None]; R = (np.abs(np.cos(a)) ** p + np.abs(np.sin(a)) ** p) ** (-1 / p) * w * (1 + .10 * m * noise1(a, 3, 5)); r = .030 + .03 * m
    q = np.linspace(0, np.pi / 2, 8); s = np.r_[np.linspace(0, 1, 9)[:-1], [1.] * 8, [1.]]; dx = np.r_[[0] * 8, np.sin(q) * min(r, h * .9) - min(r, h * .9), [0]]; z = np.r_[[h] * 8, h - min(r, h * .9) * (1 - np.cos(q)), [0]]; rad = np.maximum(1e-4, (R - 0) * s + dx * (s > 0)); return np.stack([rad * np.cos(a), -z[None] - .006 * m * np.cos(rad * 9), rad * np.sin(a)], -1)
def pat_top(m): return .135 * (1 - .74 * ss(m)) + .004, 1 + .34 * m


_O = outline(720); _ot = np.arctan2(_O[:, 1], _O[:, 0]); _oo = np.argsort(_ot)
def rim(a): return np.interp(a, _ot[_oo], np.linalg.norm(_O, axis=1)[_oo], period=2 * np.pi)                       # まんなかから耳の外までの距離
def smin(a, b, k): h = np.clip(.5 + .5 * (b - a) / k, 0, 1); return b + (a - b) * h - k * h * (1 - h)
_r = np.random.default_rng(7); DRIP = [(-.27, .030, .36, .34), (-.15, .040, .62, .12), (-.02, .030, .40, .30), (.10, .044, .78, .05), (.22, .030, .50, .24)]      # 横の位置・太さ・長さ・流れ始め


def melt(m, nx=230, nz=240):
    """溶けて広がるバター。顔のほう（下）へ、先の丸い流れを何本か伸ばす"""
    x = np.linspace(-.64, .64, nx)[:, None]; z = np.linspace(-.63, .65, nz)[None]; a = np.arctan2(z - BZ, x - BX); g = ss(m, .04, 1.); D = np.hypot(x - BX, (z - BZ) * 1.12) - (.17 + g * (.17 + .035 * noise1(a, 31, 6)))
    for c, w, l, t0 in DRIP: L = l * ss(m, t0, t0 + .75) ** .9; cx = BX + c + .012 * np.sin(9 * z + 20 * c); top = BZ - .05; e = top - L; y = np.clip(z, e, top); k = np.clip((top - y) / max(L, 1e-3), 0, 1); ww = w * (1.35 - .60 * k + .55 * np.exp(-((k - 1) / .16) ** 2)) * ss(m, t0, t0 + .12); D = smin(D, np.hypot(x - cx, z - y) - ww, .045)
    R = np.hypot(x, z); q = np.arctan2(z, x); E = R - rim(q) * .935; D = -smin(-D, -E, .03); q = np.clip(-D / .034, 0, 1); h = .024 * np.sqrt(np.clip(1 - (1 - q) ** 2, 0, 1)) * (1 + .5 * np.exp(-((x - BX) ** 2 + (z - BZ) ** 2) / .05)) * ss(m, 0, .10)
    k = np.where(h < 1e-4, np.minimum(1, .86 * rim(np.arctan2(z, x)) / np.maximum(R, 1e-6)), 1.); return np.stack([(x + 0 * z) * k, np.where(h < 1e-4, 0., -TH / 2 - .005 - h), (z + 0 * x) * k], -1), np.clip(h / .026, 0, 1)      # 厚みの無い所は、パンの中へ沈める


def splash(m, n=420, nr=40):
    """床とのすきまから、はみ出したバター"""
    a = np.linspace(-np.pi, np.pi, n)[:, None]; O = outline(720); t = np.arctan2(-O[:, 1], O[:, 0]); o = np.argsort(t); R = np.interp(a, t[o], np.linalg.norm(O, axis=1)[o], period=2 * np.pi) + m * (.055 + .075 * np.maximum(0, noise1(a * 2, 14, 9)) + .16 * np.maximum(0, noise1(a * 1, 5, 4)) ** 2); r = .3 + (R + .003 - .3) * (1 - (1 - np.linspace(0, 1, nr)[None]) ** 1.8); q = np.clip((R - r) / .06, 0, 1); h = .034 * np.sqrt(np.clip(1 - (1 - q) ** 2, 0, 1)); return np.stack([r * np.cos(a), r * np.sin(a), h - .004 * (h < 1e-4)], -1), np.clip(h / .034, 0, 1)


JR = .40                                                            # ジャムのびんの半径
# ---------------------------------------------------------------- グラスと氷
GR, GI, GH = .44, .405, 1.26                                         # グラスの外側・内側の半径と高さ
IR, MELT = .245, 27                                                 # 氷の最初の半分の幅、溶けるコマ数（最後の1コマは氷なし）
LW, LH = 1.42, .98
OUT = 1 - .9167 / .9998                                                # 浮いた氷のうち、水の上に出る体積の割合（約8.3%）
TILT, YAW = np.radians(-17), np.radians(16)
def melt_u(i): return min(1., i / (MELT - 2))
def melt_r(i): return IR * (1 - .93 * ss(melt_u(i), 0, 1.0) ** 1.15) if i < MELT - 1 else 0.
def round_(i): return 6.5 - 4.2 * ss(melt_u(i), 0, .62)                  # 角ばりぐあい。とけるほど丸くなる
def turn(P):
    """少しかしいで浮く"""
    x, y, z = P[..., 0], P[..., 1], P[..., 2]; x, y = x * np.cos(YAW) - y * np.sin(YAW), x * np.sin(YAW) + y * np.cos(YAW); return np.stack([x * np.cos(TILT) + z * np.sin(TILT), y, -x * np.sin(TILT) + z * np.cos(TILT)], -1)
def cube(i, r=None, n=160, k=100, dent=1.):
    """角の丸い氷。i コマ目の形"""
    p = round_(i); r = melt_r(i) if r is None else r; a = np.linspace(-np.pi, np.pi, n, endpoint=False)[:, None]; b = np.linspace(.004, np.pi - .004, k)[None]; x, y, z = np.sin(b) * np.sin(a), -np.sin(b) * np.cos(a), np.cos(b) + 0 * a; R = (np.abs(x) ** p + np.abs(y) ** p + np.abs(z) ** p) ** (-1 / p); R = R * (1 + dent * (.012 * noise2(x * 1.3 + z, y - z * .8, 5, 3.0) + .006 * noise2(x - y, z + x * .5, 9, 7.))); return turn(np.stack([x * R, y * R, z * R], -1) * r)
def ice_z(i):
    """水面（GH）から決まる、氷の中心の高さ。体積の OUT だけが水の上に出る"""
    r = melt_r(i)
    if r <= 0: return GH
    p = round_(i); g = np.linspace(-1, 1, 81); X = np.stack(np.meshgrid(g, g, g, indexing="ij"), -1).reshape(-1, 3); X = X[(np.abs(X) ** p).sum(1) <= 1]; return GH - r * float(np.quantile(turn(X)[:, 2], 1 - OUT))
def ice_top(i): return ice_z(i) + cube(i)[..., 2].max()
