#!/usr/bin/env python3
"""「なぜ、はちみつは、くさらない？」の台本と線。使い方は toast.py と同じ（bake / sheet / cover / render）。時刻はすべて仕上がりの秒。
役: H はちみつ  M 牛乳  V 菌（手描き）  N 語り（顔なし）
"""
import play
from play import *

DUR = 25.6; DUST = (.40, 0xFFFFE2B0); COVER_T = 2.3; BLUE = 0xFF9BE0FF
OUT = C.set([(0, 1.)], DUR)
say([("N", .06, 1.5, "", "なぜ、はちみつは、くさらない"), ("H", 1.45, 2.7, "たれてるけど、気にしないで", "たれてるけど、きにしないで"),
     ("M", 2.95, 3.95, "ぼくの期限、あさって", "ぼくのきげん、あさって"), ("H", 4.05, 4.95, "わたしは、2年後", "わたしは、にねんご"), ("M", 5.05, 5.60, "え、2年！？", "え、にねん"), ("M", 5.72, 6.95, "冷蔵庫、入ってないのに", "れいぞうこ、はいってないのに"),
     ("N", 7.12, 7.75, "", "そこへ、きん"), ("V", 7.85, 8.55, "いただきまーす", "いただきまーす"), ("H", 8.80, 9.65, "お水、もらうね", "おみず、もらうね"), ("V", 10.0, 10.75, "……のど、かわいた", "のど、かわいた"), ("N", 10.85, 11.95, "", "きんのみずを、すいとる"),
     ("H", 12.15, 13.25, "わたし、ほとんど糖なの", "わたし、ほとんどとうなの"), ("H", 13.40, 14.35, "水は、2割もない", "みずは、にわりもない"), ("H", 14.50, 15.85, "菌は、水がないとふえないのよ", "きんは、みずがないとふえないのよ"),
     ("M", 16.05, 16.85, "じゃあ、無敵じゃん", "じゃあ、むてきじゃん"), ("H", 17.0, 18.0, "弱点は、ひとつだけ", "じゃくてんは、ひとつだけ"), ("N", 18.15, 18.95, "", "ぬれたすぷーん"), ("N", 19.0, 20.5, "", "みずがはいると、きんが、めをさます"), ("V", 20.5, 20.95, "おはよー", "おはよー"),
     ("H", 21.0, 21.85, "ふいて！　ふいてから！", "ふいて、ふいてから"), ("N", 21.95, 22.68, "", "くさらないんじゃない"), ("N", 22.72, 23.6, "", "みずを、あげないだけ"), ("M", 23.68, 24.8, "", "あなたのすぷーん、かわいてる"), ("H", 24.95, 25.45, "", "ああああ")])

