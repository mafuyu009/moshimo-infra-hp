"""The sound of the film, synthesised from timeline.json and the pieces themselves: no samples, no existing music. It loops like the picture.  audio.py out.wav"""
import json, os, subprocess, sys
import numpy as np
from scipy.signal import fftconvolve
HERE = os.path.dirname(os.path.abspath(__file__)); T = json.load(open(os.path.join(HERE, 'timeline.json'))); SR = 48000; D = T['duration']; N = int(D * SR); rng = np.random.default_rng(7)
t = np.arange(N) / SR; TAU = 2 * np.pi; dry, wet = np.zeros((2, N)), np.zeros((2, N)); cut = [s['from'] for s in T['shots']]; HOME, LEAVE, LIFT, GREET, (r0, r1) = T['home'], T['leave'], T['lift'], T['greet'], T['real']
hz = lambda m: 440 * 2 ** ((m - 69) / 12); lock = lambda f: round(f * D) / D                                   # whole cycles per loop, so drones meet themselves
def ss(a, b, x): u = np.clip((x - a) / (b - a), 0, 1); return u * u * (3 - 2 * u)
def loopfilt(x, lo, hi): F = np.fft.rfftfreq(N, 1 / SR); X = np.fft.rfft(x); g = 1 / np.sqrt(1 + (lo / np.maximum(F, .01)) ** 6) / np.sqrt(1 + (F / hi) ** 6); return np.fft.irfft(X * g, N)
def add(x, g=1., pan=0., rev=.3): a = (pan + 1) * np.pi / 4; dry[0] += x * g * np.cos(a); dry[1] += x * g * np.sin(a); wet[0] += x * g * rev * np.cos(a); wet[1] += x * g * rev * np.sin(a)
def hit(x, at, g=1., pan=0., rev=.5):                                                                        # tails wrap round the loop
    i = (int(at * SR) + np.arange(len(x))) % N; a = (pan + 1) * np.pi / 4
    for buf, k in ((dry, 1.), (wet, rev)): np.add.at(buf[0], i, x * g * k * np.cos(a)); np.add.at(buf[1], i, x * g * k * np.sin(a))
fade = lambda x, ms=4: x * np.minimum(1, np.arange(len(x)) / (ms * SR / 1000)) * np.minimum(1, np.arange(len(x))[::-1] / (.02 * SR))
def struck(f, d, parts, soft=1.): x = np.arange(int(d * SR)) / SR; y = sum(w * np.sin(TAU * f * r * x + 2 * r) * np.exp(-x * z / d) for r, w, z in parts); k = int(.006 * SR); y[:k] += rng.standard_normal(k) * np.linspace(1, 0, k) ** 2 * .35 * soft; return fade(y, .6)
STONE = lambda f: struck(f, .10, ((1, 1, 7), (1.83, .6, 9), (3.1, .35, 13), (5.3, .2, 18))); GLASS = lambda f, d=.7: struck(f, d, ((1, 1, 6), (2.76, .35, 9), (5.4, .14, 14)), .4); WOOD = lambda f: struck(f, .16, ((1, 1, 8), (2.7, .5, 11), (4.9, .22, 15)), .9); IRON = lambda f: struck(f, .30, ((1, 1, 8), (1.51, .6, 9), (2.44, .5, 10), (4.07, .3, 13)), .9)
def boom(f=42, d=3., z=1.4, bend=1.2): x = np.arange(int(d * SR)) / SR; return fade(np.sin(TAU * np.cumsum(f * (1 + bend * np.exp(-x * 11))) / SR) * np.exp(-x * z), 3)
def drum(f=72, d=1.1): x = np.arange(int(d * SR)) / SR; return fade(np.sin(TAU * np.cumsum(f * (1 + .55 * np.exp(-x * 26))) / SR) * np.exp(-x * 5.5) + .22 * rng.standard_normal(len(x)) * np.exp(-x * 60), .5)
def pluck(m, d=2.6): x = np.arange(int(d * SR)) / SR; f = hz(m) * (1 + .012 * np.exp(-x * 30)); p = TAU * np.cumsum(f) / SR; return fade(sum(np.sin(p * k) * np.sin(k * .41) / k ** 1.15 * np.exp(-x * (1.5 + .75 * k)) for k in range(1, 13)), 1.)
def bell(f=116.5, d=7.): x = np.arange(int(d * SR)) / SR; return fade(sum(w * np.sin(TAU * f * r * x + r) * np.exp(-x * z) for r, w, z in ((1, 1, .42), (1.006, .7, .42), (1.72, .55, .8), (2.41, .5, 1.1), (3.35, .32, 1.7), (4.6, .2, 2.6), (6.1, .12, 4.)) ), 2)
glass = lambda m, d=4.2: (lambda x: fade(sum(w * np.sin(TAU * hz(m) * r * x + r) * np.exp(-x * z) for r, w, z in ((1, 1, 1.1), (2.003, .32, 1.9), (3.01, .14, 3.1), (5.4, .05, 6))) * np.minimum(1, x / .012), 6))(np.arange(int(d * SR)) / SR)
def air(a, b, lo, hi, g, peak=.8, pan=(0, 0)): u = np.clip((t - a) / (b - a), 0, 1); w = np.where(u < peak, (u / peak) ** 2.2, np.cos(np.clip((u - peak) / (1 - peak), 0, 1) * np.pi / 2) ** 2) * (u > 0) * (u < 1); add(loopfilt(rng.standard_normal(N), lo, hi) * w, g, pan[0], .5)
def chord(ms, at, g=1., hold=2.3, d=5.2):
    for i, m in enumerate(ms): x = np.arange(int(d * SR)) / SR; v = sum(np.sin(TAU * hz(m) * k * (1 + e) * x + k * i) / k ** 2.1 for k in (1, 2, 3) for e in (-.0016, .0019)); hit(fade(v * np.minimum(1, x / (.30 + .06 * i)) ** 1.5 * np.exp(-np.maximum(0, x - hold) * 1.4), 8), at + .03 * i, g * (.16, .13, .13, .11, .10, .07, .05)[i], (-1) ** i * .07 * i, .8)
