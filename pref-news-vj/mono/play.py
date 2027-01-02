"""2本に共通の土台: 現像、顔の置き方、台詞、字幕、書き出し。線の道具は ../desk/pen.py"""
import json, math, os, subprocess, sys
import numpy as np
import skia
from scipy.ndimage import zoom
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "desk")); sys.path.insert(0, HERE)
import dev, pen
from pen import *
import shapes as sh
import shapes2 as s2
import shapes3 as s3

F = np.float32; W, H, FPS = 1080, 1920, 30
MED = skia.SamplingOptions(skia.CubicResampler.Mitchell())


# ---------------------------------------------------------------- 現像
def fitz(x, h, w): return np.clip(np.stack([zoom(x[..., c], (h / x.shape[0], w / x.shape[1]), order=2) for c in range(x.shape[-1])], -1), 0, None)[:h, :w].astype(F)
def png(p, y, a=None): skia.Image.fromarray(np.dstack([(y * 255 + .5).astype("u1"), np.full(y.shape[:2], 255, "u1") if a is None else (a * 255 + .5).astype("u1")]), skia.kRGBA_8888_ColorType, skia.kUnpremul_AlphaType).save(p, skia.kPNG)
def ramp(n, a, b, g=24): k = np.arange(n); return np.minimum(k / g if a else np.ones(n), (n - 1 - k) / g if b else np.ones(n)).clip(0, 1)


def outside(x, B):
    """範囲 B の外が黒い（＝範囲を絞って描いた）絵か"""
    h, w = x.shape[:2]; m = np.ones((h, w), bool); m[max(0, int(B[1] * h) - 3):int(B[3] * h) + 4, max(0, int(B[0] * w) - 3):int(B[2] * w) + 4] = False; return bool(m.any()) and float((x[m].sum(-1) < .002).mean()) > .9


def bake(root, only=()):
    """Blender の絵を現像して root/dev に置く。範囲を絞って描いたコマは、0番のコマ（全体）にはめ込む"""
    for k in sorted(os.listdir(root)):
        if k == "dev" or not os.path.isdir(f"{root}/{k}") or (only and k not in only): continue
        os.makedirs(f"{root}/dev/{k}", exist_ok=True); J = json.load(open(f"{root}/{k}.json")); w, h = J["res"]; B = J.get("border"); base = None
        for f in sorted(os.listdir(f"{root}/{k}")):
            if f[0] == ".": continue
            src, o = f"{root}/{k}/{f}", f"{root}/dev/{k}/{f[:5]}"
            if os.path.exists(o + ".png") and os.path.getmtime(o + ".png") > os.path.getmtime(src): continue
            x, lq, _ = dev.load(src); part = B and int(f[:5]) and outside(x, B)
            if k == "spin":
                import OpenEXR
                with OpenEXR.File(src) as q: c = {n: v.pixels for p in q.parts for n, v in p.channels.items()}
                key = next(n for n in c if "Combined" in n); a = c[key][..., 3] if c[key].ndim == 3 else c[key.rsplit(".", 1)[0] + ".A"]; a = np.clip(fitz(a[..., None].astype(F), h, w)[..., 0], 0, 1); x = fitz(x, h, w) / np.maximum(a, 1e-3)[..., None]; png(o + ".png", dev.tone(np.minimum(x, 6)) ** (1 / 2.2), a); continue
            L = lq
            if part:
                if base is None: base = fitz(dev.load(f"{root}/{k}/00000.exr")[0], h, w)
                hh, ww = x.shape[:2]; X0, Y0, X1, Y1 = [int(round(v * n)) + d * (0 < v < 1) for v, n, d in ((B[0], ww, 3), (B[1], hh, 3), (B[2], ww, -3), (B[3], hh, -3))]; s = w / ww; Q = fitz(x[Y0:Y1, X0:X1], round((Y1 - Y0) * s), round((X1 - X0) * s)); y0, x0 = round(Y0 * s), round(X0 * s); m = (ramp(Q.shape[0], B[1] > 0, B[3] < 1)[:, None] * ramp(Q.shape[1], B[0] > 0, B[2] < 1)[None])[..., None].astype(F); x = base.copy(); R = x[y0:y0 + Q.shape[0], x0:x0 + Q.shape[1]]; x[y0:y0 + Q.shape[0], x0:x0 + Q.shape[1]] = R * (1 - m) + Q * m
            else: x = fitz(x, h, w)
            if L.max() > 0: L = np.clip(fitz(L[..., None], h, w)[..., 0], 0, 1); png(o + "_m.png", np.zeros((h, w, 3), F), L)
            png(o + ".png", dev.grade(x)); print("現像", k, f[:5], flush=True)


