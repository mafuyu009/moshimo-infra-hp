"""Synthesises the soundtrack from timeline.json: score, effects and the narration's machine treatment. No samples, no existing music.
Usage: audio.py out.wav [folder with the narration takes from voice.py] [folder for separate voice, music and effects tracks]"""
import json, os, subprocess, sys
import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve
HERE = os.path.dirname(os.path.abspath(__file__)); T = json.load(open(f'{HERE}/timeline.json')); OUT = sys.argv[1]
SR = 48000; N = int(T['duration'] * SR); rng = np.random.default_rng(7); B = T['beat']; d = T['duration']
BUS = {k: (np.zeros((2, N + SR * 6)), np.zeros((2, N + SR * 6))) for k in ('fx', 'comms', 'music', 'voice')}; bus = 'fx'            # dry and reverb send of each
t_ = lambda d: np.arange(int(d * SR)) / SR
def filt(x, lo=None, hi=None, o=2):
    if lo: x = sosfilt(butter(o, lo, 'highpass', fs=SR, output='sos'), x)
    if hi: x = sosfilt(butter(o, hi, 'lowpass', fs=SR, output='sos'), x)
    return x
def put(x, at, g=1., pan=0., rev=.25):
    dry, wet = BUS[bus]; i = int(max(0, at) * SR); x = x[:dry.shape[1] - i] * g; a = (pan + 1) * np.pi / 4
    for c, k in enumerate((np.cos(a), np.sin(a))): dry[c, i:i + len(x)] += x * k * 1.2; wet[c, i:i + len(x)] += x * k * rev
soft = lambda x, ms=4: x * np.minimum(1, np.arange(len(x)) / (ms * SR / 1000)) * np.minimum(1, np.arange(len(x))[::-1] / (.01 * SR))
hz = lambda m: 440 * 2 ** ((m - 69) / 12)
noise = lambda d: rng.standard_normal(int(d * SR))
def drum(f=52, d=1.1, drop=2.4, bite=.25): t = t_(d); p = 2 * np.pi * np.cumsum(f * (1 + drop * np.exp(-t * 32))) / SR; return soft((np.sin(p) + .3 * np.sin(1.58 * p) * np.exp(-t * 9)) * np.exp(-t * 4.2) + bite * filt(noise(d), 200, 2200) * np.exp(-t * 60), 3)
def wood(f=900, d=.3): t = t_(d); return soft(sum(a * np.sin(2 * np.pi * f * r * t) * np.exp(-t * k) for r, a, k in ((1, 1, 26), (2.71, .5, 44), (5.1, .25, 80))) + .4 * filt(noise(d), 1500, 7000) * np.exp(-t * 170), 1)
def tick(f=3200): t = t_(.03); return soft(np.sin(2 * np.pi * f * t) * np.exp(-t * 240) + .3 * filt(noise(.03), 4000) * np.exp(-t * 400), .5)
def ping(f, d=1.6): t = t_(d); return soft(sum(a * np.sin(2 * np.pi * f * r * t) * np.exp(-t * k) for r, a, k in ((1, 1, 3), (2.0, .35, 5), (3.01, .15, 9))), 2)
def pluck(f, d=2.2):                                      # string, Karplus-Strong
    n = int(SR / f); buf = filt(rng.uniform(-1, 1, n), None, 5200); y = np.zeros(int(d * SR)); y[:n] = buf
    for k in range(n, len(y), n): p = y[k - n:k]; q = .996 * (.62 * p + .38 * np.roll(p, 1)); y[k:k + n] = q[:len(y) - k]
    return soft(y, 1)
def bell(f=92, d=5.5):                                    # large temple bell: uneven partials, slow beating
    t = t_(d); y = sum(a * np.sin(2 * np.pi * f * r * t + p) * np.exp(-t * k) for r, a, k, p in ((1, 1, .42, 0), (1.012, .8, .42, 1), (1.98, .75, .8, 0), (2.42, .5, 1.1, 2), (2.99, .42, 1.5, 0), (4.17, .3, 2.2, 1), (5.43, .2, 3.4, 0), (6.8, .12, 5, 0)))
    return soft(y + .5 * filt(noise(d), 150, 1400) * np.exp(-t * 38), 5)
