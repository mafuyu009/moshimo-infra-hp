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


def sea(d):
    t = tt(d); n = rng.normal(0, 1, (2, len(t))); out = []
    for c in range(2):
        s = .5 + .5 * np.sin(2 * np.pi * t / 5.2 + c * .7 - 1.4); s2 = .5 + .5 * np.sin(2 * np.pi * t / 3.4 + c * 1.9)
        out.append(flt(n[c], 520) * (.5 + .5 * s) * 1.6 + flt(n[c], (1400, 5200), "band") * (s ** 3 * .55 + s2 ** 4 * .25))
    return out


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


CH = [[50, 57, 62, 65, 69], [46, 53, 62, 65, 70], [41, 53, 60, 65, 69], [48, 55, 60, 64, 67]]    # Dm B♭ F C
pad, bass, arp, drum, kk, fx, amb = (Bus() for _ in range(7))
name_at = lambda bar: next(k for k, (a, z) in SC.items() if a <= bar < z)
OPEN = dict(hook=420, title=1300, form=1500, history=1800, sides=900, hard=520, now=2600, last=1100)
kicks = []
for bar in range(BARS):
    nm = name_at(bar); c = CH[bar % 4]; a0, z0 = SC[nm]
    last = bar == z0 - 1
    # 和音
    d = BAR + .5
    y = sum(saw(hz(m), d) for m in c[1:]) / 4
    g = dict(hook=.10, title=.17, form=.12, history=.13, sides=.15, hard=.10, now=.18, last=.19)[nm]
    for pn in (-.7, .7):
        pad.add(flt(y * env(d, .25, .5), OPEN[nm]), at(bar), g, pn if nm != "sides" else pn * .4)
    pad.add(np.sin(2 * np.pi * hz(c[0] - 12) * tt(d)) * env(d, .08, .5), at(bar), .16 if nm in ("hook", "title", "hard", "last") else .05)
    # 低音
    if nm in ("form", "history", "sides", "now"):
        for i in range(8):
            if i % 2 == 0 and nm != "now":
                continue
            m = c[0] - 12 if c[0] - 12 >= 33 else c[0]
            dd = BEAT * .46
            bass.add(np.tanh(flt(saw(hz(m), dd, (0, .05)) * env(dd, .004, .06), 420 if nm == "sides" else 750) * 2.2), at(bar, i / 2), .22 if i % 2 else .10)
    # 分散和音
    if nm in ("title", "form", "history", "now", "last"):
        den = dict(title=2, form=4, history=4, now=4, last=2)[nm]
        pat = [0, 2, 3, 4, 2, 3, 1, 4]
        for i in range(4 * den):
            m = c[1:][pat[i % 8] % 4] + 12
            arp.add(bell(m, .7, .6), at(bar, i / den), dict(title=.075, form=.045, history=.05, now=.075, last=.07)[nm] * (1.25 if i % den == 0 else .8), .55 * np.sin(i * 1.7 + bar))
    # 打楽器
    beats = [0, 1, 2, 3] if nm in ("form", "history", "sides", "now") else [0, 2] if nm == "hard" else [0]
    for q in beats:
        if last and q == 3 and nm in ("history", "sides"):
            continue
        v = dict(hook=.75, title=.7, form=.9, history=.95, sides=.7, hard=.7, now=1.0, last=.65)[nm]
        kk.add(kick(v), at(bar, q), .62); kicks.append(at(bar, q))
    if nm in ("form", "history", "now"):
        for i in range(16):
            if nm == "form" and i % 4 != 2:
                continue
            if i % 4 != 0:
                drum.add(hat(.055 if i % 4 == 2 else .022), at(bar, i / 4), .13 if i % 4 == 2 else .055, .25)
    if nm in ("history", "now"):
        for q in (1, 3):
            drum.add(clap(), at(bar, q), .26)
    if nm == "sides":                                             # 左右で交互に鳴る: 二つの立場を同じ音量で
        for q in range(4):
            drum.add(bell(74 if q % 2 == 0 else 69, .5, .8), at(bar, q + .5), .10, -.8 if q % 2 == 0 else .8)
    if nm == "hard":
        for i in range(8):
            drum.add(hat(.012), at(bar, i / 2), .10, -.4 if i % 2 else .4)

