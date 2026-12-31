#!/usr/bin/env python3
"""「トーストは、なぜバターの面から落ちる？」の台本と線。
  python toast.py bake PLATES / sheet PLATES 出力.jpg 秒 … / cover PLATES 出力.jpg / render PLATES 出力.mp4 [--from 秒 --to 秒]
役: T トースト  B バター  J ジャム  C いす  K ねこの手  N 語り（顔なし）
"""
import play
from play import *

DUR = 39.0; DUST = (.45, 0xFFFFE9C2); COVER_T = 1.0
OUT = C.set([(0, 1.4), (2.6, 1.7), (8.2, 1.5), (11.6, 1.7), (18.4, 1.35), (21.4, 1.7), (26.4, 1.7), (30.9, 1.15), (32.8, 1.45)], DUR)       # 場面ごとの速さ。OUT: 仕上がりの尺
say([("T", 0.05, 2.3, "", "あああああああああああああああ"), ("N", 2.66, 3.9, "", "さんじゅうびょうまえ"), ("B", 3.75, 5.1, "はぁ……いいお湯", "はあー、いいおゆ"), ("T", 5.1, 6.55, "お湯じゃない。ぼくだ", "おゆじゃない。ぼくだ"), ("B", 6.6, 8.1, "とけちゃう", "とけちゃうー"),
     ("K", 9.2, 9.6, "", "ちょい"), ("K", 9.8, 10.2, "", "ちょい"), ("K", 10.4, 10.8, "", "ちょい"), ("T", 8.45, 9.1, "ん？", "ん？"), ("T", 9.92, 10.5, "え、まって", "え、まって"), ("J", 10.75, 11.6, "あ", "あ"),
     ("J", 11.9, 13.9, "テーブルの高さは、約75センチ", "てーぶるのたかさは、やくななじゅうごせんち"), ("J", 14.0, 15.6, "床まで、約0.4秒", "ゆかまで、やくれいてんよんびょう"), ("J", 15.8, 18.3, "その間に、だいたい半回転", "そのあいだに、だいたいはんかいてん"),
     ("T", 19.5, 20.2, "……", "んんん"), ("J", 20.35, 21.4, "ほらね", "ほらね"),
     ("J", 21.55, 24.2, "イギリスの学校で、9,821回落とした", "いぎりすのがっこうで、きゅうせんはっぴゃくにじゅういっかいおとした"), ("J", 24.4, 26.4, "62パーセントが、バターの面", "ろくじゅうにぱーせんとが、ばたーのめん"),
     ("T", 26.5, 28.0, "じゃあ、どうすれば", "じゃあ、どうすれば"), ("J", 28.1, 30.6, "3メートルなら、だいたい1回転", "さんめーとるなら、だいたいいっかいてん"), ("T", 31.0, 31.7, "", "ばたーがうえ"), ("C", 31.68, 32.8, "で、だれが座るの", "で、だれがすわるの"),
     ("J", 32.92, 34.25, "", "うんが、わるいんじゃない"), ("J", 34.3, 35.3, "", "たかさが、わるい"), ("J", 35.35, 36.95, "", "あなたのは、どっちがしただった"), ("J", 37.95, 38.6, "", "え？")])

