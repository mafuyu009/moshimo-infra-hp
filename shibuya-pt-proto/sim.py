#!/usr/bin/env python3
"""渋谷の粒子化VJ: 合成した街で「波面で剥がれて約2秒で戻る」挙動を確かめる試作。

実データ(PLATEAU/OSM/国土地理院)は使っていない。建物は乱数で置いた箱、地形は式で作った
お椀。形の再現ではなく、波・粒・ビート同期・見え方の検証だけが目的。
依存: numpy, Pillow, ffmpeg。GPU・Blender不要(CPUのみ)。

使い方:
  python3 sim.py still  --t 6.2 --out still.png       # 1枚だけ
  python3 sim.py metrics                              # 粒の剥がれ・戻りの数値
  python3 sim.py render --out-dir out --seconds 15    # 連番PNG + mp4
"""
import argparse
import json
import math
import os
import subprocess
import sys
import time

import numpy as np
from PIL import Image, ImageFilter

W, H, FPS = 540, 960, 24
WHITE = np.array([0.90, 0.94, 1.00], np.float32)
AMBER = np.array([1.00, 0.706, 0.329], np.float32)  # #ffb454
TAU_MAX = 3.4          # 波が通ってからこの秒数を過ぎた粒は影響ゼロ扱い
HERE = os.path.dirname(os.path.abspath(__file__))
BEATS_JSON = os.path.join(HERE, "..", "ring-reel", "beats.json")
AUDIO = os.path.join(HERE, "..", "ring-reel", "audio", "mix.wav")


# ----------------------------------------------------------------- city
def terrain(x, y):
    """渋谷の谷を模した式の地形(m)。中心が低く、周囲が上がる。"""
    r = np.hypot(x, y)
    return (24.0 * (r / 420.0) ** 1.5
            + 5.0 * np.sin(x / 75.0) * np.cos(y / 95.0)
            + 2.5 * np.sin((x + y) / 40.0))


def build_boxes(rng):
    roads = [(15, 26), (80, 18), (150, 22), (215, 30), (300, 20)]  # (角度deg, 幅m): スクランブルから5方向
    plaza_r = 40.0
    lot = 34.0
    boxes = []
    for gx in range(-14, 15):
        for gy in range(-14, 15):
            cx = gx * lot + rng.uniform(-4, 4)
            cy = gy * lot + rng.uniform(-4, 4)
            w = rng.uniform(lot - 16, lot - 6)
            d = rng.uniform(lot - 16, lot - 6)
            r = math.hypot(cx, cy)
            half = max(w, d) / 2
            if r < plaza_r + half or r > 430:
                continue
            blocked = False
            for a, rw in roads:
                dx, dy = math.cos(math.radians(a)), math.sin(math.radians(a))
                if cx * dx + cy * dy > 0 and abs(-cx * dy + cy * dx) < rw / 2 + half * 0.9:
                    blocked = True
                    break
            if blocked:
                continue
            base = 14 + rng.gamma(2.0, 14.0)
            base *= 1.0 + 0.8 * math.exp(-r / 160.0)
            boxes.append((cx, cy, w, d, min(base, 120.0)))
    # 目印の高層(位置も高さも架空)
    for (lx, ly, lw, ld, lh) in [(100, -120, 40, 46, 230), (-120, 95, 36, 36, 150)]:
        boxes = [b for b in boxes if math.hypot(b[0] - lx, b[1] - ly) > 55]
        boxes.append((lx, ly, lw, ld, lh))
    return boxes


