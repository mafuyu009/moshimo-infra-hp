#!/usr/bin/env python3
"""「ケチャップは、なぜ、急に、ドバッ？」の台本と線。使い方は toast.py と同じ（bake / sheet / cover / render）。時刻はすべて仕上がりの秒。
役: E オムライス  Q ケチャップ  F 人さし指（手描き）  N 語り（顔なし）
"""
from play import *

DUR = 25.4; DUST = (.22, 0xFFFFF3D8); COVER_T = 1.2; FADE = False; KET = 0xFFD3281C
OUT = C.set([(0, 1.)], DUR)
say([("N", .06, 1.55, "", "けちゃっぷは、なぜ、きゅうに、どばっ"), ("E", 1.65, 2.5, "ちょっと、かけすぎ！", "ちょっと、かけすぎ"),
     ("Q", 2.7, 3.95, "ごめん！　もう残り少なくて", "ごめん、もうのこりすくなくて"), ("E", 4.05, 4.95, "それと、関係ある？", "それと、かんけいある"), ("Q", 5.05, 6.3, "オックスフォード大が、調べた", "おっくすふぉーどだいが、しらべた"), ("N", 6.4, 7.2, "", "はんにんは、くうき"),
     ("Q", 7.6, 8.6, "しぼると、空気がちぢむ", "しぼると、くうきがちぢむ"), ("Q", 8.75, 9.95, "ばねみたいに、力をためる", "ばねみたいに、ちからをためる"), ("Q", 10.05, 11.3, "中身が減ると、通りやすい", "なかみがへると、とおりやすい"), ("Q", 11.4, 12.55, "ためた力が、いっきに出る", "ためたちからが、いっきにでる"), ("E", 12.7, 13.3, "それが、ドバッ！", "それが、どばっ"),
     ("E", 13.5, 14.0, "防げないの？", "ふせげないの"), ("Q", 14.15, 14.5, "", "ゆっくり"), ("Q", 14.8, 16.0, "残りわずかなら、ふたを外す", "のこりわずかなら、ふたをはずす"), ("Q", 16.75, 17.55, "ゆっくり……ゆっくり……", "ゆっくり、ゆっくり"), ("E", 18.2, 18.7, "……ゆるす", "ゆるす"),
     ("N", 19.3, 20.1, "", "いそぐほど、どばっ"), ("N", 20.4, 21.4, "", "あなたは、なににかける"), ("F", 22.0, 22.65, "おなか、すいた！", "おなか、すいた"), ("Q", 22.8, 23.5, "だめ！　ゆっくり！", "だめ、ゆっくり"), ("Q", 24.4, 25.2, "", "あああああああ")])

