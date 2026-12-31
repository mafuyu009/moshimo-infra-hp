#!/usr/bin/env python3
"""「氷がとけたら、水はあふれる？」の台本と線。使い方は toast.py と同じ（bake / sheet / cover / render）。
役: I 氷（とけたら水）  G グラス  L 手紙  N 語り（顔なし）
"""
import play
from play import *
from scipy.spatial import ConvexHull

DUR = 41.4; DUST = (.30, 0xFFDDEBFF); COVER_T = 1.2; STOP = 8; END = sh.MELT - 1
OUT = C.set([(0, 1.4), (2.7, 1.7), (8.0, 1.6), (12.2, 1.7), (20.0, 1.6), (27.4, 1.6), (31.9, 1.4), (36.0, 1.5)], DUR)                   # 場面ごとの速さ。OUT: 仕上がりの尺
say([("N", .08, 2.6, "", "このこおりが、とけたら、みずはあふれる"), ("N", 12.45, 13.2, "", "はやまわし"), ("G", 9.6, 10.2, "", "さん"), ("G", 10.4, 11.0, "", "にい"), ("G", 11.2, 11.8, "", "いち"),
     ("G", 30.72, 31.85, "", "いってきも、あふれない"), ("G", 33.85, 34.72, "", "いなくなったんじゃない"), ("G", 34.78, 35.95, "", "みずに、もどっただけ"), ("G", 36.05, 37.0, "", "こたえは、ぴったり"), ("G", 37.85, 38.95, "", "あなたは、なんばんだった"),
     ("I", 3.0, 5.3, "ぼく、もうすぐとけるんだけど", "ぼく、もうすぐとけるんだけど"), ("L", 5.6, 7.9, "え。こっち、インクなんだけど", "え。こっち、いんくなんだけど"),
     ("G", 8.15, 9.3, "どうなると思う？", "どうなるとおもう？"),
     ("I", 13.3, 15.3, "だめ、あふれる……！", "だめ、あふれるう"), ("G", 15.7, 17.1, "だいじょうぶ", "だいじょうぶ"), ("I", 17.4, 19.5, "だって、水が増えるんだよ！", "だって、みずがふえるんだよ"),
     ("G", 20.1, 22.5, "水は、凍ると約9%ふくらむの", "みずは、こおるとやくきゅうぱーせんとふくらむの"), ("G", 22.8, 25.1, "出てるのは、ふくらんだ分だけ", "でてるのは、ふくらんだぶんだけ"), ("G", 25.4, 27.4, "とければ、縮んでもとどおり", "とければ、ちぢんでもとどおり"),
     ("I", 27.7, 29.0, "じゃあ、ぼく……", "じゃあ、ぼく"), ("G", 29.2, 30.7, "ちょうど、おさまる", "ちょうど、おさまる"),
     ("I", 32.5, 33.7, "……あ、いた", "あ、いた"),
     ("L", 36.98, 38.1, "ぬれてない……", "ぬれてない"), ("G", 39.65, 41.2, "待って。9%！", "まって。きゅうぱーせんと")])

