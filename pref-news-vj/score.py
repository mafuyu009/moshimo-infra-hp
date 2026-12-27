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
# 音域は中音から低音（およそ50〜900Hz）。高い電子音や細かい打鍵音は使わず、数を絞って重さと間で聞かせる。
# スマホでは200Hzより下が痩せるので、低い音には必ず250〜900Hzの倍音か胴鳴りを足す。
fx, far, amb = Bus(), Bus(), Bus()                                       # fx=手前, far=遠くの空間音
def root(t, base=38): m = CH[min(BARS - 1, max(0, int(t / BAR + .02)))][0]; return m + 12 * int(np.ceil((base - m) / 12))      # その小節の低音に音程を合わせる
DM = [hz(m) for m in (45, 50, 53, 57, 60, 62)]                           # 110, 147, 175, 220, 262, 294Hz


def wind(d, f0, f1, peak=.5, sharp=1.8):
    """帯域が f0 から f1 へ動く風。d 秒のうち peak の位置で最大"""
    t = tt(d); u = t / d; c = np.log2(f0) + (np.log2(f1) - np.log2(f0)) * u; w = nz(d); y = sum(flt(w, (b * .75, b * 1.35), "band") * np.exp(-((c - np.log2(b)) / .55) ** 2) / np.sqrt(b / 200) for b in (75, 125, 210, 350, 580, 950))
    return y * np.where(u < peak, (u / peak) ** sharp, ((1 - u) / (1 - peak + 1e-9)) ** sharp)
def boom(t0, g, m=None, d=1.3, pan=0, crack=.8, bus=None):               # 音程のある重い一打
    m = root(t0) if m is None else m; t = tt(d); f = hz(m) * (1 + 1.2 * np.exp(-t / .020)); y = np.tanh(np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / (d * .27)) * 2.8) * .55
    (bus or fx).add((y + flt(nz(d), (180, 850), "band") * np.exp(-t / .055) * crack) * np.minimum(1, t / .003), t0, g, pan)
def knock(f, d=.18):                                                     # 厚い鉄や木を布越しに叩いた音
    t = tt(d); y = sum(np.sin(2 * np.pi * f * r * t) * a * np.exp(-t / (d * q)) for r, a, q in ((1, 1, .34), (1.51, .55, .22), (2.42, .34, .13), (3.3, .16, .08)))
    return (y + flt(R.normal(0, 1, len(t)), (f * .8, f * 3), "band") * np.exp(-t / .008) * .6) * np.minimum(1, t / .002)
def hum(t0, d, m, g, pan=0, a=.25, r=.8, cut=620, bus=None): (bus or far).add(flt(vsaw(hz(m), d, 4) + vsaw(hz(m), d, -5) + .8 * np.sin(2 * np.pi * hz(m) * tt(d)), cut) * swell(d, a, r), t0, g, pan)
def stone(f, d): t = tt(d); return (np.sin(2 * np.pi * f * (1 + .25 * np.exp(-t / .006)) * t) * .8 + flt(R.normal(0, 1, len(t)), (f * .8, min(f * 2.6, 1500)), "band") * .9) * np.exp(-t / (d * .24)) * np.minimum(1, t / .0015)
def crunch(t0, d, g, lo_=110, hi_=900):                                  # 砕ける: 粗い塊の連なり
    n = int(d * SR); p = (R.random(n) < 190 * np.exp(-tt(d)[:n] / (d * .3)) / SR) * R.uniform(.3, 1, n); y = flt(fftconvolve(p, np.exp(-tt(.02) / .004) * R.normal(0, 1, int(.02 * SR)))[:n], (lo_, hi_), "band") * 3
    for s_ in (-1, 1): fx.add(np.roll(y, 310 * (s_ > 0)), t0, g, s_ * .5)
def latch(t0, g=.3, pan=0):                                              # 重い留め具が噛む
    for dt, f, a in ((0, 88, 1), (.040, 147, .85), (.066, 330, .40)): fx.add(knock(f, .20), t0 + dt, g * a, pan)
