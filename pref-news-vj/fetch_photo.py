#!/usr/bin/env python3
"""写真を、街の線画と同じ座標（体育館が原点、x=長手、y=おおむね北、単位 m）の1枚の画像に敷き直す。

  python3 fetch_photo.py sat TCI.tif                       Sentinel-2 L2A の真色画像（53SMU）→ geo/photo_sat.jpg（10m/px）
  python3 fetch_photo.py gsi nendophoto2021 photo_now 2021年度     国土地理院の空中写真タイル → geo/photo_now.jpg（1m/px）と photo_now_c.jpg（中央 0.4m/px）
  python3 fetch_photo.py gsi ort_old10 photo_60s 1961-69年 center   体育館のまわりだけ → geo/photo_60s_c.jpg
  python3 fetch_photo.py years                              中心のタイルがある年代を調べる
国土地理院のタイルは1枚ずつ間をおいて取り、cache/ に残す。
"""
import io, json, math, os, sys, time, urllib.error, urllib.request
import numpy as np
from PIL import Image

LON, LAT, ROT = 134.0637951, 34.3451998, 5.8
KX, KY = 111320 * math.cos(math.radians(LAT)), 110940
C, S = math.cos(math.radians(ROT)), math.sin(math.radians(ROT))
GSI = "https://cyberjapandata.gsi.go.jp/xyz/{}/{}/{}/{}.{}"
EXT = lambda layer: "png" if layer.startswith(("nendo", "ort_", "airphoto")) else "jpg"


def lonlat(x, y): return LON + (C * x + S * y) / KX, LAT + (-S * x + C * y) / KY


def grid(ext, res):
    x0, y0, x1, y1 = ext; x = np.arange(x0 + res / 2, x1, res); y = np.arange(y1 - res / 2, y0, -res)          # 画像の上が y の大きい側
    return np.meshgrid(x, y)


def utm53(lon, lat):
    a, f, k0 = 6378137.0, 1 / 298.257223563, .9996; e2 = f * (2 - f); ep = e2 / (1 - e2); p, l = np.radians(lat), np.radians(lon - 135)
    N = a / np.sqrt(1 - e2 * np.sin(p) ** 2); T = np.tan(p) ** 2; Q = ep * np.cos(p) ** 2; A = np.cos(p) * l
    M = a * ((1 - e2 / 4 - 3 * e2 ** 2 / 64 - 5 * e2 ** 3 / 256) * p - (3 * e2 / 8 + 3 * e2 ** 2 / 32 + 45 * e2 ** 3 / 1024) * np.sin(2 * p) + (15 * e2 ** 2 / 256 + 45 * e2 ** 3 / 1024) * np.sin(4 * p) - 35 * e2 ** 3 / 3072 * np.sin(6 * p))
    return 5e5 + k0 * N * (A + (1 - T + Q) * A ** 3 / 6), k0 * (M + N * np.tan(p) * (A ** 2 / 2 + (5 - T + 9 * Q + 4 * Q * Q) * A ** 4 / 24))


def bil(im, u, v):
    """u,v は画素の中心を .5 とする座標"""
    u, v = np.clip(u - .5, 0, im.shape[1] - 1.001), np.clip(v - .5, 0, im.shape[0] - 1.001); i, j = u.astype(int), v.astype(int); a, b = (u - i)[..., None], (v - j)[..., None]
    return (im[j, i] * (1 - a) + im[j, i + 1] * a) * (1 - b) + (im[j + 1, i] * (1 - a) + im[j + 1, i + 1] * a) * b


def save(name, im, ext, note):
    Image.fromarray(np.clip(im + .5, 0, 255).astype(np.uint8)).save(f"geo/{name}.jpg", quality=86)
    json.dump(dict(ext=ext, note=note), open(f"geo/{name}.json", "w"), ensure_ascii=False); print(name, im.shape, ext)


def sat(tif):
    Image.MAX_IMAGE_PIXELS = None; ext = [-12600, -9300, 12000, 16000]; E, N = utm53(*lonlat(*grid(ext, 10.0))); u, v = (E - 399960) / 10, (3900000 - N) / 10
    print("範囲(画素)", u.min(), u.max(), v.min(), v.max()); im = Image.open(tif); b = (int(u.min()) - 3, int(v.min()) - 3, min(10980, int(u.max()) + 4), min(10980, int(v.max()) + 4))
    save("photo_sat", bil(np.asarray(im.crop(b), np.float32), u - b[0], v - b[1]), ext, "Copernicus Sentinel-2 / " + os.path.basename(tif))


def tile(layer, z, x, y):
    p = f"cache/{layer}/{z}_{x}_{y}"
    if os.path.exists(p): b = open(p, "rb").read()
    else:
        try: b = urllib.request.urlopen(urllib.request.Request(GSI.format(layer, z, x, y, EXT(layer)), headers={"User-Agent": "map-photo-fetch/1.0"}), timeout=20).read()
        except urllib.error.HTTPError as e:
            if e.code != 404: raise
            b = b""
        os.makedirs(os.path.dirname(p), exist_ok=True); open(p, "wb").write(b); time.sleep(.05)
    return np.asarray(Image.open(io.BytesIO(b)).convert("RGB"), np.float32) if b else None


def merc(lon, lat, z): n = 256 * 2 ** z; return (lon + 180) / 360 * n, (1 - np.arcsinh(np.tan(np.radians(lat))) / math.pi) / 2 * n


def gsi(layer, name, note="", center=""):
    """center を付けると、体育館のまわりだけを取る"""
    for nm, z, ext, res in ((name, 17, [-2100, -1500, 1500, 1500], 1.0), (name + "_c", 18 if layer in ("seamlessphoto", "ort") or layer.startswith("nendo") else 17, [-450, -450, 450, 650], .4))[1 if center else 0:]:
        u, v = merc(*lonlat(*grid(ext, res)), z); a, b, c, d = int(u.min()) // 256, int(v.min()) // 256, int(u.max() + 1) // 256, int(v.max() + 1) // 256
        im = np.zeros(((d - b + 1) * 256, (c - a + 1) * 256, 3), np.float32); miss = 0; print(nm, "タイル", (c - a + 1) * (d - b + 1), flush=True)
        for y in range(b, d + 1):
            for x in range(a, c + 1):
                q = tile(layer, z, x, y)
                if q is None: miss += 1
                else: im[(y - b) * 256:(y - b + 1) * 256, (x - a) * 256:(x - a + 1) * 256] = q
        print("欠け", miss); save(nm, bil(im, u - a * 256, v - b * 256), ext, note or layer)


def years():
    u, v = merc(LON, LAT, 17); x, y = int(u) // 256, int(v) // 256
    for l in ["seamlessphoto", "ort_USA10", "ort_old10", "gazo1", "gazo2", "gazo3", "gazo4"] + [f"nendophoto{k}" for k in range(2007, 2027)]:
        q = tile(l, 17, x, y); print(l, "なし" if q is None else "あり 平均%d ばらつき%d" % (q.mean(), q.std()))


if __name__ == "__main__": dict(sat=sat, gsi=gsi, years=years)[sys.argv[1]](*sys.argv[2:])
