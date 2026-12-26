#!/usr/bin/env python3
"""公開データから、指定範囲の建物・道路・水面・標高を取って geo/ に保存する。

  python3 fetch_map.py NAME 西経度 南緯度 東経度 北緯度
データ: Overture Maps（AWSの公開バケット。OpenStreetMapほかを統合したもの, ODbL）と、
        AWS Terrain Tiles（標高, Terrarium形式）。必要な行グループだけを範囲指定で読む。
"""
import concurrent.futures as cf, io, json, math, os, re, struct, sys, time, urllib.request
import pyarrow.parquet as pq
from shapely import from_wkb, box

BUCKET = "https://overturemaps-us-west-2.s3.amazonaws.com"
HERE = os.path.dirname(os.path.abspath(__file__))
UA = {"User-Agent": "map-fetch/1.0"}


def get(url, a=None, b=None, tries=4):
    h = dict(UA)
    if a is not None:
        h["Range"] = f"bytes={a}-{b}" if b is not None else f"bytes={a}"
    for k in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=h), timeout=60) as r:
                return r.read()
        except Exception:
            if k == tries - 1:
                raise
            time.sleep(1.5 * 2 ** k)


class Remote(io.RawIOBase):
    """HTTPの範囲読み。末尾(フッタ)は使い回す"""
    def __init__(self, url, size):
        self.url, self.size, self.p = url, size, 0
        n = struct.unpack("<I", get(url, size - 8, size - 1)[:4])[0] + 8
        self.t0 = size - n; self.tail = get(url, self.t0, size - 1)
    def readable(self): return True
    def seekable(self): return True
    def tell(self): return self.p
    def seek(self, o, w=0):
        self.p = o if w == 0 else self.p + o if w == 1 else self.size + o
        return self.p
    def read(self, n=-1):
        n = self.size - self.p if n is None or n < 0 else min(n, self.size - self.p)
        if n <= 0: return b""
        a = self.p; self.p += n
        if a >= self.t0: return self.tail[a - self.t0: a - self.t0 + n]
        return get(self.url, a, a + n - 1)


def files(rel, t):
    x = get(f"{BUCKET}/?list-type=2&prefix=release/{rel}/{t}/&max-keys=1000").decode()
    return [(f"{BUCKET}/{k}", int(s)) for k, s in re.findall(r"<Key>([^<]+\.parquet)</Key>.*?<Size>(\d+)</Size>", x, re.S)]


def hit_groups(f, bb):
    """bbox の統計から、範囲に触れる行グループを探す"""
    r = Remote(*f); pf = pq.ParquetFile(r); md = pf.metadata
    idx = {md.row_group(0).column(c).path_in_schema: c for c in range(md.num_columns)}
    out = []
    for g in range(md.num_row_groups):
        rg = md.row_group(g); s = {k: rg.column(idx["bbox." + k]).statistics for k in ("xmin", "xmax", "ymin", "ymax")}
        if s["xmin"].min <= bb[2] and s["xmax"].max >= bb[0] and s["ymin"].min <= bb[3] and s["ymax"].max >= bb[1]:
            out.append(g)
    return pf, out


def layer(rel, t, cols, bb):
    t0 = time.time(); rows = []; q = box(*bb)
    def one(f):
        pf, gs = hit_groups(f, bb)
        have = [c for c in cols if c in pf.schema_arrow.names]
        got = []
        for g in gs:
            tb = pf.read_row_groups([g], columns=have + ["bbox", "geometry"], use_threads=False)
            bx = tb["bbox"].combine_chunks()
            import pyarrow.compute as pc
            m = pc.and_(pc.and_(pc.less_equal(pc.struct_field(bx, "xmin"), bb[2]), pc.greater_equal(pc.struct_field(bx, "xmax"), bb[0])),
                        pc.and_(pc.less_equal(pc.struct_field(bx, "ymin"), bb[3]), pc.greater_equal(pc.struct_field(bx, "ymax"), bb[1])))
            for r in tb.filter(m).to_pylist():
                ge = from_wkb(bytes(r.pop("geometry"))); r.pop("bbox")
                if ge.intersects(q):
                    r["geom"] = json.loads(__import__("shapely").to_geojson(ge)); got.append(r)
        return got
    fs = files(rel, t)
    with cf.ThreadPoolExecutor(24) as ex:
        for g in ex.map(one, fs):
            rows += g
    print(f"{t}: {len(rows)} 件 / {len(fs)} ファイル {time.time() - t0:.0f}s", flush=True)
    return rows


def terrain(bb, z=15):
    from PIL import Image
    import numpy as np
    n = 2 ** z
    X = lambda lo: (lo + 180) / 360 * n
    Y = lambda la: (1 - math.asinh(math.tan(math.radians(la))) / math.pi) / 2 * n
    x0, x1, y0, y1 = int(X(bb[0])), int(X(bb[2])), int(Y(bb[3])), int(Y(bb[1]))
    im = np.zeros(((y1 - y0 + 1) * 256, (x1 - x0 + 1) * 256), "float32")
    for x in range(x0, x1 + 1):
        for y in range(y0, y1 + 1):
            a = np.asarray(Image.open(io.BytesIO(get(f"https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{z}/{x}/{y}.png"))).convert("RGB"), "float32")
            im[(y - y0) * 256:(y - y0 + 1) * 256, (x - x0) * 256:(x - x0 + 1) * 256] = a[..., 0] * 256 + a[..., 1] + a[..., 2] / 256 - 32768
    return im, dict(z=z, x0=x0, y0=y0)


if __name__ == "__main__":
    name, bb = sys.argv[1], tuple(float(v) for v in sys.argv[2:6])
    rel = sorted(re.findall(r"<Prefix>release/([^/<]+)/</Prefix>", get(f"{BUCKET}/?list-type=2&prefix=release/&delimiter=/").decode()))[-1]
    L = [("building", "theme=buildings/type=building", ["names", "height", "num_floors", "class", "subtype", "sources"]),
         ("segment", "theme=transportation/type=segment", ["names", "class", "subtype", "sources"]),
         ("water", "theme=base/type=water", ["names", "class", "subtype"]),
         ("land_use", "theme=base/type=land_use", ["names", "class", "subtype"])]
    out = dict(name=name, bbox=bb, release=rel)
    with cf.ThreadPoolExecutor(4) as ex:
        for (k, *_), r in zip(L, ex.map(lambda a: layer(rel, a[1], a[2], bb), L)):
            out[k] = r
    os.makedirs(f"{HERE}/geo", exist_ok=True)
    json.dump(out, open(f"{HERE}/geo/{name}.json", "w"), ensure_ascii=False)
    import numpy as np
    im, m = terrain(bb); np.savez_compressed(f"{HERE}/geo/{name}_dem.npz", h=im.astype("float16"), **m)
    print("release", rel, "json", os.path.getsize(f"{HERE}/geo/{name}.json") // 1024, "KB  dem", im.shape, float(im.min()), float(im.max()))
