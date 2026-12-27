#!/usr/bin/env python3
"""1人分の録音から「男性の分析官」と「機械の女性」を作り、BGM・効果音に重ねる。台本と時刻は dialogue_kagawa.json。

  python3 voice.py guide DRY            仮の声を作る（手元で動く VOICEVOX エンジン。1人に両方の役を読ませる）
  python3 voice.py split TAKE.wav DRY   20行を順に読んだ1本の録音を、間（0.9秒以上）で切り分ける
  python3 voice.py cast DRY WET [強さ]   1人分の声 → 二役。機械の強さ 0〜1（既定は台本の mech）
  python3 voice.py act DRY WET [強さ]    システム役だけ、録音の演技を女性の合成音声に写す（revoice.py。VOICEVOX ENGINE を起動しておく）
  python3 voice.py fx VC WET [強さ]      voice-convert で変えた声に、質感だけを足す（高さと声質は触らない）
  python3 voice.py check WET            各行が枠に収まるか
  python3 voice.py mix - OUT            声なしだけを作る（mix_novoice.wav）
  python3 voice.py mix WET OUT          OUT/bgm.wav と OUT/sfx.wav に重ねる → mix.wav, vo.wav, mix_novoice.wav と、字幕の波形用の vo_env.json
声は1行1ファイル（01F.wav 02M.wav …）。前後の無音は自動で切る。
"""
import json, os, re, subprocess, sys
from math import gcd
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, fftconvolve, resample_poly, sosfilt

HERE = os.path.dirname(os.path.abspath(__file__)); SR = 48000
J = json.load(open(os.path.join(HERE, "dialogue_kagawa.json"), encoding="utf-8")); L = J["lines"]; CAST = J["cast"]
role = lambda l: l["id"][-1]


def flt(x, f, kind="low", o=2): return sosfilt(butter(o, np.array(f) / (SR / 2) if np.ndim(f) else f / (SR / 2), kind, output="sos"), x)
def rms(x): a = np.abs(x); return np.sqrt(np.mean(x[a > a.max() * .06] ** 2))