rest = (.8, .5, 1.5, .25); hug = (.75, .8, -.1, .55); up = (1.1, -.5, 1.7, -2.0); down = (.55, 1.0, .45, 2.0); hip = (1.0, .8, .25, 1.6); open_ = (1.0, .3, 1.8, -.2); point = (1.0, -.2, 1.4, -1.6); stop = (.9, -.1, 1.5, -1.3)
FL = lambda a, b: [(t, dict(L=((1.1, -.7, 1.6, -1.9) if k % 2 else (1.2, .0, 2.0, -.9)), R=((1.2, .0, 2.0, -.9) if k % 2 else (1.1, -.7, 1.6, -1.9)))) for k, t in enumerate(C.beat(a, b, .15))]
POSE = dict(
    E=[(0, dict(e=1.4, pup=.11, bl=.6, br=.6, m="scream", L=up, R=up))] + FL(.05, 1.2) + [(1.25, dict(e=1.05, pup=.17, lid=.95, m="wob", L=rest, R=rest, bl=.1, br=.1)), (1.6, dict(lid=.25, e=1.15, pup=.15, ex=.8, ey=.5, al=-.35, ar=-.35, m="frown", L=hip, R=open_)),
       (2.6, dict(ex=-.8, ey=.2, lid=.35, m="frown", L=hip, R=hip)), (4.0, dict(lid=.25, br=.5, L=open_)), (5.0, dict(lid=.3, br=.1, m="line", L=hip)), (6.35, dict(e=1.2, lid=0, al=0, ar=0, m="o", bl=.5, br=.5, L=up, R=rest)),
       (7.5, dict(e=1.05, ex=-.3, ey=.9, bl=.2, br=.2, m="line", L=rest, R=rest)), (9.0, dict(m="o")), (10.0, dict(m="line")), (11.5, dict(e=1.35, pup=.12, m="gasp", bl=.6, br=.6, L=hug, R=hug)), (12.65, dict(e=1.1, pup=.16, ex=-.8, ey=.1, al=-.25, ar=-.25, L=point, R=hip, bl=.2, br=.2)),
       (13.45, dict(al=.3, ar=.3, m="wob", L=open_, R=open_)), (14.1, dict(al=0, ar=0, m="line", L=rest, R=rest)), (16.25, dict(e=1.1, ex=0, ey=.2, m="line", L=down, R=down)), (16.7, dict(ey=.95, ex=0, m="wob", L=hug, R=hug)), (17.75, dict(e=1.2, pup=.26, ey=.9, m="o", bl=.5, br=.5)), (18.15, dict(e=1., lid=.2, pup=.26, ey=.1, ex=-.5, m="smile", bl=.2, br=.2)),
       (19.2, dict(ex=0, lid=.15, ey=0, pup=.2, m="smile", L=hip, R=open_)), (21.9, dict(e=1.15, lid=0, ex=-.6, ey=-.2, pup=.16, m="line", L=rest, R=rest, bl=.4, br=.4)), (23.55, dict(e=1.3, pup=.12, m="wob", L=stop, R=stop, bl=.6, br=.6)), (24.35, dict(e=1.45, pup=.10, m="scream", L=up, R=up))] + FL(24.37, 25.4),
    Q=[(0, dict(L=rest, R=rest)), (2.55, dict(e=1.15, pup=.15, al=.35, ar=.35, ex=.7, ey=-.3, m="wob", L=hug, R=hug, bl=.3, br=.3)), (4.0, dict(e=1., lid=.1, ex=.5, al=.1, ar=.1, m="line", L=rest, R=rest)), (5.0, dict(al=0, ar=0, lid=0, ex=.2, e=1.05, R=point, br=.4, m="line")), (6.35, dict(m="smirk", lid=.2)),
       (7.5, dict(ex=.5, ey=.8, lid=0, e=1.05, m="line", L=hug, R=hug, bl=.1, br=.1)), (8.7, dict(e=1.15, pup=.14, L=(.9, .1, .5, .9), R=(.9, .1, .5, .9))), (10.0, dict(R=point, L=hip, e=1.05, pup=.17)), (11.35, dict(e=1.3, pup=.12, L=up, R=up, bl=.5, br=.5)), (12.65, dict(e=1., pup=.17, lid=.3, ex=.8, ey=0, m="line", L=hug, R=hug, bl=0, br=0)),
       (14.1, dict(lid=.1, ex=.1, e=1.05, R=point, L=hip, m="smile", br=.4)), (16.25, dict(ex=.8, ey=-.3, lid=.2, br=0, m="line", R=rest)), (16.7, dict(lid=.45, ex=.7, ey=-.5, R=(1.1, .3, 1.9, .5))), (17.75, dict(lid=.1, m="smile", L=hug, R=hug)), (19.2, dict(ex=0, ey=0, lid=.15, L=hip, R=open_, m="smile")),
       (21.95, dict(e=1.3, pup=.12, lid=0, ex=.9, ey=.5, m="gasp", bl=.5, br=.5, L=hug, R=hug)), (22.75, dict(m="wob", L=stop, R=stop))] + FL(22.8, 23.5) + [(23.55, dict(L=stop, R=stop, m="wob")), (24.35, dict(e=1.45, pup=.10, m="scream", bl=.6, br=.6))] + FL(24.37, 25.4))


def s_splat(P, t):
    i = int(min(11, t / .058)) if t < .66 else int(min(19, 11 + (t - .66) / .17)); j = 12 * math.exp(-t / .4) * math.sin(t * 72)
    def world(cv, S): act(cv, Face(S, i, "omu"), POSE["E"], "E", t, P.img("splat", i)[1], .60); c = S.px((.03, -.44, .24)); puff(cv, c[0], c[1], t, .10, 330, WHITE, 13, .3, 12)
    def screen(cv): scrim(cv); write(cv, "ケチャップは、", 96, 318, 92, t, -.5); write(cv, "なぜ、急に", 96, 444, 104, t, -.4); write(cv, "ドバッ？", 90, 640, 186, t, -.3, YEL, dt=.05)
    return "splat", i, 1.03 + .03 * t / 2.55, (540 + j, 1040), world, screen


def scrim(cv, h=820, a=.46):
    """題字の後ろを少し暗くする"""
    p = skia.Paint(Shader=skia.GradientShader.MakeLinear([skia.Point(0, 0), skia.Point(0, h)], [int(255 * a) << 24 | 0x1A0503, int(200 * a) << 24 | 0x1A0503, 0x001A0503], [0., .62, 1.])); cv.drawRect(skia.Rect.MakeWH(W, h), p)