hip = (1.3, .9, .35, 1.9); down = (.55, 1.0, .45, 2.0); up = (1.1, -.5, 1.7, -2.0); shrug = (1.0, .75, 1.9, -.35, 1.3); wave = (1.0, .1, 1.3, -1.7); rest = (.8, .5, 1.5, .25)
FL = [(t, dict(L=((1.2, -.9, 1.7, -2.2) if k % 2 else (1.5, .1, 2.6, -.9)), R=((1.5, .1, 2.6, -.9) if k % 2 else (1.2, -.9, 1.7, -2.2)))) for k, t in enumerate(C.beat(.12, 2.6))]
POSE = dict(
    T=dict(fall=[(0, dict(e=1.36, pup=.11, bl=.5, br=.6, m="scream", L=up, R=up))] + FL,
           bath=[(0, dict(lid=.18, m="line", L=rest, R=rest, ey=.1)), (3.9, dict(ey=.75, br=.25)), (5.05, dict(ey=.1, lid=.30, bl=-.15, br=-.05, al=-.2, ar=-.2)), (6.35, dict(lid=.42, m="flat", al=0, ar=0, bl=.05, br=.1)), (7.4, dict(lid=.55, m="wob"))],
           edge=[(0, dict(lid=.1, m="smile", L=rest, R=rest)), (8.45, dict(lid=0, ey=.8, ex=.5, br=.3, m="o")), (9.22, dict(e=1.18, pup=.14, bl=.35, br=.35, m="wob", L=(1.1, -.2, 1.8, -.7), R=(1.1, -.2, 1.8, -.7))), (9.82, dict(ex=.2, ey=-.7, m="gasp")), (10.42, dict(e=1.36, pup=.11, bl=.5, br=.6, m="gasp", L=up, R=up)), (10.95, dict(ex=0, ey=-.3, m="scream"))],
           strobe=[(0, dict(e=1.3, pup=.12, bl=.5, br=.6, ex=0, ey=0, m="gasp", L=up, R=up)), (15.8, dict(m="scream"))],
           tall=[(0, dict(lid=.05, m="line", L=down, R=down, ey=-.2)), (26.5, dict(ex=.6, ey=.1, bl=.2, br=.3, L=shrug, R=shrug)), (28.1, dict(ex=.1, ey=-.85, bl=.4, br=.5, e=1.15, L=down, R=down, m="o")), (28.9, dict(e=1.25, m="scream", L=up, R=up)), (30.0, dict(m="smile", e=1.05, L=(1.6, 0, 2.6, -.3), R=(1.6, 0, 2.6, -.3))), (31.2, dict(e=1., ex=0, ey=0, m="smile", lid=0, bl=.3, br=.3, L=up, R=up)), (31.6, dict(ex=.9, ey=.3, m="line", bl=.1, br=.3, L=down, R=down))]),
    B=dict(fall=[(0, dict(e=1.25, pup=.13, bl=.4, br=.4, m="gasp", L=up, R=up))], bath=[(0, dict(lid=1, m="smile", L=rest, R=rest, bl=.1, br=.1)), (5.08, dict(lid=.3, ey=-.7, m="line")), (5.9, dict(lid=1, m="smile")), (7.2, dict(m="yawn"))], edge=[(0, dict(lid=1, m="smile")), (9.22, dict(lid=.1, m="line", ey=.4)), (10.42, dict(e=1.25, pup=.13, m="gasp", L=up, R=up))]),
    J=dict(edge=[(0, dict(lid=.3, ex=-.4, ey=-.5, L=hip, R=hip)), (9.22, dict(lid=.1, br=.3)), (10.6, dict(lid=0, e=1.12, m="o", bl=.3, br=.3))],
           strobe=[(0, dict(lid=.32, ex=-.7, ey=-.6, L=hip, R=hip)), (11.9, dict(lid=.25, ex=0, ey=0, R=wave)), (14.0, dict(ex=-.6, ey=-.6, R=hip)), (17.4, dict(lid=.35, m="smirk"))], tall=[(0, dict(lid=.3, ex=-.8, ey=0, L=hip, R=hip)), (28.1, dict(L=wave, ex=-.6))],
           end=[(0, dict(lid=.32, ex=-.3, ey=-.7, L=hip, R=hip, m="line")), (34.3, dict(ex=0, ey=0, br=.2, m="smirk")), (36.35, dict(ex=.8, ey=.3, lid=.2, m="line")), (37.05, dict(ex=1, ey=.5, lid=0, e=1.15, bl=.3, br=.3, m="u")), (37.9, dict(ex=0, ey=0, e=1.36, pup=.11, m="gasp", bl=.5, br=.5, L=up, R=up))]),
    C=dict(tall=[(0, dict(lid=.3, m="flat", ex=-.4, ey=.3)), (31.5, dict(ex=0, ey=0, lid=.25)), (32.4, dict(br=.3, m="frown"))]))


