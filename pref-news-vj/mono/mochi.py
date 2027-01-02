#!/usr/bin/env python3
"""「なぜ、もちは、ふくらむ？」の台本と線。使い方は toast.py と同じ（bake / sheet / cover / render）。時刻はすべて仕上がりの秒。
役: O もち  S しょうゆ差し  N 語り（顔なし）
"""
from play import *

DUR = 25.4; DUST = (.34, 0xFFFFFFFF); COVER_T = 1.2; FADE = False
OUT = C.set([(0, 1.)], DUR)
say([("N", .06, 1.10, "", "なぜ、もちは、ふくらむ"), ("O", 1.35, 2.35, "ぼく、どうなってるの！？", "ぼく、どうなってるの"),
     ("S", 2.6, 3.65, "落ちついて。中の水だ", "おちついて、なかのみずだ"), ("O", 3.75, 4.7, "水？　ぼく、もちだよ？", "みず、ぼく、もちだよ"), ("S", 4.8, 6.1, "きみの半分近くは、水", "きみの、はんぶんちかくは、みず"), ("O", 6.15, 6.65, "半分！？", "はんぶん"),
     ("S", 6.85, 7.95, "熱で、水が水蒸気に", "ねつで、みずがすいじょうきに"), ("S", 8.1, 9.4, "体積は、約1,700倍", "たいせきは、やくせんななひゃくばい"), ("O", 9.5, 10.0, "そんなに！？", "そんなに"), ("S", 10.15, 11.2, "焼けた皮が、ふたをして", "やけたかわが、ふたをして"), ("S", 11.3, 12.4, "のびる中身が、ふくらむ", "のびるなかみが、ふくらむ"), ("O", 12.5, 13.3, "ぼく、風船だ", "ぼく、ふうせんだ"),
     ("S", 13.5, 14.35, "おいしい風船だな", "おいしいふうせんだな"), ("S", 14.45, 15.15, "では、しょうゆを", "では、しょうゆを"), ("O", 15.35, 16.3, "あつっ……しみる〜", "あつっ、しみるー"), ("O", 17.3, 18.2, "ぼく、いいにおい", "ぼく、いいにおい"),
     ("N", 18.7, 19.85, "", "もちは、みずで、ふくらむ"), ("N", 20.2, 21.2, "", "あなたは、しょうゆは"), ("N", 21.6, 22.9, "", "ちいさくきって、ゆっくりかんで"), ("O", 23.3, 24.0, "いってきます", "いってきます"), ("O", 24.55, 25.25, "つぎ、ぼく？", "つぎ、ぼく")])

