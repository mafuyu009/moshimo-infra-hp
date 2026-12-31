"""街の建物・山・等高線のデータと、裁判所の場面の波。見た目（黒地に細い線）は film.py のまま。
建物: 国土交通省 PLATEAU（build_plateau.py。形と高さは測量の値）。等高線: 国土地理院の標高タイル（build_terrain.py。街は1mごと、山は10mごと・50mごとに明るく）。
波: 体育館から広がり、先端が裁判所へ伸びる線の先と重なる。通った所から建物が跳ね上がり、金属に変わる。
"""
import json, math, os
import numpy as np
from place import P as PL, GEO, ROT

HERE = os.path.dirname(os.path.abspath(__file__)); F = np.float32; R = {}
LOW, BASE, PW = PL["low"], PL["base"], PL["wave"]
#                                                     # 標高 LOW m より高い所を山として立てる。街は標高 BASE m 前後なので、そこを地面の 0 とする
T0, T1 = .70, 1.75                                                        # 裁判所の場面: 線と波が出る時刻、裁判所に届く時刻（場面の頭からの秒。v2 の音の刻みと同じ）
ss = lambda x, a, b: (lambda q: q * q * (3 - 2 * q))(np.clip((x - a) / (b - a), 0, 1))


# ---------------------------------------------------------------- 波
def reach(a): return max(0.0, (a - T0) / (T1 - T0)) ** PW               # 波の先頭。裁判所までの距離を 1 とした半径。届いたあとも街の外まで広がる


def since(r, a, L): return a - (T0 + (T1 - T0) * (np.maximum(r, 1) / L) ** (1 / PW))      # 半径 r の所を波が通ってからの秒


def crest(q): return np.where(q > 0, np.minimum(q / .06, 1) * np.exp(-np.maximum(q - .06, 0) / .20), 0)      # 通った直後だけ 1 になる山


def leap(h, k): return 1 + k * (1.5 * np.minimum(1, 25 / np.maximum(h, 2)) + 24 / np.maximum(h, 2))              # 建物の高さの倍率。元の高さに必ず戻る


# ---------------------------------------------------------------- データ
def bil(a, x, y, half, res):
    n = a.shape[0]; u = np.clip((x + half) / res - .5, 0, n - 1.01); v = np.clip((half - y) / res - .5, 0, n - 1.01); i, j = u.astype(np.int32), v.astype(np.int32); p, q = (u - i).astype(F), (v - j).astype(F); s = a.ravel(); o = j * n + i; return (s[o] * (1 - p) + s[o + 1] * p) * (1 - q) + (s[o + n] * (1 - p) + s[o + n + 1] * p) * q


def height(x, y, px=1.0): k = int(np.clip(round(math.log2(max(px / R["res"], 1))), 0, 3)); return bil(R["hb"][k], x, y, R["hb"][k].shape[0] * R["res"] * 2 ** k / 2, R["res"] * 2 ** k)


def load(G):
    """街のデータを G に入れる"""
    b = np.load(f"{HERE}/geo/{GEO}_bldg.npz"); z = np.load(f"{HERE}/geo/{GEO}_terrain.npz"); R["half"], R["res"] = float(z["half"]), float(z["res"]); R["hb"] = [z["h"].astype(F) / 10]
    for _ in range(3): a = R["hb"][-1]; a = a[: a.shape[0] // 2 * 2, : a.shape[1] // 2 * 2]; R["hb"].append((a[::2, ::2] + a[1::2, ::2] + a[::2, 1::2] + a[1::2, 1::2]) / 4)
    cen = b["cen"]; g = height(cen[:, 0], cen[:, 1]); up = np.where(g > LOW, g - BASE, 0).astype(F); up[b["abs"] if "abs" in b.files else []] = 0; G.update({k: b[k] for k in ("bk", "win", "wn", "wb") if k in b.files}); E, T, Eb, Tb = b["E"].copy(), b["T"].copy(), b["Eb"], b["Tb"]; R.update(z0=up, Ez=E[..., 2].copy(), Tz=T[..., 2].copy()); E[..., 2] += up[Eb][:, None]; T[..., 2] += up[Tb][:, None]
    G.update(E=E, Ek=b["Ek"], Eb=Eb, T=T, Tb=Tb, cen=cen); r = np.zeros(len(cen), F); np.maximum.at(r, Tb, np.linalg.norm(T[..., :2] - cen[Tb][:, None, :2], axis=2).max(1)); R["rad"] = np.hypot(r, cen[:, 2] / 2 + 1); R["mid"] = np.c_[cen[:, :2], up + cen[:, 2] / 2].astype(F); R["rc"] = np.hypot(cen[:, 0], cen[:, 1])
    P = []                                                                # 山の面: 近くは48m、遠くは96mの網
    for st, lo, hi in PL.get("mesh", ((3, 0, 6200), (6, 6200, 1e9))):
        n = R["hb"][0].shape[0]; o = max(0, int((R["half"] - hi) / R["res"]) - st); o -= o % st; h = R["hb"][0][o:n - o:st, o:n - o:st]; m = h.shape[0]; g = -R["half"] + (np.arange(m) * st + o + .5) * R["res"]; X, Y = np.meshgrid(g, -g); V = np.stack([X, Y, h - BASE], -1).astype(F); a, c, d, e = V[:-1, :-1], V[1:, :-1], V[1:, 1:], V[:-1, 1:]; r = np.maximum(np.abs(a[..., 0]), np.abs(a[..., 1])); k = (np.stack([a, c, d, e])[..., 2].max(0) > LOW - BASE) & (r >= lo) & (r < hi); P += [np.stack([a, c, d], -2)[k], np.stack([a, d, e], -2)[k]]
    R["hill"] = np.concatenate(P); R["hc"] = R["hill"].mean(1); R["cs"], R["cl"] = np.concatenate([z["cs"], np.zeros(z["cs"].shape[:2] + (1,), F) + .05], -1).astype(F), z["cl"]


def seen(c, W, H, tiny=.45):
    """画面に入る建物だけを残す"""
    q = (R["mid"] - c["eye"]) @ c["M"].T; z = np.maximum(q[:, 2], .1); m = R["rad"]; r = m * c["foc"] / z; x, y = W / 2 + c["foc"] * q[:, 0] / z, c["cy"] - c["foc"] * q[:, 1] / z; return (q[:, 2] > 2 - m) & (((x > -r - 4) & (x < W + r + 4) & (y > -r - 90) & (y < H + r + 90)) | (q[:, 2] < m * 1.5)) & (r > tiny)


# ---------------------------------------------------------------- 裁判所の場面の金属（街が広く、建物が小さいので、Blender ではなく本編の解像度で直接計算する）
SUN = (lambda a, e: np.array([math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e)], F))(math.radians(-110 + ROT), math.radians(32))      # 冬の昼過ぎ: 真北から200度、高さ32度
STEEL = np.array([(0, .006, .007, .010), (.10, .040, .043, .050), (.30, .165, .170, .182), (.60, .52, .53, .55), (1.0, 1.0, .99, .97)], F)      # 明るさ → 白銀の色


