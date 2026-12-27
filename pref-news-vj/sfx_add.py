#!/usr/bin/env python3
"""土台の効果音（score.py の sfx_base.wav）に重ねる音: 文字入力・粒子化・データ化。土台には手を触れない。
  python3 sfx_add.py OUT_DIR   → sfx_text.wav / sfx_grains.wav / sfx_data.wav（約10秒）
時刻は画面から拾った events_kagawa.json に従う。音域は中音が中心（およそ180〜1200Hz）。
高い所は土台がすでに持っているので足さず、低い所も土台の重さを濁さないように空ける。
"""
import sys
from scipy.io import wavfile
from synth import *
from synth import HERE, T, json, os

EV = json.load(open(os.path.join(HERE, "events_kagawa.json"), encoding="utf-8")); R = np.random.default_rng(23)
nz = lambda d: R.normal(0, 1, int(d * SR))
SCALE = [hz(m) for m in (57, 60, 62, 65, 67, 69, 72, 74)]                # 220〜587Hz（ニ短調の5音）。土台の曲とぶつからない
fx, far = Bus(), Bus()


# ---------------------------------------------------------------- 音色
def thock(f, d=.07, click=.5):                                           # 深い打鍵音: 厚い樹脂のキーが底を打つ
    t = tt(d); return (np.sin(2 * np.pi * f * (t + .0006 * (1 - np.exp(-t / .004)))) * np.exp(-t / (d * .22)) + .42 * np.sin(2 * np.pi * f * 2.1 * t) * np.exp(-t / (d * .10)) + click * flt(R.normal(0, 1, len(t)), (420, 1400), "band") * np.exp(-t / .0035)) * np.minimum(1, t / .0015)
def mallet(f, d=.6): t = tt(d); return (np.sin(2 * np.pi * f * t) * np.exp(-t / (d * .25)) + .22 * np.sin(2 * np.pi * f * 3 * t) * np.exp(-t / (d * .06))) * np.minimum(1, t / .004)      # 木琴のような丸い音
def beam(f, d=.3): t = tt(d); return (sum(np.sin(2 * np.pi * f * r * t) * a * np.exp(-t / (d * q)) for r, a, q in ((1, 1, .30), (1.51, .5, .20), (2.42, .3, .12))) + .4 * flt(R.normal(0, 1, len(t)), (300, 1200), "band") * np.exp(-t / .006)) * np.minimum(1, t / .002)
def stone(f, d): t = tt(d); return (np.sin(2 * np.pi * f * (1 + .2 * np.exp(-t / .005)) * t) * .7 + flt(R.normal(0, 1, len(t)), (f * .8, min(f * 2.2, 2000)), "band") * .9) * np.exp(-t / (d * .25)) * np.minimum(1, t / .0012)
def wind(d, f0, f1, peak=.5, sharp=1.6):                                 # 帯域が f0 から f1 へ動く風
    t = tt(d); u = t / d; c = np.log2(f0) + (np.log2(f1) - np.log2(f0)) * u; w = nz(d); y = sum(flt(w, (b * .75, b * 1.35), "band") * np.exp(-((c - np.log2(b)) / .55) ** 2) / np.sqrt(b / 300) for b in (160, 270, 450, 760, 1250))
    return y * np.where(u < peak, (u / peak) ** sharp, ((1 - u) / (1 - peak + 1e-9)) ** sharp)
def crunch(t0, d, g, hi_=1500):                                          # 砕ける: 粗い塊の連なり
    n = int(d * SR); p = (R.random(n) < 260 * np.exp(-tt(d)[:n] / (d * .3)) / SR) * R.uniform(.3, 1, n); y = flt(fftconvolve(p, np.exp(-tt(.016) / .003) * R.normal(0, 1, int(.016 * SR)))[:n], (190, hi_), "band") * 3
    for s_ in (-1, 1): fx.add(np.roll(y, 310 * (s_ > 0)), t0, g, s_ * .5)
def spread(n, w):                                                        # 量の曲線 w に従って n 個の位置（0..1）を選ぶ
    w = np.maximum(np.asarray(w, float), 0); return np.interp((np.arange(n) + R.random(n)) / n, np.r_[0, np.cumsum(w) / max(w.sum(), 1e-9)], np.linspace(0, 1, len(w) + 1)) if w.sum() > 0 else np.zeros(0)