def sweep(d, f0, f1, shape, q=.7):                        # moving band of noise, block by block
    x, y, H = noise(d + .1), np.zeros(int((d + .1) * SR)), 1024; w = np.hanning(2 * H)
    for k in range(0, len(x) - 2 * H, H): c = f0 * (f1 / f0) ** (k / len(x)); F = np.fft.rfftfreq(2 * H, 1 / SR); S = np.fft.rfft(x[k:k + 2 * H] * w); y[k:k + 2 * H] += np.fft.irfft(S * np.exp(-(np.log2(np.maximum(F, 1) / c) / q) ** 2))
    y = y[:int(d * SR)]; return y * shape(np.linspace(0, 1, len(y)))
def tone(d, f0, f1, shape): x = np.linspace(0, 1, int(d * SR)); p = 2 * np.pi * np.cumsum(f0 * (f1 / f0) ** x) / SR; return (np.sin(p) + .4 * np.sin(2 * p) + .2 * np.sin(3.003 * p)) * shape(x)
def decode(at, n=9, f=2900, g=.05, pan=-.3):
    for i in range(n): put(tick(f * (1 + .25 * rng.random())), at + i * .034 + .006 * rng.random(), g * (.6 + .4 * rng.random()), pan + .4 * rng.random(), .15)