class Plates:
    def __init__(s, root): s.root, s.c, s.sh = root, {}, {}
    def shot(s, k):
        if k not in s.sh: s.sh[k] = Shot(f"{s.root}/{k}.json")
        return s.sh[k]
    def img(s, k, i=0):
        q = (k, i)
        if q not in s.c:
            if len(s.c) > 60: s.c.pop(next(iter(s.c)))
            p = f"{s.root}/dev/{k}/{i:05d}"
            if not os.path.exists(p + ".png"): n = min((int(f[:5]) for f in os.listdir(f"{s.root}/dev/{k}") if len(f) == 9), key=lambda n: abs(n - i)); p = f"{s.root}/dev/{k}/{n:05d}"          # 下描き: まだ描いていないコマは、近いコマで代用
            s.c[q] = (skia.Image.open(p + ".png"), skia.Image.open(p + "_m.png") if os.path.exists(p + "_m.png") else None)
        return s.c[q]


class Shot:
    """カメラと、コマごとの物の置き場所（shoot.py が書いた表）"""
    def __init__(s, js): J = json.load(open(js)); s.V, s.f, s.o, s.res = np.array(J["view"]), J.get("f"), J.get("ortho"), J["res"]; s.fr = {int(i): {k: np.array(m) for k, m in d.items()} for i, d in J["frames"].items()}
    def px(s, P):
        P = np.asarray(P, float); q = P @ s.V[:3, :3].T + s.V[:3, 3]; k = s.o if s.o else s.f / -q[..., 2]; return np.stack([s.res[0] / 2 + k * q[..., 0], s.res[1] / 2 - k * q[..., 1]], -1)
    def unit(s, P): return float(np.linalg.norm(s.px(np.asarray(P, float) + s.V[0, :3]) - s.px(P)))                                       # その場所での 10cm の画素数


# ---------------------------------------------------------------- 顔の置き方
def plane_y(y, cx=0., cz=0., kx=1.): return lambda a, b: np.stack([cx + a * kx, np.full_like(a, y), cz + b], -1)
def bowl(f, cz, pad=.010, kx=1., k=1.):
    """おわんの丸い横腹。f: 高さ → 半径   k: 丸みにどれだけ沿わせるか（下すぼまりの器では、口がつぶれないように弱める）"""
    def g(a, b): z = cz + b; R = f(cz) + (f(z) - f(cz)) * k + pad; return np.stack([R * np.sin(a * kx / R), -R * np.cos(a * kx / R), z + 0 * a], -1)
    return g
def cyl(R, cz, th=0.): return lambda a, b: np.stack([R * np.sin(th + a / R), -R * np.cos(th + a / R), cz + b], -1)
SPEC = dict(                                                         # 物: (目の半径, 口の高さ, 眉の高さ, まつげ, 顔の面, 左右の腕のつけ根)
    toast=lambda k: (.112, -2.05, 1.5, 0, plane_y(-sh.TH / 2 - .012, .0, -.10), ((-.55, -.08, -.20), (.55, -.08, -.20))),
    butter=lambda k: (.056 * sh.pat_top(k)[1], -1.85, 1.45, 0, plane_y(-sh.pat_top(k)[0], 0, .035), ((-.215 * sh.pat_top(k)[1], -.06, -.03), (.215 * sh.pat_top(k)[1], -.06, -.03))),
    jam=lambda k: (.092, -1.85, 1.45, 1, cyl(sh.JR + .012, .50), ((-sh.JR, 0, .40), (sh.JR, 0, .40))),
    chair=lambda k: (.24, -1.95, 1.4, 0, plane_y(.72, 0, 6.98), ((-.93, .8, 6.6), (.93, .8, 6.6))),
    ice=lambda k: (lambda q: (.074 * q ** .75, -1.95, 1.5, 0, plane_y(-sh.IR * q, .0, -.045 * q, 1.12), ((-.30 * q, -.05, -.03), (.30 * q, -.05, -.03))))(max(.2, sh.melt_r(int(k)) / sh.IR)),
    water=lambda k: (.088, -1.95, 1.5, 0, plane_y(-sh.GI, 0, .92, 1.05), ((-.36, -.05, .84), (.36, -.05, .84))),
    glass=lambda k: (.074, -1.80, 1.45, 1, cyl(sh.GR + .004, .43), ((-sh.GR, 0, .46), (sh.GR, 0, .46))),
    honey=lambda k: (.100, -1.85, 1.45, 0, cyl(s2.HR + .012, .505), ((-s2.HR, 0, .44), (s2.HR, 0, .44))),
    honey2=lambda k: (.092, -1.72, 1.40, 0, cyl(s2.HR + .012, .575), ((-s2.HR, 0, .44), (s2.HR, 0, .44))),       # 寄りの場面。口が字幕にかからないよう、顔を上げる
    milk=lambda k: (.092, -1.85, 1.45, 0, plane_y(-s2.MW / 2 - .012, 0, .62), ((-s2.MW / 2, 0, .50), (s2.MW / 2, 0, .50))),
    can=lambda k: (.080, -1.85, 1.45, 0, cyl(s2.CR + .006, .68), ((-s2.CR, 0, .60), (s2.CR, 0, .60))),
    mug=lambda k: (.086, -1.80, 1.40, 1, cyl(s2.GMR + .006, .48, np.radians(-46)), ((-.788 * s2.GMR, .616 * s2.GMR, .46), (s2.GMR, 0, .46))),
    letter=lambda k: (.078, -1.75, 1.45, 0, plane_y(-.022, 0, .30), ((-sh.LW / 2, 0, .32), (sh.LW / 2, 0, .32))),
    mochi=lambda k: (lambda g, h, r: (.056 + .034 * g, -1.45 - .40 * g, 1.40, 0, plane_y(-(s3.MY + .012) * (1 - g) - (r + .012) * g, 0, .125 * (1 - g) + (h + .095) * g), ((-.31 - .035 * g, 0, .08 + .24 * g), (.31 + .035 * g, 0, .08 + .24 * g))))(ss(k), *s3.puff_(k)),      # k: ふくらみ 0〜1
    pot=lambda k: (.068, -1.70, 1.45, 1, bowl(s3.pr, .235), ((-s3.PR, 0, .20), (s3.PR, 0, .20))),
    omu=lambda k: (.098, -1.70, 1.40, 1, plane_y(-s3.OY - .01, 0, .165), ((-.60, -.10, .10), (.60, -.10, .10))),
    ketch=lambda k: (.088, -1.85, 1.45, 0, cyl(s3.KR + .010, 1.00), ((-s3.KR, 0, .84), (s3.KR, 0, .84))),
    wan=lambda k: (.098, -1.62, 1.36, 0, bowl(s3.br, .375, k=.22), ((-.545, 0, .33), (.545, 0, .33))),
    gohan=lambda k: (.086, -1.62, 1.36, 1, bowl(s3.cr2, .325, k=.22), ((-.475, 0, .27), (.475, 0, .27))))


