#!/usr/bin/env python3
"""「たたいたのに、なぜ、ふき出す？」の台本と線。使い方は toast.py と同じ（bake / sheet / cover / render）。時刻はすべて仕上がりの秒。
役: A 缶（B となりの缶）  P マグ  F 人さし指（手描き）  N 語り（顔なし）
"""
import play
from play import *

DUR = 25.4; DUST = (.30, 0xFFFFFFF0); COVER_T = 1.2; BEER, FOAM = 0xFFF3B437, 0xFFFFF6DC
OUT = C.set([(0, 1.)], DUR)
say([("N", .06, 1.45, "", "たたいたのに、なぜ、ふきだす"), ("A", 1.5, 2.55, "トントン、したよね！？", "とんとん、したよね"),
     ("P", 2.8, 4.2, "それ、本当に実験した人がいる", "それ、ほんとにじっけんしたひとがいる"), ("N", 4.3, 5.7, "", "でんまーくで、せんさんじゅういちかん"), ("P", 5.8, 7.0, "ふって、たたいて、開けた", "ふって、たたいて、あけた"),
     ("A", 7.3, 8.45, "ぼくは、3回たたかれた", "ぼくは、さんかいたたかれた"), ("B", 8.5, 9.35, "こっちは、そのまま", "こっちは、そのまま"), ("P", 9.45, 9.85, "せーの", "せーの"), ("N", 10.95, 11.55, "", "さは、なし"), ("P", 11.6, 12.55, "ちがいは、誤差のうち", "ちがいは、ごさのうち"),
     ("A", 12.75, 13.1, "なんで！？", "なんで"), ("P", 13.15, 14.25, "ふると、小さな泡だらけ", "ふると、ちいさなあわだらけ"), ("P", 14.35, 15.55, "たたいても、中の泡は残る", "たたいても、なかのあわはのこる"), ("P", 15.65, 16.85, "開けると、いっきにふくらむ", "あけると、いっきにふくらむ"),
     ("A", 17.05, 17.8, "じゃあ、どうすれば", "じゃあ、どうすれば"), ("P", 17.95, 18.25, "", "まつ"), ("P", 18.45, 18.85, "", "それだけ"), ("A", 19.0, 19.45, "何分？", "なんぷん"), ("P", 19.55, 20.7, "それは、これからの研究", "それは、これからのけんきゅう"),
     ("F", 20.95, 21.65, "もう、いいよね？", "もう、いいよね"), ("A", 21.7, 22.25, "まだ！　まだ！", "まだ、まだ"), ("N", 22.3, 23.1, "", "たたくより、まつ"), ("P", 23.2, 24.1, "", "あなたは、たたくは"), ("A", 24.55, 25.2, "", "ああああああ")])

