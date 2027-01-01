"""見た目の使い分け。線画=事実と図解、粒子=変化と問い、写真=現実の証拠（一瞬だけ）。
写真 → 粒 → 線 の順につながる: 写真の色を持った粒が舞い、線の上に降りて図面になる。時刻は topic_*.json の look（拍）で決め、score.py も同じ表を読む。
"""
import json, math, os
import numpy as np
from PIL import Image

from place import PHOTO, P as _P

HERE = os.path.dirname(os.path.abspath(__file__)); F = np.float32
LINE, ORG = np.array([.80, .785, .73], F), np.array([1.0, .43, .19], F)
N_CITY, N_SHIP, R_CITY = _P.get("n_city", 230000), 60000, 1150.0
PH, Q = {}, {}
LOOSE = _P["loose"]
DIVE = False                                 # 日本列島から寄る冒頭（film.py が入れる）。降りきったあとに主役の粒が固まるので、重なりを抑える
ISLE = float(_P.get("dense", 0))      # 街が狭くて粒が重なる題材で、画面の1画素あたりの明るさを抑える（小さいほど暗い。0 は使わない）


def ss(x, a, b): x = np.clip((x - a) / (b - a), 0, 1); return x * x * (3 - 2 * x)


# ---------------------------------------------------------------- 写真
def load(name):
    if name in PH: return PH[name]
    p, m = f"{HERE}/geo/{PHOTO}{name}.jpg", f"{HERE}/geo/{PHOTO}{name}.json"
    if not os.path.exists(p): PH[name] = None; return None
    im = np.asarray(Image.open(p).convert("RGB"), F) / 255; y = im.mean(2); ok = y > .02; lo, hi = np.percentile(y[ok], (1, 97))
    im = np.clip((im - lo * .8) / (hi - lo * .8), 0, 1.6); land = im.mean(2)[ok]; im *= (.34 if name == "photo_sat" else .46) / np.median(land[land > np.percentile(land, 45)]); im = im / (1 + .62 * im) * 1.12      # 年代や撮影機がちがっても、街の明るさを揃える
    g = im.mean(2, keepdims=True); im = g + (im - g) * .72; im = im * np.array([.97, 1.0, 1.05], F)
    ext = json.load(open(m))["ext"]
    if name.startswith("photo_now"):                                      # 重ねる下の写真と、同じ範囲の平均色を合わせて継ぎ目を消す
        up = load("photo_now" if name.endswith("_c") else "photo_sat")
        if up: A, (x0, y0, x1, y1) = up; r = (x1 - x0) / A[0].shape[1]; b = A[0][int((y1 - ext[3]) / r):int((y1 - ext[1]) / r), int((ext[0] - x0) / r):int((ext[2] - x0) / r)]; im = im * (b.mean((0, 1)) / im.mean((0, 1)))
    L = [im.astype(F)]
    while min(L[-1].shape[:2]) > 256 and len(L) < 5: a = L[-1]; a = a[: a.shape[0] // 2 * 2, : a.shape[1] // 2 * 2]; L.append((a[::2, ::2] + a[1::2, ::2] + a[::2, 1::2] + a[1::2, 1::2]) / 4)
    PH[name] = (L, ext); return PH[name]


def bil(im, u, v):
    h, w = im.shape[:2]; u, v = np.clip(u - .5, 0, w - 1.01), np.clip(v - .5, 0, h - 1.01); i, j = u.astype(np.int32), v.astype(np.int32); a, b = (u - i)[..., None].astype(F), (v - j)[..., None].astype(F)
    k = j * w + i; f = im.reshape(-1, 3); return (f[k] * (1 - a) + f[k + 1] * a) * (1 - b) + (f[k + w] * (1 - a) + f[k + w + 1] * a) * b


def sample(names, X, Y, px):
    """粗い写真から細かい写真へ重ねる。px=画面の1画素が地上で何mか"""
    out = np.full(X.shape + (3,), .05, F)
    for n in names:
        q = load(n)
        if q is None: continue
        L, (x0, y0, x1, y1) = q; res = (x1 - x0) / L[0].shape[1]; k = int(np.clip(round(math.log2(max(px / res, 1))), 0, len(L) - 1)); im = L[k]; m = (x1 - x0) * .10
        fade = 1.0 if n != "photo_now" or px > 50 else float(1 - ss(px, 2.0, 4.6))                   # 高い所では衛星写真だけ、降りると空中写真へ
        e = np.minimum(np.minimum(X - x0, x1 - X), np.minimum(Y - y0, y1 - Y)); w = ss(e, 0, m) * fade
        s = e > 0
        if s.any(): c = bil(im, (X[s] - x0) / res / 2 ** k, (y1 - Y[s]) / res / 2 ** k); out[s] += (c - out[s]) * w[s][:, None]
    return out


def drape(names, zb, shade, c, W, H, gain=1.0):
    """奥行きから各画素の地上の位置を逆算し、写真を街の形に貼る。建物が画面の外でも地面は平面として続く"""
    x = (np.arange(W, dtype=F) + .5 - W / 2) / c["foc"]; y = (c["cy"] - np.arange(H, dtype=F) - .5) / c["foc"]; r, v, f = c["M"]
    d = x[None, :, None] * r + y[:, None, None] * v + f; zg = np.where(d[..., 2] < -1e-3, -c["eye"][2] / np.minimum(d[..., 2], -1e-3), 1e9); z = np.minimum(zb, zg); sky = z > 6e4
    im = sample(names, c["eye"][0] + d[..., 0] * z, c["eye"][1] + d[..., 1] * z, c["dist"] / c["foc"]); im *= np.where(zb < zg - .4, shade[..., 0], 1.0)[..., None]; im = .84 * (1 - np.exp(-im * gain / .58)); im[sky] = .02
    return im * np.array([.86, .88, .92], F) + np.array([.0, .004, .012], F)


# ---------------------------------------------------------------- 粒
def init(G, sp, photos):
    r = np.random.default_rng(21); E = G["E"]; ln = np.linalg.norm(E[:, 1] - E[:, 0], axis=1); w = ln * np.exp(-G["Er"] / 520) * (G["Er"] < R_CITY) * np.array([1.0, .9, .5])[G["Ek"]]
    k = r.choice(len(E), N_CITY, p=w / w.sum()); u = r.random((N_CITY, 1)).astype(F); T = E[k, 0] + (E[k, 1] - E[k, 0]) * u; h = r.random((N_CITY, 3)).astype(F)
    s = G["ship"]; m = np.isin(s.kind, (sp.EDGE, sp.HULL, sp.ROOF, sp.DETAIL, sp.COLUMN, sp.SOFFIT, sp.GLASS)) & (getattr(s, "grp", np.zeros(len(s.kind))) <= 0); S = s.seg[m]; w = np.linalg.norm(S[:, 1] - S[:, 0], axis=1) * (.25 + s.bri[m]); j = r.choice(len(S), N_SHIP, p=w / w.sum())
    TS = S[j, 0] + (S[j, 1] - S[j, 0]) * r.random((N_SHIP, 1)).astype(F); hs = r.random((N_SHIP, 3)).astype(F)
    for nm, P, hh in (("c", T, h), ("s", TS, hs)):
        rr = np.hypot(P[:, 0], P[:, 1]); Q[nm] = dict(T=P.astype(F), h=hh, r=rr.astype(F), o=np.stack([P[:, 0] / (rr + 6), P[:, 1] / (rr + 6), 0 * rr], 1).astype(F), J=np.c_[r.normal(0, 4.5, (len(P), 2)), np.zeros(len(P))].astype(F), pc=sample(photos, P[:, 0], P[:, 1], 1.0) * 1.25)


def flow(P, t):
    x, y, z = P.T; return np.stack([np.sin(.021 * y + 1.3 * t + .9 * np.sin(.013 * x + .4 * t)), np.sin(.019 * x - 1.1 * t + .8 * np.sin(.017 * y)), .6 * np.sin(.016 * (x + y) + .9 * t + .05 * z)], 1).astype(F)


def state(ev, BEAT, t):
    """いま動いている粒の出来事と、そのとき線をどれだけ残すか → (種類, 経過秒, 街の線, 船の線)"""
    for e in ev:
        a = t - e["beat"] * BEAT; k = e["kind"]
        if k == "form" and 0 <= a < 1.85: return k, a, float(ss(a, .75, 1.55)), float(ss(a, .55, 1.25))
        if k == "burst" and 0 <= a < 2.2: g = max(1 - a / .07, 0) + float(ss(a, .95, 2.1)); return k, a, .05 + .95 * min(1, g), .22 + .78 * min(1, g)
        if k == "drift" and 0 <= a: q = float(ss(a, .1, 1.4) * (1 - .55 * ss(a, 1.9, 3.3))); return k, a, 1 - .35 * float(ss(a, .9, 1.6)), 1 - .72 * q
    return None, 0, 1.0, 1.0


def place(kind, w, a, sel=None):
    """粒の位置・色・明るさ。船は遠いほど粒が重なるので、grains() で面積に合わせて弱める"""
    q = Q[w]; g = lambda k: q[k] if sel is None else q[k][sel]; T, h, r, o = g("T"), g("h"), g("r"), g("o"); n = len(T); col = np.broadcast_to(LINE, (n, 3)); al = np.ones(n, F)
    if kind == "form":                                                    # 写真の色の粒が巻き上がり、線の上に降りる
        d = .26 * np.minimum(r / 900, 1) + .22 * h[:, 0]; p = np.clip((a - d) / .95, 0, 1); e = np.maximum(np.sin(math.pi * p ** .72), 0) ** 1.4; k = ss(p, .15, 1)[:, None]
        P = T + g("J") * (1 - k); P = P + (flow(P, a * 2.2) * np.array([26, 26, 10], F) + np.array([0, 0, 1], F) * (14 + 62 * h[:, 1:2])) * e[:, None] * (.35 if w == "s" else 1)
        col = g("pc") * (1 - k) + LINE * k; al = ss(p, 0, .06) * (1 - ss(a, 1.25, 1.85))
    elif kind == "burst":                                                 # 着工の一撃: 街の粒は外へ押されて戻る。船は形を保ったまま震えるだけ
        if w == "s": P = T + (h - .5) * 1.5 * math.exp(-a / .35) + flow(T * 6, a * 9) * .28 * math.exp(-a / .8); al = al * (1 - ss(a, 1.0, 2.1))
        else:
            p = np.maximum(a - r / 620, 0); e = (1 - np.exp(-11 * p)) * np.exp(-2.6 * p) * 1.55; hot = np.exp(-((a * 620 - r) / 60) ** 2)[:, None]
            P = T + (o * (10 + 20 * h[:, :1]) + np.array([0, 0, 1], F) * (4 + 34 * h[:, 1:2] ** 2) + flow(T, a * 1.4) * 7) * e[:, None]; col = LINE + (ORG * 1.5 - LINE) * hot; al = al * (1 - ss(a, 1.0, 2.1))
    else:                                                                 # 問い: 船がほどけて漂い、決まらないまま半分もどる。街にも波が渡る
        if w == "s":
            p = ss(a - .1 - 1.1 * h[:, 0], 0, 1.5) * (1 - .62 * ss(a, 1.9 + .8 * h[:, 2:3].ravel(), 3.6)); P = T + (np.array([15, -5, 17], F) * (.3 + h[:, 1:2]) + flow(T * 2.2, a * 1.5) * 5.5) * p[:, None] * LOOSE[0]
            col = LINE + (ORG * 1.15 - LINE) * (.55 * p)[:, None]; al = al * ss(a, 0, .35)
        else:
            u = a - .95; p = np.maximum(u - r / 430, 0); e = (1 - np.exp(-8 * p)) * np.exp(-2.2 * p) * 1.5; hot = np.exp(-((u * 430 - r) / 55) ** 2)[:, None] if u > 0 else np.zeros((n, 1), F)
            P = T + (np.array([0, 0, 1], F) * (2 + 13 * h[:, 1:2] ** 2) + flow(T, a) * 3) * e[:, None]; col = LINE + (ORG * 1.6 - LINE) * hot; al = np.clip(e * 1.3 + hot[:, 0], 0, 1) * float(ss(u, 0, .1))
    return P.astype(F), col, al.astype(F)


def grains(kind, a, img, zb, c, proj, draw, W, H):
    for w in ("c", "s"):
        P, col, al = place(kind, w, a); p = proj(P, c); m = np.where((al > .01) & (p[:, 2] > 5) & (p[:, 0] > -30) & (p[:, 0] < W + 30) & (p[:, 1] > -30) & (p[:, 1] < H + 30))[0]
        if not len(m): continue
        p1 = proj(place(kind, w, a + 1 / 70, m)[0], c); p0 = p[m]; z = p0[:, 2]; r = np.clip((.20 if w == "c" else .13) * c["foc"] / z, .85, 2.6); fog = np.exp(-np.maximum(z - c["dist"], 0) / (c["dist"] * 1.2 + 700))
        b = al[m] * fog * np.clip(r * r * 1.25, .75, 5) * (((1.45 * min(1.0, (c["foc"] / c["dist"]) ** 2 / 4) if kind == "form" and DIVE else 1.45) if not ISLE else 1.45 * min(1.0, ISLE * (c["foc"] / c["dist"]) ** 2 / N_CITY)) if w == "c" else min(1.0, (800 if kind == "form" and DIVE else 2000) * (c["foc"] / c["dist"]) ** 2 / N_SHIP * (LOOSE[1] if kind == "drift" else 1)) * 1.1)
        draw(p0, p1, np.asarray(col)[m] * b[:, None], r, img, zb)
