#!/usr/bin/env python3
"""「なぜ、おわんは、勝手にすべる？」の台本と線。使い方は toast.py と同じ（bake / sheet / cover / render）。時刻はすべて仕上がりの秒。
役: U おわん（みそ汁）  R ごはん茶わん  N 語り（顔なし）
"""
from play import *

DUR = 25.4; DUST = (.20, 0xFFFFEFD2); COVER_T = 1.2; FADE = False; SHU, SOUP, AIR = 0xFFC4231A, 0xFFC99A58, 0xFFD9EEF8
OUT = C.set([(0, 1.)], DUR)
say([("N", .06, 1.4, "", "なぜ、おわんは、かってにすべる"), ("U", 1.55, 2.5, "いま、動いたよね！？", "いま、うごいたよね"),
     ("R", 2.75, 3.7, "だれも、さわってないよ", "だれも、さわってないよ"), ("U", 3.8, 4.25, "おばけ！？", "おばけ"), ("R", 4.35, 5.35, "犯人は、きみの下", "はんにんは、きみのした"), ("U", 5.45, 5.85, "下？", "した"),
     ("R", 6.3, 7.55, "底のくぼみに、空気がある", "そこのくぼみに、くうきがある"), ("R", 7.65, 8.6, "まわりを、水がふさぐ", "まわりを、みずがふさぐ"), ("R", 8.7, 9.95, "汁の熱で、空気がふくらむ", "しるのねつで、くうきがふくらむ"), ("U", 10.05, 10.75, "ぼく、浮いてる？", "ぼく、ういてる"), ("R", 10.85, 12.1, "持ち上げられて、すべりやすい", "もちあげられて、すべりやすい"), ("R", 12.2, 13.35, "計算では、3℃で足りる", "けいさんでは、さんどでたりる"), ("U", 13.4, 13.8, "3℃！？", "さんど"),
     ("R", 14.0, 15.1, "底の水を、ふいてみて", "そこのみずを、ふいてみて"), ("R", 16.0, 17.1, "すきまから、空気がにげる", "すきまから、くうきがにげる"), ("U", 17.2, 17.7, "止まった！", "とまった"),
     ("N", 18.5, 19.85, "", "うごかすのは、あたたかいくうき"), ("N", 20.2, 21.0, "", "すきなぐは、なに"), ("R", 21.9, 22.65, "あ、水こぼした", "あ、みずこぼした"), ("U", 22.9, 23.3, "え？", "え"), ("U", 24.1, 25.1, "またぁぁぁ！", "またああああああ")])

