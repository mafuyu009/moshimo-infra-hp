#!/usr/bin/env python3
"""自分の録音の演技（間・抑揚・強弱）を、女性の合成音声に写す。声の元は VOICEVOX ENGINE（ローカルで起動しておく）。
  revoice.py 入力.wav "台詞（漢字かな）" 出力.wav [--voice 47] [--semi 自動] [--from 秒 --to 秒]
流れ: 台詞の仮の読み上げと録音を時間合わせ（DTW）→ 音素ごとの長さを録音から取る → 録音の高さを女性の高さへ平行移動 → 高さ・強さ・長さを渡して合成"""
import argparse, io, json, os, urllib.parse, urllib.request as u
import numpy as np, librosa, pyworld as pw
from scipy.io import wavfile
B = os.environ.get("VOICEVOX", "http://127.0.0.1:50021"); FPS = 93.75; SR = 24000; OP = u.build_opener(u.ProxyHandler({}))
VOW = set("aiueoAIUEON"); QUIET = {"pau", "cl", "A", "I", "U", "E", "O"}; UNV = {"k", "ky", "s", "sh", "t", "ts", "ty", "ch", "h", "hy", "f", "p", "py", "kw", "cl", "pau", "A", "I", "U", "E", "O"}


def post(path, body=None, **q):
    r = u.Request(B + path + "?" + urllib.parse.urlencode(q), data=json.dumps(body).encode() if body is not None else b"", headers={"Content-Type": "application/json"}); return OP.open(r, timeout=120).read()


def wav(b): sr, x = wavfile.read(io.BytesIO(b)); return x.astype(np.float64) / 32768


def phones(q):
    """audio_query → [(音素, 秒, モーラ番号)]"""
    k = q.get("speedScale", 1.0); out = [("pau", q["prePhonemeLength"] / k, -1)]; m = 0
    for a in q["accent_phrases"]:
        for x in a["moras"] + ([a["pause_mora"]] if a.get("pause_mora") else []):
            if x["consonant"]: out.append((x["consonant"], x["consonant_length"] / k, m))
            out.append((x["vowel"], x["vowel_length"] / k, m)); m += 1
    return out + [("pau", q["postPhonemeLength"] / k, -1)]


def feat(x, hop=120):
    M = librosa.power_to_db(librosa.feature.melspectrogram(y=x.astype(np.float32), sr=SR, n_fft=1024, hop_length=hop, win_length=600, n_mels=64, fmin=80, fmax=8000), top_db=60)
    c = librosa.feature.mfcc(S=M, n_mfcc=20)[1:]; c = (c - c.mean(1, keepdims=True)) / (c.std(1, keepdims=True) + 1e-6); e = M.mean(0); e = (e - e.mean()) / (e.std() + 1e-6)
    return np.vstack([c, .7 * librosa.feature.delta(c, width=9), 2.0 * e[None]])


_M = None
def words(x):
    """文字起こしの単語と時刻（Vosk。環境変数 VOSK_MODEL に日本語モデルの場所）"""
    global _M
    if not os.environ.get("VOSK_MODEL"): return []
    import vosk
    if _M is None: vosk.SetLogLevel(-1); _M = vosk.Model(os.environ["VOSK_MODEL"])
    r = vosk.KaldiRecognizer(_M, 16000); r.SetWords(True); y = librosa.resample(x, orig_sr=SR, target_sr=16000); y = y / (np.abs(y).max() + 1e-9) * .7; r.AcceptWaveform((np.pad(y, (3200, 6400)) * 32767).astype(np.int16).tobytes())
    return [(w["word"], w["start"] - .2, w["end"] - .2) for w in json.loads(r.FinalResult()).get("result", [])]


def anchors(wx, wr):
    """両方で同じに聞き取れた単語の頭と終わりを、時間合わせの目印にする → [(仮の声の秒, 録音の秒)]"""
    import difflib
    out = []
    for a, b, n in difflib.SequenceMatcher(None, [w[0] for w in wr], [w[0] for w in wx], autojunk=False).get_matching_blocks():
        for i in range(n): out += [(wr[a + i][1], wx[b + i][1]), (wr[a + i][2], wx[b + i][2])]
    return out


def align(x, ref, ph, anc=(), tol=.10):
    """録音 x の時間軸での音素の境目（秒）"""
    from scipy.spatial.distance import cdist
    A, C = feat(ref), feat(x); na, nc = A.shape[1], C.shape[1]; D = cdist(A.T, C.T, "cosine"); hz = SR / 120
    P = sorted([(0, 0), (len(ref) / SR, len(x) / SR)] + [q for q in anc if 0 < q[0] < len(ref) / SR and 0 < q[1] < len(x) / SR]); u0, v0 = np.array(P).T; v0 = np.maximum.accumulate(v0)
    path = np.interp(np.arange(na) / hz, u0, v0); near = np.min(np.abs(np.arange(na)[:, None] / hz - u0[None]), 1); w = tol + .35 * np.minimum(near, 1.0)                    # 目印の近くは狭く、離れるほど広く
    D = D + 6 * np.maximum(0, np.abs(np.arange(nc)[None] / hz - path[:, None]) - w[:, None])
    _, W = librosa.sequence.dtw(C=D, step_sizes_sigma=np.array([[1, 1], [0, 1], [1, 0]]), weights_add=np.array([0, .12, .12]), backtrack=True); W = W[::-1]
    mp = np.array([W[W[:, 0] == i, 1].mean() for i in range(na)]); t = np.cumsum([0] + [d for _, d, _ in ph]); return np.maximum.accumulate(np.interp(t * hz, np.arange(na), mp) / hz)


