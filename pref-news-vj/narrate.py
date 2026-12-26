#!/usr/bin/env python3
"""ナレーションを映像の時刻に合わせて重ねる。声は1行1ファイル（01.wav 02.wav …）。

  python3 narrate.py draft DIR           仮の声を作る（この計算機の中だけで合成。長さの確認用。ニュース読み程度の速さ）
  python3 narrate.py check DIR           各行が場面の時間に収まるかを測る
  python3 narrate.py mix DIR OUT_DIR     OUT_DIR/score.wav に重ねて OUT_DIR/score_na.wav を作る
録音でも、変声（voice-convert）した声でも、同じ名前で DIR に置けばよい。前後の無音は自動で切る。
"""
import json, os, re, subprocess, sys
import numpy as np
from math import gcd
from scipy.io import wavfile
from scipy.signal import butter, resample_poly, sosfilt

HERE = os.path.dirname(os.path.abspath(__file__)); SR = 48000
L = json.load(open(os.path.join(HERE, "narration_kagawa.json")))["lines"]


def load(p):
    sr, x = wavfile.read(p)
    x = x.astype(np.float64) / (np.iinfo(x.dtype).max if x.dtype.kind == "i" else 1)
    if x.ndim > 1: x = x.mean(1)
    if sr != SR: g = gcd(sr, SR); x = resample_poly(x, SR // g, sr // g)
    h = int(.01 * SR); e = np.sqrt(np.convolve(x * x, np.ones(h) / h, "same")); on = np.where(e > e.max() * .012)[0]
    return x[max(0, on[0] - int(.02 * SR)): on[-1] + int(.06 * SR)]


def draft(d):
    import pyopenjtalk
    os.makedirs(d, exist_ok=True)
    for i, l in enumerate(L, 1):
        x, sr = pyopenjtalk.tts(l["read"], speed=1.15)
        wavfile.write(f"{d}/{i:02d}.wav", sr, np.clip(x, -32767, 32767).astype(np.int16))


def check(d):
    ok = True
    for i, l in enumerate(L, 1):
        n = len(load(f"{d}/{i:02d}.wav")) / SR; w = l["limit"] - l["start"]; ok &= n <= w
        print(f"{i:02d} {l['scene']:7s} 声 {n:5.2f}秒 / 枠 {w:5.2f}秒  余り {w - n:+.2f}  {l['text']}")
    print("すべて収まる" if ok else "はみ出す行がある"); return ok


def lufs(p):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", p, "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr
    return float(re.findall(r"I:\s+(-?[\d.]+) LUFS", r)[-1])


def mix(d, out):
    sr, bed = wavfile.read(f"{out}/score.wav"); assert sr == SR; bed = bed / 32768.0; vo = np.zeros(len(bed))
    for i, l in enumerate(L, 1):
        x = load(f"{d}/{i:02d}.wav"); x = sosfilt(butter(2, 80, "high", fs=SR, output="sos"), x)
        r = np.sqrt(np.mean(x[np.abs(x) > np.abs(x).max() * .05] ** 2)); x = np.tanh(x / r * .17 * 1.1) / 1.1      # 行ごとの音量をそろえる
        a = int(l["start"] * SR); n = min(len(x), len(vo) - a); vo[a:a + n] += x[:n]
    on = np.convolve(np.abs(vo) > .004, np.ones(int(.30 * SR)), "same") > 0                                          # 声の前後0.15秒も下げる
    k = int(.16 * SR); g = np.convolve(on.astype(float), np.hanning(k) / np.hanning(k).sum(), "same"); duck = 10 ** (-9 * g / 20)
    y = bed * duck[:, None] + vo[:, None]; p = f"{out}/score_na.wav"
    for _ in range(2):
        wavfile.write(p, SR, y.astype(np.float32)); y = y * 10 ** ((-14 - lufs(p)) / 20); y = np.where(np.abs(y) > .7, np.sign(y) * (.7 + .15 * np.tanh((np.abs(y) - .7) / .15)), y)
    wavfile.write(p, SR, (y * 32767).astype(np.int16)); print(p, "LUFS", lufs(p), "peak", round(float(np.abs(y).max()), 3))


if __name__ == "__main__":
    c, a = sys.argv[1], sys.argv[2:]
    sys.exit(0 if dict(draft=draft, check=check, mix=mix)[c](*a) in (None, True) else 1)