hip = (1.3, .9, .35, 1.9); down = (.55, 1.0, .45, 2.0); up = (1.1, -.5, 1.7, -2.0); rest = (.8, .5, 1.5, .25); open_ = (1.0, .3, 1.8, -.2); chin = (.9, .9, .1, -.1); hug = (.75, .8, -.1, .55)
FL = lambda a, b: [(t, dict(L=((1.1, -.7, 1.6, -1.9) if k % 2 else (1.2, .0, 2.0, -.9)), R=((1.2, .0, 2.0, -.9) if k % 2 else (1.1, -.7, 1.6, -1.9)))) for k, t in enumerate(C.beat(a, b, .2 / C.RATE ** .5))]
POSE = dict(
    I=[(0, dict(e=1.2, pup=.15, bl=.45, br=.45, ey=-.5, m="wob", L=hug, R=hug)), (.9, dict(ex=-.7)), (1.35, dict(ex=.7)), (1.85, dict(ex=0, ey=0, m="gasp", e=1.3, L=up, R=up)),
       (2.7, dict(e=1.05, pup=.2, bl=.35, br=.35, ey=0, m="wob", L=hug, R=hug)), (3.0, dict(ex=-.6)), (5.7, dict(ex=-.8, br=.5, m="line")), (8.0, dict(ex=0, ey=.7, m="line")), (9.4, dict(ey=-.8, bl=.3, br=.3)), (10.4, dict(ex=-.5)), (11.3, dict(ex=.5, m="wob")),
       (12.2, dict(ex=0, ey=.8, m="u")), (13.25, dict(e=1.3, pup=.12, ey=.2, bl=.5, br=.5, m="scream"))] + FL(13.3, 15.3) + [(15.4, dict(m="wob", ey=.8, e=1.15, L=hug, R=hug)), (17.35, dict(e=1.3, ey=.6))] + FL(17.4, 19.5) + [(19.6, dict(L=hug, R=hug, m="wob")),
       (20.0, dict(e=1.05, pup=.2, bl=.2, br=.3, ey=.8, ex=0, m="o", L=rest, R=rest)), (22.8, dict(ey=-.9, bl=.5, br=.5, m="gasp", L=up, R=up)), (24.2, dict(ey=-.8, m="o", L=rest, R=rest)), (25.4, dict(ey=.7, m="line", bl=.1, br=.1)), (26.6, dict(m="smile", lid=.1)),
       (27.4, dict(ey=.6, bl=.4, br=.4, lid=0, m="o", L=hug, R=hug)), (29.3, dict(m="smile", lid=.15, bl=.2, br=.2, ey=.3)), (30.2, dict(lid=1., m="smile"))],
    W=[(0, dict(lid=1., m="line", L=rest, R=rest)), (32.35, dict(lid=.5)), (32.5, dict(lid=0, e=1.15, bl=.3, br=.3, m="o")), (33.0, dict(ex=-.7)), (33.4, dict(ex=.7)), (33.8, dict(ex=0, m="smile", L=open_, R=open_)), (35.0, dict(lid=.3, m="smirk")), (36.0, dict(lid=.1, ex=-.6, m="smile", e=1., L=rest, R=rest)), (38.75, dict(ex=.9, lid=0, bl=.2, br=.3, m="line")), (39.35, dict(ex=.4, e=1.2, m="o", bl=.4, br=.4))],
    G=[(0, dict(lid=.35, m="smirk", L=hip, R=hip)), (2.7, dict(ex=-.2)), (5.6, dict(ex=-.8)), (8.0, dict(ex=0, ey=0, lid=.2, m="smile", R=(1.0, .1, 1.3, -1.7))), (9.5, dict(lid=.35, m="smirk", R=hip)), (12.2, dict(lid=.4)), (13.4, dict(ey=-.8)), (15.65, dict(lid=.2, br=.3, m="smile", R=(1.0, .1, 1.3, -1.7))), (17.4, dict(lid=.45, m="line", ey=-.8, R=hip)), (20.0, dict(lid=.2, ey=0, m="smile", L=hip, R=open_)),
       (27.4, dict(lid=.25, ey=-.8, m="smile", L=hip, R=hip)), (30.4, dict(lid=1., m="smile")), (32.4, dict(lid=.3, ey=-.9)), (34.3, dict(ey=0, m="smirk")), (36.0, dict(lid=.35, ex=-.5, m="smile")), (38.0, dict(ex=0, m="smirk")), (39.05, dict(lid=.1, ex=.9, m="line")), (39.55, dict(e=1.4, pup=.12, lid=0, ex=0, bl=.55, br=.55, m="scream", L=up)), (39.65, dict(R=None))],
    L=[(0, dict(lid=.25, m="line", L=rest, R=rest, ex=.4)), (3.0, dict(ex=.9)), (5.5, dict(e=1.25, pup=.14, bl=.45, br=.45, m="gasp", L=up, R=up)), (6.4, dict(L=hug, R=hug, m="wob")), (36.0, dict(lid=1., bl=.3, br=.3, m="wob", L=hug, R=hug)), (36.85, dict(lid=0, ey=.8, ex=0)), (37.3, dict(ex=-.6)), (37.8, dict(ex=.3, ey=.2, m="smile", L=down, R=down)), (39.1, dict(ex=1., bl=.3, br=.4, m="o", ey=0)), (39.9, dict(e=1.15, m="gasp"))])
