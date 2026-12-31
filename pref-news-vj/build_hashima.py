#!/usr/bin/env python3
"""第3弾 軍艦島（端島）の地形・建物・海岸線 → geo/hashima_terrain.npz, hashima_bldg.npz, hashima_city.npz
  EP=hashima python3 build_hashima.py RAW.json      （RAW は fetch_map.py と同じ形の Overture Maps の書き出し）
標高: 国土地理院の5mメッシュ(dem5b)と10mメッシュ(dem)。海面を 0 とする。建物の輪郭: OpenStreetMap。
高さ: 号棟は公表の階数×3m、ほかは OSM の値。高さの記録がない炭鉱施設の跡は、4mの低い箱で描く。実測ではない。
窓の位置は模式（壁に沿って3mごと、階ごと）。護岸の壁の高さは、すぐ内側の地面の標高に1.2m足した推定。
"""
import json, math, os, sys
import numpy as np
import contourpy, shapely
from shapely.ops import nearest_points
from shapely.geometry import shape, Polygon, LineString
from shapely.affinity import affine_transform
from scipy.ndimage import gaussian_filter, distance_transform_edt, map_coordinates
from place import P, LON, LAT, KX, KY, C as c, S as s, GEO, local

F = np.float32; A = [c * KX, -s * KY, s * KX, c * KY, -(c * KX * LON - s * KY * LAT), -(s * KX * LON + c * KY * LAT)]; loc = lambda g: affine_transform(g, A)
d = json.load(open(sys.argv[1])); name = lambda r: (r.get("names") or {}).get("primary") or ""
polys = lambda g: [g] if g.geom_type == "Polygon" else [p for q in getattr(g, "geoms", []) for p in polys(q)]
lines = lambda g: [g] if g.geom_type == "LineString" else [p for q in getattr(g, "geoms", []) for p in lines(q)]
isle = max((p for r in d["land"] if name(r) == "端島" for p in polys(loc(shape(r["geom"])))), key=lambda p: p.area)

# ---------------------------------------------------------------- 標高
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "build_terrain.py"), encoding="utf-8").read().split("os.makedirs(")[0]; T_ = {}; exec(src, T_); os.makedirs("cache/terrain", exist_ok=True)
HALF, RES = 7168, 4.0; hm, am, k2 = T_["grid"]("dem_png", 14, HALF, RES); hn, an, k1 = T_["grid"]("dem5b_png", 15, 800, RES)
h = gaussian_filter(np.where(am, 0, hm), 1.5); n0 = hn.shape[0]; o = (h.shape[0] - n0) // 2; gx = -HALF + (np.arange(h.shape[0]) + .5) * RES; X, Y = np.meshgrid(gx, -gx)
near = np.zeros(h.shape, bool); near[o:o + n0, o:o + n0] = True; ins = np.zeros(h.shape, bool); sub = shapely.contains_xy(isle, X[near], Y[near]); ins[near] = sub
w5 = np.where(an, np.nan, hn); ok = ~np.isnan(w5); print("dem5b", k1, "枚 / 島の画素", int(sub.sum()), "うち5mの値あり %.2f" % (ok & ins[o:o + n0, o:o + n0]).sum().__truediv__(sub.sum()))
i = distance_transform_edt(~ok, return_distances=False, return_indices=True); w5 = w5[tuple(i)]                    # 欠けは近くの値
v = np.where(ins[o:o + n0, o:o + n0], np.maximum(w5, 2.0), 0); q = np.where(ins[o:o + n0, o:o + n0], gaussian_filter(v, .7) / np.maximum(gaussian_filter((v > 0).astype("f4"), .7), .3), 0)
h[o:o + n0, o:o + n0] = np.where(ins[o:o + n0, o:o + n0], q, np.where(h[o:o + n0, o:o + n0] > 0, h[o:o + n0, o:o + n0], 0)); hx = np.hypot(X, Y); h[(hx < 480) & ~ins] = 0
ht = lambda x, y: map_coordinates(h, [(HALF - np.atleast_1d(np.asarray(y, float))) / RES - .5, (np.atleast_1d(np.asarray(x, float)) + HALF) / RES - .5], order=1)
print("島の最高 %.1f m（公表 47.7m）  30号棟のまわり" % h[ins].max(), np.round([np.percentile(h[(np.abs(X) < 16) & (np.abs(Y) < 18)], p) for p in (10, 50, 90)], 1), " 学校", np.round(ht(7, 290), 1))
no = np.zeros((0, 2, 2), F); np.savez_compressed(f"geo/{GEO}_terrain.npz", h=np.round(h * 10).astype("i2"), half=F(HALF), res=F(RES), cs=no, cl=np.zeros(0, "u1"))

