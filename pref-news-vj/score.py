#!/usr/bin/env python3
"""BGMと効果音を計算で作る（サンプル素材なし）。場面と文字の時刻は film.py と同じ topic の表に合わせる。
  python3 score.py OUT_DIR   → bgm.wav / sfx.wav（32bit float、そのまま Ableton に並べられる。混ぜるのは voice.py mix）
  python3 score.py OUT_DIR --stems   → 効果音を 粒 / 図面・文字 / その他 の3本にも分ける
方針: 128BPMの升目は保ち、体感は半分の64BPM。声の場所を空ける（300Hz〜3kHzを薄く）。
"""
import json, os, sys
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, fftconvolve, sosfilt

HERE = os.path.dirname(os.path.abspath(__file__))
T = json.load(open(os.path.join(HERE, "topic_kagawa.json"), encoding="utf-8"))
VO = json.load(open(os.path.join(HERE, "dialogue_kagawa.json"), encoding="utf-8"))["lines"]
EV = json.load(open(os.path.join(HERE, "events_kagawa.json"), encoding="utf-8"))      # 画面の出来事（film.py events が書き出す）
SR = 48000; BEAT = 60 / T["bpm"]; BAR = 4 * BEAT
SC, b = {}, 0
for k, n in T["scenes"]: SC[k] = (b, b + n); b += n
BARS = b; N = int(round(b * BAR * SR)); TAIL = SR * 3
R = np.random.default_rng(11)
at = lambda bar, beat=0.0: (bar * 4 + beat) * BEAT
hz = lambda m: 440 * 2 ** ((m - 69) / 12)
tt = lambda d: np.arange(int(d * SR)) / SR
nz = lambda d: R.normal(0, 1, int(d * SR))


def flt(x, f, kind="low", o=2):
    return sosfilt(butter(o, np.array(f) / (SR / 2) if np.ndim(f) else f / (SR / 2), kind, output="sos"), x)


class Bus:
    def __init__(self): self.x = np.zeros((N + TAIL, 2))
    def add(self, s, t, g=1.0, pan=0.0):
        i = int(round(t * SR))
        if i >= len(self.x): return
        if i < 0: s = s[-i:]; i = 0
        s = s[: len(self.x) - i]; a = (pan + 1) * np.pi / 4
        self.x[i:i + len(s), 0] += s * g * np.cos(a) * 1.414; self.x[i:i + len(s), 1] += s * g * np.sin(a) * 1.414


def hall(x, d, damp, pre=.02, seed=1):
    """高い音ほど早く消える残響"""
    r = np.random.default_rng(seed); t = tt(d); y = np.zeros_like(x)
    for c in range(2):
        w = r.normal(0, 1, len(t)); ir = flt(w, 500) * 1.6 * np.exp(-t / (d * .24)) + flt(w, (500, damp), "band") * np.exp(-t / (d * .15))
        ir *= np.minimum(1, t / .03); ir = np.concatenate([np.zeros(int(pre * SR)), ir]); y[:, c] = fftconvolve(x[:, c], ir / np.sqrt((ir ** 2).sum()))[: len(x)]
    return y


def swell(d, a, r): t = tt(d); return np.sin(np.pi / 2 * np.minimum(1, t / a)) ** 2 * np.sin(np.pi / 2 * np.clip((d - t) / r, 0, 1)) ** 2
def vsaw(f, d, cents=0.0, vib=.0035):
    t = tt(d); m = 1 + vib * np.minimum(1, t / .9) * np.sin(2 * np.pi * R.uniform(4.6, 5.8) * t + R.random() * 6.3) + .0012 * flt(R.normal(0, 1, len(t)), 3) * 60
    return 2 * ((np.cumsum(f * 2 ** (cents / 1200) * m) / SR + R.random()) % 1) - 1


# ---------------------------------------------------------------- 楽器
def strings(bus, notes, t, d, g, cut, a=.9, r=1.2, voices=5):
    for q, m in enumerate(notes):
        for v in range(voices):
            y = vsaw(hz(m), d, R.uniform(-11, 11)); y = flt(y, cut * (1.0 if m > 50 else .8)) + flt(nz(d), (1800, 4200), "band") * .018
            bus.add(y * swell(d, a * R.uniform(.8, 1.2), r), t + R.uniform(0, .04), g / voices / len(notes) ** .5, np.clip(-.75 + 1.5 * (v + .5) / voices + R.uniform(-.1, .1), -1, 1))


def choir(bus, notes, t, d, g):
    for m in notes:
        for v in range(4):
            s = vsaw(hz(m), d, R.uniform(-14, 14), .006) + nz(d) * .10; u = np.linspace(0, 1, len(s)); y = 0
            for (f0, f1), a in (((330, 520), 1), ((640, 880), .6), ((2350, 2500), .16)):
                y = y + (flt(s, (f0 * .86, f0 * 1.16), "band") * (1 - u) + flt(s, (f1 * .86, f1 * 1.16), "band") * u) * a
            bus.add(y * swell(d, 1.0, 1.4), t + R.uniform(0, .06), g / len(notes) ** .5, R.uniform(-.8, .8))


def piano(bus, m, t, g, d=4.0):
    f = hz(m); x = tt(d); y = 0
    for n in range(1, 12):
        fn = f * n * np.sqrt(1 + .0005 * n * n)
        if fn > 7000: break
        for de in (-.35, .35): y = y + np.sin(2 * np.pi * (fn + de * n ** .5) * x + R.random() * 6.3) * n ** -1.9 * (.7 * np.exp(-x * (1.1 + .55 * n)) + .3 * np.exp(-x * (.32 + .22 * n)))
    y *= np.minimum(1, x / .006); y += flt(nz(d), 420) * np.exp(-x / .025) * .30 + flt(nz(d), (1500, 3500), "band") * np.exp(-x / .008) * .03
    bus.add(y, t, g, np.clip((m - 66) / 30, -.5, .5))