rest = (.8, .5, 1.5, .25); hug = (.75, .8, -.1, .55); up = (1.1, -.5, 1.7, -2.0); down = (.55, 1.0, .45, 2.0); hip = (1.0, .8, .25, 1.6); open_ = (1.0, .3, 1.8, -.2); point = (1.0, -.2, 1.4, -1.6); stop = (.9, -.1, 1.5, -1.3)
FL = lambda a, b: [(t, dict(L=((1.1, -.7, 1.6, -1.9) if k % 2 else (1.2, .0, 2.0, -.9)), R=((1.2, .0, 2.0, -.9) if k % 2 else (1.1, -.7, 1.6, -1.9)))) for k, t in enumerate(C.beat(a, b, .15))]
POSE = dict(
    U=[(0, dict(e=1.4, pup=.11, bl=.6, br=.6, ex=.3, m="scream", L=up, R=up))] + FL(.05, .9) + [(.9, dict(e=1.1, pup=.16, lid=.95, m="wob", L=hug, R=hug, bl=.2, br=.2)), (1.5, dict(lid=0, e=1.25, pup=.14, ex=-.8, bl=.5, br=.5, L=open_, R=open_, m="a")), (2.0, dict(ex=.8)),
       (2.6, dict(e=1.1, ex=.9, pup=.16, al=.3, ar=.3, m="wob", L=hug, R=hug)), (3.75, dict(e=1.4, pup=.11, m="scream", al=0, ar=0, L=up, R=up, bl=.6, br=.6)), (4.35, dict(e=1.1, pup=.16, ex=.8, m="wob", L=rest, R=rest, bl=.3, br=.3)), (5.4, dict(ex=0, ey=-.95, e=1.2, L=down, R=down, m="o")),
       (6.2, dict(ey=.8, ex=.2, e=1.05, m="line", L=rest, R=rest)), (8.65, dict(e=1.15, m="wob")), (9.0, dict(L=hug, R=hug)), (10.0, dict(e=1.3, pup=.13, ey=-.9, m="o", L=open_, R=open_, bl=.5, br=.5))] + [(10.8 + .3 * k, dict(L=open_ if k % 2 else up, R=up if k % 2 else open_, m="wob", ex=.5 * (-1) ** k)) for k in range(5)] + [(12.3, dict(e=1.1, pup=.16, ey=.8, ex=.2, m="line", L=rest, R=rest, bl=.2, br=.2)), (13.35, dict(e=1.4, pup=.11, ey=0, m="o", L=up, R=up, bl=.6, br=.6)),
       (13.95, dict(e=1.1, pup=.16, ex=.8, m="line", L=rest, R=rest, bl=.2, br=.2)), (15.15, dict(ey=-.9, ex=0, m="gasp", L=up, R=up, bl=.4, br=.4)), (16.0, dict(ey=-.7, m="o", L=rest, R=rest)), (17.15, dict(ey=0, ex=0, e=1.1, m="smile", L=up, R=up, bl=.4, br=.4)), (17.8, dict(lid=.3, L=hip, R=hip, m="smile", bl=.1, br=.1)),
       (18.4, dict(ex=0, ey=0, lid=.2, pup=.19, m="smile", L=hip, R=open_)), (21.85, dict(ex=.9, lid=0, e=1.15, pup=.16, m="line", L=rest, R=rest, bl=.3, br=.3)), (22.85, dict(e=1.3, pup=.13, ey=-.8, ex=.4, m="o", L=hug, R=hug, bl=.5, br=.5)), (23.5, dict(m="wob", al=.3, ar=.3)), (24.0, dict(e=1.45, pup=.10, ex=.8, ey=0, al=0, ar=0, m="scream", bl=.6, br=.6))] + FL(24.02, 25.4),
    R=[(0, dict(lid=.3, m="line", L=hip, R=hip, ex=-.8)), (2.65, dict(lid=.25, L=open_, R=open_)), (3.75, dict(lid=.4, m="smirk", L=hip, R=hip)), (4.3, dict(lid=.15, br=.4, m="smile", L=(1.0, .5, 1.7, 1.3))), (6.2, dict(lid=.1, ey=.7, ex=-.5, L=point, m="line")), (8.65, dict(e=1.05, br=.5)), (10.0, dict(lid=.35, ex=-.8, ey=0, br=0, L=hip, e=1., m="smirk")), (10.8, dict(lid=.1, ey=.6, L=point, m="line")), (12.15, dict(lid=0, e=1.1, br=.5, R=point)), (13.35, dict(lid=.4, L=hip, R=hip, br=0, e=1., ey=0, m="smirk")),
       (13.95, dict(lid=.15, L=(1.0, .5, 1.7, 1.3), m="smile")), (15.95, dict(ey=.5, L=point)), (17.15, dict(lid=.3, ey=0, L=hip, m="smile"))])


def s_slide(P, t):
    i = int(min(9, t / .068)) if t < .66 else int(min(17, 10 + (t - .66) / .115)); j = 8 * math.exp(-max(0, t - .62) / .25) * math.sin(t * 75) * (t > .6)
    def world(cv, S):
        act(cv, Face(S, i, "wan"), POSE["U"], "U", t, P.img("slide", i)[1], .58); x = S.fr[i]["wan"][0, 3]
        if t < .8: [cv.drawPath(path([S.px((x - .66 - .05 * k, 0, z)), S.px((x - 1.05 - .12 * (k % 2), 0, z))]), ink(WHITE, 9, a=max(0, 1 - t / .8))) for k, z in enumerate((.50, .32, .14))]
    def screen(cv): write(cv, "なぜ、おわんは、", 96, 330, 100, t, -.5, mx=820); write(cv, "勝手にすべる？", 92, 492, 126, t, -.36, YEL, dt=.045, mx=860)
    return "slide", i, 1.02 + .03 * t / 2.6, (540 + j, 1020), world, screen


