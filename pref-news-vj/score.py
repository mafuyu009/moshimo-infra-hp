#!/usr/bin/env python3
"""仮の音を計算で作る（サンプル素材なし）。場面の時刻は film.py と同じ topic の表から取る。
  python3 score.py OUT_DIR   → score.wav（音楽＋効果音） / sfx.wav（効果音のみ）
"""
import json, os, sys
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt, fftconvolve

HERE = os.path.dirname(os.path.abspath(__file__))
T = json.load(open(os.path.join(HERE, "topic_kagawa.json"), encoding="utf-8"))
SR = 48000
BEAT = 60 / T["bpm"]; BAR = 4 * BEAT
SC, b = {}, 0
for k, n in T["scenes"]:
    SC[k] = (b, b + n); b += n
BARS = b; N = int(round(b * BAR * SR)); TAIL = SR * 2
rng = np.random.default_rng(5)
at = lambda bar, beat=0.0: (bar * 4 + beat) * BEAT
hz = lambda m: 440 * 2 ** ((m - 69) / 12)


def flt(x, f, kind="low", o=2):
    return sosfilt(butter(o, np.array(f) / (SR / 2) if np.ndim(f) else f / (SR / 2), kind, output="sos"), x)


def tt(d):
    return np.arange(int(d * SR)) / SR


class Bus:
    def __init__(self):
        self.x = np.zeros((N + TAIL, 2))

    def add(self, s, t, g=1.0, pan=0.0):
        i = int(round(t * SR))
        if i >= len(self.x):
            return
        if i < 0:
            s = s[-i:]; i = 0
        s = s[: len(self.x) - i]
        a = (pan + 1) * np.pi / 4
        self.x[i:i + len(s), 0] += s * g * np.cos(a) * 1.414
        self.x[i:i + len(s), 1] += s * g * np.sin(a) * 1.414


def saw(f, d, det=(-.08, 0, .07)):
    t = tt(d); y = 0
    for c in det:
        p = (t * f * 2 ** (c / 12) + rng.random()) % 1
        y = y + (2 * p - 1)
    return y / len(det)


def env(d, a, r):
    t = tt(d)
    return np.minimum(1, t / a) * np.clip((d - t) / r, 0, 1)


def kick(v=1.0, top=165):
    t = tt(.42)
    f = 47 + (top - 47) * np.exp(-t / .028)
    y = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / .13)
    y += flt(rng.normal(0, 1, len(t)), 3000, "high") * np.exp(-t / .004) * .18
    return np.tanh(y * 1.7) * v


def hat(d=.035):
    t = tt(.12)
    return flt(rng.normal(0, 1, len(t)), 8200, "high") * np.exp(-t / d)


def clap():
    t = tt(.3)
    e = sum(np.where(t > o, np.exp(-(t - o) / .010), 0) for o in (0, .011, .021)) * .5 + np.where(t > .028, np.exp(-(t - .028) / .075), 0)
    return flt(rng.normal(0, 1, len(t)), (900, 5200), "band") * e


def boom(d=2.2, f0=95, f1=33):
    t = tt(d)
    f = f1 + (f0 - f1) * np.exp(-t / .10)
    y = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / (d * .30))
    n = flt(rng.normal(0, 1, len(t)), 900) * np.exp(-t / .16) * .8
    return np.tanh((y + n) * 1.2)


def bell(m, d=1.6, br=1.0):
    t = tt(d); f = hz(m)
    y = sum(a * np.sin(2 * np.pi * f * r * t) * np.exp(-t / (d * q)) for r, a, q in ((1, 1, .30), (2.0, .45 * br, .18), (3.01, .22 * br, .10), (5.4, .10 * br, .05)))
    return y * np.minimum(1, t / .002)


def whoosh(d, up=True):
    t = tt(d); u = t / d
    x = rng.normal(0, 1, len(t))
    lo, hi = flt(x, (250, 900), "band"), flt(x, (1500, 6000), "band")
    w = u if up else 1 - u
    return (lo * (1 - w) + hi * w * .8) * (u ** 2.4 if up else np.minimum(1, t / .02) * (1 - u) ** 2)


def creak(d, f):
    """金属のきしみ: ゆらぐ周期のパルスで共鳴を鳴らす"""
    n = int(d * SR); t = tt(d)[:n]
    rate = 26 + 30 * np.abs(np.sin(2 * np.pi * t * .8 + rng.random() * 6)) + rng.normal(0, 1, n).cumsum() * .01
    ph = np.cumsum(rate) / SR
    p = (np.diff(np.floor(ph), prepend=0) > 0) * rng.uniform(.4, 1, n)
    y = sum(flt(p, (f * r * .985, f * r * 1.015), "band") * a for r, a in ((1, 1), (1.62, .7), (2.41, .5), (3.7, .3)))
    return y / (np.abs(y).max() + 1e-9) * np.sin(np.pi * np.clip(t / d, 0, 1)) ** .7