def drum(top=92, low=46, d=1.5, skin=.5):
    t = tt(d); f = low + (top - low) * np.exp(-t / .045)
    y = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / .30) + np.sin(2 * np.pi * np.cumsum(f * 1.59) / SR) * np.exp(-t / .10) * .35
    return np.tanh((y + flt(nz(d), 700) * np.exp(-t / .05) * skin * 1.6) * 1.3)


def braam(d=3.4, root=26):
    """低い金管の一撃。明るさが開いて、ゆっくり閉じる"""
    s = sum(vsaw(hz(m), d, c, .001) * g for m, g in ((root, 1), (root + 12, .9), (root + 19, .45), (root + 24, .3)) for c in (-9, 0, 8)) / 5
    t = tt(d); u = np.clip(t / .16, 0, 1) * np.exp(-np.clip(t - .16, 0, None) / 1.0); lo, mi, hi = flt(s, 170), flt(s, 520), flt(s, 1500)
    return np.tanh((lo * 1.2 + mi * u * 1.1 + hi * u ** 2 * .5) * 1.5) * np.minimum(1, t / .05) * np.clip((d - t) / 1.6, 0, 1) ** 1.5


def spic(m, g=1.0):
    d = .20; t = tt(d); y = flt(vsaw(hz(m), d, R.uniform(-6, 6), 0) + .5 * vsaw(hz(m), d, R.uniform(-9, 9), 0), 620 + 500 * g) + flt(nz(d), (900, 2600), "band") * .06
    return y * np.minimum(1, t / .008) * np.exp(-t / .055) * g


# ---------------------------------------------------------------- BGM
st, ch, pn, lo, pc, os_ = (Bus() for _ in range(6))
#        小節: (低音, 弦の和音, 弦の強さ, こもり具合)
CH = [(26, [50, 57], .32, 420), (26, [50, 57, 62], .42, 520),
      (34, [46, 53, 62], .60, 760), (29, [45, 53, 60], .60, 800),
      (31, [46, 50, 58], .58, 700), (34, [46, 53, 62], .62, 800), (33, [45, 50, 57, 64], .64, 860),
      (26, [50, 57, 65], .62, 780), (34, [46, 53, 62, 65], .68, 900), (31, [46, 55, 62], .74, 1000), (26, [38, 45], .0, 400), (26, [50, 57], .34, 460),
      (26, [50, 57, 62], .40, 560), (26, [51, 55, 63], .44, 600), (26, [50, 57, 62], .42, 560),
      (31, [43, 50, 58], .46, 520), (27, [43, 51, 58], .50, 560), (33, [45, 50, 57, 62], .56, 640),
      (26, [50, 57, 65], .72, 980), (34, [50, 58, 65, 69], .86, 1300), (36, [48, 55, 64, 67], .70, 1000),
      (31, [46, 53, 57], .32, 560), (26, [50, 57, 64], .24, 500), (26, [50, 57], .14, 400)]
for bar, (rt, notes, g, cut) in enumerate(CH):
    d = BAR + 1.3
    if g: strings(st, notes, at(bar) - .12, d, g, cut)
    x = tt(d); dep = 1.0 if bar not in (10, 23) else .55
    lo.add((np.sin(2 * np.pi * hz(rt) * x) + .4 * np.sin(2 * np.pi * hz(rt) * 1.003 * x) + .25 * np.sin(4 * np.pi * hz(rt) * x)) * swell(d, .5, 1.1), at(bar) - .05, .26 * dep)
    lo.add(flt(vsaw(hz(rt + 12), d, 5, .002), 240) * swell(d, .7, 1.1), at(bar), .10 * dep, -.25); lo.add(flt(vsaw(hz(rt + 12), d, -6, .002), 240) * swell(d, .7, 1.1), at(bar), .10 * dep, .25)
for t0, d, notes, g in ((at(9), BAR * 1.1, [62, 69], .40), (at(10, 1), BAR * 1.5, [57, 62, 65], .55), (at(18), BAR * 1.2, [57, 65, 69], .60), (at(19), BAR * 1.9, [58, 65, 70, 74], .78), (at(21, 2), BAR * 2.2, [57, 64], .34)): choir(ch, notes, t0, d + 1, g)
# ピアノの主題（レ・ミ・ラ を軸に、最後は解決しない音で止める）
for bar, q, m, g in ((2, 0, 74, .30), (2, 1.5, 76, .24), (2, 3, 69, .26), (3, 2, 65, .22), (4, 2, 70, .18), (5, 2, 74, .20), (6, 2, 76, .20),
                     (11, 0, 74, .24), (11, 1.5, 76, .20), (11, 3, 69, .22), (12, 2, 69, .16), (13, 2, 70, .16), (14, 2, 69, .16), (15, 0, 50, .24), (16, 2, 55, .18), (17, 0, 57, .20),
                     (21, 0, 74, .24), (21, 1.5, 76, .20), (21, 3, 69, .20), (22, 1, 65, .15), (22, 3.4, 76, .24), (22, 3.4, 50, .18)): piano(pn, m, at(bar, q), g)
# 刻み: 弱い8分から、経緯で16分へ。解体の一撃で全部止まる
for bar in list(range(4, 10)) + [15, 16, 17, 18, 19, 20]:
    rt = CH[bar][0] + 24; full = bar in (8, 9, 19); lv = {4: .30, 5: .36, 6: .42, 7: .50, 8: .60, 9: .74, 15: .22, 16: .26, 17: .32, 18: .50, 19: .62, 20: .48}[bar]
    for i in range(16 if full or bar == 7 else 8):
        q = i / 4 if full or bar == 7 else i / 2; ac = 1.0 if q % 2 == 0 else .72 if q % 1 == 0 else .46
        os_.add(spic(rt + (12 if i % 8 == 6 else 7 if i % 8 == 3 else 0), ac), at(bar, q) + R.normal(0, .003), lv * .50, -.35 if i % 2 else .35)