def zoomer(t, L): a = [q for q in L if t >= q[0] - 1e-6][-1]; return a[1] * (1 + .010 * min(3, t - a[0])), a[2]
WIDE = (.71, (808, 1370))
def both(cv, S, t, i, dx=0.): act(cv, Face(S, i, "wan"), POSE["U"], "U", t); act(cv, Face(S, i, "gohan"), POSE["R"], "R", t)
def s_talk(P, t):
    z, c = zoomer(t, [(2.6, *WIDE), (3.75, 1.20, (455, 1480)), (4.3, *WIDE)])
    def world(cv, S): both(cv, S, t, 0)
    def screen(cv): write(cv, "犯人は、", 100, 350, 100, t, 4.4, dt=.04); write(cv, "おわんの下。", 94, 520, 146, t, 4.85, YEL, dt=.05, mx=840)
    return "pair2", 0, z, c, world, screen


_b = np.random.default_rng(12); MOL = [(a, b, p, q) for a, b, p, q in zip(_b.uniform(-.92, .92, 26), _b.uniform(.1, .9, 26), _b.random(26), _b.random(26))]
def under(cv, x, y, R, t, fr, dry=False):
    """おわんの底を横から切って見た図。空気 → 水がふさぐ → あたたまってふくらむ → 浮く"""
    t0 = 6.12 if not dry else 13.92
    if t < t0: return
    z = back(min(1, (t - t0) / .18)); a = np.array(fr); arrow(cv, smooth(np.array([(x - R * .62, y + R * .80), (64, a[1] - 260), (52, a[1] - 90), (a[0] - 205, a[1] + 4)])), t, t0 + .05, .3, WHITE, 7, hd=26); cv.save(); cv.translate(x, y); cv.scale(z, z); c = skia.Path(); c.addCircle(0, 0, R); cv.drawPath(c, ink(0xFF1F4A38, 0, True)); cv.save(); cv.clipPath(c, True)
    wet = ss((t - 7.7) / .35) if not dry else 1 - ss((t - 15.2) / .5); hot = ss((t - 8.8) / .9) if not dry else 1 - ss((t - 16.1) / .8); lift = R * .050 * ss((t - 10.0) / .3) if not dry else R * .050 * (1 - ss((t - 15.9) / .3)); sx = R * .16 * math.sin((t - 10.8) * 5.2) * (lift > 1) * ss((t - 10.8) / .2) if not dry else R * .12 * math.sin(t * 5.2) * (lift > R * .04); g = R * .46
    cv.drawRect(skia.Rect.MakeLTRB(-R, g, R, R), ink(0xFF17120F, 0, True)); cv.drawPath(path([(-R, g), (R, g)]), ink(INK, 7)); cv.save(); cv.translate(sx, -lift); f0, f1, top = R * .50, R * .66, g - R * .34                  # 高台の内がわ・外がわ・おわんの底
    cv.drawRect(skia.Rect.MakeLTRB(-f0, top, f0, g + lift), ink([0xFFD9EEF8, 0xFFFFD9B0][hot > .5] if 0 else 0xFF000000 | int(217 + 38 * hot) << 16 | int(238 - 22 * hot) << 8 | int(248 - 74 * hot), 0, True))
    for a, b, p, q in MOL: v = (1.2 + 3.6 * hot) * (1 if p > .5 else -1); X = f0 * .93 * math.sin(a * 3 + t * v * (.6 + q)); Y = top + (g - top) * (.12 + .76 * (.5 + .5 * math.sin(b * 6 + t * v * (.5 + p)))); cv.drawCircle(X, Y, 6, ink(0xFFE0602C if hot > .5 else 0xFF3F9BD0, 0, True))
    w = [(-R * 1.25, -R * .62), (-R * 1.02, -R * .10), (-f1, top - R * .05), (-f1, g), (-f0, g), (-f0, top), (f0, top), (f0, g), (f1, g), (f1, top - R * .05), (R * 1.02, -R * .10), (R * 1.25, -R * .62)]; inn = [(R * 1.02, -R * .62), (R * .80, -R * .26), (f1 * .9, top - R * .20), (-f1 * .9, top - R * .20), (-R * .80, -R * .26), (-R * 1.02, -R * .62)]
    cv.drawPath(path([(-R * 1.2, -R * .46), (R * 1.2, -R * .46)] + [(R * .94, -R * .46), (R * .80, -R * .26), (f1 * .9, top - R * .18), (-f1 * .9, top - R * .18), (-R * .80, -R * .26), (-R * .94, -R * .46)], True), ink(SOUP, 0, True)); q = path(w + inn, True); cv.drawPath(q, ink(SHU, 0, True)); cv.drawPath(q, ink(INK, 7)); cv.restore()
    if wet > .02:                                                      # すきまをふさぐ水
        for d in (-1, 1): X = sx + d * (f0 + f1) / 2; W_ = R * .22 * wet; q = path(smooth([(X - W_, g - 2), (X - W_ * .55, g - lift - R * .045 * wet), (X + W_ * .55, g - lift - R * .045 * wet), (X + W_, g - 2), (X, g + 7)]), True); cv.drawPath(q, ink(0xFF4BA7DE, 0, True)); cv.drawPath(q, ink(INK, 4))
    if not dry and 8.75 < t < 10.0: [arrow(cv, [(q * R * .34, top - R * .22), (q * R * .34 + 9 * math.sin(t * 9), top - R * .05), (q * R * .34, top + R * .12)], t, 8.8, .25, 0xFFFF9A3C, 11, out=10.0, hd=24) for q in (-1, 0, 1)]
    if not dry and 10.0 < t < 12.15: [arrow(cv, [(q * R * .30 + sx, g - R * .06), (q * R * .30 + sx, top + R * .06 - lift)], t, 10.0, .2, 0xFFFFD75A, 12, out=12.15, hd=26) for q in (-1, 0, 1)]
    if dry and t > 16.05: [arrow(cv, [(d * f0 * .7, g - R * .04), (d * R * .92, g - R * .05)], t, 16.05, .2, 0xFFFFD75A, 12, hd=26) for d in (-1, 1)]
    cv.restore(); cv.drawPath(c, ink(INK, 9)); cv.drawCircle(0, 0, R + 8, ink(WHITE, 6)); cv.restore()


