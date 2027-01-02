"""Carves Mt. Fuji out of one block of rock and slices it: geo.py ../fuji/data/dem.npy <out dir>
Units are kilometres, x to the right and y away from the camera (the direction the opening photo was taken from), z = 0 at 1,000 m above sea level.
The five slices hold 59.1 / 34.7 / 3.7 / 1.8 / 0.7 % of the volume above the water, so each slice is as big as its share of the rock."""
import json, math, sys
import numpy as np
from scipy.ndimage import gaussian_filter, map_coordinates
DEM, OUT = sys.argv[1:3]; dem = np.load(DEM); N, KM, AZ = len(dem), 32., math.radians(35.7); rng = np.random.default_rng(7)
SEA, SHARE = .74, [59.1, 34.7, 3.7, 1.8, .7]                                                     # water level (1,740 m), shares from the base up
def real(x, y): e, n = -x * math.cos(AZ) - y * math.sin(AZ), x * math.sin(AZ) - y * math.cos(AZ); return map_coordinates(dem, [(.5 - n / KM) * N - .5, (e / KM + .5) * N - .5], order=3) / 1000 - 1
M, R = 1500, 5.3; g = np.linspace(-R, R, M); X, Y = np.meshgrid(g, g); px = 2 * R / (M - 1)
def noise(wave):                                                                                  # smooth noise with the given wavelength in km, unit spread
    f = np.fft.fft2(rng.normal(0, 1, (M, M))); k = np.hypot(np.fft.fftfreq(M)[:, None], np.fft.fftfreq(M)[None]) / px * wave; n = np.fft.ifft2(f * np.exp(-((k - 1) / .45) ** 2)).real; return n / n.std()
h = real(X, Y); r = np.hypot(X, Y); th = np.arctan2(Y, X); warp = .28 * noise(2.2) + .12 * noise(.8)
soft = lambda a, km: gaussian_filter(a, km / px, mode='nearest'); land = h; h = soft(h, .012) + (1.25 * (soft(h, .012) - soft(h, .13)) + .25 * (soft(h, .13) - soft(h, .4))) * (1 - .75 * np.clip(1.25 - r / .8, 0, 1))      # the real gullies, cut deeper
shore = 4.15 + warp; h = h - np.clip((r - shore) / .5, 0, 4) ** 1.5 * .9                                                                # the block ends in the sea
slope = np.hypot(*np.gradient(h, px)); ridg = lambda w: 1 - np.abs(noise(w)) * 1.25
big = 1 - np.abs(soft(noise(1.15), .02)) * 1.1; rough = .035 * big * np.clip((r - 2.4) / 1.6, 0, 1) + .020 * ridg(.34) + .0085 * ridg(.15) + .0036 * ridg(.07) + .0016 * ridg(.036)
crag = gaussian_filter(np.clip((slope - .42) / .5, 0, 1), 3); top = np.clip(1 - r / .5, 0, 1); h = h + rough * (.42 + .75 * crag) * (1 - .6 * top)
hollow = soft(land, .02) - soft(land, .15); ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
snow = ss(-.05, .07, land - 1.66 - hollow * 15 + .09 * noise(.9) + .035 * noise(.16) - .25 * np.clip(slope - .75, 0, 1))                        # white lies high up and runs down the gullies
gem = .62 * noise(1.5) + .25 * noise(.55) + .06 * noise(.12)                                                                                   # where the skin is broken open
# tilted cuts, each placed where the volume above it is exactly the share of the slices above it
tilt = [(.050, -.075), (-.085, -.055), (.075, -.070), (-.060, -.080)]; cell = px * px; cuts = []; total = np.clip(h - SEA, 0, None).sum() * cell
for i, (ax, ay) in enumerate(tilt):
    want = sum(SHARE[i + 1:]) / 100 * total; lo, hi = SEA, 3.
    for _ in range(40): mid = (lo + hi) / 2; v = np.clip(h - np.maximum(mid + ax * X + ay * Y, SEA), 0, None).sum() * cell; lo, hi = (mid, hi) if v > want else (lo, mid)
    cuts.append([ax, ay, lo])
idx = np.arange(M * M).reshape(M, M); q = np.stack([idx[:-1, :-1], idx[:-1, 1:], idx[1:, 1:], idx[1:, :-1]], -1).reshape(-1, 4); tri = np.concatenate([q[:, [0, 1, 2]], q[:, [0, 2, 3]]]); V = np.stack([X, Y, h, snow, gem], -1).reshape(-1, 5)
edge = {}
def clip(V, T, d, keep):                                                                          # cuts triangles along d = 0 and keeps the side with the given sign
    d = d * keep; s = d[T] > 0; n = s.sum(1); out = [T[n == 3]]; extra = []; base = len(V)
    for k in (1, 2):
        t = T[n == k]; f = s[n == k]
        if not len(t): continue
        o = np.argmax(f if k == 1 else ~f, 1); t = np.stack([t[np.arange(len(t)), (o + j) % 3] for j in range(3)], 1); a, b, c = t.T; e = lambda p, q: V[p] + (V[q] - V[p]) * (d[p] / (d[p] - d[q]))[:, None]; ab, ac = e(a, b), e(a, c); m = len(t); edge[k] = np.stack([ab, ac], 1); i1 = base + np.arange(m); i2 = i1 + m; base += 2 * m; extra += [ab, ac]
        out += [np.stack([a, i1, i2], 1)] if k == 1 else [np.stack([i1, b, c], 1), np.stack([i1, c, i2], 1)]
    return np.concatenate([V] + extra), np.concatenate(out)
def tidy(V, T): u, i = np.unique(T, return_inverse=True); return V[u].astype(np.float32), i.reshape(-1, 3).astype(np.int32)
plane = lambda V, c: c[2] + c[0] * V[:, 0] + c[1] * V[:, 1]; out = {}; keep = (V[:, 2][tri] > -.12).any(1); tri = tri[keep]; out['whole_v'], out['whole_t'] = tidy(V, tri)
for i in range(5):
    v, t = V, tri
    if i: v, t = clip(v, t, v[:, 2] - plane(v, cuts[i - 1]), 1)
    if i < 4: v, t = clip(v, t, v[:, 2] - plane(v, cuts[i]), -1)
    out[f's{i}_v'], out[f's{i}_t'] = tidy(v, t)
    if i < 4:
        v, t = clip(V, tri, V[:, 2] - plane(V, cuts[i]), 1); out[f'l{i}'] = np.concatenate([edge[1], edge[2]])[:, :, :3].astype(np.float32); v = v.copy(); v[:, 2] = plane(v, cuts[i]); out[f'c{i}_v'], out[f'c{i}_t'] = tidy(v, t)
np.savez(OUT + '/rock.npz', **out); json.dump({'sea': SEA, 'cuts': cuts, 'share': SHARE, 'volume_km3': total, 'top': float(h.max())}, open('data/cuts.json', 'w'), indent=1)
print('volume', round(total, 1), 'km3, summit', h.max().round(3), 'cuts at', [round(c[2], 3) for c in cuts], {k: len(v) for k, v in out.items() if k.endswith('_t')})
