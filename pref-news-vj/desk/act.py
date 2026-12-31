#!/usr/bin/env python3
"""机の上の模型劇: 場面の表・ポーズ・文字。stage.py の絵に、手描き線の顔と腕と文字を載せて書き出す。
  python act.py bake PLATES           … Blender の絵を現像して PLATES/dev に置く（描き直したものだけ）
  python act.py sheet PLATES 出力.jpg 秒 秒 …
  python act.py cover PLATES 出力.jpg   … カバー画像
  python act.py render PLATES 出力.mp4 [--audio 音.wav] [--from 秒 --to 秒]
"""
import json, math, os, subprocess, sys
import numpy as np
import skia
from scipy.ndimage import gaussian_filter, zoom
from pen import *
import dev

F = np.float32; DUR = 45.0
T0 = dict(stack=10.10, build=15.35, pour=16.70, gone=20.95, flip=36.95)
LINES = json.load(open(os.path.join(HERE, "..", "dialogue_nakano.json"), encoding="utf-8"))["lines"]
KANA = {"01F": "こわすためにしめて、さんねんはん。", "02M": "なぜ、まだある？", "03F": "なかのさんぷらざ。はやししょうじのせっけいね。", "04M": "たかさは、やくきゅうじゅうにめーとる。", "05M": "さんとうぶんを、ひとつにした。", "06F": "ぞろめね。でも、ふるい。", "07M": "まだ、ごじゅうさんねんだ。", "08F": "くは、ちょうこうそうへのたてかえをえらんだの。", "09M": "それがはくしだ。こうじひが、あがりすぎて。", "10F": "くのしゅちょうは、たてかえていったいせいび。", "11F": "かいしゅうはは、なおしてつかえとしゅちょう。", "12M": "ずめんなら、のこってるぞ。", "13F": "かいしゅうのきろくが、ないそうよ。", "14M": "たてかえも、しさんはあかじだぞ。", "15F": "そう。だから、まだきまらない。", "16M": "いつまで。", "17F": "にせんにじゅうななねんどちゅう。かいたいは、まださき。", "18M": "なおすか、", "19F": "たてかえるか。", "20M": "あなたのまちなら、どうする。"}
TALK = []                                                            # (役, 始まり, 終わり, 口の形の列)
for l in LINES: m = morae(KANA[l["id"]]); d = min(l["limit"] - l["start"] - .08, len(m) * .125); TALK.append((l["id"][-1], l["start"], l["start"] + d, m))
NOCAP = {"01F", "02M", "18M", "19F", "20M"}                           # 大きな文字と同じ言葉は、字幕を出さない
CAPS = []
for l in LINES:
    if l["id"] in NOCAP: continue
    s = l["say"].rstrip("。"); a = l["start"]; e = l["limit"]
    if l["id"] in ("09M", "17F"): i = s.index("。"); CAPS += [(l["id"][-1], s[:i], a, a + (e - a) * (.40 if l["id"] == "09M" else .52)), (l["id"][-1], s[i + 1:], a + (e - a) * (.40 if l["id"] == "09M" else .52), e + .1)]
    else: CAPS.append((l["id"][-1], s, a, e + .05))


def lips(who, t):
    """いま話していれば、口の形"""
    for w, a, b, m in TALK:
        if w == who and a <= t < b: return m[min(len(m) - 1, int((t - a) / (b - a) * len(m)))]
    return None


# ---------------------------------------------------------------- 現像した絵
class Plates:
    def __init__(s, root): s.root = root; s.c = {}; s.shots = {}
    def shot(s, k): return s.shots.setdefault(k, None) or s.shots.__setitem__(k, Shot(f"{s.root}/{k}.json")) or s.shots[k]
    def img(s, k, i=0):
        q = (k, i)
        if q not in s.c:
            if len(s.c) > 14: s.c.pop(next(iter(s.c)))
            p = f"{s.root}/dev/{k}/{i:05d}"
            if not os.path.exists(p + ".png"): n = min((int(f[:5]) for f in os.listdir(f"{s.root}/dev/{k}") if len(f) == 9), key=lambda n: abs(n - i)); p = f"{s.root}/dev/{k}/{n:05d}"      # 下描き: まだ描いていないコマは、近いコマで代用
            s.c[q] = (skia.Image.open(p + ".png"), skia.Image.open(p + "_m.png") if os.path.exists(p + "_m.png") else None)
        return s.c[q]


BASE = dict(pour="mug1", stack="solid", build="tow", flip="wait")
def fitz(x, h, w): return np.clip(np.stack([zoom(x[..., c], (h / x.shape[0], w / x.shape[1]), order=2) for c in range(x.shape[-1])], -1), 0, None)[:h, :w].astype(F)


