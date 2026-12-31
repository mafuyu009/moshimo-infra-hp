"""Turn open map data into the film's geometry. Usage: prep.py <download dir> <out dir>
Needs (see README): bld/road/water/landuse.parquet from fetch_overture.py, Natural Earth GeoJSON, terrain tiles (fetched here)."""
import io, json, math, os, sys, urllib.request
from concurrent.futures import ThreadPoolExecutor
import numpy as np, pyarrow.parquet as pq
from PIL import Image, ImageDraw
from shapely import wkb
from shapely.geometry import shape, box, Point
from shapely.prepared import prep as P
IN, OUT = sys.argv[1:3]; os.makedirs(OUT, exist_ok=True); R = 6371000.
bl = pq.read_table(f'{IN}/bld.parquet').to_pylist()
for b in bl: b['g'] = wkb.loads(b['geometry']); b['n'] = (b['names'] or {}).get('primary') or ''
pag = next(b['g'] for b in bl if b['n'] == '五重塔'); LON, LAT = pag.centroid.x, pag.centroid.y; print('pagoda', LAT, LON)
KX, KY = math.radians(1) * R * math.cos(math.radians(LAT)), math.radians(1) * R
xy = lambda lon, lat: (round((lon - LON) * KX, 2), round(-(lat - LAT) * KY, 2))      # metres, x east, z south
ring = lambda r: [c for p in r.coords for c in xy(*p[:2])]
polys = lambda g: [g] if g.geom_type == 'Polygon' else [q for q in getattr(g, 'geoms', []) if q.geom_type == 'Polygon']
lines = lambda g: [g] if g.geom_type == 'LineString' else [q for q in getattr(g, 'geoms', []) if q.geom_type == 'LineString']
# --- city, in metres round the pagoda
rng = np.random.default_rng(3); city = dict(lat=LAT, lon=LON, b=[], roads=[], rail=[], river=[], temple=[])
HALLS = {'南大門', '金堂', '講堂', '食堂', '灌頂院', '宝物館', '慶賀門', '東大門', '蓮華門', '北大門', '御影堂', '大日堂', '宝蔵', '小子房', '東寺事務所', '真言宗総本山教王護国寺事務所', '毘沙門堂'}
for b in bl:
    c = b['g'].centroid; x, z = xy(c.x, c.y); d = math.hypot(x, z)
    if d > 1350 or b['n'] == '五重塔': continue
    for q in polys(b['g']):
        q = q.simplify(4e-6); area = q.area * KX * KY
        if area < 25: continue
        r = ring(q.exterior)[:-2]
        if b['n'] in HALLS:
            m = q.minimum_rotated_rectangle; city['temple'].append(dict(n=b['n'], r=r, box=ring(m.exterior)[:8])); continue
        h = b['height'] or (b['num_floors'] or 0) * 3.3 or min(31, 5.5 + rng.random() * 3 + (area > 350) * rng.random() * 12)
        city['b'].append([round(float(h), 1)] + r)
W = {'motorway': 3, 'trunk': 3, 'primary': 3, 'secondary': 2, 'tertiary': 1}
clip = box(LON - .0185, LAT - .015, LON + .0185, LAT + .015)
for r in pq.read_table(f'{IN}/road.parquet').to_pylist():
    g = wkb.loads(r['geometry']).intersection(clip)
    if r['subtype'] == 'rail': city['rail'] += [ring(l.simplify(5e-6)) for l in lines(g)]
    elif r['subtype'] == 'road' and r['class'] not in ('footway', 'steps', 'path', 'service', 'cycleway'):
        city['roads'] += [[W.get(r['class'], 0)] + ring(l.simplify(5e-6)) for l in lines(g)]
wide = dict(m=[], r=[], w=[])                            # main roads, rail and rivers of the whole basin, for the way down
for r in pq.read_table(f'{IN}/road_wide.parquet').to_pylist():
    if r['subtype'] == 'rail' or r['class'] in ('motorway', 'trunk', 'primary', 'secondary'):
        for l in lines(wkb.loads(r['geometry'])):
            wide['r' if r['subtype'] == 'rail' else 'm'].append([round(c) for c in ring(l.simplify(1.2e-4))])