# 太鼓は半分の速さで
for bar, q, g in [(0, 0, .75), (2, 0, .55), (4, 0, .50), (5, 0, .5), (6, 0, .5), (6, 3, .3), (7, 0, .62), (7, 2.5, .34), (8, 0, .66), (8, 2.5, .38), (9, 0, .72), (9, 2, .5), (9, 3, .45), (9, 3.5, .55),
                  (12, 0, .45), (15, 0, .42), (18, 0, .62), (18, 2.5, .36), (19, 0, .85), (19, 2.5, .42), (20, 0, .6), (20, 2.5, .36), (21, 0, .5)]:
    pc.add(drum(), at(bar, q), g * .62, R.uniform(-.2, .2)); pc.add(drum(140, 78, .7, .8), at(bar, q) + .012, g * .16, R.uniform(-.6, .6))
for bar in (12, 13, 14):                                                # 争点: 心拍だけ
    for q in (0, .55, 2, 2.55): pc.add(flt(drum(70, 42, .6, .1), 160), at(bar, q), .34 if q % 1 == 0 else .22)
for t0, g, root in ((at(2) - .02, .30, 26), (at(10), .62, 26), (at(19), .50, 22)): pc.add(braam(3.6, root), t0, g, -.15); pc.add(np.roll(braam(3.6, root), 400), t0, g, .15)
t = tt(BAR * .9); pc.add(flt(nz(BAR * .9), (300, 2400), "band") * (t / t[-1]) ** 3 * .5, at(10) - BAR * .9, .20)   # 一撃へ吸い込む
gate = np.ones(N + TAIL); i0, i1 = int((at(10) - .09) * SR), int(at(10) * SR); gate[i0:i1] = .12                     # 一撃の直前を空ける
bgm = st.x * 1.35 + ch.x * .75 + pn.x * 1.5 + lo.x * .50 + pc.x * .85 + os_.x * 1.35      # 低音に寄せすぎない（スマホで痩せないように）
bgm = (bgm + .55 * hall(st.x * .7 + ch.x * .9 + pn.x * 1.3 + os_.x * .35, 5.2, 4200, .03, 3) + .22 * hall(pc.x, 3.6, 2400, .02, 4)) * gate[:, None]

# ---------------------------------------------------------------- 効果音
fx, far, amb = Bus(), Bus(), Bus()                                       # fx=手前の計器, far=遠くの空間音
def tick(f, d=.018): t = tt(d); return (np.sin(2 * np.pi * f * t) + .5 * R.normal(0, 1, len(t))) * np.exp(-t / (d * .22))
def tone(f, d, a=.004, h=.18): t = tt(d); return (np.sin(2 * np.pi * f * t) + h * np.sin(4 * np.pi * f * t)) * np.minimum(1, t / a) * np.minimum(1, (d - t) / .012)
def latch(t0, g=.3, pan=0):                                              # 機械の留め具
    for dt, f, a in ((0, 240, 1), (.035, 410, .7), (.052, 1900, .35)): x = tt(.09); fx.add((np.sin(2 * np.pi * f * x) + flt(nz(.09), (f * 1.5, f * 6), "band") * .9) * np.exp(-x / .014), t0 + dt, g * a, pan)
def lock(t0, g=.09, pan=0):
    for dt, f in ((0, 1174.7), (.075, 1760)): fx.add(tone(f, .055), t0 + dt, g, pan)
def servo(t0, d, f0, f1, g=.05, pan=0):
    t = tt(d); u = t / d; f = f0 + (f1 - f0) * (3 * u ** 2 - 2 * u ** 3); p = np.cumsum(f) / SR
    fx.add((flt(2 * (p % 1) - 1, 1800) * .5 + np.sin(2 * np.pi * p * 2)) * np.sin(np.pi * u) ** .5 * (1 + .2 * np.sin(2 * np.pi * 37 * t)), t0, g, pan)
def rush(t0, d, g, peak=.6, lo_=160, hi_=2600):                          # カメラが空を切る
    t = tt(d); u = t / d; e = np.where(u < peak, (u / peak) ** 2.2, ((1 - u) / (1 - peak)) ** 1.6); w = nz(d); k = np.exp(-((u - peak) / .22) ** 2)
    y = flt(w, (lo_, 700), "band") * 1.2 * (1 - .5 * k) + flt(w, (700, hi_), "band") * k * .7
    for c in (-1, 1): far.add(y * e * (1 + c * .55 * np.tanh((u - peak) * 6)), t0, g, c * .8)