def zoomer(t, L): a = [q for q in L if t >= q[0] - 1e-6][-1]; return a[1] * (1 + .010 * min(3, t - a[0])), a[2]
def both(P, cv, S, t, i): act(cv, Face(S, i, "ketch"), POSE["Q"], "Q", t); act(cv, Face(S, i, "omu"), POSE["E"], "E", t, P.img("table", i)[1], .60)
WIDE = (.71, (800, 1300))
def s_excuse(P, t):
    z, c = zoomer(t, [(2.55, *WIDE), (4.0, 1.06, (1010, 1480)), (5.0, *WIDE)])
    def world(cv, S): both(P, cv, S, t, 0)
    def screen(cv): write(cv, "オックスフォード大学の", 100, 330, 72, t, 5.05, dt=.025, mx=800, out=6.35); write(cv, "研究によると…", 100, 430, 72, t, 5.5, dt=.03, out=6.35); write(cv, "犯人は、", 100, 330, 92, t, 6.35, dt=.04); write(cv, "空気。", 460, 500, 200, t, 6.75, YEL, dt=.08)
    return "table", 0, z, c, world, screen


def spring(cv, x0, x1, y, h, hot):
    """ばね。縮むほど赤くなる"""
    n = 9; q = [(x0, y)] + [(x0 + (x1 - x0) * (k + .5) / n, y + h * (1 if k % 2 else -1)) for k in range(n)] + [(x1, y)]; c = [int(a + (b - a) * hot) for a, b in zip((96, 170, 214), (240, 82, 48))]; cv.drawPath(path(q), ink(INK, 17)); cv.drawPath(path(q), ink(0xFF000000 | c[0] << 16 | c[1] << 8 | c[2], 9))
def model(cv, t):
    """しくみの図: 指で押す → 空気がばねのように縮む → 中身が減って軽くなる → 一気に飛び出す"""
    if t < 7.45: return
    x0, x1, x2, y, H_, h_ = 200, 560, 905, 480, 92, 44; z = back(min(1, (t - 7.45) / .18)); cv.save(); cv.translate(540, y); cv.scale(z, z); cv.translate(-540, -y); body = path([(x0, y - H_), (x1, y - H_), (x1, y - h_), (x2, y - h_), (x2, y + h_), (x1, y + h_), (x1, y + H_), (x0, y + H_)], True); cv.drawPath(body, ink(INK, 22)); cv.drawPath(body, ink(0xFFEAF6FB, 0, True))
    pr = 150 * ss((t - 7.75) / .8); fly = ss((t - 11.45) / .22); px = x0 + pr; L0 = 1 - .30 * ss((t - 8.6) / 1.4) - .45 * ss((t - 10.1) / 1.2); lx = x2 - (x2 - x1 + 18) * L0; lx = lx + (1250 - lx) * fly; hot = ss((t - 7.9) / 1.0) * (1 - ss((t - 11.5) / .2)); q = 3 * math.sin(t * 60) * hot * (t > 10.6)
    cv.save(); cv.clipPath(body, True); cv.drawRect(skia.Rect.MakeLTRB(lx, y - h_ - 4, 1300, y + h_ + 4), ink(KET, 0, True)); cv.drawPath(path(smooth([(lx, y - h_ - 6), (lx - 16 + q, y), (lx, y + h_ + 6)])), ink(INK, 7)); cv.restore(); cv.drawPath(body, ink(INK, 8)); spring(cv, px + 18, lx - 22 + q if not fly else min(x2 - 30, lx), y + q, 44 - 12 * ss((px - 300) / 80), hot)
    cv.drawRect(skia.Rect.MakeLTRB(px - 6, y - H_ + 6, px + 18, y + H_ - 6), ink(0xFF5A6670, 0, True)); cv.drawRect(skia.Rect.MakeLTRB(px - 6, y - H_ + 6, px + 18, y + H_ - 6), ink(INK, 6)); finger(cv, (px - 8, y), (px - 700, y + 90), 50)
    if fly < 1:                                                        # 口から、少しずつ出る
        d = ss((t - 8.0) / 3.2); cv.drawPath(path(smooth([(x2, y - h_), (x2 + 16 + 20 * d, y - h_ * .5), (x2 + 18 + 22 * d, y + h_ * .6), (x2, y + h_)])), ink(KET, 0, True))
    cv.restore()
    if t > 11.45:
        u = (t - 11.45) / .5; r = np.random.default_rng(6)
        for _ in range(30): a, v, s = r.uniform(-.9, .9), r.uniform(120, 420), r.uniform(6, 22); X, Y = x2 + v * u * math.cos(a), y + v * u * math.sin(a) + 260 * u * u; X < 1120 and u < 2 and cv.drawCircle(X, Y, s, ink(KET, 0, True))
        puff(cv, x2 - 6, y, t, 11.45, 130, WHITE, 11, .3, 10)
