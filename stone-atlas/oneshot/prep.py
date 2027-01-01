"""Turns the country outline into a distance field for the shader.  prep.py ../assets/AUS.json data"""
import json, math, sys
import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import distance_transform_edt, zoom
from shapely.geometry import shape
from shapely.ops import transform, unary_union
g = shape(json.load(open(sys.argv[1]))); ps = [p for p in g.geoms if p.area > .35 and 112 < p.centroid.x < 154.5 and -44.5 < p.centroid.y < -9]
lon0 = (min(p.bounds[0] for p in ps) + max(p.bounds[2] for p in ps)) / 2; pr = lambda x, y: ([(a - lon0) * math.cos(math.radians(b)) for a, b in zip(x, y)], list(y))
u = transform(pr, unary_union(ps)); b = u.bounds; s = 1 / (b[2] - b[0]); cx, cy = (b[0] + b[2]) / 2, (b[1] + b[3]) / 2; to = lambda x, y: ((x - cx) * s, (y - cy) * s)   # the country is 1 wide, centred on 0, y up
W = 1.5; N = 1536; K = 3; im = Image.new('L', (N * K, N * K)); d = ImageDraw.Draw(im)
for p in (u.geoms if hasattr(u, 'geoms') else [u]): d.polygon([((a + W / 2) / W * N * K, (W / 2 - c) / W * N * K) for a, c in (to(*q) for q in p.exterior.coords)], fill=1)
m = np.array(im); f = (distance_transform_edt(m) - distance_transform_edt(1 - m)) * W / (N * K); f = f.reshape(N, K, N, K).mean((1, 3)).astype(np.float16)
f.tofile(f'{sys.argv[2]}/field.bin'); sites = json.load(open(f'{sys.argv[2]}/sites.json'))['sites']
for q in sites: x, y = pr([q['lon']], [q['lat']]); q['xy'] = [round(v, 4) for v in to(x[0], y[0])]
json.dump({'n': N, 'width': W, 'start': [.02, .035], 'height': round((b[3] - b[1]) * s, 4), 'sites': [{k: q[k] for k in ('name', 'xy', 'tall', 'label')} for q in sites]}, open(f'{sys.argv[2]}/field.json', 'w')); print([(q['name'], q['xy']) for q in sites])
