"""Synthesise the 14 s sound for episode 1 (no samples, no music library). Usage: audio.py <out.wav>"""
import sys, wave
import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve
SR = 48000; N = SR * 14; rng = np.random.default_rng(7); out = np.zeros((N, 2)); wet = np.zeros((N, 2))
t_ = lambda d: np.arange(int(SR * d)) / SR
def bp(x, lo, hi, o=2): return sosfilt(butter(o, [lo, min(hi, SR * .49)], 'band', fs=SR, output='sos'), x)
def lp(x, f, o=2): return sosfilt(butter(o, f, 'low', fs=SR, output='sos'), x)
def put(x, at, g=1., pan=0., send=.25):
    i = int(at * SR); x = x[:max(0, N - i)]; a = (pan + 1) * np.pi / 4; s = np.stack([x * np.cos(a), x * np.sin(a)], 1) * g
    out[i:i + len(x)] += s; wet[i:i + len(x)] += s * send
env = lambda t, a, d: np.minimum(t / a, 1) * np.exp(-np.maximum(t - a, 0) / d)
def thump(f0=70, f1=34, d=.5): t = t_(d * 3); f = f1 + (f0 - f1) * np.exp(-t * 16); return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(t, .003, d * .45)
def crack(d=.05, lo=700, hi=7000):  # a snap plus a few irregular crumbs
    t = t_(.5); x = rng.normal(size=t.size) * np.exp(-t / d)
    for _ in range(9): i = rng.integers(0, t.size - 900); x[i:i + 900] += rng.normal(size=900) * np.exp(-np.arange(900) / 130) * rng.uniform(.2, .6)
    return bp(x, lo, hi)
def clack(f): t = t_(.22); return sum(np.sin(2 * np.pi * f * r * t + p) * np.exp(-t / (.030 / r ** .5)) * a for r, a, p in ((1, 1, 0), (2.31, .6, 1), (3.87, .4, 2), (5.9, .2, 3))) + bp(rng.normal(size=t.size), 1500, 8000) * np.exp(-t / .006) * .8
def glass(f, d): t = t_(d); return sum(np.sin(2 * np.pi * f * r * t * (1 + 2e-4 * np.sin(2 * np.pi * .7 * t))) * a * np.exp(-t / (d * .34 / r ** .6)) for r, a in ((1, 1), (2.756, .32), (5.404, .12), (8.93, .04))) * np.minimum(t / .006, 1)
def splash(size):
    t = t_(1.1); x = bp(rng.normal(size=t.size), 500, 5200) * env(t, .012, .13) + lp(rng.normal(size=t.size), 420) * env(t, .02, .22) * 2.2 * size
    for _ in range(12):
        i = int(rng.uniform(.04, .7) * SR); b = t_(.07); f = rng.uniform(500, 1700) / size; y = np.sin(2 * np.pi * (f * b + f * 3.2 * b ** 2)) * np.exp(-b / .016) * rng.uniform(.05, .22); x[i:i + b.size] += y
    return x
