"""The sound of the one-shot film, synthesised from timeline.json: no samples, no existing music. It loops like the picture.  audio.py out.wav"""
import json, os, subprocess, sys
import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve
T = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'timeline.json'))); SR = 48000; D = T['duration']; N = int(D * SR); rng = np.random.default_rng(4)
t = np.arange(N) / SR; TAU = 2 * np.pi; dry, wet = np.zeros((2, N)), np.zeros((2, N)); (p0, p1), nm, (d0, d1) = T['pull'], T['name'], T['dive']
hz = lambda m: 440 * 2 ** ((m - 69) / 12); lock = lambda f: round(f * D) / D                                   # whole cycles per loop, so drones meet themselves
def ss(a, b, x): u = np.clip((x - a) / (b - a), 0, 1); return u * u * (3 - 2 * u)
def loopfilt(x, lo, hi): F = np.fft.rfftfreq(N, 1 / SR); S = np.fft.rfft(x); g = 1 / np.sqrt(1 + (lo / np.maximum(F, .01)) ** 6) / np.sqrt(1 + (F / hi) ** 6); return np.fft.irfft(S * g, N)
def add(x, g=1., pan=0., rev=.3): a = (pan + 1) * np.pi / 4; dry[0] += x * g * np.cos(a); dry[1] += x * g * np.sin(a); wet[0] += x * g * rev * np.cos(a); wet[1] += x * g * rev * np.sin(a)
def hit(x, at, g=1., pan=0., rev=.5): y = np.zeros(N); i = (int(at * SR) + np.arange(len(x))) % N; np.add.at(y, i, x); add(y, g, pan, rev)   # tails wrap round the loop
fade = lambda x, ms=4: x * np.minimum(1, np.arange(len(x)) / (ms * SR / 1000)) * np.minimum(1, np.arange(len(x))[::-1] / (.02 * SR))
far = ss(p0, p1, t) * (1 - ss(d0, d1, t)); fire = ss(.4, 5.2, t) * (1 - ss(d0 + .6, D, t))

# the deep: a D drone with slow beating, heavier once the land is whole
for m, g, v in ((26, .10, 3), (38, .22, 4), (45, .19, 5), (50, .16, 7), (57, .09, 5), (62, .05, 4)): f = lock(hz(m)); add(sum(np.sin(TAU * f * k * t + k + .5 * np.sin(TAU * v * t / D)) / k ** 1.7 for k in (1, 2, 3, 4)) * (.75 + .25 * np.sin(TAU * v * t / D + m)), g * .9, (m % 5 - 2) * .15, .35)
# the swell: water under the sheet, rising and falling with the light (7 waves a loop, as in the shader)
sw = .5 + .5 * np.sin(TAU * 7 * t / D - .8); add(loopfilt(rng.standard_normal(N), 90, 520) * (.25 + .75 * sw ** 1.6), 1.35, -.35, .5); add(loopfilt(rng.standard_normal(N), 140, 900) * (.2 + .8 * (1 - sw) ** 1.8), .75, .4, .5)
add(loopfilt(rng.standard_normal(N), 2500, 8000) * (.3 + .7 * sw) * (.35 + .65 * (1 - far)), .05, .1, .4)
# the sheet moving: lake-ice chirps (high notes outrun low ones) and dry creaks of stone
def chirp(d=.9, hi=5200, lo=190, k=8.): x = np.arange(int(d * SR)) / SR; f = lo + (hi - lo) * np.exp(-x * k) ** 1.25; return fade(np.sin(TAU * np.cumsum(f) / SR) * np.exp(-x * 5.2) * (1 + .4 * np.sin(TAU * 31 * x)), 1)
def creak(n=14, d=.55, f=420):
    y = np.zeros(int((d + .2) * SR)); x = np.arange(int(.06 * SR)) / SR; q = np.cumsum(rng.uniform(.5, 1.5, n) * np.linspace(1.6, .7, n)); q = q / q[-1] * d
    for i, a in enumerate(q): g = sum(np.sin(TAU * f * r * (1 + .02 * i) * x) * np.exp(-x * z) * w for r, z, w in ((1, 90, 1), (2.3, 140, .6), (4.7, 220, .4))); j = int(a * SR); y[j:j + len(g)] += g * rng.uniform(.3, 1) * np.sin(np.pi * (i + 1) / (n + 1))
    return y
