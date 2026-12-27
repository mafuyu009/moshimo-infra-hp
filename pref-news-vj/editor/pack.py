#!/usr/bin/env python3
"""clips.py の部品と動画を、編集画面が読む形にまとめる。
  python3 editor/pack.py CLIP_DIR SITE_DIR MIX_ROOT   （MIX_ROOT/mix3 … mix7 に、各版の完成音 mix_novoice.wav）
音は版ごとに1本のMP3。先頭の目印（1点だけの鋭い音）を画面側で探し、MP3で生じる位置のずれを標本単位で打ち消す。
"""
import json, os, subprocess, sys
import numpy as np
from scipy.io import wavfile
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from synth import *
import voice

C, SITE, MR = sys.argv[1:4]; os.makedirs(SITE, exist_ok=True); rd = lambda p: wavfile.read(p)[1]; bg = np.load(f"{C}/bgm.npy").astype(float); bg *= .085 / np.sqrt((bg ** 2).mean())
def yield_to(bg, se, depth):                                              # v4 だけの処理（効果音の瞬間に BGM を引かせる）。2feb705 の voice.py から
    m = lambda x, tc: np.sqrt(sosfilt(butter(1, 1 / (2 * np.pi * tc) / (SR / 2), output="sos"), (np.stack([flt(x[:, c], (80, 1200), "band") for c in range(2)]) ** 2).mean(0)).clip(1e-12))
    d = 20 * np.log10(m(se, .045) / m(bg, .40)); g = np.clip((d + 6) / 12, 0, 1) * depth; k = int(.030 * SR); g = np.concatenate([g[k // 2:], np.zeros(k // 2)])
    b = np.stack([flt(bg[:, c], (80, 1200), "band", 1) for c in range(2)], 1); return bg + b * (10 ** (-g / 20) - 1)[:, None]
S_ = {v: np.load(f"{C}/{v}_sum.npy").astype(float) for v in ("base", "v3", "v4", "v5", "v6", "v7")}; BG = {v: bg for v in ("v2", "v3", "v5", "v6", "v7")}; BG["v4"] = yield_to(bg, S_["v4"], 5); np.save(f"{C}/bgm_v4.npy", BG["v4"].astype(np.float32))
full = {v: BG[v] + (S_["base"] + (S_[v] if v != "v2" else 0) if v not in ("v3", "v4") else S_[v]) for v in BG}; K, chk = {}, {}
for v, x in full.items():                                                 # 完成音にするときの倍率。山を抑えた所を避けて比べる
    p = f"{MR}/mix{v[1]}/mix_novoice.wav"
    if v == "v2": p = f"{C}/v2_final.wav"; voice.master(p, x.copy(), -14.0)
    y = rd(p) / 32767.0; y = y[: len(x)]; a = np.abs(x).max(1); s = (a > .02) & (a < np.quantile(a, .9)); r = (x[s] * y[s]).sum(1) / (x[s] ** 2).sum(1); K[v] = float(np.quantile(r, .8)); z = voice.limit(x * K[v]); chk[v] = round(20 * np.log10(np.sqrt(((z - y) ** 2).mean() / (y ** 2).mean())))
print("倍率", {k: round(v, 3) for k, v in K.items()}, "| 完成音との差(dB)", chk)


GAP, HEAD, LONG, out, files = 1200, 9600, 150 * SR, [], {}
def flush(v, P):                                                          # 1本150秒までに分ける（画面は必要な本だけ読む）
    f = f"snd_{v}_{sum(k.startswith(f'snd_{v}_') for k in files)}.mp3"; w = f"{C}/{f}.wav"; wavfile.write(w, SR, np.concatenate(P)); files[f] = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-i", w, "-c:a", "libmp3lame", "-q:a", "1", f"{SITE}/{f}"])
def head(): h = np.zeros((HEAD, 2), np.int16); h[4800] = 30000; return [h]
for v in ("base", "v3", "v4", "v5", "v6", "v7"):
    M = json.load(open(f"{C}/{v}.json", encoding="utf-8")); X = rd(f"{C}/{v}.wav"); P, pos = head(), HEAD
    for name, y in ([("BGM", bg)] if v == "base" else [("BGM（v4: 効果音で引く版）", BG["v4"])] if v == "v4" else []):
        pk = float(np.abs(y).max()); M.insert(0, dict(id=f"{v}.bgm", lane="bgm", name=name, key="bgm", t=0, s=0, n=len(y), body=45, pk=pk, w=[int(round(99 * min(1, float(np.abs(y[k:k + 4800]).max()) / pk))) for k in range(0, len(y), 4800)], raw=y))
    for m in M:
        y = np.round(m.pop("raw") / m["pk"] * 26000).astype(np.int16) if "raw" in m else np.round(X[m["at"]:m["at"] + m["n"]] * (26000 / 32767)).astype(np.int16)
        if pos > HEAD and pos + len(y) > LONG: flush(v, P); P, pos = head(), HEAD
        m.update(at=pos, pk=round(m["pk"] * 32767 / 26000, 6), v=v, f=f"snd_{v}_{sum(k.startswith(f'snd_{v}_') for k in files)}.mp3"); P += [y, np.zeros((GAP, 2), np.int16)]; pos += len(y) + GAP; out.append(m)
    flush(v, P)
for f, q in files.items(): assert q.wait() == 0; os.remove(f"{C}/{f}.wav")
size = {f: os.path.getsize(f"{SITE}/{f}") for f in sorted(os.listdir(SITE)) if f.endswith((".mp3", ".mp4"))}; print({f: round(n / 1e6, 1) for f, n in size.items()}, "計", round(sum(size.values()) / 1e6), "MB 部品", len(out))
cap = [dict(t=l["start"], e=l["limit"], who="SYSTEM" if l["id"][-1] == "F" else "ANALYST", tx=l["say"]) for l in VO]
json.dump(dict(size=size, K=K, clips=out, cap=cap, scenes=[[k, at(a), at(b)] for k, (a, b) in SC.items()], beat=BEAT), open(f"{SITE}/clips.json", "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":")); print("clips.json", os.path.getsize(f"{SITE}/clips.json") // 1000, "KB")