class Face(pen.Actor):
    def __init__(s, shot, i, kind, k=0., M=None, scale=None, to=None):
        """k: バターの溶けぐあい   M: 物の置き場所を自分で渡すとき   to: 画素の置き換え（切り抜きの絵を別の所へ貼るとき）"""
        s.s, s.k, s.M, s.to = shot, kind, shot.fr[i][{"water": "glass", "honey2": "honey"}.get(kind, kind)] if M is None else M, to; s.U, s.mouth, s.brow, s.lash, s.fn, s.sd = SPEC[kind](k); o = s.surf(np.array([[0, 0], [1, 0], [0, 1]], float)); s.u = float(max(np.linalg.norm(o[1] - o[0]), np.linalg.norm(o[2] - o[0]))); s.lw = max(2.6, min(s.u * .115, 9.))
    def loc(s, P): q = s.s.px(np.asarray(P, float) @ s.M[:3, :3].T + s.M[:3, 3]); return s.to(q) if s.to else q
    def surf(s, P): P = np.asarray(P, float) * s.U; return s.loc(s.fn(P[..., 0], P[..., 1]))
    def side(s, sd): return s.loc(s.sd[sd])


class Flat(pen.Actor):
    """画面に直接かく、手描きだけの登場人物。u: 目の半径の画素"""
    def __init__(s, kind, x, y, u, mouth=-1.6, brow=1.35): s.k, s.c, s.u, s.U, s.mouth, s.brow, s.lash = kind, np.array([x, y], float), u, 1., mouth, brow, 0; s.lw = max(2.6, min(u * .13, 8.))
    def surf(s, P): return s.c + np.asarray(P, float) * s.u * [1, -1]
    def side(s, sd): return s.c + np.array([(1 if sd else -1) * 2.25, .9]) * s.u


class Clock:
    """台本の時刻 → 仕上がりの時刻。場面ごとに速さを決めて、尺を詰める。声の速さは RATE（1.7倍の早口）でそろえる。
    環境変数 PACE=slow で、詰める前のゆっくりした版に戻る"""
    slow = os.environ.get("PACE") == "slow"; RATE = 1. if slow else 1.7; now = 0.
    def __init__(s): s.o = s.n = np.array([0., 99.])
    def set(s, L, dur):
        """L: [(台本の時刻, そこからの速さ), ...]"""
        o = np.array([a for a, _ in L] + [dur, dur + 9]); v = np.array([1. if s.slow else k for _, k in L] + [1.]); s.o, s.n = o, np.r_[0, np.cumsum(np.diff(o) / v)]; return float(s.n[-2])
    def new(s, t): return np.interp(t, s.o, s.n) + np.minimum(0, t)
    def old(s, t): return np.interp(t, s.n, s.o)
    def beat(s, a, b, d=.133): return s.old(np.arange(s.new(a), s.new(b), d))
C = Clock()
TALK, CAPS = [], []
def say(rows):
    """[(役, 始まり, 終わり, 字幕（空なら出さない）, 読みがな)] を、口の動き（仕上がりの時刻）と字幕（台本の時刻）の表にする"""
    TALK.clear(); CAPS.clear()
    for who, a, b, s, kana in rows:
        m = morae(kana); p = float(C.new(a)); TALK.append((who, p, min(float(C.new(b)) - .03, p + len(m) * .125 / C.RATE), m))
        if s: CAPS.append((who, s, a, b))
