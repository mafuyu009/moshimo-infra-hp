#!/usr/bin/env python3
"""映像効果の差し替え素材: 枠ごとに、写真のあり/なしと粒子の種類を変えて描く。残りの絵は本編と同じ。
  python3 editor/variants.py VFX_DIR   （907コマ、約3分）
"""
import sys, os, json, time
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import film as f
from multiprocessing import Pool
OUT = sys.argv[1]; L0 = json.loads(json.dumps(f.D["look"])); B = {"s1": .75, "s2": 40, "s3": 87.2}
SP = {"s1": (0, 69), "p2": (112, 141), "p3": (1011, 1036), "s2": (562, 630), "s3": (1226, 1350)}      # 開始コマ, 終わりコマ
J = [("s1", ph, g) for ph in (1, 0) for g in ("form", "burst", "none") if not (ph and g == "form")] + [("p2", 0, "burst"), ("p3", 0, "burst"), ("s2", 1, "form"), ("s2", 1, "none"), ("s3", 1, "form"), ("s3", 1, "burst"), ("s3", 1, "none")]
def one(a):
    slot, ph, g, i, p = a; L = json.loads(json.dumps(L0)); n = dict(s1=0, p2=1, p3=2).get(slot)
    if not ph: L["photos"].pop(n)
    if slot[0] == "s":
        k = int(slot[1]) - 1; L["grains"].pop(k)
        if g != "none": L["grains"].insert(k, {"kind": g, "beat": B[slot]})
    f.D["look"] = L; f.frame(i).save(p, quality=95, subsampling=0)
if __name__ == "__main__":
    T = []
    for s, ph, g in J:
        d = f"{OUT}/{s}_{ph}_{g}"; os.makedirs(d, exist_ok=True); T += [(s, ph, g, i, f"{d}/{i - SP[s][0]:04d}.jpg") for i in range(*SP[s])]
    t0 = time.time()
    with Pool(3) as p:
        for q, _ in enumerate(p.imap_unordered(one, T, chunksize=4)):
            if q % 100 == 99: print(q + 1, len(T), f"{time.time() - t0:.0f}s", flush=True)
    print("done", len(T), f"{time.time() - t0:.0f}s", flush=True)
