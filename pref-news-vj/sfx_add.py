#!/usr/bin/env python3
"""土台の効果音（score.py の sfx_base.wav）に重ねる音: 文字入力・点線・粒子化・データ化。土台には手を触れない。
  python3 sfx_add.py OUT_DIR   → sfx_text.wav / sfx_line.wav / sfx_grains.wav / sfx_data.wav（約10秒）
時刻は画面から拾った events_kagawa.json に従う。
文字入力と点線は「物の鳴り」: 音程の合わない複数の響き＋雑音＋低い胴＋部屋の響き（tap / settle）。純音や音階を並べると安っぽく聞こえるので使わない。
粒子化とデータ化は操作画面の電子音。どの音も同じ部品でできている: 一瞬の接点音（tick）→ 約25ミリ秒おくれて、音程が落ちて止まる短い電子音（bip）。
締めの音（confirm）だけ、低い1打と、澄んだ音の伸びがつく。高い接点音は、中音の本体より 11dB ほど小さくする（高音が耳に立たない比率）。
"""
import sys
from scipy.io import wavfile
from synth import *
from synth import EP, HERE, T, json, os

EV = json.load(open(os.path.join(HERE, f"events_{EP}.json"), encoding="utf-8")); R = np.random.default_rng(23)
nz = lambda d: R.normal(0, 1, int(d * SR))
SCALE = [hz(m) for m in (62, 65, 67, 69, 72, 74, 77, 79)]                # 294〜784Hz（ニ短調の5音）。土台の曲とぶつからない
TICK = .62                                                               # 接点音の大きさ（本体=1）
fx, far = Bus(), Bus()


# ---------------------------------------------------------------- 音色
def put(y, s, t, g=1.0):
    i = int(t * SR); y[i:i + len(s)] += s[: len(y) - i] * g; return y
def crush(x, k): return np.repeat(x[::k], k)[: len(x)]                   # 標本を間引いて、荒い電子音にする
def tick(d=.034, lo=2200, hi_=10000): t = tt(d); return flt(R.normal(0, 1, len(t)), (lo, hi_), "band") * np.minimum(1, t / .0015) * np.exp(-t / .007)
def bip(f, d=.034, fall=1.42, edge=1.5):                                 # 短い電子音: 高い所から f へ落ちて、すぱっと切れる
    t = tt(d); p = 2 * np.pi * np.cumsum(f * (1 + (fall - 1) * np.exp(-t / .006))) / SR; return np.tanh(edge * np.sin(p)) / np.tanh(edge) * np.sin(np.pi * t / d) ** .6
def key(f=560, hi=1.0, d=.034): y = np.zeros(int(.085 * SR)); put(y, tick(), 0, TICK * hi); return put(y, bip(f, d), .012)
def tone(f, d, tau=.35, a=.02, vib=0.0): t = tt(d); return np.sin(2 * np.pi * f * t + vib * np.sin(2 * np.pi * 5.2 * t)) * np.minimum(1, t / a) * np.exp(-t / tau)
def confirm(f=349.23, hold=.6, low=1.0):                                 # 確定: 接点音 → 本体 → 低い1打 → 澄んだ音が伸びる
    y = np.zeros(int((.10 + hold) * SR)); t = tt(.09); put(y, tick(.045), 0, TICK * 1.1); put(y, bip(f, .046, 1.25, 2.0), .008, 1.1)
    put(y, np.sin(2 * np.pi * (146.83 * t + 1.1 * (1 - np.exp(-t / .012)))) * np.sin(np.pi * t / .09) ** .7, .026, .62 * low); return put(y, tone(f, hold, hold * .42), .045, .16)
