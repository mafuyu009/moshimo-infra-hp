"""Paints the surfaces: tex.py <out dir>.  Every picture repeats without a seam.  rock.png: R height, G colour, B wetness.  veins.png: R gold, G thin cracks.  m0..m4.png: the five minerals, polished."""
import sys
import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import gaussian_filter, map_coordinates, distance_transform_edt
OUT = sys.argv[1]; N = 2048; rng = np.random.default_rng(11); G = np.stack(np.meshgrid(np.arange(N), np.arange(N), indexing='ij')).astype(float); K = np.fft.fftfreq(N) * N
def noise(f, sy=1., sx=1., w=.5): k = np.hypot(K[:, None] * sy, K[None] * sx) / f; n = np.fft.ifft2(np.fft.fft2(rng.normal(0, 1, (N, N))) * np.exp(-((k - 1) / w) ** 2)).real; return n / n.std()
def warp(a, dy, dx): return map_coordinates(a, [G[0] + dy, G[1] + dx], order=1, mode='wrap')
def fbm(f, o, g=.55, **k): return sum(noise(f * 2 ** i, **k) * g ** i for i in range(o)) / sum(g ** (2 * i) for i in range(o)) ** .5
unit = lambda a, lo=1, hi=99: np.clip((a - np.percentile(a, lo)) / (np.percentile(a, hi) - np.percentile(a, lo)), 0, 1)
ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1)); save = lambda n, a: Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).save(f'{OUT}/{n}.png')
ridge = lambda f, o: unit(sum((1 - np.abs(noise(f * 2 ** i)) * 1.2) * .56 ** i for i in range(o)))
# rough rock: ridges, broken facets, pits
d1, d2 = noise(5) * 30, noise(6) * 30; h = warp(ridge(7, 7), d1, d2) * .62 + warp(unit(fbm(3, 8, .6)), d2, d1) * .30 + np.abs(warp(noise(16, 1, 3.2), d1, d1)) * .05; pits = ss(1.2, 2.1, fbm(46, 3)); h -= pits * .16; save('rock', np.dstack([unit(h, .2, 99.8), unit(fbm(4, 7, .7) + .5 * noise(70)), unit(fbm(5, 5))]))
# gold: long cracks running the same way, splitting and meeting
S = 2; im = Image.new('L', (N * S, N * S)); thin = Image.new('L', (N * S, N * S)); D = ImageDraw.Draw(im); E = ImageDraw.Draw(thin)
def crack(x, y, a, w, n, depth):
    for i in range(n):
        a += rng.normal(0, .16) + (A0 - a) * .10; L = rng.uniform(26, 62) * S; x2, y2 = x + np.cos(a) * L, y + np.sin(a) * L; ww = w * (.55 + .9 * abs(np.sin(i * .9 + x)) ** 2) * min(1, (n - i) / 6)
        for ox in (-N * S, 0, N * S):
            for oy in (-N * S, 0, N * S): (D if depth < 2 else E).line([x + ox, y + oy, x2 + ox, y2 + oy], fill=255, width=max(1, int(ww * S)))
        x, y = x2 % (N * S), y2 % (N * S)
        if depth < 3 and rng.random() < (.16 if depth else .22): crack(x, y, a + rng.choice([-1, 1]) * rng.uniform(.35, .8), w * .55, int(n * rng.uniform(.3, .6)), depth + 1)
A0 = .95
for k in range(7): crack(rng.uniform(0, N * S), rng.uniform(0, N * S), A0, rng.uniform(4.5, 8), 46, 0)
sm = lambda i: np.asarray(i.resize((N, N), Image.LANCZOS), float) / 255
v, c = sm(im), sm(thin); jx, jy = noise(40) * 2.2, noise(40) * 2.2; v, c = warp(v, jx, jy), warp(c, jx, jy); body = np.clip(gaussian_filter(v, 2.2, mode='wrap') * 1.9, 0, 1); save('veins', np.dstack([np.clip(v * .6 + body ** 2 * .8, 0, 1), np.clip(c, 0, 1), np.clip(gaussian_filter(v, 14, mode='wrap') * 3.2, 0, 1)]))
# polished minerals
flow = lambda s: warp(fbm(2.2, 7, .58, sy=.5, sx=1.7), noise(2) * s, noise(3) * s); mix = lambda a, b, t: np.asarray(a)[None, None] * (1 - t[..., None]) + np.asarray(b)[None, None] * t[..., None]
f = unit(flow(190)); band = unit(np.sin(f * 30 + noise(6)) * .5 + f * 2); blue = ss(.5, 1, unit(warp(noise(3), d1 * 3, d2 * 3))) * ss(.3, .9, unit(fbm(5, 3, .5, sy=.6, sx=1.6)))                       # plagioclase: slate blue with flashes
save('m0', mix((.016, .031, .048), (.070, .108, .142), band) + blue[..., None] * np.array([.008, .085, .20]) * .9)
f = unit(flow(150)); gr = unit(fbm(30, 4)); save('m1', mix((.004, .017, .013), (.021, .066, .047), unit(np.sin(f * 24) * .35 + f + gr * .35)) + ss(.93, 1, gr)[..., None] * np.array([.03, .08, .06]))    # pyroxene: bottle green to black
f = unit(flow(120)); save('m2', mix((.030, .027, .030), (.175, .058, .022), ss(.55, .97, unit(np.sin(f * 40) * .45 + f * 1.4 + .5 * unit(fbm(8, 5))))))                          # iron oxide: steel and rust
f = unit(flow(90)); gr = unit(warp(ridge(9, 6), d1, d2)); save('m3', mix((.012, .024, .005), (.085, .125, .026), unit(f * .5 + gr ** 1.6 * .8)))                                                              # olivine
f = unit(flow(140)); gr = unit(warp(ridge(5, 7), d1, d2)); save('m4', mix((.17, .20, .225), (.66, .70, .72), unit(f * .4 + gr ** 2 * .8)))                                                                        # quartz

w = sum(noise(f, 2.0, 1., .35) * a for f, a in ((9, 1.), (17, .62), (33, .36), (64, .20), (120, .10))); w = -np.abs(unit(w, .1, 99.9) * 2 - 1) ** 1.3; save('wave', np.repeat(unit(w, .1, 99.9)[..., None], 3, 2))      # the sea's surface

d = unit(fbm(2.5, 7, .6)); q = np.hypot(G[0] - N / 2, G[1] - N / 2) / (N / 2); save('dust', np.repeat((ss(1., .25, q + (d - .5) * .9) * (.35 + .65 * d))[..., None], 3, 2)[::4, ::4])