# ---------------------------------------------------------------- 建物
FIX = {f"{k}号棟": 3.0 * v for k, v in {2: 3, 3: 4, 8: 3, 12: 2, 13: 4, 14: 5, 16: 9, 17: 9, 18: 9, 19: 9, 21: 5, 22: 5, 25: 5, 31: 6, 39: 3, 48: 5, 51: 8, 56: 3, 57: 4, 59: 5, 60: 5, 61: 5, 65: 9, 66: 4, 67: 4, 68: 2, 69: 4}.items()}; FIX.update({"1号棟": 3.6, "72号棟": 4.0, "端島小中学校": 21.0, "端島小中学校体育館": 6.0}); SKIP = ("30号棟",)
E, Ek, Eb, T, Tb, cen, bk, ab, nm, W, Wn, Wb = ([] for _ in range(12)); nb = 0


def add(g, z0, z1, floors=0, k=0, absz=False, label=""):
    global nb
    for ring in [g.exterior, *g.interiors]:
        p = np.array(ring.coords)[:-1]; q = np.roll(p, -1, 0); n = len(p); Z = lambda v: np.full((n, 1), v)
        E.append(np.stack([np.hstack([p, Z(z1)]), np.hstack([q, Z(z1)])], 1)); Ek.append(np.zeros(n)); Eb.append(np.full(n, nb))
        v0, v1 = p - np.roll(p, 1, 0), q - p; turn = np.abs(np.degrees(np.arctan2(v0[:, 0] * v1[:, 1] - v0[:, 1] * v1[:, 0], (v0 * v1).sum(1)))) > 24
        E.append(np.stack([np.hstack([p, Z(z0)]), np.hstack([p, Z(z1)])], 1)[turn]); Ek.append(np.ones(turn.sum())); Eb.append(np.full(turn.sum(), nb))
        for f in range(1, floors): E.append(np.stack([np.hstack([p, Z(z1 * f / floors)]), np.hstack([q, Z(z1 * f / floors)])], 1)); Ek.append(np.full(n, 2)); Eb.append(np.full(n, nb))
        a, b, cc, dd = np.hstack([p, Z(z0)]), np.hstack([q, Z(z0)]), np.hstack([q, Z(z1)]), np.hstack([p, Z(z1)]); T.extend([np.stack([a, b, cc], 1), np.stack([a, cc, dd], 1)]); Tb.append(np.full(2 * n, nb))
        if floors >= 2:
            for a, b in zip(p, q):
                L = math.dist(a, b); m = int((L - .8) / 3.0)
                if m < 1: continue
                t = (b - a) / L; out = np.array([t[1], -t[0]]); out = out if not g.contains(shapely.Point(*((a + b) / 2 + out * .3))) else -out
                for j in range(m):
                    e = a + t * (L / 2 + (j - (m - 1) / 2) * 3.0)
                    for f in range(floors): W.append((*(e + out * .15), z1 * (f + .55) / floors)); Wn.append((*out, 0)); Wb.append(nb)
    for t in shapely.constrained_delaunay_triangles(g).geoms: T.append(np.hstack([np.array(t.exterior.coords)[:3], np.full((3, 1), z1)])[None]); Tb.append([nb])
    x = g.centroid; cen.append((x.x, x.y, z1)); bk.append(k); ab.append(absz); nm.append(label); nb += 1


est = 0
for r in d["building"]:
    for g in polys(loc(shape(r["geom"]))):
        g = g.simplify(.2)
        if g.area < 9 or name(r) in SKIP or not isle.buffer(3).contains(g.centroid): continue
        H = FIX.get(name(r), r.get("height")); est += H is None; rc = name(r).endswith("号棟") or name(r).startswith("端島小中"); add(g, -3.0, H or 4.0, int(round(H / 3)) if H and H >= 6 and rc or name(r) == "端島小中学校" else 0, 0, False, name(r))