OFF = {"glass": (-.03, 0), "night": (-.03, 0), "close": (-.02, 0)}


def ice_face(S, k, i, n): M = S.fr[i]["ice"].copy(); M[0, 3] += OFF[k][0]; return Face(S, i, "ice", n if k != "night" else 0, M=M)
def surface(cv, S, t, t0, C=(0, 0, 0), lab=True):
    """とけ始める前の水面の印"""
    y = S.px((0, -sh.GR, sh.GH + .005))[1]; u = ss((t - t0) / .4)
    for k, x in enumerate(np.arange(96, 984, 40)):
        if (x - 96) / 888 < u: cv.drawPath(path([(x, y + 2 * math.sin(k)), (x + 23, y + 2 * math.sin(k + 1))]), ink(YEL, 7))
    if lab: [write(cv, s, 976, y + d, 36, t, t0 + .35, YEL, dt=.03, align="r") for s, d in (("はじめの", -62), ("水面", -20))]


def s_hook(P, t):
    def world(cv, S): act(cv, ice_face(S, "close", 0, STOP), POSE["I"], "I", t)
    def screen(cv): write(cv, "この氷が、とけたら", 100, 350, 92, t, -.6); write(cv, "水は、あふれる？", 96, 524, 128, t, -.42, YEL, dt=.045, mx=866)
    return "close", 0, 1.0 + .05 * t / 2.7, (540, 900), world, screen


def s_wide(P, t):
    def world(cv, S): act(cv, Face(S, 0, "letter"), POSE["L"], "L", t); act(cv, ice_face(S, "night", 0, 0), POSE["I"], "I", t); act(cv, Face(S, 0, "glass"), POSE["G"], "G", t)
    def screen(cv): write(cv, "水は、ふちまで", 100, 440, 100, t, 2.85, dt=.05); write(cv, "いっぱい。", 96, 610, 140, t, 3.4, dt=.07)
    return "night", 0, 1.02 + .05 * ss((t - 2.7) / 5.3), (540, 1080), world, screen


def s_quiz(P, t):
    def world(cv, S): act(cv, ice_face(S, "glass", 0, 0), POSE["I"], "I", t); act(cv, Face(S, 0, "glass"), POSE["G"], "G", t)
    def screen(cv):
        write(cv, "とけたら、どうなる？", 100, 320, 80, t, 8.1, dt=.03, mx=780)
        for k, (s, a) in enumerate((("① あふれる", 8.7), ("② ぴったり", 9.0), ("③ へる", 9.3))): w = width(s, "rd", 58); tag(cv, s, 122 + w / 2, 416 + 108 * k, t, a, (-1.2, .8, -.8)[k], 58)
        for n, a in ((3, 9.6), (2, 10.4), (1, 11.2)):
            if a <= t < a + .8: x, y = 790, 520; cv.drawCircle(x, y, 118, ink(0xFF0D1730, 0, True, .55)); u = (t - a) / .8; cv.drawArc(skia.Rect.MakeLTRB(x - 118, y - 118, x + 118, y + 118), -90, 360 * (1 - u), False, ink(YEL, 12)); write(cv, str(n), x, y + 66, 190, t, a, align="c")
    return "glass", 0, 1.0 + .02 * ss((t - 8) / 4), (540, 960), world, screen


