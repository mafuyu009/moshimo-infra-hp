#!/usr/bin/env python3
"""これまでの版（v2〜v7）の効果音を、音1つずつの部品に切り分ける。編集画面（index.html）の素材になる。
  python3 editor/clips.py VER OUT_DIR   VER = base | v3 | v4 | v5 | v6 | v7   （base = v2 の土台とBGM）
音を作るスクリプトをその版のまま実行し、音を置く命令（Bus.add）を横取りして「どの命令が、いつ置いた音か」を記録する。残響なども足し算なので、部品を全部足すと元の音に戻る（最後に差を測る）。
出力: VER.wav（部品を隙間なく並べた1本、16bit）と VER.json（部品の名前・位置・大きさ）
"""
import json, os, re, subprocess, sys, tempfile
import numpy as np
from functools import lru_cache
from scipy.io import wavfile
from scipy.signal import oaconvolve

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, HERE)
import synth
from synth import SR, N, TAIL, flt, BEAT, SC, at

VER, OUT = sys.argv[1:3]; GIT = dict(v3="99fdc6d", v4="2feb705", v5="e4dc71d", v6="df120af", v7="527c70f", base="527c70f"); FILE = "score.py" if VER in ("base", "v3", "v4") else "sfx_add.py"
REC, LAYER, MASTER = [], ["base"], {}


class Bus(synth.Bus):
    """置かれた音を、置いた命令ごとに覚えておく"""
    def add(self, s, t, g=1.0, pan=0.0):
        i = int(round(t * SR))
        if i >= len(self.x): return
        if i < 0: s = s[-i:]; i = 0
        a = (pan + 1) * np.pi / 4; s = np.asarray(s)[: len(self.x) - i] * g; self.put(i, np.stack([s * np.cos(a), s * np.sin(a)], 1) * 1.414)
    def raw(self, i, ch, y): z = np.zeros((len(y), 2)); z[:, ch] = y; self.put(i, z)
    def put(self, i, y):
        self.x[i:i + len(y)] += y; f, top = sys._getframe(1), None
        while f and f.f_code.co_filename != "<gen>": f = f.f_back
        while f and f.f_code.co_name != "<module>":
            if f.f_code.co_filename == "<gen>" and f.f_code.co_name not in ("<lambda>", "<genexpr>"): top = f
            f = f.f_back
        REC.append(dict(bus=self, i=i, y=y.astype(np.float32), line=f.f_lineno, fn=top.f_code.co_name if top else "", call=top, layer=LAYER[0], ev=NS.get("e") if isinstance(NS.get("e"), dict) else None))


src = subprocess.run(["git", "show", f"{GIT[VER]}:./{FILE}"], cwd=HERE, capture_output=True, text=True, check=True).stdout
src = re.sub(r"(\w+)\.x\[i:i \+ n, ([01])\] \+= ([^;\n]+)", r"\1.raw(i, \2, \3)", src).replace("def out_(", "def _out(")
if FILE == "score.py" and VER != "base":                                  # v3・v4 は1本のスクリプトなので、行の範囲で層を分ける
    src = src.replace("mark = [", "layer_('grains'); mark = [", 1); a, b = src.split("mark.append(", 1); b0, b1 = b.split("mark.append(", 1); src = a + "layer_('event'); mark.append(" + b0 + "layer_('base'); mark.append(" + b1
if VER in ("v3", "v4"): src = re.sub(r"^class Bus:\n(?:[ \t].*\n)+", "", src, flags=re.M)
LINES = src.split("\n"); tmp = tempfile.mkdtemp(); outs = []; old = tempfile.mkdtemp()
for f in ("events_kagawa.json", "topic_kagawa.json", "dialogue_kagawa.json"):                   # 時刻表も、その版のものを使う
    q = subprocess.run(["git", "show", f"{GIT[VER]}:./{f}"], cwd=HERE, capture_output=True); open(f"{old}/{f}", "wb").write(q.stdout)
