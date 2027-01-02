"""Turns the landscape photo into the 9:16 opening picture: plate.py photo/fuji.jpg data
Writes data/plate.jpg (sky continued upwards, trees fading into the dark below) and data/mask.png (red: the mountain's own outline from the terrain, green: the trees in front of it)."""
import json, math, sys
import numpy as np
from PIL import Image, ImageFilter
from scipy.ndimage import binary_closing, binary_opening, gaussian_filter, map_coordinates, label
SRC, OUT = sys.argv[1:3]; W, H, Z = 1080, 1920, 1.3; im = Image.open(SRC).convert('RGB'); w, h = im.size; a = np.asarray(im, float)
cam = json.load(open('camera.json')); ox, oy = W / 2 - w * Z / 2, H / 2 - h * Z / 2
X, Y = np.meshgrid((np.arange(W) + .5 - ox) / Z, (np.arange(H) + .5 - oy) / Z)           # every film pixel as a place in the photo
big = np.asarray(im.resize((round(w * Z * 2), round(h * Z * 2)), Image.LANCZOS).filter(ImageFilter.UnsharpMask(3.2, 55, 2)), float)
pic = np.dstack([map_coordinates(big[..., k], [np.clip(Y, .5, h - .5) * Z * 2 - .5, np.clip(X, .5, w - .5) * Z * 2 - .5], order=1, mode='nearest') for k in range(3)])
# sky: the photo's own gradient, carried on above its top edge
sky = np.load(OUT + '/skyline.npy'); yy, xx = np.mgrid[0:h:6, 0:w:6]; ok = yy < sky[xx] - 14; f = lambda x, y: np.stack([np.ones_like(x), x, y, x * x, x * y, y * y], -1); x1, y1 = xx[ok] / w - .5, yy[ok] / h
fit = np.linalg.lstsq(f(x1, y1), a[yy[ok], xx[ok]], rcond=None)[0]; ty = Y / h; ty = np.where(ty < .05, .05 - .55 * (1 - np.exp((ty - .05) / .55)), ty); smooth = np.clip(f(X / w - .5, ty) @ fit, 0, 255); k = np.clip((Y - 12) / 60, 0, 1)[..., None]; k = k * k * (3 - 2 * k); rng = np.random.default_rng(3)
pic = pic * k + (smooth + gaussian_filter(rng.normal(0, 2.2, (H, W)), .8)[..., None]) * (1 - k)
# below the photo: a dark lake that mirrors it, so the picture fills the screen and matches the last scene
line = int(oy + h * Z * .985); dy = np.arange(H - line)[:, None]; n1 = gaussian_filter(rng.normal(0, 1, (H - line, W)), (1.6, 42), mode='wrap'); n2 = gaussian_filter(rng.normal(0, 1, (H - line, W)), (4, 120), mode='wrap'); n1 /= n1.std(); n2 /= n2.std(); wave = (n1 * .6 + n2 * .8) * (1.5 + dy * .022); up = gaussian_filter(pic, (2.2, .8, 0))
near = np.exp(-dy / 16.)[..., None]; mir = np.dstack([map_coordinates(up[..., k], [np.clip(line - 1 - dy - wave * 2.2, 0, H - 1), np.clip(np.arange(W)[None] + wave * 1.5, 0, W - 1)], order=1) for k in range(3)]); dim = (.50 - .22 * dy / (H - line))[..., None]; pic[line:] = mir * dim * np.array([.80, .95, 1.0]) * (1 - .55 * near) + np.array([2., 8., 10.])
# trees: darker and greener than the slope behind them
g = gaussian_filter(a, (1, 1, 0)); R, G, B = g[..., 0], g[..., 1], g[..., 2]; lum = g @ [.3, .59, .11]; yi, xi = np.mgrid[0:h, 0:w]; t = ((B - G < 9) & (lum < 84) | (lum < 32)) & (yi > 352); t = binary_closing(t, iterations=2); lab, n = label(t); keep = np.unique(lab[-90:]); t = np.isin(lab, keep[keep > 0]) | (yi > h * .93); t = binary_closing(t, iterations=3)
trees = np.where(Y > h - 4, 1., map_coordinates(gaussian_filter(t.astype(float), .9), [np.clip(Y, 0, h - 1) - .5, np.clip(X, 0, w - 1) - .5], order=1, mode='nearest'))
# the terrain's outline seen from the same place
from pieces_height import height
f0, ez, pitch, yaw = cam['f'], cam['eye'][2], cam['pitch'], cam['yaw']; cols = np.arange(0, W, 4) + .5; an = yaw + np.arctan((cols - W / 2) / W / f0); r = np.linspace(.5, 1.25, 700)[:, None]; px, py = cam['eye'][0] + r * np.sin(an), cam['eye'][1] + r * np.cos(an); m = np.where(px ** 2 + py ** 2 < .485 ** 2, (height(px, py) - ez) / (r * np.cos(an - yaw)), -9).max(0)
top = H / 2 - (m * math.cos(pitch) - math.sin(pitch)) / (math.cos(pitch) + m * math.sin(pitch)) * f0 * W; top = np.interp(np.arange(W) + .5, cols, top); py_ = np.arange(H)[:, None] + .5; hole = np.clip((py_ - top - 3) / 3, 0, 1)
want = oy + np.interp((np.arange(W) + .5 - ox) / Z, np.arange(w), sky) * Z; print('outline misses the photo by', np.abs(top - want)[40:-40].mean().round(1), 'px on average, at most', np.abs(top - want)[40:-40].max().round(1))
Image.fromarray(np.clip(pic, 0, 255).astype(np.uint8)).save(OUT + '/plate.jpg', quality=96, subsampling=0); Image.fromarray((np.dstack([hole, trees, 0 * trees]) * 255).astype(np.uint8)).save(OUT + '/mask.png')
