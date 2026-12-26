#!/usr/bin/env python3
"""fetch_map.py が取った生データ → 描画用の線と面 geo/takamatsu_city.npz。
座標は体育館の中心が原点、x が建物の長手方向（東から南へ5.8度）、y がおおむね北、z が上。単位 m。
建物の高さは 階数×3.4m、階数がない建物（大半）は床面積からの推定。実測ではない。
"""
import json, math
import numpy as np
import shapely
from shapely.geometry import shape, LineString, MultiLineString
from shapely.affinity import affine_transform
import contourpy

LON, LAT, ROT = 134.0637951, 34.3451998, 5.8           # 体育館の輪郭の重心（OSM way 88985734）と、軸の傾き
KX, KY = 111320 * math.cos(math.radians(LAT)), 110940
c, s = math.cos(math.radians(ROT)), math.sin(math.radians(ROT))
A = [c * KX, -s * KY, s * KX, c * KY, -(c * KX * LON - s * KY * LAT), -(s * KX * LON + c * KY * LAT)]
loc = lambda g: affine_transform(g, A)
d = json.load(open("geo/takamatsu.json"))
rng = np.random.default_rng(2)
polys = lambda g: [g] if g.geom_type == "Polygon" else [p for q in getattr(g, "geoms", []) for p in polys(q)]
lines = lambda g: [g] if g.geom_type == "LineString" else [p for q in getattr(g, "geoms", []) for p in lines(q)]


def height(r, area):
    if r.get("height") and r["height"] < 200:
        return r["height"], 0
    if r.get("num_floors"):
        return r["num_floors"] * 3.4 + .6, 0
    u = rng.random()
    if area < 40: return 2.6 + u, 1
    if area < 220: return 5.6 + 2.2 * u, 1
    if area < 700: return 7.5 + (12 * u if u > .8 else 4 * u), 1
    return 8 + 6 * u, 1


E, Ek, Eb, T, Tb, cen, est = [], [], [], [], [], [], []
nb = 0
for r in d["building"]:
    for g in polys(loc(shape(r["geom"]))):
        g = g.simplify(.25)
        if g.is_empty or g.area < 12:
            continue
        cx, cy = g.centroid.x, g.centroid.y
        if math.hypot(cx, cy) < 12:                       # 体育館そのものは別モデル
            continue
        h, e = height(r, g.area)
        cen.append((cx, cy, h)); est.append(e)
        for ring in [g.exterior, *g.interiors]:
            p = np.array(ring.coords)[:-1]
            q = np.roll(p, -1, 0); n = len(p)
            z0, z1 = np.zeros((n, 1)), np.full((n, 1), h)
            E += [np.stack([np.hstack([p, z1]), np.hstack([q, z1])], 1), np.stack([np.hstack([p, z0]), np.hstack([q, z0])], 1)]
            Ek += [np.zeros(n), np.full(n, 2)]
            v0, v1 = p - np.roll(p, 1, 0), q - p
            turn = np.abs(np.degrees(np.arctan2(v0[:, 0] * v1[:, 1] - v0[:, 1] * v1[:, 0], (v0 * v1).sum(1)))) > 24
            E.append(np.stack([np.hstack([p, z0]), np.hstack([p, z1])], 1)[turn]); Ek.append(np.ones(turn.sum()))
            Eb.append(np.full(2 * n + turn.sum(), nb))
            a, b, cc, dd = np.hstack([p, z0]), np.hstack([q, z0]), np.hstack([q, z1]), np.hstack([p, z1])
            T += [np.stack([a, b, cc], 1), np.stack([a, cc, dd], 1)]; Tb.append(np.full(2 * n, nb))
        for t in shapely.constrained_delaunay_triangles(g).geoms:
            k = np.array(t.exterior.coords)[:3]; T.append(np.hstack([k, np.full((3, 1), h)])[None]); Tb.append([nb])
        nb += 1


def seg(ls, z=0.0):
    out = []
    for l in ls:
        p = np.array(l.coords)[:, :2]
        if len(p) > 1:
            out.append(np.stack([p[:-1], p[1:]], 1))
    x = np.concatenate(out) if out else np.zeros((0, 2, 2))
    return np.concatenate([x, np.full(x.shape[:2] + (1,), z)], -1)


