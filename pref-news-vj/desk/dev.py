"""Blender の絵（光の量のまま）を読み、写真らしい色に現像する"""
import numpy as np, OpenEXR
from scipy.ndimage import gaussian_filter, zoom

F = np.float32


def load(p):
    """色 (H,W,3) と、コーヒーの厚み (H,W)。範囲を絞って描いた絵は、全体の大きさに戻して範囲も返す"""
    with OpenEXR.File(p) as f:
        part = f.parts[0]; c = {k: v.pixels for q in f.parts for k, v in q.channels.items()}; dw, sz = part.header["dataWindow"], part.header["displayWindow"]
    key = next(k for k in c if "Combined" in k); x = c[key]
    if x.ndim == 2: base = key.rsplit(".", 1)[0]; x = np.stack([c[f"{base}.{q}"] for q in "RGB"], -1)
    lq = next((v for k, v in c.items() if ".liq" in k), None); lq = np.zeros(x.shape[:2], F) if lq is None else (lq if lq.ndim == 2 else lq[..., 0])
    return x[..., :3].astype(F), lq.astype(F), (int(dw[0][0]), int(dw[0][1]), int(sz[1][0]) + 1, int(sz[1][1]) + 1)


def tone(x):
    """明るい所をなだらかに抑える（ACES の近似）。先に色を少し混ぜて、原色の飛びを防ぐ"""
    M = np.array([[.80, .14, .06], [.09, .83, .08], [.05, .13, .82]], F); x = np.maximum(x @ M.T, 0); y = (x * (2.51 * x + .03)) / (x * (2.43 * x + .59) + .14); I = np.linalg.inv(M).astype(F) * .72 + np.eye(3, dtype=F) * .28; return np.clip(y @ I.T, 0, 1)


def grade(x, ev=0., evening=False):
    """にじむ光 → 階調 → 色の仕上げ。戻り値は 0〜1 の sRGB"""
    h, w = x.shape[:2]; s = h / 1920; x = x * 2 ** ev; q = np.minimum(np.maximum(x - .9, 0), 6); d = q[::4, ::4]; b = sum(gaussian_filter(d, (r * s / 4, r * s / 4, 0)) * g for r, g in ((14, .10), (48, .07), (150, .05))); b = np.stack([zoom(b[..., c], (h / b.shape[0], w / b.shape[1]), order=1) for c in range(3)], -1); x = x + b
    y = tone(x) ** (1 / 2.2); l = y.mean(-1, keepdims=True); y = l + (y - l) * 1.10; sh = (1 - l) ** 2; y = y + sh * np.array([-.012, .004, .012], F) + l ** 2 * np.array([.012, .002, -.014], F); yy, xx = np.mgrid[0:h, 0:w].astype(F); v = 1 - .20 * np.clip(((xx / w - .5) ** 2 * 1.3 + (yy / h - .5) ** 2) * 2 - .16, 0, 1); return np.clip(y * v[..., None], 0, 1).astype(F)


if __name__ == "__main__":
    import sys
    from PIL import Image
    ims = []
    for p in sys.argv[2:]: x, _, r = load(p); g = grade(x); W_ = np.zeros((r[3], r[2], 3), F); W_[r[1]:r[1] + g.shape[0], r[0]:r[0] + g.shape[1]] = g; ims.append((W_ * 255).astype("u1"))
    Image.fromarray(np.concatenate(ims, 1)).save(sys.argv[1], quality=92)
