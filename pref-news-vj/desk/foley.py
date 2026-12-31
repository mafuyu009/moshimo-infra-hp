#!/usr/bin/env python3
"""机の上の模型劇の音。音楽・効果音・話し声の代わりの「もごもご声」を計算で作る（サンプル素材なし）。
  python foley.py PLATES OUT_DIR   → mix.wav（もごもご声あり）/ mix_na.wav（声なし。録音を重ねる用）/ sfx.wav（効果音だけ）
文字・札・線・ポーズの時刻は act.py の場面表から拾うので、絵の時刻を直したらこれをやり直す。
"""
import os, sys
os.environ["EP"] = "nakano"
import numpy as np
from scipy.io import wavfile
import skia
import act
import coffee as cf
from synth import SR, BEAT, BAR, N, TAIL, Bus, flt, hall, hz, tt

R = np.random.default_rng(12); nz = lambda d: R.normal(0, 1, int(d * SR)); T0 = act.T0
band = lambda x, a, b, o=2: flt(x, (a, b), "band", o)
env = lambda t, a, d: np.minimum(1, t / a) * np.exp(-t / d)


def events(plates):
    """場面の関数を空回しして、文字・札・線が出る時刻を集める"""
    P = act.Plates(plates); cv = skia.Surface(8, 8).getCanvas(); E = {"write": {}, "tag": {}, "stroke": {}}; keep = act.write, act.tag, act.stroke, act.arrow; cur = [0, 99]
    def w(cv, s, x, y, size, t, t0, *a, **k): cur[0] - .06 <= t0 < cur[1] and E["write"].setdefault((round(t0, 3), s), (size, k.get("dt", .035), x))
    def g(cv, s, x, y, t, t0, *a, **k): cur[0] - .06 <= t0 < cur[1] and E["tag"].setdefault((round(t0, 3), s), x)
    def l(cv, Q, t, t0, d=.25, *a, **k): cur[0] - .06 <= t0 < cur[1] and E["stroke"].setdefault((round(t0, 3), round(float(np.sum(Q)))), (d, float(np.mean([q[0] for q in Q]))))
    act.write, act.tag, act.stroke, act.arrow = w, g, l, l
    for i, (a, fn) in enumerate(act.CUTS):
        b = act.CUTS[i + 1][0] if i + 1 < len(act.CUTS) else act.DUR; cur[:] = a, b
        for t in np.arange(a + .001, b, .11): k, _, _, _, world, screen = fn(P, t); world(cv, P.shot(act.BASE.get(k, k))); screen(cv)
    act.write, act.tag, act.stroke, act.arrow = keep; return E


# ---------------------------------------------------------------- 楽器
def pluck(m, d=.9, br=.5):
    """指ではじいた弦"""
    f = hz(m); t = tt(d); y = sum(np.sin(2 * np.pi * f * n * (1 + .0002 * n * n) * t + n) * n ** -1.25 * abs(np.sin(n * .62)) * np.exp(-t * (3.2 + 2.6 * n * (1.3 - br))) for n in range(1, 11) if f * n < 9000); return (y + flt(nz(d), 900) * np.exp(-t / .010) * .35) * np.minimum(1, t / .0015)
def marimba(m, d=.8): f = hz(m); t = tt(d); return (np.sin(2 * np.pi * f * t) * np.exp(-t / .20) + .28 * np.sin(2 * np.pi * f * 3.98 * t) * np.exp(-t / .045) + .10 * np.sin(2 * np.pi * f * 9.6 * t) * np.exp(-t / .016) + flt(nz(d), 1500) * np.exp(-t / .005) * .18) * np.minimum(1, t / .001)
def celesta(m, d=1.8): f = hz(m); t = tt(d); return sum(a * np.sin(2 * np.pi * f * r * t) * np.exp(-t / q) for r, a, q in ((1, 1, .60), (2.0, .25, .30), (3.01, .30, .14), (6.2, .06, .05))) * np.minimum(1, t / .002)
def clar(m, d, g=1.0):
    """木管のやわらかい長い音"""
    f = hz(m); t = tt(d); v = 1 + .004 * np.sin(2 * np.pi * 5.2 * t) * np.minimum(1, t / .4); p = 2 * np.pi * np.cumsum(f * v) / SR; return (np.sin(p) + .32 * np.sin(3 * p) + .12 * np.sin(5 * p) + .05 * np.sin(2 * p) + band(nz(d), 900, 3000) * .015) * np.minimum(1, t / .05) * np.clip((d - t) / .10, 0, 1) * g
