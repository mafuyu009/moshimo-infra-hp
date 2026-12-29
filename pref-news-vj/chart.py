"""「夜の海図」の見た目。地図を線だけでなく面で塗り、場面ごとに画面全体の色を変える。色と演出は THEMES の表で差し替える。
film.py から bind() で描画の関数を受け取って使う。環境変数 FILM_THEME か topic の look.theme で選ぶ（base = 黒地に細線の前の見た目）。
地図の塗りは実データ（build_chart.py）。海の中の線は海岸からの距離で、水深ではない。
"""
import math, os
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, zoom

HERE = os.path.dirname(os.path.abspath(__file__)); F = np.float32
C3 = lambda *a: np.array(a, F)
THEMES = {
    "chart": dict(                                                        # A 夜の海図: 黄土の陸・深い青緑の海・朱
        ui=dict(ORG=(1.0, .36, .20), WHITE=(.99, .96, .88), GREY=(.74, .68, .52), ICE=(.42, .87, .83), SAND=(1.0, .76, .42), SOFT=(.93, .88, .74), SOFT2=(.93, .88, .74), DIM=(.88, .82, .66), HEAD=(1.0, .82, .38),
                INK=(.045, .050, .040), PLATE=(.99, .94, .80), HOT=(.40, .09, .045), BOX=(.030, .060, .060), SHIP=(1.0, .965, .86)),
        line=(1.0, .86, .44), edge=1.0, land=(.470, .372, .092), park=(.250, .370, .105), sea=(.012, .172, .196), shal=(.040, .335, .335), shore=(1.0, .87, .36), wave=(.30, .74, .68), roof=(.600, .480, .140), wall=(.275, .205, .052), haze=(.050, .175, .175), sky=(.014, .092, .104), grid=(1.0, .86, .50),
        ship_face=(.050, .062, .055), ship_lit=(.10, .105, .085), field=(.020, .205, .222), minor=(.82, .66, .26), road=(1.0, .90, .56),
        metal=((0, .072, .062, .038), (.18, .205, .162, .092), (.45, .520, .420, .245), (.75, .860, .755, .520), (1.0, 1.0, .97, .88)), tint=(1.05, .99, .84),
        scenes=dict(method=dict(land=(.400, .070, .042), park=(.360, .078, .048), sea=(.170, .022, .024), shal=(.230, .032, .030), roof=(.520, .105, .060), wall=(.245, .038, .028), line=(1.0, .42, .24), shore=(1.0, .50, .28), wave=(.55, .14, .10), haze=(.190, .026, .022), sky=(.120, .016, .016), field=(.310, .046, .030), minor=(.70, .20, .12), road=(.95, .38, .22), grid=(1.0, .45, .28), ship_face=(.070, .016, .014), ship_lit=(.16, .05, .035), accent=(1.0, .80, .34)),
                    last=dict(land=(.050, .130, .140), park=(.045, .150, .140), sea=(.010, .064, .080), shal=(.022, .130, .140), roof=(.075, .175, .185), wall=(.028, .080, .088), haze=(.018, .080, .092), sky=(.010, .048, .058), edge=.62, line=(.62, .84, .74), minor=(.16, .34, .34), road=(.92, .78, .40), field=(.014, .092, .104)),
                    court=dict(field=(.300, .232, .060)))),
    "phosphor": dict(                                                     # B 燐光: 緑一色
        ui=dict(ORG=(.70, 1.0, .26), WHITE=(.92, 1.0, .88), GREY=(.42, .62, .40), ICE=(.36, .95, .72), SAND=(.86, .98, .36), SOFT=(.76, .92, .72), SOFT2=(.76, .92, .72), DIM=(.62, .82, .58), HEAD=(.62, 1.0, .36), INK=(.012, .040, .016), PLATE=(.80, 1.0, .60), HOT=(.09, .25, .05), BOX=(.016, .050, .024), SHIP=(.90, 1.0, .80)),
        line=(.42, .98, .30), edge=.72, land=(.030, .125, .032), park=(.030, .165, .050), sea=(.004, .022, .010), shal=(.010, .052, .022), shore=(.62, 1.0, .36), wave=(.16, .60, .20), roof=(.050, .165, .045), wall=(.018, .066, .020), haze=(.010, .045, .016), sky=(.004, .016, .008), grid=(.40, 1.0, .40),
        ship_face=(.014, .040, .018), ship_lit=(.04, .10, .04), field=(.010, .058, .022), minor=(.24, .72, .22), road=(.46, .98, .36), metal=((0, .004, .014, .006), (.18, .030, .120, .040), (.45, .160, .460, .130), (.75, .560, .920, .380), (1.0, .95, 1.0, .88)), tint=(.62, 1.08, .60), scenes={}),
    "ice": dict(                                                          # C 青白の作戦室
        ui=dict(ORG=(.30, .80, 1.0), WHITE=(.95, .98, 1.0), GREY=(.48, .58, .70), ICE=(.38, .80, 1.0), SAND=(.86, .84, .92), SOFT=(.78, .86, .94), SOFT2=(.78, .86, .94), DIM=(.66, .76, .86), HEAD=(.92, .97, 1.0), INK=(.015, .025, .050), PLATE=(.92, .96, 1.0), HOT=(.03, .16, .28), BOX=(.020, .034, .064), SHIP=(.96, .98, 1.0)),
        line=(.62, .80, 1.0), edge=.62, land=(.050, .078, .130), park=(.050, .094, .140), sea=(.006, .013, .032), shal=(.013, .030, .062), shore=(.90, .97, 1.0), wave=(.22, .40, .62), roof=(.074, .108, .170), wall=(.028, .044, .080), haze=(.018, .032, .062), sky=(.006, .010, .026), grid=(.55, .75, 1.0),
        ship_face=(.020, .028, .046), ship_lit=(.06, .07, .09), field=(.016, .030, .066), minor=(.42, .56, .78), road=(.70, .84, 1.0), metal=((0, .006, .010, .022), (.18, .050, .076, .125), (.45, .270, .360, .480), (.75, .720, .820, .920), (1.0, 1.0, 1.0, 1.0)), tint=(.80, .92, 1.12), scenes={})}