synth.HERE, synth.T, synth.VO = old, json.load(open(f"{old}/topic_kagawa.json")), json.load(open(f"{old}/dialogue_kagawa.json"))["lines"]
def layer_(k): LAYER[0] = k
def out_(name, room=0.0):                                                 # sfx_add.py の書き出し: 層の区切り
    fx, far = NS["fx"], NS["far"]; NS["_out"](name, room) if VER == "v7" else NS["_out"](name); k = name[4:-4]; outs.append(k)
    for r in REC:
        if r["bus"] in (fx, far): r["layer"], r["wet"] = k, r["bus"] is far
    NS["fx"], NS["far"] = Bus(), Bus()
synth.Bus = Bus; NS = dict(__name__="__main__", __file__=os.path.join(old, FILE), Bus=Bus, layer_=layer_, out_=out_); sys.argv = [FILE, tmp]
exec(compile(src, "<gen>", "exec"), NS)
if FILE == "score.py":                                                    # BGM の楽器や、一時的な置き場の記録は捨てる
    keep = {id(NS["fx"]): 0, id(NS["far"]): 1, id(NS["amb"]): 2}; REC = [dict(r, wet=keep[id(r["bus"])]) for r in REC if id(r["bus"]) in keep]
J = json.loads(subprocess.run(["git", "show", f"{GIT[VER]}:./dialogue_kagawa.json"], cwd=HERE, capture_output=True, text=True).stdout)["mix"]

# ---------------------------------------------------------------- まとめ方と名前
EV = json.load(open(os.path.join(HERE, "events_kagawa.json"), encoding="utf-8"))
def phrases(ev):                                                         # 続けて出る文字をひとまとまりに（sfx_add.py と同じ）
    o = []
    for e in sorted(ev, key=lambda e: e["t"]):
        z = e["t"] + (e["n"] + (5 if e["k"] == "decode" else 0)) / e["cps"]
        if o and e["t"] < o[-1][1] + .16: o[-1][1] = max(z, o[-1][1])
        else: o.append([e["t"], z])
    return o
PH = phrases([e for e in EV if e["k"] in ("type", "decode")])
NAME = dict(tear="映像の乱れ", subdrop="低い一撃", types="小さな打鍵", rush="カメラの風", sonar="ソナー", shutter="シャッター", dust="粒のざらつき", lock="電子の確定音", latch="留め具", servo="モーター", horn="汽笛", cable="鋼線をはじく", groan="構造のきしみ", stamp="刻印", boom="重い一打",
            typed="文字入力", decode="文字入力", typing="文字入力", plate="白い板", dim="寸法線", assemble="線が揃う", trace="船の描き上げ", rise="支えの組み上げ", pulse="張力の流れ", count="数え上げ", swipe="帯が走る", reel="日付の桁", ring="走査の輪", court_line="裁判所への点線")
LANE = dict(tear="hit", subdrop="hit", rush="hit", stamp="hit", boom="hit", shutter="photo", dust="grains", latch="mech", lock="mech", servo="mech", types="inst", sonar="inst", horn="env", cable="env", groan="env", typed="text", decode="text", typing="text", court_line="line",
            **{k: "data" for k in ("plate", "dim", "assemble", "trace", "rise", "pulse", "count", "swipe", "reel", "ring")})
MISC = [("秒針", ("期限までの",)), ("寸法の刻み", ("for q in range(14)",)), ("球が弾む", ("while h", "far.add((np.sin(2 * np.pi * (78",)), ("通信の地鳴り", ("2 * np.pi * 50 * n",)), ("海と風", ("amb.add",)), ("無線の合図", ('l["start"]',)), ("走査", ("a, .055, -.2",)), ("行の低い当たり", ('T["log"]',)), ("崩れる低音", ("td, .3",)), ("崩れる破片", ("td + .04",)), ("油圧", ("t0, .045", "wind(1.1")), ("通信を閉じる", ("44.3",)),
        ("半分が灯る", ("side", "lamp", "x = tt(1.5)")), ("中央の線", ("+ .52", "+ .40")), ("左右の応答", ("range(6, 12)",))]