def bake(root):
    """範囲を絞って描いた絵は、同じカメラの止め絵にはめ込む。境目は24画素でなじませる"""
    base = {}
    for k in sorted(os.listdir(root)):
        if k == "dev" or not os.path.isdir(f"{root}/{k}"): continue
        os.makedirs(f"{root}/dev/{k}", exist_ok=True)
        for f in sorted(os.listdir(f"{root}/{k}")):
            if f[0] == ".": continue
            src, o = f"{root}/{k}/{f}", f"{root}/dev/{k}/{f[:5]}"
            if os.path.exists(o + ".png") and os.path.getmtime(o + ".png") > os.path.getmtime(src): continue
            x, lq, (x0, y0, w, h) = dev.load(src)
            if k in BASE and x.shape[:2] == (h, w):                              # 描いた範囲（黒でない所）だけを切り出す
                q = x.sum(-1) > .004; r_ = np.where(q.mean(1) > .3)[0]; c_ = np.where(q[r_[0]:r_[-1] + 1].mean(0) > .5)[0]      # 圧縮のにじみで外側に出るごく小さい値は数えない
                g = lambda a, n: (int(a[0]) + 3 * (a[0] > 0), int(a[-1]) + 1 - 3 * (a[-1] < n - 1)); (y0, y1), (x0, x1) = g(r_, h), g(c_, w); x, lq = x[y0:y1, x0:x1], lq[y0:y1, x0:x1]
            if k in BASE and x.shape[:2] != (h, w):
                b = BASE[k]; bp = f"{root}/{b}/00000.exr"
                if not os.path.exists(bp): continue
                if b not in base: base = {b: fitz(dev.load(bp)[0], H, W)}
                s = W / w; X0, Y0 = round(x0 * s), round(y0 * s); hh, ww = min(H - Y0, round(x.shape[0] * s)), min(W - X0, round(x.shape[1] * s)); q = fitz(x, hh, ww); m = np.zeros((H, W), F); g = 24; r = lambda n, a, b: np.minimum(np.arange(n) / g if a else np.ones(n), (n - 1 - np.arange(n)) / g if b else np.ones(n)).clip(0, 1); m[Y0:Y0 + hh, X0:X0 + ww] = r(hh, Y0 > 0, Y0 + hh < H)[:, None] * r(ww, X0 > 0, X0 + ww < W)[None]; full = np.zeros((H, W, 3), F); full[Y0:Y0 + hh, X0:X0 + ww] = q; m = m[..., None]; x = base[b] * (1 - m) + full * m
            if k in BASE and lq.max() > 0:
                if x.shape[:2] == (h, w): x0 = y0 = 0; X0 = Y0 = 0; hh, ww = H, W
                L = np.zeros((H, W), F); L[Y0:Y0 + hh, X0:X0 + ww] = fitz(lq[..., None], hh, ww)[..., 0]; skia.Image.fromarray((np.dstack([L * 0, L * 0, L * 0, np.clip(L, 0, 1)]) * 255).astype("u1"), skia.kRGBA_8888_ColorType).save(o + "_m.png", skia.kPNG)
            y = dev.grade(x, evening=k == "even"); skia.Image.fromarray(np.dstack([(y * 255 + .5).astype("u1"), np.full(y.shape[:2], 255, "u1")]), skia.kRGBA_8888_ColorType).save(o + ".png", skia.kPNG); print("現像", k, f[:5], flush=True)


# ---------------------------------------------------------------- ポーズ
hip = (1.3, .9, .35, 1.9); down = (.55, 1.0, .45, 2.0); up = (1.1, -.5, 1.7, -2.0); flail = (1.5, .1, 2.7, -1.5); shrug = (1.0, .75, 1.9, -.35, 1.3); point = (1.1, .1, 2.15, -1.75, -1); chin = (1.1, 1.0, -.5, .1); wave = (1.0, .1, 1.3, -1.7); fold = (.9, .9, -.9, .75)
SUN = dict(
    hook=[(0, dict(lid=1, bl=-.35, br=-.35, m="line", al=.1, ar=.1, L=down, R=down)), (2.02, dict(lid=0, e=1.25, pup=.12, bl=.35, br=.5, m="gasp", L=up, R=up))],
    wide=[(0, dict(e=1.2, pup=.13, bl=.3, br=.4, ex=-.5, ey=-.4, m="gasp", L=up, R=up)), (3.0, dict(e=1.0, pup=.17, lid=.12, ex=-.35, ey=-.3, bl=.1, br=.3, m="wob", L=shrug, R=shrug)), (4.85, dict(ex=.1, ey=-.1, lid=0, m="line", L=down, R=down)), (5.35, dict(e=1.05, ex=0, ey=0, bl=.25, br=.25, m="smile", R=wave)), (5.6, dict(R=(1.0, .1, .75, -1.75))), (5.85, dict(R=wave)), (6.1, dict(R=(1.0, .1, .75, -1.75))), (6.5, dict(R=down))],
    form=[(0, dict(m="smile", L=hip, R=hip, bl=.2, br=.2, ex=.0)), (8.0, dict(ex=.8, ey=.35, m="u", bl=.3, br=.4)), (8.75, dict(ex=0, ey=0, lid=.28, bl=.05, br=.3, m="smirk"))],
    solid=[(0, dict(e=1.2, pup=.13, bl=.4, br=.4, m="o", L=up, R=up)), (11.72, dict(e=1.0, pup=.17, m="smile", bl=.2, br=.2, L=hip, R=hip))],
    tow=[(0, dict(m="line", ex=.5, ey=0, L=down, R=down)), (15.42, dict(ex=.75, ey=.3, bl=.2, br=.3)), (15.62, dict(ex=.8, ey=.75, e=1.12, m="u", bl=.4, br=.5)), (15.95, dict(ex=.75, ey=1.0, e=1.3, pup=.12, m="gasp", L=(1.0, .8, 1.8, .2), R=(1.0, .8, 1.8, .2))), (18.8, dict(ex=.7, ey=.9)), (20.98, dict(ex=.8, ey=.2, m="u", e=1.15)), (21.35, dict(e=1, pup=.17, ex=.6, ey=-.2, bl=.2, br=.3, m="line", L=down, R=down)), (21.75, dict(ex=0, ey=0, lid=.4, bl=-.1, br=0, al=.2, ar=.2, m="flat", L=shrug, R=shrug))],
    split=[(0, dict(ex=0, ey=.3, m="line", L=down, R=down)), (22.62, dict(ex=-.75, ey=.75, bl=.2, br=.2, m="u")), (25.10, dict(ex=.75, ey=.75, bl=.2, br=.2, m="u")), (27.45, dict(ex=0, ey=0, m="wob", bl=.1, br=.1))],
    wait=[(0, dict(ex=.7, ey=-.35, m="line", L=down, R=down)), (36.95, dict(e=1.2, pup=.13, m="u", bl=.35, br=.45)), (37.75, dict(e=1, pup=.17, lid=.35, ex=.2, ey=-.2, m="flat", bl=0, br=0)), (38.45, dict(lid=0.6, m="yawn", bl=.3, br=.3, L=(1.2, 0, .6, -1.2), R=down)), (39.0, dict(lid=1, m="line", bl=-.35, br=-.35, L=down))],
    even=[(0, dict(lid=1, m="line", bl=-.35, br=-.35, L=down, R=down)), (40.0, dict(lid=.35, ex=-.7, ey=-.3, bl=0, br=.1)), (40.88, dict(ex=.7, ey=-.3)), (41.95, dict(lid=0, ex=0, ey=0, bl=.15, br=.15, m="line")), (44.1, dict(m="line", bl=.25, br=.25))])