rest = (.8, .5, 1.5, .25); hug = (.75, .8, -.1, .55); up = (1.1, -.5, 1.7, -2.0); down = (.55, 1.0, .45, 2.0); hip = (1.0, .8, .25, 1.6); open_ = (1.0, .3, 1.8, -.2); point = (1.0, -.2, 1.4, -1.6); stop = (.9, -.1, 1.5, -1.3)
FL = lambda a, b: [(t, dict(L=((1.1, -.7, 1.6, -1.9) if k % 2 else (1.2, .0, 2.0, -.9)), R=((1.2, .0, 2.0, -.9) if k % 2 else (1.1, -.7, 1.6, -1.9)))) for k, t in enumerate(C.beat(a, b, .15))]
POSE = dict(
    O=[(0, dict(e=1.25, pup=.13, bl=.3, br=.3, m="gasp", L=rest, R=rest))] + FL(.14, 1.25) + [(.20, dict(e=1.4, pup=.11, m="scream", bl=.6, br=.6)), (1.3, dict(e=1.2, pup=.15, L=hug, R=hug, ey=-.7, m="a", bl=.4, br=.4)),
       (2.45, dict(e=1.1, ey=0, ex=.9, m="wob", L=rest, R=rest, al=.3, ar=.3)), (3.7, dict(e=1.1, ex=.8, lid=.15, m="line", bl=.1, br=.6, al=0, ar=0, R=open_)), (4.8, dict(lid=0, m="line")), (6.1, dict(e=1.4, pup=.12, m="o", bl=.6, br=.6, L=up, R=up)),
       (6.75, dict(e=1.05, pup=.17, ex=.1, ey=.9, bl=.2, br=.2, m="line", L=rest, R=rest)), (9.45, dict(e=1.35, pup=.12, m="o", ex=.8, ey=.2, bl=.6, br=.6, L=up, R=up)), (10.1, dict(e=1.1, pup=.16, ex=.1, ey=.8, m="wob", L=hug, R=hug)), (12.45, dict(e=1.15, ex=.2, ey=0, m="smile", L=open_, R=open_, bl=.3, br=.3)),
       (13.4, dict(e=1., pup=.18, ex=.5, ey=.5, lid=.1, m="smile", L=hip, R=hip, bl=.1, br=.1)), (14.4, dict(e=1.15, lid=0, ey=.95, ex=0, m="line", L=rest, R=rest, bl=.3, br=.3)), (15.15, dict(e=1.45, pup=.10, ey=0, m="scream", bl=.6, br=.6))] + FL(15.17, 15.75) + [(15.75, dict(e=1., pup=.2, lid=.95, m="wob", L=hug, R=hug, bl=.2, br=.2, al=.25, ar=.25)), (17.15, dict(lid=.3, e=1., pup=.24, m="smile", al=0, ar=0, L=hug, R=hug, bl=.2, br=.3)),
       (18.6, dict(lid=.15, ex=0, pup=.2, m="smile", L=hip, R=open_)), (21.5, dict(ey=.5, lid=.2, m="line", R=point)), (23.0, dict(e=1.2, lid=0, ex=.8, ey=.8, pup=.14, m="o", L=rest, R=rest)), (23.25, dict(e=1.05, lid=.1, ex=0, ey=0, m="smile", R=up)), (24.25, dict(e=1.1, pup=.15, ex=.9, ey=.9, lid=0, bl=.3, br=.3, m="wob", L=rest, R=rest, al=.3, ar=.3))],
    S=[(0, dict(lid=.35, m="line", L=None, R=hip, ex=-.7)), (2.55, dict(lid=.25, ex=-.8, m="line", R=(1.0, .2, 1.5, -.9))), (4.75, dict(lid=.1, br=.4, m="smile", R=point)), (6.1, dict(lid=.35, br=0, R=hip, m="smirk")), (6.8, dict(ey=.6, ex=-.7, lid=.2, R=point, m="line")), (8.0, dict(e=1.1, lid=0, br=.3)), (9.45, dict(lid=.4, br=0, e=1., R=hip, m="smirk")), (10.1, dict(lid=.15, R=point, m="line")), (12.45, dict(ey=0, lid=.3, m="smile", R=hip))])


_s = np.random.default_rng(8).uniform(0, 1, (46, 5))
def snow(cv, t, w, h, y1):
    """奥に降る雪。物の前には出さない（y1 より下では消える）"""
    for x, y, s, v, p in _s:
        q = (y + t * (.10 + .10 * s)) % 1 * y1; a = min(1, (y1 - q) / (y1 * .22)) * (.45 + .45 * v); p_ = ink(WHITE, 0, True, a); p_.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, w * .0022 * (1 + 2 * s))); cv.drawCircle((x + .02 * math.sin(t * 1.3 + 9 * p) + .012 * t) % 1 * w, q, w * (.0030 + .0052 * s), p_)
def steam(cv, x, y, t, n=3, s=1., a=.5):
    """手描きの湯気"""
    for k in range(n):
        u = (t * .55 + k / n) % 1; X = x + (k - (n - 1) / 2) * 92 * s; L = [(X + 15 * s * math.sin(5 * v + t * 2 + 2 * k), y - 150 * s * u - 76 * s * v) for v in np.linspace(0, 1, 7)]; cv.drawPath(path(smooth(L)), ink(WHITE, 7 * s, a=a * math.sin(math.pi * u)))


def m_of(i): return min(1., i / 17)
def s_hook(P, t):
    i = 0 if t < .14 else int(min(17, 17 * ss((t - .14) / 1.0) ** .85 + .5)); j = 7 * math.exp(-max(0, t - .2) / .5) * math.sin(t * 70)
    def world(cv, S): snow(cv, t, W, H, 800); act(cv, Face(S, i, "mochi", m_of(i)), POSE["O"], "O", t); c = S.px((0, -.3, .40)); puff(cv, c[0], c[1], t, 1.02, 400, WHITE, 13, .3, 12)
    def screen(cv): write(cv, "なぜ、もちは、", 100, 330, 100, t, -.5); write(cv, "ふくらむ？", 92, 516, 160, t, -.36, YEL, dt=.045, mx=840)
    return "grill", i, 1.02 + .03 * t / 2.5, (540 + j, 1040), world, screen