def room(x, d=2.6, damp=3800, seed=1):
    r = np.random.default_rng(seed); t = tt(d)
    y = np.zeros_like(x)
    for c in range(2):
        ir = flt(r.normal(0, 1, len(t)), damp) * np.exp(-t / (d * .22)); ir[: int(.012 * SR)] = 0
        y[:, c] = fftconvolve(x[:, c], ir / np.sqrt((ir ** 2).sum()))[: len(x)]
    return y


def blip(f, d=.045):
    t = tt(d); return np.sign(np.sin(2 * np.pi * f * t)) * .4 * np.exp(-t / (d * .4)) + np.sin(2 * np.pi * f * 2 * t) * np.exp(-t / (d * .3))


def crush(d, seed):
    """カットの瞬間の、データが乱れる音"""
    r = np.random.default_rng(seed); n = int(d * SR); h = int(SR / 5200); x = np.repeat(np.round(r.normal(0, 1, n // h + 1) * 3) / 3, h)[:n]
    g = np.repeat(r.random(n // 900 + 1) > .4, 900)[:n]; return flt(x * g, (500, 7000), "band") * np.exp(-tt(d)[:n] / (d * .35))


def ping(m, d=2.6):
    t = tt(d); return (np.sin(2 * np.pi * hz(m) * t) + .35 * np.sin(2 * np.pi * hz(m) * 2.004 * t)) * np.exp(-t / .38) * np.minimum(1, t / .004)


def chatter(bus, t, n, g=.05, lo=1400, hi=3600, step=.032):
    for i in range(n):
        bus.add(blip(rng.choice(np.linspace(lo, hi, 9)), .022), t + i * step, g * (1 - .5 * i / n), rng.uniform(-.5, .5))


ROOT = dict(hook=[26, 26], id=[26, 29], form=[26, 26, 29], log=[26, 26, 34, 34, 33], split=[31, 31, 33], method=[26, 27, 26], court=[26, 34, 33], last=[26, 26, 26])
HARM = dict(hook=[50, 57], id=[50, 57, 62], form=[50, 57, 60], log=[50, 57, 65], split=[50, 55, 62], method=[50, 51, 57], court=[50, 57, 65, 69], last=[50, 57, 64])
pad, bass, tick, drum, kk, fx, amb = (Bus() for _ in range(7))
name_at = lambda bar: next(k for k, (a, z) in SC.items() if a <= bar < z)
kicks = []
for bar in range(BARS):
    nm = name_at(bar); a0, z0 = SC[nm]; rt = ROOT[nm][bar - a0] + 12; last = bar == z0 - 1; d = BAR + .6
    y = sum(saw(hz(m + (rt - 38 if nm in ("log", "court") else 0)), d, (-.06, .05)) for m in HARM[nm]) / len(HARM[nm])          # 低くこもった和音
    cut = dict(hook=300, id=520, form=420, log=620, split=480, method=340, court=1100, last=520)[nm]
    for pn in (-.7, .7): pad.add(flt(y * env(d, .3, .6), cut), at(bar), .15, pn)
    t = tt(d); pad.add(np.sin(2 * np.pi * hz(rt) * t) * env(d, .05, .6), at(bar), .20)
    if nm not in ("hook", "last"):                                       # 16分の脈動
        for i in range(16):
            if nm == "method" and i % 2: continue
            dd = BEAT * .20; ac = (1.0, .45, .7, .5)[i % 4] * (.55 if nm in ("id", "method") else 1)
            bass.add(np.tanh(flt(saw(hz(rt), dd, (0, .04)) * env(dd, .003, .05), 260 + 520 * (.5 + .5 * np.sin((bar * 16 + i) / 32 * np.pi)) * (nm in ("log", "court", "form"))) * 2.4), at(bar, i / 4), .20 * ac)
    beats = [0, 1, 2, 3] if nm in ("form", "log", "split", "court") else [0, 2] if nm in ("id", "method") else [0]
    for q in beats:
        if last and q == 3 and nm in ("log", "split", "form"): continue
        v = dict(hook=.8, id=.7, form=.85, log=.95, split=.75, method=.7, court=1.0, last=.7)[nm]; kk.add(kick(v, 140), at(bar, q), .58); kicks.append(at(bar, q))
    for i in range(8):                                                  # 時計の刻み
        if nm == "last" and i % 2: continue
        tick.add(hat(.008) + .25 * np.pad(blip(3200 if i % 2 == 0 else 2500, .012), (0, len(tt(.12)) - len(tt(.012)))), at(bar, i / 2), .16 if i % 2 == 0 else .10, -.35 if i % 2 else .35)
    if nm in ("log", "court"):
        for i in (2, 6, 10, 14): drum.add(hat(.04), at(bar, i / 4), .11, .2)
        for q in (1, 3): drum.add(flt(clap(), 2600), at(bar, q), .24)
    fx.add(ping(74 if bar % 2 == 0 else 69), at(bar), .10, .3 if bar % 2 else -.3)   # 走査の輪が広がる拍

CUT = [0, 8, 16, 20, 24, 28, 48, 60, 72, 84]
for n, q in enumerate(CUT):
    fx.add(boom(2.0, 85, 32), at(0, q), .55 if q in (0, 28, 72) else .42); fx.add(crush(.22, n), at(0, q), .20)
    if q: fx.add(whoosh(.55), at(0, q) - .55, .20)
    chatter(fx, at(0, q) + .04, 9)
fx.add(boom(1.8, 80), at(1), .40); chatter(fx, at(1) + .02, 7)
for a, z, tx in T["caption"]: chatter(fx, at(0, a) + .05, min(12, len(tx) // 2), .022, 2200, 4200, .045)
r = tt(1.5); a = at(SC["id"][0])                                        # 船を描き上げる走査
fx.add(flt(rng.normal(0, 1, len(r)), (700, 3000), "band") * np.sin(np.pi * r / 1.5) ** 1.5, a, .10, -.2); fx.add(np.sin(2 * np.pi * np.cumsum(300 + 500 * r / 1.5) / SR) * np.sin(np.pi * r / 1.5), a, .035, .2)
for i in range(4): fx.add(blip(1800, .05), a + .8 + i * .18, .07)
for i in range(3):                                                      # 数字が上がる
    for q in range(10): fx.add(blip(900 + 130 * q, .03), at(SC["form"][0] + i) + .03 + q * .045, .05, .3 - q * .06)
for q in range(4): fx.add(blip(1500, .06), at(SC["form"][0] + 2, q / 2) + .08, .10, (-.5, .5, .5, -.5)[q])
h0 = SC["log"][0]
for e in T["log"]: chatter(fx, at(h0, e["beat"]), 8, .07); fx.add(kick(.9, 260), at(h0, e["beat"]), .20); fx.add(ping(81, 1.2), at(h0, e["beat"]), .05)
td = at(h0, 12)                                                         # 解体工事はじまる: 客席が抜ける
fx.add(boom(2.6, 120, 29), td, .62); fx.add(whoosh(1.1), td - 1.1, .26)
for _ in range(420):
    u = rng.random() ** 1.6 * 2.0; d = rng.uniform(.01, .04); t = tt(d)
    fx.add(np.sin(2 * np.pi * rng.uniform(900, 4600) * t) * np.exp(-t / (d * .25)), td + u, .035 * np.exp(-u * .9), rng.uniform(-.9, .9))
a = SC["split"][0]
for q, p, f in ((1.4, -.8, 1200), (3.4, .8, 1200)): fx.add(blip(f, .08), at(a, q), .11, p); fx.add(ping(74, 1.4), at(a, q), .09, p)   # 二つの立場は同じ音・同じ大きさ
a = SC["method"][0]
for q, f, p in ((1.2, 210, -.4), (4.6, 164, .4), (7.6, 236, -.2)): fx.add(creak(1.4, f), at(a, q), .20, p)
a = at(SC["court"][0]); r = tt(1.75 - .7)                                # 体育館から裁判所へ線が伸びる
fx.add(np.sin(2 * np.pi * np.cumsum(420 * 2 ** (r / r[-1])) / SR) * np.sin(np.pi * np.clip(r / r[-1], 0, 1)) ** .6 * (np.sin(2 * np.pi * 14 * r) > -.2), a + .7, .055)
for i in range(2): fx.add(blip(1760, .07), a + 1.75 + i * .12, .12)
fx.add(boom(2.4, 110, 31), at(SC["court"][0] + 1), .50); chatter(fx, at(SC["court"][0] + 1), 12, .07)
n = tt(BARS * BAR); air = flt(rng.normal(0, 1, len(n)), (120, 900), "band") * (.7 + .3 * np.sin(2 * np.pi * n / 7.5)); amb.add(air, 0, .035, -.4); amb.add(np.roll(air, 9000), 0, .035, .4)

# キックで他を沈める
duck = np.ones(N + TAIL)
for k in kicks:
    i = int(k * SR); t = tt(.34); m = min(len(t), len(duck) - i)
    duck[i:i + m] = np.minimum(duck[i:i + m], (1 - .62 * np.exp(-t / .10))[:m])
D = duck[:, None]
music = pad.x * D + bass.x * D + tick.x + drum.x + kk.x + .22 * room(pad.x * .5 + tick.x * .6, 2.4) * D + .10 * room(drum.x, 1.0, 6000, 2)
sfx = fx.x + amb.x + .26 * room(fx.x, 3.0, 3400, 3)


def master(x):
    x = np.stack([flt(x[:, c], 28, "high") for c in range(2)], 1)[:N]
    f = np.ones(N); n = int(1.0 * SR); f[-n:] = np.linspace(1, 0, n) ** 1.5; m = int(.004 * SR); f[:m] = np.linspace(0, 1, m)
    x = x * f[:, None]
    x = x / np.percentile(np.abs(x), 99.7) * .80
    return np.tanh(x * 1.05) * .86


out = sys.argv[1]; os.makedirs(out, exist_ok=True)
for fn, x in (("score.wav", music + sfx * .85), ("sfx.wav", sfx)):
    y = master(x); wavfile.write(os.path.join(out, fn), SR, (y * 32767).astype(np.int16)); print(fn, len(y) / SR, "peak", np.abs(y).max())