def clock(cv, x, y, r, t, k):
    cv.drawCircle(x, y, r, ink(PAPER, 0, True)); cv.drawCircle(x, y, r, ink(INK, 7)); a = k * 2 * math.pi
    for j in range(12): b = j * math.pi / 6; cv.drawPath(path([(x + r * .80 * math.sin(b), y - r * .80 * math.cos(b)), (x + r * .90 * math.sin(b), y - r * .90 * math.cos(b))]), ink(INK, 5 if j % 3 == 0 else 3))
    for q, l, w in ((a, .68, 6), (a / 12, .45, 9)): cv.drawPath(path([(x, y), (x + r * l * math.sin(q), y - r * l * math.cos(q))]), ink(INK, w))
def drops(cv, S, i, t):
    """氷のまわりの、とけた水のゆらぎ"""
    r = sh.melt_r(i); z = sh.ice_z(i)
    for k in range(4): u = (t * .5 + k / 4) % 1; x = (-.22 + .15 * k) * r / sh.IR; cv.drawPath(path(smooth([S.px((x + .012 * math.sin(9 * s + 5 * t + k), -sh.GI, z - r * 1.15 - .16 * u - .07 * s)) for s in np.linspace(0, 1, 5)])), ink(WHITE, 4, a=.55 * math.sin(math.pi * u)))


def s_melt(P, t):
    i = int(round(STOP * ss((t - 12.9) / 6.4) ** .9))
    def world(cv, S): surface(cv, S, t, 12.35); act(cv, ice_face(S, "glass", i, i), POSE["I"], "I", t); act(cv, Face(S, 0, "glass"), POSE["G"], "G", t); drops(cv, S, i, t)
    def screen(cv): clock(cv, 176, 356, 82, t, ss((t - 12.7) / 6.8) * 9); write(cv, "早回し", 290, 390, 92, t, 12.6, dt=.06)
    return "glass", i, 1.02 + .05 * ss((t - 12.2) / 7.8), (540, 960), world, screen


def s_why(P, t):
    c = np.array([0, 0, sh.ice_z(STOP)]); Q = sh.cube(STOP).reshape(-1, 3) + c
    def world(cv, S):
        act(cv, ice_face(S, "close", 0, STOP), POSE["I"], "I", t); M = S.fr[0]["glass"] @ np.diag([.8, .8, .8, 1.]); M[2, 3] += .435; G = Face(S, 0, "glass", M=M); act(cv, G, POSE["G"], "G", t)
        if t > 22.75:                                                 # 水の上に出ている所を、黄色で囲む
            H = S.px(Q[Q[:, 2] > sh.GH + .004]); h = H[ConvexHull(H).vertices]; m = h.mean(0); h = m + (h - m) * 1.10; h = smooth(np.vstack([h, h[:1]])); n = max(2, int(len(h) * ss((t - 22.8) / .45))); cv.drawPath(path(h, True), ink(YEL, 0, True, .34 * ss((t - 23.1) / .3))); cv.drawPath(path(h[:n]), ink(YEL, 9)); top = h[h[:, 1].argmin()]
            arrow(cv, [(top[0] + 215, top[1] - 190), (top[0] + 130, top[1] - 140), (top[0] + 45, top[1] - 26)], t, 23.3, .3, YEL, 9, hd=32)
            if t > 25.5: q = (t - 25.5) % .9 / .9; [arrow(cv, [(m[0] + d, m[1] + 6), (m[0] + d * 1.15, m[1] + 150)], t, 25.5, .35, YEL, 10, hd=34) for d in (-120, 120)]
    def screen(cv):
        write(cv, "凍ると", 100, 326, 84, t, 20.2, dt=.05, out=22.75); write(cv, "約9%", 92, 520, 178, t, 21.0, YEL, dt=.06, out=22.75); write(cv, "ふくらむ", 520, 516, 100, t, 21.35, dt=.05, out=22.75)
        write(cv, "ここが", 100, 326, 84, t, 22.9, dt=.05, out=25.35); write(cv, "ふくらんだ分", 96, 460, 112, t, 23.2, YEL, dt=.05, out=25.35); write(cv, "とけると、縮む", 98, 430, 112, t, 25.5, dt=.05)
    return "close", 0, 1.0 + .03 * ss((t - 20) / 7), (540, 860), world, screen


