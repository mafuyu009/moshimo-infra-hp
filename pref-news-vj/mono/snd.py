#!/usr/bin/env python3
"""2本の音。音楽・効果音・もごもご声を計算で作る（サンプル素材なし）。楽器と効果音の部品は ../desk/foley.py のもの。
  python snd.py toast|ice PLATES OUT_DIR   → mix.wav（もごもご声あり）/ mix_na.wav（声なし）/ sfx.wav（効果音だけ）
文字・札・矢印・ポーズの時刻は台本の側から拾うので、絵の時刻を直したらこれをやり直す。
"""
import importlib, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, "..", "desk"), os.path.join(HERE, "..")]
import numpy as np
from scipy.io import wavfile
import skia
import foley as F
from foley import pluck, marimba, celesta, clar, shake, brush, thump, wood, pop, boing, scratch, swish, paper, drip, band, env, nz, SR, Bus, flt, hall, hz, tt, TAIL, FM
import play

C = play.C
class Warp(Bus):
    """台本の時刻で置くと、仕上がりの時刻に鳴る。lead: その時刻より前に鳴り始める長さ（仕上がりの秒）"""
    def add(s, x, t, g=1., pan=0., lead=0.): super().add(x, float(C.new(t)) - lead, g, pan)
R = np.random.default_rng(21); mu, fx, wet, vo = Warp(), Warp(), Warp(), Bus()
def L(t0, d): return float(C.new(t0 + d) - C.new(t0))                            # 台本の長さ → 仕上がりの長さ


def events(E, plates):
    """場面の関数を空回しして、文字・札・矢印が出る時刻を集める"""
    P = play.Plates(plates); cv = skia.Surface(8, 8).getCanvas(); O = {"write": {}, "tag": {}, "arrow": {}}; cur = [0, 99]; keep = {k: getattr(E, k) for k in O}
    def put(k, f):
        def g(cv, *a, **q):
            t0, key, v = f(a, q)
            if cur[0] - .06 <= t0 < cur[1]: O[k].setdefault((round(t0, 3), key), v)
        return g
    E.write = put("write", lambda a, q: (a[5], a[0], (a[3], q.get("dt", .035), a[1]))); E.tag = put("tag", lambda a, q: (a[4], a[0], a[1])); E.arrow = put("arrow", lambda a, q: (a[2], round(float(np.sum(a[0]))), (a[3], float(a[0][0][0]))))
    for i, (a, fn) in enumerate(E.CUTS):
        b = E.CUTS[i + 1][0] if i + 1 < len(E.CUTS) else E.DUR; cur[:] = a, b
        for t in np.arange(a + .001, b, .13): C.now = float(C.new(t)); k, _, _, _, w, s = fn(P, t); w(cv, P.shot(k)); s(cv)
    for k, f in keep.items(): setattr(E, k, f)
    return O


# ---------------------------------------------------------------- 音の部品
def whistle(f0, f1, d, vib=6., k=1.):
    """スライドホイッスル"""
    t = tt(d); u = t / d; f = f0 * (f1 / f0) ** (u ** k) * (1 + .018 * np.sin(2 * np.pi * vib * t)); p = 2 * np.pi * np.cumsum(f) / SR; return (np.sin(p) + .10 * np.sin(2 * p) + band(nz(d), 1500, 5000) * .03) * np.minimum(1, t / .04) * np.clip((d - t) / .06, 0, 1)
def splat():
    d = .75; t = tt(d); y = band(nz(d), 180, 1400) * np.exp(-t / .055) * 1.3 + flt(nz(d), 240) * np.exp(-t / .05) * 1.6; q = band(nz(d), 500, 2600) * np.exp(-((t - .09) / .05) ** 2) * (.5 + .5 * np.sign(np.sin(2 * np.pi * (38 - 24 * t / d) * t))) * .7; return y + q + thump(95, 40, d) * 1.2
