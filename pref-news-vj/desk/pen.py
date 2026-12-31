"""手描きの線: 顔・腕・文字。物の表面の位置を画面に写してから描くので、カップの丸みや建物の傾きに沿う。"""
import json, math, os, sys
import numpy as np
import skia
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
import coffee as cf

W, H, FPS = 1080, 1920, 30
INK, PAPER = 0xFF15110E, 0xFFFFFDF6
WHITE, YEL, ORG, TEA = 0xFFFFFBF0, 0xFFFFD75A, 0xFFFF6A2B, 0xFF7FE0C4
TF = {k: skia.Typeface.MakeFromFile(os.path.join(HERE, "fonts", f)) for k, f in (("mk", "YuseiMagic-Regular.ttf"), ("rd", "ZenMaruGothic-Black.ttf"))}
font = lambda k, s: skia.Font(TF[k], s)
ss = lambda x, a=0., b=1.: (lambda u: u * u * (3 - 2 * u))(min(1, max(0, (x - a) / (b - a))))
def back(u): u = min(1, max(0, u)); return 1 + 2.2 * (u - 1) ** 3 + 1.2 * (u - 1) ** 2                   # 少し行きすぎて戻る


def ink(col=INK, w=6., fill=False, a=1.):
    p = skia.Paint(AntiAlias=True, Color=col, StrokeWidth=w, StrokeCap=skia.Paint.kRound_Cap, StrokeJoin=skia.Paint.kRound_Join, Style=skia.Paint.kFill_Style if fill else skia.Paint.kStroke_Style); p.setAlphaf(p.getAlphaf() * a); return p


def smooth(P, closed=False, n=8):
    """点をなめらかな曲線でつなぐ"""
    P = np.asarray(P, float)
    if len(P) < 3: return P
    Q = np.vstack([P[-1], P, P[0], P[1]]) if closed else np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]]); out = []; t = np.linspace(0, 1, n, endpoint=False)[:, None]
    for i in range(1, len(Q) - 2): a, b, c, d = Q[i - 1:i + 3]; out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (3 * b - a - 3 * c + d) * t ** 3))
    return np.vstack(out + ([] if closed else [P[-1:]]))


def path(P, closed=False):
    p = skia.Path(); p.addPoly([skia.Point(float(x), float(y)) for x, y in P], closed); return p


class Shot:
    """場面のカメラと、物の置き場所（stage.py が書いた表）"""
    def __init__(s, js): J = json.load(open(js)); s.V, s.f, s.obj = np.array(J["view"]), J["f"], {k: np.array(v) for k, v in J["obj"].items()}
    def px(s, P): P = np.asarray(P, float); q = P @ s.V[:3, :3].T + s.V[:3, 3]; return np.stack([W / 2 + s.f * q[..., 0] / -q[..., 2], H / 2 - s.f * q[..., 1] / -q[..., 2]], -1)
    def loc(s, name, P): M = s.obj[name]; return s.px(np.asarray(P, float) @ M[:3, :3].T + M[:3, 3])


# ---------------------------------------------------------------- 口の形（目の半径を1とする）
MOUTH = {
    "line": ([(-.55, .02), (0, .05), (.55, 0)], 0), "smile": ([(-.75, .22), (-.35, -.10), (.1, -.18), (.5, -.06), (.8, .26)], 0), "frown": ([(-.65, -.22), (-.25, .06), (.15, .10), (.6, -.18)], 0), "smirk": ([(-.5, -.02), (0, -.06), (.45, .06), (.75, .28)], 0),
    "wob": ([(-.8, -.02), (-.5, .14), (-.2, -.08), (.1, .14), (.4, -.08), (.75, .1)], 0), "flat": ([(-.9, 0), (0, .03), (.9, 0)], 0),
    "a": ([(-.62, .38), (0, .50), (.62, .36), (.66, -.10), (.36, -.58), (-.30, -.60), (-.64, -.12)], 1), "i": ([(-.80, .22), (0, .27), (.80, .22), (.70, -.14), (0, -.24), (-.70, -.14)], 1), "u": ([(-.24, .18), (0, .25), (.24, .18), (.27, -.08), (0, -.22), (-.27, -.08)], 1), "e": ([(-.68, .28), (0, .35), (.68, .27), (.60, -.20), (0, -.36), (-.60, -.20)], 1), "o": ([(-.36, .30), (0, .42), (.36, .30), (.42, -.10), (0, -.42), (-.42, -.10)], 1),
    "gasp": ([(-.40, .10), (.02, .62), (.52, .50), (.56, -.40), (.1, -.56), (-.50, -.46)], 1), "scream": ([(-.55, .30), (-.05, 1.05), (.58, .95), (.80, -.75), (.1, -1.02), (-.95, -.92)], 1), "yawn": ([(-.45, .55), (0, .80), (.45, .55), (.55, -.2), (0, -.85), (-.55, -.2)], 1)}