hit(chirp(1.1, 6200, 150, 9), .06, .34, -.3, 1.1); hit(creak(16, .6, 330), .14, .30, .25, .7)
Q = p1 / 12.2                                                                   # the times below were set for a pull that ends at 12.2 s
for a, g, pan, h, l in ((1.75, .16, .5, 4300, 260), (3.3, .20, -.55, 5600, 200), (4.9, .13, .2, 3800, 320), (6.9, .17, -.3, 5000, 170), (d1 - .55, .16, .4, 5200, 220)): hit(chirp(.9, h, l), a * Q if a < 12 else a, g, pan, 1.2)
for a, g, pan, f in ((2.5, .20, -.4, 280), (4.2, .18, .5, 360), (6.1, .24, .1, 240), (8.2, .22, -.3, 300), (9.4, .18, .35, 210)): hit(creak(int(rng.integers(9, 18)), rng.uniform(.4, .8), f), a * Q, g, pan, .8)
# the colour: glass harmonics that open as the opal lights up
glass = lambda m, d=4.2: (lambda x: fade(sum(w * np.sin(TAU * hz(m) * r * x + r) * np.exp(-x * z) for r, w, z in ((1, 1, 1.1), (2.003, .32, 1.9), (3.01, .14, 3.1), (5.4, .05, 6))) * np.minimum(1, x / .012), 6))(np.arange(int(d * SR)) / SR)
for a, m, g, pan in ((.55, 74, .07, .3), (1.5, 81, .07, -.5), (2.35, 78, .09, .55), (3.2, 85, .08, -.3), (3.9, 74, .11, .1), (4.7, 83, .10, -.6), (5.35, 90, .07, .6), (6.2, 78, .11, -.2), (7.0, 86, .09, .4), (7.75, 81, .11, -.5), (8.5, 88, .08, .2), (9.2, 93, .06, -.1), (10.0, 85, .08, .5), (10.9, 90, .06, -.4)): hit(glass(m), a * Q, g * 2.3, pan, 1.1)
pad = sum(np.sin(TAU * lock(hz(m)) * (1 + 0) * t + m + .8 * np.sin(TAU * (2 + i) * t / D + i)) * (.5 + .5 * np.sin(TAU * (3 + i) * t / D + 2 * i)) for i, m in enumerate((62, 66, 69, 73, 76))); add(pad * (.25 + .75 * fire), .085, 0, .9)
# pulling back: the floor opens, then one deep bloom as the shape closes
add(loopfilt(rng.standard_normal(N), 60, 260) * np.sin(np.pi * np.clip((t - p0 - .8) / (p1 - p0 - .2), 0, 1)) ** 2, 1.3, 0, .4); at = p1 - 1.15; x = np.arange(int(5 * SR)) / SR
hit(fade(np.sin(TAU * np.cumsum(36.7 * (1 + 1.1 * np.exp(-x * 7))) / SR) * np.exp(-x * 1.0) * np.minimum(1, x / .05)), at, .50, 0, .5)
for i, (m, g) in enumerate(((50, .16), (57, .13), (62, .13), (66, .11), (69, .10), (76, .07), (81, .05))): x = np.arange(int(5.2 * SR)) / SR; v = sum(np.sin(TAU * hz(m) * k * (1 + e) * x + k * i) / k ** 2.1 for k in (1, 2, 3) for e in (-.0016, .0019)); hit(fade(v * np.minimum(1, x / (.5 + .1 * i)) ** 1.5 * np.exp(-np.maximum(0, x - 2.3) * 1.5), 8), at + .05 * i, g * 1.05, (-1) ** i * .14 * i / 2, .8)
hit(glass(86, 5), nm + .05, .24, -.2, 1.2); hit(glass(93, 5), nm + .42, .16, .3, 1.2)
# the pillars: each one is a struck note with air rushing up through it, the two tall ones heavier
for i, (a, m, tall) in enumerate(zip(T['beams'], (62, 69, 74, 78, 81), (1, .85, .45, .5, .4))):
    pan = (.05, .6, .15, .45, .4)[i]; d = T['rise'] + 1.2; x = np.arange(int(d * SR)) / SR; rise = np.minimum(1, x / .03) * np.exp(-x * 1.5)
    hit(glass(m, 5), a, .30 * (.5 + .5 * tall), pan, 1.2); hit(glass(m + 12, 4), a + .05, .12, pan, 1.2); hit(fade(np.sin(TAU * np.cumsum(hz(m - 12) * (1 - .04 * np.exp(-x * 9))) / SR) * rise + .35 * np.sin(TAU * hz(m - 5) * x) * rise, 3), a, .22 * tall, pan, .8)
    w = rng.standard_normal(len(x)); F = np.fft.rfftfreq(len(x), 1 / SR); air = np.fft.irfft(np.fft.rfft(w) * np.exp(-(np.log2(np.maximum(F, 1) / 2400) / 1.1) ** 2), len(x)); hit(fade(air * np.minimum(1, x / .25) ** 1.5 * np.exp(-x * 2.1), 4), a, .16 * (.4 + .6 * tall), pan, .9)
    if tall > .8: hit(fade(np.sin(TAU * np.cumsum(55 * (1 + 1.4 * np.exp(-x * 16))) / SR) * np.exp(-x * 2.6), 3), a, .42 * tall, pan * .4, .5)
