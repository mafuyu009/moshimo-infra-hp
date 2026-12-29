#!/usr/bin/env python3
"""地図を「面」で塗るための下地 geo/takamatsu_chart.npz を作る（陸と海・公園・海岸からの距離・標高）。座標は build_city.py と同じ。
near = 街の中心 2m/画素（OpenStreetMap の水域と公園）、wide = 26km四方 20m/画素（標高タイルから。標高 0.6m 以下を海とみなす）。
海の中の線は「海岸からの距離」で引く、古い海図の描き方（水深ではない）。
"""
import io, json, math, os, urllib.request
import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import distance_transform_edt, gaussian_filter, label, map_coordinates

LON, LAT, ROT = 134.0637951, 34.3451998, 5.8
KX, KY = 111320 * math.cos(math.radians(LAT)), 110940
c, s = math.cos(math.radians(ROT)), math.sin(math.radians(ROT))


def loc(ring):
    q = np.array(ring, "f8")[:, :2]; x, y = (q[:, 0] - LON) * KX, (q[:, 1] - LAT) * KY; return np.stack([c * x - s * y, s * x + c * y], 1)


def polys(g):                                                             # GeoJSON → [[外周, 穴...], ...]
    if g["type"] == "Polygon": return [[loc(r) for r in g["coordinates"]]]
    if g["type"] == "MultiPolygon": return [[loc(r) for r in p] for p in g["coordinates"]]
    return [p for q in g.get("geometries", []) for p in polys(q)]


d = json.load(open("geo/takamatsu.json"))


def mask(rows, ext, res, up=2):
    x0, y0, x1, y1 = ext; w, h = round((x1 - x0) / res), round((y1 - y0) / res); im = Image.new("L", (w * up, h * up)); dr = ImageDraw.Draw(im); k = up / res
    for r in rows:
        for p in polys(r["geom"]):
            q = lambda ring: [((x - x0) * k, (y1 - y) * k) for x, y in ring]
            dr.polygon(q(p[0]), fill=255)
            for i in p[1:]: dr.polygon(q(i), fill=0)
    return np.asarray(im.resize((w, h), Image.BOX), "f4") / 255


def far(z=11, r=3):
    """街から離れた所の標高（z=11、約63m/画素）。fetch_map.py と同じ AWS Terrain Tiles"""
    n = 2 ** z; tx = int((LON + 180) / 360 * n); ty = int((1 - math.asinh(math.tan(math.radians(LAT))) / math.pi) / 2 * n); H = np.zeros(((2 * r + 1) * 256,) * 2, "f4"); os.makedirs("cache/terrain", exist_ok=True)
    for j in range(-r, r + 1):
        for i in range(-r, r + 1):
            f = f"cache/terrain/{z}_{tx + i}_{ty + j}.png"
            if not os.path.exists(f): b = urllib.request.urlopen(f"https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{z}/{tx + i}/{ty + j}.png", timeout=30).read(); open(f, "wb").write(b)
            q = np.asarray(Image.open(f).convert("RGB"), "f4"); H[(j + r) * 256:(j + r + 1) * 256, (i + r) * 256:(i + r + 1) * 256] = q[..., 0] * 256 + q[..., 1] + q[..., 2] / 256 - 32768
    return H, z, tx - r, ty - r


def onto(h, z, x0, y0, lon, lat, blur):
    n = 256 * 2 ** z; px = (lon + 180) / 360 * n - x0 * 256 - .5; py = (1 - np.arcsinh(np.tan(np.radians(lat))) / math.pi) / 2 * n - y0 * 256 - .5
    e = np.minimum(np.minimum(px, py), np.minimum(h.shape[1] - 1 - px, h.shape[0] - 1 - py)); return map_coordinates(gaussian_filter(h, blur), [py, px], order=1, mode="nearest").astype("f4"), np.clip(e / 20, 0, 1).astype("f4")