def lines_up(cv, t, a=.5):
    """落ちる速さの線"""
    r = np.random.default_rng(int(t * 7.5));
    for _ in range(9): x = r.choice([r.uniform(20, 150), r.uniform(930, 1060)]); y = r.uniform(700, 1700); cv.drawPath(path([(x, y), (x + r.uniform(-3, 3), y - r.uniform(120, 330))]), ink(WHITE, r.uniform(4, 8), a=a))


def s_fall(P, t):
    i = min(19, int(t * 7.5))
    def world(cv, S): lines_up(cv, t); act(cv, Face(S, i, "toast"), POSE["T"]["fall"], "T", t, P.img("fall", i)[1], .35); act(cv, Face(S, i, "butter", .25), POSE["B"]["fall"], "-", t)
    def screen(cv): write(cv, "なぜ、いつも", 100, 314, 86, t, -.6); write(cv, "バターの面から", 96, 452, 122, t, -.4, YEL, dt=.02); write(cv, "落ちる？", 94, 628, 156, t, .45, dt=.09)
    return "fall", i, 1.0 + .04 * t / 2.6, (540, 1000), world, screen


def bath_i(t): return int(min(1, max(0, (t - 3.3) / 4.5)) * 25)
def s_bath(P, t):
    i = bath_i(t); m = i / 25
    def world(cv, S):
        act(cv, Face(S, i, "toast"), POSE["T"]["bath"], "T", t, P.img("bath", i)[1], .62); B = Face(S, i, "butter", m); act(cv, B, POSE["B"]["bath"], "B", t)
        q = B.surf([(-1.25, 1.45), (1.05, 1.35), (1.15, 2.25), (-1.15, 2.4)]); cv.drawPath(path(q, True), ink(PAPER, 0, True)); cv.drawPath(path(q, True), ink(INK, B.lw)); cv.drawPath(path(B.surf([(-1.2, 1.88), (1.1, 1.82)])), ink(INK, B.lw * .8))      # 頭の手ぬぐい
        for k in range(3):                                            # 湯気
            u = (t * .45 + k / 3) % 1; x, y = B.loc((-.30 + .30 * k, -.2, .30)); a = math.sin(math.pi * u); cv.drawPath(path(smooth([(x + 16 * math.sin(3 * s + 5 * u + k), y - 50 - 70 * u - 80 * s) for s in np.linspace(0, 1, 7)])), ink(WHITE, 9, a=.55 * a))
    def screen(cv): write(cv, "30秒前。", 100, 400, 150, t, 2.72, dt=.06)
    return "bath", i, 1.02 + .10 * ss((t - 2.6) / 5.6), (560, 1010), world, screen


EK = [(8.2, 0), (9.20, 1), (9.27, 2), (9.80, 3), (9.87, 4), (10.40, 5), (10.62, 6), (10.74, 7), (10.84, 8), (10.93, 9), (11.01, 10), (11.09, 11)]; TAPS = (9.20, 9.80, 10.40)
def s_edge(P, t):
    i = [k for a, k in EK if t >= a][-1]
    def world(cv, S):
        act(cv, Face(S, i, "jam"), POSE["J"]["edge"], "J", t); act(cv, Face(S, i, "toast"), POSE["T"]["edge"], "T", t, P.img("edge", i)[1], .5); act(cv, Face(S, i, "butter", .55), POSE["B"]["edge"], "-", t)
        if t > 8.75:                                                  # ねこの手
            T = Face(S, i, "toast"); hit = T.loc((-.33, 0, .62)); q = max(ss((t - a + .10) / .10) * (1 - ss((t - a - .10) / .16)) for a in TAPS); inn = ss((t - 8.75) / .3) * (1 - ss((t - 10.75) / .3)); far = np.array([hit[0] - 150, hit[1] - 105.]); tip = far + (hit - far) * q; tip = np.array([-150, 300.]) * (1 - inn) + tip * inn; paw(cv, tip, (-260, 150), 60, t)
    def screen(cv):
        for a, z, r in zip(TAPS, (84, 92, 104), (-5, 4, -4)): write(cv, "ちょい", 390, 350, z, t, a + .02, dt=.03, rot=r, out=a + .5)
    return "edge", i, 1.0 + .05 * ss((t - 8.2) / 3) + .06 * back((t - 10.42) / .25) * (t > 10.42), (570, 900), world, screen