def swell(f, a, d, lo_det=.0015): t = t_(d); e = np.sin(np.pi * np.clip(t / d, 0, 1) ** a) ** 1.4; return sum(np.sin(2 * np.pi * f * k * t) for k in (1, 1 + lo_det, 1 - lo_det)) * e / 3
# bed: a low D that never quite stops, so the loop has no hole
T = np.arange(N) / SR; loop = lambda c: 2 * np.pi * round(c * 14) / 14 * T
bed = (np.sin(loop(36.7)) + .55 * np.sin(loop(73.4) + 1) + .25 * np.sin(loop(110.1) + 2)) * (.8 + .2 * np.sin(2 * np.pi * T * 2 / 14)); put(bed, 0, .060, 0, .05)
# 1 crack: the strike lands on frame 0
put(thump(92, 34, .7), 0, .85, 0, .12); put(crack(.035), 0, .62, -.1, .5); put(glass(2349, 1.6), .02, .055, .3, .8)
for a in (.16, .29, .43, .50, .82, 1.13): put(crack(.012, 900, 6000), a, rng.uniform(.10, .24), rng.uniform(-.6, .6), .4)
put(swell(146.8, 2.2, 1.7), 0, .10, 0, .3)
# 2 peel: plates of ironstone let go, densest at 2.4 s
put(thump(80, 38, .5), 1.5, .62, 0, .15); put(crack(.05), 1.5, .50, .1, .5)
for a in np.clip(rng.normal(2.35, .48, 30), 1.55, 3.7): put(clack(rng.uniform(260, 1150)), a, rng.uniform(.05, .17), rng.uniform(-.85, .85), .45)
w = t_(2.4); put(bp(rng.normal(size=w.size), 180, 900) * np.sin(np.pi * w / 2.4) ** 2, 1.5, .16, 0, .3)
# 3 close-up: everything else drops away, only glass
for a, f, p in ((4.0, 880, -.3), (4.36, 1318.5, .4), (4.74, 1760, -.6), (5.02, 1174.7, .6), (5.38, 2217.5, -.2), (5.70, 1480, .3)): put(glass(f, 3.0), a, .026, p, .8)
for a in rng.uniform(4.05, 6.0, 16): put(glass(rng.choice([2637, 2960, 3520, 4435]), .7), a, rng.uniform(.006, .018), rng.uniform(-.9, .9), 1.)
put(swell(220, 1, 2.6) + swell(293.7, 1, 2.6) * .7, 3.8, .040, 0, .5)
# 4 mirror: shallow water seen from above
w = t_(3.1); ph = np.sin(np.pi * w / 3.1) ** 1.2
for sgn, sd in ((-.75, 1), (.75, 2)): put(bp(np.random.default_rng(sd).normal(size=w.size), 250, 2600) * ph * (.55 + .45 * np.sin(2 * np.pi * (.62 * w + .2 * sd))), 5.75, .15, sgn, .25)
put(thump(62, 36, .8), 6.0, .42, 0, .2); put(swell(146.8, 1, 3.0) + swell(220, 1, 3.0) * .5, 5.9, .10, 0, .5)
# 5 cut: a gold line is drawn (8.4 to 9.7), then waste rock meets the water
put(crack(.03), 8.5, .30, 0, .5); put(thump(70, 36, .5), 8.5, .40, 0, .15)
w = t_(1.5); u = w / 1.5; f = 587.3 * 2 ** (u * u * (3 - 2 * u)); g = np.cumsum(f) / SR; e = np.minimum(w / .1, 1) * np.minimum((1.5 - w) / .12, 1)
put(sum(np.sin(2 * np.pi * g * k) * a for k, a in ((1, 1), (2.01, .35), (3.02, .2), (4.8, .08))) * e * (.8 + .2 * np.sin(2 * np.pi * 11 * w)), 8.45, .060, 0, .9)
put(thump(95, 36, .6), 9.45, .62, 0, .15); put(crack(.045), 9.45, .45, 0, .5)
for a, s, p in ((9.62, 1.1, -.5), (9.76, .9, .5), (9.88, 1.4, -.15), (10.03, 1., .7), (10.20, 1.2, -.7), (10.42, .8, .25)): put(splash(s), a, .23, p, .35); put(thump(75, 40, .25), a, .16, p, .1)
# 6 reveal: bowl and an open D chord
for f, a, p in ((146.8, .17, 0), (220, .12, -.4), (293.7, .11, .4), (370, .075, -.2), (587.3, .045, .3)): put(glass(f, 4.2), 11.0, a, p, .7)
put(swell(146.8, .7, 3.0) + swell(220, .7, 3.0) * .7 + swell(370, .7, 3.0) * .35, 10.9, .13, 0, .6); put(glass(1174.7, 2.2), 11.75, .06, 0, 1.)
# 7 close: the rind returns, air pulled back toward frame 0
for a in np.linspace(13.05, 13.85, 9): put(clack(rng.uniform(180, 480)), a, .075, rng.uniform(-.5, .5), .3)
w = t_(.95); put(bp(rng.normal(size=w.size), 300, 4200) * (w / .95) ** 3.2, 13.05, .30, 0, .2)
# room, with the tail wrapped round so the loop is seamless
L = int(SR * 2.6); tt = np.arange(L) / SR; res = np.zeros((N + L, 2))
for c in (0, 1): ir = lp(np.random.default_rng(20 + c).normal(size=L), 5200) * np.exp(-tt / .62) * np.minimum(tt / .012, 1); res[:N + L - 1, c] = fftconvolve(wet[:, c], ir)
r = res[:N]; r[:L] += res[N:]; mix = out + r * .030
for c in (0, 1): mix[:, c] = mix[:, c] - .45 * lp(mix[:, c], 90) + .35 * bp(mix[:, c], 350, 4000)  # less sub, more of what a phone speaker can play
mix = np.tanh(mix / np.abs(mix).max() * 1.35) / np.tanh(1.35)
mix *= min(.84, 10 ** (-14.5 / 20) / np.sqrt((bp(mix.mean(1), 80, 12000) ** 2).mean()) * .80)
n = int(SR * .15); mix[:n] *= (.62 + .38 * np.linspace(0, 1, n) ** 2)[:, None]; n = int(SR * .004); mix[:n] *= np.linspace(0, 1, n)[:, None]  # AAC overshoots on a cold full-level start
with wave.open(sys.argv[1], 'wb') as f: f.setnchannels(2); f.setsampwidth(2); f.setframerate(SR); f.writeframes((mix * 32767).astype('<i2').tobytes())