VOW = {}
for v, ks in dict(a="あかさたなはまやらわがざだばぱゃゎ", i="いきしちにひみりぎじぢびぴぃ", u="うくすつぬふむゆるぐずづぶぷゅぅ", e="えけせてねへめれげぜでべぺぇ", o="おこそとのほもよろをごぞどぼぽょぉ").items(): VOW.update({k: v for k in ks})


def morae(kana):
    """かな → 口の形の列。小さい「ゃゅょ」は前の音とまとめ、伸ばす音は前の形のまま、「ん」「っ」は閉じる、句読点は2拍休む"""
    out = []
    for c in kana:
        if c in "ゃゅょぁぃぅぇぉ" and out: out[-1] = VOW.get(c, out[-1])
        elif c == "ー": out.append(out[-1] if out else "a")
        elif c in "んっ": out.append("line")
        elif c in "、。？": out += ["line", "line"]
        elif c in VOW: out.append(VOW[c])
    return out


# ---------------------------------------------------------------- 3人の顔の置き方
DEF = dict(e=1., ex=0., ey=0., lid=0., bl=0., br=0., al=0., ar=0., m="line", dx=0., my=0., pup=.17, ea=None, eb=None, L=None, R=None)
class Actor:
    def __init__(s, shot, kind):
        s.s, s.k = shot, kind; M = shot.obj[kind]; s.c = M[:3, 3]; s.right, s.up = shot.V[0, :3], shot.V[1, :3]
        if kind == "sun": s.U, s.mouth, s.brow, s.lash = 7.0, -2.15, 1.5, 0; s.mid = shot.obj[kind] @ np.array([4, -24.4, 45, 1])
        if kind == "mug": s.U, s.mouth, s.brow, s.lash = .092, -2.05, 1.5, 0; s.mid = shot.obj[kind] @ np.array([0, 0, .5, 1]); v = np.linalg.inv(M[:3, :3]) @ -shot.V[2, :3]; s.th = 0; e = np.linalg.inv(shot.V)[:3, 3] - M[:3, 3]; q = np.linalg.inv(M[:3, :3]) @ e; s.th = math.atan2(q[0], -q[1])
        if kind == "calc": s.U, s.mouth, s.brow, s.lash = .088, -1.72, 1.36, 1; s.mid = shot.obj[kind] @ np.array([0, 0, .8, 1])
        o = s.surf(np.array([[0, 0], [1, 0]], float)); s.u = float(np.linalg.norm(o[1] - o[0])); s.lw = max(4.2, s.u * .10)
    def surf(s, P):
        """顔の座標（目の半径=1）→ 画面"""
        P = np.asarray(P, float) * s.U; a, b = P[..., 0], P[..., 1]
        if s.k == "sun": return s.s.loc("sun", np.stack([5.5 + a, np.full_like(a, -24.7), 52 + b], -1))
        if s.k == "calc": return s.s.loc("calc", np.stack([a, np.full_like(a, -.004), .945 + b], -1))
        z = .635 + b; r = cf.ro(z) + .004; th = s.th + a / .42; return s.s.loc("mug", np.stack([r * np.sin(th), -r * np.cos(th), z], -1))
    def side(s, sd):
        """腕のつけ根（画面の座標）"""
        if s.k == "sun": return s.s.loc("sun", [(float(np.interp(36, [3.7, 93.7], [-53.6, 14.1])) + 1.0, -24.4, 36), (26.2, -24.4, 38)][sd])
        if s.k == "calc": return s.s.loc("calc", [(-.52, 0, .74), (.52, 0, .74)][sd])
        th = s.th + (-1.50 if sd == 0 else 1.50); r = float(cf.ro(.50)); return s.s.loc("mug", (r * math.sin(th), -r * math.cos(th), .50))
    def draw(s, cv, p, seed=0):
        r = np.random.default_rng(seed); u = s.u; jit = lambda P, k=.016: np.asarray(P, float) + r.normal(0, k, np.shape(P)); line = lambda P, w=1., col=INK: cv.drawPath(path(P), ink(col, s.lw * w))
        for sg, br, ang in ((-1, p["bl"], p["al"]), (1, p["br"], p["ar"])):
            e = p["e"] * (1.0 if sg < 0 else .96); c = np.array([sg * (1.28 + .75 * max(0, p["e"] - 1.18)) + p["dx"], .10 if sg < 0 else -.10]); a = np.linspace(0, 2 * np.pi, 28, endpoint=False); lid = p["lid"]
            if lid > .92: q = np.linspace(-1, 1, 9); line(s.surf(jit(np.stack([c[0] + q * .95, c[1] - .30 + .42 * q ** 2], 1), .01)))                     # 閉じた目
            else:
                E = np.stack([np.cos(a), np.sin(a)], 1) * e * (1 + .015 * np.cos(2 * a + seed)[:, None]); top = e * (1 - 2 * lid) if lid > .02 else 9; E = np.stack([E[:, 0], np.minimum(E[:, 1], top)], 1); q = path(s.surf(c + E), True); cv.drawPath(q, ink(PAPER, 0, True)); g = np.array([p["ex"], p["ey"]]) * .62 * e; g[1] = min(g[1], top - p["pup"] - .04); pr = p["pup"]; D = c + g + np.stack([np.cos(a), np.sin(a)], 1) * pr; cv.save(); cv.clipPath(q, True); cv.drawPath(path(s.surf(D), True), ink(INK, 0, True)); cv.restore(); cv.drawPath(q, ink(INK, s.lw))
                if s.lash: [line(s.surf(c + np.array([(math.cos(k) * e, min(top, math.sin(k) * e)), (math.cos(k) * e * 1.34, min(top, math.sin(k) * e) + .20)]) * [sg, 1]), .8) for k in (.35, .72, 1.08)]
            q = np.linspace(-1, 1, 7); by = s.brow + br + (e - 1) * .8; bx = q * .62; line(s.surf(jit(np.stack([c[0] + bx, c[1] + by + .20 * (1 - q ** 2) - sg * bx * ang], 1), .012)), 1.15 if s.k == "mug" else 1.)
        P, op = MOUTH[p["m"]]; P = np.array(P, float) * (1.0 if s.k != "calc" else [.9, .78]) + [p["dx"] * .8 + .08, s.mouth + p["my"]]; P = jit(P, .014)
        if op:
            Q = s.surf(smooth(P, True)); q = path(Q, True); cv.drawPath(q, ink(0xFF241010, 0, True)); lo, hi = P[:, 1].min(), P[:, 1].max(); h = hi - lo
            if h > .5:
                cv.save(); cv.clipPath(q, True); x0, x1 = P[:, 0].min() - .2, P[:, 0].max() + .2; big = h > .8
                if big: cv.drawPath(path(s.surf([(x0, lo - .1), (x1, lo - .1), (x1, lo + h * .30), ((x0 + x1) / 2, lo + h * .40), (x0, lo + h * .28)]), True), ink(0xFFC8432F, 0, True))
                cv.drawPath(path(s.surf([(x0, hi + .2), (x1, hi + .2), (x1, hi - h * .20), (x0, hi - h * .22)]), True), ink(PAPER, 0, True)); cv.restore()
            cv.drawPath(q, ink(INK, s.lw))
        else: line(s.surf(smooth(P)))
        for sd, k in ((0, "L"), (1, "R")): p[k] is not None and s.arm(cv, sd, p[k], r)
    def arm(s, cv, sd, a, r):
        """腕: (ひじx, ひじy, 手x, 手y, 指の開き)。目の半径を1とし、つけ根から外向きを正"""
        b = s.side(sd); g = 1 if sd else -1; u = s.u * 1.0; q = lambda x, y: b + np.array([g * x * u, y * u]) + r.normal(0, .014 * u, 2); e, h = q(a[0], a[1]), q(a[2], a[3]); bend = np.array([b, b + (e - b) * .55, e + (b - e) * .10 + (h - e) * .08, e + (h - e) * .45, h]); cv.drawPath(path(smooth(bend)), ink(INK, s.lw)); d = h - e; d /= np.linalg.norm(d) + 1e-6; op = a[4] if len(a) > 4 else 1.
        for k in (-.62, 0, .62) if op >= 0 else (0,): c, n = math.cos(k * abs(op)), math.sin(k * abs(op)); v = np.array([d[0] * c - d[1] * n, d[0] * n + d[1] * c]); cv.drawPath(path([h, h + v * u * (.40 if op >= 0 else .8)]), ink(INK, s.lw * .92))