rest = (.8, .5, 1.5, .25); hug = (.75, .8, -.1, .55); up = (1.1, -.5, 1.7, -2.0); down = (.55, 1.0, .45, 2.0); hip = (1.0, .8, .25, 1.6); open_ = (1.0, .3, 1.8, -.2); chin = (.9, .9, -.2, -.3); stop = (.9, -.1, 1.5, -1.3)
FL = lambda a, b: [(t, dict(L=((1.1, -.7, 1.6, -1.9) if k % 2 else (1.2, .0, 2.0, -.9)), R=((1.2, .0, 2.0, -.9) if k % 2 else (1.1, -.7, 1.6, -1.9)))) for k, t in enumerate(C.beat(a, b, .15))]
POSE = dict(
    H=[(0, dict(lid=.42, m="line", L=rest, R=rest, ex=-.1)), (.75, dict(ex=.7)), (1.2, dict(ex=0, lid=.5)), (1.45, dict(m="smirk", L=open_, R=open_)), (2.8, dict(lid=.42, ex=-.8, L=hip, R=hip, m="line")), (4.0, dict(lid=.25, ex=-.5, m="smile", br=.3)), (5.05, dict(ex=-.9, lid=.45, m="smirk", br=0)), (6.3, dict(lid=1., m="smile")),
       (7.05, dict(lid=.1, ey=.9, ex=0, m="line", L=None, R=None)), (7.9, dict(ey=.9, br=.35)), (8.75, dict(lid=.35, ey=.8, m="smile", br=.1)), (9.9, dict(lid=.5, m="smirk")),
       (12.05, dict(lid=.25, ex=.6, ey=.1, m="smile", L=hip, R=(1.0, .1, 1.5, -1.0))), (13.35, dict(ey=.8, ex=.5)), (14.45, dict(ex=.1, ey=0, lid=.35, R=hip)), (15.3, dict(lid=.45, m="smirk")),
       (15.95, dict(ex=-.8, lid=.4, m="smirk", L=hip, R=hip)), (16.95, dict(ex=0, lid=.15, bl=.1, br=.3, m="line")), (18.1, dict(lid=0, ey=.9, ex=.1, e=1.15, bl=.4, br=.4, m="o", L=hug, R=hug)), (19.0, dict(m="wob")), (20.45, dict(e=1.28, pup=.12, m="gasp"))] + FL(20.95, 21.9) + [(21.95, dict(L=stop, R=stop, m="wob", ey=.95, e=1.2)),
       (22.7, dict(ey=.9, m="line", L=hug, R=hug)), (23.7, dict(ex=-.4)), (24.35, dict(ex=0, ey=.95, m="wob")), (24.90, dict(e=1.42, pup=.10, ey=.3, m="scream", L=up, R=up, bl=.6, br=.6))],
    M=[(0, dict(lid=.1, m="line", L=rest, R=rest)), (2.8, dict(ex=.5, m="wob", bl=.3, br=.3, al=.3, ar=.3, L=hug, R=hug)), (4.1, dict(ex=.9, ey=-.2, m="line", bl=0, br=0, al=0, ar=0)), (4.95, dict(e=1.35, pup=.12, bl=.5, br=.5, m="scream", L=up, R=up)), (5.7, dict(e=1.1, pup=.17, L=rest, R=open_, m="o", bl=.2, br=.3)),
       (15.95, dict(e=1.15, ex=.8, ey=0, bl=.4, br=.4, L=up, R=up, m="smile")), (17.0, dict(e=1., L=rest, R=rest, m="line", bl=.1, br=.1)), (18.15, dict(ex=.9, ey=.6, m="o", br=.3)), (19.9, dict(L=hug, R=hug, m="wob", e=1.1)), (21.0, dict(ex=.9, ey=.2)), (22.0, dict(e=1., ey=.1, m="line", L=rest, R=rest)), (23.65, dict(ex=0, ey=0, lid=.12, m="smile", L=down, R=(1.0, .1, 1.5, -1.2))), (24.90, dict(ex=.9, lid=0, e=1.3, pup=.12, m="gasp", L=hug, R=hug, bl=.5, br=.5))],
    V=[(0, dict(m="smile", L=up, R=up)), (8.6, dict(ey=-.7, m="o", L=rest, R=rest)), (9.0, dict(e=1.2, pup=.12, m="wob", bl=.3, br=.3)), (9.9, dict(lid=.45, e=1., m="frown", L=down, R=down)), (18.0, dict(lid=1., m="line", L=None, R=None)), (19.9, dict(lid=.5, m="yawn")), (20.35, dict(lid=0, e=1.1, m="smile", L=up, R=up))])


def s_hook(P, t):
    i = 1 + int(min(19, max(0, t / 2.45 * 20)))
    def world(cv, S): act(cv, Face(S, i, "honey"), POSE["H"], "H", t, P.img("hook", i)[1], .46)
    def screen(cv): write(cv, "なぜ、はちみつは", 100, 340, 92, t, -.5); write(cv, "くさらない？", 96, 516, 142, t, -.36, YEL, dt=.045)
    return "hook", i, 1.01 + .05 * t / 2.8, (540, 1040), world, screen


