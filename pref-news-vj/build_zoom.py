#!/usr/bin/env python3
"""冒頭の「日本列島から現地まで」の絵を作る（EP で題材を選ぶ）。

  python3 build_zoom.py fetch     国土地理院のランドサットのタイル（seamlessphoto ズーム9〜12）を cache/ に取る
  python3 build_zoom.py build NE_DIR   geo/zoom_題材_*.jpg（現地を中心にした正距方位図法の重ね。1段ごとに1画素が2倍）と geo/zoom_題材.npz（海岸線と県の輪郭）

NE_DIR には Natural Earth の ne_10m_land.geojson と ne_10m_admin_1_states_provinces.geojson を置く（パブリックドメイン）。
ランドサットの画像がある所だけを写真にし、ほかの陸は暗い面、海は黒に近い紺。国境線は引かない。
"""
import io, json, math, os, sys, time, urllib.error, urllib.request
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import gaussian_filter, map_coordinates
from place import EP, LON, LAT, ROT

F = np.float32; R = 6371000.0; CACHE = os.path.join("cache", "seamlessphoto"); URL = "https://cyberjapandata.gsi.go.jp/xyz/seamlessphoto/{}/{}/{}.jpg"
LEVELS = [(20, 2000, 12), (40, 2000, 12), (80, 2000, 11), (160, 2000, 10), (320, 2000, 9), (640, 2000, 9), (1280, 3200, 9), (2560, 2200, 9)]      # 1画素のm, 一辺, タイルのズーム
SEA, LAND = np.array([.0075, .0135, .027], F), np.array([.030, .034, .041], F); CODE = dict(kagawa="香川県", nakano="東京都", hashima="長崎県")[EP]
c, s = math.cos(math.radians(ROT)), math.sin(math.radians(ROT)); p0, l0 = math.radians(LAT), math.radians(LON)


def lonlat(x, y):
    """現地の座標(m)→経度・緯度。中心からの距離と向きが正しい図法"""
    e, n = c * x + s * y, -s * x + c * y; rho = np.maximum(np.hypot(e, n), 1e-6); q = rho / R; sq, cq = np.sin(q), np.cos(q)
    return np.degrees(l0 + np.arctan2(e * sq, rho * math.cos(p0) * cq - n * math.sin(p0) * sq)), np.degrees(np.arcsin(np.clip(cq * math.sin(p0) + n * sq * math.cos(p0) / rho, -1, 1)))


def local(lon, lat):
    l, p = np.radians(lon), np.radians(lat); k = np.arccos(np.clip(math.sin(p0) * np.sin(p) + math.cos(p0) * np.cos(p) * np.cos(l - l0), -1, 1)); g = np.where(k < 1e-9, 1, k / np.maximum(np.sin(k), 1e-12)) * R
    e, n = g * np.cos(p) * np.sin(l - l0), g * (math.cos(p0) * np.sin(p) - math.sin(p0) * np.cos(p) * np.cos(l - l0)); return c * e - s * n, s * e + c * n


def merc(lon, lat, z): n = 256 * 2 ** z; return (lon + 180) / 360 * n, (1 - np.arcsinh(np.tan(np.radians(lat))) / math.pi) / 2 * n
def grid(g, N): a = (np.arange(N) + .5 - N / 2) * g; return np.meshgrid(a, -a)


def japan():
    """ランドサットがある範囲のうち、陸のタイル（列島と北方領土、南西諸島）"""
    L = []
    for f in json.load(open("cache/jpn.json")):
        G = f["geometry"]; L += [np.array(p[0]) for p in (G["coordinates"] if G["type"] == "MultiPolygon" else [G["coordinates"]])]
    L.append(np.array([(145.3, 43.3), (149.0, 45.6), (148.0, 44.6), (146.5, 43.6), (147.2, 44.2)])); return L