def sweep(d, f0, f1, peak=.7):                                           # 帯域が f0 から f1 へ動く走査音。先端だけ細く鳴る
    t = tt(d); u = t / d; c = np.log2(f0) + (np.log2(f1) - np.log2(f0)) * u; w = nz(d); y = sum(flt(w, (b * .78, b * 1.28), "band") * np.exp(-((c - np.log2(b)) / .42) ** 2) / np.sqrt(b / 300) for b in (300, 490, 800, 1300, 2100, 3400))
    y += .22 * np.sin(2 * np.pi * np.cumsum(2 ** c) / SR); return y * np.where(u < peak, (u / peak) ** 1.5, ((1 - u) / (1 - peak + 1e-9)) ** 1.2)
def glitch(t0, d, g, step=.020, hi_=5000):                               # 信号の乱れ: 細かく切れる荒い雑音と、音程のある断片
    n = int(d * SR); m = int(np.ceil(d / step)); e = np.exp(-np.arange(n) / SR / (d * .42))
    for s_ in (-1, 1):
        on = np.repeat((R.random(m) < .62) * R.uniform(.3, 1, m), int(step * SR))[:n]; fr = np.repeat(R.choice(SCALE, m) * R.choice([1, 1, 2], m), int(step * SR))[:n]
        on, fr = np.pad(on, (0, n - len(on))), np.pad(fr, (0, n - len(fr)), "edge"); y = .55 * flt(crush(R.normal(0, 1, n), 5), (350, hi_), "band") + .50 * np.sign(np.sin(2 * np.pi * np.cumsum(fr) / SR)); fx.add(flt(y * flt(on, 600, o=1) * e, hi_), t0 + .004 * (s_ > 0), g, s_ * .75)
def sub(f, d, a=.02): t = tt(d); return np.sin(2 * np.pi * f * t + .35 * np.sin(4 * np.pi * f * t)) * np.minimum(1, t / a) * np.sin(np.pi * np.minimum(1, .5 + t / d / 2)) ** .7
def spread(n, w):                                                        # 量の曲線 w に従って n 個の位置（0..1）を選ぶ
    w = np.maximum(np.asarray(w, float), 0); return np.interp((np.arange(n) + R.random(n)) / n, np.r_[0, np.cumsum(w) / max(w.sum(), 1e-9)], np.linspace(0, 1, len(w) + 1)) if w.sum() > 0 else np.zeros(0)


# ---------------------------------------------------------------- 文字入力と点線: 物の鳴り
Q = np.random.default_rng(41); qn = lambda n: Q.normal(0, 1, n)
R.bit_generator.state = {'bit_generator': 'PCG64', 'state': {'state': 307210795805906066076672986490455696260, 'inc': 18438579778062455872196599375400725907}, 'has_uint32': 1, 'uinteger': 546496137}      # 粒子化・データ化の乱数の始点（v6 で決まった音をそのまま保つ）


def modes(n, fs, amps, taus, rise_=.003, ph=6.28):                              # 音程の合わない響きの束
    t = np.arange(n) / SR; return sum(a * np.sin(2 * np.pi * f * t + Q.uniform(0, ph)) * np.exp(-t / k) for f, a, k in zip(fs, amps, taus)) * np.minimum(1, t / rise_)
def tap(t0, g, pan=0.0, w=.5, air=1.0, dist=0.0):
    """厚い操作盤を1回押す音。w=重さ（0..1、低い胴の量と長さ） air=接点の明るさ dist=遠さ（0..1、暗く、響きだけになる）"""
    n = int(.16 * SR); t = np.arange(n) / SR; f = Q.uniform(515, 580) * (1 - .14 * w); lp = lambda x: flt(x, 9000 * (.10 ** dist)) if dist else x; late = np.maximum(0, t - .011)
    body, thud, q = np.zeros(n), np.zeros(n), int(.011 * SR); body[q:] = modes(n - q, f * np.array([1, 1.387, 1.62, 2.71]), (1, .88, .30, .08), (.013 + .006 * w, .011 + .004 * w, .008, .005)); thud[q:] = modes(n - q, (172, 251), (1, .4), (.024 + .020 * w, .016), .006) * (.10 + .55 * w)
    near, away = g * (1 - .75 * dist), g * (.16 + .75 * dist); core = lp(body * .80 + thud * .75); fx.add(core, t0, near, pan); far.add(core, t0, away, pan)
    for s_ in (-1, 1):                                                   # 雑音は左右で別のもの。広がりと、毎回ちがう手触りになる
        k = lp(flt(qn(n), (2300, 9000), "band") * (np.exp(-t / .0045) + .30 * np.exp(-late / .010) * (t > .011)) * np.minimum(1, t / .001) * .52 * air + flt(qn(n), (330, 1150), "band") * np.exp(-late / .012) * (t > .009) * .95)
        fx.add(k, t0, near * .8, np.clip(pan + s_ * .55, -1, 1)); far.add(k, t0, away * .8, np.clip(pan + s_ * .8, -1, 1))