def s_pair(P, t):
    def world(cv, S):
        act(cv, Face(S, 0, "milk"), POSE["M"], "M", t); act(cv, Face(S, 0, "honey"), POSE["H"], "H", t); a, b = S.px((-.52, -.3, 1.52)), S.px((.50, -.3, 1.13)); tag(cv, "期限  あさって", a[0], a[1] - 46, t, 3.05, -2, 50); tag(cv, "期限  2年後", b[0], b[1] - 46, t, 4.15, 2, 50, 0xFFFFD75A)
    def screen(cv): write(cv, "常温で、", 100, 370, 112, t, 4.75, dt=.05); write(cv, "2年。", 520, 374, 150, t, 5.0, YEL, dt=.07)
    return "pair", 0, 1.01 + .05 * ss((t - 2.8) / 4.2), (540, 1120), world, screen


G3 = [(-.155, -.10, 1.00, 0.), (.035, -.175, .88, .10), (.190, -.03, 1.08, .20)]                       # 菌の落ちる所・大きさ・遅れ
def s_surf(P, t):
    def world(cv, S):
        act(cv, Face(S, 0, "honey2"), POSE["H"], "H", t); dry = ss((t - 9.0) / 1.5)
        for k, (x, y, s, d) in enumerate(G3):
            o = S.px((x, y, 1.0)); r0 = 104 * s; u = min(1, max(0, (t - 7.30 - d) / .42)); hop = (1 - u) * -760 - 150 * math.sin(math.pi * u); sq = abs(math.sin((t - 7.72 - d) * 11)) * 12 * (0 < t - 7.72 - d < .6)
            if u > 0: germ(cv, o[0] + (1 - u) * (k - 1) * 190, o[1] - r0 * .52 * (1 - .3 * dry) + hop + sq, r0, POSE["V"], t, dry, k, "V" if k == 1 else "-")
            if u >= 1: e = ss((t - 7.72 - d) / .25); q = path(smooth([(o[0] - r0 * .95 * e, o[1] + r0 * .30), (o[0], o[1] + r0 * (.54 - .24 * dry)), (o[0] + r0 * .95 * e, o[1] + r0 * .30)])); cv.drawPath(q, ink(0xFFFFE9A8, 7, a=.8 * e))
            for j in range(4):                                         # 菌から出ていく水のしずく
                w = (t - 8.95 - j * .17 - d) % .68 / .68
                if 8.95 + d + j * .17 < t < 10.35: a = (-.9, -.35, .35, .9)[j]; c = (o[0] + math.sin(a) * (r0 * .8 + 100 * w), o[1] + 4 + math.cos(a) * 52 * w + 26 * w); v = 15 * s * math.sin(math.pi * min(1, w * 1.1 + .1)); cv.drawPath(path(smooth([(c[0], c[1] - v * 1.5), (c[0] + v, c[1] + v * .25), (c[0], c[1] + v), (c[0] - v, c[1] + v * .25)], True), True), ink(BLUE, 0, True, .95)); cv.drawPath(path(smooth([(c[0], c[1] - v * 1.5), (c[0] + v, c[1] + v * .25), (c[0], c[1] + v), (c[0] - v, c[1] + v * .25)], True), True), ink(INK, 3.5))
    def screen(cv): write(cv, "そこへ、菌。", 100, 350, 112, t, 7.1, dt=.05, out=10.75); write(cv, "菌の水を、", 100, 330, 96, t, 10.8, dt=.04); write(cv, "すいとる。", 96, 492, 134, t, 11.15, YEL, dt=.05)
    return "surf", 0, 1.01 + .05 * ss((t - 7.0) / 5), (540, 900), world, screen


def s_gauge(P, t):
    def world(cv, S):
        act(cv, Face(S, 0, "honey"), POSE["H"], "H", t); x = S.px((-.37 + s2.HR, 0, .4))[0] + 34; y0, y1 = S.px((-.37, -s2.HR, .0))[1], S.px((-.37, -s2.HR, .985))[1]; m = y0 + (y1 - y0) * .819
        for a, b, t0, col in ((y0 - 4, m + 9, 12.35, YEL), (m - 9, y1, 13.45, BLUE)): stroke(cv, [(x, a), (x + 26, a)], t, t0, .10, col, 9); stroke(cv, [(x + 26, a), (x + 26, b)], t, t0 + .08, .25, col, 9); stroke(cv, [(x + 26, b), (x, b)], t, t0 + .30, .10, col, 9)
        tag(cv, "糖 約82%", x + 218, (y0 + m) / 2, t, 12.6, -2, 74, 0xFFFFD75A); tag(cv, "水 約18%", x + 218, (y1 + m) / 2 - 10, t, 13.65, 2, 74, 0xFFBFE9FF)
    def screen(cv): write(cv, "水が、たりないから", 100, 330, 84, t, 14.5, dt=.035); write(cv, "菌が、ふえにくい。", 96, 476, 104, t, 14.95, YEL, dt=.04, mx=800)
    return "gauge", 0, 1.01 + .03 * ss((t - 12) / 4), (540, 1000), world, screen