class Sim:
    def __init__(self, seed=7, dens_wall=0.11, dens_roof=0.16, dens_edge=0.45):
        rng = np.random.default_rng(seed)
        boxes = build_boxes(rng)
        P, N2, K, B = [], [], [], []   # 位置, 壁法線xy, 種類(0壁 1屋根 2稜線 3等高線 4横断歩道), 基本の明るさ

        def add(pos, nrm, kind, bright):
            P.append(pos.astype(np.float32))
            N2.append(nrm.astype(np.float32))
            K.append(np.full(len(pos), kind, np.int8))
            B.append(np.full(len(pos), bright, np.float32))

        for (cx, cy, w, d, h) in boxes:
            z0 = float(terrain(cx, cy)) - 4.0
            nf = max(2, int(h / 3.6))
            for wall, (L, nx, ny) in enumerate([(w, 0, -1), (w, 0, 1), (d, -1, 0), (d, 1, 0)]):
                n = int(dens_wall * L * h)
                if n <= 0:
                    continue
                u = rng.random(n)
                v = rng.random(n)
                snap = rng.random(n) < 0.55                      # 55%は階の高さに揃えて横の筋にする
                v = np.where(snap, np.round(v * nf) / nf, v)
                if wall < 2:
                    x = cx - w / 2 + u * w
                    y = np.full(n, cy + (d / 2 if wall else -d / 2))
                else:
                    x = np.full(n, cx + (w / 2 if wall == 3 else -w / 2))
                    y = cy - d / 2 + u * d
                add(np.stack([x, y, z0 + v * h], 1), np.tile([nx, ny], (n, 1)), 0, 0.30)
            n = int(dens_roof * w * d)
            add(np.stack([cx - w / 2 + rng.random(n) * w, cy - d / 2 + rng.random(n) * d,
                          np.full(n, z0 + h)], 1), np.zeros((n, 2)), 1, 0.45)
            for sx in (-1, 1):                                    # 縦の稜線
                for sy in (-1, 1):
                    n = int(dens_edge * h)
                    add(np.stack([np.full(n, cx + sx * w / 2), np.full(n, cy + sy * d / 2),
                                  z0 + rng.random(n) * h], 1), np.zeros((n, 2)), 2, 0.85)
            n = int(dens_edge * (w + d))                          # 屋上の縁
            t = rng.random(n)
            side = rng.integers(0, 4, n)
            ex = np.where(side < 2, cx - w / 2 + t * w, cx + np.where(side == 2, -w / 2, w / 2))
            ey = np.where(side < 2, cy + np.where(side == 0, -d / 2, d / 2), cy - d / 2 + t * d)
            add(np.stack([ex, ey, np.full(n, z0 + h)], 1), np.zeros((n, 2)), 2, 0.85)

        # 等高線(5mごと)。国土地理院の標高タイル由来の線を想定した代役
        m = 520000
        ang = rng.random(m) * 2 * np.pi
        rad = 440 * np.sqrt(rng.random(m))
        gx, gy = rad * np.cos(ang), rad * np.sin(ang)
        gz = terrain(gx, gy)
        keep = (np.mod(gz, 5.0) < 0.28)
        add(np.stack([gx[keep], gy[keep], gz[keep]], 1), np.zeros((int(keep.sum()), 2)), 3, 0.16)

        # スクランブル交差点の横断歩道(白い縞)
        stripes = []
        for sgn in (-1, 1):                                       # 4辺の縞(交差点を囲む)
            for k in range(-4, 5):
                n = 70
                stripes.append(np.stack([np.full(n, sgn * 38.0), np.full(n, k * 5.0), np.zeros(n)], 1))
                stripes.append(np.stack([np.full(n, k * 5.0), np.full(n, sgn * 38.0), np.zeros(n)], 1))
        for sgn in (-1, 1):                                       # 斜め横断
            n = 160
            s = np.linspace(-34, 34, n)
            stripes.append(np.stack([s, sgn * s, np.zeros(n)], 1))
        st = np.concatenate(stripes)
        st[:, 2] = terrain(st[:, 0], st[:, 1]) + 0.2
        add(st, np.zeros((len(st), 2)), 4, 0.9)

        pos = np.concatenate(P)
        nrm = np.concatenate(N2)
        kind = np.concatenate(K)
        bright = np.concatenate(B)
        # 原点(スクランブル)からの水平距離で整列 → 波が通る範囲を連続スライスで取れる
        d = np.hypot(pos[:, 0], pos[:, 1])
        order = np.argsort(d, kind="stable")
        self.pos = pos[order]
        self.nrm = nrm[order]
        self.kind = kind[order]
        self.bright = bright[order]
        self.d = d[order].astype(np.float32)
        self.N = len(self.d)
        r = np.maximum(self.d, 1e-3)[:, None]
        rad2 = self.pos[:, :2] / r
        tang = np.stack([-rad2[:, 1], rad2[:, 0]], 1)
        s = (rng.random(self.N).astype(np.float32) * 0.7 + 0.3) * np.where(rng.random(self.N) < 0.5, -1, 1)
        dirs = np.zeros((self.N, 3), np.float32)
        dirs[:, :2] = rad2 * 0.55 + tang * s[:, None] * 0.5   # 外向き + 横流れ(帯状に見せる)
        dirs[:, 2] = 0.75                                     # 上向き
        self.dirs = dirs
        self.h0 = rng.random(self.N).astype(np.float32)
        self.amp = (0.4 + 0.6 * rng.random(self.N)).astype(np.float32)
        self.delay = (0.10 * rng.random(self.N)).astype(np.float32)
        self.boxes = boxes
        self.waves = []

    # -------------------------------------------------- beats -> waves
    def load_waves(self, beats_json=BEATS_JSON):
        b = json.load(open(beats_json))
        beats = b["beats"]
        main_from = next(s["beat"] for s in b["sections"] if s["name"] == "main")
        end_from = next(s["beat"] for s in b["sections"] if s["name"] == "end")
        waves = []
        for i, t in enumerate(beats):
            if t < 0:
                t = 0.0
            if i < main_from:                       # イントロ: 小節頭だけ静かな波
                if i % 4 == 0:
                    waves.append(dict(t=t, kind="soft", c=220, A=10, p=0.05, tau0=0.30, glow=0.55, gain=0.7))
                continue
            if i >= end_from:                       # 終わり: 小節頭だけ
                if i % 4 == 0:
                    waves.append(dict(t=t, kind="soft", c=220, A=10, p=0.05, tau0=0.30, glow=0.55, gain=0.7))
                continue
            if i % 4 == 0:                          # 小節頭 = 大きな波(白)
                waves.append(dict(t=t, kind="big", c=330, A=55, p=0.14, tau0=0.22, glow=0.50, gain=1.6))
            else:                                   # キック = 小さな波(白)
                waves.append(dict(t=t, kind="kick", c=240, A=16, p=0.045, tau0=0.20, glow=0.30, gain=0.8))
            if i % 4 in (1, 3):                     # クラップ = 細い琥珀の波
                waves.append(dict(t=t, kind="clap", c=400, A=9, p=0.03, tau0=0.16, glow=0.22, gain=1.4))
        for k, w in enumerate(waves):
            hk = (self.h0 + np.float32(k * 0.6180339887)) % 1.0
            w["mask"] = hk < w["p"]
        self.waves = waves

    # -------------------------------------------------- 1時刻ぶんの状態
    def state(self, t, wave_filter=None):
        disp = np.zeros((self.N, 3), np.float32)
        lightW = np.zeros(self.N, np.float32)
        lightA = np.zeros(self.N, np.float32)
        gmax = np.zeros(self.N, np.float32)
        for w in self.waves:
            if wave_filter and not wave_filter(w):
                continue
            dt = t - w["t"]
            if dt <= 0:
                continue
            c = w["c"]
            lo = int(np.searchsorted(self.d, c * (dt - TAU_MAX) - c * 0.1))
            hi = int(np.searchsorted(self.d, c * dt))
            if hi <= lo:
                continue
            tau = dt - self.d[lo:hi] / c - self.delay[lo:hi]
            ok = tau > 0
            glow = np.where(ok, np.exp(-np.maximum(tau, 0) / w["glow"]), 0).astype(np.float32) * w["gain"]
            if w["kind"] == "clap":
                lightA[lo:hi] += glow
            else:
                lightW[lo:hi] += glow
            ii = np.nonzero(ok & w["mask"][lo:hi])[0]
            if len(ii) == 0:
                continue
            x = tau[ii] / w["tau0"]
            g = (x * np.exp(1 - x)).astype(np.float32)           # 0→1(ピーク)→約2秒でほぼ0
            jj = lo + ii
            disp[jj] += (w["A"] * g * self.amp[jj])[:, None] * self.dirs[jj]
            gmax[jj] = np.maximum(gmax[jj], g)
        return disp, lightW, lightA, gmax

    def flash(self, t):
        """拍の頭で画面全体を一瞬だけ明るくする(波が遠くに届く前でも、拍が目に入るように)。"""
        g = {"big": 0.60, "kick": 0.28, "soft": 0.18, "clap": 0.10}
        f = 0.0
        for w in self.waves:
            dt = t - w["t"]
            if 0 <= dt < 0.6:
                f += g[w["kind"]] * math.exp(-dt / 0.09)
        return f

    # -------------------------------------------------- camera
    @staticmethod
    def camera(t, dur, t_downbeats):
        k = t / max(dur, 1e-6)
        az = math.radians(205 + 26 * k)
        el = math.radians(47 - 7 * k)
        dist = 780 - 150 * k
        for tb in t_downbeats:                                # 小節頭で軽く寄る
            dt = t - tb
            if 0 <= dt < 0.6:
                dist *= 1 - 0.035 * math.exp(-dt / 0.18)
        tgt = np.array([0.0, 0.0, 20.0], np.float32)
        eye = tgt + dist * np.array([math.cos(el) * math.cos(az), math.cos(el) * math.sin(az), math.sin(el)], np.float32)
        f = tgt - eye
        f /= np.linalg.norm(f)
        r = np.cross(f, [0, 0, 1])
        r /= np.linalg.norm(r)
        u = np.cross(r, f)
        return eye, f, r, u

    # -------------------------------------------------- render
    def render_linear(self, t, dur, downbeats, occlude=True, cell=3):
        disp, lw, la, gm = self.state(t)
        P = self.pos + disp
        eye, f, r, u = self.camera(t, dur, downbeats)
        rel = P - eye
        zc = rel @ f
        xc = rel @ r
        yc = rel @ u
        fpx = (H / 2) / math.tan(math.radians(24.0))
        ok = zc > 5.0
        # 背面の壁を捨てる(箱の裏側が透けて見えるのを防ぐ)
        facing = (self.nrm[:, 0] * (eye[0] - self.pos[:, 0]) + self.nrm[:, 1] * (eye[1] - self.pos[:, 1])) >= 0
        wall = self.kind == 0
        ok &= ~(wall & ~facing)
        sx = W / 2 + fpx * xc / np.where(ok, zc, 1)
        sy = H / 2 - fpx * yc / np.where(ok, zc, 1)
        ok &= (sx > 1) & (sx < W - 2) & (sy > 1) & (sy < H - 2)
        idx_all = np.nonzero(ok)[0]
        sx, sy, zc = sx[idx_all], sy[idx_all], zc[idx_all]
        if occlude:                                           # 粗いZバッファ: 手前の建物の後ろにある粒は描かない
            cw = (W + cell - 1) // cell
            ch = (H + cell - 1) // cell
            cid = (sy // cell).astype(np.int64) * cw + (sx // cell).astype(np.int64)
            order = np.argsort(cid, kind="stable")
            cs = cid[order]
            starts = np.flatnonzero(np.r_[True, cs[1:] != cs[:-1]])
            zmin_cell = np.full(cw * ch, np.inf, np.float32)
            zmin_cell[cs[starts]] = np.minimum.reduceat(zc[order], starts)
            keep = zc <= zmin_cell[cid] * 1.05 + 6.0
            idx_all, sx, sy, zc = idx_all[keep], sx[keep], sy[keep], zc[keep]
        # 色
        L = 1.0 + 3.2 * lw[idx_all]
        base = self.bright[idx_all] * (1.0 + 3.2 * gm[idx_all])
        depth = np.clip((520.0 / zc) ** 0.75, 0.35, 1.8)
        wgt = (base * depth).astype(np.float32)
        col = (WHITE[None, :] * (wgt * L)[:, None]
               + AMBER[None, :] * (wgt * (1.0 + 0.0) * (3.0 * la[idx_all]))[:, None]
               + AMBER[None, :] * (wgt * 0.0)[:, None])
        # バイリニアスプラット(サブピクセルで滑らかに動く)
        x0 = np.floor(sx).astype(np.int64)
        y0 = np.floor(sy).astype(np.int64)
        fx = (sx - x0).astype(np.float32)
        fy = (sy - y0).astype(np.float32)
        img = np.zeros((H * W, 3), np.float32)
        for dx, dy, wt in ((0, 0, (1 - fx) * (1 - fy)), (1, 0, fx * (1 - fy)),
                           (0, 1, (1 - fx) * fy), (1, 1, fx * fy)):
            ii = (y0 + dy) * W + (x0 + dx)
            for ch_i in range(3):
                img[:, ch_i] += np.bincount(ii, weights=col[:, ch_i] * wt, minlength=H * W).astype(np.float32)
        return img.reshape(H, W, 3) * (1.0 + self.flash(t))


def background():
    y = np.linspace(0, 1, H, dtype=np.float32)[:, None, None]
    top = np.array([4, 6, 12], np.float32) / 255
    bot = np.array([13, 19, 32], np.float32) / 255
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    vig = 1 - 0.55 * (((xx - W / 2) / (W * 0.8)) ** 2 + ((yy - H * 0.5) / (H * 0.75)) ** 2)
    bg = (top * (1 - y) + bot * y) * np.clip(vig, 0.3, 1.0)[:, :, None]
    return bg.astype(np.float32)


BG = None


def finish(lin, frame_no, exposure=0.55, seed=0):
    """リニア加算画像 → トーンマップ → ブルーム → グレイン → 8bit。"""
    global BG
    if BG is None:
        BG = background()
    tm = 1.0 - np.exp(-exposure * lin)
    img8 = np.clip((tm + BG) * 255, 0, 255).astype(np.uint8)
    base = Image.fromarray(img8)
    out = np.asarray(base, np.float32)
    for rad, wt in ((2.0, 0.55), (7.0, 0.55), (20.0, 0.45)):
        bl = np.asarray(base.filter(ImageFilter.GaussianBlur(rad)), np.float32)
        out = out + wt * bl * (bl / 255.0)                 # 明るい所だけ強く滲む
    rng = np.random.default_rng(seed * 100003 + frame_no)
    out = out + rng.normal(0, 1.1, out.shape).astype(np.float32)
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8))