# ---------------------------------------------------------------- 文字入力
last = [-9.0]
def typed(e):
    """日本語の字送り: 深い打鍵音。毎秒16打までに間引き、わずかに揺らして、行末を低く1打"""
    near = e["t"] - last[0] < .13; last[0] = e["t"]; small = e["px"] < 35; d = e["n"] / e["cps"]; m = max(1, int(round(d * (9 if small else 16)))); g = .105 * (e["px"] / 45) ** .6 * (.55 if near else 1) * (.8 if small else 1); f = 300 * (45 / e["px"]) ** .25
    for i in range(m): fx.add(thock(f * R.uniform(.94, 1.07), .06), e["t"] + d * (i + .3 + R.uniform(-.14, .14)) / m, g * R.uniform(.55, 1), np.clip(e["pan"] * .7 + .25 * (i / m - .5), -.9, .9))
    if not small: fx.add(thock(f * .62, .13, .35), e["t"] + d + .03, g * 1.35, e["pan"] * .7)
def decode(e):
    """英数字の解読: 丸い音が毎秒20回、音階の上を跳ぶ。決まった文字の分だけ静まり、低い1打で確定"""
    n, c = e["n"], e["cps"]; d = (n + 5) / c; m = int(np.ceil(d * 20)); g = .046 * (e["px"] / 45) ** .5; t = tt(.05)
    for j in range(m):
        k = 1 - np.clip(j / 20 * c - 5, 0, n) / n; f = SCALE[R.integers(0, len(SCALE))]
        if R.random() < .82: fx.add((np.sin(2 * np.pi * f * t) + .18 * np.sin(6 * np.pi * f * t)) * np.sin(np.pi * t / .05) ** 1.2, e["t"] + j / 20, g * (.3 + .7 * k), np.clip(e["pan"] * .8 + R.normal(0, .08), -.9, .9))
    fx.add(thock(220, .12, .35), e["t"] + d, g * 2.4, e["pan"] * .8)


# ---------------------------------------------------------------- データ化
def plate(e): fx.add(wind(.26, 230, 950, .55, 1.2), e["t"] - .05, .16, e["pan"] * .6); fx.add(beam(175, .24), e["t"] + .17, .20, e["pan"] * .5)      # 白い板が滑って止まる
def dim(e):                                                              # 寸法線が両端へ伸びて止まる
    t = tt(.5); u = 1 - 2.0 ** (-10 * t / .8); p = 2 * np.pi * np.cumsum(165 + (90 + 200 * e["len"]) * u) / SR; y = (np.sin(p) + .3 * np.sin(2 * p) + .15 * np.sin(3 * p)) * np.exp(-t / .19) * np.minimum(1, t / .012)
    for s_ in (-1, 1): fx.add(y, e["t"], .075, np.clip(e["pan"] + s_ * .6, -.9, .9)); fx.add(beam(330, .14), e["t"] + .30, .11, np.clip(e["pan"] + s_ * .7 * e["len"], -.95, .95))
def assemble(e, g=1.0):                                                  # 散らばった線が揃う
    for u in R.random(34) ** 1.5: fx.add(stone(R.uniform(220, 1050), R.uniform(.025, .06)), e["t"] + .02 + u * e["len"], .085 * g * R.uniform(.4, 1), R.uniform(-.9, .9) * (1 - .6 * u))
    fx.add(beam(196, .18), e["t"] + e["len"] + .02, .17 * g)
def trace(e):                                                            # 船が端から描き上がる: 線の多い所ほど濃い筆記音
    w = np.array(e["d"]); t = tt(e["len"]); a = np.interp(t / e["len"], np.linspace(0, 1, len(w)), w); fx.add(flt(nz(e["len"]), (260, 1100), "band") * (.25 + .75 * a) * (.6 + .4 * np.sin(2 * np.pi * 13 * t) ** 2) * np.minimum(1, t / .05), e["t"], .085, -.1)
    for v in spread(70, w + .08): fx.add(stone(260 + 520 * v, .045), e["t"] + v * e["len"], .095 * R.uniform(.4, 1), -.6 + 1.2 * v)
    for i, v in enumerate(spread(7, w + .05)): far.add(mallet(SCALE[i], .5), e["t"] + v * e["len"], .070, -.6 + 1.2 * v)
