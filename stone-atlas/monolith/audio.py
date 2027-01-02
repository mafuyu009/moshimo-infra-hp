"""The sound, all synthesised: stone, water, one low drone, and weight.  audio.py out.wav"""
import json, os, sys, wave
import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve, sosfiltfilt
HERE = os.path.dirname(os.path.abspath(__file__)); TL = json.load(open(HERE + '/timeline.json')); SHARE = json.load(open(HERE + '/data/cuts.json'))['share']; SH = {s['name']: s for s in TL['shots']}; SR = 48000; END = TL['shots'][-1]['to']; N = int(END * SR); TAIL = SR * 3; rng = np.random.default_rng(11)
bed, fx, wet = (np.zeros((N + TAIL, 2)) for _ in range(3)); T = lambda d: np.arange(int(d * SR)) / SR; noise = lambda d: rng.normal(0, 1, int(d * SR)); ss = lambda a, b, x: (lambda u: u * u * (3 - 2 * u))(np.clip((x - a) / (b - a), 0, 1))
def flt(x, lo=None, hi=None, n=2): return sosfilt(butter(n, [lo, hi] if lo and hi else (lo or hi), 'band' if lo and hi else 'high' if lo else 'low', fs=SR, output='sos'), x, axis=0)
def put(bus, at, x, g=1., pan=0., send=0.):                                                          # pan: -1 left .. 1 right, or an array
    i = int(at * SR); x = x[max(0, -i):]; i = max(0, i); x = x[:len(bus) - i]; p = (np.asarray(pan)[:len(x)] if np.ndim(pan) else pan); y = np.stack([x * np.cos((p + 1) * np.pi / 4), x * np.sin((p + 1) * np.pi / 4)], 1) * 1.2 * g; bus[i:i + len(x)] += y
    if send: wet[i:i + len(x)] += y * send
hz = lambda m: 440 * 2 ** ((m - 69) / 12)
def boom(d=2.6, f0=92, f1=31, body=1., click=.5):                                                    # a very large thing landing
    t = T(d); f = f1 + (f0 - f1) * np.exp(-t * 13); s = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 2.3); s = np.tanh(s * 1.8) * body; n = flt(noise(d), hi=420) * np.exp(-t * 9) * .8; c = flt(noise(d), 900, 5200) * np.exp(-t * 55) * click; return s + n + c
def crack(d=.9, bright=1.): t = T(d); x = np.zeros(len(t)); [np.add.at(x, np.arange(len(t) - int(a * SR)) + int(a * SR), (noise(d)[:len(t) - int(a * SR)] * np.exp(-t[:len(t) - int(a * SR)] * q) * g)) for a, q, g in ((0, 90, 1.), (.011, 130, .8), (.027, 60, .7), (.052, 45, .45), (.09, 26, .3))]; return flt(x, 160, 7800 * bright) * 1.5
def grind(d, rough=17, lo=45, hi=700):                                                               # stone dragged over stone
    t = T(d); r = np.interp(t, np.arange(0, d + .1, 1 / rough), np.abs(rng.normal(0, 1, len(np.arange(0, d + .1, 1 / rough)))) ** 1.6); g = flt(noise(d), lo, hi) * (.35 + r); low = flt(noise(d), 24, 90) * 2.6 * (.5 + .5 * flt(r, hi=6)); return g * .6 + low
def pebble(): d = .16; t = T(d); f = rng.uniform(900, 3200); return (np.sin(2 * np.pi * f * t) * .4 + np.sin(2 * np.pi * f * 1.71 * t) * .25 + flt(noise(d), 1200, 7000) * .5) * np.exp(-t * rng.uniform(55, 110))
def drop(): d = .3; t = T(d); f = rng.uniform(280, 620) * (1 + t * rng.uniform(2, 4)); return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 20) * .7 + flt(noise(d), 600, 4200) * np.exp(-t * 30) * .5
def strings(notes, d, att=1.4, rel=1.2, hi=1500, hi2=None):
    t = T(d); out = np.zeros(len(t))
    for m in notes:
        for c in (-7, -2.5, 3, 8): f = hz(m + c / 100) * (1 + .0022 * np.sin(2 * np.pi * rng.uniform(4.2, 5.6) * t + rng.uniform(0, 6)) * ss(.5, 1.6, t)); p = np.cumsum(f) / SR + rng.random(); out += (2 * (p % 1) - 1) / (1 + .02 * (m - 38))
    a = flt(out, hi=hi); a = a * (1 - ss(0, d, t)) + flt(out, hi=hi2) * ss(0, d, t) if hi2 else a; return a * ss(0, att, t) * (1 - ss(d - rel, d, t)) / len(notes) ** .7 * .25
