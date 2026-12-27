#!/usr/bin/env python3
"""編集画面の結果を、本番の画質と音質で書き出す。
  python3 editor/render.py EDIT.json CLIP_DIR SITE_DIR FRAMES VFX_DIR OUT.mp4
EDIT.json = 画面が保存した編集（db の edits/main、または「音を保存」の zip に入っている edit.json）。音は MP3 ではなく、切り分けた元の部品（clips.py の出力）から混ぜる。
FRAMES = 本編のコマ（film.py render の frames）  VFX_DIR = 差し替え用のコマ（editor/variants.py の出力）
"""
import json, os, subprocess, sys, tempfile
import numpy as np
from scipy.io import wavfile
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from synth import SR, N
import voice

ED, C, SITE, FR, VX, OUT = sys.argv[1:7]; d = json.load(open(ED, encoding="utf-8")); E = json.loads(d["json"]) if "json" in d else d; J = json.load(open(f"{SITE}/clips.json", encoding="utf-8")); CL = {c["id"]: c for c in J["clips"]}; RAW, X = {}, np.zeros((N, 2))
kin = lambda p, v: v == "base" if p == "v2" else v == p if p in ("v3", "v4") else v in ("base", p)
def raw(c):
    if c["key"] == "bgm" and c["v"] == "base": y = np.load(f"{C}/bgm.npy").astype(float); return y * .085 / np.sqrt((y ** 2).mean())
    if c["key"] == "bgm": y = np.load(f"{C}/bgm_v4.npy").astype(float); return y
    v = c["v"]; RAW.setdefault(v, (wavfile.read(f"{C}/{v}.wav")[1], {m["id"]: m for m in json.load(open(f"{C}/{v}.json", encoding="utf-8"))})); m = RAW[v][1][c["id"]]; return RAW[v][0][m["at"]:m["at"] + m["n"]] / 32767 * m["pk"]
for id_, cid, o, t, g, on in E["items"]:
    c = CL[cid]
    if not on or E["mute"].get(c["lane"]): continue
    y = raw(c) * (J["K"][E["pre"]] if kin(E["pre"], c["v"]) or c["key"] == "bgm" else J["K"]["v7" if c["v"] == "base" else c["v"]]) * 10 ** (g / 20); a = c["s"] + round((t - c["t"]) * SR); q = max(0, -a); y = y[q:]; a += q; n = min(len(y), N - a)
    if n > 0: X[a:a + n] += y[:n]
wav = OUT[:-4] + ".wav"; voice.master(wav, X, -14.0)                      # 画面と同じ仕上げに加えて、全体の大きさを -14 LUFS に揃え直す

V, SPAN = E["vfx"], dict(s1=(0, 69), p2=(112, 141), p3=(1011, 1036), s2=(562, 630), s3=(1226, 1350)); DEF = dict(s1="form", s2="burst", s3="drift"); k = lambda s: V[s]["k"] if V[s]["on"] else "none"; F = [f"{FR}/{i:05d}.jpg" for i in range(1350)]
for s, (a, b) in SPAN.items():
    n = "" if s[0] == "p" and V[s]["on"] else f"{s}_0_burst" if s[0] == "p" else "" if k(s) == DEF[s] and (s != "s1" or V["p1"]["on"]) else f"{s}_{int(bool(V['p1']['on'])) if s == 's1' else 1}_{k(s)}"
    if n: F[a:b] = [f"{VX}/{n}/{i:04d}.jpg" for i in range(b - a)]; print("映像の差し替え", n)
if "--audio" not in sys.argv:
    D = tempfile.mkdtemp(); [os.symlink(f, f"{D}/{i:05d}.jpg") for i, f in enumerate(F)]; missing = [f for f in F if not os.path.exists(f)]; assert not missing, missing[:3]
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", "30", "-i", f"{D}/%05d.jpg", "-i", wav, "-vf", "scale=out_color_matrix=bt709:out_range=tv", "-c:v", "libx264", "-preset", "medium", "-crf", "23", "-maxrate", "9M", "-bufsize", "18M", "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-c:a", "aac", "-b:a", "256k", "-t", "45", "-movflags", "+faststart", OUT], check=True); print(OUT, os.path.getsize(OUT) // 1000, "KB")