def pitch(x):
    f, t = pw.harvest(x, SR, f0_floor=65, f0_ceil=500, frame_period=1000 / FPS); f = pw.stonemask(x, f, t, SR); v = f > 0
    if v.sum() < 8: return f
    from scipy.ndimage import median_filter
    l = np.log2(np.where(v, f, 1)); base = np.exp2(median_filter(np.log2(fill(f)), 61)); d = l - np.log2(base); l = np.where(d > .72, l - 1, np.where(d < -.72, l + 1, l)); return np.where(v, np.exp2(l), 0)     # 1オクターブの読み違いを戻す


def frames(b, ph, n):
    """境目（秒）→ コマ番号。短くつぶれた音素を、最低限の長さまで広げる"""
    lo = np.array([1 if p == "pau" else 4 if p in "aiueo" else 3 for p, _, _ in ph]); fr = np.round(np.asarray(b) * FPS).astype(int); fr[0], fr[-1] = 0, max(n, lo.sum())
    for i in range(1, len(fr)): fr[i] = max(fr[i], fr[i - 1] + lo[i - 1])
    fr[-1] = max(n, fr[-2] + 1)
    for i in range(len(fr) - 2, 0, -1): fr[i] = min(fr[i], fr[i + 1] - lo[i]) if fr[i + 1] - lo[i] >= 0 else fr[i]
    return fr


def decode(x, g, fr, ph, voice):
    """コマ単位で高さと強さを渡して合成"""
    n = fr[-1]; g = np.pad(g, (0, max(0, n - len(g))), "edge")[:n].copy(); e = np.sqrt(np.convolve(np.pad(x, (0, SR)) ** 2, np.ones(512) / 512, "same"))[(np.arange(n) * SR / FPS).astype(int)]
    lv = 20 * np.log10(e + 1e-6); top = np.percentile(lv, 92); v = np.clip(.62 + (lv - top) / 46, 0, .9)
    for i, (p, _, _) in enumerate(ph):
        a, z = fr[i], fr[i + 1]
        if p in UNV: g[a:z] = 0
        if p == "pau": v[a:z] = 0
        elif p != "cl": v[a:z] = np.maximum(v[a:z], .22)
    return wav(post("/frame_synthesis", dict(f0=[float(a) for a in g], volume=[float(a) for a in v], phonemes=[dict(phoneme=p, frame_length=int(fr[i + 1] - fr[i]), note_id=None) for i, (p, _, _) in enumerate(ph)], volumeScale=1.0, outputSamplingRate=SR, outputStereo=False), speaker=3000 + voice))


def fill(f):
    v = f > 0; return np.exp(np.interp(np.arange(len(f)), np.flatnonzero(v), np.log(f[v]))) if v.any() else np.full(len(f), 200.)


def timing(x, text, guides=(21, 13, 53, 11, 52), log=False):
    """録音と台詞の時間合わせ → 音素の並び、境目（秒）"""
    x = level(x); wx = words(x); bs = []
    for gd in guides:                                                                                    # 声の違う仮の読み上げで何度か合わせ、境目の中央値を取る
        q = json.loads(post("/audio_query", text=text, speaker=gd)); q.update(prePhonemeLength=.05, postPhonemeLength=.05, outputSamplingRate=SR, outputStereo=False); q["speedScale"] = float(np.clip(sum(d for _, d, _ in phones(q)) / (len(x) / SR), .6, 1.7))
        ref = wav(post("/synthesis", q, speaker=gd)); ph = phones(q); bs.append(align(x, ref, ph, anchors(wx, words(ref)) if wx else ()))
    b = np.median(np.array(bs), 0)
    if log: print("境目のばらつき（ミリ秒、中央値/90%）", *(int(np.percentile(np.abs(np.array(bs) - b), p) * 1000) for p in (50, 90)))
    return ph, b


level = lambda x: x / (np.sqrt(np.mean(x ** 2)) + 1e-9) * .08


def render(x, ph, b, voice=47, center=235., keep=1.0, log=False):
    """録音の高さ・強さ・間のまま、女性の声で合成（24kHz）。keep は抑揚の幅の倍率"""
    x = level(x); n = int(len(x) / SR * FPS); f = pitch(x)[:n]; f = np.pad(f, (0, n - len(f))); med = np.median(f[f > 0]); f = fill(f); g = np.exp(np.log(center) + (np.log(f) - np.log(med)) * keep); fr = frames(b, ph, n)
    if log: print(f"録音の中心 {med:.0f}Hz → {center:.0f}Hz（{12 * np.log2(center / med):+.1f}半音）、{len(ph)}音素、{n / FPS:.2f}秒")
    y = decode(x, g, fr, ph, voice); return y / (np.abs(y).max() + 1e-9) * .8


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("src"); ap.add_argument("text"); ap.add_argument("out"); ap.add_argument("--voice", type=int, default=47); ap.add_argument("--hz", type=float, default=235); ap.add_argument("--keep", type=float, default=1.0); ap.add_argument("--from", dest="a", type=float, default=0); ap.add_argument("--to", dest="z", type=float)
    o = ap.parse_args(); x, _ = librosa.load(o.src, sr=SR, mono=True, offset=o.a, duration=None if o.z is None else o.z - o.a)
    x = x.astype(np.float64); ph, b = timing(x, o.text, log=True); wavfile.write(o.out, SR, render(x, ph, b, o.voice, o.hz, o.keep, True).astype(np.float32))
