"""冒頭: 日本列島から現地まで一気に寄る。

高さ 2,600 km から最初のカットの終わり（4拍目）まで、高さの対数で加速と減速をつけて降りる。9.8 km より下は、これまでの冒頭と同じカメラの道を通る。
絵は build_zoom.py が作った地図の重ね。写真と粒が始まる時刻は、これまでと同じ高さで起きるように、この動きから逆算する。
"""
import ctypes, json, math, os
import numpy as np
from PIL import Image
from place import EP, ROT, LON, LAT, C, S

F = np.float32; HERE = os.path.dirname(os.path.abspath(__file__)); TOP, JOIN, END = 2.6e6, 9800.0, 4                 # 始まりの高さ(m), これまでの道に乗る高さ, 着く拍
A_, B_, EDGE = 2.5, 1.9, .05; R = 6371000.0
ORG, LINE = np.array([1.0, .43, .19], F), np.array([.80, .88, 1.0], F)
_u = np.linspace(0, 1, 2001); _b = np.cumsum(_u ** A_ * (1 - _u) ** B_); _s = (1 - EDGE) * _b / _b[-1] + EDGE * _u
L = {}


def centre():
    """列島の真ん中が、大きな文字の下に来るときの、カメラの狙い"""
    p0, l0, l, p = map(math.radians, (LAT, LON, 137.3, 37.9)); k = math.acos(math.sin(p0) * math.sin(p) + math.cos(p0) * math.cos(p) * math.cos(l - l0)); g = k / math.sin(k) * R
    e, n = g * math.cos(p) * math.sin(l - l0), g * (math.cos(p0) * math.sin(p) - math.sin(p0) * math.cos(p) * math.cos(l - l0)) - 35 * TOP / 1500; return C * e - S * n, S * e + C * n


J0 = centre()


def dist(c, u):
    """場面の進み u (0〜1) → 高さ(m)"""
    d1 = c[3][2]; return TOP * (d1 / TOP) ** float(np.interp(u, _u, _s))


def pose(c, u):
    a, b = c[2], c[3]; d = dist(c, u)
    if d <= JOIN: v = math.log(d / a[2]) / math.log(b[2] / a[2]); return [p + (q - p) * v if i != 2 else d for i, (p, q) in enumerate(zip(a, b))]
    q = math.log(TOP / d) / math.log(TOP / JOIN); az0 = a[0] + ((ROT - 90 - a[0] + 180) % 360 - 180); w = (d / TOP) ** 1.45 * (1 - q * q * (3 - 2 * q)); r = q ** 1.6 * (1 + 1.6 * (1 - q))
    return [az0 + (a[0] - az0) * min(1, r), 89.7 + (a[1] - 89.7) * q ** 4, d, a[3] + J0[0] * w, a[4] + J0[1] * w, a[5], a[6], a[7]]


def beat_at(c, d):
    """高さ d を通る拍"""
    return float(np.interp(math.log(TOP / d) / math.log(TOP / c[3][2]), _s, _u)) * END


def retime(D, c):
    """写真の切り替えと粒の始まりを、これまでの冒頭と同じ高さに合わせる"""
    old = lambda b: c[2][2] * (c[3][2] / c[2][2]) ** (1 - (1 - b / 4) ** 2.1); p = D["look"]["photos"][0]; s0, s1 = p["steps"]; at = beat_at(c, old(s1["at"]))
    p.update(len=at + p["len"] - s1["at"] + .25, steps=[dict(s0, by="国土地理院  Landsat 8"), dict(s0, at=beat_at(c, 14000)), dict(s1, at=at)]); g = D["look"]["grains"][0]; g["beat"] = beat_at(c, old(g["beat"])) - .25


def load():
    """地図の重ね。8ビット（平方根で詰めた値）のまま持ち、読んだ所だけ明るさに戻す"""
    if not L:
        import looks as lk
        for g in (20, 40, 80, 160, 320, 640, 1280, 2560): L[g] = np.asarray(Image.open(f"{HERE}/geo/zoom_{EP}_{g}.jpg").convert("RGB"))
        # 現地に近い段ほど、続きで見せる衛星写真（photo_sat）の色と明るさへ寄せる
        P, (x0, y0, x1, y1) = lk.load("photo_sat"); q = P[2]; r = (x1 - x0) / q.shape[1]; a = q[int((y1 - 5000) / r):int((y1 + 5000) / r), int((-5000 - x0) / r):int((5000 - x0) / r)]; b = (L[20][750:1250, 750:1250].astype(F) / 255) ** 2 * 1.4
        m = np.clip(a.mean((0, 1)) / b.mean((0, 1)), .25, 1.5); m = m.mean() + (m - m.mean()) * .6; L["m"] = {g: (m ** (1 - float(ss(math.log2(g / 20), 0, 6)))).astype(F) for g in (20, 40, 80, 160, 320, 640, 1280, 2560)}; L["match"] = m
        L["line"] = dict(np.load(f"{HERE}/geo/zoom_{EP}.npz"))
    return L


def ss(x, a, b): x = np.clip((x - a) / (b - a), 0, 1); return x * x * (3 - 2 * x)


