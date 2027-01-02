"""Takes the landscape photo apart for the 9:16 opening: plate.py photo/fuji.jpg data
  data/plate.jpg  the mountain without the trees in front of it (what the pieces carry away), over a lake that mirrors only the trees
  data/trees.png  the trees alone, cut out with soft edges: they stay where they are.  Below them the lake with the full mirror image
  data/sky.jpg    the sky alone, for when the mountain has gone
  data/mask.png   red: the mountain's outline according to the terrain, blue: the lake
plate + trees = the photo as it was taken, with more sky above and a lake below."""
import json, math, sys
import numpy as np
from PIL import Image, ImageFilter
from scipy.ndimage import binary_closing, binary_dilation, binary_erosion, binary_opening, binary_fill_holes, gaussian_filter, map_coordinates, label, median_filter
from pieces_height import height
SRC, OUT = sys.argv[1:3]; W, H, Z = 1080, 1920, 1.3; im = Image.open(SRC).convert('RGB'); w, h = im.size; a = np.asarray(im, float); rng = np.random.default_rng(3)
cam = json.load(open('camera.json')); ox, oy = W / 2 - w * Z / 2, H / 2 - h * Z / 2; yi, xi = np.mgrid[0:h, 0:w]; sky = median_filter(np.load(OUT + '/skyline.npy'), 21)
X, Y = np.meshgrid((np.arange(W) + .5 - ox) / Z, (np.arange(H) + .5 - oy) / Z)           # every film pixel as a place in the photo
def film(x, sharp=True):                                                                    # photo pixels -> film pixels
    if x.ndim == 2: return film(np.repeat(x[..., None], 3, 2) * 255, False)[..., 0] / 255
    b = Image.fromarray(np.clip(x, 0, 255).astype(np.uint8)).resize((round(w * Z * 2), round(h * Z * 2)), Image.LANCZOS); b = np.asarray(b.filter(ImageFilter.UnsharpMask(3.2, 55, 2)) if sharp else b, float)
    return np.dstack([map_coordinates(b[..., k], [np.clip(Y, .5, h - .5) * Z * 2 - .5, np.clip(X, .5, w - .5) * Z * 2 - .5], order=1, mode='nearest') for k in range(3)])
def fill(x, known):                                                                         # carries the known colours into the gaps, finest scale first
    out, done = x * known[..., None], known.astype(float)
    for s in (1.5, 3, 6, 12, 24, 48, 96): n = gaussian_filter(known.astype(float), s); v = np.dstack([gaussian_filter(x[..., k] * known, s) for k in range(3)]) / np.maximum(n, 1e-9)[..., None]; k = (1 - done) * np.clip(n / .12, 0, 1); out += v * k[..., None]; done += k
    return out / np.maximum(done, 1e-6)[..., None]