def gauge(cv, x, y, w, h, t, t0):
    """もち1個を横から見た図。下から水がたまる"""
    if t < t0: return
    z = back(min(1, (t - t0) / .16)); u = .445 * ss((t - t0 - .15) / .6); cv.save(); cv.translate(x + w / 2, y + h / 2); cv.scale(z, z); r = skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-w / 2, -h / 2, w / 2, h / 2), 34, 34); cv.drawRRect(r, ink(0xFFFFF8E6, 0, True)); cv.save(); cv.clipRRect(r, True); q = np.linspace(-w / 2, w / 2, 40); top = h / 2 - h * u + 5 * np.sin(q / 34 + t * 5); cv.drawPath(path([(-w / 2, h), *zip(q, top), (w / 2, h)], True), ink(0xFF5DB4E6, 0, True)); cv.restore(); cv.drawRRect(r, ink(INK, 8))
    if t > t0 + .5: [cv.drawString(s, a, b, font("rd", 42), ink(INK, 0, True)) for s, a, b in (("水", -21, h / 2 - h * .445 / 2 + 15), ("でんぷんなど", -width("でんぷんなど", "rd", 42) / 2, -h / 2 + h * .555 / 2 + 15))]
    cv.restore()


def zoomer(t, L):
    """[(時刻, 拡大, 中心)] を、パッと切り替える。切り替わった後は、ほんの少しずつ寄る"""
    a = [q for q in L if t >= q[0] - 1e-6][-1]; return a[1] * (1 + .010 * min(3, t - a[0])), a[2]
def s_talk(P, t):
    z, c = zoomer(t, [(2.5, .70, (810, 1400)), (3.7, 1.02, (560, 1420)), (4.75, .70, (810, 1400))])
    def world(cv, S): snow(cv, t, 1620, 2880, 1150); act(cv, Face(S, 0, "mochi", 1.), POSE["O"], "O", t); act(cv, Face(S, 0, "pot"), POSE["S"], "S", t); steam(cv, *S.px((0, 0, .82)), t, 3, 1.1, .4)
    def screen(cv): write(cv, "もちの44.5%は、", 100, 330, 92, t, 5.0, dt=.03, mx=800); write(cv, "水。", 92, 516, 176, t, 5.5, YEL, dt=.08); gauge(cv, 470, 400, 420, 190, t, 5.2); notes(cv, ["食品標準成分表：100gに44.5g"], 640, t, 5.6, 474, 27)
    return "duo", 0, z, c, world, screen