MUG = dict(
    wide=[(0, dict(ex=.35, ey=.55, bl=.3, br=.45, L=hip, R=point)), (4.85, dict(ex=.45, ey=.3, bl=.1, br=.1, m="smile", R=hip))],
    mug1=[(0, dict(bl=-.25, br=-.25, al=-.32, ar=-.32, lid=.12, ex=.35, m="frown", L=hip, R=hip)), (13.95, dict(R=(1.2, .2, 1.9, -1.4, -1)))],
    pour=[(0, dict(ex=.1, ey=.95, m="line", bl=.2, br=.05, L=hip, R=hip)), (17.15, dict(e=1.1, m="u", bl=.3, br=.3, pup=.15)), (17.75, dict(e=1.22, m="gasp", pup=.13, bl=.45, br=.5, L=(1.2, .6, 1.5, 1.7), R=(1.2, .3, 2.3, .5))), (18.15, dict(e=1.42, pup=.11, m="scream", bl=.7, br=.75, L=(1.3, .1, 2.4, .5), R=(1.3, 0, 2.5, -.3))), (18.42, dict(L=flail, R=(1.5, .1, 2.6, -.9))), (18.68, dict(L=(1.4, .1, 2.6, -.8), R=flail)), (18.95, dict(L=flail, R=(1.5, .1, 2.6, -.9))), (19.22, dict(e=1.1, pup=.15, ey=0, ex=0, lid=.25, bl=.1, br=.1, al=.3, ar=.3, m="wob", L=down, R=down))],
    duo=[(0, dict(ex=.7, L=hip, R=hip, bl=-.1, br=-.1, al=-.2, ar=-.2)), (28.45, dict(L=(1.2, .2, 1.5, -1.7, -1), ex=.75)), (29.85, dict(L=hip, m="frown")), (30.7, dict(bl=.3, br=.3, al=.2, ar=.2, m="wob")), (31.68, dict(bl=-.25, br=-.25, al=-.35, ar=-.35, R=(1.0, .1, 2.0, -.35, -1), e=1.1)), (33.6, dict(e=1, bl=.1, br=.2, al=0, ar=0, R=down, L=down, m="line")), (35.0, dict(ex=.1, ey=-.5, m="wob", al=.25, ar=.25))],
    even=[(0, dict(ex=0, ey=0, L=hip, R=down)), (42.1, dict(e=1.08, bl=.25, br=.35, R=(1.1, .3, 1.9, -.2, 1.2)))])
CALC = dict(
    wide=[(0, dict(lid=.35, ex=-.6, ey=.2, m="line", L=hip, R=hip)), (4.92, dict(ex=-.3, ey=.2, lid=.22, L=(1.0, -.1, 1.5, -1.3), br=.2)), (7.1, dict(ex=0, m="smirk"))],
    calc1=[(0, dict(lid=.25, m="smirk", L=hip, R=hip, ey=.6)), (12.2, dict(ey=0, br=.35, R=wave)), (12.72, dict(lid=.42, bl=-.1, br=.1, ex=-.3, m="flat", R=shrug, L=shrug))],
    duo=[(0, dict(lid=.35, ex=-.7, m="line", L=hip, R=hip)), (29.82, dict(lid=.2, br=.25, R=(1.1, -.1, 1.4, -1.6, -1))), (31.62, dict(R=hip, lid=.35)), (32.6, dict(lid=.05, bl=.3, br=.3, m="u")), (33.56, dict(lid=.35, bl=0, br=.1, m="line", L=shrug, R=shrug)), (34.6, dict(ex=0))],
    even=[(0, dict(lid=.3, ex=0, L=hip, R=hip)), (40.88, dict(ex=-.2, br=.2)), (42.1, dict(ex=0, lid=.2, L=down, R=down))])
WHO = dict(sun=(SUN, None), mug=(MUG, "M"), calc=(CALC, "F"))