def lips(who, t):
    for w, a, b, m in TALK:
        if w == who and a <= t < b: return m[min(len(m) - 1, int((t - a) / (b - a) * len(m)))]
    return None


SEED = dict(toast=0, butter=1, jam=2, chair=3, ice=4, water=5, glass=6, letter=7, honey=8, honey2=8, milk=9, can=10, mug=11, germ=12, mochi=13, pot=14, omu=15, ketch=16, wan=17, gohan=18)
_k = {}
def act(cv, A, keys, who, t, mask=None, veil=.55, a=1.):
    """1人ぶんの顔と腕。仕上がりの時刻で、1秒15コマに止めて動かす。mask: 上を流れる液の厚み"""
    t = C.now; keys = _k.get(id(keys)) or _k.setdefault(id(keys), [(float(C.new(k)), p) for k, p in keys])
    tq = math.floor(t * 15 + 1e-6) / 15; p = pose(keys, tq); m = lips(who, tq); k = SEED[A.k]
    if m: p["m"] = m
    if .0 <= (tq + k * .9) % (2.7 + .4 * (k % 3)) < .13 and p["lid"] < .5 and p["e"] < 1.15: p["lid"] = 1.
    seed = k * 100 + int(t * 6) % 3
    if mask is None and a >= 1: A.draw(cv, p, seed); return p
    q = dict(p); q["L"] = q["R"] = None; cv.saveLayer(None, skia.Paint(Alphaf=a)); A.draw(cv, q, seed)
    if mask: d = skia.Paint(BlendMode=skia.BlendMode.kDstOut); d.setAlphaf(veil); cv.drawImageRect(mask, skia.Rect.MakeWH(mask.width(), mask.height()), skia.SamplingOptions(skia.FilterMode.kLinear), d)
    cv.restore(); r = np.random.default_rng(seed); [A.arm(cv, s, p[k], r) for s, k in ((0, "L"), (1, "R")) if p[k]]; return p