def s_why(P, t):
    z, c = zoomer(t, [(6.1, *WIDE)])
    def world(cv, S): both(cv, S, t, 0)
    def screen(cv):
        S = P.shot("pair2"); under(cv, 335, 545, 236, t, tuple((S.px((-.60, -.2, .0)) - np.array(c)) * z + [540, 960])); write(cv, "おわんの底", 620, 392, 68, t, 6.3, dt=.05)
        for s, y, sz, a, b, col in (("くぼみに", 505, 66, 6.45, 7.6, WHITE), ("空気。", 612, 104, 6.95, 7.6, YEL), ("まわりを", 505, 66, 7.65, 8.65, WHITE), ("水がふさぐ", 606, 84, 8.0, 8.65, YEL), ("あたたまって", 505, 66, 8.75, 10.82, WHITE), ("ふくらむ", 610, 96, 9.3, 10.82, YEL), ("持ち上がって", 505, 66, 10.85, 12.15, WHITE), ("すべりやすい", 606, 84, 11.4, 12.15, YEL), ("空気が約3℃", 505, 66, 12.2, None, WHITE), ("上がれば浮く", 606, 84, 12.55, None, YEL)): write(cv, s, 620, y, sz, t, a, col, dt=.04, mx=350, out=b)
        t > 12.5 and notes(cv, ["底の内径5.5cm・全体250g、", "空気がもれない場合の目安"], 656, t, 12.5, 624, 26, 36)
    return "pair2", 0, z, c, world, screen


def cloth(cv, x, y, w, t):
    """ふきん（線画）"""
    P_ = np.array([(-1.0, -.30), (-.35, -.42), (.30, -.34), (.95, -.44), (1.05, .10), (.90, .46), (.25, .38), (-.40, .50), (-1.05, .36)]) * w + [x, y]; P_[:, 1] += 7 * np.sin(P_[:, 0] / 40 + t * 20); blob(cv, P_, 0xFFFFFAF0, 9); [cv.drawPath(path(smooth([(x + a * w, y - .30 * w), (x + (a + .05) * w, y), (x + a * w, y + .34 * w)])), ink(c_, 10)) for a, c_ in ((-.62, 0xFF5B8FD0), (-.48, 0xFF5B8FD0), (.62, 0xFF5B8FD0))]