def shade_map(G, raster, half=3600.0, res=2.0):
    """太陽から見た奥行き。落ちる影を求めるのに使う"""
    u = np.cross([0, 0, 1], SUN); u /= np.linalg.norm(u); R["sun"] = np.stack([u, np.cross(SUN, u), SUN]).astype(F); q = (np.concatenate([G["T"], G["ship"].tri]).reshape(-1, 3) @ R["sun"].T).reshape(-1, 3, 3); n = int(2 * half / res); k = (np.abs(q[..., 0]).min(1) < half) & (np.abs(q[..., 1]).min(1) < half)
    p = np.ascontiguousarray(np.stack([(q[k][..., 0] + half) / res, (half - q[k][..., 1]) / res, 2e4 - q[k][..., 2]], -1).astype(F).reshape(-1, 9)); R["shd"] = raster(p, np.zeros(len(p), np.int32), n, n)[1], half, res; r = np.random.default_rng(4); R["tilt"] = r.normal(0, .020, (len(G["cen"]), 2)).astype(F)


def shadow(P):
    """1 = 日なた、0 = 影"""
    zb, half, res = R["shd"]; q = P @ R["sun"].T; n = zb.shape[0]; u, v = (q[:, 0] + half) / res - .5, (half - q[:, 1]) / res - .5; i, j = np.clip(u.astype(np.int32), 0, n - 2), np.clip(v.astype(np.int32), 0, n - 2); a, b = np.clip(u - i, 0, 1), np.clip(v - j, 0, 1); s = zb.ravel(); o = j * n + i; t = 2e4 - q[:, 2] - 2.6; return (((s[o] > t) * (1 - a) + (s[o + 1] > t) * a) * (1 - b) + ((s[o + n] > t) * (1 - a) + (s[o + n + 1] > t) * a) * b).astype(F)


def steel(P, V, n, b, hh, a, band):
    """金属の面: 映り込む細長い照明を2本置き、面の向きごとの明るさを計算する。建物ごとに向きを1度ほど変えて、きらめきを散らす。band = 街を渡る光の帯"""
    n = n + np.c_[R["tilt"][b], np.zeros(len(b), F)]; n /= np.linalg.norm(n, axis=1, keepdims=True); d = (V * n).sum(1, keepdims=True); n = np.where(d > 0, -n, n); d = -np.abs(d); r = V - 2 * d * n; w = np.arctan2(r[:, 1], r[:, 0]); e = np.clip(r[:, 2], -1, 1); roof = n[:, 2] > .35
    L = .060 + .10 * np.clip(e, 0, 1) + .55 * np.exp(-((e - .26 - .10 * np.sin(w * 2 + a * .5)) / .13) ** 2) + .50 * np.exp(-((e - .76 - .04 * math.sin(a * .8)) / .075) ** 2) * (.40 + .60 * np.cos(w - 2.9 - a * .10) ** 2) + .22 * (1 + d[:, 0]) ** 3 + band * np.where(roof, 1.0, .25)
    L = L * np.where(roof, 1, .45 + .55 * np.clip(hh / 9, 0, 1)) * (.50 + .50 * shadow(P + n * 1.6)); return np.stack([np.interp(L, STEEL[:, 0], STEEL[:, q]) for q in (1, 2, 3)], -1).astype(F)
