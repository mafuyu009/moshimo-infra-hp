#!/usr/bin/env python3
"""国土地理院の標高タイル → 山の面と等高線 geo/takamatsu_terrain.npz。座標は build_city.py と同じ。
near = 街の中心 ±3.8km（航空レーザ測量の5mメッシュ dem5a、4m/画素）、mid = ±10km（10mメッシュ dem、16m/画素）。
街の平らな所の等高線（1mごと）はここで線にする。山の等高線（10mごと、50mごとを太く）は relief.py が標高から画素ごとに引く。
"""
import concurrent.futures as cf, io, math, os, sys, urllib.error, urllib.request
import numpy as np
import contourpy
from PIL import Image
from scipy.ndimage import distance_transform_edt, gaussian_filter, map_coordinates

LON, LAT, ROT = 134.0637951, 34.3451998, 5.8
KX, KY = 111320 * math.cos(math.radians(LAT)), 110940
c, s = math.cos(math.radians(ROT)), math.sin(math.radians(ROT))


def tile(a):
    k, z, x, y = a; f = f"cache/terrain/{k}_{z}_{x}_{y}.png"
    if not os.path.exists(f):
        try: b = urllib.request.urlopen(f"https://cyberjapandata.gsi.go.jp/xyz/{k}/{z}/{x}/{y}.png", timeout=30).read()
        except urllib.error.HTTPError as e:
            if e.code != 404: raise
            b = b""                                                       # 海の上などはタイルがない
        open(f, "wb").write(b)
    b = open(f, "rb").read()
    if not b: return np.full((256, 256), np.nan, "f4")
    q = np.asarray(Image.open(io.BytesIO(b)).convert("RGB"), "i8"); v = q[..., 0] * 65536 + q[..., 1] * 256 + q[..., 2]; return np.where(v == 1 << 23, np.nan, np.where(v < 1 << 23, v, v - (1 << 24)) * .01).astype("f4")


def grid(kind, z, half, res):
    n = round(2 * half / res); X, Y = np.meshgrid(-half + (np.arange(n) + .5) * res, half - (np.arange(n) + .5) * res); lon = LON + (c * X + s * Y) / KX; lat = LAT + (-s * X + c * Y) / KY
    N = 2 ** z; px = (lon + 180) / 360 * N; py = (1 - np.arcsinh(np.tan(np.radians(lat))) / math.pi) / 2 * N; x0, x1, y0, y1 = int(px.min()), int(px.max()), int(py.min()), int(py.max())
    J = [(kind, z, x, y) for y in range(y0, y1 + 1) for x in range(x0, x1 + 1)]
    with cf.ThreadPoolExecutor(8) as p: R = list(p.map(tile, J))
    H = np.block([[R[(y - y0) * (x1 - x0 + 1) + x - x0] for x in range(x0, x1 + 1)] for y in range(y0, y1 + 1)]); na = np.isnan(H); u, v = (px - x0) * 256 - .5, (py - y0) * 256 - .5
    return map_coordinates(np.where(na, 0, H), [v, u], order=1, mode="nearest").astype("f4"), map_coordinates(na.astype("f4"), [v, u], order=1, mode="nearest") > .5, len(J)


def lines(h, half, res, levels, short):
    """等高線 → 線分 (n,2,2) と標高"""
    n = h.shape[0]; g = contourpy.contour_generator(-half + (np.arange(n) + .5) * res, half - (np.arange(n) + .5) * res, h); S, L = [], []
    for z in levels:
        for p in g.lines(float(z)):
            if np.hypot(*np.diff(p, axis=0).T).sum() < short: continue
            k = max(1, int(round(6 / res))) if res < 8 else 1; p = np.concatenate([p[:-1:k], p[-1:]]); S.append(np.stack([p[:-1], p[1:]], 1)); L.append(np.full(len(p) - 1, z))
    return (np.concatenate(S).astype("f4"), np.concatenate(L).astype("f4")) if S else (np.zeros((0, 2, 2), "f4"), np.zeros(0, "f4"))


os.makedirs("cache/terrain", exist_ok=True)
hn, an, k1 = grid("dem5a_png", 15, 3800, 4.0); hm, am, k2 = grid("dem_png", 14, 10000, 16.0); print("タイル", k1, k2, "| 5m: 欠け %.2f 標高 %.1f〜%.1f" % (an.mean(), hn.min(), hn.max()), "| 10m: 欠け %.2f 〜%.1f" % (am.mean(), hm.max()))
# 5mの欠け（水面）は、近くの陸の値へなめらかに落とす
w = gaussian_filter((~an).astype("f4"), 6); flat = gaussian_filter(np.where(an, 0, hn), 6) / np.maximum(w, 1e-3); flat = np.where(an, np.nan, flat)
cs, cl = lines(np.ma.masked_invalid(np.where(flat < 9.5, flat, np.nan)), 3800, 4.0, np.arange(1, 9), 260); print("街の等高線", len(cs), {int(z): int((cl == z).sum()) for z in np.unique(cl)})
hs = gaussian_filter(np.where(am, 0, hm), .8)                             # 山の等高線は、描くときに画素ごとに引く
np.savez_compressed("geo/takamatsu_terrain.npz", h=np.round(hs * 10).astype("i2"), half=np.float32(10000), res=np.float32(16), flat=np.round(np.nan_to_num(flat, nan=0) * 100).astype("i2"), fhalf=np.float32(3800), fres=np.float32(4), cs=cs, cl=cl.astype("u1"))
import scipy.ndimage as nd
pk = (hs == nd.maximum_filter(hs, 61)) & (hs > 60)
for j, i in sorted(np.argwhere(pk), key=lambda q: -hs[q[0], q[1]])[:14]:
    X, Y = -10000 + (i + .5) * 16, 10000 - (j + .5) * 16; print("  頂 %.0f m  (%.0f, %.0f)  北緯%.4f 東経%.4f" % (hm[j, i], X, Y, LAT + (-s * X + c * Y) / KY, LON + (c * X + s * Y) / KX))