def make(args):
    sim = Sim()
    sim.load_waves()
    b = json.load(open(BEATS_JSON))
    downbeats = [max(0.0, t) for t in b["downbeats"]]
    return sim, downbeats, float(b["duration"])


def render_frame(sim, t, dur, downbeats, frame_no, sub=1, shutter=0.5):
    acc = None
    for s in range(sub):
        ts = t + ((s + 0.5) / sub - 0.5) * shutter / FPS if sub > 1 else t
        lin = sim.render_linear(max(ts, 0.0), dur, downbeats)
        acc = lin if acc is None else acc + lin
    return finish(acc / sub, frame_no)


def cmd_still(a):
    sim, db, dur = make(a)
    print(f"grains={sim.N:,} boxes={len(sim.boxes)} waves={len(sim.waves)}")
    t0 = time.time()
    img = render_frame(sim, a.t, dur, db, int(a.t * FPS), sub=a.sub)
    print(f"render {time.time() - t0:.2f}s")
    img.save(a.out)


def cmd_metrics(a):
    sim, db, dur = make(a)
    print(f"grains={sim.N:,}  boxes={len(sim.boxes)}  waves={len(sim.waves)}  (合成データ)")
    # 1) 1発の大波だけを単独で: 波面が通ってからの経過時間ごとの変位(参加粒の中央値/最大)
    big = [w for w in sim.waves if w["kind"] == "big"][0]
    print("\n[単独の大波] 波面通過からの経過秒 → 参加粒の変位(m)  ※A=%.0fm" % big["A"])
    only = lambda w: w is big
    for tau_probe in (0.1, 0.25, 0.5, 1.0, 1.5, 2.0, 2.5, 3.0):
        # d≈150mの粒に波面が着いた時刻 + tau_probe
        t = big["t"] + 150.0 / big["c"] + tau_probe
        disp, *_ = sim.state(t, wave_filter=only)
        mag = np.linalg.norm(disp, axis=1)
        sel = (np.abs(sim.d - 150) < 12) & big["mask"]
        print(f"  +{tau_probe:>4.2f}s  median {np.median(mag[sel]):6.2f} m   max {mag[sel].max():6.2f} m   >1m: {(mag[sel] > 1).mean() * 100:5.1f}%")
    # 2) 全ビートを重ねた時: 同時に大きく浮いている粒の割合(画面外も含む全粒)
    print("\n[全ビート重ね] 同時に2m以上浮いている粒の割合")
    fr = []
    for t in np.arange(0, dur, 0.25):
        disp, *_ = sim.state(float(t))
        fr.append((np.linalg.norm(disp, axis=1) > 2.0).mean() * 100)
    fr = np.array(fr)
    print(f"  平均 {fr.mean():.1f}%  最大 {fr.max():.1f}%  最小 {fr.min():.1f}%")
    # 3) 画面に出る粒の数
    eye = Sim.camera(6.0, dur, db)[0]
    print(f"\ncamera eye @6s = {np.round(eye, 0)}")


