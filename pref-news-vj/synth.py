"""score.py と sfx_add.py が共有する時刻表と音の土台"""
import json, os
import numpy as np
from scipy.signal import butter, fftconvolve, sosfilt

HERE = os.path.dirname(os.path.abspath(__file__)); EP = os.environ.get("EP", "kagawa")
T = json.load(open(os.path.join(HERE, f"topic_{EP}.json"), encoding="utf-8"))
VO = json.load(open(os.path.join(HERE, f"dialogue_{EP}.json"), encoding="utf-8"))["lines"]
SR = 48000; BEAT = 60 / T["bpm"]; BAR = 4 * BEAT
SC, b = {}, 0
for k, n in T["scenes"]: SC[k] = (b, b + n); b += n
BARS = b; N = int(round(b * BAR * SR)); TAIL = SR * 3
at = lambda bar, beat=0.0: (bar * 4 + beat) * BEAT
hz = lambda m: 440 * 2 ** ((m - 69) / 12)
tt = lambda d: np.arange(int(d * SR)) / SR


def flt(x, f, kind="low", o=2):
    return sosfilt(butter(o, np.array(f) / (SR / 2) if np.ndim(f) else f / (SR / 2), kind, output="sos"), x)


class Bus:
    def __init__(self): self.x = np.zeros((N + TAIL, 2))
    def add(self, s, t, g=1.0, pan=0.0):
        i = int(round(t * SR))
        if i >= len(self.x): return
        if i < 0: s = s[-i:]; i = 0
        s = s[: len(self.x) - i]; a = (pan + 1) * np.pi / 4
        self.x[i:i + len(s), 0] += s * g * np.cos(a) * 1.414; self.x[i:i + len(s), 1] += s * g * np.sin(a) * 1.414


def hall(x, d, damp, pre=.02, seed=1):
    """高い音ほど早く消える残響"""
    r = np.random.default_rng(seed); t = tt(d); y = np.zeros_like(x)
    for c in range(2):
        w = r.normal(0, 1, len(t)); ir = flt(w, 500) * 1.6 * np.exp(-t / (d * .24)) + flt(w, (500, damp), "band") * np.exp(-t / (d * .15))
        ir *= np.minimum(1, t / .03); ir = np.concatenate([np.zeros(int(pre * SR)), ir]); y[:, c] = fftconvolve(x[:, c], ir / np.sqrt((ir ** 2).sum()))[: len(x)]
    return y


def finish(x):
    x = np.stack([flt(x[:, c], 26, "high") for c in range(2)], 1)[:N]; f = np.ones(N); m = int(.005 * SR); f[:m] = np.linspace(0, 1, m); n = int(.45 * SR); f[-n:] = np.linspace(1, 0, n) ** 1.3
    return x * f[:, None]