def rise(e):                                                             # 仮の支えが下から組み上がる: 鉄骨
    for v in spread(20, np.array(e["d"]) + .10): (far if R.random() < .35 else fx).add(beam(R.choice([196, 220, 294, 349]) * (1 + .3 * v), R.uniform(.16, .30)), e["t"] + v * e["len"], .130 * R.uniform(.45, 1), R.uniform(-.1, .85))
def pulse(e):                                                            # 鋼棒の張力が、中央から両端へ流れる
    d = e["len"] * .62; t = tt(d); u = t / d; y = flt(2 * ((146.83 * t) % 1) - 1, (180, 900), "band") * np.sin(np.pi * u ** .5) ** 2 * (1 + .4 * np.sin(2 * np.pi * 14 * t))
    for s_ in (-1, 1): p = s_ * u * .95; i = int(e["t"] * SR); n = min(len(y), len(far.x) - i); an = (p[:n] + 1) * np.pi / 4; far.x[i:i + n, 0] += y[:n] * np.cos(an) * .115; far.x[i:i + n, 1] += y[:n] * np.sin(an) * .115
def count(e, i, end):                                                    # 数え上げ: 数字が変わるたび少しずつ高く、止まったら和音
    if end: fx.add(beam(220, .26), e["t"], .19, e["pan"] * .5); far.add(mallet(293.66, .8) + .7 * mallet(440, .8), e["t"] + .02, .085, e["pan"] * .5)
    elif i % 2 == 0: fx.add(thock(262 * 2 ** (min(i, 16) / 24), .06, .4), e["t"], .125, e["pan"] * .6)
def swipe(t0, d, g):                                                     # 帯が左から右へ走る
    for s_, dt in ((-.6, 0), (.6, d * .35)): fx.add(wind(d, 230, 950, .45, 1.2), t0 + dt, g, s_)
def reel(t0, d, g):                                                      # 日付の桁が回って止まる
    for i in range(8): fx.add(thock(330 + 34 * (i % 2), .05, .4), t0 + d * (1 - (1 - i / 8) ** .55), g * (.5 + .5 * i / 8), .5)
    fx.add(beam(220, .18), t0 + d, g * 1.4, .5)


# ---------------------------------------------------------------- 粒子化
def swarm(e, w, g, n, n_land, f_lo=200, f_hi=980, long=1.0):
    """粒の群れ: 砂と小石の流れ。速さ=量と大きさ、浮いた高さ=音の高さ、着地=丸い打音"""
    q = {k: np.array(v) for k, v in e[w].items()}; fps = e["fps"]; v = np.convolve(q["speed"], np.ones(3) / 3, "same"); v = np.minimum(v / np.percentile(v, 97), 1) ** .8; lift = q["lift"] / max(q["lift"].max(), 1e-6); d = len(v) / fps; at_ = lambda c, u: np.interp(u * (len(v) - 1), np.arange(len(v)), c)
    m = int(d * SR); x = np.arange(m) / SR * fps; E, B, p = (np.interp(x, np.arange(len(v)), c) for c in (v, .1 + .75 * v * (.4 + .6 * lift), q["pan"])); E = flt(E, 14)
    for s_ in (-1, 1):                                                   # 砂の流れ。粗い揺れをかけて粒立ちを出す
        grain = .45 + 1.1 * np.abs(flt(R.normal(0, 1, m), 40)) / .033; ns = R.normal(0, 1, m); y = sum(flt(ns, (c * .75, c * 1.35), "band") * np.exp(-((B * 3 - k) / 1.0) ** 2) / (c / 250) ** .4 for k, c in enumerate((210, 370, 640, 1080))); far.add(y * np.minimum(grain, 2.2) * E * np.clip(1 + s_ * p * 1.2, .2, 2), e["t"], g * .60, s_ * .8)
    for u in spread(n, v):
        k = float(at_(v, u)); h = float(at_(lift, u)); f = f_lo * (f_hi / f_lo) ** np.clip(h * .7 + R.normal(.15, .2), 0, 1); (far if R.random() < .4 else fx).add(stone(f, R.uniform(.025, .07) * long), e["t"] + u * d, g * R.uniform(.3, 1) * (.3 + .7 * k), np.clip(at_(q["pan"], u) + at_(q["wide"], u) * 1.6 * R.normal(0, .6), -.95, .95))
    for u in spread(n_land, q["land"]): fx.add(thock(SCALE[R.integers(2, 8)], .09, .3), e["t"] + u * d, g * .60 * R.uniform(.4, 1), np.clip(at_(q["pan"], u) + R.normal(0, .5), -.9, .9))
