"""From raw light to the finished picture.  finish.py <frames dir> <out dir> [--from s --to s | --at 1.2,3] [--workers 4]
Steadies each frame against its neighbours, grades it, joins the real photo to the stone mountain, and sets the words."""
import sys, os, json, math, time
os.environ.setdefault('OMP_NUM_THREADS', '1'); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
from grade import read, grade
from steady import steady
cv2.setNumThreads(1); HERE = os.path.dirname(os.path.abspath(__file__)); TL = json.load(open(HERE + '/timeline.json')); FPS = TL['fps']; SHOTS = TL['shots']; STONE = TL['stone']; W, H = 1080, 1920; MIN = json.load(open(HERE + '/../fuji/data/minerals.json'))['minerals']
cl = lambda x: min(1., max(0., x)); ss = lambda a, b, x: (lambda u: u * u * (3 - 2 * u))(cl((x - a) / (b - a))); shot = lambda t: next(s for s in SHOTS if s['from'] <= t + 1e-6 < s['to']); BY = {s['name']: s for s in SHOTS}
FONT = {'title': 'cinzel-500.ttf', 'bold': 'cinzel-700.ttf', 'text': 'text.otf'}; _f, _w = {}, {}
def font(k, s): return _f.setdefault((k, s), ImageFont.truetype(f'{HERE}/fonts/{FONT[k]}', s))
def word(s, k, size, gap):                                                                         # a set line of type as a mask, drawn letter by letter so it can be spaced
    key = (s, k, size, gap)
    if key not in _w:
        f = font(k, size * 2); x = 0; xs = []
        for i, c in enumerate(s): xs.append(x); x += f.getlength(s[i:i + 2]) - (f.getlength(s[i + 1]) if i + 1 < len(s) else 0) + gap * 2
        w = int(x - gap * 2) + 8; asc, desc = f.getmetrics(); im = Image.new('L', (w, asc + desc), 0); d = ImageDraw.Draw(im); [d.text((4 + a, 0), c, 255, font=f) for a, c in zip(xs, s)]; _w[key] = np.asarray(im.resize((w // 2, (asc + desc) // 2), Image.LANCZOS)).astype(np.float32) / 255, asc / 2
    return _w[key]
def put(img, s, x, y, k='text', size=40, gap=0, a=1., col=(1., .97, .93), at='c', shade=.55, zoom=1., most=None):   # y is the baseline
    if a <= .003: return
    m, asc = word(s, k, size, gap)
    if most and m.shape[1] > most: zoom *= most / m.shape[1]
    h, w = m.shape; w2, h2 = w * zoom, h * zoom; x0 = x - w2 * {'c': .5, 'l': 0, 'r': 1}[at]; y0 = y - asc * zoom; p = 40; X0, Y0 = math.floor(x0) - p, math.floor(y0) - p; w3, h3 = math.ceil(w2) + 2 * p + 1, math.ceil(h2) + 2 * p + 1
    q = cv2.warpAffine(m, np.float32([[zoom, 0, x0 - X0], [0, zoom, y0 - Y0]]), (w3, h3), flags=cv2.INTER_LINEAR if zoom != 1 else cv2.INTER_CUBIC).clip(0, 1); g = np.clip(cv2.GaussianBlur(q, (0, 0), 11) * 1.9, 0, 1) * shade + np.clip(cv2.GaussianBlur(q, (0, 0), 3) * 1.2, 0, 1) * shade * .5
    u0, v0, u1, v1 = max(0, X0), max(0, Y0), min(W, X0 + w3), min(H, Y0 + h3); S = np.s_[v0 - Y0:v1 - Y0, u0 - X0:u1 - X0]; t = img[v0:v1, u0:u1]; t *= (1 - np.clip(g[S], 0, .85) * a)[..., None]; t += (np.float32(col) - t) * (q[S] * a)[..., None]
def rise(t, a, b, lead=.5, tail=.35): return ss(a, a + lead, t) * (1 - ss(b - tail, b, t))
# ---------------------------------------------------------------- the photo, and the cut from photo to stone
_p = {}
def photo(t):
    if not _p: a = np.asarray(Image.open(HERE + '/../fuji/data/plate.jpg').convert('RGB')).astype(np.float32) / 255; b = np.asarray(Image.open(HERE + '/../fuji/data/trees.png')).astype(np.float32) / 255; a = a * (1 - b[..., 3:]) + b[..., :3] * b[..., 3:]; L = (a @ np.float32([.3, .59, .11]))[..., None]; a = (L + (a - L) * .86) * np.float32([1.01, 1., .97]); v, u = np.mgrid[-1:1:H * 1j, -1:1:W * 1j]; _p['a'] = a * (1 - .22 * np.clip(u * u * .55 + v * v * .6, 0, 1) ** 1.5)[..., None].astype(np.float32)
    z = 1 + .06 * ss(0, 3.4, t); return cv2.warpAffine(_p['a'], np.float32([[z, 0, W / 2 * (1 - z)], [0, z, H / 2 * (1 - z)]]), (W, H), flags=cv2.INTER_CUBIC).clip(0, 1)
def reveal(stone, t):
    img = photo(t); half = 0 if t < STONE else 640 * ((lambda u: u ** 2.4 / (u ** 2.4 + (1 - u) ** 1.9))(cl((t - STONE) / 1.15))); x = np.abs(np.arange(W) + .5 - W / 2); y = (np.arange(H) + .5)[:, None]
    if stone is not None and half > 0: k = np.clip(half - x + .5, 0, 1)[None, :, None]; img = img * (1 - k) + stone * k
    grow = ss(.22, STONE, t); span = 90 + 1000 * grow; tall = np.clip((span - np.abs(y - 760)) / 260, 0, 1) ** 1.3; d = np.abs(x - half)[None, :]; on = ss(.18, .32, t) * (1 - ss(STONE + .75, STONE + 1.15, t)); flash = math.exp(-abs(t - STONE) * 9); core = np.exp(-(d / (1.3 + 1.2 * flash)) ** 2) * 1.5; halo = np.exp(-d / 9) * .38 + np.exp(-d / 60) * (.10 + .30 * flash); e = tall * (core + halo) * on
    if on > 0: img = 1 - (1 - img) * (1 - np.clip(e[..., None] * np.float32([1., .80, .56]), 0, 1))
    return img.astype(np.float32)
# ---------------------------------------------------------------- words
GOLD = (1., .83, .52)
def words(img, name, t, tag):
    if name == 'Reveal':
        a = 1 - ss(2.55, 2.95, t); z = 1 + .02 * t; put(img, 'WHAT IS', 540, 372, 'title', 60, 10, a, zoom=z); put(img, 'MT. FUJI', 540, 520, 'bold', 156, 6, a, zoom=z); put(img, 'MADE OF?', 540, 612, 'title', 60, 10, a, zoom=z)
    if name == 'Cut':
        for i, q in enumerate(tag.get('p', [])):
            a = rise(t, 10.15 + .22 * i, BY['Cut']['to'] + .4, .45); x, y = q[0] * W, (1 - q[1]) * H; s = MIN[i]['name'].upper()
            if a <= 0: continue
            if i < 2: put(img, s, 470, y + 14 + 22 * (i == 1), 'title', 50, 4, a, shade=.9)
            else: x0 = x + 12; ln = int(44 * ss(0, 1, a)); img[int(y) - 1:int(y) + 1, int(x0):int(x0) + ln] = img[int(y) - 1:int(y) + 1, int(x0):int(x0) + ln] * (1 - a * .8) + np.float32(GOLD) * a * .8; put(img, s, x0 + 58, y + 15, 'title', 42, 2, a, at='l', most=980 - x0 - 58)
        put(img, 'Each layer is sized by its share. In real lava they are mixed.', 540, 1610, 'text', 30, .4, rise(t, 10.6, BY['Cut']['to'] + .4) * .92)
    if name == 'Gems':
        s = BY['Gems']; n = 5; u = (t - s['from']) / (s['to'] - s['from']) * n; i = min(4, int(u)); v = u - i; a = ss(.04, .26, v) * (1 - ss(.90, 1., v) * (i < 4)); put(img, MIN[i]['name'].upper(), 540, 1470, 'bold', 96, 5, a, zoom=1 + .03 * v, shade=.95, most=840)
    if name == 'Bars':
        P, n = tag['p'], tag['n']; b = TL['bars']; end = BY['Bars']['to'] + .4; a = rise(t, b + .1, end, .6); put(img, "MT. FUJI'S LAVA", 980, 372, 'title', 58, 2, a, at='r', most=560); put(img, 'Minerals, by weight', 980, 430, 'text', 36, .3, a, at='r')
        for i in range(5):
            x, y = P[i][0] * W, (1 - P[i][1]) * H; k = n[i]; on = ss(0, .05, k) if k < 1 else 1.; num = f"{MIN[i]['share'] * k:.1f}"; size = 68 if i < 2 else 62; w = word(num, 'bold', size, 0)[0].shape[1]; put(img, num, x - 16, y - 26, 'bold', size, 0, on, GOLD, shade=.8); put(img, '%', x - 16 + w / 2 + 2, y - 26, 'text', 38, 0, on, GOLD, at='l', shade=.8); put(img, MIN[i]['name'], x, (1 - P[5][1]) * H + 62, 'text', 32, 0, ss(0, .3, k), most=166, shade=.8)
        put(img, 'Lava of the AD 864 eruption. Fourny et al. 2016', 540, 1610, 'text', 30, .4, rise(t, b + 1.6, end) * .92)
    if name == 'Dawn':
        s = TL['sun']; z = 1 + .012 * (t - s); put(img, 'HAPPY NEW YEAR', 540, 380, 'title', 88, 6, ss(s + .7, s + 1.6, t), zoom=z, shade=.35, most=860); put(img, '2027', 540, 590, 'bold', 214, 12, ss(s + 1.05, s + 2.0, t), GOLD, zoom=z, shade=.35)
# ---------------------------------------------------------------- frames
_r = {}
def frame(src, f, reach=2):
    t = f / FPS; s = shot(t); cuts = sorted({round(x * FPS) for q in SHOTS for x in (q['from'], q['to'])} | {round(x * FPS) for x in [STONE, TL['break'], TL['wide']] + [BY['Gems']['from'] + (BY['Gems']['to'] - BY['Gems']['from']) * i / 5 for i in range(1, 5)]}); first, last = max(c for c in cuts if c <= f) if f >= cuts[1] else 0, min(c for c in cuts if c > f) - 1; stone = None; tag = {}
    if os.path.exists(f'{src}/{f:05d}.exr'):
        for j in [j for j in _r if abs(j - f) > reach + 1]: del _r[j]
        for j in range(max(first, f - reach), min(last, f + reach) + 1):
            if j not in _r and os.path.exists(f'{src}/{j:05d}.exr'): _r[j] = read(f'{src}/{j:05d}.exr')[..., :3]
        a = steady({j: _r[j] for j in _r if first <= j <= last}, f); B_ = TL['break']; stone = grade(a, seed=f, warm=.0).astype(np.float32) / 255; p = f'{src}/{f:05d}.json'; tag = json.load(open(p)) if os.path.exists(p) else {}
    elif t >= STONE: raise RuntimeError(f'missing frame {f}')
    img = reveal(stone, t) if s['name'] == 'Reveal' else stone; img = np.ascontiguousarray(img, np.float32)
    if s['name'] == 'Dawn': img *= 1 - .75 * (1 - ss(s['from'], s['from'] + .7, t))
    words(img, s['name'], t, tag); end = SHOTS[-1]['to']; img *= 1 - ss(end - .30, end - .02, t) * .0; return Image.fromarray((img.clip(0, 1) * 255 + np.random.default_rng(f).random((H, W, 1))).clip(0, 255).astype(np.uint8))
def work(a): src, out, fs = a; [frame(src, f).save(f'{out}/{f:05d}.jpg', quality=96, subsampling=0) for f in fs if not os.path.exists(f'{out}/{f:05d}.jpg')]; return len(fs)
if __name__ == '__main__':
    src, out = sys.argv[1:3]; a = dict(zip(sys.argv[3::2], sys.argv[4::2])); os.makedirs(out, exist_ok=True); N = round(SHOTS[-1]['to'] * FPS); fs = [round(float(x) * FPS) for x in a['--at'].split(',')] if '--at' in a else list(range(round(float(a.get('--from', 0)) * FPS), min(N, round(float(a.get('--to', 999)) * FPS))))
    from multiprocessing import get_context; n = int(a.get('--workers', 4)); size = max(1, min(24, -(-len(fs) // n))); jobs = [(src, out, fs[i:i + size]) for i in range(0, len(fs), size)]; t0 = time.time()
    with get_context('spawn').Pool(n) as p: print(sum(p.imap_unordered(work, jobs)), 'frames', round(time.time() - t0, 1), 's')