def mix(a, b, u):
    out = dict(b)
    for k, v in b.items():
        w = a.get(k)
        if isinstance(v, (int, float)) and isinstance(w, (int, float)): out[k] = w + (v - w) * u
        elif isinstance(v, tuple) and isinstance(w, tuple): n = min(len(v), len(w)); out[k] = tuple(w[i] + (v[i] - w[i]) * u for i in range(n)) + v[n:]
    return out


def pose(keys, t):
    """[(時刻, 変える所だけ書いた辞書), ...] から、いまのポーズを出す。切り替えは約0.13秒で、少し行きすぎて戻る"""
    cur = dict(DEF); prev = dict(DEF); at = -9
    for k, d in keys:
        if t < k: break
        prev, cur, at = cur, {**cur, **d}, k if k > keys[0][0] else -9
    return mix(prev, cur, back((t - at + 1 / 15) / .20)) if t - at < .2 else cur


# ---------------------------------------------------------------- 文字と記号
def width(s, k, size): return font(k, size).measureText(s)
def fit(s, k, size, mx): w = width(s, k, size); return size * min(1, mx / w)


def write(cv, s, x, y, size, t, t0, col=WHITE, k="mk", align="l", dt=.035, rot=0., shade=True, out=None, mx=None):
    """1字ずつ、ペンで書くように現れる文字。y は字の下の線"""
    if t < t0 or (out and t >= out): return
    if mx: size = fit(s, k, size, mx)
    f = font(k, size); ws = f.getWidths(f.textToGlyphs(s)); x -= {"l": 0, "c": .5, "r": 1}[align] * sum(ws); cv.save(); cv.rotate(rot, x, y)
    for i, (c, w) in enumerate(zip(s, ws)):
        u = (t - t0 - i * dt) / .12
        if u > 0:
            z = .55 + .45 * back(u) if u < 1 else 1; cv.save(); cv.translate(x + w / 2, y - size * .36); cv.scale(z, z); cv.rotate((1 - min(1, u)) * -9); a = min(1, u * 2.5)
            if shade: q = ink(0xFF06201F, 0, True, .55 * a); q.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, max(1.5, size * .045))); cv.drawString(c, -w / 2 + size * .02, size * .36 + size * .04, f, q)
            p = ink(col, 0, True, a); cv.drawString(c, -w / 2, size * .36, f, p); cv.restore()
        x += w
    cv.restore()


