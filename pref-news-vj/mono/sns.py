#!/usr/bin/env python3
"""SNS 用の画像（サムネ、アイコン、ハイライト、YouTube のバナー）を作る。
  python sns.py 絵の置き場(t3 と t5 の親) 出力先
サムネの決まり:
  - 一覧（3:4）では上下 240px が切れる。文字と顔は y 240〜1680 に入れる
  - 4本とも目の高さを y≒1330 にそろえる。一覧で横に並んだとき、目が一列に並んで同じ人の投稿だと分かるように
  - 文字は2行、合わせて12字ほど。一覧では幅が約130ptまで縮むので、それでも読める太さにする
  - 1本1色。背景の色だけで、どの話か見分けられるように"""
import os, sys
import numpy as np, skia
from PIL import Image
import play, pen
from play import Plates, Face, Flat, act, font, width, ink, W, H, MED, INK, YEL, WHITE, icon, blob, path, smooth

EYE = 1330
up, out = (1.2, .2, 2.0, 1.7), (1.3, -.2, 2.4, .6)
P0 = dict(e=1.30, pup=.12, bl=.5, br=.6, L=up, R=up)
COVERS = dict(                                                       # 絵の置き場, 場面, コマ, 役, 顔の大きさの倍率, 顔を上げる量, 透け, 拡大, 表情, 1行目, 2行目
    toast=("t5", "cov_toast", 0, "toast", 1.14, 0, .40, 1.0, dict(P0, m="scream"), "なぜ、いつも", "バターが下？"),
    ice=("t5", "cov_ice", 0, "ice", 1.10, 0, 0, 1.0, dict(P0, e=1.22, m="scream"), "とけたら、", "あふれる？"),
    honey=("t3", "hook", 20, "honey", .96, 0, .46, 1.03, dict(e=1.0, pup=.24, lid=.40, bl=.1, br=.5, ex=.1, m="smirk", L=None, R=None), "なぜ、", "くさらない？"),
    can=("t5", "cov_can", 0, "can", 1.06, .06, .58, 1.0, dict(P0, m="scream"), "たたいても、", "ふき出す？"),
    mochi=("t6", "cov_mochi", 0, "mochi", 1.06, 0, .60, 1.0, dict(P0, e=1.25, m="scream"), "もちは、なぜ", "ふくらむ？"),
    ketchup=("t7", "cov_ketchup", 0, "omu", 1.04, 0, .55, 1.0, dict(P0, m="scream"), "急に、なぜ", "ドバッ？"),
    miso=("t8", "cov_miso", 0, "wan", 1.06, 0, .55, 1.0, dict(P0, m="scream"), "おわんが、", "すべる？"))


def bold(cv, s, x, y, size, col, mx=900):
    """一覧で読むための太い題字。同じ色の線で太らせ、外側に濃いふちを置く"""
    size = min(size, size * mx / width(s, "mk", size)); f = font("mk", size); q = ink(0xFF0A1418, size * .30, False, .62); q.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, size * .05)); cv.drawString(s, x + 3, y + 7, f, q)
    cv.drawString(s, x, y, f, ink(0xFF14181A, size * .20)); cv.drawString(s, x, y, f, ink(col, size * (.055 if size > 150 else .035))); cv.drawString(s, x, y, f, ink(col, 0, True))


def face(S, i, kind, k, raise_, scale):
    M = S.fr[i][kind].copy(); M[2, 3] += raise_
    if kind == "mochi": k = 1.
    if kind == "ice": import ice; M[0, 3] -= .02; k = ice.STOP
    f = Face(S, i, kind, k, M=M); f.U *= scale; f.u *= scale; f.lw = max(2.6, min(f.u * .115, 11.)); return f