def sprite(cv, P, xy, deg, unit, key, t, a=1., who="-", face=True):
    """切り抜いた回るトーストを貼る。xy: まんなかの画素  unit: 10cm の画素数"""
    i = int(round(deg / 10)) % 36; S = P.shot("spin"); k = unit / S.o; w, h = S.res; x, y = xy; cv.drawImageRect(P.img("spin", i)[0], skia.Rect.MakeXYWH(x - w * k / 2, y - h * k / 2, w * k, h * k), MED, skia.Paint(Alphaf=a)); see = math.sin(math.radians(deg)); A = Face(S, i, "toast", to=lambda q: np.array([x, y]) + (q - np.array([w, h]) / 2) * k)
    if face and see > .22: act(cv, A, key, who, t, a=a)
    return A


SX = -.98
def drop(u, z0=7.42, z1=.12, a0=36, a1=180): return z0 - (z0 - z1) * u * u, a0 + (a1 - a0) * u
def s_strobe(P, t):
    u = max(0, (t - 15.85) / 2.35)
    def world(cv, S):
        act(cv, Face(S, 0, "jam"), POSE["J"]["strobe"], "J", t); key = POSE["T"]["strobe"]; un = S.unit((SX, -.5, 4))
        for g in (0, .25, .5, .75, 1):
            if u > g + .10: z, d = drop(g); sprite(cv, P, S.px((SX, -.5, z)), d, un, key, t, .38, face=False)
        z, d = drop(min(1, u)); sprite(cv, P, S.px((SX, -.5, z)), d, un, key, t); 
        if t > 12.3: p, r = S.px((2.25, -.5, .02)), S.px((2.25, -.5, 7.45)); arrow(cv, [(p + r) / 2, r], t, 12.3, .3, WHITE, 7, 2); arrow(cv, [(p + r) / 2, p], t, 12.3, .3, WHITE, 7, 3)
    def screen(cv): write(cv, "約75cm", 860, 760, 104, t, 12.55, align="r", dt=.05); write(cv, "約0.4秒", 860, 936, 104, t, 14.3, align="r", dt=.05); write(cv, "半回転", 860, 1240, 124, t, 16.75, YEL, align="r", dt=.10); t > 16.5 and arrow(cv, [(680 - 74 * math.cos(a), 1080 - 74 * math.sin(a)) for a in np.linspace(-.2, math.pi + .1, 12)], t, 16.5, .35, YEL, 11, hd=34)
    return "room1", 0, 1.0 + .03 * ss((t - 11.6) / 6.8), (540, 960), world, screen


def s_splat(P, t):
    v = t - 18.4; k = math.exp(-v * 9) * math.sin(v * 60) * 16
    def world(cv, S):
        T = Face(S, 0, "toast"); r = np.random.default_rng(int(t * 6) % 3); b = (.9, .25, 1.6, .75) if t < 19.45 else (.9, .1, 1.5, .45) if t % .5 < .25 else (.9, .3, 1.6, .7); T.u *= 1.1; [T.arm(cv, s, b, r) for s in (0, 1)]
        if t > 18.9: M = np.eye(4); M[:3, 3] = (.34, -3.36, .02); peek(cv, S, M, t)
        c = S.px((0, -2.8, .2)); puff(cv, c[0], c[1] - 40, t, 18.42, 430, WHITE, 15, .32, 12)
    def screen(cv): write(cv, "ベチャ。", 150, 560, 236, t, 18.42, dt=.03, rot=-3)
    return "splat", 0, 1.02 + .10 * math.exp(-v * 7) + .02 * v / 3, (540 + k, 1100 + k * .6), world, screen
def peek(cv, S, M, t):
    """すきまからのぞくバターの目"""
    q = lambda a, b: S.px((M[0, 3] + a, M[1, 3], M[2, 3] + b)); u = back(min(1, (t - 18.9) / .2)); lk = math.sin(t * 2.1) > 0; n = np.linspace(0, 2 * np.pi, 24)
    for s in (-1, 1): c = np.array([s * .105, .10 * u]); E = np.array([q(c[0] + .088 * math.cos(a), c[1] + .088 * u * math.sin(a)) for a in n]); p = path(E, True); cv.drawPath(p, ink(PAPER, 0, True)); d = q(c[0] + (.035 if lk else -.035), c[1] + .02); cv.drawCircle(*d, 8, ink(INK, 0, True)); cv.drawPath(p, ink(INK, 6))


