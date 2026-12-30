#!/usr/bin/env python3
"""国土交通省 PLATEAU の3D都市モデル（CityGML）→ 描画用の線と面 geo/*_bldg.npz。座標は place.py。
  EP=kagawa python3 build_plateau.py GML_DIR
GML は公式APIでまとめて受け取れる（README の「建物データの取り直し」）。高さは航空測量による実測値。
LOD2（屋根の形まである建物）はその面をそのまま、LOD1 は実測の高さの箱で描く。屋根の形がない建物に、形を足すことはしない。
"""
import glob, json, math, os, sys
from multiprocessing import Pool
import numpy as np
import shapely, mapbox_earcut
from lxml import etree

from place import P, LON, LAT, KX, KY, C as c, S as s, GEO, local
GML, BLD = "{http://www.opengis.net/gml}", "{http://www.opengis.net/citygml/building/2.0}"
SHIP = P["self_r"]                                                       # この半径に中心がある大きな建物は主役そのもの（別モデル）
FINE = P["fine"]                                                         # 主役か、線で結ぶ相手からこの距離までは細部を残す
FAR, TALL = P["far"]                                                     # FAR より遠くは、高さ TALL m 以上の建物だけ（遠景の軽さのため）
COURT = local(*P["target"])


def ring(e):
    q = np.array(e.text.split(), "f8").reshape(-1, 3)[:-1]; x, y = (q[:, 1] - LON) * KX, (q[:, 0] - LAT) * KY; return np.stack([c * x - s * y, s * x + c * y, q[:, 2]], 1)


def polygons(e):
    for p in e.iter(GML + "Polygon"):
        r = [ring(l) for l in p.iter(GML + "posList")]
        if len(r[0]) > 2: yield r


def cut(rs):
    """平らな多角形（穴つき）→ 三角形"""
    P = np.concatenate(rs); a = rs[0]; n = np.cross(a, np.roll(a, -1, 0)).sum(0); n /= np.linalg.norm(n) + 1e-12; k = [i for i in range(3) if i != int(np.argmax(np.abs(n)))]
    t = P[mapbox_earcut.triangulate_float64(np.ascontiguousarray(P[:, k]), np.cumsum([len(r) for r in rs]).astype("u4"))].reshape(-1, 3, 3); m = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]) @ n < 0; t[m] = t[m][:, ::-1]; return t      # 表が外を向くように揃える


