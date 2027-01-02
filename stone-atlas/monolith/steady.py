"""Takes the shimmer out of a noisy render: each frame is averaged with its neighbours, carried along the motion, wherever they agree."""
import numpy as np, cv2
curve = lambda a: np.log1p(np.maximum(a, 0) * 12) / np.log1p(12 * 8)
def grey(a): return (np.clip(curve(a) @ [.3, .55, .15], 0, 1) * 255 * 1.6).clip(0, 255).astype(np.uint8)
_d = None
def steady(frames, k, reach=2, tol=.045):                                                            # frames: {index: linear picture}, same shot only
    global _d; _d = _d or cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); a = frames[k]; h, w = a.shape[:2]; c = curve(a).astype(np.float32); g = grey(a); tot = a.astype(np.float32).copy(); W = np.ones((h, w, 1), np.float32); y, x = np.mgrid[:h, :w].astype(np.float32); soft = cv2.blur(c, (5, 5))
    for j in range(-reach, reach + 1):
        if j == 0 or k + j not in frames: continue
        b = frames[k + j]; f = _d.calc(g, grey(b), None); o = cv2.remap(b.astype(np.float32), x + f[..., 0], y + f[..., 1], cv2.INTER_CUBIC, borderMode=cv2.BORDER_CONSTANT, borderValue=(-9, -9, -9)); gone = o[..., :1] < -1; o = np.maximum(o, 0); co = curve(o).astype(np.float32); d = np.abs(cv2.blur(co, (5, 5)) - soft).max(2, keepdims=True) + .25 * np.abs(co - c).max(2, keepdims=True); m = np.exp(-(d / tol) ** 2) * (~gone) * (.9 if abs(j) == 1 else .6); tot += o * m; W += m
    return tot / W