def actor(cv, sh, kind, key, t, mask=None):
    keys, who = WHO[kind]; tq = math.floor(t * 15 + 1e-6) / 15; p = pose(keys[key], tq); m = who and lips(who, tq)
    if m: p["m"] = m
    k = {"sun": 0, "mug": 1, "calc": 2}[kind]; bl = (tq + k * .9) % (2.6 + .5 * k)
    if .0 <= bl < .13 and p["lid"] < .5 and p["e"] < 1.15: p["lid"] = 1.
    A = Actor(sh, kind); seed = k * 100 + int(t * 6) % 3
    if mask is None: A.draw(cv, p, seed); return A, p
    q = dict(p); q["L"] = q["R"] = None; cv.saveLayer(None, None); A.draw(cv, q, seed); d = skia.Paint(BlendMode=skia.BlendMode.kDstOut); d.setAlphaf(.60); cv.drawImageRect(mask, skia.Rect.MakeWH(W, H), skia.SamplingOptions(skia.FilterMode.kLinear), d); cv.restore(); r = np.random.default_rng(seed); [A.arm(cv, s, p[a], r) for s, a in ((0, "L"), (1, "R")) if p[a]]; return A, p


# ---------------------------------------------------------------- 場面。戻り値: (絵, コマ, 拡大, 中心) と描く関数
def zzz(cv, x, y, t, t0, s=1.):
    for i in range(3):
        u = ((t - t0) / 1.5 + i / 3) % 1; a = min(1, u * 5, (1 - u) * 4); cv.save(); cv.translate(x + 60 * s * u + 12 * math.sin(u * 7), y - 190 * s * u); cv.rotate(12 - 20 * u); cv.drawString("z" if i % 2 else "Z", 0, 0, font("mk", (44 + 46 * u) * s), ink(WHITE, 0, True, a)); cv.restore()


def web(cv, A, a=1.):
    """建物の角に張ったクモの巣"""
    c = A.s.loc("sun", (26.0, -24.6, 93)); u = A.u; th = np.radians([178, 150, 122, 96]); E = [c + 3.0 * u * np.array([math.cos(k), -math.sin(k) * -1]) * f for k, f in zip(th, (1.0, .86, .80, .92))]
    for e in E: cv.drawPath(path([c, e]), ink(INK, 2.2, a=.55 * a))
    for f in (.3, .52, .74, .94): cv.drawPath(path(smooth([c + (e - c) * f * (1 if i % 1 == 0 else 1) for i, e in enumerate(E)])), ink(INK, 2.0, a=.5 * a))


def puff(cv, x, y, t, t0, r=200, col=WHITE, n=11, d=.28):
    """ぽん、と出る放射の線"""
    u = (t - t0) / d
    if 0 <= u < 1:
        for i in range(n): a = 2 * math.pi * i / n + .2; r0, r1 = r * (.75 + .5 * u), r * (1.0 + .55 * ss(u * 1.6)); v = np.array([math.cos(a), math.sin(a)]); cv.drawPath(path([(x, y) + v * r0, (x, y) + v * max(r0, r1 * (1 - .15 * (i % 2)))]), ink(col, 9 * (1 - u) + 2))


def tag(cv, s, x, y, t, t0, rot=0., size=46, col=0xFFFBF6E9, tc=INK, out=None):
    """紙の札"""
    if t < t0 or (out and t >= out): return
    u = min(1, (t - t0) / .15); z = .6 + .4 * back(u); w = width(s, "rd", size); cv.save(); cv.translate(x, y); cv.rotate(rot); cv.scale(z, z); r = skia.Rect.MakeLTRB(-w / 2 - 20, -size * .78, w / 2 + 20, size * .78); q = ink(0xFF000000, 0, True, .4); q.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 7)); cv.save(); cv.translate(2, 7); cv.drawRect(r, q); cv.restore(); cv.drawRect(r, ink(col, 0, True)); cv.drawString(s, -w / 2, size * .35, font("rd", size), ink(tc, 0, True)); cv.restore()


def s_hook(P, t):
    def world(cv, sh):
        A, p = actor(cv, sh, "sun", "hook", t); web(cv, A)
        if t < 2.02:
            x, y = A.surf([1.5, 2.7]); zzz(cv, x + 60, y, t, -1, 1.1); b = A.surf([.55, -1.35]); r = A.u * (.35 + .42 * (.5 - .5 * math.cos(2 * math.pi * (math.floor(t * 15) / 15) / 1.35))); q = ink(0xFFBFE9F2, 0, True, .72); cv.drawCircle(b[0] + r * .8, b[1] + r * .4, r, q); cv.drawCircle(b[0] + r * .8, b[1] + r * .4, r, ink(INK, 4)); cv.drawCircle(b[0] + r * .5, b[1] + r * .05, r * .2, ink(PAPER, 0, True))
        else: b = A.surf([.9, -1.4]); puff(cv, b[0], b[1], t, 2.02, A.u * .55, 0xFFBFE9F2, 7, .14); c = A.surf([0, 0]); puff(cv, c[0], c[1], t, 2.06, A.u * 3.7, WHITE, 13, .3)
    def screen(cv): write(cv, "壊すために閉めて", 100, 372, 108, t, -.5); write(cv, "3年半。", 92, 636, 250, t, .52, YEL, dt=.09); stroke(cv, [(110, 682), (420, 670), (700, 688)], t, 1.0, .25, YEL, 11)
    z = 1.0 + .05 * t / 2.35 + (.10 * back((t - 2.02) / .2) if t > 2.02 else 0); return "hook", 0, z, (600, 900), world, screen