# falling back in
u = np.clip((t - d0 - .1) / (d1 - d0 - .1), 0, 1); w = u ** 2.0 * (1 - ss(.90, 1., u)); add(loopfilt(rng.standard_normal(N), 300, 2600) * w, .42, 0, .5); add(np.sin(TAU * np.cumsum(hz(38) * 2 ** (u * 1.0)) / SR) * w, .20, 0, .4)

n = int(4.2 * SR); x = np.arange(n) / SR; ir = np.array([loopfilt(np.r_[rng.standard_normal(n), np.zeros(N - n)], 180, 5200)[:n] * np.exp(-x * 1.45) * np.minimum(1, x / .03) for _ in range(2)]); ir /= np.sqrt((ir ** 2).sum(1, keepdims=True))
for c in range(2): y = fftconvolve(wet[c], ir[c]); y = np.pad(y, (0, -len(y) % N)).reshape(-1, N).sum(0); dry[c] += y * .85                      # circular reverb: the tail of the end is already there at the start
mix = np.array([loopfilt(c, 28, 15000) for c in dry]); env = np.sqrt(loopfilt((mix ** 2).mean(0), 0.001, 2.2).clip(1e-9)); mix *= (env / np.median(env)) ** -.28     # gentle levelling
OUT = sys.argv[1]; raw = OUT + '.f32'; g = 1.
for _ in range(3):
    y = np.tanh(mix * g * 1.0) ; y.T.astype(np.float32).tofile(raw); e = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', raw, '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr
    I = float(e.rsplit('I:', 1)[1].split()[0]); g *= 10 ** ((-16 - I) / 20)
y = np.tanh(mix * g); pk = abs(y).max(); y *= min(1, .80 / pk); y.T.astype(np.float32).tofile(raw); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', raw, '-c:a', 'pcm_s24le', OUT], check=True); os.remove(raw)
print('loudness before the last step', I, 'peak', round(float(abs(y).max()), 3), 'seam step', round(float(abs(y[:, 0] - y[:, -1]).max()), 4))
