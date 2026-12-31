"""Render the whole episode; finished frames are kept, so a stopped run resumes where it left off.
Usage: render.py <work dir> <out.mp4> [percent=40] [samples=8] [fps=24] [jobs=4]"""
import os, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
H = os.path.dirname(os.path.abspath(__file__)); W, OUT = sys.argv[1:3]
PCT, SPP, FPS, JOBS = [int(a) for a in (sys.argv[3:] + ['40', '8', '24', '4'][len(sys.argv) - 3:])]
N = 14 * FPS; A = H + '/assets'; os.makedirs(W, exist_ok=True); t0 = time.time()
def run(*a): return subprocess.run([str(x) for x in a], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
def frame(i):
    f = f'{W}/f{i:04d}.png'; raw = f'{W}/raw{i:04d}.png'; tmp = f'{W}/tmp{i:04d}.png'
    if os.path.exists(f): return True
    for _ in range(2):
        r = run(sys.executable, H + '/scene.py', A, raw, i / FPS, PCT, SPP, 1)
        if os.path.exists(raw):
            c = run(sys.executable, H + '/compose.py', A, raw, tmp, i / FPS)
            if os.path.exists(tmp): os.replace(tmp, f); os.remove(raw); return True
            r = c
    print('FAILED', i, r.stdout[-400:], flush=True); return False
# every 8th frame first: a gap shows up early, and the time estimate covers every shot
order = sorted(range(N), key=lambda i: (i % 8 != 0, i)); done = 0
with ThreadPoolExecutor(JOBS) as ex:
    for ok in ex.map(frame, order):
        done += ok
        if done % 42 == 0: print(f'{done}/{N} {(time.time() - t0) / 60:.1f} min', flush=True)
if done < N: sys.exit(f'{N - done} frames missing')
L = max(2, round(.33 * FPS)); a = Image.open(f'{W}/f0000.png').convert('RGB'); os.makedirs(W + '/seq', exist_ok=True)  # last third of a second melts into frame 0
for i in range(N):
    im = Image.open(f'{W}/f{i:04d}.png').convert('RGB'); k = (i - (N - L) + 1) / (L + 1)
    (Image.blend(im, a, k * k * (3 - 2 * k)) if k > 0 else im).save(f'{W}/seq/{i:04d}.png')
run(sys.executable, H + '/audio.py', W + '/audio.wav')
r = run('ffmpeg', '-v', 'error', '-y', '-framerate', FPS, '-i', W + '/seq/%04d.png', '-i', W + '/audio.wav', '-vf', 'scale=1080:1920:flags=lanczos', '-c:v', 'libx264', '-crf', '16', '-preset', 'slow',
        '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-c:a', 'aac', '-b:a', '256k', '-movflags', '+faststart', '-t', 14, OUT)
print('done' if r.returncode == 0 else r.stdout, OUT, f'{(time.time() - t0) / 60:.1f} min')