json.dump(wide, open(f'{OUT}/basin.json', 'w'), separators=(',', ':')); print('basin', {k: len(v) for k, v in wide.items()})
lu = [(wkb.loads(r['geometry']), (r['names'] or {}).get('primary') or '', r['class']) for r in pq.read_table(f'{IN}/landuse.parquet').to_pylist()]
near = [(n, c, round(g.area * KX * KY)) for g, n, c in lu if g.geom_type != 'Point' and g.contains(Point(LON, LAT))]; print('land use at pagoda', near)
pre = [g for g, n, c in lu if g.geom_type != 'Point' and g.contains(Point(LON, LAT))]
if pre: city['precinct'] = ring(polys(max(pre, key=lambda g: g.area if g.area * KX * KY < 2e5 else 0))[0].exterior)
wat = [wkb.loads(r['geometry']) for r in pq.read_table(f'{IN}/water.parquet').to_pylist()]
city['pond'] = [ring(q.exterior) for g in wat for q in polys(g) if q.distance(Point(LON, LAT)) < .0025]
print({k: len(v) for k, v in city.items() if hasattr(v, '__len__')}); json.dump(city, open(f'{OUT}/city.json', 'w'), ensure_ascii=False, separators=(',', ':'))
# --- globe: land dots and coast lines
land = [shape(f['geometry']) for f in json.load(open(f'{IN}/ne_50m_land.json'))['features']]
parts = [q for g in land for q in polys(g) if q.area > .15]; pp = [(P(q), q.bounds) for q in parts]; dots = []
for lat in np.arange(-58, 82, 1.05):
    n = int(360 * math.cos(math.radians(lat)) / 1.05)
    for i in range(n):
        lon = -180 + 360 * (i + .5 * (round(lat / 1.05) % 2)) / n; pt = Point(lon, lat)
        if any(b[0] <= lon <= b[2] and b[1] <= lat <= b[3] and p.contains(pt) for p, b in pp): dots += [round(lon, 2), round(float(lat), 2)]
co = [[round(c, 2) for p in q.exterior.simplify(.12).coords for c in p[:2]] for q in parts]
jb = box(122, 24, 150, 46.2); jp = []
for f in json.load(open(f'{IN}/ne_10m_land.json'))['features']:
    for q in polys(shape(f['geometry'])):
        if q.intersects(jb):
            for l in lines(q.exterior.intersection(jb)) or [q.exterior]:
                if l.length > .12: jp.append([round(c, 3) for p in l.simplify(.012).coords for c in p[:2]])
json.dump(dict(dots=dots, coast=co, japan=jp), open(f'{OUT}/globe.json', 'w'), separators=(',', ':')); print('dots', len(dots) // 2, 'coast pts', sum(map(len, co)) // 2, 'japan pts', sum(map(len, jp)) // 2)
# --- terrain: height (R,G) and water (B) on a lat/lon grid
def terrain(name, z, w, s, e, n, size):
    N = 2 ** z; X = lambda lon: (lon + 180) / 360 * N; Y = lambda lat: (1 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2 * N
    x0, x1, y0, y1 = int(X(w)), int(X(e)), int(Y(n)), int(Y(s)); im = np.zeros(((y1 - y0 + 1) * 256, (x1 - x0 + 1) * 256), 'f4')
    def get(k):
        x, y = k; raw = urllib.request.urlopen(f'https://elevation-tiles-prod.s3.amazonaws.com/terrarium/{z}/{x}/{y}.png', timeout=30).read()
        a = np.asarray(Image.open(io.BytesIO(raw)).convert('RGB'), 'f4'); im[(y - y0) * 256:(y - y0 + 1) * 256, (x - x0) * 256:(x - x0 + 1) * 256] = a[..., 0] * 256 + a[..., 1] + a[..., 2] / 256 - 32768
    with ThreadPoolExecutor(16) as ex: list(ex.map(get, [(x, y) for x in range(x0, x1 + 1) for y in range(y0, y1 + 1)]))
    H = size; Wd = round(size * (e - w) * math.cos(math.radians((n + s) / 2)) / (n - s)); lat = np.linspace(n, s, H); lon = np.linspace(w, e, Wd)
    from scipy.ndimage import map_coordinates, gaussian_filter
    yy = np.array([(Y(a) - y0) * 256 - .5 for a in lat]); xx = np.array([(X(a) - x0) * 256 - .5 for a in lon]); step = max(1, abs(yy[1] - yy[0]))
    h = map_coordinates(gaussian_filter(im, step * .42), np.meshgrid(yy, xx, indexing='ij'), order=1, mode='nearest')
    m = Image.new('L', (Wd, H)); d = ImageDraw.Draw(m); px = lambda c: [((p[0] - w) / (e - w) * Wd, (n - p[1]) / (n - s) * H) for p in c]
    if name == 'japan':
        m.paste(255, (0, 0, Wd, H))
        for f in json.load(open(f'{IN}/ne_10m_land.json'))['features']:
            for q in polys(shape(f['geometry'])):
                if q.intersects(box(w, s, e, n)):
                    d.polygon(px(q.exterior.coords), fill=0)
    else:
        for g in wat:
            for q in polys(g):
                if q.area > 2e-7: d.polygon(px(q.exterior.coords), fill=255); [d.polygon(px(i.coords), fill=0) for i in q.interiors]
    v = np.clip(h + 100, 0, 65535 / 16) * 16; a = np.stack([v // 256, v % 256, np.asarray(m)], -1).astype('u1'); Image.fromarray(a).save(f'{OUT}/{name}.png'); print(name, Wd, H, 'max height', h.max().round())
    return dict(w=w, s=s, e=e, n=n)
meta = dict(japan=terrain('japan', 7, 126.5, 29.5, 147.5, 46., 1300), kinki=terrain('kinki', 11, LON - .52, LAT - .42, LON + .52, LAT + .42, 1100)); json.dump(meta, open(f'{OUT}/terrain.json', 'w'))
