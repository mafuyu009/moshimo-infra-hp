"""Reads narration.json aloud with an offline voice model, one file per line.
Usage: voice.py <kokoro model dir> <out dir> [speaker id] [speed] [depth]     pip install sherpa-onnx
The model is sherpa-onnx's kokoro-multi-lang-v1_0 (Apache 2.0). A line that would overrun its slot is read again, faster."""
import json, os, sys, tempfile, wave
import numpy as np, sherpa_onnx
HERE = os.path.dirname(os.path.abspath(__file__)); M, OUT = sys.argv[1:3]; SID = int(sys.argv[3]) if len(sys.argv) > 3 else 16; SPEED = float(sys.argv[4]) if len(sys.argv) > 4 else 1.0
DEPTH = float(sys.argv[5]) if len(sys.argv) > 5 else 1.0      # below 1 the take plays back slower and deeper
N = json.load(open(f'{HERE}/narration.json')); os.makedirs(OUT, exist_ok=True)
base = 'gb' if 20 <= SID <= 27 else 'us'; lex = open(f'{M}/lexicon-{base}-en.txt', encoding='utf8').read().splitlines()
own = N['lexicon'] if base == 'us' else {k: v.replace('O', 'Q') for k, v in N['lexicon'].items()}
f = tempfile.NamedTemporaryFile('w', suffix='.txt', delete=False, encoding='utf8'); f.write('\n'.join([f'{k} {v}' for k, v in own.items()] + [l for l in lex if l.split(' ', 1)[0] not in own]) + '\n'); f.close()
tts = sherpa_onnx.OfflineTts(sherpa_onnx.OfflineTtsConfig(model=sherpa_onnx.OfflineTtsModelConfig(num_threads=int(os.environ.get("THREADS", 4)), kokoro=sherpa_onnx.OfflineTtsKokoroModelConfig(model=f'{M}/model.onnx', voices=f'{M}/voices.bin', tokens=f'{M}/tokens.txt', lexicon=f.name, data_dir=f'{M}/espeak-ng-data', dict_dir=f'{M}/dict'))))
def read(text, speed):
    a = tts.generate(text, sid=SID, speed=speed); x = np.array(a.samples, np.float32); loud = np.flatnonzero(np.abs(x) > .012 * np.abs(x).max() + 1e-4); r = int(a.sample_rate * DEPTH)
    return x[max(0, loud[0] - int(.01 * r)):loud[-1] + int(.06 * r)], r
for i, l in enumerate(N['lines']):
    room = l['by'] - l['at']; v = SPEED; x, r = read(l['text'], v)
    while len(x) / r > room and v < 1.3: v = min(1.3, v * max(1.02, len(x) / r / room)); x, r = read(l['text'], v)
    w = wave.open(f'{OUT}/{i:02d}.wav', 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(r); w.writeframes((x / np.abs(x).max() * .9 * 32767).astype('<i2').tobytes()); w.close()
    print(f"{i:02d} {len(x) / r:.2f}s of {room:.2f}s  x{v:.2f}{'  OVER' if len(x) / r > room else ''}  {l['text']}", flush=True)
os.unlink(f.name)