def s_fix(P, t):
    i = 0 if t < 15.55 else 1; z, c = zoomer(t, [(13.9, *WIDE)]); u = (t - 15.1) / .85
    def world(cv, S):
        both(cv, S, t, i)
        if 0 < u < 1: a, b = S.px((-1.5, -.75, 0)), S.px((1.6, -.75, 0)); finger_x = a[0] + (b[0] - a[0]) * (u + .05 * math.sin(u * 25)); cloth(cv, finger_x, a[1] + 30, 190, t)
    def screen(cv):
        S = P.shot("pair2"); under(cv, 335, 545, 236, t, tuple((S.px((-.60, -.2, .0)) - np.array(c)) * z + [540, 960]), True); write(cv, "底の水を", 620, 430, 66, t, 14.0, dt=.045, out=15.95); write(cv, "ふくと…", 620, 530, 88, t, 14.5, YEL, dt=.05, out=15.95); write(cv, "空気がにげて", 620, 430, 66, t, 16.0, dt=.04, mx=350); write(cv, "すべりにくい", 620, 536, 84, t, 16.7, YEL, dt=.05, mx=350); tag(cv, "キュッ", 700, 1330, t, 15.25, -5, 70, 0xFFFFD75A, out=16.0)
    return "pair2", i, z, c, world, screen


SRC = ["出典  日本科学未来館 公式X（2021年2月7日）", "　　  「約3℃」は気体の法則による計算。図は模式図", "　　  水をふく対策は、しくみからの提案。熱い汁は、やけどに注意"]
def s_end(P, t):
    i = 9 if t < 24.0 else int(min(26, 18 + (t - 24.0) / .125))
    def world(cv, S):
        act(cv, Face(S, i, "wan"), POSE["U"], "U", t); x = S.fr[i]["wan"][0, 3]; q = S.px((.50, -.62, 0))
        if 22.0 < t < 22.35: y = q[1] - 900 * (1 - ss((t - 22.0) / .2)); t < 22.2 and (blob(cv, [(q[0], y - 46), (q[0] + 25, y), (q[0], y + 26), (q[0] - 25, y)], 0xFF7CC4EC, 6))
        puff(cv, q[0], q[1], t, 22.2, 120, 0xFFBFE6FA, 9, .32, 10)
        if t > 22.2: cv.drawOval(skia.Rect.MakeLTRB(q[0] - 120 * ss((t - 22.2) / .3), q[1] - 20, q[0] + 120 * ss((t - 22.2) / .3), q[1] + 22), ink(0xFF9FD4F0, 0, True, .45))
        if t > 24.05: [cv.drawPath(path([S.px((x - .66 - .05 * k, 0, z)), S.px((x - 1.05 - .12 * (k % 2), 0, z))]), ink(WHITE, 9)) for k, z in enumerate((.50, .32, .14))]
    def screen(cv): write(cv, "うごかすのは、", 100, 330, 92, t, 18.5, dt=.035); write(cv, "温かい空気。", 94, 490, 136, t, 18.95, YEL, dt=.06, mx=840); write(cv, "みそ汁、好きな具は？", 104, 592, 60, t, 20.2, dt=.03, mx=700); notes(cv, SRC, 1450, t, 18.6, 104, 24, 35, band=.62); tag(cv, "ピチャッ", 800, 1330, t, 22.2, 4, 64, 0xFFBFE6FA, out=23.6)
    return "slide", i, 1.04 + .02 * ss((t - 18.4) / 5), (540, 1020), world, screen


def cover(P, t):
    """カバー画像"""
    k, i, z, c, world, _ = s_slide(P, 1.5)
    def screen(cv): write(cv, "なぜ、おわんは、", 96, 370, 100, 99, 0, mx=820); write(cv, "勝手にすべる？", 92, 532, 126, 99, 0, YEL, mx=860)
    return k, i, 1.0, (540, 960), world, screen


CUTS = [(0, s_slide), (2.6, s_talk), (6.1, s_why), (13.9, s_fix), (18.4, s_end)]
if __name__ == "__main__": main(sys.modules[__name__])