def suck(t1, d, g):                                                      # 吸い戻される（t1 で止まる）
    for s_ in (-1, 1): far.add(wind(d, 180, 1000, .985, 2.4), t1 - d, g, s_ * .55)
def grains(e):
    t0, k = e["t"], e["kind"]
    if k == "form":                                                      # 写真が砕け、砂になって舞い、線の上に降りて固まる
        crunch(t0, .35, .20); swarm(e, "c", .115, 360, 60); swarm(e, "s", .080, 60, 16); suck(t0 + 1.30, .75, .15); fx.add(beam(147, .35), t0 + 1.30, .22)
        for i, f in enumerate((146.83, 220.0, 293.66, 349.23)): far.add(mallet(f, 1.4), t0 + 1.30 + .035 * i, .110, (-.4, .4, -.15, .2)[i])
    if k == "burst":                                                     # 街だけが押され、遠い順に戻る
        crunch(t0, .75, .40, 900)
        for s_ in (-1, 1): far.add(wind(1.5, 780, 170, .04, 1.3), t0 + .010 * (s_ > 0), .40, s_ * .9)
        swarm(e, "c", .150, 420, 60, 170, 700); suck(t0 + 2.02, .90, .20); assemble(dict(t=t0 + 1.80, len=.22), 1.5)
    if k == "drift":                                                     # ほどける: 丸い木の音がまばらに散り、決まらないまま半分もどる
        q = e["s"]; v = np.array(q["speed"]); d = len(v) / e["fps"]; swarm(e, "s", .065, 90, 0, 200, 800, 1.5); swarm(e, "c", .070, 110, 16, 180, 700)
        for u in spread(36, v): h = np.interp(u * (len(v) - 1), np.arange(len(v)), q["lift"]) / max(q["lift"]); far.add(mallet(SCALE[int(np.clip(h * 5 + R.normal(1, 1.5), 0, 7))], R.uniform(.5, 1.0)), t0 + u * d, .085 * R.uniform(.4, 1), R.uniform(-.8, .8))


# ---------------------------------------------------------------- 並べる
def out_(name):
    """180Hzより下は土台に譲り、1.8kHzより上はなだらかに落とす"""
    global fx, far
    a, b = (np.stack([flt(flt(flt(v, 150, "high", 1), 1800), 4000, o=1) for v in x.T], 1) for x in (fx.x, far.x)); y = finish(a + b * .55 + .60 * hall(b, 3.6, 1800, .03, 7) + .12 * hall(a, 1.6, 1800, .015, 8)); fx, far = Bus(), Bus()
    wavfile.write(os.path.join(sys.argv[1], name), SR, y.astype(np.float32)); print(name, "peak", round(float(np.abs(y).max()), 2), "rms", round(float(np.sqrt((y ** 2).mean())), 4))


for e in EV:
    if e["k"] in ("type", "decode"): dict(type=typed, decode=decode)[e["k"]](e)
out_("sfx_text.wav")
for e in EV:
    if e["k"] == "grains": grains(e)
out_("sfx_grains.wav")
CN = [e for e in EV if e["k"] == "count"]
for e in EV:
    k = e["k"]
    if k in ("plate", "dim", "assemble", "trace", "rise", "pulse"): globals()[k](e)
    elif k == "count": count(e, sum(0 < e["t"] - q["t"] < .8 for q in CN), not any(0 < q["t"] - e["t"] < .2 for q in CN))
    elif k == "dash": fx.add(thock(262 * 2 ** (e["i"] / 14), .08, .35), e["t"], .190, -.1 + .02 * e["i"])
for n, e in enumerate(T["log"]): t0 = at(SC["log"][0], e["beat"]); q = .4 if e["beat"] == 12 else 1; swipe(t0, .24, .115 * q); reel(t0 + .03, .30, .095 * q)      # 年表の行（解体の一撃だけ控えめ）
t = tt(1.9); side = sum(np.sin(2 * np.pi * f * t) * a for f, a in ((146.83, .7), (220.0, .8), (293.66, .6), (440.0, .2))) * np.minimum(1, t / .14) * np.exp(-t / .48)
for q, p in ((1.4, -.8), (3.4, .8)): fx.add(side, at(SC["split"][0], q), .105, p)      # 争点: 左右に同じ波形を置く
out_("sfx_data.wav")