def subdrop(t0, g, d=1.8, f0=74, f1=27): t = tt(d); y = np.sin(2 * np.pi * np.cumsum(f1 + (f0 - f1) * np.exp(-t / .5)) / SR) * np.exp(-t / .7) * np.minimum(1, t / .006); fx.add(np.tanh(y * 2.2) * .5, t0, g)   # 歪ませて倍音を足す
def tear(t0, d, g, s):                                                   # 映像の乱れ
    r = np.random.default_rng(s); n = int(d * SR); h = int(SR / r.choice([3100, 4700, 6200])); x = np.repeat(np.round(r.normal(0, 1, n // h + 2) * 2.5) / 2.5, h)[:n]; q = np.repeat(r.random(n // 700 + 2) > .45, 700)[:n]
    y = flt(x * q, (380, 5200), "band") * np.exp(-tt(d)[:n] / (d * .4)); fx.add(y, t0, g, -.5); fx.add(np.roll(y, 230), t0, g, .5)
def sonar(t0, g, m=74, pan=0): t = tt(1.6); far.add((np.sin(2 * np.pi * hz(m) * t) + .25 * np.sin(2 * np.pi * hz(m) * 2.003 * t)) * np.exp(-t / .22) * np.minimum(1, t / .006), t0, g, pan)
def cable(t0, f, g, pan=0, d=2.4):                                       # 張った鋼材をはじく音
    t = tt(d); y = sum(np.sin(2 * np.pi * f * n * np.sqrt(1 + .004 * n * n) * (1 + .02 * np.exp(-t / .05)) * t + n) * n ** -1.1 * np.exp(-t * (1.0 + .9 * n)) for n in range(1, 11)); far.add(y * np.minimum(1, t / .002), t0, g, pan)
def groan(t0, d, f, g, pan=0):                                           # 構造体のきしみ
    n = int(d * SR); t = tt(d)[:n]; rate = 20 + 26 * np.abs(np.sin(2 * np.pi * t * .6 + R.random() * 6)) + R.normal(0, 1, n).cumsum() * .008; p = (np.diff(np.floor(np.cumsum(rate) / SR), prepend=0) > 0) * R.uniform(.4, 1, n)
    y = sum(flt(p, (f * r * .982, f * r * 1.018), "band") * a for r, a in ((1, 1), (1.62, .7), (2.41, .45), (3.7, .2))); far.add(y / (np.abs(y).max() + 1e-9) * np.sin(np.pi * t / d) ** .8, t0, g, pan)
def horn(t0, d, g, f=87.3):                                              # 遠い汽笛
    t = tt(d); y = flt(sum(np.sin(2 * np.pi * f * n * (1 - .03 * np.exp(-t / .12)) * t + n) / n ** 1.15 for n in range(1, 9)), 520) * swell(d, .30, .7); far.add(y, t0, g, -.35); far.add(y, t0 + .021, g, .35)
def stamp(t0, g): subdrop(t0, g, 1.4, 95, 31); latch(t0, g * .7); x = tt(.5); fx.add(flt(nz(.5), 1300) * np.exp(-x / .06), t0, g * .5)

def shutter(t0, d, g=.30):
    """航空写真: 幕が落ち、フィルムが送られる"""
    for dt, lo_, hi_, a in ((0, 700, 3200, 1), (.018, 1800, 6200, .6), (.085, 500, 2400, .75)): x = tt(.07); fx.add(flt(nz(.07), (lo_, hi_), "band") * np.exp(-x / .009), t0 + dt, g * a, .08)
    x = tt(.16); fx.add(np.sin(2 * np.pi * (62 + 60 * np.exp(-x / .01)) * x) * np.exp(-x / .04), t0, g * .9)
    for q in range(int(max(0, d - .14) / .021)): fx.add(flt(tick(2050 + 160 * (q % 3), .010), 4200), t0 + .13 + q * .021, g * .14, .3 - .02 * q)
# 高い音はすべて曲の調（ニ短調の5音）に合わせ、数が増えても濁らないようにする
PENTA = np.array([hz(12 * o + n) for o in range(6, 10) for n in (2, 5, 7, 9, 12)])
def glass(f, d):                                                         # 高い倍音ほど早く消える
    t = tt(d); k = t / (d * .26); return (np.sin(2 * np.pi * f * t) * np.exp(-k) + .40 * np.sin(2 * np.pi * f * 2.76 * t) * np.exp(-k * 2.6) + (.12 * np.sin(2 * np.pi * f * 5.4 * t) * np.exp(-k * 6) if f < 1500 else 0)) * np.minimum(1, t / .0008)
def grit(d, f): t = tt(d); return (np.sin(2 * np.pi * f * t) * .5 + R.normal(0, 1, len(t)) * .7) * np.sin(np.pi * np.minimum(1, t / d)) ** 2
def pipe(f, d=.22): t = tt(d); return sum(np.sin(2 * np.pi * f * r * t) * a * np.exp(-t / (d * q)) for r, a, q in ((1, 1, .30), (2.32, .6, .20), (4.25, .35, .12), (6.63, .2, .07))) * np.minimum(1, t / .0006)
def spread(n, w):                                                        # 量の曲線 w に従って n 個の位置（0..1）を選ぶ
    w = np.maximum(np.asarray(w, float), 0); return np.interp((np.arange(n) + R.random(n)) / n, np.r_[0, np.cumsum(w) / max(w.sum(), 1e-9)], np.linspace(0, 1, len(w) + 1)) if w.sum() > 0 else np.zeros(0)


def air(v, fps, bright, pan, wide, t0, g, bus):
    """粒の群れが動かす空気。速いほど明るく大きい"""
    n = int(len(v) / fps * SR); x = np.arange(n) / SR * fps; e, b, p, w = (np.interp(x, np.arange(len(v)), q) for q in (v, bright, pan, wide)); e = flt(e, 18)
    for side in (-1, 1):
        y = sum(flt(R.normal(0, 1, n), (c * .72, c * 1.4), "band") * np.exp(-((b * 4 - k) / .9) ** 2) * (1.0, 1.0, .9, .75, .5)[k] for k, c in enumerate((190, 430, 980, 2200, 4800)))
        bus.add(y * e * np.clip(1 + side * p * 1.2, .2, 2) * (.55 + .45 * np.minimum(1, w * 2)), t0, g, side * .85)


def swarm(e, w, g, n, tonal, n_land, top, rel=1.0, low=0):
    """粒の音。粒の数=実際の速さ、音の高さ=浮いた高さ、着地した分だけ小さな金属音"""
    q = {k: np.array(v) for k, v in e[w].items()}; fps = e["fps"]; v = np.convolve(q["speed"], np.ones(3) / 3, "same"); v = np.minimum(v / np.percentile(v, 97), 1) ** .8; lift = q["lift"] / max(q["lift"].max(), 1e-6); d = len(v) / fps; at_ = lambda c, u: np.interp(u * (len(v) - 1), np.arange(len(v)), c)
    air(v, fps, .18 + .62 * v * (.5 + .5 * lift), q["pan"], q["wide"], e["t"], g * .55, far)
    for u in spread(n, v):
        k = float(at_(v, u)); h = float(at_(lift, u)); pn = np.clip(at_(q["pan"], u) + at_(q["wide"], u) * 1.7 * R.normal(0, .6), -.95, .95); bus = far if R.random() < .45 else fx; a = g * R.uniform(.25, 1) * (.25 + .75 * k)
        if R.random() < tonal: bus.add(glass(PENTA[int(np.clip(h * top + R.normal(2, 2.6), 0, len(PENTA) - 1))], R.uniform(.05, .16) * rel), e["t"] + u * d, a * .62, pn)
        else: bus.add(grit(R.uniform(.004, .016), 900 + 5200 * h * R.random() + 900 * R.random()), e["t"] + u * d, a, pn)
    for u in spread(low, v):                                             # 小石のような低い粒。スマホでも聞こえる厚み
        k = float(at_(v, u)); x = tt(R.uniform(.03, .08)); f = R.uniform(210, 620) * (1 + .5 * float(at_(lift, u))); fx.add((np.sin(2 * np.pi * f * x) + flt(R.normal(0, 1, len(x)), (f, f * 2.4), "band") * .8) * np.exp(-x / .014) * np.minimum(1, x / .001), e["t"] + u * d, g * 1.25 * R.uniform(.3, 1) * (.3 + .7 * k), np.clip(at_(q["pan"], u) + R.normal(0, .5), -.9, .9))
    for u in spread(n_land, q["land"]): fx.add(pipe(PENTA[R.integers(8, 17)] * 1.5, R.uniform(.03, .07)), e["t"] + u * d, g * .85 * R.uniform(.3, 1), np.clip(at_(q["pan"], u) + R.normal(0, .5), -.9, .9))


def suck(t1, d, g, lo_=300, hi_=3800):                                   # 粒が吸い戻される（t1 で止まる）
    t = tt(d); u = t / d; far.add(flt(nz(d), (lo_, hi_), "band") * u ** 3.2, t1 - d, g, -.5); far.add(flt(nz(d), (lo_, hi_), "band") * u ** 3.2, t1 - d, g, .5)


def decode(e):
    """英数字の解読: 画面と同じ1/30秒ごとに音の高さが変わり、決まった文字の分だけ静かになる"""
    n, c = e["n"], e["cps"]; d = (n + 5) / c; m = int(np.ceil(d * 30)); g = .030 * (e["px"] / 45) ** .7; y = np.zeros(int((m / 30 + .01) * SR)); ph = 0.0
    for j in range(m):
        k = 1 - np.clip(j / 30 * c - 5, 0, n) / n; i0, i1 = int(j / 30 * SR), int((j + 1) / 30 * SR); f = PENTA[R.integers(3, 15)] * (1 if R.random() < .7 else 1.5); p = ph + 2 * np.pi * f * np.arange(i1 - i0) / SR; ph = p[-1]; y[i0:i1] = np.tanh(np.sin(p) * 3) * (.35 + .65 * k) * (R.random() < .30 + .70 * k)
    fx.add(flt(flt(y, (900, 5200), "band"), 60, "high"), e["t"], g, e["pan"])
    for i in range(n): fx.add(flt(tick(2100 + 90 * i, .010), 5600), e["t"] + (i + 5) / c, g * 1.1, e["pan"])
    if e["px"] >= 50: lock(e["t"] + d, g * 1.1, e["pan"])


def typed(e):
    """日本語: 1字ずつ、四角いカーソルが進む"""
    g = .034 * (e["px"] / 45) ** 1.15 * (1 if e["cps"] < 75 else .7)
    for i in range(e["n"]): x = tt(.016); fx.add((flt(R.normal(0, 1, len(x)), (1300, 4200), "band") + .6 * np.sin(2 * np.pi * (1150 + 40 * (i % 5)) * x)) * np.exp(-x / .0032), e["t"] + (i + .5) / e["cps"], g * R.uniform(.6, 1), np.clip(e["pan"] + .25 * (i / max(1, e["n"]) - .5), -.9, .9))


def plate(e):                                                            # 白い板が走る
    g = .10 * (e["px"] / 90) ** .6; t = tt(.22); y = sum(flt(nz(.22), (c * .7, c * 1.4), "band") * np.exp(-((t / .22 * 3 - k) / .8) ** 2) for k, c in enumerate((700, 1500, 3000, 5200))); fx.add(y * np.minimum(1, t / .01) * (1 - t / .22) ** .7, e["t"], g, e["pan"]); latch(e["t"] + .17, g * 1.3, e["pan"] + .3)


def swipe(t0, d, g):                                                     # 帯が左から右へ走る
    t = tt(d); u = t / d
    for k, c in enumerate((420, 900, 1900, 3800)): y = flt(nz(d), (c * .7, c * 1.4), "band") * np.exp(-((u * 3 - k) / .9) ** 2) * (1 - u) ** .5; fx.add(y, t0, g, -.6 + .4 * k)
def reel(t0, d, g):                                                      # 日付の桁が回って止まる
    for i in range(14): u = 1 - (1 - i / 14) ** .55; x = tt(.02); fx.add((np.sin(2 * np.pi * (620 + 45 * (i % 4)) * x) + R.normal(0, .5, len(x))) * np.exp(-x / .004), t0 + d * u, g * (.5 + .5 * i / 14), .57)
    fx.add(pipe(880, .12), t0 + d, g * .9, .57)


def dim(e):                                                              # 寸法線が中央から両端へ伸びて止まる
    d = .62; t = tt(d); u = 1 - 2.0 ** (-10 * t / .8); f = 260 + 620 * e["len"] * u + 180 * u; y = flt(2 * ((np.cumsum(f) / SR) % 1) - 1, 2600) * np.exp(-t / .16) * np.minimum(1, t / .004)
    for s_ in (-1, 1): fx.add(y, e["t"], .045, np.clip(e["pan"] + s_ * .6, -.9, .9)); fx.add(pipe(1480, .10), e["t"] + .30, .050, np.clip(e["pan"] + s_ * .7 * e["len"], -.95, .95))


def assemble(e):                                                         # カット直後、散らばった線が揃う
    for u in R.random(90) ** 1.6: fx.add(grit(R.uniform(.003, .010), R.uniform(1500, 6500)), e["t"] + .03 + u * e["len"], .055 * R.uniform(.3, 1), R.uniform(-.95, .95))
    for u in R.random(16) ** 1.4: x = tt(.05); f = R.uniform(240, 560); fx.add(np.sin(2 * np.pi * f * x) * np.exp(-x / .012), e["t"] + .03 + u * e["len"], .085 * R.uniform(.4, 1), R.uniform(-.8, .8))
    for i in range(7): fx.add(glass(PENTA[4 + i], .06), e["t"] + .04 + i * .034, .030, -.6 + .2 * i)
    latch(e["t"] + e["len"] + .03, .13)


def ring(e, n):                                                          # 走査の輪が街へ広がる
    sonar(e["t"], .075 * e["a"], 74 if n % 2 == 0 else 69, .4 if n % 2 == 0 else -.4); t = tt(1.3); k = np.exp(-t / .42) * np.minimum(1, t / .05)
    for s_ in (-1, 1): far.add((flt(nz(1.3), (260, 900), "band") * k + flt(nz(1.3), (900, 3000), "band") * k * np.exp(-t / .3) * .5), e["t"] + (0 if s_ < 0 else .013), .075 * e["a"], s_ * .8)


def trace(e):                                                            # 船が端から描き上がる: 線の多い所ほど細かく鳴る
    w = np.array(e["d"]); t = tt(e["len"]); u = t / e["len"]; a = np.interp(u, np.linspace(0, 1, len(w)), w); f = 420 + 500 * u; y = flt(2 * ((np.cumsum(f) / SR) % 1) - 1, (500, 3200), "band") * (.25 + .75 * a) * (.55 + .45 * np.sign(np.sin(2 * np.pi * 31 * t)))
    fx.add(y, e["t"], .050, -.15)
    for v in spread(150, w + .08): fx.add(grit(R.uniform(.004, .012), 1800 + 3600 * v), e["t"] + v * e["len"], .060 * R.uniform(.3, 1), -.6 + 1.2 * v)
    for v in spread(14, w + .05): fx.add(glass(PENTA[int(2 + 12 * v)], .12), e["t"] + v * e["len"], .040, -.6 + 1.2 * v)


def rise(e):                                                             # 仮の支えが下から組み上がる
    for v in spread(34, np.array(e["d"]) + .10): (far if R.random() < .4 else fx).add(pipe(R.choice([523, 587, 698, 784]) * (1 + .5 * v), R.uniform(.10, .26)), e["t"] + v * e["len"], .070 * R.uniform(.35, 1), R.uniform(-.1, .85))


def pulse(e):                                                            # 鋼棒の張力が、中央から両端へ流れる
    d = e["len"] * .62; t = tt(d); u = t / d; y = (flt(2 * ((73.42 * t) % 1) - 1, (120, 900), "band") + .5 * np.sin(2 * np.pi * 146.83 * t)) * np.sin(np.pi * u ** .5) ** 2 * (1 + .5 * np.sin(2 * np.pi * 24 * t))
    for s_ in (-1, 1): p = s_ * u * .95; i = int(e["t"] * SR); n = min(len(y), len(far.x) - i); an = (p[:n] + 1) * np.pi / 4; far.x[i:i + n, 0] += y[:n] * np.cos(an) * .085; far.x[i:i + n, 1] += y[:n] * np.sin(an) * .085


CUT = [0, 8, 10, 16, 20, 24, 28, 48, 60, 72, 84]
for n, q in enumerate(CUT):
    t0 = at(0, q); tear(t0 - .03, .20, .10, n); subdrop(t0, .40 if q in (0, 28, 72, 84) else .26)
    if q and q != 10: rush(t0 - .50, .85, .17)
# 写真と粒（時刻は topic の look）
for p in T["look"]["photos"]:
    for n, q in enumerate(p["steps"]):
        if n == 0 or p["beat"]: shutter(at(0, p["beat"] + q["at"]), (p["steps"][n + 1]["at"] if n + 1 < len(p["steps"]) else p["len"]) * BEAT - q["at"] * BEAT, .30 if n == 0 else .24)
# 粒: 動きの実測値から
mark = [(fx.x.copy(), far.x.copy())]
for e in [q for q in EV if q["k"] == "grains"]:
    t0, k = e["t"], e["kind"]
    if k == "form":                                                      # 写真が砕け、舞い上がり、線の上に降りて固まる
        x = tt(.16); fx.add(flt(nz(.16), 2600, "high") * np.exp(-x / .030), t0, .17)
        for u in R.random(46) ** 2: fx.add(glass(PENTA[R.integers(6, 19)], R.uniform(.03, .10)), t0 + u * .22, .055 * R.uniform(.3, 1), R.uniform(-.9, .9))
        swarm(e, "c", .100, 700, .30, 190, 13, low=150); swarm(e, "s", .075, 170, .55, 60, 15); suck(t0 + 1.30, .75, .13)
        for m, d_ in ((74, 0), (81, .035), (86, .07), (89, .105)): far.add(glass(hz(m), 1.5), t0 + 1.30 + d_, .085, (-.5, .5, -.2, .3)[int(d_ / .035 + .5)])
        lock(t0 + 1.30, .08); latch(t0 + 1.30, .20)
    if k == "burst":                                                     # 街だけが押され、遠い順に戻る。船は小さく震えるだけ
        x = tt(.30); fx.add((flt(nz(.30), (420, 1500), "band") + .6 * flt(nz(.30), 2400, "high")) * np.exp(-x / .055), t0, .36)      # 街が一度に砕ける
        for u in R.random(120) ** 2.2: fx.add(grit(R.uniform(.006, .022), R.uniform(500, 4200)), t0 + u * .38, .17 * R.uniform(.3, 1) * (1 - .6 * u), R.uniform(-.95, .95))
        swarm(e, "c", .125, 760, .10, 170, 8, low=230); swarm(e, "s", .060, 90, .15, 0, 5)
        for s_ in (-1, 1): t = tt(1.5); far.add(flt(nz(1.5), (90, 700), "band") * np.minimum(1, t / .015) * np.exp(-t / .42), t0 + .010 * (s_ > 0), .22, s_ * .9)
        suck(t0 + 2.02, .9, .085); assemble(dict(t=t0 + 1.86, len=.24))
    if k == "drift":                                                     # ほどける: 澄んだ粒が長く尾を引く。決まらないまま半分もどる
        swarm(e, "s", .060, 420, .85, 0, 14, 2.6); swarm(e, "c", .055, 260, .25, 60, 9, low=70); t = tt(2.6); far.add(flt(nz(2.6), (120, 1100), "band") * np.sin(np.pi * np.minimum(1, t / 2.6) ** .5) ** 2, t0 + .85, .075, .2)
mark.append((fx.x.copy(), far.x.copy()))
# 図面・文字・数字: 画面の出来事の表どおりに
rn = 0
for e in EV:
    k = e["k"]
    if k == "ring": ring(e, rn); rn += 1
    elif k == "count":
        nx = [q for q in EV if q["k"] == "count" and 0 < q["t"] - e["t"] < .2]; fx.add(tick(1250 + 22 * min(e["v"], 40) + 700 * (not nx), .014), e["t"], .085, e["pan"])
        if not nx: lock(e["t"] + .02, .085, e["pan"])
    elif k == "dash": fx.add(glass(PENTA[3 + e["i"] % 12], .09), e["t"], .062, -.1 + .02 * e["i"]); fx.add(tick(2600, .010), e["t"], .055, -.1 + .02 * e["i"])
    elif k in ("decode", "type", "plate", "dim", "assemble", "trace", "rise", "pulse"): dict(decode=decode, type=typed, plate=plate, dim=dim, assemble=assemble, trace=trace, rise=rise, pulse=pulse)[k](e)
mark.append((fx.x.copy(), far.x.copy()))
# 導入: 降りていくカメラ、標定、船の名前へ
horn(.15, 3.0, .030); rush(.0, 3.6, .15, .45, 90, 1500); servo(.10, 1.6, 180, 92, .030, .3); latch(at(1), .24); lock(at(1) + .12)
# 照合: 走査して描き上がる。広い体育館で球が弾む記憶
a = at(SC["id"][0], 2); t = tt(1.6); fx.add(flt(nz(1.6), (500, 2600), "band") * np.sin(np.pi * t / 1.6) ** 1.5 * (.6 + .4 * np.sign(np.sin(2 * np.pi * 23 * t))), a, .055, -.2); servo(a, 1.5, 240, 520, .028, .2); latch(a + .3, .26)
u, h = a + 1.9, .40
while h > .07:
    x = tt(.30); far.add((np.sin(2 * np.pi * (78 + 40 * np.exp(-x / .012)) * x) * np.exp(-x / .05) + np.sin(2 * np.pi * 860 * x) * np.exp(-x / .018) * .22) * (.35 + h), u, .17, .25); u += h; h *= .74
# かたち: 寸法線が伸び、数字が上がる
for i in range(3):
    t0 = at(SC["form"][0] + i); servo(t0 + .05, .70, 150 + 30 * i, 420 + 60 * i, .036, -.3 + .3 * i); latch(t0 + .74, .17, .3 - .3 * i)
for q in range(4): subdrop(at(SC["form"][0] + 2, q / 2) + .08, .20, .5, 88, 48); lock(at(SC["form"][0] + 2, q / 2) + .08, .035, (-.6, .6, .6, -.6)[q])
# 経緯: 1行ごとに重い遮断器。解体で全部抜ける
h0 = SC["log"][0]
for n, e in enumerate(T["log"]): t0 = at(h0, e["beat"]); latch(t0, .36, (-.2, .2)[n % 2]); swipe(t0, .24, .15 if n != 4 else .05); reel(t0 + .02, .30, .085 if n != 4 else .04); fx.add(flt(nz(.25), 900) * np.exp(-tt(.25) / .05), t0, .10)
td = at(h0, 12); subdrop(td, .62, 2.6, 88, 24); groan(td + .15, 2.2, 118, .16, -.3); groan(td + .9, 1.9, 176, .10, .4)
x = tt(2.4); far.add(flt(nz(2.4), (60, 420), "band") * np.exp(-x / .7) * np.minimum(1, x / .02), td, .30)
for _ in range(300):
    v = R.random() ** 1.5 * 2.2; d = R.uniform(.012, .05); t = tt(d); f = R.uniform(260, 2600); (far if R.random() < .6 else fx).add((np.sin(2 * np.pi * f * t) + R.normal(0, 1, len(t)) * .6) * np.exp(-t / (d * .22)), td + .04 + v, .050 * np.exp(-v * .8), R.uniform(-.9, .9))
# 争点: 左右に同じ音・同じ大きさ
a = SC["split"][0]
swipe(at(a, 0) + .02, .5, .09); fx.add(pipe(587.3, .35), at(a, 0) + .52, .07)      # 中央の線が下りる
for q in range(6, 12): far.add(glass(hz(74 if q % 2 else 69), .5), at(a, q), .045, -.7 if q % 2 else .7)      # 左右で交互に、同じ高さの組で鳴る
for q, p in ((1.4, -.8), (3.4, .8)):
    latch(at(a, q), .22, p); lock(at(a, q) + .1, .05, p)
    x = tt(1.5); fx.add((np.sin(2 * np.pi * 146.83 * x) + .5 * np.sin(2 * np.pi * 293.66 * x) + .25 * flt(2 * ((73.42 * x) % 1) - 1, 1200)) * np.minimum(1, x / .16) * np.exp(-x / .42), at(a, q), .060, p)      # 半分ずつ灯る
# 工法: 張力と、支える油圧
a = SC["method"][0]; cable(at(a, 1.2), 98, .15, -.3); cable(at(a, 1.2) + .05, 146.8, .08, .3); groan(at(a, 2.4), 2.0, 152, .10, .4)
t0 = at(a, 4.8); x = tt(1.1); fx.add(flt(nz(1.1), (1100, 4200), "band") * np.minimum(1, x / .05) * np.exp(-x / .35), t0, .045, .4); servo(t0, 1.0, 70, 118, .055, .4); latch(t0 + 1.0, .24, .4)
for q in (5, 7): latch(at(a, q), .14, -.3)
groan(at(a, 8), 1.8, 104, .10, -.4)
# 裁判所: 街を渡る線、標定、期日の刻印
a = at(SC["court"][0]); rush(a - .1, 2.1, .24, .55, 80, 1900); servo(a + .7, 1.05, 130, 330, .045); lock(a + 1.76, .10, -.3); latch(a + 1.75, .2, -.3); stamp(at(SC["court"][0] + 1) + .08, .42)
for i in range(16): fx.add(flt(tick(2300 if i % 2 else 1750, .03), 3600), at(SC["court"][0] + 1, i / 2), .055 if i % 2 else .075, -.25 if i % 2 else .25)   # 期限までの秒針
# 締め: 引いていく空、遠い汽笛、通信を閉じる
a = at(SC["last"][0]); latch(a + .1, .22); rush(a + .3, 5.2, .11, .7, 80, 900); horn(a + 1.9, 2.6, .020, 77.8); subdrop(44.3, .22, .7); x = tt(.30); fx.add(flt(nz(.30), (700, 3600), "band") * np.exp(-x / .05), 44.35, .06)
# 船の上が静かな海辺: 風と波、通信の地鳴り
n = tt(BARS * BAR); w = flt(nz(BARS * BAR), (90, 700), "band"); sea = flt(nz(BARS * BAR), (300, 2200), "band") * np.clip(np.sin(2 * np.pi * n / 8.2 - 1), 0, 1) ** 2
lev = np.interp(n, [0, 1, 7, 9, 20, 24, 38, 41, 45], [1, 1, .8, .35, .35, .4, .4, 1, 1])
for c, k in ((-.7, 0), (.7, 12007)): amb.add(np.roll(w, k) * (.6 + .4 * np.sin(2 * np.pi * n / 6.3 + c)) * lev, 0, .040, c); amb.add(np.roll(sea, k) * lev, 0, .020, c)
amb.add((np.sin(2 * np.pi * 50 * n) + .4 * np.sin(2 * np.pi * 150 * n)) * .5 + flt(nz(BARS * BAR), (2500, 6000), "band") * .10, 0, .010)
# 声の前後: 分析官は無線の開閉、システムは短い応答音
for l in VO:
    if l["who" if "who" in l else "id"][-1] == "M":
        x = tt(.07); fx.add(flt(nz(.07), (900, 3400), "band") * np.exp(-x / .016), l["start"] - .10, .055, .1)
    else:
        for dt, f in ((0, 1318.5), (.045, 1975.5)): fx.add(tone(f, .035, .003, .05), l["start"] - .13 + dt, .030, -.1)
soft = lambda x: np.stack([(lambda l: l + .52 * (x[:, c] - l))(flt(x[:, c], 6200, o=1)) for c in range(2)], 1)      # 6kHzより上を約半分に。数が増えても耳に刺さらないように
def bus(a, b): a, b = soft(a), soft(b); return a + b * .55 + .75 * hall(b, 4.8, 3200, .03, 7) + .14 * hall(a, 2.2, 5000, .015, 8)
sfx = bus(fx.x, far.x) + amb.x; parts = [("bgm.wav", bgm), ("sfx.wav", sfx)]
if "--stems" in sys.argv:                                                # 効果音を3本に分けて書き出す（足すと sfx.wav と同じ）
    g, d = (bus(*(q - p for p, q in zip(mark[i], mark[i + 1]))) for i in (0, 1)); parts += [("sfx_grains.wav", g), ("sfx_data.wav", d), ("sfx_other.wav", sfx - g - d)]


def finish(x):
    x = np.stack([flt(x[:, c], 26, "high") for c in range(2)], 1)[:N]; f = np.ones(N); m = int(.005 * SR); f[:m] = np.linspace(0, 1, m); n = int(.45 * SR); f[-n:] = np.linspace(1, 0, n) ** 1.3
    return x * f[:, None]


out = sys.argv[1]; os.makedirs(out, exist_ok=True)
for fn, x in parts:
    y = finish(x); wavfile.write(os.path.join(out, fn), SR, y.astype(np.float32)); print(fn, len(y) / SR, "peak", round(float(np.abs(y).max()), 2), "rms", round(float(np.sqrt((y ** 2).mean())), 4))