def s_pile(P, t):
    i = int(min(12, max(0, (t - 21.75) / 1.6 * 13)))
    def world(cv, S):
        for s, n in ((-1, 13), (1, 8)):
            top = i + 1 if s < 0 else round((i + 1) * 8 / 13)
            for k in range(min(n, top)):
                M = S.fr[i][f"t{s}_{k}"]; c = M[:3, 3]; g = 1 if s > 0 else 1; r = np.random.default_rng(k + 50 * (s > 0)); lk = np.array([(r.uniform(-.5, .5)), 0]); bl = (t + r.uniform(0, 3)) % 3 < .12
                for e in (-1, 1):
                    o = S.px((c[0] + e * .12 + r.uniform(-.04, .04) * 0, c[1] - .635, c[2] + .012)); R = 17
                    if bl: cv.drawPath(path([(o[0] - R, o[1]), (o[0] + R, o[1])]), ink(INK, 4.5)); continue
                    cv.drawCircle(*o, R, ink(PAPER, 0, True)); cv.drawCircle(*o, R, ink(INK, 4.5)); cv.drawCircle(o[0] + lk[0] * 13, o[1] + (5 if s < 0 else -5), 5, ink(INK, 0, True))
    def screen(cv):
        S = P.shot("pile"); a, b = S.px((-.82, -.3, .055 + 13 * .204)), S.px((.82, -.3, .055 + 8 * .204)); y = S.px((0, -.6, .28))[1]; write(cv, "9,821回、落とした。", 100, 320, 92, t, 21.6, dt=.03); write(cv, "62%", a[0], a[1] - 34, 160, t, 23.45, YEL, align="c", dt=.05); write(cv, "38%", b[0], b[1] - 30, 124, t, 23.75, align="c", dt=.05); tag(cv, "バターが下", a[0], y, t, 24.4, -2, 50, 0xFFFFD75A); tag(cv, "バターが上", b[0], y, t, 24.7, 2, 50)
    return "pile", i, 1.0 + .02 * ss((t - 21.4) / 5), (540, 960), world, screen


def tall_u(t): return min(1, max(0, (t - 28.9) / 2.0))
def s_tall(P, t):
    S = P.shot("tall"); u = tall_u(t); x = -1.05
    if t < 28.9: z, d = 30.62, 90
    elif t < 30.9: z, d = 30.5 - 30.36 * u * u, 60 + 300 * u
    elif t < 31.2: z, d = .12, 0
    else: z, d = .64 + .35 * abs(math.sin(min(1, (t - 31.2) / .4) * math.pi)), 90
    p = S.px((x, -.5, z)); cy = min(S.res[1] - 990, max(960, p[1] + 420 - 330 * ss((t - 30.2) / .7) - 90 * u))
    def world(cv, _):
        act(cv, Face(S, 0, "jam"), POSE["J"]["tall"], "J", t); act(cv, Face(S, 0, "chair"), POSE["C"]["tall"], "C", t)
        for m in range(4):                                            # 高さの目もり
            a = S.px((3.05, -.5, m * 10)); cv.drawPath(path([a, a + [-70, 0]]), ink(WHITE, 8, a=.9)); s = f"{m}m"; cv.drawString(s, a[0] - 90 - width(s, "mk", 74), a[1] + 24, font("mk", 74), ink(WHITE, 0, True, .9)) if m else None
            for j in range(1, 10): b = S.px((3.05, -.5, m * 10 + j)); m < 3 and cv.drawPath(path([b, b + [-34, 0]]), ink(WHITE, 5, a=.6))
        for g in np.arange(.14, 1, .14):
            if .0 < u and g < u - .05: zz = 30.5 - 30.36 * g * g; sprite(cv, P, S.px((x, -.5, zz)), 60 + 300 * g, 150, POSE["T"]["tall"], t, .30 * (1 - ss((t - 30.9) / .3)), face=False)
        sprite(cv, P, p, d, 150, POSE["T"]["tall"], t, 1., "T"); t > 30.9 and puff(cv, p[0], p[1], t, 30.9, 150, WHITE, 11, .3)
    def screen(cv): write(cv, "高さ3mの", 130, 1210, 116, t, 27.2, dt=.05, out=29.0); write(cv, "テーブルなら？", 130, 1366, 116, t, 27.5, dt=.04, out=29.0); write(cv, "バターが、上。", 110, 610, 124, t, 31.0, YEL, dt=.05)
    return "tall", 0, 1.0, (540, cy), world, screen