def brass(m, d, hi=900): t = T(d); p = lambda c: np.cumsum(hz(m + c / 100) * np.ones(len(t))) / SR; x = sum(2 * ((p(c) + k * .3) % 1) - 1 for k, c in enumerate((-4, 0, 5))); dark = flt(x, hi=170); lit = flt(x, hi=hi); e = ss(0, .35, t) * (1 - ss(d * .45, d, t)); return np.tanh((dark * (1 - e) + lit * e) * .7) * e * .5
def glass(m, d=3.2, br=1.): t = T(d); return sum(np.sin(2 * np.pi * hz(m) * r * t + rng.random() * 6) * g * np.exp(-t * q) for r, g, q in ((1, 1, 1.6), (2.003, .45, 2.3), (2.76, .35 * br, 3.4), (5.40, .20 * br, 6), (8.93, .10 * br, 10))) * ss(0, .004, t) * .4
def bell(m, d=6.): t = T(d); return sum(np.sin(2 * np.pi * hz(m) * r * t) * g * np.exp(-t * q) * (1 + .18 * np.sin(2 * np.pi * .9 * t)) for r, g, q in ((.5, .8, .45), (1, 1, .55), (1.19, .45, .9), (1.56, .35, 1.3), (2.0, .5, 1.1), (2.66, .25, 2.2), (4.1, .14, 4))) * ss(0, .006, t) * .35
t = np.arange(N + TAIL) / SR
# the ground: one drone and the air over the water
B_, LZ, DAWN = TL['break'], TL['laser'], SH['Dawn']['from']
dr = sum(np.sin(2 * np.pi * hz(m) * t + k) * g * (1 + .25 * np.sin(2 * np.pi * r * t + k)) for k, (m, g, r) in enumerate(((26, 1., .11), (38, .42, .17), (45, .20, .13), (50, .09, .23)))); dr = np.tanh(dr * 1.1) * .26; air = flt(rng.normal(0, 1, len(t)), 180, 900) * .020 * (1 + .6 * np.sin(2 * np.pi * .13 * t)); wash = flt(rng.normal(0, 1, len(t)), 300, 2600) * .012 * (.5 + .5 * np.sin(2 * np.pi * .21 * t + 1)) ** 2
for c, k in ((0, 1.), (1, -1.)): bed[:, c] += dr * (1 + .1 * k * np.sin(2 * np.pi * .07 * t)) + air + np.roll(wash, int(k * 400))
put(bed, .0, strings([38, 50, 57], 6.6, 1.2, 1.4, 500, 1300), .60, -.15, .35); put(bed, 3.0, strings([62, 65], 4.6, 2.2, .5, 700, 2200), .26, .25, .5)
# photo to stone
up = TL['stone'] - .18; u = T(up); put(fx, .18, np.sin(2 * np.pi * np.cumsum(620 * 2 ** (u / up * 1.3)) / SR) * (u / up) ** 2.2 * .16 + flt(noise(up), 3000, 9000) * (u / up) ** 3 * .10, 1, 0, .4)
put(fx, TL['stone'], boom(2.8, 110, 33, 1., .7), .85, 0, .30); put(fx, TL['stone'], crack(.8), .45, 0, .35); g = grind(1.5, 21, 60, 900) * ss(0, .12, T(1.5)) * (1 - ss(.9, 1.5, T(1.5))); put(fx, TL['stone'] + .03, g, .42, -np.linspace(0, .9, len(g)), .2); g = grind(1.5, 19, 60, 900) * ss(0, .12, T(1.5)) * (1 - ss(.9, 1.5, T(1.5))); put(fx, TL['stone'] + .03, g, .42, np.linspace(0, .9, len(g)), .2)
# over the rock: slow heartbeats, and the stone settling
for a in (3.25, 4.62, 5.35): put(fx, a, boom(1.9, 70, 30, .8, .1), .50 if a < 4 else .36, 0, .25)
for _ in range(16): put(fx, 3.3 + rng.random() * 2.6, pebble(), rng.uniform(.03, .10), rng.uniform(-.8, .8), .6)
g = grind(2.6, 7, 40, 300) * ss(0, .8, T(2.6)) * (1 - ss(1.9, 2.6, T(2.6))); put(fx, 3.3, g, .13, 0, .3)
# four lines of light
for k in range(4): d = 1.0; v = T(d); p = np.cumsum(hz([50, 57, 62, 65][k]) * (1 + .003 * np.sin(2 * np.pi * 31 * v))) / SR; hum = (np.tanh(3 * np.sin(2 * np.pi * p)) * .16 + flt(noise(d), 2600, 9000) * np.abs(flt(noise(d), hi=60)) * 2.2) * ss(0, .06, v) * (1 - ss(.8, 1., v)); put(fx, LZ + .20 * k, hum, .50, np.linspace(-.9, .9, len(hum)), .35); put(fx, LZ + .20 * k, boom(.8, 130, 55, .5, .4), .26, -.6, .2)
r = T(1.25); put(fx, B_ - 1.55, (flt(noise(1.25), 200, 3800) * .22 + np.sin(2 * np.pi * np.cumsum(55 * 2 ** (r / 1.25)) / SR) * .35) * (r / 1.25) ** 2.6, 1., 0, .15)
# it comes apart
put(fx, B_, boom(4.6, 150, 27, 1.35, 1.), 1.18, 0, .42); put(fx, B_, crack(1.1, 1.1), .95, -.1, .45); put(fx, B_ + .06, crack(1., .7), .5, .5, .4); put(fx, B_ + .13, crack(1., .6), .4, -.6, .4); put(fx, TL['wide'], boom(2.2, 75, 30, .8, .15), .45, 0, .3); put(fx, B_ + .02, brass(26, 3.4, 620), .75, -.2, .3); put(fx, B_ + .02, brass(33, 3.2, 700), .5, .25, .3)
d = 3.9; v = T(d); put(fx, B_ + .22, grind(d, 13, 40, 620) * ss(0, .5, v) * (1 - ss(2.5, d, v)), .40, -.25, .25); put(fx, B_ + .30, grind(d, 9, 34, 380) * ss(0, .7, v) * (1 - ss(2.6, d, v)), .40, .3, .25)
for _ in range(95): a = rng.random() ** 1.7 * 3.9; put(fx, B_ + .06 + a, pebble(), rng.uniform(.03, .17) * (1 - a / 5), rng.uniform(-.9, .9), .35)
for _ in range(26): a = .5 + rng.random() * 3.6; put(fx, B_ + a, drop(), rng.uniform(.05, .16), rng.uniform(-.8, .8), .5)
put(bed, B_ + .5, strings([34, 46, 53, 58], 5.0, 1.8, 1.0, 420, 1700), .80, .1, .4); put(bed, B_ + 1.6, strings([62, 65, 69], 3.6, 1.6, .7, 900, 2600), .34, -.2, .55)
for i in range(5): put(fx, 10.15 + .22 * i, glass([50, 57, 62, 65, 69][i], 2.2, .5), .13, [-.3, .1, .2, .3, .4][i], .5)
# one mineral at a time
G = SH['Gems']; step = (G['to'] - G['from']) / 5
for i, m in enumerate((62, 65, 69, 74, 77)): a = G['from'] + i * step; put(fx, a, boom(1.5, 105, 36 + 2 * i, .9, .45), .62, 0, .22); put(fx, a, glass(m, 3., 1.), .34, (-1) ** i * .35, .6); put(fx, a + .01, glass(m + 12, 2., .8), .10, (-1) ** i * -.4, .7); w = T(step); put(fx, a, flt(noise(step), 1500, 7000) * np.sin(np.pi * w / step) ** 2 * .05, 1., np.linspace(-.8, .8, len(w)) * (-1) ** i, .4)
put(bed, G['from'] - .1, strings([31, 43, 50, 58], 4.9, .8, .6, 600, 2000), .78, -.1, .4)
# five pillars out of the water
Q = TL['bars']; put(bed, SH['Bars']['from'] - .1, strings([33, 45, 52, 57], 5.3, .9, .7, 500, 1900), .80, .1, .4); put(bed, Q + 1.3, strings([62, 64, 69], 3.8, 1.5, .7, 800, 2600), .30, -.1, .5)
for i, sh in enumerate(SHARE):
    a = Q + .10 * (4 - i); d = 1.0 + 1.5 * (sh / 59.1) ** .5; v = T(d); big = (sh / 59.1) ** .5; pan = [-.6, -.3, 0, .3, .6][i]; put(fx, a, grind(d, 15 - 5 * big, 40, 520) * np.sin(np.pi * np.clip(v / d, 0, 1)) ** .8, .16 + .34 * big, pan, .2); put(fx, a, flt(noise(d), 500, 5200) * np.sin(np.pi * v / d) ** 2 * (.03 + .09 * big), 1., pan, .3)
    put(fx, a + d * .93, boom(1.2 + 2 * big, 80 + 40 * (1 - big), 30 + 22 * (1 - big), .5 + .8 * big, .35), .28 + .62 * big, pan * .5, .28); put(fx, a + d * .93, glass([50, 57, 62, 65, 69][i], 2.6, .5), .16, pan, .5); [put(fx, a + rng.random() * d, drop(), rng.uniform(.03, .10), pan, .5) for _ in range(int(3 + 9 * big))]