# ---------------------------------------------------------------- 小さな絵と記号
def blob(cv, P, col, w=5., closed=True): q = path(smooth(P, closed), closed); cv.drawPath(q, ink(col, 0, True)); cv.drawPath(q, ink(INK, w))
def icon(cv, who, x, y, s=1.):
    """字幕の横の小さな印"""
    cv.save(); cv.translate(x, y); cv.scale(s, s); r = skia.Rect.MakeLTRB; ex, ey = 9, -3
    def rr(a, b, c, d, k, col): cv.drawRoundRect(r(a, b, c, d), k, k, ink(col, 0, True)); cv.drawRoundRect(r(a, b, c, d), k, k, ink(INK, 5))
    if who == "T": blob(cv, [(-23, 27), (-23, 2), (-29, -10), (-24, -24), (0, -30), (24, -24), (29, -10), (23, 2), (23, 27), (0, 29)], 0xFFE9A94E)
    if who == "B": rr(-25, -19, 25, 23, 8, 0xFFFFE07A); ey = 0
    if who == "J": rr(-23, -18, 23, 30, 7, 0xFFD23A2C); rr(-27, -31, 27, -16, 5, 0xFFF6EFE2); ey = 5
    if who == "C": rr(-22, -31, 22, 5, 6, 0xFFE87A2A); [cv.drawPath(path([(q, 5), (q, 31)]), ink(INK, 6)) for q in (-18, 18)]; ey = -13
    if who == "I": cv.drawCircle(0, 0, 28, ink(0xFFD9F1FA, 0, True)); cv.drawCircle(0, 0, 28, ink(INK, 5))
    if who == "G": blob(cv, [(-24, -30), (-21, 29), (21, 29), (24, -30)], 0xFFBFE3EE, 5) if 0 else (cv.drawPath(path([(-25, -30), (-20, 30), (20, 30), (25, -30)], True), ink(0xFFC4E6F0, 0, True)), cv.drawPath(path([(-25, -30), (-20, 30), (20, 30), (25, -30)], True), ink(INK, 5))); ey = 2
    if who == "L": rr(-31, -21, 31, 23, 3, 0xFFF4E6C8); cv.drawPath(path([(-30, -20), (0, 3), (30, -20)]), ink(INK, 4)); ey = 10
    if who == "H": rr(-26, -16, 26, 30, 9, 0xFFF0A01E); rr(-20, -30, 20, -16, 4, 0xFFFBEFD0); ey = 7
    if who == "M": rr(-22, -14, 22, 31, 4, 0xFFFFFFFF); cv.drawPath(path([(-22, -14), (-14, -31), (14, -31), (22, -14)], True), ink(0xFF3C86D8, 0, True)); cv.drawPath(path([(-22, -14), (-14, -31), (14, -31), (22, -14)], True), ink(INK, 5)); ey = 6
    if who == "V": [cv.drawPath(path([(20 * math.cos(a), 20 * math.sin(a)), (31 * math.cos(a), 31 * math.sin(a))]), ink(INK, 4)) for a in np.arange(0, 6.2, .52)]; cv.drawCircle(0, 0, 23, ink(GERM, 0, True)); cv.drawCircle(0, 0, 23, ink(INK, 4))
    if who in "AD": rr(-20, -31, 20, 31, 8, 0xFFF7BE2C); cv.drawRect(r(-18, -24, 18, -17), ink(0xFFD8432A, 0, True)); ey = 0
    if who == "P": cv.drawPath(path(smooth([(-20, -12), (-37, -8), (-34, 14), (-19, 16)])), ink(INK, 6)); rr(-22, -24, 24, 28, 6, 0xFFFFFFFF); cv.drawPath(path([(-22, -23), (24, -23)]), ink(0xFF2B56A8, 8)); ey = 2
    if who == "O": blob(cv, [(-31, 29), (-32, 12), (-22, 5), (-24, -14), (-10, -29), (12, -29), (25, -13), (22, 5), (32, 12), (31, 29), (0, 30)], 0xFFFFF8E6); cv.drawPath(path(smooth([(-12, -25), (0, -28), (12, -25)])), ink(0xFFC98A3C, 7)); ey = -4
    if who == "S": cv.drawPath(path(smooth([(18, -12), (36, -10), (35, 12), (17, 14)])), ink(INK, 5)); cv.drawPath(path([(-18, 8), (-37, -14), (-31, -17), (-14, -6)], True), ink(WHITE, 0, True)); cv.drawPath(path([(-18, 8), (-37, -14), (-31, -17), (-14, -6)]), ink(INK, 5)); blob(cv, [(-22, 22), (-25, 2), (-15, -17), (15, -17), (25, 2), (22, 22), (0, 26)], 0xFFFFFFFF); cv.drawPath(path(smooth([(-16, -13), (0, -11), (16, -13)])), ink(0xFF2B56A8, 6)); cv.drawCircle(0, -24, 5, ink(INK, 0, True)); ey = 5
    if who == "E": blob(cv, [(-36, 8), (-22, -15), (0, -22), (22, -15), (36, 8), (20, 23), (0, 26), (-20, 23)], 0xFFFFD34A); cv.drawPath(path(smooth([(-17, -13), (-8, -19), (1, -12), (10, -18), (18, -12)])), ink(0xFFD3281C, 7)); ey = 4
    if who == "Q": rr(-9, 20, 9, 33, 2, 0xFFFFFFFF); rr(-19, -33, 19, 21, 9, 0xFFD3281C); ey = -4
    if who == "U": blob(cv, [(-33, -17), (-27, 8), (-13, 22), (13, 22), (27, 8), (33, -17)], 0xFFC4231A) if 0 else (cv.drawPath(path(smooth([(-33, -16), (-28, 6), (-12, 20), (12, 20), (28, 6), (33, -16)])), ink(0xFFC4231A, 0, True)), cv.drawPath(path(smooth([(-33, -16), (-28, 6), (-12, 20), (12, 20), (28, 6), (33, -16)])), ink(INK, 5))); cv.drawOval(r(-33, -25, 33, -8), ink(0xFFC99A58, 0, True)); cv.drawOval(r(-33, -25, 33, -8), ink(INK, 5)); rr(-12, 20, 12, 29, 2, 0xFFC4231A); ey = 4
    if who == "R": blob(cv, [(-30, -6), (-22, -25), (0, -33), (22, -25), (30, -6), (0, -2)], 0xFFFFFFFF); cv.drawPath(path(smooth([(-32, -8), (-27, 10), (-12, 23), (12, 23), (27, 10), (32, -8)]), True), ink(0xFFEAF1FA, 0, True)); cv.drawPath(path(smooth([(-32, -8), (-27, 10), (-12, 23), (12, 23), (27, 10), (32, -8)]), True), ink(INK, 5)); cv.drawPath(path([(-29, -3), (29, -3)]), ink(0xFF2B56A8, 5)); rr(-10, 23, 10, 30, 2, 0xFFEAF1FA); ey = 9
    if who == "F":                                                     # 横へ指さす手
        blob(cv, [(-27, -19), (-4, -19), (30, -17), (36, -11), (30, -5), (8, -4), (11, 4), (8, 12), (5, 21), (-8, 24), (-27, 21)], 0xFFFFFAF0, 5); [cv.drawPath(path([(-6, y), (9, y + 1)]), ink(INK, 4)) for y in (-3, 6, 15)]; cv.drawPath(path(smooth([(-22, -6), (-10, -9), (0, -4), (-8, 3)])), ink(INK, 4)); cv.restore(); return
    for q in (-ex, ex): cv.drawCircle(q, ey, 7, ink(PAPER, 0, True)); cv.drawCircle(q, ey, 7, ink(INK, 3)); cv.drawCircle(q + 1, ey, 2.4, ink(INK, 0, True))
    cv.restore()