SRC = ["出典  R. Matthews「Tumbling toast, Murphy's Law…」", "European Journal of Physics（1995）", "同「Testing Murphy's Law」School Science Review（2001）", "落下時間は高さ75cmからの計算。3mは論文の計算値。図は模式"]
def s_end(P, t):
    def world(cv, S):
        J = Face(S, 0, "jam"); act(cv, J, POSE["J"]["end"], "J", t); un = S.unit((SX, -.5, 1)); c = S.px((SX, -.5, .12)); A = sprite(cv, P, c, 180, un, POSE["T"]["strobe"], t, face=False)
        b = np.array([c[0] + un * .50, c[1] - 4]); sw = 8 * math.sin(t * 5) if t > 35.3 else 0; u = back(min(1, max(0, (t - 35.0) / .25)))                               # 白旗
        if t > 35.0: e = b + np.array([44, -150 * u]); cv.drawPath(path(smooth([b, b + [34, -50 * u], e])), ink(INK, 6)); f = e + np.array([-6, -74 * u]); cv.drawPath(path([e + [2, 26], f]), ink(INK, 6)); Q = smooth([f, f + [44, 6 + sw], f + [92, 0 - sw], f + [90, 50 - sw], f + [44, 56 + sw], f + [2, 48]], True); cv.drawPath(path(Q, True), ink(PAPER, 0, True)); cv.drawPath(path(Q, True), ink(INK, 5))
        if t > 36.2:
            h = J.loc((.30, 0, .72)); n = ss((t - 36.2) / .3); q = max(ss((t - a + .08) / .08) * (1 - ss((t - a - .10) / .14)) for a in (36.9, 37.55)) if t < 37.75 else 1; far = h + [95, -25]; tip = np.array([1230, h[1] - 60]) * (1 - n) + (far + (h - far) * q) * n; paw(cv, tip, (1330, h[1] - 90), 40, t)
    def screen(cv):
        write(cv, "運が、悪いんじゃない。", 110, 640, 90, t, 32.95, dt=.045, mx=820); write(cv, "高さが、悪い。", 106, 820, 136, t, 34.3, YEL, dt=.06, mx=840); write(cv, "あなたのは、どっちが下だった？", 112, 936, 54, t, 35.3, dt=.03, mx=790); notes(cv, SRC, 1030, t, 34.9, 130, 24, 37, band=.55)
        for a, b in ((36.9, 37.4), (37.55, 37.9)): write(cv, "ちょい", 470, 352, 70, t, a, dt=.02, rot=-4, out=b)
        write(cv, "え？", 400, 350, 116, t, 37.92, dt=.04)
    return "room1", 0, 1.0 + .10 * ss((t - 37.6) / .5), (700, 500) if t > 37.6 else (540, 960), world, screen


def cover(P, t):
    """カバー画像。一覧で 3:4 に切られても、題名が残る位置に置く"""
    k, i, z, c, world, _ = s_fall(P, 1.0)
    def screen(cv): write(cv, "なぜ、いつも", 100, 376, 100, 99, 0); write(cv, "バターの面から", 96, 530, 126, 99, 0, YEL); write(cv, "落ちる？", 94, 704, 150, 99, 0)
    return k, i, 1.0, (540, 960), world, screen


CUTS = [(0, s_fall), (2.6, s_bath), (8.2, s_edge), (11.6, s_strobe), (18.4, s_splat), (21.4, s_pile), (26.4, s_tall), (32.8, s_end)]
if __name__ == "__main__": main(sys.modules[__name__])