def need():
    T = set()
    for P in japan():
        u, v = merc(P[:, 0], P[:, 1], 9); x0, x1, y0, y1 = (int(q // 256) for q in (u.min(), u.max(), v.min(), v.max())); m = Image.new("L", ((x1 - x0 + 1) * 16, (y1 - y0 + 1) * 16)); ImageDraw.Draw(m).polygon([((a / 256 - x0) * 16, (b / 256 - y0) * 16) for a, b in zip(u, v)], fill=255, outline=255); a = np.asarray(m)
        T |= {(9, x0 + j, y0 + i) for i in range(y1 - y0 + 1) for j in range(x1 - x0 + 1) if a[i * 16:i * 16 + 16, j * 16:j * 16 + 16].any()}
    for g, N, z in LEVELS:
        if z < 9 or g > 320: continue
        u, v = merc(*lonlat(*grid(g * 12, N // 12 + 2)), z); T |= {(z, int(a), int(b)) for a, b in zip((u // 256).ravel(), (v // 256).ravel())}
    return sorted(T)


def tile(q):
    p = os.path.join(CACHE, "%d_%d_%d" % q)
    if not os.path.exists(p):
        for k in range(4):
            try: b = urllib.request.urlopen(urllib.request.Request(URL.format(*q), headers={"User-Agent": "map-photo-fetch/1.0"}), timeout=25).read(); break
            except urllib.error.HTTPError as e:
                if e.code == 404: b = b""; break
                time.sleep(1 + 2 * k)
            except OSError: time.sleep(1 + 2 * k)
        else: return None
        open(p + ".part%d" % os.getpid(), "wb").write(b); os.replace(p + ".part%d" % os.getpid(), p); time.sleep(.05)
    return p


def mosaic(z, u, v):
    """必要な範囲のタイルを1枚につなぐ → (絵, 画像がある所, 左上)"""
    x0, x1, y0, y1 = (int(q // 256) for q in (u.min(), u.max(), v.min(), v.max())); im = np.zeros(((y1 - y0 + 1) * 256, (x1 - x0 + 1) * 256, 3), np.uint8); ok = np.zeros(im.shape[:2], np.uint8)
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            p = os.path.join(CACHE, f"{z}_{x}_{y}")
            if os.path.exists(p) and os.path.getsize(p): im[(y - y0) * 256:(y - y0) * 256 + 256, (x - x0) * 256:(x - x0) * 256 + 256] = np.asarray(Image.open(p).convert("RGB")); ok[(y - y0) * 256:(y - y0) * 256 + 256, (x - x0) * 256:(x - x0) * 256 + 256] = 255
    return im, ok, x0 * 256, y0 * 256


def rings(G): return [np.array(r, float) for p in (G["coordinates"] if G["type"] == "MultiPolygon" else [G["coordinates"]]) for r in p]
def area(g, N, P): im = Image.new("L", (N, N)); d = ImageDraw.Draw(im); [d.polygon([(a / g + N / 2, N / 2 - b / g) for a, b in zip(x, y)], fill=255) for x, y in P]; return np.asarray(im, F) / 255
def half(a): a = a[: a.shape[0] // 2 * 2, : a.shape[1] // 2 * 2].astype(F); return (a[::2, ::2] + a[1::2, ::2] + a[::2, 1::2] + a[1::2, 1::2]) / 4


def build(ne):
    polys = [q for q in (np.stack(local(r[:, 0], r[:, 1])) for f in json.load(open(f"{ne}/ne_10m_land.geojson"))["features"] for r in rings(f["geometry"])) if np.hypot(*q).min() < 4.5e6]
    # 線: 海岸線（国や地域で区別しない）、県どうしの境、対象の県
    seg = lambda q, far: np.stack([q[:, :-1], q[:, 1:]], 0).transpose(2, 0, 1)[(np.hypot(*q[:, 1:]) < far) & (np.hypot(*q[:, :-1]) < far)]
    coast = np.concatenate([seg(q, 3.3e6) for q in polys]); cnt, pref = {}, []
    for f in json.load(open("cache/jpn.json")):
        for r in rings(f["geometry"]):
            if f["properties"]["name_ja"] == CODE: pref.append(seg(np.stack(local(r[:, 0], r[:, 1])), 3.3e6))
            k = np.round(r, 5); [cnt.setdefault(tuple(sorted((tuple(u), tuple(v)))), []).append(1) for u, v in zip(k[:-1], k[1:])]
    e = np.array([k for k, v in cnt.items() if len(v) > 1]); inner = np.stack(local(e[..., 0].ravel(), e[..., 1].ravel()), 1).reshape(-1, 2, 2)
    np.savez_compressed(f"geo/zoom_{EP}.npz", coast=coast.astype(F), inner=inner.astype(F), pref=np.concatenate(pref).astype(F)); print("線", len(coast), len(inner), sum(map(len, pref)))
    # 絵: 粗いタイル（ズーム9）を敷き、細かいタイルがある所だけ重ねる。日本の陸と沿岸だけを写真にし、ほかの陸は暗い面のまま
    J = [np.stack(local(r[:, 0], r[:, 1])) for r in japan()]; A = np.concatenate(japan()); a, b = merc(A[:, 0], A[:, 1], 9); cache = {9: pyramid(9, a, b)}; M = None
    for g, N, z in LEVELS[::-1]:                                          # 粗い段から。明るさと色の基準は列島全体で1回だけ決める
        x, y = grid(g, N); ll = lonlat(x, y); im, w = pick(cache[9], 9, g, *merc(*ll, 9))
        if z > 9: q = merc(*ll, z); i2, w2 = pick(pyramid(z, *q), z, g, *q); w2 = np.clip((gaussian_filter((w2 > .99).astype(F), 6) - .5) * 2, 0, 1)[..., None] if g > 20 else (w2 > .99)[..., None]; im = im * (1 - w2) + i2 * w2; w = np.maximum(w, w2[..., 0])
        land, jp = gaussian_filter(area(g, N, polys), .7), np.clip(gaussian_filter(area(g, N, J), max(.8, 5000 / g)) * 6, 0, 1)
        if M is None: m = (area(g, N, J) > .5) & (w > .99); M = np.percentile(im[m].mean(1), (1, 50, 99)); print("列島の明るさ", np.round(M, 3))
        y_ = im.mean(2, keepdims=True); far = float(np.clip((math.log2(g / 40)) / 3, 0, 1)); im = (y_ + (im - y_) * (.26 + (.36 - .22 * far) * land[..., None]) - M[0] * .8) / (M[1] - M[0] * .8) * .36; im = np.clip(im, 0, None); im = im / (1 + .42 * im) * 1.12 * np.array([.97, 1.0, 1.05], F)
        m = land[..., None]; k = .35 + .65 * far; im = im * (1 - k * (1 - m)) + SEA * k * (1 - m); w = (np.clip(gaussian_filter((w > .99).astype(F), 10) * 2 - 1, 0, 1) * (1 - land * (1 - jp)))[..., None]; im = im * w + (SEA + (LAND - SEA) * land[..., None]) * (1 - w)
        Image.fromarray((np.sqrt(np.clip(im / 1.4, 0, 1)) * 255 + .5).astype(np.uint8)).save(f"geo/zoom_{EP}_{g}.jpg", quality=84, subsampling=0); print(g, N, z, "海を暗く", round(far, 2), os.path.getsize(f"geo/zoom_{EP}_{g}.jpg") // 1024, "KB")


def pyramid(z, u, v):
    im, ok, X0, Y0 = mosaic(z, u, v); P = [(im.astype(F) / 255, ok.astype(F) / 255)]
    while z == 9 and len(P) < 4: P.append((half(P[-1][0]), half(P[-1][1])))
    return P, X0, Y0


def pick(Q, z, g, u, v):
    """1画素 g メートルに近い細かさの段から読む → (絵, 画像がある割合)"""
    P, X0, Y0 = Q; k = min(len(P) - 1, max(0, int(round(math.log2(g / (40075016.7 * math.cos(p0) / 256 / 2 ** z)))))); I, O = P[k]; q = [(v - Y0) / 2 ** k - .5, (u - X0) / 2 ** k - .5]
    w = map_coordinates(O, q, order=1, cval=0); return np.stack([map_coordinates(I[..., c], q, order=1, cval=0) for c in range(3)], -1) / np.maximum(w, .02)[..., None], w


if __name__ == "__main__":
    os.makedirs(CACHE, exist_ok=True)
    if sys.argv[1] == "fetch":
        T = need(); t = time.time()
        with ThreadPoolExecutor(3) as ex: r = list(ex.map(tile, T))
        print(EP, len(T), "枚", sum(q is None for q in r), "失敗", round(time.time() - t), "秒")
    else: build(sys.argv[2])