rest = (.8, .5, 1.5, .25); hug = (.75, .8, -.1, .55); up = (1.1, -.5, 1.7, -2.0); down = (.55, 1.0, .45, 2.0); hip = (1.0, .8, .25, 1.6); open_ = (1.0, .3, 1.8, -.2); stop = (.9, -.1, 1.5, -1.3); point = (1.0, -.2, 1.4, -1.6)
FL = lambda a, b: [(t, dict(L=((1.1, -.7, 1.6, -1.9) if k % 2 else (1.2, .0, 2.0, -.9)), R=((1.2, .0, 2.0, -.9) if k % 2 else (1.1, -.7, 1.6, -1.9)))) for k, t in enumerate(C.beat(a, b, .15))]
POSE = dict(
    A=[(0, dict(e=1.4, pup=.11, bl=.55, br=.55, m="scream"))] + FL(.01, 1.4) + [(1.45, dict(e=1.15, pup=.15, L=rest, R=(1.1, .1, 1.9, -.5), ex=.8, bl=.1, br=.4, m="a")), (2.3, dict(lid=.35, m="frown")),
       (7.2, dict(e=1., pup=.17, lid=.1, ex=.3, bl=.1, br=.2, m="smile", L=hip, R=rest)), (8.5, dict(ex=.9, lid=.3, m="smirk")), (9.45, dict(ex=0, lid=0, m="line", e=1.1, L=hug, R=hug)), (9.85, dict(e=1.4, pup=.11, m="scream", L=up, R=up, bl=.5, br=.5)), (11.0, dict(e=1.1, ex=.9, m="wob", L=rest, R=rest)), (11.7, dict(lid=.4, m="line", bl=0, br=0)),
       (12.65, dict(e=1.3, pup=.13, lid=0, ex=.6, bl=.5, br=.5, m="o", L=up, R=up)), (13.2, dict(e=1., pup=.17, L=rest, R=rest, m="line", ex=.5, ey=.8, bl=.2, br=.2)), (14.4, dict(ey=.9, m="wob")), (15.7, dict(e=1.2, m="gasp", L=hug, R=hug)), (16.95, dict(ey=0, ex=.9, e=1.1, al=.3, ar=.3, m="wob", L=open_, R=open_)), (17.95, dict(e=1.2, m="o", al=0, ar=0)), (18.6, dict(e=1., lid=.1, m="line", L=rest, R=rest)),
       (20.8, dict(ex=-.9, ey=.8, lid=0, e=1.3, pup=.12, bl=.5, br=.5, m="gasp", L=hug, R=hug))] + FL(21.65, 22.3) + [(22.3, dict(L=stop, R=stop, m="wob", ex=-.4, ey=.9)), (24.5, dict(e=1.45, pup=.10, m="scream", bl=.6, br=.6))] + FL(24.52, 25.4),
    B=[(0, dict(lid=.3, m="line", L=rest, R=rest, ex=-.5)), (8.5, dict(lid=.15, m="smile", ex=-.8, R=open_)), (9.45, dict(ex=0, lid=0, m="line", e=1.1, L=hug, R=hug)), (9.85, dict(e=1.4, pup=.11, m="scream", L=up, R=up, bl=.5, br=.5)), (11.0, dict(e=1.1, ex=-.9, m="wob", L=rest, R=rest)), (11.7, dict(lid=.4, m="line", bl=0, br=0))],
    P=[(0, dict(lid=.35, m="line", L=hip, R=None, ex=-.6)), (13.1, dict(lid=.2, ey=.7, ex=-.5, L=point, m="smile")), (15.6, dict(ey=.8, br=.3)), (16.9, dict(ex=-.8, ey=0, lid=.35, L=hip, br=0)), (17.9, dict(lid=.1, ex=0, m="smile", L=point)), (18.5, dict(lid=.4, m="smirk")), (19.5, dict(lid=.45, ex=-.9, m="line", L=(1.1, .3, 1.7, .9))), (20.8, dict(ex=-.9, ey=.5, lid=.15, L=hip, br=.3, m="line")), (23.15, dict(ex=0, ey=0, lid=.2, m="smile", L=point)), (24.5, dict(ex=-.9, e=1.3, lid=0, pup=.12, m="gasp", L=hug, bl=.5, br=.5))])


def s_burst(P, t):
    i = int(min(19, 7 + (t / .10 if t < .30 else 3 + (t - .30) / 2.1 * 10))); j = 9 * math.exp(-t / .5) * math.sin(t * 70)
    def world(cv, S):
        act(cv, Face(S, i, "can"), POSE["A"], "A", t, P.img("burst", i)[1], .58); u = ss(t / .28); w = 7 * math.sin(t * 40) * (t < 1.2); c = S.px((.27, -.20, .36)); finger(cv, (c[0] + 78 * u + w, c[1] + 40 * u), (1330, c[1] + 620), 84)
    def screen(cv): write(cv, "たたいたのに、", 100, 330, 100, t, -.5); write(cv, "なぜ、ふき出す？", 96, 496, 124, t, -.36, YEL, dt=.045, mx=860)
    return "burst", i, 1.03 + .03 * t / 2.65, (540 + j, 1060), world, screen


def s_crowd(P, t):
    u = ss((t - 3.45) / 1.35); L = s2.army(); near = [(x, y) for x, y in L[:95]]
    def world(cv, S):
        for k, (x, y) in enumerate(near[::-1]):                        # 手前の列だけ、小さな目をつける
            r = np.random.default_rng(len(near) - k); o = [S.px((x + e * .105, y - s2.CR, .70)) for e in (-1, 1)]; R = S.unit((x, y, .7)) * .088; lk = (r.uniform(-.5, .5), r.uniform(-.4, .4)) if t < 5.75 else (.0, -.6)
            if o[1][0] < -40 or o[0][0] > 2200: continue
            for q in o:
                if (t + r.uniform(0, 3)) % 2.6 < .12: cv.drawPath(path([(q[0] - R, q[1]), (q[0] + R, q[1])]), ink(INK, R * .24)); continue
                cv.drawCircle(*q, R, ink(PAPER, 0, True)); cv.drawCircle(*q, R, ink(INK, R * .22)); cv.drawCircle(q[0] + lk[0] * R, q[1] + lk[1] * R, R * .26, ink(INK, 0, True))
            c = S.px((x, y - s2.CR, .70 - .16)); m = R * .5
            if t < 5.75: cv.drawPath(path([(c[0] - m, c[1]), (c[0] + m, c[1])]), ink(INK, R * .22))
            else: cv.drawOval(skia.Rect.MakeLTRB(c[0] - m * .7, c[1] - m, c[0] + m * .7, c[1] + m), ink(0xFF241010, 0, True))
    def screen(cv): write(cv, "デンマークの研究", 100, 330, 84, t, 4.55, dt=.03, mx=800); write(cv, "1,031缶。", 92, 508, 168, t, 4.95, YEL, dt=.06, mx=840)
    S = P.shot("crowd"); z1, z0 = .5035, 1.25; c0 = S.px((0, 0, .9)); z = z0 * (z1 / z0) ** u; c = np.array([c0[0], c0[1] - 180]) * (1 - u) + np.array([1080, 1920]) * u; return "crowd", 0, z * (1 + .02 * ss((t - 5.5) / 1.6)), tuple(c), world, screen