def cmd_render(a):
    sim, db, dur = make(a)
    dur = min(dur, a.seconds)
    n = int(round(dur * FPS))
    os.makedirs(a.out_dir, exist_ok=True)
    frames = os.path.join(a.out_dir, "frames")
    os.makedirs(frames, exist_ok=True)
    print(f"grains={sim.N:,} frames={n} sub={a.sub}")
    t_start = time.time()
    for i in range(a.start, n):
        t = i / FPS
        render_frame(sim, t, dur, db, i, sub=a.sub).save(os.path.join(frames, f"f{i:04d}.png"), compress_level=1)
        if i % 24 == 0:
            el = time.time() - t_start
            print(f"  frame {i}/{n}  {el / (i - a.start + 1):.2f}s/frame", flush=True)
    mp4 = os.path.join(a.out_dir, "shibuya_pt_proto.mp4")
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", os.path.join(frames, "f%04d.png")]
    if os.path.exists(AUDIO) and not a.silent:
        cmd += ["-i", AUDIO, "-t", f"{dur:.3f}", "-c:a", "aac", "-b:a", "160k"]
    cmd += ["-c:v", "libx264", "-crf", "17", "-pix_fmt", "yuv420p", "-colorspace", "bt709",
            "-color_primaries", "bt709", "-color_trc", "bt709", "-movflags", "+faststart", mp4]
    subprocess.run(cmd, check=True)
    print("wrote", mp4)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    sp = ap.add_subparsers(dest="cmd", required=True)
    s = sp.add_parser("still")
    s.add_argument("--t", type=float, default=6.2)
    s.add_argument("--out", default="still.png")
    s.add_argument("--sub", type=int, default=1)
    s.set_defaults(fn=cmd_still)
    s = sp.add_parser("metrics")
    s.set_defaults(fn=cmd_metrics)
    s = sp.add_parser("render")
    s.add_argument("--out-dir", default="out")
    s.add_argument("--seconds", type=float, default=15.0)
    s.add_argument("--sub", type=int, default=1)
    s.add_argument("--start", type=int, default=0)
    s.add_argument("--silent", action="store_true")
    s.set_defaults(fn=cmd_render)
    a = ap.parse_args()
    a.fn(a)
