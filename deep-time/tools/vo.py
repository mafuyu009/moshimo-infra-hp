"""English narration with Kokoro (local, no key). Usage: vo.py MODEL_DIR OUT_DIR"""
import sys, json, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
m, out = sys.argv[1], sys.argv[2]
k = Kokoro(f"{m}/kokoro-v1.0.onnx", f"{m}/voices-v1.0.bin")
LINES = [("a","Sixty-six million years ago,",.95),("b","one rock came too close.",.92),("c","It ended their world.",.95),("d","It began ours.",.88)]
info = {}
for v in (sys.argv[3:] or ["bm_george"]):
    for key, text, sp in LINES:
        x, sr = k.create(text, voice=v, speed=sp, lang="en-gb" if v[0]=="b" else "en-us")
        on = np.where(np.abs(x) > .01)[0]; x = x[max(0,on[0]-240):on[-1]+1200]
        sf.write(f"{out}/{v}_{key}.wav", x, sr); info[f"{v}_{key}"] = round(len(x)/sr,3)
print(json.dumps(info, indent=0))