def s_duel(P, t):
    i = 0 if t < 9.85 else int(min(9, 3 + (t - 9.85) / .09)) if t < 10.12 else int(min(9, 6 + (t - 10.12) / .25)); j = 8 * math.exp(-max(0, t - 9.85) / .3) * math.sin(t * 70) * (t > 9.85)
    def world(cv, S):
        m = P.img("duel", i)[1] if i else None; act(cv, Face(S, i, "can"), POSE["A"], "A", t, m, .58); act(cv, Face(S, i, "can", M=S.fr[i]["can2"]), POSE["B"], "B", t, m, .58); [tag(cv, s, S.px((x, -.33, 0))[0], S.px((x, -.33, 0))[1] + 26, t, a, r, 50, c) for s, x, a, r, c in (("たたいた", -.50, 7.35, -2, 0xFFFFD75A), ("そのまま", .50, 8.5, 2, 0xFFFBF6E9))]
        if 7.3 < t < 8.35: u = (t - 7.45) / .28; k = abs(math.sin(math.pi * max(0, u))) if 0 <= u < 3 else 1; c = S.px((-.50 - .17, -s2.CR, .30)); finger(cv, (c[0] - 66 * k, c[1] + 22 * k), (-330, c[1] + 330), 60); [puff(cv, c[0], c[1], t, 7.45 + .28 * q, 46, WHITE, 7, .2, 6) for q in (0, 1, 2)]
    def screen(cv): write(cv, "ふき出す量の差は、", 100, 330, 84, t, 10.5, dt=.035); write(cv, "なし。", 96, 500, 160, t, 11.05, YEL, dt=.07); write(cv, "（差 約0.16g＝誤差のうち）", 104, 590, 50, t, 11.65, dt=.02, mx=700)
    return "duel", i, 1.02 + .03 * ss((t - 7.1) / 5), (540 + j, 1100), world, screen


_b = np.random.default_rng(9); BUB = [(a, math.sqrt(q), s, p, w) for a, q, s, p, w in zip(_b.uniform(0, 6.28, 74), _b.uniform(0, .86, 74), _b.uniform(.55, 1.25, 74), _b.random(74), _b.random(74))]
def scope(cv, x, y, R, t, fr):
    """缶の中をのぞく丸い窓。ふる → 泡だらけ → たたくと壁の泡だけ上がる → 開けるとふくらむ"""
    if t < 13.1: return
    z = back(min(1, (t - 13.1) / .18)); cv.drawPath(path([(x - R * .55 * z, y + R * .84 * z), fr, (x + R * .30 * z, y + R * .95 * z)]), ink(WHITE, 6)); cv.save(); cv.translate(x, y); cv.scale(z, z); c = skia.Path(); c.addCircle(0, 0, R); cv.drawPath(c, ink(BEER, 0, True)); cv.save(); cv.clipPath(c, True); sk = 16 * math.sin(t * 45) * (13.2 < t < 14.1); cv.translate(sk, 0)
    g = ss((t - 13.3) / .6); op = ss((t - 15.7) / .9); wall = lambda q: q > .80
    for a, q, s, p, w in BUB:
        px, py = R * q * math.cos(a), R * q * math.sin(a); r0 = 9 * s * g * (1 + 2.6 * op); dy = 0
        if wall(q): px = math.copysign(R * .93 * abs(math.cos(a)) ** .3, px) if abs(math.cos(a)) > .2 else px; dy = -max(0, t - 14.5 - .3 * p) * 420
        dy -= 260 * op * (t - 15.7) * (.6 + p) if op else 5 * math.sin(t * 3 + 9 * p); yy = py + dy
        if op: yy = (yy + R * 1.2) % (2.4 * R) - 1.2 * R
        elif yy < -R * 1.15: continue
        cv.drawCircle(px, yy, r0, ink(FOAM, 0, True, .82)); cv.drawCircle(px, yy, r0, ink(INK, 3)); cv.drawCircle(px - r0 * .3, yy - r0 * .3, r0 * .22, ink(WHITE, 0, True))
    cv.restore(); cv.drawPath(c, ink(INK, 9)); cv.drawCircle(0, 0, R + 8, ink(WHITE, 6)); cv.restore()
    if 14.35 < t < 15.2:
        for q in (0, 1, 2): puff(cv, x - R - 12, y + 30, t, 14.42 + .24 * q, 42, WHITE, 7, .2, 6)