def one(b):
    """1棟 → (辺, 辺の種類, 三角形, 中心と高さ, 建築年, LOD)"""
    yr = b.findtext(BLD + "yearOfConstruction") or "0"; yr = int(yr) if yr.isdigit() and 1800 < int(yr) < 2030 else 0; st = b.findtext(BLD + "storeysAboveGround") or "0"; st = int(st) if st.isdigit() and int(st) < 60 else 0
    l1 = b.find(BLD + "lod1Solid"); walls = [e for e in b.iter(BLD + "WallSurface", BLD + "RoofSurface", BLD + "OuterFloorSurface", BLD + "OuterCeilingSurface", BLD + "ClosureSurface")]; E, K, T = [], [], []
    if l1 is None: return None
    L = list(polygons(l1)); z0 = min(r[0][:, 2].min() for r in L); top = max((r for r in L if np.ptp(r[0][:, 2]) < .02), key=lambda r: r[0][0, 2]); g = shapely.Polygon(top[0][:, :2], [r[:, :2] for r in top[1:]]).buffer(0)
    if g.is_empty or g.area < 9: return None
    ctr = np.array(g.centroid.coords[0]); d = min(np.hypot(*ctr), np.hypot(*(ctr - COURT)))
    if np.hypot(*ctr) < SHIP and g.area > 900: return None
    if d > FINE and g.area < 45: return None
    h = float(top[0][0, 2] - z0)
    if np.hypot(*ctr) > FAR and h < TALL and g.area < 900: return None
    mh = b.findtext(BLD + "measuredHeight"); big = P["far"][1] and mh and float(mh) > 90                                  # 遠くの超高層も、屋根の形があれば使う（箱の高さは平均なので、尖った建物が低く出る）
    if walls and (d < FINE or big):
        for e in walls:
            wall = e.tag.endswith("WallSurface")
            for r in polygons(e):
                t = cut(r)
                if not len(t): continue
                T.append(t)
                for a in r:
                    q = np.roll(a, -1, 0); v = np.hypot(*(q - a)[:, :2].T) < .05; S = np.stack([a, q], 1)
                    if wall: E.append(S[v]); K.append(np.ones(v.sum()))          # 壁からは縦の角だけ
                    else: E.append(S); K.append(np.zeros(len(S)))
        if T:
            T, E, K = np.concatenate(T), np.concatenate(E), np.concatenate(K); k = np.sort(np.round(E * 20).astype("i8").reshape(-1, 2, 3).view([("", "i8")] * 3).reshape(-1, 2), 1); _, i = np.unique(k, axis=0, return_index=True); E, K = E[i], K[i]      # 隣の面と共有する辺は1本に
            z0 = min(z0, float(T[..., 2].min())); T[..., 2] -= z0; E[..., 2] -= z0; return E, K, T, (*ctr, float(T[..., 2].max())), yr, 2, st
    g = g.simplify(.25 if d < FINE else 1.2)
    for g in ([g] if g.geom_type == "Polygon" else list(g.geoms)):
        g = shapely.geometry.polygon.orient(g, 1.0)
        rs = [np.array(q.coords)[:-1] for q in (g.exterior, *g.interiors)]
        for p in rs:
            q = np.roll(p, -1, 0); n = len(p); lo, hi = np.zeros((n, 1)), np.full((n, 1), h); A, B, C_, D_ = np.hstack([p, lo]), np.hstack([q, lo]), np.hstack([q, hi]), np.hstack([p, hi]); T += [np.stack([A, B, C_], 1), np.stack([A, C_, D_], 1)]
            v0, v1 = p - np.roll(p, 1, 0), q - p; turn = np.abs(np.degrees(np.arctan2(v0[:, 0] * v1[:, 1] - v0[:, 1] * v1[:, 0], (v0 * v1).sum(1)))) > 24; E.append(np.stack([D_, C_], 1)); K.append(np.zeros(n))
            if d < FINE: E += [np.stack([A, B], 1), np.stack([A, D_], 1)[turn]]; K += [np.full(n, 2), np.ones(turn.sum())]
        T.append(cut([np.hstack([p, np.full((len(p), 1), h)]) for p in rs]))
    return np.concatenate(E), np.concatenate(K), np.concatenate(T), (*ctr, h), yr, 1, st


def tile(f):
    out = []
    for _, b in etree.iterparse(f, tag=BLD + "Building"):
        r = one(b); b.clear()
        while b.getprevious() is not None: del b.getparent()[0]
        if r: out.append(r)
    n = np.arange(len(out)); return os.path.basename(f)[:8], [np.concatenate([r[0] for r in out]).astype("f4"), np.concatenate([r[1] for r in out]).astype("u1"), np.repeat(n, [len(r[0]) for r in out]), np.concatenate([r[2] for r in out]).astype("f4"), np.repeat(n, [len(r[2]) for r in out]), np.array([r[3] for r in out], "f4"), np.array([r[4] for r in out], "i2"), np.array([r[5] for r in out], "u1"), np.array([r[6] for r in out], "u1")] if out else None


if __name__ == "__main__":
    fs = sorted(glob.glob(sys.argv[1] + "/*_bldg_*.gml"), key=os.path.getsize, reverse=True)
    with Pool(4) as p: R = [r for _, r in sorted(p.imap_unordered(tile, fs), key=lambda q: q[0]) if r]
    o = 0
    for r in R: r[2] = r[2] + o; r[4] = r[4] + o; o += len(r[5])
    E, Ek, Eb, T, Tb, cen, year, lod, st = (np.concatenate([r[i] for r in R]) for i in range(9)); r0 = np.hypot(cen[:, 0], cen[:, 1])
    np.savez_compressed(f"geo/{GEO}_bldg.npz", E=E, Ek=Ek, Eb=Eb.astype("i4"), T=T, Tb=Tb.astype("i4"), cen=cen, year=year, lod=lod, st=st)
    print("建物", len(cen), "屋根の形あり", int((lod == 2).sum()), "辺", len(E), "三角", len(T), "| 300m以内", int((r0 < 300).sum()), "1km以内", int((r0 < 1000).sum()), "| 建築年が分かる", int((year > 0).sum()), "| 高さ 中央値 %.1f 最大 %.1f" % (np.median(cen[:, 2]), cen[:, 2].max()))
    for q in cen[np.argsort(-cen[:, 2])[:6]]: print("  高い建物 %.0f m  位置 (%.0f, %.0f)" % (q[2], q[0], q[1]))