print("建物", nb, "うち高さの記録なし", est, "窓", len(W))
# 護岸: 島の輪郭に沿った厚さ1.4mの壁。12mごとに区切る
ring = np.array(isle.exterior.simplify(.8).coords); cum = np.r_[0, np.cumsum(np.hypot(*np.diff(ring, axis=0).T))]; m = int(cum[-1] / 9); u = np.linspace(0, cum[-1], m + 1); K = np.c_[np.interp(u, cum, ring[:, 0]), np.interp(u, cum, ring[:, 1])]; ctr = np.array(isle.centroid.coords[0]); tops = []
inn = isle.buffer(-7); q = [np.array(nearest_points(inn, shapely.Point(*p))[0].coords[0]) for p in K]
top = np.clip(np.array([ht(*p) for p in q]).ravel() + 1.2, 4.5, 13); top = np.convolve(np.r_[top[-4:], top, top[:4]], np.ones(5) / 5, "same")[4:-4]
q = np.array(q); inw = K + (q - K) / np.maximum(np.linalg.norm(q - K, axis=1, keepdims=True), .1) * 1.4
for a, b, e, f, t0, t1 in zip(K[:-1], K[1:], inw[1:], inw[:-1], top[:-1], top[1:]):
    P4 = Polygon([a, b, e, f]).buffer(0)
    if P4.is_empty or P4.geom_type != "Polygon" or P4.area < 1: continue
    z = (t0 + t1) / 2; k0 = len(E), len(T); add(P4, -1.0, z, 0, 1, True)
    E[k0[0]:] = [np.array([[(*a, z), (*b, z)], [(*f, z), (*e, z)]])]; Ek[k0[0]:] = [np.zeros(2)]; Eb[k0[0]:] = [np.full(2, nb - 1)]      # 上のふちの線だけ残す
print("護岸の区切り", int(np.sum(bk)), "高さ %.1f〜%.1f m" % (top.min(), top.max()))
np.savez_compressed(f"geo/{GEO}_bldg.npz", E=np.concatenate(E).astype(F), Ek=np.concatenate(Ek).astype("u1"), Eb=np.concatenate(Eb).astype("i4"), T=np.concatenate(T).astype(F), Tb=np.concatenate(Tb).astype("i4"), cen=np.array(cen, F),
    bk=np.array(bk, "u1"), abs=np.array(ab), win=np.array(W, F), wn=np.array(Wn, F), wb=np.array(Wb, "i4"), name=np.array(nm))


# ---------------------------------------------------------------- 線: 見学通路、通り、海岸線
def seg(ls, z=None, step=6.0):
    out = []
    for l in ls:
        p = np.array(l.segmentize(step).coords)[:, :2]; z_ = ht(p[:, 0], p[:, 1]) + .35 if z is None else np.full(len(p), z); p = np.c_[p, z_]; out.append(np.stack([p[:-1], p[1:]], 1))
    return np.concatenate(out).astype(F) if out else np.zeros((0, 2, 3), F)


tour = [l for r in d["land_use"] for p in polys(loc(shape(r["geom"]))) for l in lines(p.boundary)]; foot = [l for r in d["segment"] if r["subtype"] == "road" for l in lines(loc(shape(r["geom"])))]
pier = [l for r in d["infra"] if r["class"] in ("pier", "breakwater") for p in polys(loc(shape(r["geom"]))) for l in lines(p.boundary)]
rock = [l for r in d["land"] for p in polys(loc(shape(r["geom"]))) if p.distance(isle) > 1 for l in lines(p.boundary)]
cg = contourpy.contour_generator(gx[::3], -gx[::3], np.where(ins | (hx < 480), 0, h)[::3, ::3]); far = [LineString(l).simplify(6) for l in cg.lines(1.0) if len(l) > 24]
z3 = np.zeros((0, 2, 3), F); np.savez_compressed(f"geo/{GEO}_city.npz", road=seg(tour), minor=seg(foot), rail=z3, hatch=z3, shore=seg([isle.exterior] + pier, .1), contour=z3, coast=np.concatenate([seg(rock, .1), seg(far, .1, 1e9)]), tr=np.zeros((0, 2), F), trn=np.zeros(0, "i4"), court=np.array(local(*P["target"]), F), isle=np.array(isle.exterior.simplify(.5).coords, F))
print("見学通路", len(tour), "通り", len(foot), "岩", len(rock), "遠くの海岸線", len(far), "結ぶ相手 %.0f m" % np.hypot(*local(*P["target"])))