def stroke(cv, P, t, t0, d=.25, col=WHITE, w=7., seed=1, out=None, amp=1.6):
    """だんだん伸びる線。戻り値は、いまの先端"""
    if t < t0 or (out and t >= out): return None
    Q = smooth(P) if len(P) > 2 else np.linspace(P[0], P[1], 14); r = np.random.default_rng(seed + int(t * 7.5) % 3); m = max(3, len(Q) // 6); Q = Q + np.stack([np.interp(np.linspace(0, m - 1, len(Q)), np.arange(m), r.normal(0, amp, m)) for _ in "xy"], 1)
    L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]; Q = Q[:max(2, int(np.searchsorted(L, L[-1] * ss((t - t0) / d + 1e-6))) + 1)]
    sh = ink(0xFF06201F, w * 1.3, False, .35); sh.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 4)); cv.save(); cv.translate(1.5, 3); cv.drawPath(path(Q), sh); cv.restore(); cv.drawPath(path(Q), ink(col, w)); return Q


def arrow(cv, P, t, t0, d=.25, col=WHITE, w=7., seed=1, out=None, hd=26):
    Q = stroke(cv, P, t, t0, d, col, w, seed, out)
    if Q is None or t < t0 + d * .8: return
    v = Q[-1] - Q[max(0, len(Q) - 6)]; v /= np.linalg.norm(v) + 1e-6
    for s in (-1, 1): c, n = math.cos(s * 2.55), math.sin(s * 2.55); cv.drawPath(path([Q[-1], Q[-1] + hd * np.array([v[0] * c - v[1] * n, v[0] * n + v[1] * c])]), ink(col, w))


def plane(cv, src, dst):
    """src の四隅が dst に重なるように、描く面を傾ける"""
    m = skia.Matrix(); m.setPolyToPoly([skia.Point(*map(float, p)) for p in src], [skia.Point(*map(float, p)) for p in dst]); cv.concat(m)


