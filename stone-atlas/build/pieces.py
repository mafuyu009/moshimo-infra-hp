"""Cuts the whole film into pieces that fit together: pieces.py ../assets/AUS.json data
Writes data/mesh.bin (12-byte vertices), data/pieces.bin (12 floats a piece), data/field.bin (distance to the coast), data/world.json."""
import json, math, sys
import numpy as np, mapbox_earcut as earcut
from PIL import Image, ImageDraw
from scipy.ndimage import distance_transform_edt, map_coordinates
from scipy.spatial import ConvexHull
from shapely.geometry import Polygon, MultiPoint, Point, box
from shapely.prepared import prep
from shapely.ops import voronoi_diagram, unary_union
from shapely import affinity
from fontTools.ttLib import TTFont
from fontTools.pens.recordingPen import DecomposingRecordingPen
from geo import frame
T = json.load(open('timeline.json')); land, to, back = frame(sys.argv[1]); OUT = sys.argv[2]; rng = np.random.default_rng(12); dem = np.load(f'{OUT}/dem.npy'); S = 1.2
START = np.array([.02, .035]); Z0 = .012; V, PC = [], []; LOOSE, GROUND, PEAK, TOWER, LEAF, WOOD, HEAP, SIGN, WATER = range(9)
elev = lambda x, y: float(map_coordinates(dem, [[(y + .75) / 1.5 * 600 - .5], [(x + .75) / 1.5 * 600 - .5]], order=1)[0])
def calm(x, y): d = math.hypot((x - START[0]) / .8, (y - START[1]) / 1.35); u = min(max((d - .07) / .05, 0), 1); return u * u * (3 - 2 * u)     # flat where the film starts and ends
def height(x, y): return Z0 + calm(x, y) * .066 * (max(elev(x, y), 0) / 1000) ** 1.2
def piece(kind, centre, start, dur, hue=.5, glow=1.): PC.append([*centre, kind, start, dur, *rng.random(3), hue, glow, 0]); return len(PC) - 1
turn = lambda a, b, c: (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
def tri(i, pts, n=None, edge=(255, 255, 255), ns=None):
    p = np.asarray(pts, float)
    if n is None: n = np.cross(p[1] - p[0], p[2] - p[0]); n = n / (np.linalg.norm(n) + 1e-12)
    for k, (q, e) in enumerate(zip(p, edge)): V.append((*q, i, *(n if ns is None else ns[k]), e))
def fan(i, ring, top, flip=False):                        # one face from its middle out; the edge value is 0 on the rim
    for a, b in zip(ring, np.roll(ring, -1, 0)): tri(i, (top, b, a) if flip else (top, a, b), edge=(255, 0, 0))
def prism(i, ring, z0, ztop):                             # upright piece; ztop may vary over the face
    c = ring.mean(0); up = np.array([[*q, ztop(*q)] for q in ring]); lo = np.array([[*q, z0] for q in ring]); convex = all(turn(c, a, b) > 0 for a, b in zip(ring, np.roll(ring, -1, 0)))
    if convex: fan(i, up, np.array([*c, ztop(*c)]))
    else:
        for t in earcut.triangulate_float64(ring, np.array([len(ring)], np.uint32)).reshape(-1, 3): tri(i, up[t] if turn(*ring[t]) > 0 else up[t[::-1]])
    for k in range(len(ring)): a, b = k, (k + 1) % len(ring); tri(i, (lo[a], lo[b], up[b]), edge=(150, 150, 0)); tri(i, (lo[a], up[b], up[a]), edge=(150, 0, 0))
def hull(i, pts):
    pts = np.asarray(pts, float); h = ConvexHull(pts); c = pts.mean(0)
    for s in h.simplices: p = pts[s]; n = np.cross(p[1] - p[0], p[2] - p[0]); tri(i, p if np.dot(n, p[0] - c) > 0 else p[::-1], edge=(160, 160, 160))
def rough(ring, amp, depth):                              # break straight edges the same way on both sides of a joint
    for _ in range(depth):
        out = []
        for a, b in zip(ring, np.roll(ring, -1, 0)): m = (a + b) / 2; lo, hi = (a, b) if tuple(a) < tuple(b) else (b, a); h = math.sin(round(m[0], 6) * 91234.5 + round(m[1], 6) * 47853.1) * 43758.5453; out += [a, m + np.array([lo[1] - hi[1], hi[0] - lo[0]]) * amp * (2 * (h % 1) - 1)]
        ring = np.array(out)
    return ring
def scatter(region, gap, size=None):                      # evenly spread, never closer than the gap; size(x, y) >= 1 thins it out
    b = region.bounds; cell = gap / math.sqrt(2); grid = {}; out = []; size = size or (lambda x, y: 1)
    for x, y in rng.uniform((b[0], b[1]), (b[2], b[3]), (int((b[2] - b[0]) * (b[3] - b[1]) / gap ** 2 * 7), 2)):
        k = int(x / cell // 1), int(y / cell // 1)
        g = gap * size(x, y); m = math.ceil(g / cell)
        if any(math.hypot(x - q[0], y - q[1]) < g for i in range(-m, m + 1) for j in range(-m, m + 1) if (q := grid.get((k[0] + i, k[1] + j)))): continue
        grid[k] = (x, y); out.append((x, y))
    return out
def cut(region, gap, room=0., size=None, jag=0):
    pts = scatter(region.buffer(gap * 2).envelope, gap, size); near = prep(region)
    for c in voronoi_diagram(MultiPoint(pts), envelope=region.buffer(gap * 3).envelope).geoms:
        if near.disjoint(c): continue
        c = c if near.contains(c) else c.intersection(region)
        for q in (c.geoms if hasattr(c, 'geoms') else [c]):
            if q.geom_type != 'Polygon' or q.area < gap * gap * .03: continue
            if jag and c.geom_type == 'Polygon': j = Polygon(rough(np.array(q.exterior.coords)[:-1], .13, jag)); q = j if j.is_valid else q
            q = q.buffer(-room, join_style=2) if room else q
            if q.geom_type == 'Polygon' and not q.is_empty: r = np.array(Polygon(q.exterior).exterior.coords)[:-1]; yield r if Polygon(r).exterior.is_ccw else r[::-1]
# distance to the coast, for the sea and the glow around the land
W, N, K = 1.5, 768, 4; im = Image.new('L', (N * K, N * K)); d = ImageDraw.Draw(im)
for p in land.geoms if hasattr(land, 'geoms') else [land]: d.polygon([((a + W / 2) / W * N * K, (W / 2 - c) / W * N * K) for a, c in p.exterior.coords], fill=1)
m = np.array(im); f = (distance_transform_edt(m) - distance_transform_edt(1 - m)) * W / (N * K); f.reshape(N, K, N, K).mean((1, 3)).astype(np.float16).tofile(f'{OUT}/field.bin')
sd = lambda x, y: float(map_coordinates(f, [[(W / 2 - y) / W * N * K - .5], [(x + W / 2) / W * N * K - .5]], order=1)[0])      # + on land
smooth = lambda a, b, r: a + (b - a) * r
# the surface of the opening, whole until it cracks
blot = lambda x, y: .5 + .5 * math.sin(x * 61 + 2.1 * math.sin(y * 47 + 1)) * math.sin(y * 53 + 1.7 * math.sin(x * 39 + 2))      # patches of coarse and fine
for r in cut(box(START[0] - .25, START[1] - .36, START[0] + .25, START[1] + .36), .0078, 0., lambda x, y: .9 + 1.5 * blot(x * 2, y * 2) ** 1.5 + 22 * max(0, math.hypot(x - START[0], y - START[1]) - .07), 2):
    c = r.mean(0); d = math.hypot(*(c - START)); prism(piece(LOOSE, (*c, Z0 - .004), T['crack'] + 7.5 * d + .22 * rng.random(), 2., rng.random()), r, Z0 - .005 - .004 * rng.random(), lambda x, y: Z0)
n0 = len(V)
# the country: columns of stone with the real relief
lim = lambda s: .45 * math.tanh(s * .8 / .45); coast = land.simplify(.0011); (g0, g1), base = T['ground'], -.058
for r in cut(coast, .0095, .00016, lambda x, y: 1 + 1.7 * blot(x, y) ** 1.4, 1):
    c = r.mean(0); h = height(*c); k = calm(*c); e = .01; gx, gy = [(height(c[0] + dx, c[1] + dy) - height(c[0] - dx, c[1] - dy)) / (2 * e) for dx, dy in ((e, 0), (0, e))]; tip = rng.normal(0, .10, 2) * k * min(1, .25 + h / .03); u = min(1, math.hypot(*c) / .58)
    prism(piece(GROUND, (*c, h - .03), smooth(g0, g1 - .9, .75 * u + .25 * rng.random()), 1.25, rng.random()), r, base, lambda x, y: max(h + (lim(gx) * k + tip[0]) * (x - c[0]) + (lim(gy) * k + tip[1]) * (y - c[1]), -.02))
# shallows: aqua plates at the foot of the cliffs
for r in cut(land.buffer(.046).difference(land.buffer(.0035)), .012, .0007, lambda x, y: 1 + 1.4 * blot(x, y), 1):
    c = r.mean(0); d = max(0, -sd(*c)); prism(piece(WATER, (*c, -.05), smooth(g0 + 1.2, g1 + .6, rng.random()), 1.2, .40 + .06 * rng.random(), max(0, 1 - d / .046)), r, -.058, lambda x, y: -.047)
# crystals
def crystal(kind, x, y, z, tall, wide, lean, start, hue, sides=6, tip=.35, sink=.012, dur=1.1, glow=1., turned=None):
    a0 = rng.random() * 6.28 if turned is None else turned; az = rng.random() * 6.28; ax = np.array([math.sin(lean) * math.cos(az), math.sin(lean) * math.sin(az), math.cos(lean)]); u = np.cross(ax, [0, 1, .2]); u /= np.linalg.norm(u); v = np.cross(ax, u); o = np.array([x, y, z]) - ax * sink; cap = (1 - tip) * (tall + sink); off = rng.normal(0, .25, 2) * wide
    ring = [u * math.cos(a) * wide * s + v * math.sin(a) * wide * s for a, s in ((a0 + k * math.tau / sides + rng.normal(0, .09), rng.uniform(.82, 1.12)) for k in range(sides))]; i = piece(kind, (x, y, z + tall * .4), start, dur, hue, glow); lo = [o + q * .92 for q in ring]; up = [o + q + ax * cap * rng.uniform(.9, 1.06) for q in ring]; top = o + ax * (tall + sink) + u * off[0] + v * off[1]
    for k in range(sides): b = (k + 1) % sides; tri(i, (lo[k], lo[b], up[b]), edge=(0, 0, 0)) if False else None; m = (lo[k] + lo[b] + up[k] + up[b]) / 4; [tri(i, (m, p, q), edge=(255, 0, 0)) for p, q in ((lo[k], lo[b]), (lo[b], up[b]), (up[b], up[k]), (up[k], lo[k]))]; m = (up[k] + up[b] + top) / 3; [tri(i, (m, p, q), edge=(255, 0, 0)) for p, q in ((up[k], up[b]), (up[b], top), (top, up[k]))]
xs, ys = np.meshgrid(np.linspace(-.5, .5, 260), np.linspace(-.47, .47, 244)); E = np.array([elev(a, b) for a, b in zip(xs.ravel(), ys.ravel())]); pw = np.clip(E - 520, 0, 1100) ** 1.5 * (map_coordinates(f, [(W / 2 - ys.ravel()) / W * N * K - .5, (xs.ravel() + W / 2) / W * N * K - .5], order=1) > .008); pw = pw / pw.sum(); (p0, p1), taken = T['peaks'], []
cities = [('Sydney', 151.21, -33.87, 30, 1.), ('Melbourne', 144.96, -37.81, 24, .85), ('Brisbane', 153.03, -27.47, 15, .7), ('Perth', 115.86, -31.95, 15, .7), ('Adelaide', 138.60, -34.93, 11, .55), ('Darwin', 130.84, -12.46, 8, .45), ('Hobart', 147.33, -42.88, 6, .35), ('Canberra', 149.13, -35.28, 7, .35)]; cxy = {c[0]: np.array(to(c[1], c[2])) for c in cities}
free = lambda x, y, r: all(math.hypot(x - a, y - b) > r + c for a, b, c in taken)
for c, q in cxy.items(): taken.append((*q, .046 if c in ('Sydney', 'Melbourne') else .034))
taken.append((.040, -.075, .092))
for k in rng.choice(len(pw), 1500, p=pw):
    x, y = xs.ravel()[k] + rng.normal(0, .0015), ys.ravel()[k] + rng.normal(0, .0015); e = E[k]
    if calm(x, y) < .98 or not free(x, y, .0078): continue
    big = min(1, (e - 450) / 900); tall = (.020 + .062 * big) * rng.uniform(.5, 1.15); taken.append((x, y, .0078)); crystal(PEAK, x, y, height(x, y), tall, rng.uniform(.0070, .0125) * (.8 + .5 * big), rng.uniform(0, .28), smooth(p0, p1 - .9, .6 * (y + .45) / .9 + .4 * rng.random()), rng.choice([.16, .22, .30, .36, .62]) + rng.normal(0, .03), tip=rng.uniform(.3, .55))
(c0, c1) = T['towns']
for w, (c, _, _, n, size) in enumerate(cities):
    q = cxy[c]; m = 0; spots = []
    for _ in range(4000):
        if m >= n: break
        r = .004 + .036 * size * rng.random() ** .8; a = rng.random() * 6.28; x, y = q + r * np.array([math.cos(a), math.sin(a)])
        if sd(x, y) < .0045 or any(math.hypot(x - a, y - b) < .0112 * (.8 + .3 * size) for a, b in spots): continue
        spots.append((x, y)); m += 1; tall = (.020 + .105 * size * math.exp(-((r - .003) / (.016 * size + .005)) ** 2)) * rng.uniform(.7, 1.15); crystal(TOWER, x, y, height(x, y), tall, rng.uniform(.0042, .0068) * (.75 + .45 * size), 0, smooth(c0, c1 - .9, .55 * w / 8 + .45 * rng.random()), .40 + .16 * rng.random() if rng.random() < .8 else .86, sides=int(rng.choice([4, 4, 4, 6])), tip=rng.uniform(.02, .20), glow=.9, turned=.6 + .9 * w)
# trees
(t0, t1), planted = T['trees'], 0
def blob(i, c, r, flat): p = rng.normal(0, 1, (11, 3)); p /= np.linalg.norm(p, axis=1)[:, None]; hull(i, np.array(c) + p * [r, r, r * flat])
def twig(i, a, b, w0, w1, n=5): a, b = np.array(a), np.array(b); ax = (b - a) / np.linalg.norm(b - a); u = np.cross(ax, [.3, 1, .1]); u /= np.linalg.norm(u); v = np.cross(ax, u); hull(i, [p + (u * math.cos(k * math.tau / n) + v * math.sin(k * math.tau / n)) * w for p, w in ((a, w0), (b, w1)) for k in range(n)])
for _ in range(20000):
    if planted >= 330: break
    x, y = rng.uniform(-.5, .5), rng.uniform(-.46, .46)
    if sd(x, y) < .0045 or calm(x, y) < .99 or not free(x, y, .0075): continue
    lon, lat = back(x, y); d = sd(x, y); wet = math.exp(-d / .05) * (1 if lon > 142 or lat > -17 or (lon < 120 and lat < -30) else .22) + .012
    if rng.random() > wet: continue
    planted += 1; taken.append((x, y, .0062)); z = height(x, y); s = rng.uniform(1.35, 2.2); st = smooth(t0, t1 - .8, .6 * (x + .5) + .4 * rng.random()); boab = lon < 130 and lat > -19
    j = piece(WOOD, (x, y, z + .005), st, .9, .60); h = (.0075 if boab else .0095) * s; lx, ly = rng.normal(0, .0011, 2); twig(j, (x, y, z - .004), (x + lx, y + ly, z + h), .0024 * s if boab else .0010 * s, .0015 * s if boab else .0006 * s, 6)
    for k in range(3 if boab else 4): a = k * 2.3 + rng.random(); o = (.0022 if k else 0) * s; c = (x + lx + o * math.cos(a), y + ly + o * math.sin(a), z + h + (.0032 if k == 0 else .0012 + .0012 * rng.random()) * s); blob(piece(LEAF, c, st + .12 + .07 * k, .9, .47 + .12 * rng.random()), c, (.0030 if k == 0 else .0025) * s, .72)
# the opal field: spoil heaps, a winch over a shaft, and the sign
(w0, w1) = T['works']; cp = np.array(to(134.755, -29.011)); heaps = 0; zone = []
SX, SY, SH = .040, -.0835, .038; GEM = (.040, -.052, .055, .052, .037, .020)      # the big opal behind the sign: centre, half width, half height, half depth
for _ in range(6000):
    if heaps >= 34: break
    x, y = rng.uniform(-.075, .165), rng.uniform(-.128, -.052)
    if sd(x, y) < .009 or calm(x, y) < .9 or (abs(x - SX) < .080 and -.100 < y < -.030) or math.hypot(x - cp[0], y - cp[1]) < .010 or math.hypot(x + .060, y + .083) < .022: continue
    r = rng.uniform(.0060, .0120) * (.62 if y < SY else 1)
    if any(math.hypot(x - a, y - b) < (r + c) * .86 for a, b, c in zone): continue
    zone.append((x, y, r)); heaps += 1; z = height(x, y); st = smooth(w0, w1 - 1.0, rng.random()); a0 = rng.random() * 6.28; tip = np.array([x + rng.normal(0, .0006), y + rng.normal(0, .0006)])
    for lv, (f0, f1) in enumerate(((1, .58), (.58, .24), (.24, 0))):
        i = piece(HEAP, (x, y, z + r * .35 * lv), st + .13 * lv, .9, .70 + .2 * rng.random()); R = lambda f: [(tip[0] + (x - tip[0]) * f + r * f * math.cos(a0 + k * math.tau / 9) * (1 + .06 * math.sin(k * 2.4)), tip[1] + (y - tip[1]) * f + r * f * math.sin(a0 + k * math.tau / 9), z - .002 * (lv == 0) + r * .86 * (1 - f)) for k in range(9)] if f else [(tip[0], tip[1], z + r * .92)]; hull(i, R(f0) + R(f1) + ([] if f1 else [(tip[0], tip[1], z + r * .6)]))
wx, wy = -.060, -.083; wz = height(wx, wy); H = .036
for k, (a, b) in enumerate((((-.012, -.008), (-.0015, 0)), ((.012, -.008), (.0015, 0)), ((-.012, .009), (-.0015, .001)), ((.012, .009), (.0015, .001)))): j = piece(WOOD, (wx, wy, wz + H / 2), w0 + .25 + .1 * k, 1., .12); twig(j, (wx + a[0], wy + a[1], wz - .003), (wx + b[0], wy + b[1], wz + H), .00115, .0009)
j = piece(WOOD, (wx, wy, wz + .014), w0 + .65, .9, .12); twig(j, (wx - .0085, wy - .0052, wz + .011), (wx + .0085, wy - .0052, wz + .011), .0008, .0008); twig(j, (wx - .0085, wy + .006, wz + .011), (wx + .0085, wy + .006, wz + .011), .0008, .0008)
for k in range(10): a, b = k * math.tau / 10, (k + 1) * math.tau / 10; j = piece(SIGN, (wx, wy - .002, wz + H), w0 + .75 + .04 * k, .9, .1 * k); P = lambda a, r: (wx + r * math.cos(a), wy - .0022, wz + H + r * math.sin(a)); twig(j, P(a, .0092), P(b, .0092), .0011, .0011, 4); twig(j, P(a, .001), P(a, .0088), .0004, .0004, 4) if k % 2 == 0 else None
twig(piece(WOOD, (wx, wy, wz + H / 2), w0 + 1.1, .8, .6), (wx, wy - .0022, wz - .004), (wx, wy - .0022, wz + H - .009), .00035, .00035, 4)
font = TTFont('/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf'); gs, cm = font.getGlyphSet(), font.getBestCmap(); pen_x = 0; glyphs = []
def flat(name):
    pen = DecomposingRecordingPen(gs); gs[name].draw(pen); loops, cur = [], []
    for op, a in pen.value:
        if op == 'moveTo': cur = [a[0]]
        elif op == 'lineTo': cur.append(a[0])
        elif op == 'curveTo': p = [cur[-1], *a]; cur += [tuple(sum(c * q[d] for c, q in zip(((1 - u) ** 3, 3 * u * (1 - u) ** 2, 3 * u * u * (1 - u), u ** 3), p)) for d in (0, 1)) for u in np.linspace(.125, 1, 8)]
        elif op == 'qCurveTo': raise SystemExit('unexpected curve')
        elif op in ('closePath', 'endPath'): loops.append(Polygon(cur))
    loops.sort(key=lambda q: -q.area); g = loops[0]
    for q in loops[1:]: g = g.difference(q) if g.contains(q.representative_point()) else g.union(q)
    return g
for ch in 'OPAL': glyphs.append(affinity.translate(flat(cm[ord(ch)]), pen_x)); pen_x += gs[cm[ord(ch)]].width + 130
cap = glyphs[3].bounds[3]; k = SH / cap; sz = min(height(SX + dx, SY) for dx in np.linspace(-.08, .08, 9)) - .0015; DEPTH = .013
for li, g in enumerate(glyphs):
    g = affinity.scale(g, k, k, origin=(0, 0)); g = affinity.translate(g, SX - (pen_x - 130) * k / 2, 0)
    for ring in cut(g, .0135):
        c = ring.mean(0); i = piece(SIGN, (c[0], SY, sz + c[1]), w0 + .15 + .22 * li + .25 * rng.random() + .25 * c[1] / SH, 1., rng.random(), 1.3); t3 = earcut.triangulate_float64(ring, np.array([len(ring)], np.uint32)).reshape(-1, 3)
        for t in t3:
            p = ring[t] if turn(*ring[t]) > 0 else ring[t[::-1]]; tri(i, [(q[0], SY - DEPTH / 2, sz + q[1]) for q in p]); tri(i, [(q[0], SY + DEPTH / 2, sz + q[1]) for q in p[::-1]])
        for a, b in zip(ring, np.roll(ring, -1, 0)): A0, A1, B0, B1 = (a[0], SY - DEPTH / 2, sz + a[1]), (a[0], SY + DEPTH / 2, sz + a[1]), (b[0], SY - DEPTH / 2, sz + b[1]), (b[0], SY + DEPTH / 2, sz + b[1]); tri(i, (A0, A1, B1)); tri(i, (A0, B1, B0))
gx, gy, gz, rx, rz, ry = GEM; gz += height(gx, gy) - .006; oval = Polygon([(rx * math.cos(a), rz * math.sin(a)) for a in np.linspace(0, math.tau, 90)[:-1]])
def dome(p, side): q = max(0, 1 - (p[0] / rx) ** 2 - (p[1] / rz) ** 2) ** .5; n = np.array([p[0] / rx ** 2, side * max(q, .02) / ry, p[1] / rz ** 2]); return np.array([gx + p[0], gy + side * ry * q, gz + p[1]]), n / np.linalg.norm(n)
for ring in cut(oval, .0085, 0., lambda x, y: 1 + blot(x * 3, y * 3), 1):
    c = ring.mean(0); i = piece(9, (gx + c[0], gy, gz + c[1]), w0 + .45 + .35 * rng.random() + .5 * (c[1] + rz) / (2 * rz), 1., rng.random(), 1.25)
    for a, b in zip(ring, np.roll(ring, -1, 0)):
        for side in (-1, 1):
            m = (c + a) / 2, (c + b) / 2
            for tr, e in (((c, *m), (255, 128, 128)), ((m[0], a, b), (128, 0, 0)), ((m[0], b, m[1]), (128, 0, 128))): P, Q = zip(*(dome(p, side) for p in tr)); tri(i, P if side < 0 else P[::-1], ns=Q if side < 0 else Q[::-1], edge=e if side < 0 else e[::-1])
        A0, A1, B0, B1 = dome(a, -1)[0], dome(a, 1)[0], dome(b, -1)[0], dome(b, 1)[0]; tri(i, (A0, A1, B1)); tri(i, (A0, B1, B0))
for k in range(15): a = k * math.tau / 15 + rng.normal(0, .12); r = rng.uniform(.75, 1.1); x, y = gx + math.cos(a) * rx * r, gy + math.sin(a) * .017 * r; crystal(PEAK, x, y, height(x, y), rng.uniform(.010, .024), rng.uniform(.0035, .006), rng.uniform(.1, .5), smooth(w0, w0 + .7, rng.random()), rng.choice([.22, .34, .5]), tip=.45)
A = np.array(V); out = np.zeros(len(A), dtype=[('p', '<i2', 3), ('i', '<u2'), ('n', 'i1', 3), ('e', 'u1')]); out['p'] = np.round(A[:, :3] / S * 32767); out['i'] = A[:, 3]; out['n'] = np.round(A[:, 4:7] * 127); out['e'] = A[:, 7]; out.tofile(f'{OUT}/mesh.bin'); PC = np.array(PC, np.float32); PC.tofile(f'{OUT}/pieces.bin')
sites = json.load(open(f'{OUT}/sites.json'))['sites']; json.dump({'scale': S, 'n': N, 'width': W, 'start': [*START.tolist(), Z0], 'loose': n0, 'pieces': len(PC), 'vertices': len(A), 'cities': {c: [round(float(v), 4) for v in (*q, height(*q))] for c, q in cxy.items()}, 'sign': [SX, SY, sz], 'sites': [{'name': q['name'], 'xy': [round(float(v), 4) for v in to(q['lon'], q['lat'])], 'z': round(height(*to(q['lon'], q['lat'])), 4), 'tall': q['tall'], 'label': q['label']} for q in sites]}, open(f'{OUT}/world.json', 'w'))
names = 'loose ground peak tower leaf wood heap sign water gem'.split(); print('vertices', len(A), 'pieces', {n: int((PC[:, 3] == i).sum()) for i, n in enumerate(names)}, 'top', A[:, 2].max().round(3))