def lock(t0, g=.09, pan=0):                                              # 照合できた合図: 低い2音
    for dt, f in ((0, 146.83), (.11, 220.0)): fx.add(tone(f, .22, .012, .35) * np.exp(-tt(.22) / .09), t0 + dt, g * 1.5, pan)
def tone(f, d, a=.004, h=.18): t = tt(d); return (np.sin(2 * np.pi * f * t) + h * np.sin(4 * np.pi * f * t)) * np.minimum(1, t / a) * np.minimum(1, (d - t) / .012)
def servo(t0, d, f0, f1, g=.05, pan=0):                                  # 大きなモーター
    t = tt(d); u = t / d; p = np.cumsum(f0 + (f1 - f0) * (3 * u ** 2 - 2 * u ** 3)) / SR
    fx.add(flt(2 * (p % 1) - 1 + .7 * np.sin(4 * np.pi * p), 640) * np.sin(np.pi * u) ** .5 * (1 + .25 * np.sin(2 * np.pi * 19 * t)), t0, g, pan)
def rush(t0, d, g, peak=.6, lo_=80, hi_=620):                            # カメラが空を切る
    for c in (-1, 1): far.add(wind(d, lo_, hi_, peak), t0 + .012 * (c > 0), g * 2.0, c * .75)
def subdrop(t0, g, d=1.8, f0=74, f1=27, tau=.7): t = tt(d); y = np.sin(2 * np.pi * np.cumsum(f1 + (f0 - f1) * np.exp(-t / .5)) / SR) * np.exp(-t / tau) * np.minimum(1, t / .006); fx.add(np.tanh(y * 2.2) * .5, t0, g)   # 歪ませて倍音を足す
def tear(t0, d, g, s):                                                   # 映像の乱れ: 低い電源のうなりが途切れる
    r = np.random.default_rng(s); n = int(d * SR); t = tt(d)[:n]; q = flt(np.repeat(r.random(n // 900 + 2) > .4, 900)[:n].astype(float), 300); y = flt((np.sign(np.sin(2 * np.pi * r.choice([55, 73.4, 98]) * t)) + r.normal(0, .8, n)) * q, (90, 850), "band") * np.exp(-t / (d * .5)); fx.add(y, t0, g, -.45); fx.add(np.roll(y, 330), t0, g, .45)
def cable(t0, f, g, pan=0, d=2.4):                                       # 張った鋼材をはじく音
    t = tt(d); y = sum(np.sin(2 * np.pi * f * n * np.sqrt(1 + .004 * n * n) * (1 + .02 * np.exp(-t / .05)) * t + n) * n ** -1.2 * np.exp(-t * (1.0 + .9 * n)) for n in range(1, 9)); far.add(y * np.minimum(1, t / .003), t0, g, pan)
def groan(t0, d, f, g, pan=0):                                           # 構造体のきしみ
    n = int(d * SR); t = tt(d)[:n]; rate = 20 + 26 * np.abs(np.sin(2 * np.pi * t * .6 + R.random() * 6)) + R.normal(0, 1, n).cumsum() * .008; p = (np.diff(np.floor(np.cumsum(rate) / SR), prepend=0) > 0) * R.uniform(.4, 1, n)
    y = sum(flt(p, (f * r * .982, f * r * 1.018), "band") * a for r, a in ((1, 1), (1.62, .7), (2.41, .45), (3.7, .2))); far.add(y / (np.abs(y).max() + 1e-9) * np.sin(np.pi * t / d) ** .8, t0, g, pan)
def horn(t0, d, g, f=87.3):                                              # 遠い汽笛
    t = tt(d); y = flt(sum(np.sin(2 * np.pi * f * n * (1 - .03 * np.exp(-t / .12)) * t + n) / n ** 1.15 for n in range(1, 9)), 520) * swell(d, .30, .7); far.add(y, t0, g, -.35); far.add(y, t0 + .021, g, .35)
def stamp(t0, g): subdrop(t0, g, 1.4, 95, 31); boom(t0, g * .8, 38, .9); latch(t0 + .01, g * .6)


def shutter(t0, d, g=.30):
    """航空写真: 重い幕が落ち、フィルムが巻かれる"""
    for dt, lo_, hi_, a in ((0, 240, 1100, 1), (.022, 340, 1500, .55), (.090, 170, 800, .85)): x = tt(.09); fx.add(flt(nz(.09), (lo_, hi_), "band") * np.exp(-x / .013), t0 + dt, g * a * 1.35, .08)
    x = tt(.24); fx.add(np.sin(2 * np.pi * (62 + 70 * np.exp(-x / .012)) * x) * np.exp(-x / .055), t0, g * 1.15)
    for q in range(int(max(0, d - .16) / .046)): fx.add(knock(196 + 24 * (q % 2), .05), t0 + .15 + q * .046, g * .20, .3 - .04 * q)


def spread(n, w):                                                        # 量の曲線 w に従って n 個の位置（0..1）を選ぶ
    w = np.maximum(np.asarray(w, float), 0); return np.interp((np.arange(n) + R.random(n)) / n, np.r_[0, np.cumsum(w) / max(w.sum(), 1e-9)], np.linspace(0, 1, len(w) + 1)) if w.sum() > 0 else np.zeros(0)


def swarm(e, w, g, n, n_land, f_lo=105, f_hi=480, long=1.0):
    """粒の群れ: 砂利と砂の重い流れ。速さ=量と大きさ、浮いた高さ=音の高さ、着地=低い打音"""
    q = {k: np.array(v) for k, v in e[w].items()}; fps = e["fps"]; v = np.convolve(q["speed"], np.ones(3) / 3, "same"); v = np.minimum(v / np.percentile(v, 97), 1) ** .8; lift = q["lift"] / max(q["lift"].max(), 1e-6); d = len(v) / fps; at_ = lambda c, u: np.interp(u * (len(v) - 1), np.arange(len(v)), c)
    m = int(d * SR); x = np.arange(m) / SR * fps; E = flt(np.interp(x, np.arange(len(v)), v), 14); B = np.interp(x, np.arange(len(v)), .15 + .85 * v * (.4 + .6 * lift)); p = np.interp(x, np.arange(len(v)), q["pan"])
    for s_ in (-1, 1):                                                   # 空気と砂の流れ。粗い揺れをかけて粒立ちを出す
        grain = .45 + 1.1 * np.abs(flt(R.normal(0, 1, m), 34)) / .03; nzs = R.normal(0, 1, m); y = sum(flt(nzs, (c * .75, c * 1.35), "band") * np.exp(-((B * 3.2 - k) / 1.0) ** 2) / (c / 150) ** .35 for k, c in enumerate((95, 165, 290, 500, 820))); far.add(y * np.minimum(grain, 2.2) * E * np.clip(1 + s_ * p * 1.2, .2, 2), e["t"], g * .75, s_ * .8)
    for u in spread(n, v):
        k = float(at_(v, u)); h = float(at_(lift, u)); f = f_lo * (f_hi / f_lo) ** np.clip(h * .75 + R.normal(.12, .2), 0, 1); (far if R.random() < .4 else fx).add(stone(f, R.uniform(.05, .13) * long * (200 / f) ** .3), e["t"] + u * d, g * R.uniform(.3, 1) * (.3 + .7 * k), np.clip(at_(q["pan"], u) + at_(q["wide"], u) * 1.6 * R.normal(0, .6), -.95, .95))
    for u in spread(n_land, q["land"]): fx.add(knock(DM[R.integers(0, 5)], R.uniform(.10, .20)), e["t"] + u * d, g * .55 * R.uniform(.4, 1), np.clip(at_(q["pan"], u) + R.normal(0, .5), -.9, .9))


def suck(t1, d, g):                                                      # 吸い戻される（t1 で止まる）
    for s_ in (-1, 1): far.add(wind(d, 85, 640, .985, 2.6), t1 - d, g * 2.4, s_ * .55)


def decode(e):
    """英数字の解読: 低いデータの脈。1/15秒ごとに音程が跳び、決まった文字の分だけ静まって、低い打音で確定"""
    n, c = e["n"], e["cps"]; d = (n + 5) / c; m = int(np.ceil(d * 15)); g = .066 * (e["px"] / 45) ** .8; r0 = hz(root(e["t"])); f = np.repeat([r0 * R.choice([1, 1, 1.5, 2, 2, 3]) for _ in range(m)], SR // 15); k = 1 - np.clip(np.arange(len(f)) / SR * c - 5, 0, n) / n; gate_ = flt(np.repeat((R.random(m) < .85).astype(float), SR // 15), 40)
    fx.add(flt(2 * ((np.cumsum(f) / SR) % 1) - 1, 880) * gate_ * (.2 + .8 * k) * np.minimum(1, (len(f) - np.arange(len(f))) / 900), e["t"], g, e["pan"] * .7)
    fx.add(knock(r0 * 3, .16), e["t"] + d, g * 1.7, e["pan"] * .7)
    if e["px"] >= 100: boom(e["t"] + d, .20, None, 1.1)


last_type = [-9.0]
def typed(e):
    """日本語の字送り: 1字ずつは鳴らさず、毎秒14回までの低い刻みにまとめ、行の終わりを1つ打つ"""
    near = e["t"] - last_type[0] < .13; last_type[0] = e["t"]; g = .076 * (e["px"] / 45) ** 1.1 * (.35 if near else 1) * (.6 if e["px"] < 35 else 1); d = e["n"] / e["cps"]; m = max(1, int(d * 14)); r0 = hz(root(e["t"]))
    for i in range(m): fx.add(knock(r0 * 3 * (1 + .04 * (i % 2)), .07), e["t"] + d * (i + .3) / m, g * R.uniform(.6, .9), np.clip(e["pan"] * .7 + .2 * (i / m - .5), -.9, .9))
    fx.add(knock(r0 * 2, .18), e["t"] + d, g * 1.6, e["pan"] * .7)


def plate(e): g = .15 * (e["px"] / 90) ** .6; fx.add(wind(.30, 120, 560, .55, 1.2), e["t"] - .06, g * 1.6, e["pan"] * .6); fx.add(knock(98, .26), e["t"] + .17, g * 1.7, e["pan"] * .5); fx.add(knock(220, .12), e["t"] + .185, g * .7, e["pan"] * .5)      # 重い板が滑って止まる
def swipe(t0, d, g):                                                     # 帯が左から右へ走る
    for s_, dt in ((-.6, 0), (.6, d * .35)): fx.add(wind(d, 130, 620, .45, 1.2), t0 + dt, g * 1.4, s_)
def reel(t0, d, g):                                                      # 日付の輪が重く回って止まる
    for i in range(6): fx.add(knock(247 + 26 * (i % 2), .08), t0 + d * (1 - (1 - i / 6) ** .55), 1.4 * g * (.6 + .4 * i / 6), .45)
    fx.add(knock(110, .22), t0 + d, g * 1.8, .45)
def dim(e):                                                              # 寸法線が両端へ伸びて止まる
    d = .55; t = tt(d); u = 1 - 2.0 ** (-10 * t / .8); y = flt(2 * ((np.cumsum(62 + 70 * u + 50 * e["len"] * u) / SR) % 1) - 1, 900) * np.exp(-t / .20) * np.minimum(1, t / .01)
    for s_ in (-1, 1): fx.add(y, e["t"], .110, np.clip(e["pan"] + s_ * .6, -.9, .9)); fx.add(knock(220, .22), e["t"] + .30, .17, np.clip(e["pan"] + s_ * .7 * e["len"], -.95, .95))
def assemble(e):                                                         # 散らばった線が揃う
    for u in R.random(26) ** 1.5: fx.add(stone(R.uniform(130, 560), R.uniform(.04, .08)), e["t"] + .02 + u * e["len"], .085 * R.uniform(.4, 1), R.uniform(-.9, .9) * (1 - .6 * u))
    latch(e["t"] + e["len"] + .02, .20)
def ring(e, n):                                                          # 走査の輪が街へ広がる: 低いソナー
    t = tt(2.0); m = root(e["t"], 43) + (0 if n % 2 == 0 else 7); far.add((np.sin(2 * np.pi * hz(m) * t) + .75 * np.sin(4 * np.pi * hz(m) * t) + .45 * np.sin(6 * np.pi * hz(m) * t)) * np.exp(-t / .38) * np.minimum(1, t / .012), e["t"], .115 * e["a"], .3 if n % 2 == 0 else -.3)
    for s_ in (-1, 1): far.add(wind(1.4, 700, 120, .10, 1.4), e["t"] + (0 if s_ < 0 else .013), .20 * e["a"], s_ * .8)
def trace(e):                                                            # 船が端から描き上がる: 線の多い所ほど強いうなり
    w = np.array(e["d"]); t = tt(e["len"]); u = t / e["len"]; a = np.interp(u, np.linspace(0, 1, len(w)), w); fx.add(flt(2 * ((np.cumsum(55 + 55 * u) / SR) % 1) - 1, (120, 1000), "band") * (.3 + .7 * a) * (.7 + .3 * np.sin(2 * np.pi * 15 * t)) * np.minimum(1, t / .05), e["t"], .230, -.1)
    for v in spread(38, w + .08): fx.add(stone(220 + 380 * v, .07), e["t"] + v * e["len"], .130 * R.uniform(.4, 1), -.6 + 1.2 * v)
    for i, v in enumerate(spread(6, w + .05)): fx.add(knock(DM[i] * 1.5, .20), e["t"] + v * e["len"], .120, -.6 + 1.2 * v)
def rise(e):                                                             # 仮の支えが下から組み上がる: 鉄骨
    for v in spread(18, np.array(e["d"]) + .10): (far if R.random() < .35 else fx).add(knock(R.choice([98, 110, 147, 175]) * (1 + .35 * v), R.uniform(.20, .38)), e["t"] + v * e["len"], .135 * R.uniform(.45, 1), R.uniform(-.1, .85))
    for s_ in (-1, 1): far.add(wind(e["len"], 80, 330, .85, 1.3), e["t"], .13, s_ * .5)
def pulse(e):                                                            # 鋼棒の張力が、中央から両端へ流れる
    d = e["len"] * .62; t = tt(d); u = t / d; f = hz(root(e["t"])); y = (flt(2 * ((f * t) % 1) - 1, (90, 640), "band") + .5 * np.sin(4 * np.pi * f * t)) * np.sin(np.pi * u ** .5) ** 2 * (1 + .4 * np.sin(2 * np.pi * 14 * t))
    for s_ in (-1, 1): p = s_ * u * .95; i = int(e["t"] * SR); n = min(len(y), len(far.x) - i); an = (p[:n] + 1) * np.pi / 4; far.x[i:i + n, 0] += y[:n] * np.cos(an) * .13; far.x[i:i + n, 1] += y[:n] * np.sin(an) * .13


CUT = [0, 8, 10, 16, 20, 24, 28, 48, 60, 72, 84]
for n, q in enumerate(CUT):
    t0 = at(0, q); tear(t0 - .03, .26, .10, n); split_ = q == at(SC["split"][0]) / BEAT; subdrop(t0, .40 if q in (0, 28, 72, 84) else .26, tau=.16 if split_ else .7); boom(t0, .20, None, .5 if split_ else 1.0)      # 争点の前は余韻を残さない（左の音だけ大きく聞こえないように）
    if q and q != 10: rush(t0 - .55, .90, .15)
# 写真と粒（時刻は topic の look）
for p in T["look"]["photos"]:
    for n, q in enumerate(p["steps"]):
        if n == 0 or p["beat"]: shutter(at(0, p["beat"] + q["at"]), (p["steps"][n + 1]["at"] if n + 1 < len(p["steps"]) else p["len"]) * BEAT - q["at"] * BEAT, .44 if n == 0 else .36)
# 粒: 動きの実測値から
mark = [(fx.x.copy(), far.x.copy())]
for e in [q for q in EV if q["k"] == "grains"]:
    t0, k = e["t"], e["kind"]
    if k == "form":                                                      # 写真が砕け、砂嵐になり、線の上に降りて固まる
        crunch(t0, .45, .30); boom(t0, .30, 38, 1.0); swarm(e, "c", .108, 230, 26); swarm(e, "s", .080, 40, 10); suck(t0 + 1.30, .80, .08)
        boom(t0 + 1.30, .42, 38, 1.6); latch(t0 + 1.30, .26)
        for m, p in ((38, 0), (45, -.4), (50, .4), (57, .1)): hum(t0 + 1.28, 2.0, m, .036, p, .04, 1.7, 700)
    if k == "burst":                                                     # 街だけが押され、遠い順に戻る。船は低く震えるだけ
        crunch(t0, .9, .50, 90, 820); boom(t0, .55, 38, 2.2)
        for s_ in (-1, 1): far.add(wind(1.7, 620, 70, .04, 1.5), t0 + .010 * (s_ > 0), .46, s_ * .9)
        swarm(e, "c", .190, 280, 30, 85, 420, 1.3); hum(t0 + .05, 1.8, 38, .10, 0, .02, 1.5, 420); suck(t0 + 2.02, .95, .09); boom(t0 + 2.02, .26, 38, 1.2); latch(t0 + 2.03, .24)
    if k == "drift":                                                     # ほどける: 低い弦のような響きが少しずつずれ、決まらないまま半分もどる
        for i, (m, p) in enumerate(((45, -.5), (57, .5), (62, -.2), (64, .3))): hum(t0 + .10 + .36 * i, 3.6 - .36 * i, m, (.038, .046, .044, .038)[i], p, .8, 1.2, 900)
        swarm(e, "s", .110, 100, 0, 200, 560, 2.2); swarm(e, "c", .090, 80, 12, 90, 330, 1.6); far.add(wind(2.8, 90, 330, .5, 1.2), t0 + .8, .20, .2)
mark.append((fx.x.copy(), far.x.copy()))
# 図面・文字・数字: 画面の出来事の表どおりに
rn = 0
for e in EV:
    k = e["k"]
    if k == "ring": ring(dict(e, a=e["a"] * (.3 if abs(e["t"] - at(SC["split"][0])) < .02 else 1)), rn); rn += 1      # 争点の頭は控えめに（左右の音量を揃える）
    elif k == "count":                                                   # 数え上げ: 3回に1回だけ打ち、止まった所を重く
        nx = [q for q in EV if q["k"] == "count" and 0 < q["t"] - e["t"] < .2]; e["n"] = len([q for q in EV if q["k"] == "count" and 0 < e["t"] - q["t"] < .8])
        if not nx: boom(e["t"], .26, None, .9); lock(e["t"] + .06, .060, e["pan"] * .5)
        elif e["n"] % 3 == 0: fx.add(knock(196 + 9 * min(e["n"], 18), .10), e["t"], .17, e["pan"] * .6)
    elif k == "dash":
        if e["i"] % 2 == 0: fx.add(knock(196 * 2 ** (e["i"] / 14), .14), e["t"], .22, -.1 + .02 * e["i"])
    elif k in ("decode", "type", "plate", "dim", "assemble", "trace", "rise", "pulse"): dict(decode=decode, type=typed, plate=plate, dim=dim, assemble=assemble, trace=trace, rise=rise, pulse=pulse)[k](e)
mark.append((fx.x.copy(), far.x.copy()))
# 導入: 降りていくカメラ、標定、船の名前へ
horn(.15, 3.0, .034); rush(.0, 3.6, .13, .45, 70, 420); servo(.10, 1.6, 98, 52, .050, .3); latch(at(1), .26); lock(at(1) + .14)
# 照合: 走査して描き上がる。広い体育館で球が弾む記憶
a = at(SC["id"][0], 2); servo(a, 1.5, 65, 131, .045, .2); latch(a + .3, .26)
u, h = a + 1.9, .40
while h > .07:
    x = tt(.34); far.add((np.sin(2 * np.pi * (78 + 44 * np.exp(-x / .012)) * x) * np.exp(-x / .06) + np.sin(2 * np.pi * 390 * x) * np.exp(-x / .024) * .30) * (.35 + h), u, .20, .25); u += h; h *= .74
# かたち: 寸法線が伸び、数字が上がる
for i in range(3):
    t0 = at(SC["form"][0] + i); servo(t0 + .05, .70, 58 + 8 * i, 117 + 14 * i, .050, -.3 + .3 * i); latch(t0 + .74, .20, .3 - .3 * i)
for q in range(4): boom(at(SC["form"][0] + 2, q / 2) + .08, .30, 38 + (0, 7, 0, 7)[q], .8, (-.5, .5, .5, -.5)[q])      # 柱が1本ずつ灯る
# 経緯: 1行ごとに重い遮断器。解体で全部抜ける
h0 = SC["log"][0]
for n, e in enumerate(T["log"]): t0 = at(h0, e["beat"]); boom(t0, .30, None, .9, (-.15, .15)[n % 2]); latch(t0 + .02, .30, (-.2, .2)[n % 2]); swipe(t0, .28, .13 if n != 4 else .05); reel(t0 + .04, .34, .085 if n != 4 else .04)
td = at(h0, 12); subdrop(td, .62, 2.6, 88, 24); groan(td + .15, 2.2, 118, .20, -.3); groan(td + .9, 1.9, 176, .13, .4)
x = tt(2.4); far.add(flt(nz(2.4), (60, 420), "band") * np.exp(-x / .7) * np.minimum(1, x / .02), td, .34)
# 争点: 左右に同じ音・同じ大きさ
a = SC["split"][0]
swipe(at(a, 0) + .02, .5, .09); fx.add(knock(147, .14), at(a, 0) + .40, .13)      # 中央の線が下りる
keep, fx = fx, Bus(); latch(.1, .24); boom(.1, .22, 38, 1.0); hum(.1, 1.8, 50, .110, 0, .16, 1.4, 900, fx); side = fx.x[: int(2.2 * SR)].mean(1); fx = keep      # 左右に同じ波形を置く
for q, p in ((1.4, -.8), (3.4, .8)): fx.add(side, at(a, q) - .1, 1.0, p)      # 半分ずつ灯る
# 工法: 張力と、支える油圧
a = SC["method"][0]; cable(at(a, 1.2), 73.4, .19, -.3); cable(at(a, 1.2) + .05, 110, .11, .3); groan(at(a, 2.4), 2.0, 152, .13, .4)
t0 = at(a, 4.8); fx.add(wind(1.1, 520, 150, .08, 1.3), t0, .20, .4); servo(t0, 1.0, 46, 82, .080, .4); latch(t0 + 1.0, .28, .4)
for q in (5, 7): latch(at(a, q), .18, -.3)
groan(at(a, 8), 1.8, 104, .13, -.4)
# 裁判所: 街を渡る線、標定、期日の刻印
a = at(SC["court"][0]); rush(a - .1, 2.1, .20, .55, 75, 560); servo(a + .7, 1.05, 55, 110, .070); lock(a + 1.76, .08, -.3); latch(a + 1.75, .24, -.3); stamp(at(SC["court"][0] + 1) + .08, .42)
for i in range(8): fx.add(knock(147 if i % 2 else 110, .14), at(SC["court"][0] + 1, i), .13 if i % 2 else .17, -.2 if i % 2 else .2)      # 期限までの時計
# 締め: 引いていく空、遠い汽笛、通信を閉じる
a = at(SC["last"][0]); latch(a + .1, .26); rush(a + .3, 5.2, .10, .7, 70, 320); horn(a + 1.9, 2.6, .024, 77.8); subdrop(44.3, .26, .7); fx.add(knock(98, .4), 44.32, .20)
# 船の上が静かな海辺: 風と波、通信の地鳴り
n = tt(BARS * BAR); w = flt(nz(BARS * BAR), (65, 420), "band"); sea = flt(nz(BARS * BAR), (140, 800), "band") * np.clip(np.sin(2 * np.pi * n / 8.2 - 1), 0, 1) ** 2
lev = np.interp(n, [0, 1, 7, 9, 20, 24, 38, 41, 45], [1, 1, .8, .35, .35, .4, .4, 1, 1])
for c, k in ((-.7, 0), (.7, 12007)): amb.add(np.roll(w, k) * (.6 + .4 * np.sin(2 * np.pi * n / 6.3 + c)) * lev, 0, .045, c); amb.add(np.roll(sea, k) * lev, 0, .030, c)
amb.add((np.sin(2 * np.pi * 50 * n) + .4 * np.sin(2 * np.pi * 150 * n)) * .5, 0, .010)
# 声の前後: 分析官は無線の開閉、システムは短い応答音。どちらも低く小さく
for l in VO:
    if l["id"][-1] == "M": x = tt(.09); fx.add(flt(nz(.09), (220, 900), "band") * np.exp(-x / .020), l["start"] - .10, .075, .1)
    else: fx.add(tone(220, .11, .010, .3) * np.exp(-tt(.11) / .05), l["start"] - .14, .045, -.1)
def soft(x):                                                             # 1.6kHzより上はなだらかに落とし、最低音を少し引いて、胴鳴り（260〜950Hz）を持ち上げる
    return np.stack([flt(flt(v + 1.0 * flt(v, (260, 950), "band", 1) - .30 * flt(v, 105, o=1), 1600), 3400, o=1) for v in x.T], 1)
def bus(a, b): a, b = soft(a), soft(b); return a + b * .55 + .70 * hall(b, 4.8, 1500, .03, 7) + .12 * hall(a, 2.2, 1500, .015, 8)
sfx = bus(fx.x, far.x) + amb.x; parts = [("bgm.wav", bgm), ("sfx.wav", sfx)]
if "--stems" in sys.argv:                                                # 効果音を3本に分けて書き出す（足すと sfx.wav と同じ）
    g, d = (bus(*(q - p for p, q in zip(mark[i], mark[i + 1]))) for i in (0, 1)); parts += [("sfx_grains.wav", g), ("sfx_data.wav", d), ("sfx_other.wav", sfx - g - d)]


def finish(x):
    x = np.stack([flt(x[:, c], 26, "high") for c in range(2)], 1)[:N]; f = np.ones(N); m = int(.005 * SR); f[:m] = np.linspace(0, 1, m); n = int(.45 * SR); f[-n:] = np.linspace(1, 0, n) ** 1.3
    return x * f[:, None]


out = sys.argv[1]; os.makedirs(out, exist_ok=True)
for fn, x in parts:
    y = finish(x); wavfile.write(os.path.join(out, fn), SR, y.astype(np.float32)); print(fn, len(y) / SR, "peak", round(float(np.abs(y).max()), 2), "rms", round(float(np.sqrt((y ** 2).mean())), 4))