def s_wide(P, t):
    def world(cv, sh):
        actor(cv, sh, "sun", "wide", t); actor(cv, sh, "calc", "wide", t); lcd(cv, sh, "0" if t < 5.6 else "1973.06.01"[:max(1, int((t - 5.6) * 15))]); actor(cv, sh, "mug", "wide", t)
    def screen(cv):
        if t < 4.88: write(cv, "なぜ、", 110, 392, 132, t, 2.38); write(cv, "まだある？", 190, 566, 166, t, 2.75, YEL, dt=.05)
        else:
            write(cv, "中野サンプラザ", 98, 404, 124, t, 4.92, dt=.04); stroke(cv, [(104, 436), (520, 428), (960, 440)], t, 5.25, .3, ORG, 10)
            for i, (a, b) in enumerate((("設計", "林昌二（日建設計）"), ("開業", "1973年6月1日"), ("客席", "2,222席"))): y = 508 + i * 64; write(cv, a, 104, y, 44, t, 5.45 + i * .3, YEL); write(cv, b, 222, y, 48, t, 5.52 + i * .3, dt=.02)
    if t < 4.88: z, c = 1.09 + .02 * (t - 2.35), (500, 965)
    else: z, c = 1.0 + .03 * (t - 4.88) / 2.6, (540, 1000)
    return "wide", 0, z, c, world, screen


def s_form(P, t):
    def world(cv, sh):
        actor(cv, sh, "sun", "form", t); a, b = sh.loc("sun", (62, -24.4, 0)), sh.loc("sun", (62, -24.4, 93.7)); c = sh.loc("sun", (28, -24.4, 93.7)); x = 905; arrow(cv, [(x, a[1]), (x - 6, (a[1] + b[1]) / 2), (x, b[1] + 4)], t, 7.95, .45, YEL, 9, hd=34); stroke(cv, [(c[0] + 6, c[1]), (x + 34, b[1] - 2)], t, 8.35, .2, YEL, 6); stroke(cv, [(x - 40, a[1] + 4), (x + 34, a[1] + 2)], t, 7.88, .12, YEL, 6)
    def screen(cv): write(cv, "高さ", 104, 340, 74, t, 7.6); write(cv, "約", 104, 610, 110, t, 8.3, YEL); write(cv, "92m", 226, 610, 268, t, 8.38, YEL, dt=.07)
    return "form", 0, 1.0 + .04 * (t - 7.5) / 2.6, (500, 1150), world, screen


def s_stack(P, t):
    i = int((t - T0["stack"]) * 15 + 1e-6); done = t >= 11.72
    def world(cv, sh):
        if done: A, p = actor(cv, sh, "sun", "solid", t); c = A.surf([0, 0]); puff(cv, c[0], c[1], t, 11.72, A.u * 4.2, WHITE, 15, .3)
        else:
            for s, q, a, e, r in (("ホール", (460, 1086), 0, .5, -3), ("事務・スポーツ", (330, 1420), 0, .62, -4), ("ホテル", (830, 1408), 0, 1.05, 4)): tag(cv, s, *q, t, 10.10 + .07 * r % .1, r, 44, out=10.1 + e)
            for k, (z0, z1) in enumerate(((0, 22.4), (22.4, 57.4), (57.4, 93.7))):
                w = t - T0["stack"] - (k * 7 + 6) / 15
                if k and 0 <= w < .2: c = sh.loc("sun", (0, -24.4, z0)); [stroke(cv, [(c[0] + g * 250, c[1]), (c[0] + g * 350, c[1] - 30)], t, 0, .1, WHITE, 8) for g in (-1, 1)]
    def screen(cv): write(cv, "もとは、別々に建てる想定", 104, 318, 58, t, 10.12, dt=.012); write(cv, "3棟を、", 100, 478, 138, t, 10.45, dt=.05); write(cv, "1つに。", 560, 478, 138, t, 11.35, YEL, dt=.05)
    return ("solid", 0) + ((1.05, (540, 1000), world, screen) if done else (1.0 + .02 * (t - 10.1), (540, 1000), world, screen)) if done else ("stack", min(26, max(0, i)), 1.0 + .02 * (t - 10.1), (540, 1000), world, screen)


def s_calc(P, t):
    def world(cv, sh): lcd(cv, sh, "2222"[:max(0, int((t - 12.02) / .075) + 1)]); actor(cv, sh, "calc", "calc1", t)
    def screen(cv): write(cv, "大ホールの客席", 104, 308, 66, t, 12.0, dt=.015); write(cv, "2,222席", 96, 498, 200, t, 12.12, YEL, dt=.05, mx=820)
    return "calc1", 0, 1.0 + .05 * back((t - 12.72) / .2) * (t > 12.72) + .012 * (t - 12), (540, 1000), world, screen


def steam(cv, x, y, t, a=.35):
    for i in range(3): u = ((t * .55 + i / 3) % 1); q = [(x + (i - 1) * 85 + 22 * math.sin(k * 1.1 + t * 3 + i) * k / 4, y - 40 - 240 * u - k * 34) for k in range(6)]; p = ink(0xFFFFFFFF, 26, False, a * math.sin(math.pi * u)); p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 14)); cv.drawPath(path(smooth(q)), p)


def s_mug(P, t):
    def world(cv, sh): A, p = actor(cv, sh, "mug", "mug1", t); c = A.surf([0, 2.9]); steam(cv, c[0], c[1], t, .5)
    def screen(cv):
        write(cv, "1973.06", 104, 330, 84, t, 13.68, YEL, dt=.02); write(cv, "開業", 470, 330, 66, t, 13.8); stroke(cv, [(120, 372), (122, 420), (118, 470)], t, 14.1, .15, WHITE, 6); write(cv, "2014.08", 104, 560, 84, t, 14.2, YEL, dt=.02); write(cv, "日本建築家協会が保存を要望", 104, 640, 56, t, 14.32, dt=.015)
    return "mug1", 0, 1.0 + .05 * back((t - 13.95) / .2) * (t > 13.95), (540, 1100), world, screen