def caption(cv, who, s, t, t0, cx=496, y=1622):
    u = (C.new(t) - C.new(t0)) / .13
    if u < 0: return
    size = fit(s, "rd", 50, 650); w = width(s, "rd", size); x0, x1 = cx - w / 2 - 78, cx + w / 2 + 34; h = 84; j = np.random.default_rng(len(s) * 7).uniform(-4, 4, (4, 2)); P = np.array([(x0, y - h / 2), (x1, y - h / 2), (x1, y + h / 2), (x0, y + h / 2)]) + j; z = .86 + .14 * back(u) if u < 1 else 1; cv.save(); cv.translate(cx, y); cv.scale(z, z); cv.rotate(-.6 if who in "TICMAD" else .6); cv.translate(-cx, -y)
    q = ink(0xFF000000, 0, True, .40); q.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 9)); cv.save(); cv.translate(3, 9); cv.drawPath(path(P, True), q); cv.restore(); cv.drawPath(path(P, True), ink(0xFFFBF6E9, 0, True)); icon(cv, who, x0 + 46, y, .92); cv.drawString(s, x0 + 88, y + size * .35, font("rd", size), ink(INK, 0, True)); cv.restore()


def tag(cv, s, x, y, t, t0, rot=0., size=46, col=0xFFFBF6E9, tc=INK, out=None):
    if t < t0 or (out and t >= out): return
    z = .6 + .4 * back(min(1, (t - t0) / .15)); w = width(s, "rd", size); cv.save(); cv.translate(x, y); cv.rotate(rot); cv.scale(z, z); r = skia.Rect.MakeLTRB(-w / 2 - 20, -size * .78, w / 2 + 20, size * .78); q = ink(0xFF000000, 0, True, .4); q.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 7)); cv.save(); cv.translate(2, 7); cv.drawRect(r, q); cv.restore(); cv.drawRect(r, ink(col, 0, True)); cv.drawString(s, -w / 2, size * .35, font("rd", size), ink(tc, 0, True)); cv.restore()
def hand(cv, S, C, x, t):
    """グラスを上からつかむ手（線画）。C: グラスの原点  x: 0=画面の外 → 1=つかんだ"""
    P = lambda a, z: S.px((C[0] + a, C[1] - sh.GR, C[2] + z)) + np.array([(1 - x) * 420, (x - 1) * 950]); u = S.unit(C)
    def cap(a, b, w, fill=True): d = b - a; n = np.array([-d[1], d[0]]) / np.linalg.norm(d) * w / 2; q = d / np.linalg.norm(d) * w * .5; p = path(smooth([a + n, (a + b) / 2 + n * 1.03, b + n, b + q * .75 + n * .7, b + q, b + q * .75 - n * .7, b - n, (a + b) / 2 - n * 1.03, a - n])); cv.drawPath(p, ink(0xFFFFFAF0, 0, True)); cv.drawPath(p, ink(INK, 7))
    cap(P(-.46, 1.48), P(-.50, 1.10), u * .19); cap(P(.52, 3.6), P(.10, 1.80), u * .34)                                # 親指と、うで
    blob(cv, [P(-.06, 2.0), P(-.40, 1.78), P(-.54, 1.50), P(-.40, 1.32), P(0, 1.27), P(.40, 1.33), P(.47, 1.56), P(.34, 1.84), P(.24, 2.0)], 0xFFFFFAF0, 7); cv.drawPath(path([P(-.09, 2.05), P(-.03, 1.93), P(.24, 1.90), P(.34, 2.02)], True), ink(0xFFFFFAF0, 0, True))
    [cap(P(a, 1.44), P(b, z), u * .205) for a, b, z in ((-.27, -.31, 1.13), (-.08, -.09, 1.07), (.12, .13, 1.08), (.31, .35, 1.16))]
    [cv.drawPath(path(smooth([P(b - .045, z), P(b, z - .035), P(b + .045, z)])), ink(INK, 4)) for b, z in ((-.31, 1.10), (-.09, 1.04), (.13, 1.05), (.35, 1.13))]


def puff(cv, x, y, t, t0, r=200, col=WHITE, n=11, d=.28, w=9):
    u = (t - t0) / d
    if 0 <= u < 1:
        for i in range(n): a = 2 * math.pi * i / n + .2; r0, r1 = r * (.75 + .5 * u), r * (1.0 + .55 * ss(u * 1.6)); v = np.array([math.cos(a), math.sin(a)]); cv.drawPath(path([(x, y) + v * r0, (x, y) + v * max(r0, r1 * (1 - .15 * (i % 2)))]), ink(col, w * (1 - u) + 2))