_b = np.random.default_rng(4); DROP = [(x, y, s, p) for x, y, s, p in zip(_b.uniform(-.72, .72, 15), _b.uniform(.16, .80, 15), _b.uniform(.8, 1.3, 15), _b.random(15))]; GAS = [(a, q, p) for a, q, p in zip(_b.uniform(0, 6.28, 40), np.sqrt(_b.random(40)), _b.random(40))]
def scope(cv, x, y, R, t, fr):
    """もちの中をのぞく丸い窓。水のつぶ → 水蒸気 → 皮を持ち上げてふくらむ"""
    if t < 6.72: return
    z = back(min(1, (t - 6.72) / .18)); cv.drawPath(path([(x - R * .50 * z, y + R * .86 * z), fr, (x + R * .30 * z, y + R * .95 * z)]), ink(WHITE, 6)); cv.save(); cv.translate(x, y); cv.scale(z, z); c = skia.Path(); c.addCircle(0, 0, R); cv.drawPath(c, ink(0xFF32425F, 0, True)); cv.save(); cv.clipPath(c, True)
    g = ss((t - 7.2) / 1.0); ex = ss((t - 8.3) / 1.0); cap = ss((t - 10.2) / .35); gr = ss((t - 11.3) / 1.0); b0 = R * .62; by = R * .60; top = R * (.42 + .16 * ex + .60 * gr); a = np.linspace(math.pi, 2 * math.pi, 40); wob = 1 + .012 * np.sin(a * 9 + t * 22) * (ex > .5)
    for k in range(9):                                                 # 炭火
        q = -R + k * R / 4; f = R * (.16 + .05 * math.sin(t * 13 + 2.3 * k)); cv.drawPath(path(smooth([(q - R * .10, R), (q - R * .05, R - f), (q, R - f * 1.9), (q + R * .06, R - f), (q + R * .10, R)])), ink(0xFFFF8A2C, 0, True))
    body = [(b0 * 1.15 * (1 + .04 * gr) * abs(math.cos(k)) ** .8 * math.copysign(1, math.cos(k)), by + top * math.sin(k) * w) for k, w in zip(a, wob)]; bp = path(body, True); cv.drawPath(bp, ink(0xFFFFF6DF, 0, True)); cv.save(); cv.clipPath(bp, True)
    if ex > 0: cw, ch = b0 * (.25 + .60 * ex + .14 * gr), top * (.20 + .36 * ex + .24 * gr); cy = by - top * (.34 + .10 * gr); E_ = skia.Rect.MakeLTRB(-cw, cy - ch, cw, cy + ch * .72); cv.drawOval(E_, ink(0xFFD9EEF8, 0, True)); cv.drawOval(E_, ink(0xFF8FC6E2, 4))
    for px, py, s, p in DROP:                                          # 水のつぶ → 湯気のつぶ
        X, Y = b0 * px, by - R * .44 * py; k = ss(g * 1.6 - p * .6)
        if k < 1: cv.drawCircle(X, Y, R * .040 * s * (1 - k), ink(0xFF4BA7DE, 0, True)); cv.drawCircle(X, Y, R * .040 * s * (1 - k), ink(INK, 3, a=1 - k))
        if k > 0 and ex < 1: cv.drawCircle(X, Y - 20 * k, R * (.05 + .06 * k) * s, ink(WHITE, 0, True, .9 * (1 - ex))); cv.drawCircle(X, Y - 20 * k, R * (.05 + .06 * k) * s, ink(0xFF8FC6E2, 3, a=1 - ex))
    if ex > 0:
        for A, q, p in GAS: u = A + t * (2.2 + 2 * p) * (1 if p > .5 else -1); X, Y = cw * .86 * q * math.cos(u), cy - ch * .12 + ch * .78 * q * math.sin(u * 1.3 + 6 * p); cv.drawCircle(X, Y, 5.5, ink(0xFF3F9BD0, 0, True, min(1, ex * 2)))
    cv.restore(); cv.drawPath(path(body), ink(INK, 7)); up_ = path(body[6:-6]); cap > 0 and (cv.drawPath(up_, ink(INK, 26 * cap)), cv.drawPath(up_, ink(0xFFC07A2E, 18 * cap)))
    if 11.25 < t < 12.5: [arrow(cv, [(d * b0 * .30, by - top * .66), (d * b0 * .52, by - top * 1.02)], t, 11.3, .2, 0xFFFFD75A, 11, out=12.5, hd=24) for d in (-1, 0, 1)]
    cv.restore(); cv.drawPath(c, ink(INK, 9)); cv.drawCircle(0, 0, R + 8, ink(WHITE, 6)); cv.restore()


DM = [1., 1., 0., .16, .28, .40]
def s_why(P, t):
    i = 2 + (t > 8.5) + (t > 11.4) + (t > 11.9); z, c = zoomer(t, [(6.7, .76, (815, 1440))])
    def world(cv, S): snow(cv, t, 1620, 2880, 1150); act(cv, Face(S, i, "mochi", DM[i]), POSE["O"], "O", t); act(cv, Face(S, i, "pot"), POSE["S"], "S", t)
    def screen(cv):
        S = P.shot("duo"); q = (S.px((0, -.1, .32)) - np.array(c)) * z + [540, 960]; scope(cv, 335, 545, 230, t, tuple(q)); write(cv, "もちの中", 620, 392, 70, t, 6.85, dt=.05)
        for s, y, sz, a, b, col, mx in (("水が", 505, 72, 7.05, 8.05, WHITE, 340), ("水蒸気に", 610, 92, 7.35, 8.05, YEL, 340), ("体積は", 490, 66, 8.15, 10.1, WHITE, 340), ("約1,700倍", 596, 96, 8.6, 10.1, YEL, 340), ("焼けた皮が", 505, 66, 10.2, 11.25, WHITE, 340), ("ふたをする", 606, 84, 10.55, 11.25, YEL, 340), ("中身がのびて", 505, 66, 11.35, None, WHITE, 340), ("ふくらむ", 612, 96, 11.75, None, YEL, 340)): write(cv, s, 620, y, sz, t, a, col, dt=.04, mx=mx, out=b)
        8.9 < t < 10.1 and notes(cv, ["100℃・1気圧で、水1gが約1.7L"], 648, t, 8.9, 624, 25)
    return "duo", i, z, c, world, screen