SEG = {"0": "abcdef", "1": "bc", "2": "abged", "3": "abgcd", "4": "fgbc", "5": "afgcd", "6": "afgedc", "7": "abc", "8": "abcdefg", "9": "abcdfg", "-": "g", " ": "", "E": "afged", "r": "eg"}
def lcd(cv, shot, s, n=8):
    """電卓の表示（7本の棒の数字）。右詰め。"." は前の字につく"""
    cv.save(); plane(cv, [(0, 0), (800, 0), (800, 225), (0, 225)], shot.loc("calc", [(-.40, -.026, 1.4025), (.40, -.026, 1.4025), (.40, -.026, 1.1775), (-.40, -.026, 1.1775)])); cells = []
    for c in s: cells.append([c, False]) if c != "." else cells[-1].__setitem__(1, True)
    cells = [[" ", False]] * (n - len(cells)) + cells; cw, w, h, th = 90, 58, 128, 13
    for i, (c, dot) in enumerate(cells):
        x, y = 44 + i * cw, 50; P = dict(a=((x, y), (x + w, y)), b=((x + w, y), (x + w, y + h / 2)), c=((x + w, y + h / 2), (x + w, y + h)), d=((x, y + h), (x + w, y + h)), e=((x, y + h / 2), (x, y + h)), f=((x, y), (x, y + h / 2)), g=((x, y + h / 2), (x + w, y + h / 2)))
        for k, (a, b) in P.items(): a, b = np.array(a), np.array(b); d = (b - a) / np.linalg.norm(b - a) * 9; p = ink(0xFF141C10, th, False, .88 if k in SEG[c] else .055); p.setStrokeCap(skia.Paint.kButt_Cap); cv.drawPath(path([a + d - [y * 0, 0], b - d]), p)
        if dot: cv.drawCircle(x + w + 16, y + h, 8, ink(0xFF141C10, 0, True, .88))
    cv.restore()


def icon(cv, who, x, y, s):
    """字幕の横の小さな印"""
    cv.save(); cv.translate(x, y); cv.scale(s, s); r = skia.Rect.MakeLTRB
    if who == "M": cv.drawPath(path(smooth([(-18, -14), (-38, -10), (-34, 12), (-15, 14)])), ink(INK, 7)); cv.drawRoundRect(r(-20, -26, 26, 28), 7, 7, ink(0xFFF0501E, 0, True)); cv.drawRoundRect(r(-20, -26, 26, 28), 7, 7, ink(INK, 5)); xs = (-7, 13); y0 = -6
    else: cv.drawRoundRect(r(-22, -32, 24, 32), 7, 7, ink(0xFFEBDDBB, 0, True)); cv.drawRoundRect(r(-22, -32, 24, 32), 7, 7, ink(INK, 5)); cv.drawRect(r(-13, -23, 15, -13), ink(0xFF8FA36F, 0, True)); [cv.drawCircle(-9 + 10 * i, 14 + 9 * j, 3.2, ink(INK, 0, True)) for i in range(3) for j in range(2)]; xs = (-7, 10); y0 = -2
    for q in xs: cv.drawCircle(q, y0, 7.5, ink(PAPER, 0, True)); cv.drawCircle(q, y0, 7.5, ink(INK, 3)); cv.drawCircle(q + 1, y0, 2.2, ink(INK, 0, True))
    cv.restore()


def caption(cv, who, s, t, t0, cx=496, y=1622):
    """台詞の字幕。切った紙に黒い字。右側のボタンと重ならない幅に収める"""
    u = (t - t0) / .13
    if u < 0: return
    size = fit(s, "rd", 50, 650); w = width(s, "rd", size); x0, x1 = cx - w / 2 - 74, cx + w / 2 + 34; h = 84; r = np.random.default_rng(len(s) * 7); j = r.uniform(-4, 4, (4, 2)); P = np.array([(x0, y - h / 2), (x1, y - h / 2), (x1, y + h / 2), (x0, y + h / 2)]) + j; z = .86 + .14 * back(u) if u < 1 else 1; cv.save(); cv.translate(cx, y); cv.scale(z, z); cv.rotate(-.6 if who == "M" else .6); cv.translate(-cx, -y)
    sh = ink(0xFF000000, 0, True, .40); sh.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 9)); cv.save(); cv.translate(3, 9); cv.drawPath(path(P, True), sh); cv.restore(); cv.drawPath(path(P, True), ink(0xFFFBF6E9, 0, True)); icon(cv, who, x0 + 44, y, .92); cv.drawString(s, x0 + 84, y + size * .35, font("rd", size), ink(INK, 0, True)); cv.restore()
