"""Elevation of Australia on the film's own map, from the public Terrain Tiles on AWS (terrarium PNG, zoom 5).  dem.py ../assets/AUS.json data/dem.npy"""
import io, json, math, sys, urllib.request
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from PIL import Image
from scipy.ndimage import map_coordinates
from geo import frame
Z = 5; n = 2 ** Z; tx = lambda lon: (lon + 180) / 360 * n; ty = lambda la: (1 - np.arcsinh(np.tan(np.radians(la))) / np.pi) / 2 * n
x0, x1, y0, y1 = int(tx(110)), int(tx(156)), int(ty(-8)), int(ty(-45)); big = np.zeros(((y1 - y0 + 1) * 256, (x1 - x0 + 1) * 256))
def get(a): x, y = a; im = np.asarray(Image.open(io.BytesIO(urllib.request.urlopen(f'https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{Z}/{x}/{y}.png', timeout=40).read())).convert('RGB'), float); big[(y - y0) * 256:(y - y0 + 1) * 256, (x - x0) * 256:(x - x0 + 1) * 256] = im[..., 0] * 256 + im[..., 1] + im[..., 2] / 256 - 32768
with ThreadPoolExecutor(8) as ex: list(ex.map(get, [(x, y) for x in range(x0, x1 + 1) for y in range(y0, y1 + 1)]))
_, to, back = frame(sys.argv[1]); N = 600; g = (np.arange(N) + .5) / N * 1.5 - .75; X, Y = np.meshgrid(g, g); lon, lat = back(X, Y); r = (ty(lat) - y0) * 256 - .5; c = (tx(lon) - x0) * 256 - .5
e = map_coordinates(big, [r, c], order=1, mode='nearest'); np.save(sys.argv[2], e.astype(np.float32)); print('tiles', big.shape, 'elevation on land', np.percentile(e[e > 0], [5, 50, 95, 99.9]).round())
