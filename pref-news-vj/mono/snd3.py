#!/usr/bin/env python3
"""もち・ケチャップ・みそ汁の音。作り方は snd.py と同じ（全部を計算で作る）で、曲と効果音だけを足す。
  python snd3.py mochi|ketchup|miso PLATES OUT_DIR
"""
import sys
import snd
from snd import *
from snd2 import groove, goo, fizz


def thin(O):
    """動きながら描く矢印は、コマごとに別の矢印として数えられる。同じ時刻に出るものは1本にまとめる"""
    keep = {}
    for (t0, k), v in O["arrow"].items(): keep.setdefault(round(t0, 1), ((t0, k), v))
    O["arrow"] = dict(keep.values())
def koto(m, d=1.5, br=.82): x = pluck(m, d, br); t = tt(len(x) / SR)[:len(x)]; return x * (1 + .10 * np.exp(-t / .02)) + .12 * marimba(m + 12, d)[:len(x)]
def taiko(t0, g=.5, f=86): mu.add(thump(f * 1.5, f * .62, .6), t0, g); mu.add(wood(f * 3.2, .10), t0, g * .22)
def gliss(t0, d, ms, g=.12, inst=koto, curve=1.):
    """弦をなでる音"""
    for i, m in enumerate(ms): mu.add(inst(m), t0 + d * (i / max(1, len(ms) - 1)) ** curve, g * (.7 + .3 * i / len(ms)), .35 * np.sin(i * .5))
YO = [50, 52, 55, 57, 59, 62, 64, 67, 69, 71, 74, 76, 79, 81, 83, 86, 88]                           # 民謡の音階