def s_tow(P, t):
    i = int((t - T0["build"]) * 15 + 1e-6); on = i >= 0
    def world(cv, sh):
        A, p = actor(cv, sh, "sun", "tow", t)
        if t > 16.38: c = sh.loc("sun", (4, -25, 17)); tag(cv, "閉館", c[0], c[1], t, 16.38, -6, 44, 0xFFD93A1E, PAPER)
    def screen(cv):
        write(cv, "2021.05", 100, 330, 84, t, 15.18, YEL, dt=.02); write(cv, "区と事業者が", 100, 404, 52, t, 15.3, dt=.02); write(cv, "建て替えの協定", 100, 468, 52, t, 15.42, dt=.02)
        write(cv, "61階・262mの計画", 100, 610, 48, t, 16.0, 0xFFA6EAF2, dt=.015); write(cv, "のちの案。形は模式", 100, 658, 32, t, 16.1, 0xFFA6EAF2, dt=.01); write(cv, "2023.07", 100, 800, 84, t, 16.3, YEL, dt=.02); write(cv, "建て替えのため閉館", 100, 868, 50, t, 16.38, dt=.015)
    u = ss((t - 15.35) / 1.0); return ("build", min(17, i)) + (1.55 - .55 * u, (300 + 240 * u, 1560 - 500 * u), world, screen) if on else ("tow", 0, 1.55, (300, 1560), world, screen)


COST = [(16.72, "1,810", "億円", "当初"), (17.08, "2,250", "億円", "2022.12"), (17.43, "2,500", "億円", "2023.11"), (17.78, "2,639", "億円", "2024.01"), (18.15, "3,500", "億円余り", "2024.09")]
def s_pour(P, t):
    i = int((t - T0["pour"]) * 30 + 1e-6); i = min(95, max(0, i)); m = P.img("pour", i)[1]
    def world(cv, sh): actor(cv, sh, "mug", "pour", t, m)
    def screen(cv):
        if t < 19.42:
            a, n, u, d = [c for c in COST if t >= c[0] or c is COST[0]][-1]; big = d == "2024.09"; write(cv, "総事業費", 100, 322, 62, t, 16.7, dt=.01); write(cv, d, 380, 322, 50, t, a - .2, WHITE, dt=0); k = 1 + .16 * max(0, 1 - (t - a) / .12); z = (196 if big else 158) * k; write(cv, n, 96, 508, z, t, a - .5, ORG if big else YEL, dt=0); write(cv, u, 104, 604, 78, t, a - .5, ORG if big else YEL, dt=0)
        else: write(cv, "計画は、", 100, 400, 116, t, 19.42, dt=.03); write(cv, "白紙。", 94, 640, 232, t, 19.55, dt=.09); write(cv, "2025.06", 104, 730, 58, t, 19.8, YEL, dt=.02)
    j = 0
    if 18.15 < t < 19.45: j = 5
    r = np.random.default_rng(int(t * 30)); c = (540 + r.uniform(-j, j), 1100 + r.uniform(-j, j)); z = 1.0 + .10 * ss((t - 16.7) / 1.5) + (.05 if t > 18.15 else 0) - (.08 * ss((t - 19.42) / .4) if t > 19.42 else 0); return "pour", i, z, c, world, screen


def s_gone(P, t):
    i = 17 - int((t - T0["gone"]) * 30 * 1.0 + 1e-6)
    def world(cv, sh): actor(cv, sh, "sun", "tow", t); c = sh.loc("sun", (4, -25, 17)); tag(cv, "閉館", c[0], c[1], t, 0, -6, 44, 0xFFD93A1E, PAPER)
    def screen(cv): write(cv, "2026.12", 100, 372, 96, t, 21.45, YEL, dt=.02); write(cv, "計画の改定を", 100, 456, 62, t, 21.55, dt=.02); write(cv, "最大1年、延期", 100, 536, 62, t, 21.68, dt=.02)
    u = ss((t - 21.35) / 1.1); z, c = 1.0 + .35 * u, (540 - 200 * u, 1060 + 420 * u); return ("build", i, z, c, world, screen) if i >= 0 else ("tow", 0, z, c, world, screen)


def s_split(P, t):
    def world(cv, sh):
        for sg, nm, col, rows, t0 in ((-1, "中野区", 0xFF1F5E8C, ("再利用は想定しない。", "駅前を一体で整備し、", "建て替える。"), 22.66), (1, "改修を求める側", 0xFFB4481E, ("竣工図があれば、", "改修は可能だ。", "解体は妥当でない。"), 25.13)):
            q = [(sg * .80 + x, .985, 2.86 + z) for x, z in ((-.71, .75), (.71, .75), (.71, -.75), (-.71, -.75))]; cv.save(); plane(cv, [(0, 0), (568, 0), (568, 600), (0, 600)], sh.px(q)); write(cv, nm, 40, 108, 66, t, t0, col, dt=.02, shade=False, mx=490); stroke(cv, [(40, 140), (280, 134), (528, 142)], t, t0 + .1, .2, col, 8)
            for i, s in enumerate(rows): write(cv, s, 40, 256 + i * 112, 52, t, t0 + .3 + i * .42, INK, dt=.02, shade=False)
            cv.restore()
        actor(cv, sh, "sun", "split", t)
    def screen(cv): write(cv, "残すか、建て替えるか。", 100, 334, 84, t, 22.5, dt=.018, mx=880); write(cv, "2026年6月の区長選でも、争点になった", 104, 396, 38, t, 22.75, dt=.008)
    return "split", 0, 1.0, (540, 960), world, screen