def s_gone(P, t):
    u = min(1, max(0, (t - 27.7) / 2.9)); i = int(round(STOP + (END - STOP) * u))
    def world(cv, S):
        surface(cv, S, t, 26.5)
        if i < END - 1: act(cv, ice_face(S, "glass", i, i), POSE["I"], "I", t, a=1 - .8 * ss((i - 21) / 4)); drops(cv, S, i, t)
        act(cv, Face(S, 0, "glass"), POSE["G"], "G", t)
        if i >= END: p = S.px((0, -sh.GI, sh.GH)); puff(cv, p[0], p[1] - 10, t, 30.62, 120, WHITE, 9, .35, 7)
    def screen(cv): write(cv, "1滴も", 100, 400, 120, t, 30.62, YEL, dt=.05); write(cv, "あふれない。", 96, 560, 132, t, 30.85, dt=.05)
    return "glass", i, 1.02 + .04 * ss((t - 27.4) / 4), (540, 960), world, screen


def s_water(P, t):
    def world(cv, S):
        act(cv, Face(S, 0, "glass"), POSE["G"], "G", t)
        if t > 32.25: act(cv, Face(S, 0, "water"), POSE["W"], "I", t, a=ss((t - 32.25) / .35) * .92)
    def screen(cv): write(cv, "いなくなったんじゃない。", 100, 380, 80, t, 33.8, dt=.04, mx=800); write(cv, "水に、もどっただけ。", 96, 540, 108, t, 34.75, YEL, dt=.05, mx=830)
    return "glass", END, 1.06 + .08 * ss((t - 31.9) / 1.2), (540, 1000), world, screen


SRC = ["※ 真水の氷を、真水に浮かべた場合", "出典  国立環境研究所「気候変動適応情報プラットフォーム」Q&A", "　　  約9%は、水と氷の密度からの計算"]
def s_end(P, t):
    x = ss((t - 38.7) / .35); sh_ = 3 * math.sin(t * 60) * (39.6 < t < 40.6)
    def world(cv, S):
        act(cv, Face(S, 1, "letter"), POSE["L"], "L", t); act(cv, Face(S, 1, "water"), POSE["W"], "-", t, a=.92); act(cv, Face(S, 1, "glass"), POSE["G"], "G", t)
        if x > 0: hand(cv, S, S.fr[1]["glass"][:3, 3], x, t)
    def screen(cv):
        write(cv, "答えは", 100, 340, 84, t, 36.05, dt=.04); write(cv, "② ぴったり", 96, 490, 136, t, 36.35, YEL, dt=.05, mx=700); write(cv, "あなたは、何番だった？", 104, 600, 54, t, 37.5, dt=.03); notes(cv, SRC, 1474, t, 36.9, 104, 24, 36, band=.5)
        tag(cv, "さあ、冷凍庫へ", 330, 800, t, 39.0, -2, 54, 0xFFFFD75A)
    return "night", 1, 1.02 + .02 * ss((t - 36) / 4), (540 + sh_, 1080), world, screen


def cover(P, t):
    """カバー画像"""
    k, i, z, c, world, _ = s_hook(P, 2.0)
    def screen(cv): write(cv, "この氷が、とけたら", 100, 400, 92, 99, 0); write(cv, "水は、あふれる？", 96, 570, 128, 99, 0, YEL, mx=866)
    return k, i, 1.0, (540, 960), world, screen


CUTS = [(0, s_hook), (2.7, s_wide), (8.0, s_quiz), (12.2, s_melt), (20.0, s_why), (27.4, s_gone), (31.9, s_water), (36.0, s_end)]
if __name__ == "__main__": main(sys.modules[__name__])