MLANE = {"秒針": "inst", "寸法の刻み": "inst", "球が弾む": "env", "海と風": "env", "通信の地鳴り": "env", "無線の合図": "inst", "走査": "inst", "行の低い当たり": "hit", "崩れる低音": "hit", "崩れる破片": "hit", "油圧": "mech", "通信を閉じる": "inst", "半分が灯る": "data", "中央の線": "data", "左右の応答": "data"}
def tag(r):
    """1つの記録 → (トラック, 名前, まとめる鍵, これより離れたら別の部品にする秒数)"""
    t, fn, ln, L = r["i"] / SR, r["fn"], LINES[r["line"] - 1], r["layer"]
    if L == "grains": k = min((e for e in EV if e["k"] == "grains"), key=lambda e: abs(e["t"] - t) if t > e["t"] - .3 and t < e["t"] + 6 else 99); return "grains", "粒子化（" + dict(form="写真→線", burst="解体の一撃", drift="ほどける")[k["kind"]] + "）", k["kind"], 9
    e = r["ev"] or {}
    if L == "line" or '"dash"' in ln or (L in ("event", "data") and e.get("k") == "dash" and VER in ("v3", "v4", "v5", "v6") and 34.4 < t < 35.8 and fn in ("", "confirm", "key")): return "line", NAME["court_line"], "dash", 9
    if fn in ("typed", "decode", "typing"): q = max((n for n, p in enumerate(PH) if p[0] - .06 <= t or n == 0)); return "text", NAME[fn], f"p{q}", 9
    if L in ("event", "data") and (fn == "count" or e.get("k") == "count" and fn not in ("swipe", "reel")) and 7.4 < t < 12.5: return "data", NAME["count"], "count", .7
    if fn in ("swipe", "reel") and SC["log"][0] * 4 * BEAT - .1 < t < SC["log"][1] * 4 * BEAT: q = max(n for n, e in enumerate(synth.T["log"]) if at(SC["log"][0], e["beat"]) <= t + .05); return "data", f"年表の行{q + 1}", f"log{q}", 9
    if fn: return LANE[fn], NAME[fn], f"{fn}{r['line']}", .2 if LANE[fn] != "photo" else 0
    for n, ks in MISC:
        if any(k in ln for k in ks): return MLANE[n], n, f"{n}{r['line']}", 9 if n == "崩れる破片" else .6
    MISS.add((r["line"], ln.strip()[:170])); return "inst", "その他", f"x{r['line']}", .3


MISS, groups = set(), {}
for r in REC:
    lane, name, key, gap = tag(r); t = r["i"] / SR; q = groups.setdefault((lane, name, key), []); same = lambda g: r["call"] is not None and g["call"] is r["call"]      # 1回の呼び出しで鳴る音は1つの部品
    g = next((g for g in reversed(q) if same(g) or gap and g["a"] - gap <= t <= g["b"] + gap), None)
    if g is None: g = dict(lane=lane, name=name, key=key, a=t, b=t, rec=[], call=r["call"]); q.append(g)
    g["rec"].append(r); g["a"], g["b"], g["call"] = min(g["a"], t), max(g["b"], t), r["call"]
G = sorted((g for q in groups.values() for g in q), key=lambda g: g["a"])


# ---------------------------------------------------------------- 残響と仕上げ（その版の out_ / bus と同じ式）
@lru_cache(None)
def ir_(d, damp, pre, seed): z = np.zeros((int((d + pre) * SR) + 9, 2)); z[0] = 1; return synth.hall(z, d, damp, pre, seed)
def hall(x, d, damp, pre=.02, seed=1): h = ir_(d, damp, pre, seed); return np.stack([oaconvolve(x[:, c], h[:, c])[: len(x)] for c in range(2)], 1) if np.any(x) else x * 0
NS["hall"] = hall
S2 = lambda x, *f: np.stack([(lambda v: [v := flt(v, *a) for a in f][-1])(c) for c in x.T], 1)
def chain(fx, far, amb):
    if VER == "base": return fx + amb + far * .55 + .75 * hall(far, 4.8, 3200, .03, 7) + .14 * hall(fx, 2.2, 5000, .015, 8)
    if VER in ("v3", "v4"): return NS["bus"](fx, far) + amb
    if VER == "v5": a, b = (S2(x, (150, "high", 1), (1800,), (4000, "low", 1)) for x in (fx, far)); return a + b * .55 + .60 * hall(b, 3.6, 1800, .03, 7) + .12 * hall(a, 1.6, 1800, .015, 8)
    a, b = (S2(x, (90, "high", 1), (9000, "low", 1)) for x in (fx, far)); y = a + b * .60 + .50 * hall(b, 3.2, 2600, .03, 7) + .10 * hall(a, 1.4, 2600, .015, 8)
    return y + .30 * hall(a + .5 * b, .42, 3800, .007, 9) if VER == "v7" and LAY in ("text", "line") else y