def grit(t0, g, pan, hi_=1.0):                                           # 1字ぶんの、ごく小さな擦れ
    n = int(.022 * SR); t = np.arange(n) / SR; f = Q.uniform(620, 1500) * hi_; y = modes(n, (f, f * 1.53, f * 2.17), (1, .6, .35), (.004, .003, .002), .0008) * .6 + flt(qn(n), (700, 4200), "band") * np.exp(-t / .004) * .8; (far if Q.random() < .35 else fx).add(y, t0, g, pan)
def settle(t0, g, pan=0.0, d=1.8):                                       # 文が置かれる: 低い一押しと、あとから滲む余韻（立ち上がりが遅いので、電子音に聞こえない）
    n = int(.22 * SR); t = np.arange(n) / SR; fx.add(modes(n, (147, 196, 311), (1, .45, .22), (.050, .034, .020), .007) + flt(qn(n), (200, 620), "band") * np.exp(-t / .026) * .7, t0, g, pan)
    t = tt(d); a = (1 - np.exp(-t / .09)) * np.exp(-t / (d * .30)) * np.minimum(1, (d - t) / .2)
    for s_ in (-1, 1): far.add(sum(v * np.sin(2 * np.pi * f * (1 + s_ * c) * t + Q.uniform(0, 6.28)) for f, v, c in ((293.66, 1, .0016), (440.0, .55, .0021), (587.33, .16, .0027))) * a + flt(qn(len(t)), (500, 1500), "band") * a * .5, t0 + .02, g * .15, s_ * .75)


def phrases(ev):                                                         # 続けて出る文字をひとまとまりにする
    out = []
    for e in sorted(ev, key=lambda e: e["t"]):
        z = e["t"] + (e["n"] + (5 if e["k"] == "decode" else 0)) / e["cps"]
        if out and e["t"] < out[-1]["z"] + .16: out[-1]["ev"].append(e); out[-1]["z"] = max(z, out[-1]["z"])
        else: out.append(dict(t=e["t"], z=z, ev=[e]))
    return out
def typing(p, soft=1.0):
    """ひとまとまりの字送り。頭に重い1打、途中は間隔の揃わない軽い打音、字ごとに小さな擦れ、終わりに置く音"""
    big = max(e["px"] * (1 if e["k"] == "type" else .62) for e in p["ev"]); w = float(np.clip((big - 26) / 60, .15, 1)); d = p["z"] - p["t"]; pan = float(np.average([e["pan"] for e in p["ev"]], weights=[e["px"] for e in p["ev"]])) * .55; g = .135 * (.55 + .45 * w)
    tap(p["t"], g * 1.25 * soft, pan, w, 1.0); u, i = p["t"], 0
    while True:                                                          # 頭ほど詰まり、後ろほど開く
        u += Q.uniform(.075, .125) * (1 + .5 * (u - p["t"]) / max(d, .2)); i += 1
        if u > p["z"] - .06: break
        if Q.random() < .85: tap(u, g * Q.uniform(.44, .72) * (1.15 if i % 3 == 0 else 1), np.clip(pan + .30 * (u - p["t"]) / max(d, .2) - .12, -.8, .8), w * Q.uniform(.15, .45), Q.uniform(.6, 1))
    for e in p["ev"]:
        for c in range(0, e["n"], 1 if e["n"] < 14 else 2): grit(e["t"] + (c + Q.uniform(.1, .9)) / e["cps"], g * Q.uniform(.10, .24) * (.7 if e["px"] < 32 else 1), np.clip(e["pan"] * .8 + Q.normal(0, .18), -.95, .95), 1.35 if e["k"] == "decode" else 1)
    if big > 40: settle(p["z"] + .015, g * (.75 + .35 * w), pan)
    elif d > .12: tap(p["z"], g * .55, pan, w * .8, .5)


