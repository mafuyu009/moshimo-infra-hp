"""Synthesises the soundtrack from timeline.json: no samples, no existing music.   audio.py out.wav"""
import json, os, subprocess, sys
import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve
HERE = os.path.dirname(os.path.abspath(__file__)); T = json.load(open(f'{HERE}/timeline.json')); OUT = sys.argv[1]
SR = 48000; N = int(T['duration'] * SR); rng = np.random.default_rng(7); dry = np.zeros((2, N + SR * 6)); wet = np.zeros_like(dry); B = T['beat']
t_ = lambda d: np.arange(int(d * SR)) / SR
def filt(x, lo=None, hi=None, o=2):
    if lo: x = sosfilt(butter(o, lo, 'highpass', fs=SR, output='sos'), x)
    if hi: x = sosfilt(butter(o, hi, 'lowpass', fs=SR, output='sos'), x)
    return x
def put(x, at, g=1., pan=0., rev=.25):
    i = int(max(0, at) * SR); x = x[:dry.shape[1] - i] * g; a = (pan + 1) * np.pi / 4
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

# bed: a low D that thins out for the pillar and opens for the ending
d = T['duration']; t = t_(d); hold = lambda *k: np.interp(t, [a for a, _ in k], [b for _, b in k])
bed = sum(np.sin(2 * np.pi * f * t + p) * a * (1 + .25 * np.sin(2 * np.pi * r * t + p)) for f, a, r, p in ((hz(38), 1, .13, 0), (hz(38) * 1.004, .7, .1, 1), (hz(45), .34, .17, 2), (hz(50), .24, .21, 3), (hz(51), .07, .08, 4)))
put(soft(bed, 60), 0, .085, 0, .3) if False else put(soft(bed * hold((0, .8), (T['lock'], .8), (T['land'], 1), (T['pillar'], .55), (T['quake'], 1.1), (T['fire'], 1.1), (T['end'] - .1, .9), (T['end'], .35), (d, .3)), 60), 0, .085, 0, .3)
air = filt(noise(d), 500, 5200) * hold((0, .8), (d, .8)); put(soft(air, 60), 0, .006, .2, .5)
for b in range(int(T['lock'] / B), int(T['end'] / B)):    # pulse
    at = b * B
    if T['pillar'] <= at < T['quake']: put(drum(48, .5, 1.2, .05), at, .10) if b % 4 == 0 else None; continue
    if at > T['land'] - 2 * B and at < T['land']: continue
    put(drum(50, .55, 1.6, .08), at, .22 if b % 2 == 0 else .12); put(tick(6200), at + B / 2, .05, .35); put(tick(5200), at + B * .75, .03, -.35)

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
for m, p in ((50, -.4), (57, .4), (62, 0), (67, .2)): a = t_(2.8); put(soft(np.sin(2 * np.pi * hz(m) * a) + .3 * np.sin(2 * np.pi * hz(m) * 2.002 * a), 500), T['end'], .030, p, .8)

ir_t = t_(2.4); tail = [fftconvolve(wet[c], filt(rng.standard_normal(len(ir_t)), 180, 6500) * np.exp(-ir_t * 3.1) * .055)[:N] for c in (0, 1)]; mix = dry[:, :N] + np.array(tail)
mix = np.array([filt(m, 28) for m in mix]); mix *= np.minimum(1, np.arange(N)[::-1] / (.10 * SR)); raw = OUT + '.raw.wav'
def limit(x, c=.80):                                      # look-ahead peak control
    from scipy.ndimage import maximum_filter1d, uniform_filter1d
    p = maximum_filter1d(np.abs(x).max(0), int(.006 * SR)); g = np.minimum(1, c / np.maximum(p, 1e-9)); return x * uniform_filter1d(-maximum_filter1d(-g, int(.012 * SR)), int(.006 * SR))
import wave
def save(x, f): w = wave.open(f, 'wb'); w.setnchannels(2); w.setsampwidth(3); w.setframerate(SR); w.writeframes(((x.T.clip(-1, 1) * 8388607).astype('<i4').reshape(-1, 1).view('u1').reshape(-1, 4)[:, :3]).tobytes()); w.close()
def lufs(f): e = subprocess.run(['ffmpeg', '-hide_banner', '-i', f, '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr.split('Summary:')[1]; return float(e.split('I:')[1].split()[0]), float(e.split('Peak:')[1].split()[0])
g = .5
for _ in range(5): save(limit(mix * g), OUT); I, P = lufs(OUT); g *= 10 ** ((-14 - I) / 20)
print(f'{I} LUFS, peak {P} dBFS'); m = limit(mix * g).mean(0)
rms = [20 * np.log10(np.sqrt(np.mean(m[int(a * SR):int((a + .25) * SR)] ** 2)) + 1e-9) for a in np.arange(0, d - .01, .25)]; print('level per 0.25 s:', ' '.join(f'{v:.0f}' for v in rms))