def load(p):
    sr, x = wavfile.read(p); x = x.astype(np.float64) / (np.iinfo(x.dtype).max if x.dtype.kind == "i" else 1)
    if x.ndim > 1: x = x.mean(1)
    if sr != SR: g = gcd(sr, SR); x = resample_poly(x, SR // g, sr // g)
    e = np.sqrt(np.convolve(x * x, np.ones(480) / 480, "same")); on = np.where(e > e.max() * .02)[0]
    x = x[max(0, on[0] - 960): on[-1] + 3400].copy(); x[:240] *= np.linspace(0, 1, 240); x[-1400:] *= np.linspace(1, 0, 1400); return x


def save(p, x): wavfile.write(p, SR, x.astype(np.float32))


def guide(d):
    import io, urllib.parse, urllib.request as u
    B = "http://127.0.0.1:50021"; op = u.build_opener(u.ProxyHandler({})); os.makedirs(d, exist_ok=True)
    def post(path, body=b""): return op.open(u.Request(B + path, data=body, headers={"Content-Type": "application/json"}), timeout=60).read()
    for l in L:
        f = role(l) == "F"; q = json.loads(post("/audio_query?" + urllib.parse.urlencode(dict(text=l["read"], speaker=CAST["guide"]))))
        q.update(intonationScale=.75 if f else 1.30, prePhonemeLength=.05, postPhonemeLength=.08); w = l["limit"] - l["start"]; sp = 1.04 if f else .94
        for _ in range(4):
            q["speedScale"] = sp; open(f"{d}/{l['id']}.wav", "wb").write(post(f"/synthesis?speaker={CAST['guide']}", json.dumps(q).encode())); n = len(load(f"{d}/{l['id']}.wav")) / SR
            if n <= w: break
            sp *= n / w * 1.02
        print(l["id"], f"速さ {sp:.2f}  {n:.2f}/{w:.2f}秒", l["say"])


def split(take, d):
    """1本の録音を行ごとに分ける。言い直しや雑音で数が合わないときは、見つけた区間を並べて止まる"""
    sr, x = wavfile.read(take); x = x.astype(np.float64) / (np.iinfo(x.dtype).max if x.dtype.kind == "i" else 1); x = x.mean(1) if x.ndim > 1 else x; n = int(.02 * sr)
    e = 20 * np.log10(np.sqrt(np.add.reduceat(x * x, np.arange(0, len(x), n)) / n) + 1e-9); fl = np.percentile(e, 15); on = np.where(e > max(fl + 10, e.max() - 38))[0]
    cut = np.where(np.diff(on) * .02 >= .9)[0]; seg = [(a, z) for a, z in zip(on[np.r_[0, cut + 1]], on[np.r_[cut, len(on) - 1]]) if (z - a) * .02 > .15]
    for q, (a, z) in enumerate(seg): print(f"{q + 1:2d}  {a * .02:6.2f} – {z * .02:6.2f}秒", L[q]["id"] + " " + L[q]["say"] if len(seg) == len(L) else "")
    if len(seg) != len(L): print(f"{len(seg)} 区間。台本は {len(L)} 行なので、合わない所を確かめる"); return False
    os.makedirs(d, exist_ok=True)
    for l, (a, z) in zip(L, seg): wavfile.write(f"{d}/{l['id']}.wav", sr, x[max(0, (a - 4) * n): (z + 9) * n].astype(np.float32))


def world(x, semi=0.0, hzto=None, form=1.0, keep=1.0, step=0.0, tight=0.0, rate=1.0):
    """声の高さ・声道の長さ・抑揚を別々に動かす。hzto=中心の高さ, keep=抑揚を残す割合, step=半音の段に寄せる割合, tight=息の成分を減らす, rate=長さの倍率"""
    import pyworld as pw
    f0, tp = pw.harvest(x, SR, f0_floor=65.0, f0_ceil=520.0); f0 = pw.stonemask(x, f0, tp, SR); sp = pw.cheaptrick(x, f0, tp, SR); ap = pw.d4c(x, f0, tp, SR); v = f0 > 0
    if v.any():
        med = np.median(np.log2(f0[v])); y = (np.log2(f0[v]) - med) * keep + (np.log2(hzto) if hzto else med + semi / 12)
        y = y * (1 - step) + np.round(y * 12) / 12 * step; f0 = f0.copy(); f0[v] = 2 ** y
    if form != 1.0:
        k = np.arange(sp.shape[1]); q = np.clip(k / form, 0, sp.shape[1] - 1)
        sp = np.exp(np.stack([np.interp(q, k, r) for r in np.log(sp)])); ap = np.stack([np.interp(q, k, r) for r in ap])
    ap = np.clip(ap ** (1 + tight), 1e-6, 1); y = pw.synthesize(f0, np.ascontiguousarray(sp), np.ascontiguousarray(ap), SR, frame_period=5.0 * rate); n = int(len(x) * rate)
    return np.pad(y, (0, max(0, n - len(y))))[:n], f0


def comp(x, th=.35, ratio=3.0, a=.004, r=.09):
    x = x / rms(x) * .25; e = np.abs(x); n = int(.002 * SR); m = np.maximum.reduceat(e, np.arange(0, len(e), n)); g = np.zeros(len(m)); s = 0.0
    for i, v in enumerate(m): k = np.exp(-.002 / (a if v > s else r)); s = k * s + (1 - k) * v; g[i] = 1 if s < th else (s / th) ** (1 / ratio - 1)
    return x * np.interp(np.arange(len(x)), np.arange(len(g)) * n, g)


def deess(x, th=.10):
    """サ行・ツの刺さりだけを抑える"""
    h = flt(x, (4300, 11000), "band"); n = int(.004 * SR); e = np.sqrt(np.convolve(h * h, np.ones(n) / n, "same")); return x - h + h * np.minimum(1, (th / (e + 1e-9)) ** .85)


def room(x, d, damp, wet, seed):
    r = np.random.default_rng(seed); t = np.arange(int(d * SR)) / SR; out = np.zeros((len(x) + len(t), 2))
    for c in range(2): ir = flt(r.normal(0, 1, len(t)), (250, damp), "band") * np.exp(-t / (d * .2)); ir[: int(.006 * SR)] = 0; y = fftconvolve(x, ir / np.sqrt((ir ** 2).sum())); out[: len(y), c] = y * wet
    out[: len(x)] += x[:, None]; return out


def male(x, conv=True, rate=1.0):
    """近くで録った低い声。吹き替えのように前へ出す"""
    c = CAST["M"]
    if conv and (c["semi"] or c["formant"] != 1 or rate != 1): x, _ = world(x, semi=c["semi"], form=c["formant"], keep=c["keep"], rate=rate)
    x = flt(x, 70, "high"); x = x + .45 * flt(x, (95, 210), "band") - .30 * flt(x, (300, 520), "band") + .55 * flt(x, (2300, 5200), "band"); x = deess(comp(x), .075)
    x = np.tanh(x * 1.5) / 1.5; ra = np.tanh(flt(x, (420, 3000), "band", 3) * 5) * .22; return room(x * .94 + ra * .22, .55, 3000, .085, 3)


def machine(x, s, conv=True, rate=1.0):
    """女性の声の高さと声道に移し、金属の響きを足す。cast.F.keep を書くと、抑揚はその倍率で残す（話し方は人間のまま、質感だけ機械にする）"""
    c = CAST["F"]; src = x; kp = c.get("keep"); st = .75 * s if kp is None else 0; kp = 1 - .62 * s if kp is None else kp
    if conv: x, _ = world(src, hzto=c["hz"], form=c["formant"], keep=kp, step=st, tight=.8 * s, rate=rate); lay, _ = world(src, hzto=c["hz"], form=c["formant"] * 1.03, keep=0, tight=1.5, rate=rate)
    else: lay, _ = world(src, keep=0, tight=1.5)
    x = x / rms(x) * .25; lay = lay / (rms(lay) + 1e-9) * .25; x = x + lay * .55 * s
    t = np.arange(len(x)) / SR; x = x * (1 - .16 * s) + x * np.sin(2 * np.pi * 58 * t) * .30 * s                      # わずかな変調
    for ms, g in ((2.7, .34), (4.1, -.22)): k = int(ms / 1000 * SR); y = x.copy(); y[k:] += x[:-k] * g * s; x = y       # 金属板のような重なり
    x = flt(flt(x, 170, "high", 3), 10500); x = x + .5 * flt(x, (2600, 6200), "band"); x = deess(comp(x, .33, 4, .002, .06), .060); x = np.tanh(x * (1.2 + .8 * s)) / (1.2 + .8 * s)
    y = room(x, .38, 7000, .10 + .06 * s, 5); k = int(.011 * SR); w = flt(x, 900, "high") * .16 * (.4 + s); y[k:k + len(w), 0] += w[: len(y) - k]; y[2 * k:2 * k + len(w), 1] -= w[: len(y) - 2 * k]; return y


def cast(dry, wet, s=None, conv=True):
    from multiprocessing import Pool
    os.makedirs(wet, exist_ok=True); s = CAST["F"]["mech"] if s is None else float(s)
    with Pool(4) as p: p.starmap(_one, [(f"{dry}/{l['id']}.wav", f"{wet}/{l['id']}.wav", role(l), s, conv, l["limit"] - l["start"]) for l in L])
    print(wet, "機械の強さ", s, "/ 変声" if conv else "/ 質感のみ")
def _one(a, b, who, s, conv, w):
    x = load(a); n = body(x); r = max(.90, w / n) if conv and n > w else 1.0                                       # 長い行は1割まで自動で詰める
    if r < 1: print(os.path.basename(a), f"{n:.2f}秒 → {n * r:.2f}秒に詰めた" + ("（まだ長い。録り直しか台本の短縮を）" if n * r > w + .03 else ""), flush=True)
    save(b, male(x, conv, r) if who == "M" else machine(x, s, conv, r))
def fx(vc, wet, s=None): cast(vc, wet, s, conv=False)


def act(dry, wet, s=None):
    """分析官は自分の声を加工。システムは、自分の演技（間・抑揚・強弱）を cast.F.act の声に写してから質感を足す"""
    import librosa, revoice as r
    os.makedirs(wet, exist_ok=True); s = CAST["F"]["mech"] if s is None else float(s); c = CAST["F"]["act"]
    for l in L:
        a, b, w = f"{dry}/{l['id']}.wav", f"{wet}/{l['id']}.wav", l["limit"] - l["start"]
        if role(l) == "M": _one(a, b, "M", s, True, w); continue
        x = load(a); n = body(x); k = max(.90, w / n) if n > w else 1.0; x = librosa.resample(x, orig_sr=SR, target_sr=r.SR)
        if k < 1: x = librosa.effects.time_stretch(x, rate=1 / k); print(l["id"], f"{n:.2f}秒 → {n * k:.2f}秒に詰めた", flush=True)
        ph, t = r.timing(x, l["read"]); save(b, machine(librosa.resample(r.render(x, ph, t, c["voice"], c["hz"]), orig_sr=r.SR, target_sr=SR), s, conv=False)); print(l["id"], "写した", l["say"], flush=True)


def body(x):                                                              # 残響を除いた声の長さ
    e = np.sqrt(np.convolve((x ** 2).mean(1) if x.ndim > 1 else x ** 2, np.ones(480) / 480, "same")); return np.where(e > e.max() * .08)[0][-1] / SR


def check(d):
    ok = True
    for l in L: n = body(wavfile.read(f"{d}/{l['id']}.wav")[1]); w = l["limit"] - l["start"]; ok &= n <= w + .03; print(l["id"], f"{n:5.2f} / {w:4.2f}秒  余り {w - n:+.2f}", l["say"])
    print("すべて収まる" if ok else "はみ出す行がある"); return ok


def lufs(p):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", p, "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
    return float(re.findall(r"I:\s+(-?[\d.]+) LUFS", r)[-1]), float(re.findall(r"Peak:\s+(-?[\d.]+) dBFS", r)[-1])


def limit(x, top=.80):
    """歪ませずに山だけ下げる。4倍に細かくして、標本の間の山も見る"""
    from scipy.ndimage import maximum_filter1d, minimum_filter1d
    e = np.abs(resample_poly(x, 4, 1, axis=0)).max(1)[: len(x) * 4].reshape(-1, 4).max(1); g = np.minimum(1, top / maximum_filter1d(e + 1e-9, 241)); k = np.hanning(241); return x * np.convolve(minimum_filter1d(g, 121), k / k.sum(), "same")[:, None]


def master(p, x, to=-14.0):
    for _ in range(4): save(p, x); x = limit(x * 10 ** ((to - lufs(p)[0]) / 20))
    wavfile.write(p, SR, (x * 32767).astype(np.int16)); i, k = lufs(p); print(os.path.basename(p), f"{i:.1f} LUFS  ピーク {k:.1f} dBFS"); return x


def yield_to(bg, se, depth):
    """効果音が鳴る瞬間だけ、BGMの80Hz〜1.2kHzを最大 depth dB 引かせる（低い音どうしが団子にならないように）"""
    m = lambda x, tc: np.sqrt(sosfilt(butter(1, 1 / (2 * np.pi * tc) / (SR / 2), output="sos"), (np.stack([flt(x[:, c], (80, 1200), "band") for c in range(2)]) ** 2).mean(0)).clip(1e-12))
    d = 20 * np.log10(m(se, .045) / m(bg, .40)); g = np.clip((d + 6) / 12, 0, 1) * depth; k = int(.030 * SR); g = np.concatenate([g[k // 2:], np.zeros(k // 2)])      # 少し先読みする
    b = np.stack([flt(bg[:, c], (80, 1200), "band", 1) for c in range(2)], 1); return bg + b * (10 ** (-g / 20) - 1)[:, None]


def mix(wet, out):
    G = J["mix"]; bg = wavfile.read(f"{out}/bgm.wav")[1].astype(np.float64); se = wavfile.read(f"{out}/sfx.wav")[1].astype(np.float64); N = len(bg)
    bg *= G["bgm"] / np.sqrt((bg ** 2).mean()); se *= G["sfx"]; bg = yield_to(bg, se, G["yield"]); vo = np.zeros((N, 2)); on = np.zeros(N); fr = {}
    if wet == "-": return master(f"{out}/mix_novoice.wav", bg + se, -14.0) is not None
    for l in L:
        x = wavfile.read(f"{wet}/{l['id']}.wav")[1].astype(np.float64); x = x / rms(x.mean(1)) * G["M" if role(l) == "M" else "F"] * 10 ** (l.get("db", 0) / 20); a = int(l["start"] * SR) - 700; n = min(len(x), N - a); vo[a:a + n] += x[:n]
        z = a + int(body(x) * SR); on[a:z] = 1; h = SR // 30; fr[l["id"]] = [round(float(v), 3) for v in np.sqrt([np.mean(x[i:i + h] ** 2) for i in range(0, z - a, h)]) / G["M" if role(l) == "M" else "F"]]
    k = int(.14 * SR); e = fftconvolve((fftconvolve(on, np.ones(int(.22 * SR)), "same") > .5).astype(float), np.hanning(k) / np.hanning(k).sum(), "same")[:, None]
    def under(x, lo, hi):                                                 # 声の間、低音は少し、声の帯域は深く下げる
        low = np.stack([flt(x[:, c], 220) for c in range(2)], 1); return low * 10 ** (-lo * e / 20) + (x - low) * 10 ** (-hi * e / 20)
    bed = under(bg, *G["duck_bgm"]) + under(se, *G["duck_sfx"]); y = master(f"{out}/mix.wav", bed + vo); master(f"{out}/mix_novoice.wav", bg + se, -15.0); save(f"{out}/vo.wav", vo); json.dump(fr, open(os.path.join(HERE, "vo_env.json"), "w"))
    b = lambda x: 10 * np.log10(np.mean(np.stack([flt(x[:, c], (300, 3400), "band") for c in range(2)]) ** 2) + 1e-12)
    print("声と背景の差（300Hz〜3.4kHz、12dB以上が目安）:", " ".join(f"{l['id']} {b(vo[(q := int(l['start'] * SR)):(z := q + len(fr[l['id']]) * SR // 30)]) - b(bed[q:z]):.0f}" for l in L)); return y is not None


if __name__ == "__main__":
    c, a = sys.argv[1], sys.argv[2:]; sys.exit(0 if dict(guide=guide, split=split, cast=cast, act=act, fx=fx, check=check, mix=mix)[c](*a) in (None, True) else 1)