def cover(root, name, words=True):
    r, k, i, kind, sc, up_, veil, z, ps, a, b = COVERS[name]; P = Plates(f"{root}/{r}"); S = P.shot(k); im, mask = P.img(k, i); sf = skia.Surface(W, H); cv = sf.getCanvas(); f = face(S, i, kind, 0, up_, sc); eye = f.surf(np.array([[0, 0]], float))[0]
    lim = lambda q, v: min(v - v / 2 / z, max(v / 2 / z, q)); cx, cy = lim(eye[0], W), lim(eye[1] - (EYE - H / 2) / z, H); cv.save(); cv.translate(W / 2, H / 2); cv.scale(z, z); cv.translate(-cx, -cy); cv.drawImage(im, 0, 0, MED); play.C.now = 1.9; act(cv, f, [(0, ps)], "-", 1.9, mask, veil); cv.restore()
    print(name, "目の高さ", round(float((eye[1] - cy) * z + H / 2)), "目の半径", round(f.u * z))
    if words: bold(cv, a, 84, 400, 128, WHITE); bold(cv, b, 76, 604, 188, YEL, 928)
    return Image.fromarray(sf.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType)[..., :3])


def avatar(root):
    """丸く切られるアイコン。小さくても、目とトーストの形が残るように、顔を大きめに描いて周りを切る"""
    P = Plates(f"{root}/t5"); S = P.shot("icon_toast"); im, mask = P.img("icon_toast", 0); sf = skia.Surface(1080, 1080); cv = sf.getCanvas(); cv.drawImage(im, 0, 0); play.C.now = 1.9
    tall = skia.Surface(W, H); tall.getCanvas().drawImageRect(mask, skia.Rect.MakeWH(1080, 1080), skia.SamplingOptions(skia.FilterMode.kLinear)); f = face(S, 0, "toast", 0, .035, 1.56); f.lw = 13                    # act() は縦長の画面ぶんの厚みを待っているので、下を空けて渡す
    act(cv, f, [(0, dict(e=1.16, pup=.25, bl=.35, br=.55, ex=.05, m="a", L=None, R=None))], "-", 1.9, tall.makeImageSnapshot(), .26); return Image.fromarray(sf.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType)[..., :3]).crop((88, 60, 1018, 990)).resize((1080, 1080), Image.LANCZOS)


HL = dict(はじめに=("T", 0xFF2F6F78), 出典=("L", 0xFF6B2C40), クイズ=("I", 0xFF1E3558), リクエスト=("F", 0xFF4F8A35))
def highlight(who, col):
    """ストーリーズのまとめの表紙。まん中の円だけが使われる"""
    sf = skia.Surface(W, H); cv = sf.getCanvas(); cv.clear(col); cv.drawCircle(540, 960, 400, ink(0xFFFFFFFF, 0, True, .10)); icon(cv, who, 540, 960 if who != "F" else 950, 7.2); return Image.fromarray(sf.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType)[..., :3])


def banner(root):
    """YouTube のバナー 2560×1440。スマホで見えるのは中央の 1546×423 だけなので、顔はその中に並べる"""
    o = Image.new("RGB", (2560, 1440), (255, 215, 90)); w, h, g = 372, 400, 18; x0 = (2560 - 4 * w - 3 * g) // 2
    for n, k in enumerate(("toast", "ice", "honey", "can")): im = cover(root, k, False); c = 760; q = c * h / w; o.paste(im.crop((540 - c // 2, int(EYE + 90 - q / 2), 540 + c // 2, int(EYE + 90 + q / 2))).resize((w, h), Image.LANCZOS), (x0 + n * (w + g), (1440 - h) // 2))
    return o


if __name__ == "__main__":
    root, o = sys.argv[1:3]; os.makedirs(o, exist_ok=True); only = sys.argv[3:]
    for n in COVERS:
        if not only or n in only: cover(root, n).save(f"{o}/サムネ_{n}.jpg", quality=95)
    if not only or "icon" in only: avatar(root).save(f"{o}/アイコン.png")
    if not only or "high" in only: [highlight(*v).save(f"{o}/ハイライト_{k}.png") for k, v in HL.items()]
    if not only or "banner" in only: banner(root).save(f"{o}/YouTubeバナー.png")