def s_why(P, t):
    def world(cv, S): act(cv, Face(S, 0, "can"), POSE["A"], "A", t); act(cv, Face(S, 0, "mug"), POSE["P"], "P", t); scope(cv, 330, 560, 236, t, tuple(S.px((-.50, -.33, 1.02))))
    def screen(cv):
        write(cv, "缶の中", 640, 400, 74, t, 13.2, dt=.05); [write(cv, s, 640, 500 + 92 * k, z, t, a, c, dt=.045, mx=330, out=b) for k, s, z, a, b, c in ((0, "小さな泡が", 66, 13.4, 14.35, WHITE), (1, "びっしり", 84, 13.8, 14.35, YEL), (0, "壁の泡は", 66, 14.45, 15.65, WHITE), (1, "とれても…", 84, 14.9, 15.65, YEL), (0, "ふくらんで", 66, 15.75, None, WHITE), (1, "飛び出す", 84, 16.15, None, YEL))]
    return "talk", 0, 1.01 + .02 * ss((t - 12.7) / 4), (540, 1060), world, screen


def clock(cv, x, y, r, t, k):
    cv.drawCircle(x, y, r, ink(PAPER, 0, True)); cv.drawCircle(x, y, r, ink(INK, 8)); a = k * 2 * math.pi
    for j in range(12): b = j * math.pi / 6; cv.drawPath(path([(x + r * .80 * math.sin(b), y - r * .80 * math.cos(b)), (x + r * .90 * math.sin(b), y - r * .90 * math.cos(b))]), ink(INK, 5 if j % 3 == 0 else 3))
    for q, l, w in ((a, .68, 7), (a / 12, .45, 10)): cv.drawPath(path([(x, y), (x + r * l * math.sin(q), y - r * l * math.cos(q))]), ink(INK, w))


SRC = ["出典  E. Sopina ほか（2019）arXiv:1912.01999  ビール330ml缶での実験", "　　  泡のしくみは論文の考察から。絵の泡の量は誇張しています", "　　  お酒は、20歳になってから"]
def s_wait(P, t):
    j = 4 * math.sin(t * 55) * (t > 24.5); u = .72 * ss((t - 20.85) / .35) + .10 * math.sin(max(0, t - 21.2) * 5) * (21.2 < t < 24.3) + .28 * ss((t - 24.25) / .22)
    def world(cv, S):
        act(cv, Face(S, 0, "can"), POSE["A"], "A", t); act(cv, Face(S, 0, "mug"), POSE["P"], "P", t); p = S.px((-.50, -.05, 1.20))
        if u > 0: a, b = np.array([-330., p[1] - 420]), np.array([p[0] - 14, p[1] - 6]); tip = a + (b - a) * u; finger(cv, tip, tip + (a - b) * 1.2, 66); t > 24.45 and puff(cv, b[0], b[1] - 10, t, 24.47, 70, WHITE, 9, .3, 8)
    def screen(cv):
        write(cv, "待つ。", 96, 470, 220, t, 17.95, YEL, dt=.10, out=20.85); write(cv, "それだけ。", 110, 620, 92, t, 18.45, dt=.05, out=20.85); 18.9 < t < 20.85 and clock(cv, 800, 450, 130 * back(min(1, (t - 18.9) / .15)), t, (t - 18.9) * 1.1)
        write(cv, "たたくより、", 100, 330, 92, t, 22.3, dt=.035); write(cv, "待つ。", 560, 346, 150, t, 22.8, YEL, dt=.08); write(cv, "あなたは、たたく派？", 104, 450, 56, t, 23.25, dt=.03, mx=640); notes(cv, SRC, 1546, t, 22.35, 104, 24, 35, band=.62); tag(cv, "カシュッ", 560, 760, t, 24.5, -4, 76, 0xFFFFD75A)
    return "talk", 0, 1.03 + .03 * ss((t - 17) / 6), (540 + j, 1060), world, screen


def cover(P, t):
    """カバー画像"""
    k, i, z, c, world, _ = s_burst(P, .95)
    def screen(cv): write(cv, "たたいたのに、", 100, 370, 100, 99, 0); write(cv, "なぜ、ふき出す？", 96, 536, 124, 99, 0, YEL, mx=860)
    return k, i, 1.0, (540, 960), world, screen


CUTS = [(0, s_burst), (2.65, s_crowd), (7.1, s_duel), (12.65, s_why), (16.95, s_wait)]
if __name__ == "__main__": main(sys.modules[__name__])