def s_air(P, t):
    z, c = zoomer(t, [(7.35, *WIDE)])
    def world(cv, S): both(P, cv, S, t, 0)
    def screen(cv):
        for s, a, b, col in (("空気が、ちぢむ", 7.6, 8.7, WHITE), ("ばねのように、力をためる", 8.75, 10.0, YEL), ("中身が減ると、軽くなる", 10.05, 11.35, WHITE), ("いっきに、飛び出す！", 11.4, None, YEL)): write(cv, s, 96, 330, 76, t, a, col, dt=.03, mx=800, out=b)
        model(cv, t); 7.6 < t < 11.35 and tag(cv, "空気", 320 + 60 * ss((t - 7.75) / .8), 620, t, 7.7, -2, 40); 7.6 < t < 11.35 and tag(cv, "ケチャップ", 760, 578, t, 7.8, 2, 40, KET, WHITE); notes(cv, ["実験は、細いガラス管と油で行ったもの"], 704, t, 8.0, 440, 26, band=.5); tag(cv, "ドバッ！", 800, 610, t, 11.5, 5, 74, 0xFFFFD75A)
    return "table", 0, z, c, world, screen


def s_fix(P, t):
    i = 0 if t < 16.2 else 2 if t < 17.7 else 1; z, c = zoomer(t, [(13.4, *WIDE), (16.2, 1.04, (1010, 1440))])
    def world(cv, S): both(P, cv, S, t, i); q = S.px((.46, -.3, .36)); puff(cv, q[0], q[1], t, 17.7, 200, WHITE, 11, .3, 12); [cv.drawPath(path(h_), ink(KET, 0, True, a)) for h_, a in hearts(q, t) if t > 18.1]
    def screen(cv): write(cv, "ゆっくり。", 94, 400, 172, t, 14.15, YEL, dt=.06, out=16.2); write(cv, "残りわずかなら、", 100, 524, 72, t, 14.8, dt=.03, out=16.2); write(cv, "ふたを外す。", 100, 622, 84, t, 15.3, dt=.04, out=16.2); tag(cv, "ふいて、やりなおし", 560, 560, t, 16.25, -3, 56, out=17.7)
    return "table", i, z, c, world, screen
def hearts(q, t):
    out = []
    for k in range(3):
        u = (t - 18.1 - .22 * k) / 1.2
        if 0 < u < 1: a = np.linspace(0, 2 * np.pi, 24); s = 3.0 + k * .6; out.append(([(q[0] + (k - 1) * 120 + 16 * s * np.sin(b) ** 3, q[1] - 150 - 190 * u - s * (13 * np.cos(b) - 5 * np.cos(2 * b) - 2 * np.cos(3 * b) - np.cos(4 * b))) for b in a], 1 - u))
    return out


SRC = ["出典  C. Cuttle, C. W. MacMinn（2021）arXiv:2112.12898", "　　  オックスフォード大学 工学部の記事", "　　  図は、しくみを表した模式図です"]
def s_end(P, t):
    hit = t >= 24.35; i = 3 if hit else 1; u = .80 * ss((t - 21.85) / .3) + .06 * math.sin(max(0, t - 22.2) * 6) * (t < 24.2) + .20 * ss((t - 24.15) / .2); j = 10 * math.exp(-max(0, t - 24.35) / .5) * math.sin(t * 72) * hit; z, c = zoomer(t, [(19.1, *WIDE)])
    def world(cv, S):
        both(P, cv, S, t, i); b = S.px((-.62 + s3.KR * (.80 if hit else 1.), .10, .90 + PZ_)); tip = np.array([1750., b[1] - 420]) * (1 - u) + np.array([b[0], b[1]]) * u; t > 21.85 and finger(cv, tip, tip + np.array([1250, -410]), 84); q = S.px((-.62, -.1, PZ_ + .03)); hit and puff(cv, q[0], q[1], t, 24.35, 190, WHITE, 11, .3, 12)
    def screen(cv): write(cv, "急ぐほど、", 100, 330, 92, t, 19.3, dt=.035); write(cv, "ドバッ。", 92, 512, 176, t, 19.7, YEL, dt=.07); write(cv, "あなたは、何にかける？", 104, 604, 58, t, 20.4, dt=.03, mx=700); notes(cv, SRC, 1450, t, 19.4, 104, 24, 35, band=.66); tag(cv, "ブッ", 300, 1250, t, 24.37, -6, 88, 0xFFFFD75A)
    return "table", i, z, (c[0] + j, c[1]), world, screen
PZ_ = -.14


def cover(P, t):
    """カバー画像"""
    k, i, z, c, world, _ = s_splat(P, .95)
    def screen(cv): scrim(cv); write(cv, "ケチャップは、", 96, 350, 92, 99, 0); write(cv, "なぜ、急に", 96, 476, 104, 99, 0); write(cv, "ドバッ？", 90, 672, 186, 99, 0, YEL)
    return k, i, 1.0, (540, 960), world, screen


CUTS = [(0, s_splat), (2.55, s_excuse), (7.35, s_air), (13.4, s_fix), (19.1, s_end)]
if __name__ == "__main__": main(sys.modules[__name__])
