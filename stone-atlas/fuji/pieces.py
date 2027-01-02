"""Cuts Mt. Fuji into pieces, each worth the same share of the rock, and gives every piece its place in the bar chart: pieces.py data
Writes data/mesh.bin (20-byte vertices: mountain shape and brick shape), data/pieces.bin (12 floats a piece), data/height.bin (relief), data/world.json."""
import json, math, sys
import numpy as np
from scipy.ndimage import gaussian_filter, map_coordinates
from shapely.geometry import Polygon, MultiPoint, Point
from shapely.ops import voronoi_diagram
OUT = sys.argv[1]; rng = np.random.default_rng(7); dem = np.load(f'{OUT}/dem.npy'); KM, N = 32., len(dem); WIDE, FOOT, AZ = 12., 1000., math.radians(35.7)        # the island is 12 km across at true scale, and -y points to where the photo was taken
MI = json.load(open(f'{OUT}/minerals.json'))['minerals']; COLS = [-.345, -.163, .004, .147, .274]; BRICK, SIDE, FLOOR, S = (.0186, .0073), 5, -.058, 1.2
def real(x, y): x, y = np.asarray(x) * WIDE, np.asarray(y) * WIDE; return -x * math.cos(AZ) - y * math.sin(AZ), x * math.sin(AZ) - y * math.cos(AZ)      # km east and north of the summit
def height(x, y): e, n = real(x, y); return (map_coordinates(dem, [(.5 - n / KM) * N - .5, (e / KM + .5) * N - .5], order=1) - FOOT) / 1000 / WIDE
def spot(lat, lon): e, n = (lon - 138.7274) * 111.32 * math.cos(math.radians(35.3606)) / WIDE, (lat - 35.3606) * 110.95 / WIDE; x, y = -e * math.cos(AZ) + n * math.sin(AZ), -e * math.sin(AZ) - n * math.cos(AZ); return [round(x, 4), round(y, 4), round(float(height([x], [y])[0]), 4)]
blot = lambda x, y: .5 + .5 * math.sin(x * 61 + 2.1 * math.sin(y * 47 + 1)) * math.sin(y * 53 + 1.7 * math.sin(x * 39 + 2)); size = lambda x, y: .80 + .8 * math.hypot(x, y) + .70 * blot(x, y) ** 1.4; GAP = .0086
def rough(ring, amp):
    out = []
    for a, b in zip(ring, np.roll(ring, -1, 0)): lo, hi = (a, b) if tuple(a) < tuple(b) else (b, a); m = (a + b) / 2; h = math.sin(round(m[0], 6) * 91234.5 + round(m[1], 6) * 47853.1) * 43758.5453; out += [a, m + np.array([lo[1] - hi[1], hi[0] - lo[0]]) * amp * (2 * (h % 1) - 1)]
    return np.array(out)