w = np.load("geo/takamatsu_wide.npz"); WX, WR = (-32000, -32000, 32000, 32000), 32.0; m = round((WX[2] - WX[0]) / WR)
X, Y = np.meshgrid(WX[0] + (np.arange(m) + .5) * WR, WX[3] - (np.arange(m) + .5) * WR)
lon = LON + (c * X + s * Y) / KX; lat = LAT + (-s * X + c * Y) / KY
hw, _ = onto(*far(), lon, lat, .6); hn, e = onto(w["h"].astype("f4"), int(w["z"]), int(w["x0"]), int(w["y0"]), lon, lat, .9); hw += (hn - hw) * e; print("標高 %.0f〜%.0f" % (hw.min(), hw.max()))
lab = hw < .6
for v, small in ((True, 1.5e6), (False, 4e4)):                             # 内陸の低い田を海に、海の上のノイズを島にしない
    g, k = label(lab == v); a = np.bincount(g.ravel()) * WR * WR; lab[(a < small)[g] & (g > 0)] = not v
sw = gaussian_filter(lab.astype("f4"), .7)

NX, NR = (-2300, -1700, 1900, 2000), 2.0
sea = mask(d["water"], NX, NR); park = mask([r for r in d["land_use"] if r["subtype"] in ("park", "golf", "horticulture", "managed", "recreation", "protected")], NX, NR) * (1 - sea)
# 海岸からの距離。街の外側は広い方の海陸をつないで計算し、端で切れないようにする
pad = 400; big = np.zeros((sea.shape[0] + 2 * pad, sea.shape[1] + 2 * pad), bool); gx = NX[0] - pad * NR + (np.arange(big.shape[1]) + .5) * NR; gy = NX[3] + pad * NR - (np.arange(big.shape[0]) + .5) * NR
big[:] = lab[np.clip(((WX[3] - gy) / WR).astype(int), 0, m - 1)][:, np.clip(((gx - WX[0]) / WR).astype(int), 0, m - 1)]; big[pad:-pad, pad:-pad] = sea > .5
dn = distance_transform_edt(big)[pad:-pad, pad:-pad] * NR; dw = distance_transform_edt(lab) * WR
np.savez_compressed("geo/takamatsu_chart.npz", sea=(sea * 255).astype("u1"), park=(park * 255).astype("u1"), dist=np.round(dn).astype("f2"), next=np.array(NX, "f4"), wsea=(sw * 255).astype("u1"), wdist=(np.round(dw / 16) * 16).astype("f2"), wh=np.round(np.maximum(hw, 0)).astype("f2"), wext=np.array(WX, "f4"))
print("near", sea.shape, "海 %.2f 公園 %.2f" % (sea.mean(), park.mean()), "wide", sw.shape, "海 %.2f" % sw.mean())
T = np.zeros(sea.shape + (3,)); T[:] = (.33, .25, .08); T += (np.array([.2, .27, .08]) - T) * park[..., None]; T += (np.array([.02, .14, .15]) - T) * sea[..., None]
import sys
Image.fromarray((T[::2, ::2] * 2 * 255).clip(0, 255).astype("u1")).save(sys.argv[1] + "_near.png"); Z = np.where(sw[..., None] > .5, [.02, .14, .15], np.array([.33, .25, .08]) * (1 + np.minimum(hw[..., None], 500) / 300)); Image.fromarray((Z * 2 * 255).clip(0, 255).astype("u1")).save(sys.argv[1] + "_wide.png")
for r in d["land_use"] + d["water"]:
    nm = (r["names"] or {}).get("primary")
    if nm in ("栗林公園", "玉藻公園", "瀬戸内海", "高松市中央公園", "高松市総合体育館", "御坊川", "詰田川", "杣場川", "高松パブリックゴルフコース", "高松市福岡町プール"): q = np.concatenate([p[0] for p in polys(r["geom"])] or [np.zeros((1, 2))]); print(nm, r["geom"]["type"], q.mean(0).round(), "範囲", q.min(0).round(), q.max(0).round())