TH, f, T, NAMES = None, None, {}, {}
ss = lambda x, a, b: (lambda q: q * q * (3 - 2 * q))(np.clip((x - a) / (b - a), 0, 1))
eo = lambda x: 1.0 if x >= 1 else float(1 - 2.0 ** (-10 * max(0, x)))


def pick(name):
    global TH; TH = THEMES.get(name); return TH


def bind(ns): global f; f = ns


def pal(nm, k):
    v = TH["scenes"].get(nm, {}).get(k, TH.get(k)); return C3(*v) if isinstance(v, tuple) else v


# ---------------------------------------------------------------- 下地
def mips(a, n):
    L = [a.astype(F)]
    while len(L) < n: a = L[-1]; a = a[: a.shape[0] // 2 * 2, : a.shape[1] // 2 * 2]; L.append((a[::2, ::2] + a[1::2, ::2] + a[::2, 1::2] + a[1::2, 1::2]) / 4)
    return L


def init():
    if T: return
    z = np.load(f"{HERE}/geo/takamatsu_chart.npz"); T["n"] = (mips(np.dstack([z["sea"] / 255, z["park"] / 255, np.minimum(z["dist"], 3000)]), 5), z["next"], 2.0); T["w"] = (mips(np.dstack([z["wsea"] / 255, 0 * z["wsea"], z["wdist"]]), 3), z["wext"], 32.0)
    h = z["wh"].astype(F)[::4, ::4]; x0, y1 = float(z["wext"][0]), float(z["wext"][3]); n = h.shape[0]; g = 128.0; h = gaussian_filter(h, .6); X, Y = np.meshgrid(x0 + (np.arange(n) * 4 + .5) * 32, y1 - (np.arange(n) * 4 + .5) * 32); P = np.stack([X, Y, h - 7], -1).astype(F)
    gy, gx = np.gradient(h, g); lit = (.62 * -gx + .50 * gy + .60) / np.sqrt(1 + gx * gx + gy * gy); a, b, c, d = P[:-1, :-1], P[1:, :-1], P[1:, 1:], P[:-1, 1:]; m = (np.maximum(np.maximum(h[:-1, :-1], h[1:, 1:]), np.maximum(h[1:, :-1], h[:-1, 1:])) > 14)
    tri = np.concatenate([np.stack([a, b, c], -2)[m], np.stack([a, c, d], -2)[m]]); T["hill"] = tri; T["hl"] = np.r_[lit[:-1, :-1][m], lit[:-1, :-1][m]].astype(F); T["hh"] = tri[:, 0, 2]


def tap(q, X, Y, px):
    """下地を読む。画素が粗く見える遠くほど粗い段を使う"""
    L, (x0, y0, x1, y1), res = q; out = np.zeros((len(X), 3), F); lv = np.clip(np.round(np.log2(np.maximum(px / res, 1))), 0, len(L) - 1).astype(np.int8)
    for k in np.unique(lv):
        m = lv == k; im = L[k]; h, w = im.shape[:2]; r = res * 2 ** k; u = np.clip((X[m] - x0) / r - .5, 0, w - 1.01); v = np.clip((y1 - Y[m]) / r - .5, 0, h - 1.01); i, j = u.astype(np.int32), v.astype(np.int32); a, b = (u - i)[:, None].astype(F), (v - j)[:, None].astype(F); s = im.reshape(-1, 3); o = j * w + i
        out[m] = (s[o] * (1 - a) + s[o + 1] * a) * (1 - b) + (s[o + w] * (1 - a) + s[o + w + 1] * a) * b
    return out


def ground(t, c, nm):
    """画素ごとに地面の位置を求め、陸・海・公園・海岸線・緯経線を塗る → (絵, X, Y, 奥行き)"""
    W, H = f["W"], f["H"]; e = c["eye"]; r, v, g = c["M"]; x = ((np.arange(W, dtype=F) + .5 - W / 2) / c["foc"])[None]; y = ((c["cy"] - np.arange(H, dtype=F) - .5) / c["foc"])[:, None]
    dz = x * r[2] + y * v[2] + g[2]; z = np.where(dz < -1e-4, -e[2] / np.minimum(dz, -1e-4), 1e9).astype(F); ok = z < 60000
    img = np.empty((H, W, 3), F); up = np.clip((c["cy"] - np.arange(H)) / 900, 0, 1)[:, None, None]; img[:] = pal(nm, "haze") * (1 - up) + pal(nm, "sky") * up
    X = e[0] + (x * r[0] + y * v[0] + g[0]) * np.minimum(z, 6e4); Y = e[1] + (x * r[1] + y * v[1] + g[1]) * np.minimum(z, 6e4); Xo, Yo, zo = X[ok], Y[ok], z[ok]
    px = zo / c["foc"]; fs = px / np.maximum((-dz * np.ones_like(X))[ok], .10)                      # 1画素が地上で何mか（横・奥行き）
    q = tap(T["w"], Xo, Yo, px); x0, y0, x1, y1 = T["n"][1]; m = (Xo > x0 + 5) & (Xo < x1 - 5) & (Yo > y0 + 5) & (Yo < y1 - 5)
    if m.any(): q[m] = tap(T["n"], Xo[m], Yo[m], px[m])
    sea, park, d = q[:, :1], q[:, 1:2], q[:, 2]; col = pal(nm, "land") + (pal(nm, "park") - pal(nm, "land")) * park; near = np.exp(-d / 260)[:, None]; sc = pal(nm, "sea") + (pal(nm, "shal") - pal(nm, "sea")) * near
    # 古い海図の「水線」: 海岸に平行な線。間隔は見えている縮尺に合わせて入れ替わり、ゆっくり沖へ動く
    w = np.zeros(len(d), F)
    for S in (9.0, 36.0, 144.0, 576.0):
        k = S / fs; vis = ss(k, 7, 16) * (1 - ss(k, 60, 150))
        if vis.max() > 0: u = np.sqrt(np.maximum(d, 0) / S) * 1.5 - t * .22; w = np.maximum(w, vis * np.clip(1.25 - np.abs(u - np.round(u)) * 2 * np.sqrt(np.maximum(d, 1) * S) / 1.5 / fs, 0, 1) * np.exp(-d / (S * 9)))
    sc = sc + pal(nm, "wave") * (.42 * w)[:, None]; col = col + (sc - col) * sea; col = col + (pal(nm, "shore") - col) * (.55 * np.exp(-d / (3.2 * fs)) * (sea[:, 0] > .5) * (1 - ss(fs, 30, 90)))[:, None]
    a = math.radians(f["ROT"]); E, N = Xo * math.cos(a) + Yo * math.sin(a), -Xo * math.sin(a) + Yo * math.cos(a); k = np.zeros(len(d), F)      # 真北に合わせた方眼
    for S in (100.0, 500.0, 2500.0, 12500.0):
        vis = ss(S / fs, 60, 150) * (1 - ss(S / px, 700, 1500)); du, dn = np.abs(E - np.round(E / S) * S) / fs, np.abs(N - np.round(N / S) * S) / fs; k = np.maximum(k, vis * np.maximum(np.clip(1.1 - np.minimum(du, dn), 0, 1) * .16, np.clip(1.6 - np.minimum(du, dn), 0, 1) * (np.maximum(du, dn) < 11) * .75))
    col = col + (pal(nm, "grid") - col) * k[:, None]; R = np.hypot(Xo, Yo)
    for t0, amp in f["HITS"]:                                             # 拍で広がる輪が、地面そのものを照らして通る
        dt = t - t0
        if 0 < dt < 2.0: rr = 40 + 620 * dt * (1 + .35 * (c["dist"] > 800) * 3); b = np.exp(-np.maximum(rr - R, 0) / (rr * .16)) * (R <= rr) * math.exp(-dt / .7) * amp; col = col + (C3(*f["ORG"]) * .8 - col) * (b * .42)[:, None]
    if nm == "split": col = sides(col, Xo, t)
    hz = 1 - np.exp(-np.maximum(zo - c["dist"] * 1.15, 0) / (c["dist"] * 2.4 + 2600)); img[ok] = col + (pal(nm, "haze") - col) * hz[:, None]; return img, X, Y, z


SIDE = C3(.035, .285, .290), C3(.370, .220, .065)                         # 左右の地の色。相対輝度を揃えてある


def split_on(t):
    a = (t - f["SC"]["split"][0]) / f["BEAT"]; return float(ss(a, .2, 1.8)), float(ss(a, 2.2, 3.8)), a


def sides(col, X, t):
    """争点: 左右を同じ広さ・同じ明るさの2色で塗り分ける。模様は中央から外へ左右対称に動く"""
    l, r, a = split_on(t); y = col @ C3(.30, .59, .11); y = (.58 + .42 * y / .36)[:, None]; L, R = SIDE
    p = np.mod(np.abs(X) / 26 - a * .55, 1.0); band = (1 + .55 * np.clip(1 - np.abs(p - .5) * 5, 0, 1))[:, None]; s = np.where(X[:, None] < 0, L * (.35 + .65 * l), R * (.35 + .65 * r)); return s * y * band


def hills(img, zb, c, nm):
    P = T["hill"]; q = f["view"](P.reshape(-1, 3), c).reshape(-1, 3, 3); z = q[..., 2]; ok = (z > 60).all(1)
    if not ok.any(): return
    L, h = T["hl"][ok], T["hh"][ok]; col = pal(nm, "land") * (.55 + .75 * L)[:, None] * (1 + .10 * np.minimum(h // 60, 6))[:, None]; col = col + (pal(nm, "park") - col) * (.45 * np.clip(h / 120, 0, 1))[:, None]
    hz = 1 - np.exp(-np.maximum(z[ok].mean(1) - c["dist"] * 1.15, 0) / (c["dist"] * 2.4 + 2600)); col = col + (pal(nm, "haze") - col) * hz[:, None]; p = f["ca"](f["scr"](q[ok], c).reshape(-1, 9)); f["L"].raster(len(p), f["fp"](p), f["fp"](f["ca"](col)), f["W"], f["H"], f["fp"](img), f["fp"](zb))


def faces(n, ctr, vd, c, nm, t):
    """建物の面: 屋根は明るい黄土、壁は向きで暗く"""
    lit = np.abs(n @ C3(.62, .42, .30)); roof = np.abs(n[:, 2]) > .7; col = np.where(roof[:, None], pal(nm, "roof"), pal(nm, "wall") * (.55 + 1.0 * lit)[:, None])
    if nm == "split": col = sides(col, ctr[:, 0], t)
    d = np.linalg.norm(vd, axis=1); hz = 1 - np.exp(-np.maximum(d - c["dist"] * 1.15, 0) / (c["dist"] * 2.4 + 2600)); return col + (pal(nm, "haze") - col) * hz[:, None]


def shade(img, y0, y1, al, soft=120):
    y = np.arange(img.shape[0], dtype=F); m = np.clip((y - y0 + soft) / soft, 0, 1) * np.clip((y1 + soft - y) / soft, 0, 1); m = ((m * m * (3 - 2 * m)) * al * .92)[:, None, None]; img += (pal(f["scene"](f["now"][0]), "sky") * .55 - img) * m


def field(nm, c):
    """地図を出さない場面の地の色"""
    W, H = f["W"], f["H"]; y, x = np.mgrid[0:H, 0:W].astype(F); k = np.exp(-(((x - W / 2) / 760) ** 2 + ((y - c["cy"]) / 820) ** 2)); return pal(nm, "field") * (.45 + .75 * k)[..., None]


# ---------------------------------------------------------------- 地面に置く地名: カット(開始拍)ごとに 名前・位置・字の高さ(m)
PLACE = {0: [("高松市", -430, -900, 270), ("玉藻公園", -1230, 420, 105)],
         72: [("瀬戸内海", -700, 845, 47)], 76: [("瀬戸内海", -700, 845, 47)]}


def names(img, X, Y, z, c, cut, al):
    r = c["M"][0][:2]; r = r / np.hypot(*r); u = C3(-r[1], r[0])
    for tx, x0, y0, size in PLACE.get(cut, []):
        if tx not in NAMES:
            ft = f["font"]("j", 96); w = int(ft.getlength(tx) + 96 * .16 * (len(tx) - 1)); im = Image.new("L", (w + 40, 150), 0); from PIL import ImageDraw; d = ImageDraw.Draw(im); x = 20
            for ch in tx: d.text((x, 10), ch, fill=255, font=ft); x += ft.getlength(ch) + 96 * .16
            NAMES[tx] = np.asarray(im, F) / 255
        g = NAMES[tx]; k = size / 96.0; hw, hh = g.shape[1] * k / 2, g.shape[0] * k / 2; q = f["proj"](np.array([[x0 + r[0] * a * hw + u[0] * b * hh, y0 + r[1] * a * hw + u[1] * b * hh, 0] for a in (-1, 1) for b in (-1, 1)], F), c)
        if (q[:, 2] < 5).any(): continue
        x1, y1, x2, y2 = max(0, int(q[:, 0].min())), max(0, int(q[:, 1].min())), min(f["W"], int(q[:, 0].max()) + 2), min(f["H"], int(q[:, 1].max()) + 2); px = size * c["foc"] / q[:, 2].mean(); sl = (c["eye"][2] / np.linalg.norm(c["eye"] - np.array([x0, y0, 0]))); a = al * float(ss(px, 11, 20) * (1 - ss(px, 190, 330)) * ss(sl, .28, .45))      # 低い角度では読めないので出さない
        if x1 >= x2 or y1 >= y2 or a < .01: continue
        dx, dy = X[y1:y2, x1:x2] - x0, Y[y1:y2, x1:x2] - y0; U = (dx * r[0] + dy * r[1] + hw) / k - .5; V = (hh - dx * u[0] - dy * u[1]) / k - .5; m = (U > 0) & (V > 0) & (U < g.shape[1] - 1.01) & (V < g.shape[0] - 1.01); i, j = U[m].astype(int), V[m].astype(int); p, s = U[m] - i, V[m] - j
        v = (g[j, i] * (1 - p) + g[j, i + 1] * p) * (1 - s) + (g[j + 1, i] * (1 - p) + g[j + 1, i + 1] * p) * s; b = img[y1:y2, x1:x2]; b[m] += (C3(*f["PLATE"]) - b[m]) * (v * a)[:, None]


# ---------------------------------------------------------------- 金属と写真を、この世界の色へ
def solid(c, city=True):
    """建物と体育館が写っている所 = 1。金属の暗い面から下の地図が透けないように"""
    W, H = f["W"], f["H"]; m, zb = np.zeros((H, W, 3), F), np.full((H, W), 1e9, F)
    for tri in ((f["G"]["T"],) if city else ()) + (f["G"]["ship"].tri,):
        q = f["view"](tri.reshape(-1, 3), c).reshape(-1, 3, 3); p = f["ca"](f["scr"](q[(q[..., 2] > 2).all(1)], c).reshape(-1, 9)); f["L"].raster(len(p), f["fp"](p), f["fp"](np.ones((len(p), 3), F)), W, H, f["fp"](m), f["fp"](zb))
    return gaussian_filter(m[..., :1], (.6, .6, 0))


def metal(x, nm, shot, t=0.0, c=None):
    """白銀の金属を真鍮へ。明るさだけを読んで色を当て直す。橙だった所は差し色、争点の左右の光は二者の色に"""
    lum = x @ C3(.30, .59, .11); mx, mn = x.max(-1), x.min(-1); sat = (mx - mn) / np.maximum(mx, .02); st = np.array(TH["metal"], F); ramp = lambda s, l: np.stack([np.interp(l, s[:, 0], s[:, q]) for q in (1, 2, 3)], -1).astype(F); out = ramp(st, lum); body = lambda col, l: C3(*col) * np.minimum(l * 1.7, 1)[..., None] + np.maximum(l - .62, 0)[..., None] * .9
    if shot == "duel": half = (np.arange(x.shape[1]) < x.shape[1] / 2)[None, :, None]; out = out * .30 + np.where(half, body(f["ICE"], lum), body(f["SAND"], lum)) * .70
    else: w = (ss(sat, .30, .62) * (x[..., 0] > x[..., 2]))[..., None]; ac = pal(nm, "accent") if pal(nm, "accent") is not None else C3(*f["ORG"]); out = out + (ac * np.minimum(lum * 1.5, .92)[..., None] - out) * w * (.9 if shot != "city" else .6)
    k = np.clip(lum * 4.5, 0, 1)[..., None]; H, W = lum.shape; y = np.linspace(0, 1, H, dtype=F)[:, None, None]; bg = pal(nm, "field") * (.35 + .75 * np.exp(-((y - .60) / .34) ** 2))
    if shot in ("city", "sweep", "tile", "last"): bg = ground(t, c, nm)[0]; k = np.clip((lum - .035) * 6, 0, 1)[..., None]; k = k if shot == "city" else np.maximum(k, solid(c)); out = out * (1.35 if shot == "city" else 1.12)      # 街が写る場面は、塗り地図の上に金属を立てる
    else: m = solid(c, False); n = 1 - m; g = gaussian_filter(np.concatenate([out * n, lum[..., None] * n, n], -1), (5, 5, 0)); g = g[..., :4] / np.maximum(g[..., 4:], 1e-3); out = out * m + g[..., :3] * n; k = k * m + ss(g[..., 3:], .04, .62) * n      # 床の映り込みは、境目を切り抜かずに地の色へ溶かす
    if nm == "split": l, r, _ = split_on(f["now"][0]); s = (np.arange(W) < W / 2)[None, :, None]; bg = np.where(s, SIDE[0] * (.35 + .65 * l), SIDE[1] * (.35 + .65 * r)) * (.45 + .60 * np.exp(-((y - .60) / .34) ** 2))
    return (out + bg * (1 - k)).astype(F)


def tint(im): g = im @ C3(.30, .59, .11); return (im * .74 + g[..., None] * .26) * C3(*TH["tint"])


def wipe(img, base, al):
    """写真から塗り地図へ: 光る線が上から下へ降り、通った所から地図に変わる"""
    H = img.shape[0]; y = np.arange(H, dtype=F); e = (1 - al) * (H + 60) - 30; k = np.clip((e - y) / 2, 0, 1)[:, None, None]; img[:] = img + (base - img) * k; d = np.abs(y - e); img += (np.exp(-(d / 2.4) ** 2) * 1.1 + np.exp(-d / 26) * .5)[:, None, None] * C3(*f["HEAD"])


# ---------------------------------------------------------------- 仕上げ
def even(img, t):
    """争点: 二者が出そろったら、左右の明るさ（相対輝度の平均）を毎コマ同じにする"""
    _, w, _ = split_on(t); lin = lambda v: np.where(v <= .04045, v / 12.92, ((v + .055) / 1.055) ** 2.4); q = np.clip(img[560:1700:4, ::4], 0, 1); y = lin(q) @ C3(.2126, .7152, .0722); n = y.shape[1] // 2; a, b = float(y[:, :n].mean()), float(y[:, n:].mean())
    g = np.clip((b / a) ** (.5 / 2.2), .75, 1.33); g = 1 + (g - 1) * w; W = img.shape[1]; img[:, :W // 2] *= g; img[:, W // 2:] /= g


def finish(img, t, i):
    if f["scene"](t) == "split": img = img.copy(); even(img, t)
    W, H = f["W"], f["H"]; sm = np.maximum(img.reshape(H // 4, 4, W // 4, 4, 3).mean((1, 3)) - .42, 0); bl = np.stack([gaussian_filter(sm[..., q], 2.2) * .55 + gaussian_filter(sm[..., q], 9) * .50 for q in range(3)], -1); img = img + np.stack([zoom(bl[..., q], 4, order=1) for q in range(3)], -1)
    u = t - f["cut_at"](t)[0] * f["BEAT"]; ms, mu, _ = f["steel"](t); u = min(u, mu) if ms else u; k = max(0.0, 1 - u / .24) if t > .2 and f["shot"](t)[1] < .5 else 0.0
    if k > 0:                                                             # カットの瞬間: 画面が升目にほどけて組み直る（色ずれのノイズの代わり）
        r = np.random.default_rng([31, int(t * 15)]); B = 60; g = img.reshape(H // B, B, W // B, B, 3); mean = g.mean((1, 3)); n = gaussian_filter(r.random((H // B, W // B)), .8); m = n < np.quantile(n, min(.62, k * .75)); mean = mean * (.75 + .7 * r.random(mean.shape[:2])[..., None]); g = np.where(m[:, None, :, None, None], mean[:, None, :, None], g); img = g.reshape(H, W, 3)
    if "v" not in T: y, x = np.mgrid[0:H, 0:W].astype(F); T["v"] = (1 - .20 * np.clip(((x / W - .5) / .66) ** 2 + ((y / H - .56) / .70) ** 2, 0, 1))[..., None]; T["g"] = np.random.default_rng(3).normal(0, .010, (H + 64, W + 64, 1)).astype(F)
    a, b = np.random.default_rng([3, i]).integers(0, 64, 2); return (img * T["v"] + T["g"][a:a + H, b:b + W]).astype(F)


def yr(s): p = [int(q) for q in s.split("-")]; return p[0] + (p[1] - 1 + (p[2] if len(p) > 2 else 1) / 31) / 12


LX = lambda y: 96 + 868 * (y - 2012.0) / 15.0                              # 年 → 画面の x


def timeline(img, t):
    """経緯: 光る縦線が、実際の日付の間隔どおりに年表を進む。過ぎた時間の側は色が抜ける（使われないまま経った時間）"""
    D, BEAT = f["D"], f["BEAT"]; a = t - f["SC"]["log"][0]; x = LX(2012.0) - 40
    for e in D["log"]: x += (LX(yr(e["clock"])) - x) * eo((a - e["beat"] * BEAT + .02) / .62) if a > e["beat"] * BEAT - .02 else 0
    H, W = img.shape[:2]; X = np.arange(W, dtype=F); k = 1 / (1 + np.exp(np.clip((X - x) / 2.0, -40, 40))); k = k[None, :, None]; g = (img @ C3(.30, .59, .11))[..., None]; hot = np.clip((img[..., :1] - img[..., 2:]) * 2.2 - .75, 0, 1) * (img[..., :1] > .6); dry = g * C3(.46, .74, .78) * .74 + C3(.006, .030, .036); img[:] = img + (dry - img) * (k * (1 - .8 * hot))
    n = gaussian_filter(np.random.default_rng([8, int(t * 15)]).random(H // 6 + 2), 1.1); n = np.interp(np.arange(H) / 6, np.arange(len(n)), n); n = ((n - n.min()) / (np.ptp(n) + 1e-6)) ** 3; d = np.abs(X - x)[None]; v = (np.exp(-(d / 2.2) ** 2) * 1.2 + np.exp(-d / (7 + 26 * n[:, None])) * .60 + np.exp(-d / 80) * .16); y = np.arange(H); v *= (.30 + .70 * ss(y, 1010, 1080))[:, None] * ss(y, 540, 640)[:, None] * (1 - ss(y, 1700, 1860))[:, None]; img += v[..., None] * C3(*f["HEAD"])
    return x


def timeruler(img, t, x):
    y = 1066; text, line, rect = f["text"], f["line"], f["rect"]; line(img, (LX(2012), y), (LX(2027), y), 2, f["PLATE"], .75)
    for q in range(2012, 2028):
        big = q % 5 == 0 or q == 2012; line(img, (LX(q), y), (LX(q), y + (16 if big else 9)), 2, f["PLATE"], .8)
        if big or q == 2027: text(img, str(q), LX(q), y + 42, 22, "m", f["PLATE"], .9, align="l" if q == 2012 else "r" if q == 2027 else "c")
    for e in f["D"]["log"]:
        if LX(yr(e["clock"])) <= x + 3: q = LX(yr(e["clock"])); rect(img, q - 5, y - 13, q + 5, y - 3, f["ORG"])


# ---------------------------------------------------------------- 枠と窓
def tabs(img, t, nm):
    """上の見出し: 6章のタブ。いまの章を朱で塗る。下の24目盛りは曲の24小節（＝動画の進み）"""
    A = f["D"]["agenda"]; no = [k for k, _ in A]; o = f["ORDER"]; w, x0 = 156, 60; rect, text = f["rect"], f["text"]
    for q, (k, ja) in enumerate(A):
        x = x0 + q * (w + 4.8); now, done = k == nm, o.index(k) < o.index(nm); u = t - f["SC"][k][0]; rect(img, x, 236, x + w, 278, f["BOX"], .82)
        if done: rect(img, x, 236, x + w, 278, f["HEAD"], .26)
        if now: rect(img, x, 236, x + w * eo(u / .3), 278, f["ORG"])
        text(img, ja, x + w / 2, 267, 27, "j" if now else "k", (f["INK"] if sum(p * q for p, q in zip(f["ORG"], (.30, .59, .11))) > .6 else f["WHITE"]) if now else f["PLATE"] if done else f["GREY"], align="c")
    n = 24; s = (960 - (n - 1) * 4) / n; b = t / f["BAR"]
    for q in range(n):
        x = x0 + q * (s + 4); rect(img, x, 285, x + s, 291, f["PLATE"], .22)
        if b > q: rect(img, x, 285, x + s * min(1, b - q), 291, f["HEAD"], .95)


def window(img, x, y, w, h, src, X, Y, half, title, sub, u, to=None, zoom_=.0):
    """写真の窓。実際の空中写真を切り出して、少しずつ寄る。to = 引き出し線の先"""
    if u <= 0: return
    k = eo(u / .30); line, rect, text = f["line"], f["rect"], f["text"]; hs = half * (1 - zoom_ * min(1, u / 5)); r = 2 * hs / w; gx, gy = np.meshgrid(X + (np.arange(w) + .5) * r - hs, Y - (np.arange(h) + .5) * r + hs * h / w)
    if to is not None: a = np.array([x + w if to[0] > x + w else x, y + h / 2]); b = np.asarray(to[:2]); line(img, a, a + (b - a) * k, 2.5, f["PLATE"], .9)
    im = tint(f["lk"].sample(src, gx, gy, r)); im = .92 * (1 - np.exp(-im * 1.5)); hh = max(2, int(h * k)); y0 = y + (h - hh) // 2; img[y0:y0 + hh, x:x + w] = im[(h - hh) // 2:(h - hh) // 2 + hh]
    for p, q in (((x, y0), (x + w, y0)), ((x, y0 + hh), (x + w, y0 + hh)), ((x, y0), (x, y0 + hh)), ((x + w, y0), (x + w, y0 + hh))): line(img, p, q, 2, f["PLATE"], .95)
    if title: rect(img, x - 1, y - 34, x - 1 + (w + 2) * k, y, f["PLATE"]); text(img, title, x + 9, y - 9, 24, "j", f["INK"], u=u - .05)
    if sub: rect(img, x, y + h - 27, x + w, y + h, f["INK"], .72 * k); text(img, sub, x + 9, y + h - 7, 19, "k", f["WHITE"], u=u - .15)


def compass(img, c, u):
    """真上から見る場面に、海図の方位盤。北は実際の北"""
    line, text = f["line"], f["text"]; k = eo(u / .7); rot = math.radians(90 + f["ROT"]); P = lambda r, d: f["proj"](np.array([r * math.cos(rot - math.radians(d)), r * math.sin(rot - math.radians(d)), 0], F), c)
    for d in range(0, int(360 * k), 5): r = 45.5 if d % 30 == 0 else 44.2 if d % 10 == 0 else 43.3; line(img, P(42.3, d), P(r, d), 2.5 if d % 30 == 0 else 1.6, f["HEAD"], .85)
    q = np.array([P(42.3, d)[:2] for d in np.linspace(0, 360 * k, 121)])
    for a, b in zip(q[:-1], q[1:]): line(img, a, b, 2, f["HEAD"], .85)
    if k > .9: n = P(48.6, 0); text(img, "N", n[0], n[1] + 12, 34, "s", f["HEAD"], align="c")


def hud(img, t, i, c, nm):
    text, D = f["text"], f["D"]; SC, BEAT = f["SC"], f["BEAT"]; X0, X1 = 60, 1020; ph = f["shot"](t)[1]; f["shade"](img, -200, 400 + 140 * ph, .46 + .14 * ph, 200); f["shade"](img, 1650, 2200, .34, 150); tabs(img, t, nm); P = D["pref"]
    text(img, P["en"], X0 - 3, 362, 66, "s", f["HEAD"]); text(img, f"PREF.{P['code']}  {P['city']}", X0, 398, 24, "m", f["GREY"]); day, du = D["as_of"], 9.0
    if nm == "id": u0 = t - SC["id"][0] - 2 * BEAT; day, du = ("1964-08-10", u0) if u0 >= 0 else (D["as_of"], 9)
    if nm == "log": e = [q for q in D["log"] if (t - SC["log"][0]) / BEAT >= q["beat"] - .01][-1]; day, du = e["clock"], t - SC["log"][0] - e["beat"] * BEAT
    if nm in ("form", "split", "court") and t - SC[nm][0] < .4: du = t - SC[nm][0]
    text(img, day, X1, 356, 52, "n", f["WHITE"], align="r", u=du, cps=40, seed=1); text(img, f"{D['obj']['lat']:.4f} N  {D['obj']['lon']:.4f} E", X1, 398, 24, "m", f["GREY"], align="r"); text(img, f"HDG {c['hdg']:05.1f}   ALT {c['alt']:06.1f} M", X1, 432, 24, "m", f["GREY"], align="r")
    if nm in ("hook", "last", "court"): text(img, f"BLDG {f['G']['near']} IN 300 M", X1, 466, 24, "m", f["GREY"], align="r")