def clink(f=2150, d=1.1, g=1.): t = tt(d); return sum(a * np.sin(2 * np.pi * f * r * t + r) * np.exp(-t / q) for r, a, q in ((1, 1, .22), (1.52, .55, .15), (2.41, .5, .10), (3.77, .3, .05), (5.1, .2, .03))) * np.minimum(1, t / .0008) * g
def tick(f=1900): return wood(f, .05)
def bubble(f=600): d = .10; t = tt(d); return np.sin(2 * np.pi * np.cumsum(f * (1 + 1.6 * (t / d) ** 2)) / SR) * env(t, .006, .03)
def bell(m, d=2.4): f = hz(m); t = tt(d); return sum(a * np.sin(2 * np.pi * f * r * t) * np.exp(-t / q) for r, a, q in ((1, 1, .8), (2.004, .35, .45), (3.98, .22, .16), (6.9, .09, .06))) * np.minimum(1, t / .002)
def pad(ms, d, g=1.): return sum(clar(m, d) for m in ms) * np.interp(tt(d), [0, d * .3, d * .7, d], [.2, 1, 1, .1]) * g
def seq(inst, t0, beat, notes, g, pan=0., hum=.004):
    for q, m, *k in notes: mu.add(inst(m), t0 + q * beat + R.normal(0, hum), g * (k[0] if k else 1), pan)