def s_duo(P, t):
    def world(cv, sh):
        actor(cv, sh, "calc", "duo", t); lcd(cv, sh, "" if t < 29.9 else "175" if t < 31.75 else "-" if t < 33.56 else ["", "-"][int(t * 3) % 2]); actor(cv, sh, "mug", "duo", t); tag(cv, "竣工図", 222, 880, t, 28.3, -5, 42); tag(cv, "改修の履歴", 760, 778, t, 29.95, 3, 38)
        if t > 30.3: write(cv, "？", 908, 812, 104, t, 30.3, ORG)
    def screen(cv):
        write(cv, "どちらも、簡単じゃない。", 100, 318, 74, t, 28.05, dt=.015, mx=870)
        for i, (a, b, t0) in enumerate((("改修", "約175億円　区が負担", 29.9), ("建て替え", "試算は「支出超過」", 31.75))): y = 412 + i * 84; tag(cv, a, 100 + 112, y - 16, t, t0, 0, 44, [0xFFB4481E, 0xFF1F5E8C][i], PAPER); write(cv, b, 350, y, 52, t, t0 + .1, dt=.015, mx=580)
        write(cv, "金額・試算・履歴は区の説明", 104, 552, 32, t, 31.9, dt=.005)
    k = [(28.0, 1.0, 540, 960), (28.35, 1.15, 330, 1090), (29.82, 1.15, 760, 1050), (31.68, 1.17, 320, 1090), (33.56, 1.03, 540, 980)]; j = [q for q in k if t >= q[0]][-1]; p = k[max(0, k.index(j) - 1)]; u = ss((t - j[0]) / .28); z, x, y = [a + (b - a) * u for a, b in zip(p[1:], j[1:])]; return "duo", 0, z, (x, y), world, screen


def s_wait(P, t):
    i = int((t - T0["flip"]) * 15 + 1e-6); fl = 0 <= i < 9
    def world(cv, sh):
        actor(cv, sh, "sun", "wait", t); tl = math.radians(17); f = lambda x, s: (x, -.066 - math.sin(tl) * s, 1.32 - math.cos(tl) * s); q = sh.loc("cal", [f(-.65, .02), f(.65, .02), f(.65, 1.18), f(-.65, 1.18)]); cv.save(); plane(cv, [(0, 0), (520, 0), (520, 464), (0, 464)], q)
        if t < T0["flip"]: write(cv, "計画の改定", 260, 120, 52, t, 35, INK, "rd", "c", 0, shade=False); write(cv, "2027年", 260, 262, 112, t, 35, INK, "mk", "c", 0, shade=False); write(cv, "2月", 260, 398, 130, t, 35, INK, "mk", "c", 0, shade=False); [stroke(cv, [(70, 170 + g), (260, 290), (450, 410 - g)][::1 if k == 0 else 1] if k == 0 else [(450, 170), (260, 290), (70, 410)], t, 36.4 + .14 * k, .12, 0xFFD93A1E, 15) for k, g in ((0, 0), (1, 0))]
        elif i >= 5: write(cv, "計画の改定", 260, 120, 52, t, 35, INK, "rd", "c", 0, shade=False); write(cv, "2027", 260, 272, 150, t, 35, 0xFFD93A1E, "mk", "c", 0, shade=False); write(cv, "年度中", 260, 400, 104, t, 35, 0xFFD93A1E, "mk", "c", 0, shade=False)
        cv.restore()
        if t > 39.0: A = Actor(sh, "sun"); web(cv, A, ss((t - 39.0) / .3)); x, y = A.surf([1.5, 2.7]); zzz(cv, x + 40, y, t, 39.0, .8)
    def screen(cv):
        write(cv, "区が計画を改める、新しい期限", 100, 318, 56, t, 36.75, dt=.012, mx=850); write(cv, "2027", 94, 530, 208, t, 37.4, YEL, dt=.05); write(cv, "年度中", 590, 530, 110, t, 37.55, YEL, dt=.05); write(cv, "解体の着手は、2031年度の想定（素案）", 102, 618, 44, t, 38.3, dt=.01, mx=840)
    z = 1.0 + .035 * (t - 35.95) / 3.8; return ("flip", i, z, (540, 1100), world, screen) if fl else ("wait", 0, z, (540, 1100), world, screen)


SRC = ["出典　中野区 公式Q&A・建設委員会資料・区長記者会見", "日経クロステック／東京新聞／朝日新聞／読売新聞", "Business Insider Japan／日建設計 社史／ウィキペディア", "建物の外形　国土交通省 PLATEAU（中野区 2025年度）を加工", "模型は簡略。塔の形と3棟の分け方は模式。2026年12月30日時点"]
DUSK = skia.ColorFilters.Matrix([.97, 0, 0, 0, 0, 0, .86, 0, 0, 0, 0, 0, .70, 0, 0, 0, 0, 0, 1, 0])
def s_even(P, t):
    def world(cv, sh): cv.saveLayer(None, skia.Paint(ColorFilter=DUSK)); A, p = actor(cv, sh, "sun", "even", t); t < 41.95 and web(cv, A, .7); actor(cv, sh, "calc", "even", t); lcd(cv, sh, ""); actor(cv, sh, "mug", "even", t); cv.restore()
    def screen(cv):
        if t < 42.08: write(cv, "直すか、", 100, 400, 132, t, 40.0, dt=.05); write(cv, "建て替えるか。", 100, 580, 132, t, 40.88, dt=.05, mx=860)
        else: write(cv, "あなたの町なら、", 100, 392, 112, t, 42.1, dt=.04, mx=860); write(cv, "どうする？", 96, 590, 176, t, 42.65, YEL, dt=.06)
        a = ss((t - 40.2) / .4)
        for i, s in enumerate(SRC): z = fit(s, "rd", 25, 790); q = ink(0xFFF3E3C8, 0, True, .92 * a); cv.drawString(s, 100, 1548 + i * 34, font("rd", z), q)
    z = 1.05 - .05 * ss((t - 39.75) / 5); return "even", 0, z, (540, 1000), world, screen