def s_soy(P, t):
    i = 17 if t < 15.15 else int(min(24, 18 + (t - 15.15) / 1.35 * 7)) if t < 16.5 else int(min(29, 25 + (t - 16.5) / .16)); j = 8 * math.exp(-max(0, t - 15.15) / .3) * math.sin(t * 70) * (t > 15.15); z = 1.03 if t < 14.42 else 1.12 if t < 17.1 else 1.05
    def world(cv, S): snow(cv, t, W, H, 800); act(cv, Face(S, i, "mochi", 1.), POSE["O"], "O", t, P.img("grill", i)[1], .66); t > 15.5 and steam(cv, *S.px((0, 0, .74)), t, 4, 1.2, .55)
    def screen(cv): tag(cv, "ジュワ〜ッ", 300, 640, t, 15.35, -5, 84, 0xFFFFD75A, out=17.1)
    return "grill", i, z * (1 + .008 * min(3, t - 13.4)), (540 + j, 1040), world, screen


def chop(cv, tip, u, sep=300):
    """上から、ふくらんだもちをはさむ箸"""
    for d in (-1, 1): a = np.array(tip) + [d * (sep * (1.25 - .25 * u)), (1 - u) * -900]; b = a + [520 + d * 60, -1250]; P_ = lambda w0, w1: path([a + [-w0, 0], a + [w0, 0], b + [w1, 0], b + [-w1, 0]], True); cv.drawPath(P_(9, 26), ink(INK, 12)); cv.drawPath(P_(9, 26), ink(0xFFB4472C, 0, True))


SRC = ["出典  日本食品標準成分表（八訂）増補2023年「もち」", "　　  西谷ほか（2005）J. Appl. Glycosci. 52(2)※米菓の研究", "　　  約1,700倍は、100℃・1気圧での計算。図は模式図"]
def s_end(P, t):
    last = t >= 24.25; i = 0 if last else 29; u = ss((t - 22.95) / .28)
    def world(cv, S): snow(cv, t, W, H, 800); act(cv, Face(S, i, "mochi", 0. if last else 1.), POSE["O"], "O", t, P.img("grill", i)[1], .66); not last and steam(cv, *S.px((0, 0, .74)), t, 4, 1.2, .45); u > 0 and not last and chop(cv, S.px((0, -.1, .34)), u)
    def screen(cv):
        write(cv, "もちは、", 100, 330, 92, t, 18.7, dt=.035); write(cv, "水でふくらむ。", 94, 482, 128, t, 19.0, YEL, dt=.05, mx=840); t < 21.55 and write(cv, "あなたは、しょうゆ派？", 104, 590, 60, t, 20.2, dt=.03, mx=700); write(cv, "小さく切って、ゆっくりかんで。", 104, 590, 60, t, 21.6, dt=.025, mx=780); notes(cv, SRC, 1450, t, 18.8, 104, 24, 35, band=.62)
        last and puff(cv, 540, 1080, t, 24.25, 330, WHITE, 11, .28, 10)
    return "grill", i, 1.05 + .02 * ss((t - 18.5) / 5), (540, 1040), world, screen


def cover(P, t):
    """カバー画像"""
    k, i, z, c, world, _ = s_soy(P, 15.55)
    def screen(cv): write(cv, "なぜ、もちは、", 100, 370, 100, 99, 0); write(cv, "ふくらむ？", 92, 556, 160, 99, 0, YEL, mx=840)
    return k, 29, 1.0, (540, 960), world, screen


CUTS = [(0, s_hook), (2.5, s_talk), (6.7, s_why), (13.4, s_soy), (18.5, s_end)]
if __name__ == "__main__": main(sys.modules[__name__])