major, minor, rail, path = [], [], [], []
for r in d["segment"]:
    g = loc(shape(r["geom"]))
    for l in lines(g):
        k = r["class"]
        if r["subtype"] == "rail": rail.append(l)
        elif k in ("trunk", "primary", "secondary"): major.append((l, 6.5))
        elif k == "tertiary": major.append((l, 4.0))
        elif k in ("residential", "unclassified", "service"): minor.append(l)
two = [m for l, w in major for sgn in (-1, 1) for m in lines(l.offset_curve(sgn * w))]
sea = shapely.union_all([p.buffer(0) for r in d["water"] for p in polys(loc(shape(r["geom"]))) if p.is_valid or True])
box = shapely.box(-2300, -1700, 1900, 2000)
sea = sea.intersection(box)
x0, y0, x1, y1 = box.bounds
hat = shapely.intersection(MultiLineString([[(x0, y), (x1, y)] for y in np.arange(y0, y1, 22)]), sea)
shore = [l for p in polys(sea) for l in lines(p.boundary)]
# 遠景の等高線: 標高タイル（z=13）から 20m ごと。平地は建物があるので描かない
w = np.load("geo/takamatsu_wide.npz"); h = w["h"].astype("f4"); n = 256 * 2 ** int(w["z"])
lon = (np.arange(h.shape[1]) + .5 + int(w["x0"]) * 256) / n * 360 - 180
lat = np.degrees(np.arctan(np.sinh(np.pi * (1 - 2 * (np.arange(h.shape[0]) + .5 + int(w["y0"]) * 256) / n))))
from scipy.ndimage import gaussian_filter
cg = contourpy.contour_generator(lon, lat, gaussian_filter(h, 1.2)); con = []
for z in range(20, 340, 20):
    for l in cg.lines(z):
        if len(l) > 12:
            con.append(seg([loc(LineString(l).simplify(.00006))], z))
coast = [seg([loc(LineString(l).simplify(.00005))]) for l in cg.lines(.6) if len(l) > 60]
coast = np.concatenate(coast); out = (np.abs(coast[:, 0, 0] + 200) > 2050) | (np.abs(coast[:, 0, 1] - 150) > 1800); coast = coast[out]
# 車の点を走らせる経路（主要道路）
tr = [np.array(l.coords)[:, :2] for l, _ in major if l.length > 60]
f = np.float32
np.savez_compressed("geo/takamatsu_city.npz", E=np.concatenate(E).astype(f), Ek=np.concatenate(Ek).astype("u1"), Eb=np.concatenate(Eb).astype("i4"),
    T=np.concatenate(T).astype(f), Tb=np.concatenate(Tb).astype("i4"), cen=np.array(cen, f), est=np.array(est, "u1"),
    road=seg(two).astype(f), minor=seg(minor).astype(f), rail=seg(rail).astype(f), hatch=seg(lines(hat)).astype(f), shore=seg(shore).astype(f),
    contour=np.concatenate(con).astype(f), coast=coast.astype(f), tr=np.concatenate(tr).astype(f), trn=np.array([len(t) for t in tr], "i4"),
    court=np.array(loc(shapely.Point(134.04933, 34.34756)).coords[0], f), office=np.array(loc(shapely.Point(134.04325, 34.34011)).coords[0], f))
g0 = [g for r in d["building"] for g in polys(loc(shape(r["geom"]))) if math.hypot(g.centroid.x, g.centroid.y) < 12][0]
print("建物", nb, "うち高さ推定", int(np.sum(est)), "辺", sum(map(len, E)), "三角", sum(map(len, T)), "等高線", sum(map(len, con)))
q = np.array(g0.exterior.coords); print("体育館の輪郭 bounds", np.round(g0.bounds, 1))
for X in (0, 10, 19.9, 27, 33): 
    l = g0.intersection(LineString([(X, -40), (X, 40)])); print(X, "半幅", round(l.length / 2, 1), "モデル", round(26.6 - 16.1 * (X / 36.4) ** 1.93, 1))
co = loc(shapely.Point(134.04933, 34.34756)); print("裁判所", co.coords[0], round(math.hypot(co.x, co.y)))
r300 = np.hypot(*np.array(cen)[:, :2].T); print("300m以内", (r300 < 300).sum(), "1km以内", (r300 < 1000).sum())