def notes(cv, L, y, t, t0, x=100, size=25, dy=33, col=0xFFF3EAD6, band=0.):
    """出典などの小さな字"""
    if t < t0: return
    a = min(1, (t - t0) / .3); f = font("rd", size); w = max(width(s, "rd", size) for s in L)
    if band: cv.drawRoundRect(skia.Rect.MakeLTRB(x - 22, y - size - 14, x + w + 22, y + dy * (len(L) - 1) + 18), 10, 10, ink(0xFF0B1A26, 0, True, band * a))
    for i, s in enumerate(L): q = ink(0xFF000000, 0, True, .5 * a); q.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 3)); cv.drawString(s, x + 1, y + dy * i + 2, f, q); cv.drawString(s, x, y + dy * i, f, ink(col, 0, True, a))


def paw(cv, tip, frm, wd=62., t=0.):
    """手描きのねこの手。frm（画面の外）から tip へ伸びる"""
    tip, frm = np.array(tip, float), np.array(frm, float); d = tip - frm; L = np.linalg.norm(d); d /= L; n = np.array([-d[1], d[0]]); q = lambda s, k: tip - d * s + n * k * wd; mid = n * 10 * math.sin(t * 5)
    P = np.array([q(L, .80) + mid, q(L * .5, .74) + mid, q(wd * 2.0, .74), q(wd * 1.35, .98), q(wd * .5, .98), q(wd * .03, .55), q(0, 0), q(wd * .03, -.55), q(wd * .5, -.98), q(wd * 1.35, -.98), q(wd * 2.0, -.74), q(L * .5, -.74) + mid, q(L, -.80) + mid]); p = path(smooth(P)); cv.drawPath(p, ink(0xFFFFFAF0, 0, True)); cv.save(); cv.clipPath(p, True)
    for s in (2.9, 3.9, 4.9, 5.9): cv.drawPath(path(smooth([q(wd * s, 1.1), q(wd * (s + .25), .3), q(wd * s, -.2)])), ink(0xFFE7A35A, wd * .30))
    cv.restore(); cv.drawPath(p, ink(INK, 7)); [cv.drawPath(path(smooth([q(wd * .06, k), q(wd * .40, k * 1.02), q(wd * .62, k * .96)])), ink(INK, 6)) for k in (-.33, .33)]


GERM = 0xFFA9CF62
def germ(cv, x, y, r0, keys, t, dry=0., seed=0, who="V"):
    """手描きの菌。dry: 0=まるまる → 1=しわしわ"""
    g = np.random.default_rng(seed); r0 = r0 * (1 - .42 * dry); a = np.linspace(0, 2 * np.pi, 15, endpoint=False); k = int(C.now * 7.5) % 3; w = 1 + dry * .20 * np.sin(a * 5 + seed) + .025 * np.sin(a * 3 + k); P = np.stack([x + r0 * w * np.cos(a) * (1 + .10 * dry), y + r0 * w * np.sin(a) * (1 - .16 * dry)], 1); col = [int(u + (v - u) * dry) for u, v in zip((169, 207, 98), (190, 172, 128))]
    for q in np.arange(0, 6.28, .33): s = r0 * (1.28 - .16 * dry + .05 * math.sin(q * 9 + k * 2)); cv.drawPath(path([(x + r0 * .9 * math.cos(q), y + r0 * .9 * math.sin(q)), (x + s * math.cos(q + .5 * dry), y + s * math.sin(q + .5 * dry))]), ink(INK, max(3, r0 * .055)))
    blob(cv, P, 0xFF000000 | col[0] << 16 | col[1] << 8 | col[2], max(4, r0 * .075)); [cv.drawPath(path(smooth([(x + r0 * (q - .16), y + r0 * (.52 + .05 * j)), (x + r0 * q, y + r0 * (.60 + .05 * j)), (x + r0 * (q + .16), y + r0 * (.52 + .05 * j))])), ink(INK, 3.5)) for j, q in enumerate((-.35, .35)) if dry > .6]
    return act(cv, Flat("germ", x, y - r0 * .10, r0 * .25), keys, who, t)


def finger(cv, tip, frm, w=92.):
    """人さし指を伸ばした手（線画）。frm（画面の外）から tip を指す"""
    tip, frm = np.array(tip, float), np.array(frm, float); d = tip - frm; L = np.linalg.norm(d); d /= L; n = np.array([-d[1], d[0]]); q = lambda s, k: tip - d * s * w + n * k * w; F_ = 0xFFFFFAF0
    def sh_(K, closed=True): p = path(smooth([q(*k) for k in K], closed), closed); cv.drawPath(p, ink(F_, 0, True)); cv.drawPath(p, ink(INK, 7))
    sh_([(L / w, -.95), (4.6, -.92), (4.4, .92), (L / w, .95)]); sh_([(2.3, -.75), (2.2, .35), (2.25, 1.15), (3.2, 1.45), (4.5, 1.25), (4.9, 0), (4.6, -1.15), (3.4, -1.25)])
    sh_([(3.0, -.52), (1.6, -.50), (.5, -.47), (.06, -.27), (0, 0), (.06, .27), (.5, .47), (1.6, .50), (3.0, .52)], False); cv.drawPath(path([q(2.9, -.47), q(3.3, -.47), q(3.3, .47), q(2.9, .47)], True), ink(F_, 0, True))
    for k in (.62, 1.06): cv.drawPath(path(smooth([q(2.28 + .1 * k, k), q(2.9, k + .03), q(3.4, k - .02)])), ink(INK, 6))
    sh_([(3.9, -1.0), (2.9, -1.05), (2.15, -.80), (2.05, -.45), (2.5, -.35), (3.3, -.45)], False); cv.drawPath(path(smooth([q(.16, -.20), q(.40, -.26), q(.62, -.20)])), ink(INK, 4))


