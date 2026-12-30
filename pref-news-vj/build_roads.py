#!/usr/bin/env python3
"""fetch_map.py が取った生データ → 道路・線路・水面の線 geo/*_city.npz。建物は build_plateau.py、等高線は build_terrain.py が作る。
  EP=nakano python3 build_roads.py RAW.json     （1本目の高松は、海岸線や遠景の山も扱う build_city.py のまま）
"""
import json, sys
import numpy as np
import shapely
from shapely.geometry import shape, MultiLineString
from shapely.affinity import affine_transform
from place import P, LON, LAT, KX, KY, C as c, S as s, GEO, local

A = [c * KX, -s * KY, s * KX, c * KY, -(c * KX * LON - s * KY * LAT), -(s * KX * LON + c * KY * LAT)]
loc = lambda g: affine_transform(g, A)
d = json.load(open(sys.argv[1])); F = np.float32
polys = lambda g: [g] if g.geom_type == "Polygon" else [p for q in getattr(g, "geoms", []) for p in polys(q)]
lines = lambda g: [g] if g.geom_type == "LineString" else [p for q in getattr(g, "geoms", []) for p in lines(q)]


def seg(ls, z=0.0):
    out = [np.stack([p[:-1], p[1:]], 1) for p in (np.array(l.coords)[:, :2] for l in ls) if len(p) > 1]; x = np.concatenate(out) if out else np.zeros((0, 2, 2)); return np.concatenate([x, np.full(x.shape[:2] + (1,), z)], -1).astype(F)


major, minor, rail = [], [], []
for r in d["segment"]:
    for l in lines(loc(shape(r["geom"]))):
        k = r["class"]; near = np.hypot(l.centroid.x, l.centroid.y)
        if r["subtype"] == "rail":
            if k != "subway": rail.append(l)                              # 地下鉄は地上に見えないので描かない
        elif k in ("motorway", "trunk", "primary"): major.append((l, 8.0))
        elif k == "secondary": major.append((l, 6.5))
        elif k == "tertiary": major.append((l, 4.0))
        elif k in ("residential", "unclassified", "service") and near < 2400: minor.append(l)
two = [m for l, w in major for g in (-1, 1) for m in lines(l.offset_curve(g * w))]
box = shapely.box(*P["box"]); x0, y0, x1, y1 = box.bounds
sea = shapely.union_all([p.buffer(0) for r in d["water"] for p in polys(loc(shape(r["geom"])))]).intersection(box)
hat = shapely.intersection(MultiLineString([[(x0, y), (x1, y)] for y in np.arange(y0, y1, 6)]), sea)
tr = [np.array(l.coords)[:, :2] for l, _ in major if l.length > 60]; no = np.zeros((0, 2, 3), F)
np.savez_compressed(f"geo/{GEO}_city.npz", road=seg(two), minor=seg(minor), rail=seg(rail), hatch=seg(lines(hat)), shore=seg([l for p in polys(sea) for l in lines(p.boundary)]), contour=no, coast=no,
    tr=np.concatenate(tr).astype(F), trn=np.array([len(t) for t in tr], "i4"), court=np.array(local(*P["target"]), F))
print("主要道路", len(two), "細い道", len(minor), "線路", len(rail), "水面", len(polys(sea)), "結ぶ相手", np.round(local(*P["target"])), "距離 %.0f m" % np.hypot(*local(*P["target"])))