# the slices come home, and gold runs into the joints
put(bed, SH['Close']['from'] - .1, strings([33, 45, 52, 61], 3.6, .7, .5, 700, 2600), .70, 0, .4); v = T(1.9); put(fx, SH['Close']['from'] + .05, grind(1.9, 14, 40, 640) * ss(0, .2, v) * (1 - ss(1.2, 1.9, v)), .34, 0, .2)
for i, a in enumerate(TL['shut']): put(fx, a, boom(2.6 + .4 * (i == 0), 120 - 8 * i, 29 + 3 * i, 1.15, .8), [1., .82, .80, .95][i], [-.15, .15, -.1, 0][i], .32); put(fx, a, crack(.6, .8), .40, [-.4, .4, -.3, .3][i], .35); [put(fx, a + rng.random() * .7, pebble(), rng.uniform(.03, .11), rng.uniform(-.8, .8), .4) for _ in range(9)]
for k in range(40): a = TL['gold'] + 1.7 * k / 40 + rng.random() * .03; put(fx, a, glass([74, 78, 81, 86, 90, 93][k % 6] + 12 * (k % 9 == 0), 1.5, .5), .05 + .03 * np.sin(np.pi * k / 40), -.8 + 1.6 * (k / 40), .8)
v = T(1.7); put(fx, TL['gold'], np.sin(2 * np.pi * np.cumsum(hz(62) * 2 ** (v / 1.7)) / SR) * np.sin(np.pi * v / 1.7) ** 2 * .07, 1., 0, .6)
# first light
S = TL['sun']; L = END + 2 - DAWN; put(bed, DAWN + .1, strings([26, 38, 45, 50, 54], L, 1.9, 2.6, 600, 2600), 1.05, 0, .45); put(bed, S + .3, strings([62, 66, 69, 74], L - 1.1, 2.0, 2.6, 1100, 3400), .50, .1, .6); put(fx, S + .35, bell(50, 6.), .55, 0, .5); put(fx, S + 1.05, boom(4., 95, 36.7, 1., .25), .85, 0, .35); put(fx, S + 1.05, bell(38, 6.), .50, 0, .4); put(fx, S + 1.0, brass(38, 3.4, 900), .42, -.25, .4); put(fx, S + 1.0, brass(45, 3.4, 1000), .34, .25, .4)
# level rides: a held breath before the break, and a soft landing at the end
ride = 1 - .93 * ss(B_ - .42, B_ - .30, t) * (1 - ss(B_ - .012, B_ + .0, t)); quiet = 1 - .30 * ss(SH['Flank']['from'] - .3, SH['Flank']['from'] + .2, t) * (1 - ss(LZ, LZ + .3, t)); D_ = 2.9; v = T(D_); ir = np.stack([flt(rng.normal(0, 1, len(v)), 120, 5200) * np.exp(-v * 2.3) * ss(0, .02, v) for _ in range(2)], 1); ir /= np.sqrt((ir ** 2).sum(0)); rev = np.stack([fftconvolve(wet[:, c], ir[:, c])[:len(t)] for c in range(2)], 1)
duck = np.abs(fx).max(1); duck = flt(np.maximum(duck - .25, 0), hi=5, n=1); mix = bed * (quiet / (1 + 1.3 * np.maximum(duck, 0)))[:, None] * .85 + fx + rev * .62; mix *= ride[:, None]; mix = flt(mix, lo=24); mix = mix[:N]
def loud(x): import subprocess, tempfile, re; p = tempfile.mktemp('.wav'); save(p, x); e = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', p, '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr; os.remove(p); return float(re.findall(r'I:\s+(-?[\d.]+) LUFS', e)[-1]), float(re.findall(r'Peak:\s+(-?[\d.]+) dBFS', e)[-1]), float(re.findall(r'LRA:\s+(-?[\d.]+) LU', e)[-1])
def save(p, x): w = wave.open(p, 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(x, -1, 1) * 32767).astype('<i2').tobytes()); w.close()
def limit(x, top=.84): from scipy.ndimage import maximum_filter1d, gaussian_filter1d; e = maximum_filter1d(np.abs(x).max(1), 480); return x * gaussian_filter1d(np.minimum(1, top / np.maximum(e, 1e-9)), 160)[:, None]
mix /= np.abs(mix).max(); body = np.tanh(mix * 2.2) / np.tanh(2.2); g = 1.
for _ in range(4): y = limit(body * g); I, P, R_ = loud(y); g *= 10 ** ((-15. - I) / 20)
y = limit(body * g); tt = np.arange(len(y)) / SR; y *= (ss(0, .015, tt) * (1 - ss(END - 1.15, END - .03, tt)))[:, None]; save(sys.argv[1], y); print('LUFS %.1f  peak %.1f dB  range %.1f LU' % loud(y))