# ---------------------------------------------------------------- 1コマを組み立てる
_r = np.random.default_rng(5); DUST = _r.uniform(0, 1, (60, 5))
def dust(cv, t, a, col):
    for x, y, s, v, p in DUST: q = ink(col, 0, True, a * (.25 + .75 * v) * (.6 + .4 * math.sin(t * 1.5 + 20 * p))); q.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 1 + 3.5 * s)); cv.drawCircle((x + .010 * t * (v - .3) + .012 * math.sin(t * .8 + 9 * p)) % 1 * W, (y - .012 * t * (.4 + s)) % 1 * 1500, 1.5 + 4.5 * s ** 2, q)


def frame(E, P, sf, t, fn=None):
    """t: 仕上がりの時刻"""
    C.now = t; t = float(C.old(t)); return draw(E, P, sf, t, fn)
def draw(E, P, sf, t, fn=None):
    """E: 1本ぶんの台本（toast.py / ice.py）。場面の関数は (絵, コマ, 拡大, 中心, 絵の上に描く関数, 文字の関数) を返す"""
    cap = fn is None; fn = fn or [c for c in E.CUTS if t >= c[0] - 1e-6][-1][1]; k, i, z, c, world, screen = fn(P, t); cv = sf.getCanvas(); cv.clear(0xFF000000); im = P.img(k, i)[0]; w, h = P.shot(k).res; dx, dy = 2.0 * math.sin(t * 1.3), 1.8 * math.sin(t * 1.7 + 1); z = max(z, W / w * 1.006); cx, cy = [min(m - v / 2 / z - 3, max(v / 2 / z + 3, q)) for q, m, v in ((c[0], w, W), (c[1], h, H))]
    cv.save(); cv.translate(W / 2 + dx, H / 2 + dy); cv.scale(z, z); cv.translate(-cx, -cy); cv.drawImageRect(im, skia.Rect.MakeWH(w, h), MED); world(cv, P.shot(k)); cv.restore(); dust(cv, t, *E.DUST); screen(cv)
    if cap:
        for q in CAPS:
            if q[2] - .02 <= t < q[3] and not any(r[2] > q[2] and r[2] - .02 <= t < r[3] for r in CAPS): caption(cv, q[0], q[1], t, q[2] - .02)
        if t > E.DUR - .35 and getattr(E, "FADE", True): cv.drawRect(skia.Rect.MakeWH(W, H), ink(0xFF000000, 0, True, ss((t - E.DUR + .35) / .33)))
    return sf.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType)[..., :3]


def main(E):
    a = sys.argv[1:]; opt = lambda k, d: type(d)(a[a.index(k) + 1]) if k in a else d
    if a[0] == "bake": return bake(a[1], a[2:])
    from PIL import Image
    P = Plates(a[1]); sf = skia.Surface(W, H)
    if a[0] == "cover": return Image.fromarray(frame(E, P, sf, float(C.new(E.COVER_T)), E.cover)).save(a[2], quality=95)
    if a[0] == "sheet":
        k = opt("--k", 3.0); ts = [float(x) for x in a[3:a.index("--k") if "--k" in a else None]]; ims = [Image.fromarray(frame(E, P, sf, t)).resize((int(W / k), int(H / k)), Image.LANCZOS) for t in ts]; n = opt("--n", min(6, len(ims))); m = -(-len(ims) // n); o = Image.new("RGB", (n * ims[0].width, m * ims[0].height)); [o.paste(q, ((i % n) * q.width, i // n * q.height)) for i, q in enumerate(ims)]; o.save(a[2], quality=90); return
    f0, f1 = int(round(opt("--from", 0.) * FPS)), int(round(opt("--to", E.OUT) * FPS)); cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-vf", "scale=out_color_matrix=bt709:out_range=tv", "-c:v", "libx264", "-crf", str(opt("--crf", 16)), "-preset", opt("--preset", "medium"), "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-movflags", "+faststart", a[2]]; pr = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for i in range(f0, f1): pr.stdin.write(np.ascontiguousarray(frame(E, P, sf, i / FPS + 1e-4)).tobytes())
    pr.stdin.close(); sys.exit(pr.wait())
