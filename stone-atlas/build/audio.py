"""The sound of the film, synthesised from timeline.json and the pieces themselves: no samples, no existing music. It loops like the picture.  audio.py out.wav"""
import json, os, subprocess, sys
import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve
HERE = os.path.dirname(os.path.abspath(__file__)); T = json.load(open(os.path.join(HERE, 'timeline.json'))); SR = 48000; D = T['duration']; N = int(D * SR); rng = np.random.default_rng(4)
t = np.arange(N) / SR; TAU = 2 * np.pi; dry, wet = np.zeros((2, N)), np.zeros((2, N)); nm, (d0, d1) = T['name'], T['dive']
hz = lambda m: 440 * 2 ** ((m - 69) / 12); lock = lambda f: round(f * D) / D                                   # whole cycles per loop, so drones meet themselves
def ss(a, b, x): u = np.clip((x - a) / (b - a), 0, 1); return u * u * (3 - 2 * u)
def loopfilt(x, lo, hi): F = np.fft.rfftfreq(N, 1 / SR); S = np.fft.rfft(x); g = 1 / np.sqrt(1 + (lo / np.maximum(F, .01)) ** 6) / np.sqrt(1 + (F / hi) ** 6); return np.fft.irfft(S * g, N)
def add(x, g=1., pan=0., rev=.3): a = (pan + 1) * np.pi / 4; dry[0] += x * g * np.cos(a); dry[1] += x * g * np.sin(a); wet[0] += x * g * rev * np.cos(a); wet[1] += x * g * rev * np.sin(a)
def hit(x, at, g=1., pan=0., rev=.5): y = np.zeros(N); i = (int(at * SR) + np.arange(len(x))) % N; np.add.at(y, i, x); add(y, g, pan, rev)   # tails wrap round the loop
fade = lambda x, ms=4: x * np.minimum(1, np.arange(len(x)) / (ms * SR / 1000)) * np.minimum(1, np.arange(len(x))[::-1] / (.02 * SR))
P = np.fromfile(os.path.join(HERE, 'data/pieces.bin'), np.float32).reshape(-1, 12); LOOSE, GROUND, PEAK, TOWER, LEAF, WOOD, HEAP, SIGN, WATER, GEM = range(10)      # the same pieces as the picture: each one sounds as it lands
g1, (q0, q1) = T['ground'][1], T['part']; fire = ss(.4, 5.2, t) * (1 - ss(d0 + .6, D, t))
def many(bank, at, gain, pan, rev):
    for a, g, p in zip(at, gain, pan):
        x = bank[rng.integers(len(bank))]; i = int(a * SR); e = min(N, i + len(x)); x = x[:e - i] * g; c, s = np.cos((p + 1) * np.pi / 4), np.sin((p + 1) * np.pi / 4)
        for buf, k in ((dry, 1), (wet, rev)): buf[0, i:e] += x * c * k; buf[1, i:e] += x * s * k
def struck(f, d, parts, soft=1.): x = np.arange(int(d * SR)) / SR; y = sum(w * np.sin(TAU * f * r * x + 2 * r) * np.exp(-x * z / d) for r, w, z in parts); k = int(.006 * SR); y[:k] += rng.standard_normal(k) * np.linspace(1, 0, k) ** 2 * .35 * soft; return fade(y, .6)
STONE = lambda f: struck(f, .10, ((1, 1, 7), (1.83, .6, 9), (3.1, .35, 13), (5.3, .2, 18))); GLASS = lambda f, d=.7: struck(f, d, ((1, 1, 6), (2.76, .35, 9), (5.4, .14, 14)), .4); DRY = lambda f: struck(f, .05, ((1, 1, 8), (2.4, .5, 10)), .7)
scale = [hz(12 * o + n) for o in (6, 7, 8) for n in (2, 4, 6, 9, 11)]                # D major pentatonic

# the deep: a D drone with slow beating
for m, g, v in ((26, .10, 3), (38, .20, 4), (45, .17, 5), (50, .14, 7), (57, .08, 5), (62, .05, 4)): f = lock(hz(m)); add(sum(np.sin(TAU * f * k * t + k + .5 * np.sin(TAU * v * t / D)) / k ** 1.7 for k in (1, 2, 3, 4)) * (.75 + .25 * np.sin(TAU * v * t / D + m)), g * .9, (m % 5 - 2) * .15, .35)
# light running over the stone: a breath of air from left to right, and the grains it sparks
glass = lambda m, d=4.2: (lambda x: fade(sum(w * np.sin(TAU * hz(m) * r * x + r) * np.exp(-x * z) for r, w, z in ((1, 1, 1.1), (2.003, .32, 1.9), (3.01, .14, 3.1), (5.4, .05, 6))) * np.minimum(1, x / .012), 6))(np.arange(int(d * SR)) / SR)
hiss = [loopfilt(rng.standard_normal(N), lo, hi) for lo, hi in ((700, 1800), (1800, 4200), (4200, 9000))]; R = T['runs'][0]; L = D / R['n'] * R['part']
for k in range(R['n']):
    u = ((t - (k - R['phase']) * D / R['n']) % D) / L; on = (u < 1); at0 = ((k - R['phase']) * D / R['n']) % D; loud = 1. if at0 < 4 or at0 > D - 2.5 else .5; env = np.where(on, np.sin(np.pi * np.clip(u, 0, 1)) ** 2, 0) * loud; pan = np.clip(u * 1.6 - .8, -.8, .8); tone = sum(h * w for h, w in zip(hiss, (np.clip(1 - u * 1.4, 0, 1), np.sin(np.pi * np.clip(u, 0, 1)), np.clip(u * 1.2 - .1, 0, 1)))) * env
    for c, pw in ((0, np.cos((pan + 1) * np.pi / 4)), (1, np.sin((pan + 1) * np.pi / 4))): dry[c] += tone * pw * .20; wet[c] += tone * pw * .16
    for _ in range(int(46 * loud)): v = rng.beta(3, 3); a = ((k - R['phase']) * D / R['n'] + v * L) % D; hit(GLASS(rng.choice(scale) * 2, .35), a, .045 * loud * rng.uniform(.3, 1), v * 1.5 - .75, 1.0)
