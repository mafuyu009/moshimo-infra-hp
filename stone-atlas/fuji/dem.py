"""Real elevation of Mt. Fuji from the public Terrain Tiles on AWS (terrarium PNG, zoom 13).  dem.py data/dem.npy   -> 1800 x 1800 heights in metres, 32 km square, north up, centred on the summit"""
import io, sys, urllib.request
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from PIL import Image
from scipy.ndimage import map_coordinates
Z, LAT, LON, KM, N = 13, 35.3606, 138.7274, 32., 1800; n = 2 ** Z; tx = lambda lon: (lon + 180) / 360 * n; ty = lambda la: (1 - np.arcsinh(np.tan(np.radians(la))) / np.pi) / 2 * n
g = ((np.arange(N) + .5) / N - .5) * KM; X, Y = np.meshgrid(g, -g); lat = LAT + Y / 110.95; lon = LON + X / (111.32 * np.cos(np.radians(LAT))); r, c = ty(lat), tx(lon); x0, y0 = int(c.min()), int(r.min()); w, h = int(c.max()) - x0 + 1, int(r.max()) - y0 + 1; big = np.zeros((h * 256, w * 256))
def get(a): x, y = a; im = np.asarray(Image.open(io.BytesIO(urllib.request.urlopen(f'https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{Z}/{x + x0}/{y + y0}.png', timeout=40).read())).convert('RGB'), float); big[y * 256:y * 256 + 256, x * 256:x * 256 + 256] = im[..., 0] * 256 + im[..., 1] + im[..., 2] / 256 - 32768
with ThreadPoolExecutor(8) as ex: list(ex.map(get, [(x, y) for x in range(w) for y in range(h)]))
e = map_coordinates(big, [(r - y0) * 256 - .5, (c - x0) * 256 - .5], order=1, mode='nearest').astype(np.float32); np.save(sys.argv[1], e); i = np.unravel_index(e.argmax(), e.shape); print('tiles', w, h, 'top', e.max(), 'at km', g[i[1]].round(2), (-g[i[0]]).round(2), 'low', e.min())