# trees: needles are as green as they are blue, the slope and its rocks are much bluer, snow is much brighter
tone = lambda x: x @ [.3, .59, .11]; blue = lambda x: x[..., 2] - x[..., 1]; g = gaussian_filter(a, (.6, .6, 0)); T, C = tone(a), blue(g); ground = yi > sky[xi] + 2; lum = tone(gaussian_filter(a, (1, 1, 0)))
t = ((C < 8) & (T < 85) | (T < 34)) & (yi > 352) | (yi > h * .93); lab, n = label(binary_dilation(t, np.ones((5, 3), bool))); t &= np.isin(lab, np.unique(lab[-1]))
side = np.dstack([median_filter(a[..., k], (1, 11)) for k in range(3)]); line1 = np.abs(gaussian_filter(T - tone(side), (2, 0))); bright = np.clip((tone(side) - 95) / 45, 0, 1)
column = binary_dilation(t, np.ones((1, 3), bool)); trunk = binary_closing(column, np.ones((17, 1), bool)) & ~t & ((line1 > 4) | (C < 16)) & (bright < .5); trunk &= binary_opening(trunk, np.ones((3, 1), bool)) & ~binary_opening(trunk, np.ones((1, 5), bool)); t |= trunk      # the bare trunk between two rows of branches
near = binary_dilation(t, iterations=7); S = fill(a, ~near & ground); stray = near & ((tone(S) - T > 9) | (blue(S) * .7 > C)) & (tone(S) < 110); wide = binary_dilation(t, iterations=3) | binary_dilation(stray)
# bare shoots against the slope, a pixel wide: simply taken out
band = binary_dilation(t, np.array([[1, 1, 1]] * 35 + [[0, 0, 0]] * 34, bool)) & ~t; cut = gaussian_filter(binary_dilation(band & (line1 > 2.2 + 12 * bright), np.ones((5, 3), bool)).astype(float), .6)[..., None]; a = a * (1 - cut) + side * cut
# the slope behind them: colours carried on from what shows between the trees, with a little grain
rock = ~wide & ground & (lum < 112); low = np.clip((yi - 425) / 45, 0, 1)[..., None]; base = fill(a, ~wide & ground) * (1 - low) + fill(a, rock) * low; base *= 1 - .30 * np.clip((yi - 470) / 120, 0, 1)[..., None]; ridge = lambda sy, sx, k: (lambda q: q / q.std() * k)(gaussian_filter(rng.normal(0, 1, (h, w)), (sy, sx))); slope = np.clip(base * (1 + (ridge(7, 3.5, .06) + ridge(20, 11, .10) + ridge(.8, .8, .03))[..., None]), 0, 255)
soft = gaussian_filter(wide.astype(float), 1.2)[..., None]; clean = a * (1 - soft) + slope * soft
# how much of each pixel is tree: by colour against the slope, by brightness against the snow
S = fill(a, ~wide & ground); dark = fill(a, binary_erosion(t) & (T < 58)); snow = np.clip((tone(S) - 95) / 45, 0, 1); cs = np.maximum(blue(S), 14) * .8
al = np.clip((cs - C) / (cs - 2), 0, 1) * (1 - snow) + np.clip((tone(S) - T) / np.maximum(tone(S) - 50, 20), 0, 1) * np.clip((26 - C) / 12, 0, 1) * snow; al *= np.clip(gaussian_filter(wide.astype(float), .8) * 1.6, 0, 1); al[binary_erosion(t)] = 1; al[yi > h * .93] = 1
leaf = np.clip((a - (1 - al[..., None]) * clean) / np.maximum(al, .25)[..., None], 0, 255); edge = np.clip(gaussian_filter((~t).astype(float), 1.5) * 4, 0, 1)[..., None]; leaf = leaf * (1 - edge) + np.minimum(leaf, dark * 1.35 + 8) * edge      # no snow or haze left on the rims
err = np.abs(leaf * al[..., None] + clean * (1 - al[..., None]) - a).mean(2); print('trees put back over the clean slope differ from the photo by', err[yi > 352].mean().round(2), 'of 255 on average')
# the sky: the photo's own gradient, carried on above its top edge and behind the mountain
yy, xx = np.mgrid[0:h:6, 0:w:6]; ok = yy < sky[xx] - 14; f = lambda x, y: np.stack([np.ones_like(x), x, y, x * x, x * y, y * y], -1); fit = np.linalg.lstsq(f(xx[ok] / w - .5, yy[ok] / h), a[yy[ok], xx[ok]], rcond=None)[0]; ty = Y / h; ty = np.where(ty < .05, .05 - .55 * (1 - np.exp((ty - .05) / .55)), ty)
smooth = np.clip(f(X / w - .5, np.minimum(ty, .55)) @ fit, 0, 255) + gaussian_filter(rng.normal(0, 2.2, (H, W)), .8)[..., None]; k = np.clip((Y - 12) / 60, 0, 1)[..., None]; k = k * k * (3 - 2 * k)
line_ = oy + np.interp((np.arange(W) + .5 - ox) / Z, np.arange(w), sky) * Z; py = np.arange(H)[:, None] + .5
# the terrain's outline seen from the same place
f0, ez, pitch, yaw = cam['f'], cam['eye'][2], cam['pitch'], cam['yaw']; cols = np.arange(0, W, 4) + .5; an = yaw + np.arctan((cols - W / 2) / W / f0); r = np.linspace(.5, 1.25, 700)[:, None]; px, qy = cam['eye'][0] + r * np.sin(an), cam['eye'][1] + r * np.cos(an); m = np.where(px ** 2 + qy ** 2 < .485 ** 2, (height(px, qy) - ez) / (r * np.cos(an - yaw)), -9).max(0)
top = H / 2 - (m * math.cos(pitch) - math.sin(pitch)) / (math.cos(pitch) + m * math.sin(pitch)) * f0 * W; top = np.interp(np.arange(W) + .5, cols, top); hole = np.clip((py - top - 3) / 3, 0, 1); print('terrain outline against the photo (px, + = terrain lower), every 90 px', (top - line_)[45::90].round(0).astype(int).tolist())
slab = fill(a, (yi > sky[xi] + 5) & ~wide); up = np.clip((sky[xi] + 5 - yi) / 3, 0, 1)[..., None]                # the snow carried a little beyond its edge, for the pieces that reach higher than the photo's skyline
mount = film(clean * (1 - up) + slab * up); photo = film(clean) * k + smooth * (1 - k); inside = (np.clip((py - top + 2) / 2, 0, 1) * (py < line_ + 12))[..., None]; plate = photo * (1 - inside) + mount * inside
trees, ta = film(leaf), film(al); ta = np.where(Y > h - 4, 1, ta * (Y > 340)); behind = np.clip((py - line_ + 26) / 20, 0, 1)[..., None]; clear = photo * (1 - behind) + smooth * behind
# below: a dark lake.  Two mirror images, with the mountain and without it
line = int(oy + h * Z * .985); dy = np.arange(H - line)[:, None]; n1 = gaussian_filter(rng.normal(0, 1, (H - line, W)), (1.6, 42), mode='wrap'); n2 = gaussian_filter(rng.normal(0, 1, (H - line, W)), (4, 120), mode='wrap'); n1 /= n1.std(); n2 /= n2.std(); wave = (n1 * .6 + n2 * .8) * (1.5 + dy * .022); near = np.exp(-dy / 16.)[..., None]; dim = (.50 - .22 * dy / (H - line))[..., None]
def lake(x): x = gaussian_filter(x, (2.2, .8, 0)); q = np.dstack([map_coordinates(x[..., c], [np.clip(line - 1 - dy - wave * 2.2, 0, H - 1), np.clip(np.arange(W)[None] + wave * 1.5, 0, W - 1)], order=1) for c in range(3)]); return q * dim * np.array([.80, .95, 1.0]) * (1 - .55 * near) + np.array([2., 8., 10.])
A = ta[..., None]; whole = trees * A + plate * (1 - A); alone = trees * A + clear * .30 * (1 - A); full, empty = lake(whole), lake(alone); plate[line:] = empty; trees[line:] = full; ta[line:] = 1; lk = np.zeros((H, W)); lk[line:] = 1
save = lambda x, n, **o: Image.fromarray(np.clip(x, 0, 255).astype(np.uint8)).save(f'{OUT}/{n}', **o)
save(plate, 'plate.jpg', quality=96, subsampling=0); save(clear, 'sky.jpg', quality=94, subsampling=0); save(np.dstack([trees, ta * 255]), 'trees.png'); save(np.dstack([hole, 0 * hole, lk]) * 255, 'mask.png')