def paint(c, W, H, bil):
    """真上近くから見た地図。1画素の大きさに合わせて、隣り合う2段を混ぜる"""
    Q = load(); x = (np.arange(W, dtype=F) + .5 - W / 2) / c["foc"]; y = (c["cy"] - np.arange(H, dtype=F) - .5) / c["foc"]; r, v, f = c["M"]; d = x[None, :, None] * r + y[:, None, None] * v + f; z = -c["eye"][2] / np.minimum(d[..., 2], -1e-3)
    X, Y = c["eye"][0] + d[..., 0] * z, c["eye"][1] + d[..., 1] * z; px = c["dist"] / c["foc"]; k = math.log2(px / 20); out = None
    for n in range(min(7, int(max(0, k)) + 3), max(0, int(math.floor(k))) - 1, -1):
        g = 20 * 2 ** n; im = Q[g]; h = im.shape[0] * g / 2; s = (bil(im, (X + h) / g, (h - Y) / g) / 255) ** 2 * (1.4 * Q["m"][g]); w = float(np.clip(n + 1 - k, 0, 1)) if n < k else 1.0
        if out is None: out = s; continue
        e = np.minimum(h - np.abs(X), h - np.abs(Y)); out += (s - out) * (ss(e, 0, h * .12) * w)[..., None]
    out = .84 * (1 - np.exp(-out / .58)); return out * np.array([.86, .88, .92], F) + np.array([.0, .004, .012], F)


def lines(img, c, draw):
    """海岸線、県境、対象の県。降りるにつれて消える"""
    q = load()["line"]; px = c["dist"] / c["foc"]; zb = np.full(img.shape[:2], 1e9, F); a = float(ss(math.log2(px), 7.0, 10.2)); far = np.hypot(img.shape[0], img.shape[1]) * px
    for k, col, al, w in (("coast", LINE, .34 * a, 1.2), ("inner", LINE, .15 * a, 1.0), ("pref", ORG, 1.15 * float(ss(math.log2(px), 5.2, 7.6)), 2.6)):
        if al < .01: continue
        s = q[k]; s = s[np.hypot(s[:, 0, 0] - c["eye"][0], s[:, 0, 1] - c["eye"][1]) < far]
        if len(s): draw(img, zb, np.concatenate([s, np.zeros((len(s), 2, 1), F)], 2), np.tile(col * al, (len(s), 1)), np.full(len(s), w, F), c)


def plane(c0, c1, W, H):
    """c1 の画面の位置 → 同じ地面の、c0 の画面での位置（3x3の行列）"""
    r, v, f = (np.asarray(k, float) for k in c1["M"]); K = np.array([[1 / c1["foc"], 0, (.5 - W / 2) / c1["foc"]], [0, -1 / c1["foc"], (c1["cy"] - .5) / c1["foc"]], [0, 0, 1]]); D_ = np.stack([r, v, f], 1) @ K          # 画素→向き
    e1, e0 = np.asarray(c1["eye"], float), np.asarray(c0["eye"], float); G = np.outer(e1 - e0, D_[2]) - e1[2] * D_                          # 地面の点 - c0の目（同次）
    q = np.asarray(c0["M"], float) @ G; return np.array([[c0["foc"], 0, W / 2], [0, -c0["foc"], c0["cy"]], [0, 0, 1]]) @ q


def blur(img, cams, c, L_, seed, n=18):
    """シャッターが開いている間の動きを、地面に沿って重ねる。cams は開いている間のカメラ（等間隔）。計算は engine.c の zblur"""
    H, W = img.shape[:2]; M = np.ascontiguousarray(np.stack([plane(c, k, W, H) for k in cams])); q = lambda m, x, y: np.array([m[0] @ (x, y, 1), m[1] @ (x, y, 1)]) / (m[2] @ (x, y, 1))
    if max(np.abs(q(M[0], x, y) - q(M[-1], x, y)).sum() for x in (0, W - 1) for y in (H // 2, H - 1)) < 1.5: return img
    img = np.ascontiguousarray(img, F); out = np.zeros_like(img); jit = np.random.default_rng([11, seed]).random((H, W), F); p = lambda a, t=ctypes.c_float: a.ctypes.data_as(ctypes.POINTER(t))
    L_.zblur(p(img), W, H, p(M, ctypes.c_double), len(M), n, p(jit), p(out)); return out


if __name__ == "__main__":
    # 音の編集: FILM_OPEN=japan EP=題材 python3 zoom.py EDIT.json OUT.json   v2の音だけを使う。粒の音は粒の新しい時刻へ動かし、落ちていく風・写真の切り替わり・着地に1つずつ足す
    import sys, film as fm
    B = fm.BEAT; d = json.load(open(sys.argv[1], encoding="utf-8")); I = d["items"]; P = fm.D["look"]["photos"][0]["steps"]; g = fm.D["look"]["grains"][0]["beat"] * B; mv = g - .75 * B
    for x in I:
        if x[1] in ("base.11", "base.12", "base.13") and x[3] < 2: x[3] = round(x[3] + mv, 4)
    n = max(x[0] for x in I); add = [("base.19", .32, 5), ("base.23", P[2]["at"] * B, -5), ("base.21", 4 * B, -1)]; d["items"] = I + [[n + 1 + k, c, c, round(t, 4), q, 1] for k, (c, t, q) in enumerate(add)]
    json.dump(d, open(sys.argv[2], "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":")); print(EP, "粒の音を", round(mv, 2), "秒うしろへ", d["items"][-3:])