# 効果音
for k, (a, z) in SC.items():
    fx.add(boom(), at(a), .55 if k != "sides" else .42)
    if a:
        w = .9; fx.add(whoosh(w), at(a) - w, .28, .0)
fx.add(boom(1.8, 80), at(SC["hook"][0] + 1), .42)
for i in range(3):                                                # 数字
    for q in range(6):
        fx.add(bell(86 + q, .12, .5), at(SC["form"][0] + i, q / 6), .035, .3 - q * .1)
    fx.add(bell(74 + (0, 3, 7)[i], 1.8), at(SC["form"][0] + i), .15)
for q in range(4):                                                # 4本の柱を順に
    fx.add(kick(.8, 240), at(SC["form"][0] + 2, q / 2) + .08, .22, (.5, -.5, -.3, .6)[q])
h0 = SC["history"][0]
for e in T["history"]:
    fx.add(bell(69, 1.2), at(h0, e["beat"]), .12); fx.add(kick(.9, 300), at(h0, e["beat"]), .22)
td = at(h0, 12)                                                   # 解体工事はじまる: 客席の粒が抜ける
fx.add(boom(2.6, 120, 29), td, .60)
fx.add(whoosh(1.2), td - 1.2, .30)
for _ in range(520):
    u = rng.random() ** 1.6 * 2.2
    d = rng.uniform(.01, .05); t = tt(d)
    fx.add(np.sin(2 * np.pi * rng.uniform(900, 5200) * t) * np.exp(-t / (d * .25)), td + u, .035 * np.exp(-u * .9), rng.uniform(-.9, .9))
a, z = SC["hard"]
for q, f, p in ((.6, 210, -.5), (3.4, 164, .5), (6.2, 236, -.2), (8.6, 148, .3)):
    fx.add(creak(1.5, f), at(a, q), .22, p)
r = tt(BAR * 1.0)                                                 # 鑑定の場面へ上がる音
rise = np.sin(2 * np.pi * np.cumsum(180 * 2 ** (r / r[-1] * 2)) / SR) * (r / r[-1]) ** 2.5
fx.add(flt(rise, 2400), at(z) - r[-1], .14)
fx.add(boom(2.4, 110, 31), at(SC["now"][0] + 1), .50); fx.add(bell(81, 2.4), at(SC["now"][0] + 1), .16)
for a, z, g in ((SC["title"][0], SC["history"][0], .16), (SC["last"][0], BARS + 1, .24)):
    d = (z - a) * BAR; s = sea(d); e = env(d, 1.2, 1.4)
    for c, p in ((0, -.8), (1, .8)):
        amb.add(s[c] * e, at(a), g, p)

# キックで他を沈める
duck = np.ones(N + TAIL)
for k in kicks:
    i = int(k * SR); t = tt(.34); m = min(len(t), len(duck) - i)
    duck[i:i + m] = np.minimum(duck[i:i + m], (1 - .62 * np.exp(-t / .10))[:m])
D = duck[:, None]
music = pad.x * D + bass.x * D + arp.x * (.5 + .5 * D) + drum.x + kk.x + .30 * room(arp.x + pad.x * .4, 2.8) * D + .10 * room(drum.x, 1.0, 6000, 2)
sfx = fx.x + amb.x + .22 * room(fx.x, 3.2, 3200, 3)


def master(x):
    x = np.stack([flt(x[:, c], 28, "high") for c in range(2)], 1)[:N]
    f = np.ones(N); n = int(1.0 * SR); f[-n:] = np.linspace(1, 0, n) ** 1.5; m = int(.004 * SR); f[:m] = np.linspace(0, 1, m)
    x = x * f[:, None]
    x = x / np.percentile(np.abs(x), 99.7) * .80
    return np.tanh(x * 1.05) * .86


out = sys.argv[1]; os.makedirs(out, exist_ok=True)
for fn, x in (("score.wav", music + sfx * .85), ("sfx.wav", sfx)):
    y = master(x); wavfile.write(os.path.join(out, fn), SR, (y * 32767).astype(np.int16)); print(fn, len(y) / SR, "peak", np.abs(y).max())