# 01 locate
put(drum(44, 1.5, 2.), 0, .42); put(sweep(1.9, 260, 900, lambda x: np.sin(np.pi * x) ** 1.4), 0, .16, -.2); decode(.02, 16)
for k in range(9): put(tick(1500 + 90 * k), .7 + 1.12 * (k / 9) ** .8, .06, .2)
put(drum(46, 1.4), T['lock'], .62); put(ping(hz(86)), T['lock'], .13, .2, .6); put(ping(hz(93)), T['lock'] + .09, .09, -.2, .6); decode(T['lock'] + .05, 12, 3600)
L = T['land'] - T['lock']; put(sweep(L, 180, 3800, lambda x: x ** 1.7 * (1 - np.maximum(0, x - .95) * 20)), T['lock'], .55, 0, .3); put(tone(L, hz(38), hz(62), lambda x: x ** 2.2 * np.minimum(1, (1 - x) * 25)), T['lock'], .07, 0, .4)
put(drum(40, 2., 2.8, .4), T['land'], .85, 0, .5); put(sweep(1.1, 2600, 200, lambda x: (1 - x) ** 3), T['land'], .22, 0, .5); put(pluck(hz(50)), T['land'], .30, -.1, .5); put(pluck(hz(57)), T['land'] + B, .22, .2, .5); put(pluck(hz(58)), T['land'] + 2 * B, .22, .1, .5); put(pluck(hz(57)), T['land'] + 3 * B, .18, -.2, .5); decode(T['land'] + .3, 12)
# 02 plan
for i, m in enumerate((62, 63, 67, 69)): a = T['plan'] + .2 + i * .3125; put(wood(hz(m + 12), .35), a, .30, -.3 + .2 * i, .35); put(drum(70, .4, 1.5), a, .22); decode(a + .12, 5, 3300, .04, .3)
put(tone(.9, hz(50), hz(69), lambda x: np.sin(np.pi * x) ** 2), T['plan'] + 1.25, .06, .2, .5); put(ping(hz(81)), T['plan'] + 2.05, .10, .3, .6)
# 03 height: a tone that climbs with the scan line, one knock every ten metres
io = lambda a, b, x: (lambda k: np.where(k < .5, 4 * k ** 3, 1 - (2 - 2 * k) ** 3 / 2))(np.clip((x - a) / (b - a), 0, 1)); x = np.arange(T['scan'], T['top'] + .02, .002); y = 2.2 + 55.3 * io(T['scan'] - .3, T['top'], x)
s = t_(T['top'] - T['scan']); f = hz(38) * 2 ** (np.interp(s + T['scan'], x, y) / 56 * 2.6); p = 2 * np.pi * np.cumsum(f) / SR; put(soft((np.sin(p) + .5 * np.sin(2 * p) + .25 * np.sin(3.01 * p)) * (.35 + .65 * s / s[-1]), 30), T['scan'], .085, 0, .4)
for m in range(10, 60, 10): put(ping(hz(62 + m // 10 * 3), .5), x[np.searchsorted(y, 1.2 + m)] if y[-1] > 1.2 + m else T['top'], .08, .4, .4)
put(drum(44, 1.4), T['scan'], .5); put(drum(48, 1.4), T['top'], .62); put(ping(hz(86), 2), T['top'], .13, .1, .7); decode(T['top'] + .5, 12)
# 04 floors: wooden clappers lifting apart, then dropping home
for i in range(5, -1, -1): put(wood(1050 + 130 * i, .4), T['floors'] + .1 + (5 - i) * .13, .34, (-1) ** i * .35, .5)
put(sweep(.9, 300, 1500, lambda x: np.sin(np.pi * x) ** 2), T['floors'], .2); decode(T['floors'] + .4, 14)
for i in range(6): a = T['restack'] + i * .09 + .11; put(wood(520 + 40 * i, .3), a, .36, (-1) ** i * .2, .3); put(drum(62 - 2 * i, .5, 1.4, .3), a, .30)
# 05 pillar
put(drum(36, 2.4, 1.2, .1), T['pillar'], .5, 0, .6)
for k, m in enumerate((50, 57, 62, 63, 62, 57)): put(pluck(hz(m), 2.6), T['pillar'] + k * B * .75 + (.02 if k else 0), .32 if k else .4, (-1) ** k * .2, .7)
decode(T['pillar'] + .3, 14)
for k in (0, .06): put(wood(700, .3), T['pillar'] + 1.72 + k, .2, .1, .5)
# 06 quake
D = T['fire'] - T['quake']; q = t_(D); env = np.clip(q / .3, 0, 1) * np.interp(q, [0, 3.1, 4.3, D], [1, 1, .2, .15]); duck = np.interp(q, [0, 1.80, 1.88, 2.6, D], [1, 1, .35, .7, .7])
put(soft((filt(noise(D), 24, 95, 3) * 3.2 * (1 + .4 * np.sin(2 * np.pi * 3.7 * q)) + .5 * filt(noise(D), 90, 420) * (.6 + .4 * np.sin(2 * np.pi * 5.1 * q))) * env * duck, 20), T['quake'], .50, 0, .1); put(drum(38, 2, 2.6, .5), T['quake'], .75, 0, .4)
for k in range(11): a = T['quake'] + .25 + k * .4 / (1 if k < 8 else .8); g = float(np.interp(a - T['quake'], [0, 3.1, 4.3], [1, 1, .2])); put(wood(230 + 90 * rng.random(), .35), a, .22 * g, (-1) ** k * .5, .3); put(sweep(.22, 700, 420, lambda x: np.sin(np.pi * x) * (.5 + .5 * np.sin(2 * np.pi * 17 * x)), .15), a + .1, .30 * g, (-1) ** k * -.4, .3)
put(drum(42, 2.2, 2.4, .4), T['zero'], .85, 0, .6); put(ping(hz(74), 2.4), T['zero'], .12, 0, .8); decode(T['zero'] + .45, 14)
# 07 fire
for i, b in enumerate(T['burns']):
    e = (T['burns'] + [T['rebuild']])[i + 1] - b; put(drum(50 - 2 * i, 1.2, 3., .5), b, .74, 0, .4); put(sweep(e, 1500, 240, lambda x: (1 - x) ** .9 * np.minimum(1, x * 30), 1.1), b, .42, 0, .25); put(pluck(hz((62, 63, 57, 50)[i])), b, .26, 0, .5)
    for _ in range(int(46 * e)): put(tick(1400 + 2600 * rng.random()), b + e * rng.random(), .11 * rng.random(), rng.uniform(-.7, .7), .1)
R = T['end'] - T['rebuild']
for k in range(10): put(wood(hz((62, 63, 67, 69, 70, 74, 75, 79, 81, 86)[k]), .3), T['rebuild'] + R * (k / 10) ** .85, .16 + .012 * k, (-1) ** k * .35, .45)
put(sweep(R, 400, 5200, lambda x: x ** 2.4), T['rebuild'], .28, 0, .4); put(tone(R, hz(50), hz(62), lambda x: x ** 2 * np.minimum(1, (1 - x) * 30)), T['rebuild'], .06, 0, .4)
# ending: one stroke of the bell
put(bell(), T['end'], .46, 0, .8); put(drum(40, 1.6, 1.4, .1), T['end'], .35, 0, .4)

# ---------------------------------------------------------------- score: a briefing cue in D, between ambient and heavy
bus = 'music'; S16 = B / 4
def env(n, a, r): x = np.arange(n) / SR; return np.minimum(1, x / a) * np.minimum(1, x[::-1] / r)
def saws(f, d, cut, det=.006, n=5):                       # detuned saw ensemble through a moving low-pass (cut: Hz at start, middle, end)
    m = int(d * SR); out = np.zeros((2, m)); t = np.arange(m) / SR
    for k in range(n):
        p = 2 * np.pi * f * (1 + det * (k / (n - 1) * 2 - 1)) * t + rng.uniform(0, 6.28); y = np.zeros(m); c = np.interp(np.linspace(0, 1, m), (0, .5, 1), cut)
        for h in range(1, 40):
            if f * h > max(cut) * 2.6: break
            y += np.sin(h * p) / h * 1 / (1 + (f * h / c) ** 4) ** .5
        a = (k / (n - 1)) * np.pi / 2; out += np.outer((np.cos(a), np.sin(a)), y)
    return out / n
def lay(st, at, g, rev=.4):
    dry, wet = BUS['music']; i = int(at * SR); st = st[:, :dry.shape[1] - i]; dry[:, i:i + st.shape[1]] += st * g; wet[:, i:i + st.shape[1]] += st * g * rev
# pads: each chord swells in over the last and thins out where the picture does
CH = [(0, T['land'], (38, 45, 50, 53), 420, .8), (T['land'], T['plan'], (34, 46, 50, 57), 700, .9), (T['plan'], T['scan'], (31, 43, 50, 58), 700, .85), (T['scan'], T['top'], (38, 45, 53, 57), 620, .9), (T['top'], T['floors'], (34, 46, 53, 62), 950, 1),
      (T['floors'], T['pillar'], (36, 48, 53, 57), 700, .8), (T['pillar'], T['quake'], (31, 43, 50, 58), 420, .75), (T['quake'], T['zero'], (38, 45, 51, 57), 700, 1.05), (T['zero'], T['fire'], (38, 45, 50, 53), 300, .65), (T['fire'], T['burns'][2], (34, 46, 53, 58), 1000, 1.1), (T['burns'][2], T['rebuild'], (36, 48, 55, 60), 1100, 1.1), (T['rebuild'], T['end'], (33, 45, 52, 61), 1300, 1.0), (T['end'], d, (38, 45, 54, 57, 64), 900, 1.15)]
for a, b, notes, c, g in CH:
    n = b - a + .9 if b < d else b - a; e = env(int(n * SR), .9 if a not in (T['end'], T['quake'], T['fire']) else .06, .9 if b < d else .3)
    for k, m in enumerate(notes): x = saws(hz(m), n, (c * .6, c * 1.5, c)); lay(x * e[:x.shape[1]], max(0, a - (.25 if a else 0)), .115 * g * (1.15 if k == 0 else .8), .55)
# high air: held strings far back, slow tremolo
for a, b, m in ((0, 5, 81), (5, 10, 77), (10, 13.75, 81), (13.75, 16.875, 84), (16.875, 20, 82), (24.375, 28.4375, 82), (28.4375, d, 78)):
    n = b - a + .6 if b < d else b - a; x = saws(hz(m), n, (1400, 2600, 1600), .004, 5) * env(int(n * SR), 1.0, .8); lay(x * (1 + .3 * np.sin(2 * np.pi * 5.2 * np.arange(x.shape[1]) / SR)), a, .034, 1.2)
# ostinato: muted low strings in sixteenths, opening up as the story tightens
def pulse(m, c, d=.21): t = t_(d); f = hz(m); y = sum(np.sin(2 * np.pi * f * h * t) / h / (1 + (f * h / (c * np.exp(-t * 9) + 90)) ** 4) ** .5 for h in range(1, 24)); return soft(y * np.exp(-t * 11), 3)
root = lambda at: next(c[2][0] for c in CH if c[0] <= at + 1e-6 < c[1]); PAT = (0, 12, 7, 12, 0, 12, 8, 7)
power = lambda at: float(np.interp(at, [0, T['lock'], T['land'] - .3, T['land'], T['scan'], T['top'], T['floors'], T['pillar'] - .1, T['pillar'], T['quake'] - .1, T['quake'], T['zero'] - .1, T['zero'], T['fire'] - .7, T['fire'] - .1, T['fire'], T['rebuild'], T['end'] - .05, T['end']], [.12, .25, .6, .42, .55, .85, .55, .6, .16, .32, 1, 1, 0, 0, .5, 1, 1, 1, 0]))
for k in range(int(T['end'] / S16)):
    at = k * S16; w = power(at)
    if w < .02: continue
    r0 = root(at); r0 += 12 if r0 < 36 else 0; put(pulse(r0 + PAT[k % 8], 520 + 2900 * w), at, .30 * w * (1.25 if k % 4 == 0 else .8), (.35, -.35)[k % 2], .22)
    if k % 2 == 0: put(filt(tick(4200 if k % 4 else 3300), 1800), at, .035 + .035 * w, .15, .3)
# low brass swells: weight at the turns, held back in level
def swell(notes, d, top): return sum(saws(hz(m), d, (90, top, 160), .010, 5) for m in notes) * (1 - np.exp(-t_(d) * 14)) * np.exp(-t_(d) * 1.25)
for a, notes, n, top, g in ((T['land'], (34, 41, 46), 2.4, 700, .26), (T['top'], (34, 46), 1.6, 600, .16), (T['quake'], (26, 38, 45), 2.6, 900, .34), (T['fire'], (34, 41, 46), 2.0, 1000, .32), (T['burns'][2], (36, 43, 48), 1.6, 1000, .28), (T['end'], (26, 38, 45), 2.8, 520, .26)): x = swell(notes, n, top); lay(np.tanh(x * 1.6) / 1.6, a, g, .5)
# drums
for at in [T['quake'] + B * k for k in (1.5, 2.5)] + [T['fire'] + B * k for k in (.75, 2.25, 3.25, 4)]: put(drum(58, .9, 1.8, .3), at, .30, .2 if at % 1 > .5 else -.2, .5)
for k in range(8): put(drum(66, .5, 1.4, .35), T['rebuild'] + (T['end'] - T['rebuild']) * k / 8, .07 + .03 * k, (-1) ** k * .3, .4)
for b in (0, 1, 2, 3, 4, 5, 6, 27, 28, 29, 30): put(drum(46, .8, 1.2, .04), b * B if b < 7 else T['pillar'] + (b - 27) * 2 * B * .8, .20, 0, .3)
# air above it all, and reversed-cymbal breaths into the turns
breath = np.interp(t_(d), [0, 2, 5, 10, 13.75, 17, 20, 21.8, 21.95, 24, 24.4, 27.2, 28.4, d], [.5, .7, 1, .8, 1, .8, 1.3, 1.3, .35, .7, 1.3, 1.5, 1.2, .8]); a_ = np.array([filt(noise(d), 2600, 9500) for _ in (0, 1)]) * breath * (1 + .35 * np.sin(2 * np.pi * .23 * t_(d))); lay(a_ * env(len(breath), .8, .3), 0, .0055, .6)
for at, n, g in ((T['land'], 1.8, .05), (T['quake'], 1.6, .07), (T['fire'], 1.3, .06), (T['end'], 1.2, .08)): x = np.linspace(0, 1, int(n * SR)); c = np.array([filt(noise(n), 1800, 11000)[:len(x)] for _ in (0, 1)]) * x ** 3.2 * np.minimum(1, (1 - x) * 60); lay(c, at - n, g, .5)
# a few far piano-like notes
def key(m, d=3.): t = t_(d); f = hz(m); return soft(sum(a * np.sin(2 * np.pi * f * h * (1 + .0004 * h * h) * t) * np.exp(-t * (1.1 + .75 * h)) for h, a in ((1, 1), (2, .42), (3, .2), (4, .1), (5, .05))), 3)
for at, m, p in ((T['land'] + B, 74, -.3), (T['land'] + 3 * B, 77, .3), (T['plan'] + B, 74, -.2), (T['plan'] + 3 * B, 70, .3), (T['floors'] + B, 72, -.3), (T['floors'] + 3 * B, 69, .3), (T['pillar'] + .75 * B, 74, 0), (T['pillar'] + 2.75 * B, 70, .3), (T['zero'] + 1.2, 74, -.2), (T['zero'] + 1.2 + B, 69, .2), (T['end'], 78, -.2), (T['end'] + B, 81, .2), (T['end'] + 2 * B, 76, 0)): put(key(m), at, .085, p, 1.1)

# ---------------------------------------------------------------- narration: a deep read with a machine layer tuned to the score
bus = 'voice'; TAKES = sys.argv[2] if len(sys.argv) > 2 else None; W = 1024; H = 256; win = np.hanning(W)
def stft(x): x = np.pad(x, (W, W)); return np.array([np.fft.rfft(x[i:i + W] * win) for i in range(0, len(x) - W, H)])
def istft(S, n): y = np.zeros(len(S) * H + W); [y.__setitem__(slice(i * H, i * H + W), y[i * H:i * H + W] + np.fft.irfft(s) * win) for i, s in enumerate(S)]; return y[W:W + n] / 1.5
def vocode(x, notes):                                     # the voice's spectrum imposed on a chord
    t = np.arange(len(x)) / SR; c = sum(((hz(m) * t) % 1) * 2 - 1 for m in notes) + .5 * rng.standard_normal(len(x)); V, C = np.abs(stft(x)), stft(c); k = np.hanning(9); k /= k.sum(); s = lambda M: np.apply_along_axis(np.convolve, 1, M, k, 'same')
    return istft(s(V) * C / (s(np.abs(C)) + 1e-6), len(x))
unit = lambda x: x / (np.sqrt(np.mean(x[np.abs(x) > .02 * np.abs(x).max()] ** 2)) + 1e-9)
def level(x, th=.55, ratio=3.2): e = np.sqrt(np.maximum(1e-9, fftconvolve(x ** 2, np.ones(int(.03 * SR)) / int(.03 * SR), 'same'))); return x * np.minimum(1, (th / np.maximum(e, 1e-6)) ** (1 - 1 / ratio))
ROBOT = float(os.environ.get('ROBOT', json.load(open(f'{HERE}/narration.json')).get('robot', 0)))        # 0: a treated human read, 1: mostly machine
def machine(x):
    clean = unit(filt(x, 95, 11000)); clean = level(clean + .55 * filt(clean, 4200)); mid = np.tanh(1.5 * filt(clean, 320, 4600)) / 1.5; robot = unit(filt(vocode(clean, (38, 50, 57)), 160, 7000)); hold = clean[(np.arange(len(x)) // 5) * 5]
    comb = clean.copy(); D = int(.0068 * SR); comb[D:] += .8 * clean[:-D]; comb[2 * D:] += .5 * clean[:-2 * D]; ring = clean * np.sin(2 * np.pi * 73.4 * np.arange(len(x)) / SR)
    high = unit(filt(vocode(clean, (50, 57, 62)), 200, 8000)); k = ROBOT; ring2 = clean * np.sign(np.sin(2 * np.pi * 36.7 * np.arange(len(x)) / SR))
    y = (.80 - .52 * k) * clean + (.36 - .10 * k) * mid + .20 * robot + .78 * k * high + .14 * k * filt(ring2, 400, 5000) + .14 * k * filt(comb, 700, 6000) + .10 * filt(hold - clean, 2500) + .16 * filt(comb, 500, 5000) + .10 * filt(ring, 300)
    return y / (1 + .37 * k)                                                      # the added layers must not make the read louder
def servo(d, f0, f1): x = np.linspace(0, 1, int(d * SR)); p = 2 * np.pi * np.cumsum(f0 + (f1 - f0) * np.sin(np.pi * x / 2)) / SR; return soft((np.sign(np.sin(p)) * .4 + np.sin(p * 2.01) + .5 * np.sin(p * 5.03)) * np.sin(np.pi * x) ** .6 * (1 + .5 * np.sin(2 * np.pi * 46 * x * d)), 5)
def blip(*fs): return np.concatenate([soft(np.sin(2 * np.pi * f * t_(.042)) + .3 * np.sin(2 * np.pi * f * 3 * t_(.042)), 2) for f in fs])
def squelch(d, g=1): t = t_(d); return soft(filt(noise(d), 900, 5200) * np.exp(-t * 18) * g, 2)
gate = np.zeros(N + SR * 6)
if TAKES:
    import wave as wv
    from math import gcd
    from scipy.signal import resample_poly
    for i, l in enumerate(json.load(open(f'{HERE}/narration.json'))['lines']):
        w = wv.open(f'{TAKES}/{i:02d}.wav'); r = w.getframerate(); x = np.frombuffer(w.readframes(-1), '<i2') / 32768; q = gcd(SR, r); x = resample_poly(x, SR // q, r // q); y = machine(np.concatenate([x, np.zeros(int(.03 * SR))])); a, n = l['at'], len(y) / SR
        put(y, a, .205, 0, .10); [put(filt(y, 700, 4200), a + dl, .028, p, .3) for dl, p in ((.094, -.7), (.141, .7))]; j = int(a * SR); gate[j:j + len(y)] = 1
        bus = 'comms'; put(blip(1175, 1760) if i % 2 else blip(1760, 1175), a - .10 if a > .1 else 0, .055, -.25, .25); put(squelch(.09), max(0, a - .07), .075, .1, .15); put(squelch(.16), a + n - .02, .085, .1, .2); put(tick(900), a + n + .05, .16, 0, .2)
        if i in (1, 3, 5, 6, 7, 12): put(filt(servo(.34, 95, 210 + 25 * (i % 3)), 180, 3800), a - .30, .050, (-1) ** i * .45, .3)
        if i in (1, 5, 12): [put(soft(y[int(.012 * SR):int(.052 * SR)] * np.hanning(int(.04 * SR)), 3), a - .055 * k - .01, .15 - .03 * k, (-1) ** k * .5, .2) for k in (1, 2, 3)]                      # stutter into the word
        for c in range(int(n / .052)): put(soft(np.sign(np.sin(2 * np.pi * (1900 if rng.random() < .5 else 2350) * t_(.02))) * .5, 2), a + c * .052, .0085, .55, .1)                            # data chatter under the read
        bus = 'voice'

# ---------------------------------------------------------------- mix
from scipy.ndimage import gaussian_filter1d
duck = np.clip(gaussian_filter1d(gate, .07 * SR) * 1.15, 0, 1); G = {'fx': (.56, 5), 'comms': (.42, 5), 'music': (.74, 6), 'voice': (1.62, 0)}; mix = np.zeros((2, N))
for k, (dry, wet) in BUS.items():
    L, dec = (4.2, 1.5) if k == 'music' else (2.4, 3.1); it = t_(L); s = np.array([dry[c] + fftconvolve(wet[c], filt(rng.standard_normal(len(it)), 180, 6500 if k != 'music' else 4800) * np.exp(-it * dec) * (.055 if k != 'music' else .034))[:N + SR * 6] for c in (0, 1)])[:, :N]
    g, db = G[k]; s = s * g * 10 ** (-db * duck[:N] / 20)
    if k != 'voice': s = s - np.array([filt(c, 220, 3600, 1) for c in s]) * .5 * duck[:N]      # make room where speech lives
    BUS[k] = s; mix += s
mix = np.array([filt(m, 28) for m in mix]); mix *= np.minimum(1, np.arange(N)[::-1] / (.10 * SR)); 
def limit(x, c=.80):                                      # look-ahead peak control
    from scipy.ndimage import maximum_filter1d, uniform_filter1d
    p = maximum_filter1d(np.abs(x).max(0), int(.006 * SR)); g = np.minimum(1, c / np.maximum(p, 1e-9)); return x * uniform_filter1d(-maximum_filter1d(-g, int(.012 * SR)), int(.006 * SR))
import wave
def save(x, f): w = wave.open(f, 'wb'); w.setnchannels(2); w.setsampwidth(3); w.setframerate(SR); w.writeframes(((x.T.clip(-1, 1) * 8388607).astype('<i4').reshape(-1, 1).view('u1').reshape(-1, 4)[:, :3]).tobytes()); w.close()
def lufs(f): e = subprocess.run(['ffmpeg', '-hide_banner', '-i', f, '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr.split('Summary:')[1]; return float(e.split('I:')[1].split()[0]), float(e.split('Peak:')[1].split()[0])
g = .5
for _ in range(5): save(limit(mix * g), OUT); I, P = lufs(OUT); g *= 10 ** ((-14 - I) / 20)
print(f'{I} LUFS, peak {P} dBFS'); m = limit(mix * g).mean(0)
rl = lambda x: 20 * np.log10(np.sqrt(np.mean(x[:, gate[:N] > 0] ** 2)) + 1e-9) if TAKES else 0; print('while speaking: voice %.1f, music %.1f, effects %.1f dB' % tuple(rl(BUS[k]) for k in ('voice', 'music', 'fx')))
rms = [20 * np.log10(np.sqrt(np.mean(m[int(a * SR):int((a + .25) * SR)] ** 2)) + 1e-9) for a in np.arange(0, d - .01, .25)]; print('level per 0.25 s:', ' '.join(f'{v:.0f}' for v in rms))
if len(sys.argv) > 3:
    os.makedirs(sys.argv[3], exist_ok=True)
    for k, x in BUS.items(): save(x * .5 * min(1, 1.6 / np.abs(x).max()), f'{sys.argv[3]}/{k}.wav')