fade = np.ones(N); m = int(.005 * SR); fade[:m] = np.linspace(0, 1, m); m = int(.45 * SR); fade[-m:] = np.linspace(1, 0, m) ** 1.3
amp = lambda g: J["sfx"] * (J["add"][g["rec"][0]["layer"]] if FILE == "sfx_add.py" else 1)      # その版の本編での倍率
FLOOR = 10 ** (-66 / 20); pack, meta, acc, pos = [], [], {}, 0
for g in G:
    LAY = g["rec"][0]["layer"]; i0 = min(r["i"] for r in g["rec"]); i1 = max(r["i"] + len(r["y"]) for r in g["rec"]); n = min(i1 - i0 + int(5.4 * SR), N + TAIL - i0); B = [np.zeros((n, 2)) for _ in range(3)]
    for r in g["rec"]: j = r["i"] - i0; B[int(r["wet"])][j:j + len(r["y"])] += r["y"]
    y = chain(*B); y = S2(y, (26, "high"))[: N - i0]; y = y * fade[i0:i0 + len(y), None] * amp(g); e = np.abs(y).max(1); on = np.flatnonzero(e > FLOOR)
    if not len(on): continue
    a, b = on[0], min(len(y), on[-1] + 1); acc.setdefault(LAY, np.zeros((N, 2)))[i0:i0 + len(y)] += y / amp(g); y = y[a:b]; f = min(2400, len(y)); y[-f:] *= np.linspace(1, 0, f)[:, None]; pk = float(np.abs(y).max()); env = np.maximum.accumulate(np.abs(y).max(1)[::-1])[::-1]; bd = int(np.searchsorted(-env, -pk * .045))
    wv = [int(round(99 * min(1, float(np.abs(y[k:k + 960]).max()) / pk) ** .6)) for k in range(0, len(y), 960)]
    meta.append(dict(id=f"{VER}.{len(meta)}", lane=g["lane"], name=g["name"], key=g["key"], t=round((i0 + a) / SR, 5), s=i0 + int(a), at=pos, n=len(y), body=round(bd / SR, 3), pk=round(pk, 6), w=wv)); pack.append(np.round(y / pk * 32767).astype(np.int16)); pos += len(y)

[print("名前のない音", *q) for q in sorted(MISS)]
os.makedirs(OUT, exist_ok=True); wavfile.write(f"{OUT}/{VER}.wav", SR, np.concatenate(pack)); json.dump(meta, open(f"{OUT}/{VER}.json", "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
rd = lambda f: wavfile.read(f"{tmp}/{f}")[1].astype(float); db = lambda x: 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-12)
refs = {"base": rd("sfx_base.wav" if VER == "base" else "sfx.wav")} if FILE == "score.py" else {k: rd(f"sfx_{k}.wav") for k in outs}
if FILE == "score.py": acc = {"base": sum(acc.values())}
z = np.zeros((N, 2))
for q in meta: y = pack[int(q["id"].split(".")[1])] / 32767 * q["pk"]; z[q["s"]:q["s"] + q["n"]] += y
w = {k: J["sfx"] * (J["add"][k] if FILE == "sfx_add.py" else 1) for k in refs}; R = sum(refs[k] * w[k] for k in refs)
print(VER, "部品", len(meta), f"計{pos / SR:.0f}秒 {pos * 4 / 1e6:.0f}MB", "| 残響まで足し戻した差", {k: round(db(acc[k] - refs[k]) - db(refs[k])) for k in refs}, "dB | 切り詰め・16bit後の差", round(db(z - R) - db(R)), "dB")
if VER == "base": np.save(f"{OUT}/bgm.npy", rd("bgm.wav").astype(np.float32))
np.save(f"{OUT}/{VER}_sum.npy", R.astype(np.float32))
