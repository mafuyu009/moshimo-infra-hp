"""Light to picture: bloom, filmic curve, colour, vignette and grain.  grade.py in.exr out.png [width]"""
import sys, os
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, zoom
def read(p):
    import bpy; im = bpy.data.images.load(p, check_existing=False); im.colorspace_settings.name = 'Non-Color'; w, h = im.size; a = np.empty(w * h * im.channels, np.float32); im.pixels.foreach_get(a); c = im.channels; bpy.data.images.remove(im); return a.reshape(h, w, c)[::-1, :, :3].copy()
def film(x): x = np.maximum(x, 0); return np.clip((x * (2.51 * x + .03)) / (x * (2.43 * x + .59) + .14), 0, 1)
def grade(a, seed=0, exposure=1., size=(1080, 1920), bloom=.07, grain=.011, warm=0.):
    h, w = a.shape[:2]; s = w / 1080; b = np.minimum(a, 40); hot = np.maximum(b - 1., 0); small = lambda x, r: np.dstack([gaussian_filter(x[..., c], r * s) for c in range(3)]); g = small(hot, 9) * .5 + small(hot, 34) * .32 + small(hot, 110) * .18; a = a * (1 - bloom * .4) + g * bloom * 6
    im = Image.fromarray; W, H = size; a = film(a * exposure * .80) ** (1 / 2.2); a = np.dstack([np.asarray(im(a[..., c].astype(np.float32)).resize((W, H), Image.LANCZOS)) for c in range(3)]); a = a + (a - np.dstack([gaussian_filter(a[..., c], 1.3) for c in range(3)])) * .5 if w < W else a
    L = (a @ [.3, .59, .11])[..., None]; a = L + (a - L) * .94; a = a + (1 - L) ** 3 * np.array([-.006, .004, .012]) + L ** 2 * np.array([.012, .002, -.016]) * (1 + warm); v, u = np.mgrid[-1:1:H * 1j, -1:1:W * 1j]; a *= (1 - .20 * np.clip(u * u * .55 + v * v * .75, 0, 1.4) ** 1.5)[..., None]
    n = np.random.default_rng(seed).normal(0, 1, (H, W)); n = gaussian_filter(n, .6) * 1.9; return (np.clip(a + (n * grain * (1.15 - L[..., 0]))[..., None], 0, 1) * 255 + .5).astype(np.uint8)
if __name__ == '__main__': a = read(os.path.abspath(sys.argv[1])); W = int(sys.argv[3]) if len(sys.argv) > 3 else 1080; Image.fromarray(grade(a, size=(W, W * 16 // 9))).save(sys.argv[2])