for a, m, g, pan in ((.15, 74, .16, -.3), (.95, 81, .14, .4), (1.9, 78, .16, -.1), (2.5, 85, .10, .5)): hit(glass(m), a, g, pan, 1.1)
# it breaks: one crack, then the line runs outward piece by piece
def chirp(d=.9, hi=5200, lo=190, k=8.): x = np.arange(int(d * SR)) / SR; f = lo + (hi - lo) * np.exp(-x * k) ** 1.25; return fade(np.sin(TAU * np.cumsum(f) / SR) * np.exp(-x * 5.2) * (1 + .4 * np.sin(TAU * 31 * x)), 1)
def boom(f=42, d=3., z=1.4, bend=1.2): x = np.arange(int(d * SR)) / SR; return fade(np.sin(TAU * np.cumsum(f * (1 + bend * np.exp(-x * 11))) / SR) * np.exp(-x * z), 3)
ck = T['crack']; x = np.arange(int(.5 * SR)) / SR; snap = fade(rng.standard_normal(len(x)) * np.exp(-x * 34) + .5 * np.sin(TAU * 1900 * np.exp(-x * 6) * x) * np.exp(-x * 20), .3); hit(snap, ck - .02, .42, 0, .8); hit(boom(40, 3.4), ck, .55, 0, .5); hit(chirp(1.2, 6400, 140, 8), ck + .03, .30, -.35, 1.1); hit(chirp(1., 5200, 190, 7), ck + .32, .20, .45, 1.1)
stones = [STONE(f) for f in rng.uniform(260, 1500, 36)]; q = P[P[:, 3] == LOOSE]; near = np.hypot(q[:, 0] - .02, q[:, 1] - .035) < .2; q = q[near]; many(stones, q[:, 4], .17 * rng.uniform(.3, 1, len(q)), np.clip((q[:, 0] - .02) * 7, -.9, .9), .5)
# three streams of colour: three glass chords turning round each other
for i, (ms, pan0) in enumerate((((74, 78, 85), -.6), ((69, 76, 81), .1), ((62, 73, 78), .6))):
    env = ss(q0 - .7, q0 + .8, t) * (1 - ss(q1 - .3, q1 + 1.3, t)); v = sum(np.sin(TAU * hz(m) * t + 1.3 * np.sin(TAU * (.31 + .07 * i) * t) + m) for m in ms) * (.6 + .4 * np.sin(TAU * (.9 + .17 * i) * t + 2 * i)); add(v * env, .050, pan0, 1.0)
gl = [GLASS(f, .5) for f in scale for _ in (0, 1)]; n = 260; a = q0 - .6 + (q1 + .6 - q0) * rng.beta(2.2, 2.2, n); many(gl, a, .060 * rng.uniform(.25, 1, n), rng.uniform(-.9, .9, n), 1.0)
u = np.clip((t - q1 + 1.2) / 1.9, 0, 1); add(loopfilt(rng.standard_normal(N), 250, 2400) * u ** 2.4 * (1 - ss(.93, 1, u)), .55, 0, .5); add(loopfilt(rng.standard_normal(N), 50, 240) * np.sin(np.pi * np.clip((t - q0) / (g1 - q0), 0, 1)) ** 2, 1.1, 0, .4)
# every piece of the country clicks as it drops into place
end = P[:, 4] + P[:, 5]; pan = np.clip(P[:, 0] * 1.5, -.85, .85); deep = [STONE(f) for f in rng.uniform(140, 620, 36)]; hi = [GLASS(f) for f in scale[5:]]; city = [GLASS(f * 2, .45) for f in scale[5:12]]; twig = [DRY(f) for f in rng.uniform(900, 2600, 20)]; leaf = [DRY(f) * .6 for f in rng.uniform(2600, 5200, 20)]; drop = [struck(f, .16, ((1, 1, 6), (1.5, .4, 9)), .1) for f in rng.uniform(700, 1500, 16)]
for kind, bank, g, rev in ((GROUND, deep, .105, .35), (WATER, drop, .050, .6), (PEAK, hi, .135, 1.), (TOWER, city, .125, .9), (WOOD, twig, .060, .4), (LEAF, leaf, .030, .5), (HEAP, twig, .10, .4), (SIGN, hi, .17, .9), (GEM, hi, .16, 1.1)): m = P[:, 3] == kind; many(bank, end[m], g * rng.uniform(.35, 1, m.sum()), pan[m], rev)
# the land closes, and a slow pulse carries the building
def chord(ms, at, g=1., hold=2.3):
    for i, m in enumerate(ms): x = np.arange(int(5.2 * SR)) / SR; v = sum(np.sin(TAU * hz(m) * k * (1 + e) * x + k * i) / k ** 2.1 for k in (1, 2, 3) for e in (-.0016, .0019)); hit(fade(v * np.minimum(1, x / (.35 + .08 * i)) ** 1.5 * np.exp(-np.maximum(0, x - hold) * 1.5), 8), at + .04 * i, g * (.16, .13, .13, .11, .10, .07, .05)[i], (-1) ** i * .07 * i, .8)