def many(bank, at, gain, pan, rev):
    for a, g, p in zip(at, np.broadcast_to(gain, len(at)), np.broadcast_to(pan, len(at))): hit(bank[rng.integers(len(bank))], a, g, p, rev)
W = json.load(open(os.path.join(HERE, 'data/world.json'))); P = np.fromfile(os.path.join(HERE, 'data/pieces.bin'), np.float32)[:W['pieces'] * 12].reshape(-1, 12); kind, full, r, high = P[:, 3].astype(int), P[:, 7], P[:, 8:11], P[:, 11]      # the same pieces as the picture: each one sounds as it moves
up = LIFT + 1.9 * (1 - high) + .42 * r[:, 0]; down = np.array(T['bars'])[kind, 0] + np.array(T['bars'])[kind, 1] * full; back = HOME + 2.25 * high + .3 * (r[:, 2] - .5)
yo = [hz(12 * o + n) for o in (5, 6, 7) for n in (2, 4, 7, 9, 11)]                                        # D E G A B

# the deep: a D drone with slow beating, thinner in the close-ups
for m, g, v in ((26, .11, 3), (38, .20, 4), (45, .15, 5), (50, .12, 7), (57, .07, 5)): f = lock(hz(m)); add(sum(np.sin(TAU * f * k * t + k + .5 * np.sin(TAU * v * t / D)) / k ** 1.7 for k in (1, 2, 3, 4)) * (.75 + .25 * np.sin(TAU * v * t / D + m)), g, (m % 5 - 2) * .15, .35)
# 0: the real mountain in cold air, a wooden clapper, light over the snow, then it cracks
add(loopfilt(rng.standard_normal(N), 220, 1300) * (1 - ss(1.2, 2.1, t) + ss(r0, r1, t)) * (.8 + .2 * np.sin(TAU * t * 7 / D)), .10, 0, .4)
hit(WOOD(1180), .03, .55, -.1, 1.1); hit(WOOD(1420), .05, .35, .15, 1.1); hit(boom(46, 2.4, 2.), .03, .40, 0, .4); hit(glass(81), .12, .20, .3, 1.2); hit(glass(86), .30, .15, -.3, 1.2)
x = np.arange(int(.5 * SR)) / SR; snap = fade(rng.standard_normal(len(x)) * np.exp(-x * 34) + .5 * np.sin(TAU * 1900 * np.exp(-x * 6) * x) * np.exp(-x * 20), .3); hit(snap, LIFT - .03, .36, .1, .8); hit(boom(40, 2.6), LIFT, .50, 0, .5)
deep = [STONE(f) for f in rng.uniform(240, 1300, 40)]; m = rng.permutation(np.flatnonzero(up < 2.05))[:420]; many(deep, up[m], .13 * rng.uniform(.3, 1, len(m)), np.clip(P[m, 0] * 2.5, -.9, .9), .45); air(1.0, 2.12, 180, 2200, .50, .96)
# 2: five clouds, five notes
air(3.75, 5.5, 160, 1700, .34, .30)
for i, (mi, p) in enumerate(((62, -.5), (69, .5), (74, 0), (78, .3), (81, .6))): hit(glass(mi, 4.5), 3.95 + .17 * i, .22, p, 1.2)
gl = [GLASS(f * 2, .45) for f in yo[3:12]]; many(gl, rng.uniform(3.9, 5.5, 90), .045 * rng.uniform(.3, 1, 90), rng.uniform(-.9, .9, 90), 1.)
# in the close-ups everything else steps back, so the stones can be heard one by one
close = ss(2.02, 2.14, t) * (1 - ss(3.82, 3.95, t)) + ss(5.44, 5.54, t) * (1 - ss(8.02, 8.3, t)); dry *= 1 - .78 * close; wet *= 1 - .85 * close
# 1: close, dry and slow: every piece that leaves the snow in front of the camera
c0, c1 = T['shots'][1]['clock']; film = cut[1] + (up - c0) / (c1 - c0) * (cut[2] - cut[1]); q = np.flatnonzero((film > cut[1] + .03) & (film < cut[2] - .05) & (np.hypot(P[:, 0], P[:, 1] + .20) < .085)); print('pieces heard lifting off in the close-up', len(q))
def grit(f): x = np.arange(int(.13 * SR)) / SR; k = np.fft.rfftfreq(len(x), 1 / SR); n = np.fft.irfft(np.fft.rfft(rng.standard_normal(len(x))) * np.exp(-(np.log2(np.maximum(k, 1) / f) / .7) ** 2), len(x)); n /= np.abs(n).max(); return fade(n * np.minimum(1, x / .05) * np.exp(-np.maximum(0, x - .05) * 38), 1)
scrape = [grit(f) for f in rng.uniform(1800, 5200, 24)]; tick = [STONE(f) * 1. for f in rng.uniform(520, 2100, 30)]; g = rng.uniform(.45, 1, len(q)); pan = np.clip(P[q, 0] * 9, -.85, .85); many(scrape, film[q] - .05, .26 * g, pan, .12); many(tick, film[q] + .03, .40 * g, pan, .16)
# 3: the rare ones, brick by brick, each row a little higher
for k, make, g, notes in ((4, lambda f: GLASS(f, .40), .62, (74, 76, 79, 81, 83, 86)), (3, lambda f: struck(f, .22, ((1, 1, 6), (3.9, .30, 10)), .7), .52, (69, 71, 74, 76, 79, 81)), (2, IRON, .46, (57, 62, 64, 67, 69, 71))):
    i = np.flatnonzero(kind == k); i = i[np.argsort(full[i])]; bank = [make(hz(n)) for n in notes]; n = len(i)
    for j, q in enumerate(i): s = bank[min(len(bank) - 1, j * len(bank) // n)]; lead = j % max(1, n // 24) == 0; hit(s, down[q], g * (1 if lead else .20) * rng.uniform(.8, 1), np.clip((P[q, 4] - W['bars'][k]['x']) * 18, -.7, .7), .22); hit(tick[j % 30], down[q], .26 * (1 if lead else .35), 0, .1)
for a in cut[3:4] + [6.6, 7.35, 8.1]: hit(drum(64), a, .46, 0, .3)
# 4: the two great columns race upwards
for k, f0, f1, p in ((0, 300, 1500, -.45), (1, 220, 1050, .35)):
    i = rng.permutation(np.flatnonzero(kind == k))[:620]; bank = [STONE(f) for f in np.geomspace(f0, f1, 24)]
    for q in i: hit(bank[min(23, int(full[q] * 24))], down[q], .085 * rng.uniform(.4, 1), p + rng.uniform(-.25, .25), .35)
u = np.clip((t - 8.2) / 2.6, 0, 1); add(np.sin(TAU * np.cumsum(hz(38) * 2 ** (u * 1.5)) / SR) * u ** 1.6 * (1 - ss(.97, 1, u)), .22, 0, .4); air(8.3, 10.85, 300, 3600, .36, .95)
for j in range(10): hit(drum(60 + 2 * j), 8.35 + .25 * j, .18 + .025 * j, 0, .25)
hit(boom(36.7, 4, 1.1), 10.8, .62, 0, .5); hit(drum(70), 10.8, .5, 0, .4); chord((50, 57, 62, 66, 69, 74, 78), 10.8, 1.0, 1.5)
for k in range(5): hit(glass(74 + (0, 4, 7, 12, 16)[k], 3), 10.38 + .07 * (4 - k) + .3, .15, .8 - .4 * (4 - k), 1.1)
# 5: inside the swirl
air(12.7, 15.1, 140, 1900, .60, .55); m = rng.permutation(len(P))[:420]; many(gl, rng.uniform(12.95, 14.95, 130), .05 * rng.uniform(.3, 1, 130), rng.uniform(-.95, .95, 130), 1.); many(deep, LEAVE + .85 * (1 - full[m]) + .4 * r[m, 0], .075 * rng.uniform(.3, 1, len(m)), rng.uniform(-.9, .9, len(m)), .4); hit(boom(44, 2.5, 1.6), 12.9, .40, 0, .5)
# 6: up the slope: the clicks climb with the mountain, a drum drives them
bank = [STONE(f) for f in np.geomspace(230, 1900, 30)]; i = rng.permutation(np.flatnonzero(P[:, 1] < .12))[:1100]
for q in i: hit(bank[min(29, int(high[q] * 30))], back[q], .105 * rng.uniform(.35, 1), np.clip(P[q, 0] * 3.5, -.8, .8), .3)
a, gap = 14.9, .46
while a < 16.9: hit(drum(58 + 9 * (a - 14.9)), a, .30 + .10 * (a - 14.9), 0, .3); a += gap; gap = max(.13, gap * .86)
air(15.2, 17.05, 250, 3200, .34, .97); hit(glass(81, 3), 16.38, .22, .35, 1.1); hit(glass(86, 4), 17.06, .30, .1, 1.2); hit(drum(76), 17.03, .62, 0, .5); hit(boom(38, 3.4, 1.2), 17.03, .55, 0, .5)
# 7: the first sunrise: a warm swell, a temple bell, and a few plucked notes of our own
sun = ss(T['dawn'][0], T['dawn'][1], t) * (1 - ss(r0 + .1, r1, t))
for i, m in enumerate((50, 57, 62, 66, 69, 74)): f = lock(hz(m)); add(sum(np.sin(TAU * lock(f * k * (1 + e)) * t + i + k) / k ** 1.9 for k in (1, 2, 3) for e in (-.0015, .0018)) * sun * (.8 + .2 * np.sin(TAU * (3 + i) * t / D + i)), .062, (-1) ** i * .1 * i, .8)
hit(bell(), GREET, .34, 0, .8); hit(boom(36.7, 4.5, .9), GREET, .42, 0, .5); chord((50, 57, 62, 66, 69, 74, 81), GREET + .02, .85, 2.0)
for a, m, g in ((.0, 86, .8), (.36, 83, .7), (.54, 81, .75), (.90, 78, .8), (1.26, 81, .7), (1.44, 76, .7), (1.80, 74, .95), (1.86, 62, .6), (2.52, 78, .5), (2.70, 81, .5), (2.88, 86, .6)): hit(pluck(m), GREET + .32 + a, .22 * g, .25 * np.sin(m), .7)
air(r0 - .1, r1 + .1, 300, 2400, .22, .6)

n = int(3.4 * SR); x = np.arange(n) / SR; ir = np.array([loopfilt(np.r_[rng.standard_normal(n), np.zeros(N - n)], 180, 5200)[:n] * np.exp(-x * 1.9) * np.minimum(1, x / .02) for _ in range(2)]); ir /= np.sqrt((ir ** 2).sum(1, keepdims=True))
for c in range(2): y = fftconvolve(wet[c], ir[c]); y = np.pad(y, (0, -len(y) % N)).reshape(-1, N).sum(0); dry[c] += y * .75 * (1 - .7 * close)                      # circular reverb: the tail of the end is already there at the start
mix = np.array([loopfilt(c, 30, 15500) for c in dry]); env = np.sqrt(loopfilt((mix ** 2).mean(0), 0.001, 2.2).clip(1e-9)); mix *= (env / np.median(env)) ** -.22     # gentle levelling
OUT = sys.argv[1]; raw = OUT + '.f32'; g = 1.
for _ in range(4):
    y = np.tanh(mix * g); y.T.astype(np.float32).tofile(raw); e = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', raw, '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr
    I = float(e.rsplit('I:', 1)[1].split()[0]); g *= 10 ** ((-15 - I) / 20)
y = np.tanh(mix * g); pk = abs(y).max(); y *= min(1, .84 / pk); y.T.astype(np.float32).tofile(raw); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', raw, '-c:a', 'pcm_s24le', OUT], check=True); os.remove(raw)
print('loudness before the last step', I, 'peak', round(float(abs(y).max()), 3), 'seam step', round(float(abs(y[:, 0] - y[:, -1]).max()), 4))