def court_line(ds, t1):
    """地図を渡って裁判所へ届く点線。遠くで始まり、暗い唸りを引きながら近づいて、t1 で重く閉じる。音程は動かさない"""
    t0 = ds[0]; a = t0 - .16; d = t1 - .035 - a; t = tt(d); u = t / d; g = sum(np.exp(-((t - (q - a)) / .021) ** 2) for q in ds)
    for s_ in (-1, 1):                                                   # 唸り: 点が通るたびにわずかに開く。届く直前で切る
        s = sum(2 * ((f * (1 + s_ * .0018) * t + p) % 1) - 1 for f, p in ((73.42, .1), (110.0, .4), (146.83, .7))) / 3; s = flt(s, 260) * (1 - u) + flt(s, 620) * u + flt(qn(len(t)), (240, 900), "band") * .30 * u
        s = s * (.35 + .65 * np.minimum(g, 1.2)) * u ** 1.4 * np.minimum(1, (d - t) / .030); fx.add(s, a, .42, s_ * .7); far.add(s, a, .20, s_ * .9)
    for i, q in enumerate(ds):
        v = (q - t0) / (ds[-1] - t0); p = -.18 + .36 * v
        if i % 3 == 0: tap(q, .230 + .070 * v, p, .35 + .35 * v, .6 + .4 * v, .50 * (1 - v) ** 1.2)
        else: grit(q, .075 + .035 * v, p + Q.normal(0, .15), .8)
    n = int(1.2 * SR); t = np.arange(n) / SR                              # 届く: 石の床に重い木を置く。長い響き
    hit = modes(n, (73.42, 98, 157, 211, 318, 467), (.75, .75, .68, .48, .30, .16), (.19, .15, .105, .075, .048, .028), .006, 0) + flt(qn(n), (160, 900), "band") * np.exp(-t / .022) * .8; fx.add(hit, t1, .150, .05); far.add(hit, t1, .185, .05)
    tap(t1 - .012, .30, .05, 1.0, .9); tap(t1 + .105, .13, .10, .7, .5); settle(t1 + .02, .22, .05, 3.0)


# ---------------------------------------------------------------- データ化
def plate(e): fx.add(sweep(.24, 420, 2600, .75), e["t"] - .04, .17, e["pan"] * .6); fx.add(confirm(392.0, .6), e["t"] + .17, .20, e["pan"] * .5)      # 白い板が走って確定
def dim(e):                                                              # 寸法線が両端へ伸びて止まる
    t = tt(.32); u = 1 - 2.0 ** (-10 * t / .8); p = 2 * np.pi * np.cumsum(220 + (110 + 330 * e["len"]) * u) / SR; y = np.sin(p + .9 * np.sin(2 * p)) * np.minimum(1, t / .01) * (.35 + .65 * (np.sin(2 * np.pi * 28 * t) > 0)) * (1 - t / .32) ** .5; y = flt(y, 2600)
    for s_ in (-1, 1): fx.add(y, e["t"], .070, np.clip(e["pan"] + s_ * .6, -.9, .9)); fx.add(key(523.25), e["t"] + .30, .11, np.clip(e["pan"] + s_ * .7 * e["len"], -.95, .95))