SPOON = [(18.02, 1), (18.12, 2), (18.22, 3), (20.98, 4), (21.16, 5), (24.86, 6), (24.96, 7), (25.10, 8), (25.24, 9), (25.38, 10)]
def s_spoon(P, t):
    i = ([0] + [k for a, k in SPOON if t >= a])[-1]; j = 5 * math.sin(t * 50) * (24.9 < t < 25.3)
    def world(cv, S):
        act(cv, Face(S, i, "milk"), POSE["M"], "M", t); act(cv, Face(S, i, "honey"), POSE["H"], "H", t, P.img("pair", i)[1] if i > 5 else None, .46)
        if 3 <= i <= 5:
            M = S.fr[i]["spoon"]; o = S.px(M[:3, :3] @ [0, -.03, .20] + M[:3, 3]); u = ss((t - 19.55) / .3)
            if u > 0: [germ(cv, o[0] + x * u, o[1] + y * u, 42 * s * u, POSE["V"], t, max(0, 1 - u) * .5, k + 3, "V" if k == 0 else "-") for k, (x, y, s) in enumerate(((-64, -34, 1.1), (58, -62, .9), (-40, 62, .8)))]
            if t < 19.5: [cv.drawPath(path([(o[0] + a * 62, o[1] + b * 78), (o[0] + a * 92, o[1] + b * 112)]), ink(BLUE, 7, a=ss((t - 18.3) / .15))) for a, b in ((-1, -.55), (-1.15, .25), (1, -.55), (1.15, .25))]
    def screen(cv):
        write(cv, "弱点は、", 100, 330, 84, t, 17.1, dt=.05, out=19.0); write(cv, "ぬれたスプーン。", 96, 476, 112, t, 18.15, BLUE, dt=.045, mx=690, out=19.0)
        write(cv, "水が入ると、", 100, 330, 84, t, 19.05, dt=.045, out=21.9); write(cv, "菌が、目をさます。", 96, 476, 112, t, 19.65, YEL, dt=.045, mx=690, out=21.9)
        write(cv, "くさらないんじゃない。", 100, 330, 84, t, 21.95, dt=.03, mx=690); write(cv, "水を、あげないだけ。", 96, 476, 112, t, 22.7, YEL, dt=.04, mx=690); write(cv, "あなたのスプーン、かわいてる？", 102, 568, 50, t, 23.7, dt=.03, mx=680)
        notes(cv, ["※ 1歳未満の赤ちゃんには、与えないでください（厚生労働省）"], 1500, t, 22.3, 104, 27, 36, 0xFFFFE08A, .62); notes(cv, SRC, 1556, t, 22.3, 104, 23, 33, band=.62)
    return "pair", i, 1.02 + .03 * ss((t - 15.9) / 5), (540 + j, 1120), world, screen


SRC = ["出典  日本食品標準成分表（八訂）、全国はちみつ公正取引協議会（2023）", "　　  期限2年は、製造時から未開封での例。菌の図は模式", "　　  くさりにくさには、酸性であることなども働く"]
def cover(P, t):
    """カバー画像"""
    k, i, z, c, world, _ = s_hook(P, 2.1); C.now = 1.9
    def screen(cv): write(cv, "なぜ、はちみつは", 100, 380, 92, 99, 0); write(cv, "くさらない？", 96, 556, 142, 99, 0, YEL)
    return k, i, 1.0, (540, 960), world, screen


CUTS = [(0, s_hook), (2.8, s_pair), (7.05, s_surf), (12.05, s_gauge), (15.95, s_spoon)]
if __name__ == "__main__": main(sys.modules[__name__])