hit(boom(38, 4, 1.0), g1, .62, 0, .5); chord((50, 57, 62, 66, 69, 76, 81), g1 + .02); hit(glass(86, 5), T['opal'][0] + .1, .22, -.2, 1.2); hit(glass(93, 5), T['opal'][0] + .5, .14, .3, 1.2)
b0, b1 = g1 + .3, T['works'][1] + .1; arp = (62, 69, 74, 78, 81, 78, 74, 69); roots = (38, 38, 43, 43, 35, 35, 40, 42)
for k in range(int((b1 - b0) / .25)):
    a = b0 + k * .25; lift = .45 + .55 * k * .25 / (b1 - b0); bar = k // 4
    if k % 2 == 0: hit(boom(hz(roots[bar % 8]), .7, 6, .5), a, .27 * lift, 0, .25)
    hit(struck(hz(arp[k % 8] + (0, 0, 5, 5, -3, -3, 2, 4)[bar % 8] * (arp[k % 8] < 78)), .5, ((1, 1, 6), (3.98, .25, 12)), .2), a, .085 * lift * (1.25 if k % 4 == 0 else 1), (-1) ** k * .35, .7)
at = T['works'][1]; hit(boom(36.7, 4, 1.1), at, .55, 0, .5); chord((50, 57, 64, 66, 69, 73, 78), at, .95, 1.9); [hit(glass(m, 4), at + .28 * i, .13, (-1) ** i * .4, 1.2) for i, m in enumerate((78, 81, 85, 88, 90))]
# the pillars: each one is a struck note with air rushing up through it, the two tall ones heavier
for i, (a, m, tall) in enumerate(zip(T['beams'], (62, 69, 74, 78, 81), (1, .85, .45, .5, .4))):
    pan = (.05, .6, .15, .45, .4)[i]; d = T['rise'] + 1.2; x = np.arange(int(d * SR)) / SR; rise = np.minimum(1, x / .03) * np.exp(-x * 1.5)
    hit(glass(m, 5), a, .30 * (.5 + .5 * tall), pan, 1.2); hit(glass(m + 12, 4), a + .05, .12, pan, 1.2); hit(fade(np.sin(TAU * np.cumsum(hz(m - 12) * (1 - .04 * np.exp(-x * 9))) / SR) * rise + .35 * np.sin(TAU * hz(m - 5) * x) * rise, 3), a, .22 * tall, pan, .8)
    w = rng.standard_normal(len(x)); F = np.fft.rfftfreq(len(x), 1 / SR); air = np.fft.irfft(np.fft.rfft(w) * np.exp(-(np.log2(np.maximum(F, 1) / 2400) / 1.1) ** 2), len(x)); hit(fade(air * np.minimum(1, x / .25) ** 1.5 * np.exp(-x * 2.1), 4), a, .16 * (.4 + .6 * tall), pan, .9)
    if tall > .8: hit(boom(55, d, 2.6, 1.4), a, .42 * tall, pan * .4, .5)
chord((50, 57, 62, 66, 69, 74, 81), nm, 1.05, 2.6); hit(glass(86, 5), nm + .05, .24, -.2, 1.2); hit(glass(93, 5), T['country'], .18, .3, 1.2)
pad = sum(np.sin(TAU * lock(hz(m)) * t + m + .8 * np.sin(TAU * (2 + i) * t / D + i)) * (.5 + .5 * np.sin(TAU * (3 + i) * t / D + 2 * i)) for i, m in enumerate((62, 66, 69, 73, 76))); add(pad * (.25 + .75 * fire), .060, 0, .9)
# falling back into the stone, and the cracks closing
q = P[P[:, 3] == LOOSE]; r = np.hypot(q[:, 0] - .02, q[:, 1] - .035); m = r < .2; many(gl, D - 1.05 + .55 * r[m] / .2 + .15 * q[m, 8], .055 * rng.uniform(.3, 1, m.sum()), np.clip((q[m, 0] - .02) * 7, -.9, .9), 1.0)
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