def shake(d=.07, f=(4200, 9000)): t = tt(d); return band(nz(d), *f) * np.minimum(1, t / .012) * np.exp(-t / .022)
def brush(d=.22): t = tt(d); return band(nz(d), 900, 5200) * np.minimum(1, t / .015) * np.exp(-t / .06)
def thump(f0=95, f1=48, d=.45): t = tt(d); return np.sin(2 * np.pi * np.cumsum(f1 + (f0 - f1) * np.exp(-t / .03)) / SR) * np.exp(-t / .12)
def wood(f, d=.22, k=1.): t = tt(d); return (np.sin(2 * np.pi * f * t) * np.exp(-t / .030) + .6 * np.sin(2 * np.pi * f * 2.71 * t) * np.exp(-t / .014) + .4 * np.sin(2 * np.pi * f * .52 * t) * np.exp(-t / .05) + flt(nz(d), 2600) * np.exp(-t / .006) * .6) * k


mu, fx, vo, wet = Bus(), Bus(), Bus(), Bus()


# ---------------------------------------------------------------- 音楽
def music():
    b = lambda bar, q=0.: (bar * 4 + q) * BEAT; r = np.random.default_rng(3)
    for t0, m in ((.02, 45), (.94, 52), (1.40, 50)): mu.add(pluck(m, 1.2), t0, .30, -.1)
    # 小気味よい前半（2.35秒〜16.7秒）: 低い弦・木琴・刷毛
    CH = {1: (41, [57, 60, 65]), 2: (41, [57, 60, 65]), 3: (46, [58, 62, 65]), 4: (41, [57, 60, 65]), 5: (38, [57, 60, 65]), 6: (43, [58, 62, 67]), 7: (36, [55, 58, 64]), 8: (38, [57, 62, 65])}
    MEL = {1: [(1, 72), (1.5, 69), (2.5, 72), (3, 77)], 2: [(2.5, 76), (3, 74), (3.5, 72)], 3: [(0, 74), (.5, 77), (1.5, 74), (3, 70), (3.5, 72)], 4: [(0, 69), (1, 72), (1.5, 77), (2, 81), (3.5, 79)], 5: [(0, 77), (1.5, 74), (2, 69), (2.5, 74), (3, 77), (3.5, 81)], 6: [(.5, 79), (1, 79), (1.5, 79), (2, 79), (3, 74)], 7: [(0, 72), (.5, 70), (1.5, 67), (2.5, 64), (3, 67)], 8: [(0, 69), (.5, 70), (1, 72), (1.5, 74), (2, 76), (2.5, 77), (3, 79)]}
    for bar, (rt, ch) in CH.items():
        for q, m, g in ((0, rt, 1), (1.5, rt + 7, .6), (2, rt + 12, .7), (3, rt + 7, .75), (3.5, rt + 4 if bar in (2, 4) else rt + 5, .45)):
            t0 = b(bar, q)
            if 2.34 <= t0 < 16.7: mu.add(pluck(m, 1.0, .3), t0 + r.normal(0, .004), .46 * g, -.12)
        for q in (1, 3):
            t0 = b(bar, q)
            if 2.8 < t0 < 16.7: [mu.add(pluck(m, .35, .7), t0 + .008 * i, .10, .35) for i, m in enumerate(ch)]; mu.add(brush(), t0, .055, .2)
        for q in np.arange(0, 4, .5):
            t0 = b(bar, q) + (.02 if q % 1 else 0)
            if 2.8 < t0 < 16.7: mu.add(shake(), t0, .05 if q % 1 else .026, .4)
        for q, m in MEL[bar]:
            t0 = b(bar, q)
            if 2.34 <= t0 < 16.7: mu.add(marimba(m), t0 + r.normal(0, .003), .19, .12)
    # 注がれる間: 半音ずつ上がり、あふれたら細かく震える
    n = 0; t = 16.70
    while t < 18.14: k = (t - 16.7) / 1.45; mu.add(pluck(50 + n % 2 * 7 + int(k * 12), .3, .7), t, .22 + .12 * k, -.3 if n % 2 else .3); mu.add(marimba(62 + int(k * 12) + n % 2 * 6, .3), t, .08 + .08 * k, .2); t += BEAT / 4; n += 1
    for i in range(int((19.42 - 18.15) / (BEAT / 6))): t0 = 18.15 + i * BEAT / 6; m = [74, 75, 80, 81][i % 4] - 12 * (i % 3 == 0); mu.add(marimba(m, .25), t0, .13, .5 * np.sin(i)); i % 3 == 0 and mu.add(pluck(38 + (i // 3) % 2, .3), t0, .36)
    # 止まる。ため息のような2音だけ
    mu.add(clar(65, .62), 20.98, .055); mu.add(clar(60, 1.05), 21.52, .055); mu.add(pluck(41, 1.6), 21.52, .30)
    # 争点: 左の札と右の札に、まったく同じ節を同じ音量で置く
    for t0 in (22.60, 25.10):
        for i, (m, m2) in enumerate(((50, 69), (57, 0), (50, 72), (57, 0), (50, 69))): mu.add(pluck(m, .5, .4), t0 + i * BEAT, .26); m2 and mu.add(celesta(m2, 1.0), t0 + i * BEAT, .040)
    # 言い合い: 低い弦のかけ合い
    A = [(41, [57, 60, 65]), (39, [58, 63, 67]), (38, [57, 62, 65]), (36, [55, 58, 64])]
    for bar in range(4):
        t1 = 28.125 + bar * BAR; rt, ch = A[bar]
        for q, m, g in ((0, rt, 1), (.75, rt + 12, .5), (1.5, rt + 7, .6), (2, rt, .8), (3, rt + 7, .7), (3.5, rt + 6, .4)): mu.add(pluck(m, .8, .3), t1 + q * BEAT, .40 * g, -.1)
        for q in (1, 3): [mu.add(pluck(m, .3, .7), t1 + q * BEAT + .008 * i, .085, .3) for i, m in enumerate(ch)]; mu.add(brush(), t1 + q * BEAT, .045, .2)
        for q in np.arange(.5, 4, 1): mu.add(shake(), t1 + q * BEAT + .02, .04, .4)
        for q, m in ([(0, 65), (.5, 69), (1.5, 72)], [(2, 74), (2.5, 70), (3.5, 67)], [(0, 69), (.5, 74), (1.5, 77)], [(2, 76), (2.5, 72), (3, 70), (3.5, 67)])[bar]: mu.add(marimba(m), t1 + q * BEAT, .14, .12)
    # 期限: 子守歌の速さが落ちていく
    t = 37.45
    for i, m in enumerate((77, 72, 74, 69, 70, 65)): mu.add(celesta(m, 2.2), t, .075 * (1 - .06 * i), .15); t += .33 + .055 * i
    mu.add(pluck(41, 2), 36.05, .30); mu.add(pluck(46, 1.6), 37.45, .24); mu.add(pluck(41, 2), 38.75, .22)
    # 締め: 解決しない和音で終わる
    for t0, rt, ch in ((40.0, 46, [62, 65, 69]), (41.0, 43, [62, 65, 70]), (42.1, 41, [60, 65, 69, 72]), (43.4, 36, [58, 62, 65, 69])):
        mu.add(pluck(rt, 2.4, .2), t0, .40); [mu.add(celesta(m, 2.6), t0 + .045 * i, .060, -.3 + .2 * i) for i, m in enumerate(ch)]; [mu.add(clar(m - 12, 1.5 if t0 < 43 else 1.35, .5), t0 + .02, .018, .3 * (-1) ** i) for i, m in enumerate(ch[:3])]
    mu.add(marimba(77), 42.68, .16); mu.add(marimba(79), 42.92, .16); mu.add(marimba(84, 1.4), 43.4, .17)


# ---------------------------------------------------------------- 効果音
def pop(f=520, k=1.6, d=.09): t = tt(d); return np.sin(2 * np.pi * np.cumsum(f * (1 + (k - 1) * np.minimum(1, t / .035))) / SR) * env(t, .002, .028)
def boing(f, d=.5): t = tt(d); return np.sin(2 * np.pi * np.cumsum(f * (1 + .35 * np.exp(-t / .16) * np.sin(2 * np.pi * 13 * t))) / SR) * env(t, .003, .14)
def scratch(d=.05, f=2600): t = tt(d); return band(nz(d), f * .7, f * 1.5) * np.sin(np.pi * t / d) ** .7
def swish(d=.3, a=400, b=3200, pk=.6): t = tt(d); u = t / d; e = np.where(u < pk, (u / pk) ** 2, ((1 - u) / (1 - pk)) ** 1.5); return (band(nz(d), a, (a * b) ** .5) + band(nz(d), (a * b) ** .5, b) * e) * e
def beep(f, d=.06): t = tt(d); return (np.sin(2 * np.pi * f * t) + .25 * np.sign(np.sin(2 * np.pi * f * t))) * np.minimum(1, t / .002) * np.minimum(1, (d - t) / .008)
def paper(d=.16): t = tt(d); return band(nz(d), 1200, 7000) * (np.exp(-t / .012) + .5 * np.exp(-((t - .06) / .02) ** 2)) + flt(nz(d), 500) * np.exp(-t / .02) * .8
def drip(f=900, d=.16): t = tt(d); return np.sin(2 * np.pi * np.cumsum(f * (1 + 1.1 * (t / .05).clip(0, 1) ** 2)) / SR) * env(t, .002, .030) + band(nz(d), 1500, 5000) * np.exp(-t / .004) * .3
def snore(d_in=.62, d_out=.58):
    a = tt(d_in); u = a / d_in; f = 24 + 5 * np.sin(np.pi * u); fl = np.maximum(0, np.sin(2 * np.pi * np.cumsum(f) / SR)) ** 3; x = (band(nz(d_in), 180, 620) * 1.6 + band(nz(d_in), 700, 1500) * .5) * fl * np.sin(np.pi * u) ** .8
    b = tt(d_out); w = b / d_out; p = 2 * np.pi * np.cumsum(1050 - 330 * w + 18 * np.sin(2 * np.pi * 7 * b)) / SR; y = (np.sin(p) * .10 + band(nz(d_out), 900, 2600) * .16) * np.sin(np.pi * w) ** .7; return x, y


def pour_sound():
    """注ぐ音: カップの中の空気が減るほど、響きの高さが上がる"""
    d = 19.47 - 16.72; t = tt(d); lv = np.array([cf.level(x) for x in np.arange(0, d, .02)]); lv = np.interp(t, np.arange(0, d, .02), lv); y = np.zeros(len(t)); f = 420 / np.sqrt(np.clip(cf.MH * 1.12 - lv, .08, 1)) * .62; e = np.minimum(1, t / .10) * np.minimum(1, (d - t) / .05)
    w = nz(d); y += flt(w, 700) * .5 + band(w, 700, 3600) * .16
    seg = int(.03 * SR); h = np.hanning(2 * seg)
    for i in range(0, len(t) - 2 * seg, seg): q = R.normal(0, 1, 2 * seg); y[i:i + 2 * seg] += band(q, f[i] * .86, f[i] * 1.16) * h * 1.5
    y *= e * (1 + .25 * np.interp(t, np.arange(0, d + .1, .05), R.normal(0, 1, int(d / .05) + 3)[:len(np.arange(0, d + .1, .05))])); fx.add(y, 16.72, .16, .12)
    for _ in range(150): u = R.random() ** .8 * d; fx.add(drip(R.uniform(320, 760) * (1 + .5 * u / d), .09), 16.74 + u, R.uniform(.015, .05), R.uniform(-.3, .4))


def foley(E):
    # いびき・泡・目が覚める
    for t0 in (-.12, 1.23): x, y = snore(); fx.add(x, max(0, t0), .20, -.05); fx.add(y, t0 + .66, .20 if t0 + .66 < 1.8 else .06, .05)
    fx.add(pop(700, 2.4, .05), 2.02, .40); fx.add(boing(330), 2.05, .22); fx.add(swish(.22, 500, 5000, .8), 1.86, .06)
    # 場面の変わり目
    for t0 in (2.35, 7.5, 10.1, 12.0, 13.65, 15.15, 28.0, 35.95): fx.add(swish(.24, 350, 2600, .7), t0 - .17, .055, 0); fx.add(thump(120, 70, .2), t0, .10)
    # ペンの音: 1字ごとに短いこすれ、線は長め
    for (t0, s), (size, dt, x) in E["write"].items():
        g = min(1, size / 150) * (.5 if dt < .012 else 1)
        if dt == 0 or t0 < 0: continue
        for i in range(0, len(s), 2 if dt < .02 else 1): d = min(.07, max(.028, dt * 1.3)); wet.add(scratch(d, R.uniform(1900, 3100)), t0 + i * dt, .045 * (.45 + .55 * g), np.clip(x / 540 - 1 + i * .06, -.6, .6)); size > 120 and fx.add(pop(230 + 12 * i, 1.5, .08), t0 + i * dt, .10 * g, 0)
    for (t0, _), (d, x) in E["stroke"].items(): wet.add(scratch(max(.05, d), 2300) * (1 + .4 * np.sin(2 * np.pi * 31 * tt(max(.05, d)))), t0, .05, np.clip(x / 540 - 1, -.5, .5))
    for (t0, s), x in E["tag"].items():
        if s == "閉館" and t0 == 16.38: fx.add(wood(170, .3), t0, .34); fx.add(thump(110, 46), t0, .42); fx.add(paper(), t0, .20)
        elif t0 > 1: fx.add(paper(), t0, .13, np.clip(x / 540 - 1, -.5, .5))
    # ポーズが変わる「ぽ」。建物は低く、カップは中ほど、電卓は高く
    for keys, f in ((act.SUN, 250), (act.MUG, 380), (act.CALC, 620)):
        for k, L in keys.items():
            for t0, p in L[1:]:
                if "L" in p or "R" in p or p.get("e", 1) > 1.05: big = p.get("e", 1) > 1.2; fx.add(pop(f * R.uniform(.92, 1.08), 1.9 if big else 1.45, .10), t0, .15 if big else .075, {250: 0, 380: -.25, 620: .3}[f]); fx.add(swish(.12, 600, 3500, .5), t0 - .03, .025)
    # 電卓
    for i in range(10): fx.add(beep(1480, .03), 5.6 + i / 15, .026, .35)
    for i in range(4): fx.add(beep(1568, .05), 12.02 + .075 * i, .055, .1); fx.add(wood(900, .05), 12.02 + .075 * i, .07, .1)
    for i, f in enumerate((1175, 1480)): fx.add(beep(f, .05), 29.9 + .07 * i, .045, .3)
    for i in range(2): fx.add(beep(392 - 60 * i, .10), 31.75 + .13 * i, .055, .3)
    # 寸法線が伸びる／積み木
    t = tt(.45); fx.add(np.sin(2 * np.pi * np.cumsum(300 + 620 * (t / .45) ** 1.3) / SR) * np.sin(np.pi * t / .45) ** .5, 7.95, .05); fx.add(pop(980, 1.2), 8.42, .10)
    for k in range(3):
        t0 = T0["stack"] + (k * 7) / 15
        if k: fx.add(swish(.34, 260, 1800, .4), t0, .10, [-.1, -.3, .35][k]); fx.add(pop(300 + 60 * k, 1.8, .12), t0, .12)
        t1 = t0 + 6 / 15; fx.add(wood([210, 262, 330][k], .3), t1, .42 if k else .15); fx.add(thump(120, 60), t1, .34 if k else .1)
    for i, m in enumerate((65, 69, 72, 77)): fx.add(marimba(m, 1.0), 11.72 + .035 * i, .15); 
    fx.add(pop(420, 2.2, .1), 11.72, .22)
    # 塔: 61階を1階ずつ積む音
    ss = lambda u: u * u * (3 - 2 * u); g = np.linspace(0, 1, 400); fl = np.interp(np.arange(61) / 61, ss(g) ** .9, g)                             # stage.py の build_step と同じ積み方
    for k, t0 in enumerate(fl * 1.0): fx.add(wood(420 + 14 * k, .06), T0["build"] + t0, .055 + .0006 * k, .45); k % 4 == 0 and fx.add(thump(90, 60, .15), T0["build"] + t0, .06, .4)
    fx.add(thump(80, 36, .7), T0["build"] + 1.02, .40, .3); fx.add(wood(140, .3), T0["build"] + 1.02, .22, .3)
    for k in range(61): fx.add(wood(1260 - 14 * k, .05), T0["gone"] + .006 * k + .02, .040, .4)
    fx.add(swish(.55, 300, 6000, .75), T0["gone"], .16, .35); fx.add(pop(900, .4, .14), T0["gone"] + .56, .12, .3)
    # 総事業費: 金額が上がるたびに高くなる
    pour_sound()
    for i, (t0, *_x) in enumerate(act.COST): fx.add(celesta(72 + [0, 2, 4, 5, 8][i], .7), t0, .10); fx.add(wood(500 + 90 * i, .08), t0, .13)
    fx.add(thump(100, 34, 1.0), 18.15, .75); fx.add(band(nz(.7), 200, 2600) * env(tt(.7), .01, .16), 18.13, .20); [fx.add(clar(m, .55, .6), 18.15, .055, .4 * (-1) ** i) for i, m in enumerate((49, 55, 56))]
    for i in range(26): t0 = 18.4 + R.random() * 1.5; fx.add(drip(R.uniform(240, 480), .12), t0, R.uniform(.03, .09), R.uniform(-.5, .5))                     # 机に落ちる
    fx.add(band(nz(1.6), 250, 1700) * np.sin(np.pi * tt(1.6) / 1.6) ** .7, 18.5, .045)
    fx.add(thump(70, 30, .9), 19.44, .30)
    for t0, f in ((19.72, 820), (20.16, 700), (20.62, 760)): wet.add(drip(f), t0, .22, R.uniform(-.3, .3))
    # 争点の札・期限の紙
    for t0, p in ((22.60, -.4), (25.10, .4)): fx.add(paper(.2), t0, .14, p)
    q = swish(.55, 700, 7000, .45); fx.add(q * (1 + .5 * np.sign(np.sin(2 * np.pi * 26 * tt(.55)))), T0["flip"], .10, .3); fx.add(paper(.2), T0["flip"] + .52, .22, .3); [wet.add(celesta(100 + 2 * i, .2), T0["flip"] + .03 * i, .010, .3) for i in range(5)]
    # あくびと寝息
    t = tt(.62); u = t / .62; y = sum(2 * ((np.cumsum(155 * (1 + .28 * np.sin(np.pi * u ** .7))) / SR * (1 + c)) % 1) - 1 for c in (0, .003)); y = band(y, 350, 900) + band(y, 900, 1500) * .5 + band(nz(.62), 500, 2500) * .3; fx.add(y * np.sin(np.pi * u) ** .8, 38.45, .075)
    x, y = snore(); fx.add(x, 39.12, .13)
    # 部屋の音と、時計
    a = flt(R.normal(0, 1, N), 240) * .010 + band(R.normal(0, 1, N), 400, 1600) * .0012; [fx.add(a, 0, 1.0, p) for p in (-.5, .5)]
    for t0 in np.arange(39.75, 45, 1.0): wet.add(wood(1900 if int(t0) % 2 else 1650, .05), t0, .030, .5)


FM = dict(a=(780, 1250, 2700), i=(300, 2250, 3000), u=(340, 1150, 2400), e=(500, 1850, 2650), o=(480, 860, 2600))
def mumble():
    """口の動きに合わせた、言葉にならない声。両役とも同じ作り方で、高さと響きだけが違う"""
    for w, a, b, m in act.TALK:
        base, k, pan, g = (138, 1.0, -.22, .50) if w == "M" else (262, 1.17, .22, .42); q = (b - a) / len(m)
        for i, v in enumerate(m):
            if v == "line": continue
            d = q * 1.25; t = tt(d); f = base * 2 ** ((2.2 * np.sin(i * 1.7 + a) + R.uniform(-1, 1) + 3 * (1 - i / len(m)) - 1) / 12) * (1 + .05 * np.sin(np.pi * t / d)); p = np.cumsum(f) / SR; s = 2 * (p % 1) - 1 + nz(d)[:len(t)] * .05; y = sum(band(s, F0 * k * .88, F0 * k * 1.14) * h for F0, h in zip(FM[v], (1, .55, .22)))
            if w == "F": y = y * (1 + .25 * np.sin(2 * np.pi * 71 * t))
            vo.add(y * np.minimum(1, t / .012) * np.clip((d - t) / .03, 0, 1), a + i * q, g, pan)


def master(x, lufs=-15.0, N=N):
    """聞こえる大きさを揃え、飛び出しを丸める"""
    x = np.stack([flt(x[:, c], 32, "high") for c in (0, 1)], 1)[:N]; k = np.stack([flt(flt(x[:, c], 1500, "high", 1) * .6 + x[:, c], 60, "high") for c in (0, 1)], 1); s = int(.4 * SR); p = np.array([(k[i:i + s] ** 2).mean(0).sum() for i in range(0, N - s, s // 4)]); L = -.691 + 10 * np.log10(p + 1e-12); L = L[L > -60]; L = L[L > 10 * np.log10(np.mean(10 ** (L / 10))) - 10]; x = x * 10 ** ((lufs - 10 * np.log10(np.mean(10 ** (L / 10)))) / 20); e = np.abs(x).max(1); w = int(.004 * SR);
    from scipy.ndimage import maximum_filter1d, uniform_filter1d
    c = np.minimum(1, .84 / np.maximum(maximum_filter1d(e, 2 * w + 1), 1e-9)); x = x * uniform_filter1d(c, w)[:, None]; n = int(.35 * SR); x[-n:] *= np.linspace(1, 0, n)[:, None] ** 1.2; return np.clip(x, -.89, .89)


def main():
    plates, out = sys.argv[1:3]; os.makedirs(out, exist_ok=True); E = events(plates); music(); foley(E); mumble(); room = lambda b, d, g: hall(b.x, d, 5200, .012, 5) * g
    k = np.ones(N + TAIL)                                                # 声が鳴る間だけ、音楽を少し下げる
    for _, a, b, _m in act.TALK: k[int((a - .03) * SR):int(b * SR)] = .74
    k = np.convolve(k, np.hanning(4801) / np.hanning(4801).sum(), "same")[:, None]; m = mu.x + room(mu, 1.3, .24); rest = fx.x * 1.12 + room(fx, .7, .16) + wet.x * 1.7 + room(wet, .9, .55); v = vo.x * .80 + room(vo, .5, .10); base = m * .66 + rest
    for nm, x, lv in (("mix", m * .66 * k + rest + v, -15.0), ("mix_na", base, -15.0), ("sfx", rest, -20.0)): y = master(x, lv); wavfile.write(f"{out}/{nm}.wav", SR, (y * 32767).astype("<i2")); print(nm, "最大", round(float(np.abs(y).max()), 3))
    print("文字", len(E["write"]), "札", len(E["tag"]), "線", len(E["stroke"]))


if __name__ == "__main__": main()