# ---------------------------------------------------------------- もち: 雪の庭の、琴と太鼓
def music_mochi():
    for i in range(9): taiko(.02 + .125 * i, .16 + .04 * i, 80 + 3 * i)
    gliss(.02, 1.12, YO, .13, curve=.8); taiko(1.16, .75, 74); [mu.add(koto(m, 2.2), 1.16 + .012 * i, .12, -.2 + .1 * i) for i, m in enumerate((50, 62, 69, 74, 81))]
    def bed(t0, b, n, g=1.):                                           # 低い琴と、小さな太鼓
        for i in range(n):
            r = (38, 45, 43, 45)[i // 4 % 4]; mu.add(pluck(r if i % 2 == 0 else r + 7, .9, .25), t0 + i * b, (.32 if i % 2 == 0 else .20) * g, -.1); i % 4 == 0 and taiko(t0 + i * b, .30 * g, 78); i % 4 in (2, 3) and mu.add(wood(820, .07), t0 + (i + .5) * b, .05 * g, .35); mu.add(shake(), t0 + (i + .5) * b, .022 * g, .4)
    bed(2.5, .35, 12); seq(koto, 2.5, .35, [(0, 74), (.5, 76), (1, 79), (2, 76), (2.5, 74), (3.5, 71), (4, 69), (5, 71), (5.5, 74), (6.5, 76), (8, 81), (8.5, 79), (9, 76), (10, 79), (10.5, 81), (11, 83)], .145, .15); mu.add(pad([62, 69], 2.4), 2.5, .016, -.2)
    bed(6.7, .335, 14, .9); seq(lambda m: marimba(m, .5), 6.7, .335, [(0, 74), (1, 79), (1.5, 81), (3, 79), (4, 83), (4.5, 86), (5.5, 83), (6.5, 81), (8, 79), (8.5, 81), (9.5, 76), (10.5, 74), (12, 76), (13, 79)], .115, .15); seq(koto, 6.7, .335, [(2, 62), (6, 64), (10, 59), (12.5, 62)], .10, -.3)
    gliss(11.35, 1.0, YO[5:], .10); taiko(12.45, .5); [mu.add(koto(m, 1.8), 12.45 + .03 * i, .10, .1 * i - .2) for i, m in enumerate((62, 69, 74, 79))]
    for i in range(16): mu.add(koto(69 + (i % 2) * 2, .5), 13.42 + 1.65 * (i / 16) ** .72, .035 + .006 * i, .25)                # しょうゆの前ぶれ
    taiko(13.42, .28); taiko(14.45, .34); taiko(15.15, .8, 70); gliss(15.15, .55, YO[::-1], .11); mu.add(pad([57, 62, 64, 69], 3.0), 15.6, .022); seq(lambda m: clar(m, .55), 15.75, .36, [(0, 81), (1, 79, .8), (1.5, 76), (3, 74), (4, 76, .8), (5, 79), (6, 81)], .062, .1); [mu.add(pluck(r, 1.3, .2), 15.75 + .72 * i, .26, -.1) for i, r in enumerate((38, 43, 45, 38))]
    bed(18.5, .35, 13); seq(koto, 18.5, .35, [(0, 74), (.5, 76), (1, 79), (1.5, 81), (2.5, 83), (3.5, 81), (4, 79), (5, 76), (6, 74), (6.5, 76), (7.5, 79), (8, 86), (9, 83), (10, 81), (11, 79), (12, 76)], .14, .15); seq(lambda m: celesta(m, 1.2), 18.5, .35, [(0, 86), (4, 83), (8, 88)], .05, .3)
    [taiko(23.05 + .14 * i, .22 + .05 * i) for i in range(4)]; gliss(23.9, .32, YO[4:14], .11); taiko(24.25, .45); [mu.add(koto(m, .6), 24.45 + .105 * i, .07 + .006 * i, .2) for i, m in enumerate((69, 71, 69, 71, 74, 71, 74, 76))]


def steam_hiss(t0, d, g): t = tt(d); fx.add(band(nz(d), 3000, 11000) * np.minimum(1, t / .03) * (.3 + .7 * np.exp(-t / (d * .3))) * np.clip((d - t) / .25, 0, 1) * (1 + .5 * band(nz(d), 5, 30)), t0, g)
def crackle(t0, d, g=.03):
    for _ in range(int(d * 7)): fx.add(tick(R.uniform(900, 2600)), t0 + d * R.random(), g * R.uniform(.3, 1.2), R.uniform(-.4, .4))
def fx_mochi(E):
    thin(E)
    crackle(0, 25.2, .022); fx.add(whistle(240, 760, 1.05, 7.), .12, .06); d = 1.05; t = tt(d); fx.add(band(nz(d), 200, 900) * np.sin(np.pi * t / d) * (1 + .4 * np.sin(2 * np.pi * 14 * t)), .12, .10); fx.add(pop(260, 2.2, .12), 1.14, .26); fx.add(boing(210, .5), 1.16, .12)
    fx.add(drip(420, .2), 5.25, .15, .2); wet.add(bubble(420), 5.5, .14, .2); [wet.add(bubble(R.uniform(500, 1200)), 7.0 + 1.0 * R.random(), .05, -.3) for _ in range(16)]; steam_hiss(7.3, 1.0, .05); fx.add(whistle(300, 980, .9, 8.), 8.35, .035, -.3); fx.add(pop(330, 2., .1), 9.2, .12, -.3)
    fx.add(wood(300, .15), 10.2, .25, -.3); fx.add(boing(180, .6), 11.35, .09, -.3); fx.add(whistle(220, 620, 1.0, 6.), 11.35, .04, -.3); [fx.add(boing(300 + 60 * k, .3), 8.5 + [0, 2.9, 3.4][k], .05, -.2) for k in range(3)]
    d = 1.3; t = tt(d); wet.add(band(nz(d), 300, 2200) * np.minimum(1, t / .05) * np.clip((d - t) / .2, 0, 1) * (.7 + .3 * np.sin(2 * np.pi * 21 * t)), 15.15, .085); [wet.add(bubble(R.uniform(300, 900)), 15.2 + 1.3 * R.random(), .05, R.uniform(-.3, .3)) for _ in range(20)]; steam_hiss(15.35, 2.2, .15); crackle(15.35, 1.5, .07); goo(16.0, 1.2, 8, .05)
    fx.add(swish(.25, 400, 2600, .6), 22.95, .10, .2, lead=.05); fx.add(wood(1250, .08), 23.22, .24, -.2); fx.add(wood(1320, .08), 23.25, .22, .2); fx.add(swish(.3, 300, 3200, .5), 24.05, .12, .2, lead=.04); fx.add(thump(150, 70, .2), 24.26, .28); steam_hiss(24.28, .5, .05)


# ---------------------------------------------------------------- ケチャップ: 洋食屋のブギ
def boogie(t0, b, bars, g=1.):
    """はねる低音。bars: 根音の並び、1小節4拍"""
    for i, r in enumerate(bars):
        for q, k in enumerate((0, 4, 7, 9)): mu.add(pluck(r + k, .5, .3), t0 + (4 * i + q) * b, .34 * g, -.1); mu.add(pluck(r + k, .3, .3), t0 + (4 * i + q + .66) * b, .15 * g, -.1)
        for q in (1, 3): [mu.add(pluck(r + 12 + k, .25, .7), t0 + (4 * i + q) * b, .065 * g, .3) for k in (4, 7, 10)]; mu.add(brush(), t0 + (4 * i + q) * b, .055 * g, .2); mu.add(thump(210, 130, .10), t0 + (4 * i + q) * b, .10 * g)
        for q in (0, .66, 1, 1.66, 2, 2.66, 3, 3.66): mu.add(shake(.05), t0 + (4 * i + q) * b, .026 * g, .4)
def music_ketchup():
    for i, m in enumerate((84, 82, 79, 78, 77, 75, 72, 70, 67, 66, 65, 63, 60)): mu.add(marimba(m, .3), .02 + .05 * i, .14, .3 * np.sin(i)); i % 3 == 0 and mu.add(pluck(48 - i, .4, .4), .02 + .05 * i, .30)
    [mu.add(clar(m, .8), .70, .050, p) for m, p in ((60, -.3), (64, 0), (67, .2), (70, .35))]; mu.add(pluck(36, 1.1, .25), .70, .36); seq(lambda m: pluck(m, .3, .5), 1.62, .145, [(0, 60), (1, 63), (2, 64), (3, 67), (4, 69), (5, 70)], .16, .1)
    boogie(2.55, .30, [36, 36, 41, 43]); seq(lambda m: marimba(m, .4), 2.55, .30, [(0, 72), (.66, 75), (1, 76), (2, 79), (3, 81), (3.66, 79), (4, 76), (5, 72), (7, 79), (8, 81), (8.66, 84), (9, 81), (10, 77), (11, 79), (12, 83), (13, 86), (14, 83), (15, 79)], .125, .15)
    for i in range(24):                                                # 力がたまる: 半音ずつせり上がる
        t0 = 7.35 + .17 * i; mu.add(pluck(40 + i // 2 + (i % 2) * 7, .25, .45), t0, .15 + .006 * i, -.1); mu.add(marimba(64 + i // 2 + 3 * (i % 2), .2), t0, .035 + .003 * i, .2); i % 2 and mu.add(shake(.05), t0, .03 + .001 * i, .3)
    [mu.add(clar(m, .6), 11.45, .055, p) for m, p in ((60, -.3), (64, 0), (67, .2), (72, .35))]; mu.add(pluck(36, 1., .3), 11.45, .42); mu.add(brush(.35), 11.45, .12); boogie(11.95, .30, [36], .9); seq(lambda m: marimba(m, .4), 11.95, .30, [(0, 72), (.66, 76), (1, 79), (2, 84), (2.66, 82), (3, 79), (4, 72)], .12, .15)
    [mu.add(celesta(m, 2.), 14.15 + .07 * i, .085, -.2 + .1 * i) for i, m in enumerate((72, 76, 79, 84))]; mu.add(pad([60, 64, 67], 2.0), 14.2, .020); mu.add(pluck(36, 1.6, .2), 14.15, .30); seq(lambda m: celesta(m, 1.3), 14.8, .42, [(0, 79), (1, 76), (2, 77), (3, 74)], .055, .2)
    seq(lambda m: pluck(m, .4, .4), 16.25, .24, [(0, 48), (1, 55), (2, 52), (3, 55), (4, 53), (5, 55)], .18, -.1); [mu.add(marimba(76 + i, .15), 17.05 + .062 * i, .03 + .006 * i, .2) for i in range(10)]; [mu.add(celesta(m, 2.2), 17.70 + .035 * i, .10, .1 * i - .2) for i, m in enumerate((72, 76, 79, 84, 88))]; mu.add(pad([60, 64, 67, 71], 1.4), 17.72, .024); seq(lambda m: clar(m, .5), 18.0, .30, [(0, 84), (1, 83, .8), (2, 79)], .06, .1)
    boogie(19.1, .30, [36, 43], 1.); mu.add(pluck(36, .9, .3), 21.5, .34); seq(lambda m: marimba(m, .4), 19.1, .30, [(0, 72), (.66, 75), (1, 76), (2, 79), (3, 84), (4, 86), (4.66, 83), (5, 79), (6, 77), (7, 74), (8, 72)], .13, .15)
    for i in range(20): mu.add(pluck(41 + i // 3, .2, .45), 21.9 + .12 * i, .10 + .008 * i, -.15); i > 8 and mu.add(marimba(76 + (i % 2) * 3 + i // 4, .15), 21.9 + .12 * i, .03 + .004 * i, .2)
    for i, m in enumerate((84, 82, 79, 78, 77, 75, 72, 70, 67, 66, 65, 63, 60, 58, 55)): mu.add(marimba(m, .3), 24.37 + .062 * i, .13, .3 * np.sin(i)); i % 3 == 0 and mu.add(pluck(48 - i, .4, .4), 24.37 + .062 * i, .30)


def squirt(t0, d, g, pan=0.):
    """しぼり出す音: ぶりっとした低い雑音と、飛び散り"""
    t = tt(d); q = (R.random(len(t)) > .996) * R.uniform(-1, 1, len(t)) * 7; f = 95 + 60 * np.sin(2 * np.pi * 7 * t) + 40 * t / d; buzz = np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * (.5 + .5 * np.sin(2 * np.pi * 23 * t)); fx.add((band(buzz, 120, 1100) * .55 + band(nz(d), 400, 3800) * .6 + band(q, 700, 5000)) * np.minimum(1, t / .012) * np.exp(-t / (d * .45)) * np.clip((d - t) / .06, 0, 1), t0, g, pan)
def fx_ketchup(E):
    thin(E)
    squirt(.0, .75, .36, .2); [wet.add(splat(), .07 + .11 * k, .18 - .02 * k, .2 - .12 * k) for k in range(4)]; fx.add(thump(150, 60, .3), .08, .35); goo(.6, 1.7, 14, .08); [wet.add(drip(R.uniform(300, 600), .14), .7 + 1.1 * R.random(), .08, R.uniform(-.4, .4)) for _ in range(8)]
    fx.add(pop(300, 1.8, .1), 6.78, .18); fx.add(swish(.25, 300, 2400, .6), 7.42, .08, -.3); d = .8; t = tt(d); fx.add(band(nz(d), 250, 1300) * np.sin(np.pi * t / d), 7.75, .08, -.3); [fx.add(boing(260 + 24 * k, .25), 7.8 + .16 * k, .05 + .004 * k, -.1) for k in range(5)]; [fx.add(wood(240 + 14 * k, .09), 8.9 + .28 * k, .09 + .008 * k, -.1) for k in range(9)]; goo(8.2, 3.0, 12, .045); fx.add(whistle(300, 900, 1.3, 11.), 10.1, .035)
    squirt(11.44, .55, .40, .4); wet.add(splat(), 11.58, .24, .5); fx.add(boing(170, .7), 11.46, .16, .2); fx.add(thump(170, 60, .3), 11.45, .34)
    d = .3; [fx.add(band(nz(d), 1200, 5200) * np.sin(np.pi * tt(d) / d) ** 2, 16.25 + .2 * k, .07, .2 * (-1) ** k) for k in range(2)]; d = .7; t = tt(d); wet.add(band(nz(d), 250, 1200) * np.sin(np.pi * t / d), 17.0, .05); fx.add(pop(520, 2., .1), 17.7, .2, .2); fx.add(clink(2500, 1.2), 17.72, .07, .3); [fx.add(pop(600 + 120 * k, 1.8, .08), 18.1 + .22 * k, .09, .2) for k in range(3)]
    fx.add(swish(.26, 350, 2400, .6), 21.86, .10, .3); fx.add(swish(.18, 400, 3000, .7), 24.15, .14, .1); fx.add(boing(150, .4), 24.34, .14, -.3); squirt(24.36, 1.0, .40, -.2); wet.add(splat(), 24.55, .24); wet.add(splat(), 24.8, .18, .2)


# ---------------------------------------------------------------- みそ汁: 忍び足の探偵
def music_miso():
    Dm, Gm, A7, Bb = [57, 62, 65], [58, 62, 67], [57, 61, 67], [58, 62, 65]
    for i, m in enumerate((74, 73, 72, 71, 70, 69, 68, 67)): mu.add(marimba(m, .3), .02 + .075 * i, .13, -.5 + .07 * i); i % 2 == 0 and mu.add(pluck(50 - i // 2, .3, .4), .02 + .075 * i, .30, -.1)
    [mu.add(clar(m, .7), .68, .050, p) for m, p in ((56, -.3), (62, 0), (65, .2), (71, .35))]; mu.add(pluck(38, 1.2, .25), .68, .36); seq(lambda m: pluck(m, .35, .5), 1.55, .165, [(0, 62), (1, 65), (2, 68), (3, 69), (4, 68), (5, 65)], .15, .1)
    def walk(t0, b, L_, g=1.):                                         # 歩く低音、指を鳴らすような音
        for i, r in enumerate(L_): mu.add(pluck(r, .6, .25), t0 + i * b, .34 * g, -.1); i % 2 and (mu.add(wood(1900, .06), t0 + i * b, .07 * g, .3), mu.add(brush(), t0 + i * b, .040 * g, .2)); mu.add(shake(.05), t0 + (i + .62) * b, .022 * g, .4)
    def stab(t0, ch, g=1.): [mu.add(pluck(m, .25, .7), t0 + .006 * j, .070 * g, .3) for j, m in enumerate(ch)]
    walk(2.6, .35, [38, 41, 45, 44, 43, 46, 45, 41, 40, 37]); [stab(2.6 + .35 * q, c) for q, c in ((1.6, Dm), (3.6, Gm), (5.6, Dm), (7.6, A7))]; seq(lambda m: clar(m, .32), 2.6, .35, [(0, 74), (.6, 77), (1, 81), (2.6, 80), (3, 79), (4, 77), (4.6, 76), (5, 74), (7, 73), (7.6, 76), (8.6, 79)], .065, .12)
    walk(6.1, .325, [38, 41, 45, 46, 43, 46, 50, 49, 45, 43, 40, 37, 38, 41, 45, 46, 43, 46, 50, 46, 45, 47, 49, 45], .95); [stab(6.1 + .325 * q, c) for q, c in ((1.6, Dm), (3.6, Dm), (5.6, Gm), (7.6, Gm), (9.6, A7), (11.6, A7), (13.6, Dm), (17.6, Bb), (21.6, A7))]; seq(lambda m: marimba(m, .4), 6.1, .325, [(0, 74), (.6, 77), (1, 81), (3, 80), (3.6, 81), (4, 82), (5, 79), (7, 77), (8, 76), (8.6, 79), (9, 81), (11, 79), (12, 77), (12.6, 74), (13, 77), (15, 81), (16, 86), (16.6, 82), (17, 79), (19, 82), (20, 81), (21, 79), (22, 76), (23, 73)], .115, .15)
    [mu.add(celesta(m, 1.5), 10.02 + .05 * i, .06, .1 * i) for i, m in enumerate((74, 77, 81, 86))]
    walk(13.9, .33, [43, 47, 50, 47, 45, 49, 52, 49, 50, 49], .85); seq(lambda m: pluck(m, .4, .55), 13.9, .33, [(0, 79), (1, 83), (2, 86), (3, 83), (4, 81), (5, 85), (6, 88), (7, 85), (8, 86), (9, 85)], .11, .15); [mu.add(celesta(m, 1.9), 17.2 + .045 * i, .095, .1 * i - .2) for i, m in enumerate((74, 78, 81, 86, 90))]; mu.add(pluck(38, 1.4, .2), 17.2, .34); mu.add(pad([62, 66, 69], 1.2), 17.22, .020)
    walk(18.4, .35, [38, 41, 45, 44, 43, 46, 45, 41, 38, 38]); [stab(18.4 + .35 * q, c) for q, c in ((1.6, Dm), (3.6, Gm), (5.6, A7), (7.6, Dm))]; seq(lambda m: clar(m, .32), 18.4, .35, [(0, 74), (.6, 77), (1, 81), (2.6, 80), (3, 81), (4, 82), (4.6, 81), (5, 79), (6, 77), (7, 76), (8, 74)], .068, .12)
    mu.add(pluck(44, .9, .3), 22.2, .28); mu.add(pluck(43, .9, .3), 22.9, .28); [mu.add(pluck(50 + (i % 2), .15, .45), 23.3 + .07 * i, .05 + .010 * i, -.1) for i in range(10)]
    for i, m in enumerate((74, 76, 77, 79, 80, 82, 83, 85, 86, 88, 89)): mu.add(marimba(m, .3), 24.02 + .10 * i, .125, -.3 + .09 * i); i % 2 == 0 and mu.add(pluck(38 + i, .3, .4), 24.02 + .10 * i, .30, -.1)


def slide_snd(t0, d, f0, f1, p0, p1, g=.12):
    """ぬれた机をすべる音: すーっと動く雑音と、笛"""
    t = tt(d); x = band(nz(d), 500, 3600) * np.sin(np.pi * np.clip(t / d, 0, 1)) ** .7; n = 8; k = len(x) // n
    for i in range(n): w = np.hanning(2 * k); a, b = i * k - k // 2, i * k + 2 * k - k // 2; q = np.zeros(2 * k); s0, s1 = max(0, a), min(len(x), b); q[s0 - a:s1 - a] = x[s0:s1]; fx.add(q * w, t0 + max(0, a) / SR, g, p0 + (p1 - p0) * i / (n - 1))
    fx.add(whistle(f0, f1, d, 5.), t0, .055, (p0 + p1) / 2)
def fx_miso(E):
    thin(E)
    slide_snd(.0, .66, 1250, 620, -.8, 0); fx.add(wood(260, .16), .66, .34); fx.add(clink(620, .25), .66, .08); wet.add(splat(), .70, .15); d = .9; t = tt(d); wet.add(band(nz(d), 250, 1900) * np.sin(np.pi * t / d) ** .6, .72, .09); goo(.8, 1.1, 10, .06); [wet.add(drip(R.uniform(400, 900), .14), .8 + .9 * R.random(), .08, R.uniform(-.4, .4)) for _ in range(9)]
    fx.add(boing(520, .35), 3.8, .07, -.3); fx.add(swish(.25, 300, 2400, .6), 6.12, .08, -.3); [wet.add(bubble(R.uniform(500, 1100)), 7.7 + .5 * R.random(), .07, -.3) for _ in range(9)]; fx.add(drip(700, .2), 7.75, .14, -.3); fx.add(whistle(260, 560, 1.0, 9.), 8.85, .035, -.3); [fx.add(bubble(R.uniform(260, 520)), 8.9 + 1.0 * R.random(), .06, -.3) for _ in range(12)]; fx.add(boing(240, .5), 10.02, .10, -.3); [slide_snd(10.85 + .6 * k, .5, 820 + 120 * (k % 2), 760 - 120 * (k % 2), -.6 + .5 * (k % 2), -.1 - .5 * (k % 2), .05) for k in range(2)]
    d = .22; [fx.add(band(nz(d), 1500, 6200) * np.sin(np.pi * tt(d) / d) ** 2, 15.12 + .17 * k, .12, -.5 + .25 * k) for k in range(5)]; fx.add(whistle(900, 1500, .14, 0.), 15.28, .07); fx.add(whistle(1000, 1600, .14, 0.), 15.62, .06, .2); steam_hiss(16.05, .8, .07); fx.add(wood(240, .16), 17.18, .30, -.2); fx.add(clink(1900, .7), 17.2, .06, .3)
    fx.add(whistle(1700, 700, .18, 0.), 22.02, .05, .3); wet.add(drip(820, .24), 22.2, .34, .3); wet.add(drip(1200, .18), 22.30, .14, .35); wet.add(splat(), 22.2, .07, .3); slide_snd(24.02, 1.2, 620, 1500, 0, .9, .14)


snd.MUSIC.update(mochi=music_mochi, ketchup=music_ketchup, miso=music_miso); snd.FX.update(mochi=fx_mochi, ketchup=fx_ketchup, miso=fx_miso)
VO = dict(mochi=dict(O=(330, 1.30, -.10, .38), S=(168, 1.02, .25, .46)), ketchup=dict(E=(262, 1.18, .22, .40), Q=(190, 1.06, -.25, .46), F=(182, 1.04, .35, .46)), miso=dict(U=(298, 1.24, -.22, .38), R=(206, 1.10, .25, .44)))
if __name__ == "__main__": snd.VOICE.update(VO.get(sys.argv[1], {})); snd.main()