def assemble(e, g=1.0):                                                  # 散らばった線が揃う: 細かい接点音が集まって確定
    for u in np.sort(R.random(16)) ** 1.4: fx.add(key(SCALE[R.integers(2, 8)], .8, .022), e["t"] + u * e["len"], .070 * g * R.uniform(.4, 1), R.uniform(-.9, .9) * (1 - .7 * u))
    fx.add(confirm(293.66, .5), e["t"] + e["len"] + .01, .17 * g)
def trace(e):                                                            # 船が端から描き上がる: 走査の音が左から右へ。線の多い所ほど濃い
    w = np.array(e["d"]); L_ = e["len"]; t = tt(L_); a = np.interp(t / L_, np.linspace(0, 1, len(w)), w); gate = .45 + .55 * (np.sin(2 * np.pi * 17.07 * t) > -.2)
    y = np.sin(2 * np.pi * np.cumsum(293.66 * 2 ** (t / L_)) / SR + 1.2 * a * np.sin(2 * np.pi * 146.83 * t)) * .7 + .35 * flt(crush(nz(L_), 6), (500, 2600), "band"); fx.add(flt(y * flt(gate, 400, o=1) * (.25 + .75 * a) * np.minimum(1, t / .04) * np.minimum(1, (L_ - t) / .05), 3000), e["t"], .080, -.1)
    for i, v in enumerate(spread(14, w + .08)): fx.add(key(SCALE[min(7, i // 2)], .9), e["t"] + v * L_, .085 * R.uniform(.6, 1), -.6 + 1.2 * v)
    fx.add(confirm(440.0, .9), e["t"] + L_, .19)
def rise(e):                                                             # 仮の支えが下から組み上がる: 段を上る接点音
    for i, v in enumerate(spread(18, np.array(e["d"]) + .10)): (far if i % 3 == 2 else fx).add(key(SCALE[min(7, i * 8 // 18)] * .75, 1, .040), e["t"] + v * e["len"], .125 * R.uniform(.6, 1), R.uniform(-.1, .85))
    fx.add(confirm(293.66, .7), e["t"] + e["len"], .17, .4)
def pulse(e):                                                            # 鋼棒の張力が、中央から両端へ流れる電気の唸り
    d = e["len"] * .62; t = tt(d); u = t / d; y = flt(np.sin(2 * np.pi * 220 * t + (1.2 + 1.6 * np.sin(np.pi * u)) * np.sin(2 * np.pi * 110 * t)) + .3 * crush(np.sin(2 * np.pi * 440 * t), 9), 2400) * np.sin(np.pi * u ** .5) ** 2 * (.7 + .3 * (np.sin(2 * np.pi * 17.07 * t) > 0))
    for s_ in (-1, 1): p = s_ * u * .95; i = int(e["t"] * SR); n = min(len(y), len(far.x) - i); an = (p[:n] + 1) * np.pi / 4; far.x[i:i + n, 0] += y[:n] * np.cos(an) * .085; far.x[i:i + n, 1] += y[:n] * np.sin(an) * .085
def count(e, i, end):                                                    # 数え上げ: 数字が変わるたび少しずつ高く、止まったら確定
    if end: fx.add(confirm(440.0, 1.0), e["t"], .21, e["pan"] * .5); far.add(tone(293.66, 1.0), e["t"] + .04, .060, e["pan"] * .5)
    elif i % 2 == 0: fx.add(key(392 * 2 ** (min(i, 16) / 20), .9, .028), e["t"], .115, e["pan"] * .6)
def swipe(t0, d, g):                                                     # 帯が左から右へ走る
    for s_, dt in ((-.6, 0), (.6, d * .35)): fx.add(sweep(d, 380, 2400, .7), t0 + dt, g, s_)
def reel(t0, d, g):                                                      # 日付の桁が回って止まる
    for i in range(7): fx.add(key((523.25, 587.33)[i % 2], .8, .026), t0 + d * (1 - (1 - i / 7) ** .55), g * (.45 + .4 * i / 7), .5)
    fx.add(confirm(392.0, .6), t0 + d, g * 1.7, .4)


# ---------------------------------------------------------------- 粒子化
def swarm(e, w, g, n, n_land, lo=1, hi_=7, long=1.0):
    """粒の群れ: 粒ひとつが短い電子音。速さ=数と大きさ、浮いた高さ=音階の高さ、着地=接点音つきの1打。下に、荒い信号の流れ"""
    q = {k: np.array(v) for k, v in e[w].items()}; fps = e["fps"]; v = np.convolve(q["speed"], np.ones(3) / 3, "same"); v = np.minimum(v / np.percentile(v, 97), 1) ** .8; lift = q["lift"] / max(q["lift"].max(), 1e-6); d = len(v) / fps; at_ = lambda c, u: np.interp(u * (len(v) - 1), np.arange(len(v)), c)
    m = int(d * SR); x = np.arange(m) / SR * fps; E, H_, p = (np.interp(x, np.arange(len(v)), c) for c in (v, lift, q["pan"])); E = flt(E, 14)
    for s_ in (-1, 1):                                                   # 流れ: 間引いた雑音を、毎秒34コマで明滅させる
        gate = np.repeat(R.uniform(.15, 1, int(d * 34.13) + 2), int(SR / 34.13))[:m]; gate = np.pad(gate, (0, m - len(gate))); ns = crush(R.normal(0, 1, m), 7); y = flt(ns, (260, 900), "band") * (1 - .6 * H_) + flt(ns, (800, 2600), "band") * .8 * H_
        far.add(y * flt(gate, 300, o=1) * E * np.clip(1 + s_ * p * 1.2, .2, 2), e["t"], g * .55, s_ * .8)
    for u in spread(n, v):
        k = float(at_(v, u)); h = float(at_(lift, u)); f = SCALE[int(np.clip(round(lo + (hi_ - lo) * h * .8 + R.normal(.6, 1.2)), 0, 7))] * (2 if R.random() < .10 else 1)
        (far if R.random() < .4 else fx).add(bip(f, R.uniform(.018, .045) * long, R.choice([1.0, 1.25]), 1.2), e["t"] + u * d, g * R.uniform(.3, 1) * (.3 + .7 * k), np.clip(at_(q["pan"], u) + at_(q["wide"], u) * 1.6 * R.normal(0, .6), -.95, .95))
    for u in spread(n_land, q["land"]): fx.add(key(SCALE[R.integers(1, 7)], 1), e["t"] + u * d, g * .85 * R.uniform(.4, 1), np.clip(at_(q["pan"], u) + R.normal(0, .5), -.9, .9))
def suck(t1, d, g):                                                      # 吸い戻される（t1 で止まる）
    for s_ in (-1, 1): far.add(sweep(d, 240, 2200, .985), t1 - d, g, s_ * .55)
def grains(e):
    t0, k = e["t"], e["kind"]
    if k == "form":                                                      # 写真の信号が乱れて粒になり、舞って、線の上で確定する
        glitch(t0, .34, .20); fx.add(sub(73.42, .55), t0, .20); swarm(e, "c", .100, 210, 26); swarm(e, "s", .070, 40, 8); suck(t0 + 1.30, .80, .16); fx.add(confirm(293.66, 1.4), t0 + 1.30, .26)
        for i, f in enumerate((293.66, 440.0, 698.46)): far.add(tone(f, 1.5, .5), t0 + 1.34 + .06 * i, .060, (-.4, .4, 0)[i])
    if k == "burst":                                                     # 街だけが押され、遠い順に戻る
        glitch(t0, .60, .28, .028, 2400)
        for s_ in (-1, 1): far.add(sweep(1.3, 1700, 230, .05), t0 + .010 * (s_ > 0), .30, s_ * .9)
        swarm(e, "c", .130, 240, 26, 0, 5); suck(t0 + 2.02, .90, .20); assemble(dict(t=t0 + 1.80, len=.22), 1.4)
    if k == "drift":                                                     # ほどける: 澄んだ電子音がまばらに離れ、決まらないまま半分もどる
        q = e["s"]; v = np.array(q["speed"]); d = len(v) / e["fps"]; swarm(e, "s", .060, 60, 0, 1, 6, 1.6); swarm(e, "c", .060, 60, 8, 0, 5)
        for u in spread(26, v): h = np.interp(u * (len(v) - 1), np.arange(len(v)), q["lift"]) / max(q["lift"]); f = SCALE[int(np.clip(h * 5 + R.normal(1, 1.5), 0, 7))]; p = R.uniform(-.8, .8); far.add(tone(f, .9, .22, .006), t0 + u * d, .070 * R.uniform(.4, 1), p); fx.add(tick(), t0 + u * d, .014, p)


# ---------------------------------------------------------------- 並べる
def out_(name, room=0.0):                                                # room: すぐ近くの壁の返り。乾いた音を画面の空間に置く
    global fx, far
    a, b = (np.stack([flt(flt(v, 90, "high", 1), 9000, o=1) for v in x.T], 1) for x in (fx.x, far.x)); y = finish(a + b * .60 + .50 * hall(b, 3.2, 2600, .03, 7) + .10 * hall(a, 1.4, 2600, .015, 8) + (room * hall(a + .5 * b, .42, 3800, .007, 9) if room else 0)); fx, far = Bus(), Bus()
    wavfile.write(os.path.join(sys.argv[1], name), SR, y.astype(np.float32)); print(name, "peak", round(float(np.abs(y).max()), 2), "rms", round(float(np.sqrt((y ** 2).mean())), 4))


if __name__ == "__main__":
    DASH, LAND = [e["t"] for e in EV if e["k"] == "dash"], at(SC["court"][0]) + 1.75
    for p in phrases([e for e in EV if e["k"] in ("type", "decode")]):
        if any(abs(p["t"] - at(SC["split"][0], q)) < .01 for q in (1.4, 3.4)): Q.bit_generator.state = np.random.default_rng(77).bit_generator.state      # 争点の左右は、同じ打ち方・同じ大きさにする
        typing(p, .55 if abs(p["t"] - LAND) < .05 else 1)      # 点線が届く瞬間は、その音に譲る
    out_("sfx_text.wav", .30)
    court_line(DASH, LAND); out_("sfx_line.wav", .30)
    for e in EV:
        if e["k"] == "grains": grains(e)
    out_("sfx_grains.wav")
    CN = [e for e in EV if e["k"] == "count"]
    for e in EV:
        k = e["k"]
        if k in ("plate", "dim", "assemble", "trace", "rise", "pulse"): globals()[k](e)
        elif k == "count": count(e, sum(0 < e["t"] - q["t"] < .8 for q in CN), not any(0 < q["t"] - e["t"] < .2 for q in CN))
        elif k == "dash": key(349.23, .9)                               # 点線は court_line が鳴らす。ここでは乱数だけ進めて、あとの音を v6 と同じに保つ
    confirm(440.0, .8)
    for n, e in enumerate(T["log"]): t0 = at(SC["log"][0], e["beat"]); q = .4 if e["beat"] == 12 else 1; swipe(t0, .24, .115 * q); reel(t0 + .03, .30, .100 * q)      # 年表の行（解体の一撃だけ控えめ）
    lamp = np.zeros(int(1.9 * SR)); put(lamp, confirm(293.66, 1.7), 0, 1.0); put(lamp, tone(440.0, 1.7, .5), .06, .10)
    for q, p in ((1.4, -.8), (3.4, .8)): fx.add(lamp, at(SC["split"][0], q), .200, p)      # 争点: 左右に同じ波形を置く
    out_("sfx_data.wav")