cell, grid, pts = GAP * .8 / math.sqrt(2), {}, []
for x, y in rng.uniform(-.54, .54, (110000, 2)):
    g = GAP * size(x, y); m = math.ceil(g / cell); k = int(x // cell), int(y // cell)
    if any(math.hypot(x - q[0], y - q[1]) < g for i in range(-m, m + 1) for j in range(-m, m + 1) if (q := grid.get((k[0] + i, k[1] + j)))): continue
    grid[k] = (x, y); pts.append((x, y))
edge = Polygon([((.492 + .012 * math.sin(a * 5 + 1) + .007 * math.sin(a * 11)) * math.cos(a), (.492 + .012 * math.sin(a * 5 + 1) + .007 * math.sin(a * 11)) * math.sin(a)) for a in np.linspace(0, math.tau, 240)[:-1]]); rings = []
for c in voronoi_diagram(MultiPoint(pts)).geoms:
    c = c.intersection(edge)
    if c.geom_type != 'Polygon' or c.area < 1e-5: continue
    j = Polygon(rough(np.array(c.exterior.coords)[:-1], .12)); c = (j if j.is_valid else c).buffer(-.00014, join_style=2)
    if c.geom_type == 'Polygon' and not c.is_empty: r = np.array(c.exterior.coords)[:-1]; rings.append(r if c.exterior.is_ccw else r[::-1])
M = len(rings); mid = np.array([r.mean(0) for r in rings]); top = height(mid[:, 0], mid[:, 1]); rim = np.array([edge.exterior.distance(Point(p)) < .022 for p in mid])
# as many pieces of each mineral as its share of the rock; the white ones also make the snow
raw = np.array([m['share'] for m in MI]) / 100 * M; num = np.floor(raw).astype(int); num[np.argsort(num - raw)[:M - num.sum()]] += 1; high = np.argsort(-(top + rng.normal(0, .008, M))); snow = high[:int((top > .118).sum())]; rest = np.setdiff1d(np.arange(M), snow); kind = np.zeros(M, int); pool = np.repeat(np.arange(len(MI)), num - np.eye(len(MI), dtype=int)[0] * len(snow)); kind[rest] = rng.permutation(pool)
layers = int(np.ceil(num.max() / SIDE ** 2)); order = np.argsort(np.argsort(top + rng.normal(0, .012, M))) / M; V, PC = [], []
slot = np.zeros((M, 4))
for k in range(len(MI)):
    i = rng.permutation(np.flatnonzero(kind == k)); j = np.arange(len(i)); ly = j // SIDE ** 2; q = j % SIDE ** 2; slot[i] = np.c_[COLS[k] + (q % SIDE - (SIDE - 1) / 2) * BRICK[0], (q // SIDE - (SIDE - 1) / 2) * BRICK[0], FLOOR + .003 + (ly + .5) * BRICK[1], (j + .5) / len(i)]
unit = lambda v: v / (np.linalg.norm(v) + 1e-12)
def tri(i, P, Q, e): n = unit(np.cross(P[1] - P[0], P[2] - P[0])); m = unit(np.cross((Q[1] - Q[0]), (Q[2] - Q[0]))); [V.append((*p, i, *n, k, *q, 0, *m, 0)) for p, q, k in zip(P, Q, e)]
for i, r in enumerate(rings):
    c = mid[i]; d = r - c; a = d / np.abs(d).max(1, keepdims=True) * .5; lift = rng.normal(0, .0007); z = height(r[:, 0], r[:, 1]) + lift; zc = top[i] + lift; lo = FLOOR if rim[i] else max(FLOOR, zc - .026); cz = (zc + max(lo, zc - .026)) / 2; PC.append([*c, cz, kind[i], *slot[i], *rng.random(3), order[i]])
    up, dn = np.c_[r, z], np.c_[r, np.minimum(z - .004, lo)]; C = np.array([*c, zc]); qu, qd, QC = np.c_[a, np.full(len(r), .5)], np.c_[a, np.full(len(r), -.5)], np.array([0, 0, .5]); wh = np.array([BRICK[0], BRICK[0], BRICK[1]]) * .955
    for k in range(len(r)): b = (k + 1) % len(r); tri(i, (C, up[k], up[b]), (QC * wh, qu[k] * wh, qu[b] * wh), (255, 0, 0)); tri(i, (dn[k], dn[b], up[b]), (qd[k] * wh, qd[b] * wh, qu[b] * wh), (150, 150, 0)); tri(i, (dn[k], up[b], up[k]), (qd[k] * wh, qu[b] * wh, qu[k] * wh), (150, 0, 0))
    if kind[i] >= 2: [tri(i, (dn[0], dn[k + 1], dn[k]), (qd[0] * wh, qd[k + 1] * wh, qd[k] * wh), (150, 150, 150)) for k in range(1, len(r) - 1)]      # undersides, only for the minerals filmed close up
A = np.array(V); out = np.zeros(len(A), dtype=[('p', '<i2', 3), ('i', '<u2'), ('n', 'i1', 3), ('e', 'u1'), ('q', 'i1', 4), ('m', 'i1', 4)]); out['p'] = np.round(A[:, :3] / S * 32767); out['i'] = A[:, 3]; out['n'] = np.round(A[:, 4:7] * 127); out['e'] = A[:, 7]; out['q'][:, :3] = np.round(A[:, 8:11] / .01 * 127); out['m'][:, :3] = np.round(A[:, 12:15] * 127); out.tofile(f'{OUT}/mesh.bin'); np.array(PC, np.float32).tofile(f'{OUT}/pieces.bin')
HN, HW = 900, 1.04; gx = ((np.arange(HN) + .5) / HN - .5) * HW; X, Y = np.meshgrid(gx, -gx); gaussian_filter(height(X.ravel(), Y.ravel()).reshape(HN, HN), .7).astype(np.float16).tofile(f'{OUT}/height.bin')      # the real relief, for the light on the slopes
i = top.argmax(); json.dump({'heights': HN, 'width': HW, 'scale': S, 'pieces': M, 'vertices': len(A), 'floor': FLOOR, 'summit': [round(float(v), 4) for v in (*mid[i], top[i])], 'layers': layers, 'brick': BRICK, 'spots': {'5TH STATION': spot(35.3945, 138.7330), 'SUMMIT': spot(35.3607, 138.7274)}, 'edge': [[round(float(-r), 3), round(float(height([0], [-r])[0]), 4)] for r in np.arange(0, .5, .02)], 'bars': [{**m, 'x': COLS[k], 'count': int(num[k]), 'top': round(FLOOR + .003 + num[k] / SIDE ** 2 * BRICK[1], 4)} for k, m in enumerate(MI)]}, open(f'{OUT}/world.json', 'w'), indent=1)
print('pieces', M, 'vertices', len(A), 'counts', num.tolist(), 'shares', (num / M * 100).round(2).tolist(), 'summit', top.max().round(3), 'rim heights', top[rim].min().round(3), top[rim].max().round(3), 'snow', len(snow), 'layers', layers)