# ---------------------------------------------------------------- トースト: 朝のどたばた
def music_toast():
    # 落ちている最中: 木琴の下り
    for i in range(20): t0 = .02 + i * .125; mu.add(marimba(89 - i + (i % 2) * 5, .3), t0, .12, .5 * np.sin(i)); i % 2 == 0 and mu.add(pluck(50 - i // 2, .3), t0, .30, -.1)
    # 湯船: 眠い3拍子
    b = .52; t0 = 2.95
    for bar, (rt, ch) in enumerate(((41, [60, 65, 69]), (46, [62, 65, 70]), (43, [58, 62, 67]))):
        t1 = t0 + bar * 3 * b; mu.add(pluck(rt, 1.6, .2), t1, .34, -.1); [mu.add(pluck(m, .5, .6), t1 + q * b + .012 * i, .085, .3) for q in (1, 2) for i, m in enumerate(ch)]; mu.add(pad([ch[0], ch[2]], L(t1, 3 * b)), t1, .022, -.2)
    seq(lambda m: celesta(m, 1.6), t0, b, [(0, 77), (1, 81), (1.5, 79), (2, 77), (3, 74), (4, 82), (5, 81), (6, 79), (7, 74, .8), (8, 72, .7), (9, 77, .6)], .085, .1)
    # しのび足
    b = .30; seq(lambda m: pluck(m, .3, .5), 8.2, b, [(0, 40), (1, 43), (2, 46), (4, 41), (5, 44), (6, 47)], .34, -.1)
    mu.add(pad([68, 74], L(10.45, .7)), 10.45, .03); [mu.add(marimba(74 + 6 * (i % 2), .2), 10.75 + .07 * i, .05 + .008 * i, .2) for i in range(12)]
    # 時間が止まる: 時計と低い弦
    b = 60 / 104
    for i, rt in enumerate((38, 38, 43, 43, 36, 36)):
        t1 = 11.75 + i * 2 * b
        if t1 < 18.2: mu.add(pluck(rt, 1., .2), t1, .34, -.1); mu.add(pluck(rt + 7, .6, .3), t1 + 1.5 * b, .18, -.1); [mu.add(pluck(m, .3, .7), t1 + b + .008 * k, .07, .3) for k, m in enumerate(((57, 62, 65), (58, 62, 67), (55, 60, 64))[i // 2])]; mu.add(brush(), t1 + b, .045, .2)
    seq(lambda m: marimba(m), 11.75, b, [(.5, 69), (1, 74), (2.5, 77), (3, 76), (3.5, 74), (4.5, 70), (5, 74), (6.5, 79), (7, 77)], .12, .15)
    # 9,821回: 行進曲
    b = 60 / 138
    for i in range(11):
        t1 = 21.45 + i * b * 1.0; mu.add(pluck((41, 48, 46, 48)[i % 4] - (12 if i % 8 == 6 else 0), .5, .3), t1, .36, -.1); [mu.add(pluck(m, .25, .7), t1 + b / 2 + .006 * k, .075, .3) for k, m in enumerate((57, 60, 65))]; mu.add(brush(), t1 + b / 2, .05, .2)
    seq(lambda m: marimba(m), 23.45, b, [(0, 77), (.5, 77), (1, 81), (2, 84), (3, 82), (3.5, 79), (4, 77), (5, 72), (6, 77)], .15, .1)
    # どうすれば → 3m
    mu.add(clar(67, L(26.5, .4)), 26.5, .05); mu.add(clar(73, L(26.95, .8)), 26.95, .05); mu.add(pluck(43, 1.4), 26.95, .3)
    [mu.add(marimba(62 + i + (i % 2) * 7, .25), 27.7 + .1 * i, .05 + .006 * i, .3 * (-1) ** i) for i in range(12)]
    for i, m in enumerate((65, 69, 72, 77, 81)): mu.add(celesta(m, 1.4), 30.92 + .05 * i, .10, .2); mu.add(marimba(m), 30.92 + .05 * i, .10, -.2)
    mu.add(pluck(41, 1.), 30.92, .4); [mu.add(clar(m, L(t1, d)), t1, .055, .25) for m, t1, d in ((60, 31.7, .28), (59, 32.0, .28), (58, 32.3, .55))]
    # 締め: のんきな2拍子
    b = 60 / 120
    for bar, (rt, ch) in enumerate(((41, [57, 60, 65]), (38, [57, 62, 65]), (43, [58, 62, 67]), (36, [58, 64, 67]))):
        t1 = 32.85 + bar * 2 * b; mu.add(pluck(rt, .8, .3), t1, .38, -.1); mu.add(pluck(rt + 7, .6, .3), t1 + b, .24, -.1); [(mu.add(pluck(m, .3, .7), t1 + q * b + .007 * k, .08, .3)) for q in (.5, 1.5) for k, m in enumerate(ch)]; mu.add(brush(), t1 + .5 * b, .045, .2); mu.add(shake(), t1 + 1.5 * b, .04, .4)
    seq(lambda m: marimba(m), 32.85, b, [(0, 81), (.5, 77), (1, 72), (1.5, 74), (2, 77), (3, 81), (4, 79), (4.5, 74), (5, 70), (5.5, 74), (6, 76), (7, 72), (8, 77)], .15, .1)
    mu.add(pluck(41, 1.4), 36.87, .3)


def fx_toast(E):
    fx.add(whistle(1500, 520, L(.05, 2.5), 7., .8), .05, .075, .2); d = L(0, 2.55); fx.add(band(nz(d), 300, 2400) * np.interp(tt(d) / d, [0, .12, .9, 1], [.4, 1, 1.4, 0]), .0, .055)
    # 巻き戻し
    d = .32; t = tt(d); fx.add(np.sin(2 * np.pi * np.cumsum(500 + 2600 * (t / d) ** 1.4 + 300 * np.sign(np.sin(2 * np.pi * 34 * t))) / SR) * np.sin(np.pi * t / d) ** .6, 2.6, .085, lead=.20); fx.add(clink(1900, .5), 2.75, .05, -.2)
    for i in range(26): fx.add(bubble(R.uniform(260, 620)), 3.3 + R.random() * 4.6, R.uniform(.02, .055), R.uniform(-.4, .4))
    # ねこの手
    for a, y in zip((9.20, 9.80, 10.40), (.50, .50, .75)): fx.add(swish(.14, 500, 3500, .8), a, .10, -.4, lead=.11); fx.add(wood(320, .12), a, .28, -.1); fx.add(band(nz(.16), 400, 2200) * np.exp(-tt(.16) / .05), a + .02, .12); fx.add(boing(300 + 80 * (a > 10), .4), a + .02, .10)
    d = L(10.6, .8); t = tt(d); fx.add(band(nz(d), 200, 900) * (1 + np.sign(np.sin(2 * np.pi * 22 * t))) * np.sin(np.pi * t / d) * .5, 10.6, .09)                              # きしむ
    # 時間が止まる
    d = .5; t = tt(d); fx.add(np.sin(2 * np.pi * np.cumsum(900 * (1 - .8 * t / d)) / SR) * np.exp(-t / .2), 11.58, .12); fx.add(thump(90, 40, .6), 11.6, .3)
    for k, t0 in enumerate(np.arange(11.95, 15.7, .5)): wet.add(tick(1900 if k % 2 else 1600), t0, .06, .3)
    fx.add(whistle(1300, 330, L(15.85, 2.35), 6., 1.4), 15.85, .085, -.1)
    for g in (.10, .35, .60, .85): fx.add(swish(.18, 400, 2600, .5), 15.85 + 2.35 * g, .10, -.2)
    fx.add(splat(), 18.40, .62); fx.add(wood(130, .3), 18.40, .3); [fx.add(drip(R.uniform(280, 520), .1), 18.55 + R.random() * .5, .07, R.uniform(-.5, .5)) for _ in range(9)]; fx.add(pop(480, 2., .1), 18.9, .20, .2); fx.add(bubble(300), 19.7, .10, .2)
    # 積み上がる
    sc = [60, 62, 64, 65, 67, 69, 70, 72, 74, 76, 77, 79, 81]
    for k in range(13): t0 = 21.75 + k * 1.6 / 13; fx.add(marimba(sc[k], .4), t0, .15, -.3); fx.add(thump(150, 90, .12), t0, .18, -.3); round((k + 1) * 8 / 13) > round(k * 8 / 13) and fx.add(thump(170, 110, .12), t0 + .03, .14, .4)
    fx.add(whistle(1750, 300, L(28.9, 2.), 5., 1.2), 28.9, .085, -.1); [fx.add(swish(.2, 400, 2600, .5), 28.9 + 2.0 * q, .10, .3 * (-1) ** i) for i, q in enumerate((.2, .45, .65, .82))]; fx.add(thump(130, 60, .3), 30.9, .42); fx.add(pop(620, 2., .1), 31.2, .22, -.2); fx.add(wood(240, .2), 31.5, .16, .4)
    fx.add(pop(500, 1.8, .1), 35.0, .14, -.3); fx.add(swish(.25, 500, 3000, .5), 35.0, .06, -.3)
    for a in (36.9, 37.55): fx.add(swish(.12, 500, 3500, .8), a, .10, .5, lead=.10); fx.add(clink(1250, .3), a, .06, .3); fx.add(wood(420, .12), a, .22, .3)
    d = L(37.9, 1.); t = tt(d); fx.add(band(nz(d), 300, 1300) * (1 + np.sign(np.sin(2 * np.pi * 26 * t))) * np.sin(np.pi * t / d) * .5, 37.9, .07, .3); fx.add(whistle(900, 1700, L(38.3, .55), 7.), 38.3, .06, .3)


# ---------------------------------------------------------------- 氷: 夜のオルゴール
def music_ice():
    b = 60 / 84
    def bar(t0, rt, ch, g=1.): mu.add(pluck(rt, 2.2, .15), t0, .26 * g, -.1); [mu.add(bell(m, 1.8), t0 + (q + 1) * b, .030 * g, .3) for q, m in enumerate(ch)]
    seq(bell, .05, b, [(0, 79), (1, 83), (2, 86), (2.6, 85)], .085, .1); mu.add(pluck(43, 2.), .05, .26); mu.add(pad([62, 66], L(.1, 2.4)), .1, .016)
    A = [(43, [71, 74]), (40, [71, 76]), (45, [72, 76]), (38, [69, 74])]
    for i in range(3): bar(2.75 + i * 3 * b, *A[i % 4])
    seq(bell, 2.75, b, [(0, 86), (1, 83), (2, 81), (3, 83), (4, 79, .8), (5, 76, .8), (6, 81), (7, 84), (7.5, 83)], .075, .1)
    # 考える時間
    for i in range(6): t0 = 8.1 + i * .8; mu.add(pluck((38, 45, 39, 45, 40, 46)[i], .5, .4), t0, .24, -.1)
    # とける: 半音ずつせり上がる
    for i in range(24): t0 = 12.7 + i * .29; mu.add(bell(67 + i // 4 + (0, 4, 7, 4)[i % 4], .9), t0, .035 + .0016 * i, .3 * (-1) ** i); i % 4 == 0 and mu.add(pluck(43 + i // 4, 1., .3), t0, .24, -.1)
    # わけ
    for i, (rt, ch) in enumerate(((43, [71, 74]), (47, [74, 78]), (40, [71, 76]), (45, [72, 76]))): bar(20.05 + i * 1.86, rt, ch, .9); mu.add(pad([ch[0] - 12, ch[1] - 12], L(20.05, 1.8)), 20.05 + i * 1.86, .015)
    seq(bell, 20.05, .62, [(0, 83), (2, 86), (3, 85), (5, 81), (6, 83), (7, 79), (9, 76), (10, 79), (11, 81)], .065, .1)
    # 消えていく: 音がひとつずつ減る
    for i, (t0, m) in enumerate(((27.5, 86), (28.05, 83), (28.65, 81), (29.35, 79), (30.1, 78))): mu.add(bell(m, 2.2), t0, .070 - .007 * i, .1)
    mu.add(pad([55, 62, 66], L(27.6, 2.6)), 27.6, .016)
    # いた: いちばん明るい和音
    for i, m in enumerate((67, 71, 74, 79, 83)): mu.add(bell(m, 3.), 32.52 + .07 * i, .075, -.3 + .15 * i)
    mu.add(pluck(43, 2.4, .2), 32.5, .30); mu.add(pad([59, 62, 67], L(32.55, 3.2)), 32.55, .020); seq(bell, 33.8, b, [(0, 86), (1, 88), (1.5, 86), (2, 83), (2.7, 79, .8)], .070, .1); mu.add(pluck(48, 1.8, .2), 34.0, .22); mu.add(pluck(38, 1.8, .2), 35.0, .22)
    for i, (rt, ch) in enumerate(((43, [71, 74]), (48, [72, 76]))): bar(36.05 + i * 1.35, rt, ch)
    seq(bell, 36.35, .45, [(0, 79), (.33, 83), (.66, 86), (1.4, 91), (3, 88), (4, 86)], .080, .1)
    # 冷凍庫
    [mu.add(pluck(m, .3, .5), 39.0 + .17 * i, .24) for i, m in enumerate((43, 44, 45, 46))]; [mu.add(bell(74 + 5 * (i % 2), .3), 39.7 + .085 * i, .034, .3 * (-1) ** i) for i in range(16)]; [mu.add(pluck(37 + i % 2, .25), 39.7 + .17 * i, .20) for i in range(8)]


def fx_ice(E):
    fx.add(clink(2300), .02, .10, -.1); fx.add(clink(1700, .8), .19, .07, .1); fx.add(clink(2500, .7), 1.86, .07); fx.add(clink(2100, .8), 2.72, .06, .3)
    for t0 in (9.6, 10.4, 11.2): fx.add(wood(980, .1), t0, .20, .2); fx.add(wood(720, .08), t0 + .4, .10, .2)
    fx.add(bell(91, 1.2), 12.0, .06, .2)
    for k, t0 in enumerate(np.arange(12.7, 19.5, .19)): wet.add(tick(2100 if k % 2 else 1700), t0, .045, -.4)
    for i in range(22): u = R.random(); fx.add(bubble(R.uniform(400, 900)), 13 + 6.6 * u, R.uniform(.02, .06), R.uniform(-.3, .3))
    fx.add(clink(1950, .8), 15.0, .05); fx.add(clink(2250, .8), 18.2, .05); fx.add(swish(.45, 300, 3000, .5), 22.78, .07, .2); fx.add(bell(98, .8), 23.1, .035, .3)
    d = .5; t = tt(d); fx.add(np.sin(2 * np.pi * np.cumsum(900 - 500 * t / d) / SR) * np.sin(np.pi * t / d), 25.5, .05)
    for i in range(16): fx.add(bubble(R.uniform(600, 1300)), 27.7 + 2.9 * R.random(), R.uniform(.02, .05), R.uniform(-.2, .2))
    wet.add(drip(1050, .2), 30.6, .30); wet.add(bell(98, 1.4), 30.62, .030); wet.add(drip(760, .2), 32.25, .22)
    fx.add(swish(L(38.7, .4), 250, 1800, .8), 38.7, .16, .2); fx.add(clink(1500, .9), 39.05, .13, .2); fx.add(wood(260, .15), 39.05, .20, .2); [fx.add(clink(1800 + 90 * (i % 3), .15), 39.7 + .11 * i, .035, .2) for i in range(12)]
    d = L(40.75, .65); t = tt(d); fx.add(flt(nz(d), 1200) * np.exp(-t / .3) * np.minimum(1, t / .2), 40.75, .08)


VOICE = dict(T=(182, 1.05, -.10, .46), B=(345, 1.32, .15, .34), J=(236, 1.14, .22, .40), C=(98, .92, .30, .55), I=(318, 1.28, -.05, .36), G=(222, 1.12, .08, .40), L=(165, 1.02, -.28, .44), N=(208, 1.08, 0., .42), K=(430, 1.42, -.35, .34))
def mumble(E):
    """口の動きに合わせた、言葉にならない声。役ごとに高さと響きだけが違う"""
    for w, a, b, m in play.TALK:
        base, k, pan, g = VOICE[w]
        if E.__name__ == "toast" and a < 1:                                 # 落ちながらの悲鳴
            d = L(0, 2.5); t = tt(d); f = 470 * (1 - .22 * t / d) * (1 + .035 * np.sin(2 * np.pi * 7.5 * t)); s = 2 * (np.cumsum(f) / SR % 1) - 1 + nz(d) * .08; y = sum(band(s, q * k * .86, q * k * 1.16) * h for q, h in zip(FM["a"], (1, .7, .3))); vo.add(y * np.minimum(1, t / .02) * np.clip((d - t) / .08, 0, 1), .0, .30, pan); continue
        q = (b - a) / len(m); hot = 1.35 if E.__name__ == "ice" and w == "G" and a > 39 else 1.
        for i, v in enumerate(m):
            if v == "line" or v not in FM: continue
            d = q * 1.25; t = tt(d); f = base * hot * 2 ** ((2.2 * np.sin(i * 1.7 + a) + R.uniform(-1, 1) + 3 * (1 - i / len(m)) - 1) / 12) * (1 + .05 * np.sin(np.pi * t / d)); s = 2 * (np.cumsum(f) / SR % 1) - 1 + nz(d)[:len(t)] * .05; y = sum(band(s, z * k * .88, z * k * 1.14) * h for z, h in zip(FM[v], (1, .55, .22))); vo.add(y * np.minimum(1, t / .012) * np.clip((d - t) / .03, 0, 1), a + i * q, g, pan)


def common(E, O):
    cuts = [c[0] for c in E.CUTS[1:]]; ice = E.__name__ == "ice"
    for t0 in cuts: fx.add(swish(.24, 350, 2600, .7), t0, .030 if ice else .050, lead=.17); fx.add(thump(120, 70, .2), t0, .06 if ice else .10)
    for (t0, s), (size, dt, x) in O["write"].items():
        g = min(1, size / 150)
        if t0 < 0 or s in "321": continue
        for i in range(len(s)): d = min(.07, max(.028, dt * 1.3)); wet.add(scratch(d, R.uniform(1900, 3100)), t0 + i * dt, .042 * (.45 + .55 * g), np.clip(x / 540 - 1 + i * .06, -.6, .6)); size > 118 and fx.add(pop(230 + 14 * i, 1.5, .08), t0 + i * dt, .09 * g)
    for (t0, _), (d, x) in O["arrow"].items(): wet.add(scratch(max(.08, d), 2300), t0, .05, np.clip(x / 540 - 1, -.5, .5))
    for (t0, s), x in O["tag"].items(): fx.add(paper(), t0, .15, np.clip(x / 540 - 1, -.5, .5)); fx.add(pop(420, 1.6), t0, .10)
    seen = set()
    for w, L in E.POSE.items():                                           # ポーズが変わる「ぽ」
        for K in (L.values() if isinstance(L, dict) else [L]):
            n = 0
            for t0, p in K[1:]:
                if (w, t0) in seen or not ("L" in p or "R" in p or p.get("e", 1) > 1.05): continue
                seen.add((w, t0)); big = p.get("e", 1) > 1.2; fl = set(p) == {"L", "R"} and p["L"] and p["L"][0] > 1; v = {"W": "I"}.get(w, w); fx.add(pop(VOICE[v][0] * 1.7 * R.uniform(.92, 1.08), 1.9 if big else 1.45, .10), t0, .025 if fl else .14 if big else .07, VOICE[v][2])
    a = flt(R.normal(0, 1, len(fx.x)), 240) * .008 + band(R.normal(0, 1, len(fx.x)), 400, 1600) * .0011; [fx.add(a, 0, 1.0, p) for p in (-.5, .5)]


MUSIC, FX = dict(toast=music_toast, ice=music_ice), dict(toast=fx_toast, ice=fx_ice)                  # はちみつと缶のぶんは snd2.py で足す
def main():
    nm, plates, out = sys.argv[1:4]; os.makedirs(out, exist_ok=True); E = importlib.import_module(nm); O = events(E, plates); MUSIC[nm](); FX[nm](O); common(E, O); mumble(E); N = int(round(E.OUT * SR)); room = lambda b, d, g: hall(b.x, d, 5200, .012, 5) * g; wide = (2.2, .42) if nm == "ice" else (1.2, .22)
    k = np.ones(len(mu.x))                                               # 声が鳴る間だけ、音楽を少し下げる
    for _, a, b, _m in play.TALK: k[int((a - .03) * SR):int(b * SR)] = .56
    k = np.convolve(k, np.hanning(4801) / np.hanning(4801).sum(), "same")[:, None]; m = (mu.x + room(mu, *wide)) * (.62 if nm == "ice" else .68); rest = (fx.x + room(fx, .7, .16)) * (1.6 if nm == "ice" else 1.) + wet.x * 1.6 + room(wet, 1.0, .55); v = vo.x * 1.35 + room(vo, .5, .10); r = lambda x: 20 * np.log10(np.sqrt((x[:N] ** 2).mean()) + 1e-9); print("音楽 %.1f  効果音 %.1f  声 %.1f dB" % (r(m), r(rest), r(v)))
    for q, x, lv in (("mix", m * k + rest + v, -15.0), ("mix_na", m + rest, -15.0), ("sfx", rest, -20.0)): y = F.master(x, lv, N); wavfile.write(f"{out}/{q}.wav", SR, (y * 32767).astype("<i2")); print(q, round(len(y) / SR, 2), "秒  最大", round(float(np.abs(y).max()), 3))
    print("文字", len(O["write"]), "札", len(O["tag"]), "矢印", len(O["arrow"]))


if __name__ == "__main__": main()