def s_cover(P, t):
    """カバー画像。一覧で 3:4 に切られても、題名と問いが残る位置に置く"""
    _, _, _, _, world, _ = s_wide(P, 2.9)
    def screen(cv): write(cv, "中野サンプラザ", 104, 402, 92, 99, 0); stroke(cv, [(108, 432), (420, 425), (744, 434)], 99, 0, .3, ORG, 9); write(cv, "なぜ、まだある？", 96, 584, 128, 99, 0, YEL, mx=860)
    return "wide", 0, 1.0, (540, 960), world, screen


CUTS = [(0, s_hook), (2.35, s_wide), (7.5, s_form), (10.10, s_stack), (12.0, s_calc), (13.65, s_mug), (15.15, s_tow), (16.70, s_pour), (20.95, s_gone), (22.5, s_split), (28.0, s_duo), (35.95, s_wait), (39.75, s_even)]
_r = np.random.default_rng(5); DUST = _r.uniform(0, 1, (70, 5))


def dust(cv, t, a):
    """日差しの中を漂うほこり"""
    for x, y, s, v, p in DUST: X = (x + .010 * t * (v - .3) + .012 * math.sin(t * .8 + 9 * p)) % 1 * W; Y = (y - .012 * t * (.4 + s)) % 1 * 1500; q = ink(0xFFFFE9C2, 0, True, a * (.25 + .75 * v) * (.6 + .4 * math.sin(t * 1.5 + 20 * p))); q.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 1 + 3.5 * s)); cv.drawCircle(X, Y, 1.5 + 4.5 * s ** 2, q)


def frame(P, sf, t, cover=False):
    cut, fn = [c for c in CUTS if t >= c[0] - 1e-6][-1]; fn = s_cover if cover else fn; k, i, z, c, world, screen = fn(P, t); cv = sf.getCanvas(); cv.clear(0xFF000000); im = P.img(k, i)[0]; dx, dy = 2.2 * math.sin(t * 1.3), 2.0 * math.sin(t * 1.7 + 1); cv.save(); cx, cy = c; cv.translate(W / 2 + dx, H / 2 + dy); cv.scale(z, z); vx, vy = [min(m - m / 2 / z - 3, max(m / 2 / z + 3, q)) if z > 1.006 else m / 2 for q, m in ((cx, W), (cy, H))]; cv.translate(-vx, -vy)
    if z <= 1.006: cv.scale(1.006, 1.006); cv.translate(-3, -5)
    cv.drawImageRect(im, skia.Rect.MakeWH(W, H), skia.SamplingOptions(skia.CubicResampler.Mitchell())); sh = P.shot(BASE.get(k, k)); world(cv, sh); cv.restore(); dust(cv, t, .5 if k != "even" else .3); screen(cv)
    for who, s, a, b in CAPS:
        if not cover and a - .02 <= t < b and not any(a - .02 <= t and q[2] - .02 <= t < q[3] and q[2] > a for q in CAPS): caption(cv, who, s, t, a - .02)
    if t > DUR - .35: cv.drawRect(skia.Rect.MakeWH(W, H), ink(0xFF000000, 0, True, ss((t - DUR + .35) / .33)))
    return sf.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType)[..., :3]


def main():
    a = sys.argv[1:]; opt = lambda k, d: type(d)(a[a.index(k) + 1]) if k in a else d
    if a[0] == "bake": return bake(a[1])
    P = Plates(a[1]); sf = skia.Surface(W, H)
    from PIL import Image
    if a[0] == "cover": return Image.fromarray(frame(P, sf, 2.9, True)).save(a[2], quality=95)
    if a[0] == "sheet":
        k = opt("--k", 3.0); ts = [float(x) for x in a[3:a.index("--k") if "--k" in a else None]]; ims = [Image.fromarray(frame(P, sf, t)).resize((int(W / k), int(H / k)), Image.LANCZOS) for t in ts]; n = min(6, len(ims)); m = -(-len(ims) // n); o = Image.new("RGB", (n * ims[0].width, m * ims[0].height)); [o.paste(q, ((i % n) * q.width, i // n * q.height)) for i, q in enumerate(ims)]; o.save(a[2], quality=92); return
    f0, f1 = int(opt("--from", 0.) * FPS), int(opt("--to", DUR) * FPS); au = opt("--audio", ""); cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-"] + (["-ss", str(f0 / FPS), "-i", au, "-c:a", "aac", "-b:a", "256k"] if au else []) + ["-t", str((f1 - f0) / FPS), "-vf", "scale=out_color_matrix=bt709:out_range=tv", "-c:v", "libx264", "-crf", str(opt("--crf", 16)), "-preset", opt("--preset", "medium"), "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-movflags", "+faststart", a[2]]
    pr = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for i in range(f0, f1): pr.stdin.write(np.ascontiguousarray(frame(P, sf, i / FPS + 1e-4)).tobytes())
    pr.stdin.close(); sys.exit(pr.wait())


if __name__ == "__main__": main()
