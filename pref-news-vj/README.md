# 県ごとの時事ネタ × 粒子の街（縦型リール）

第1弾は「船の体育館」（旧香川県立体育館）。45秒・1080×1920・30fps・128BPM。

| ファイル | 役割 |
|---|---|
| `topic_kagawa.json` | 場面の長さ（小節数）、テロップ、数字、出典。文言の直しはここだけで済む |
| `world.py` | 形。体育館の簡略モデルと、架空の街、海 |
| `film.py` | 波・カメラ・文字・書き出し。絵は時刻だけで決まる |
| `engine.c` | 面と粒の描画（CPU） |
| `score.py` | 仮の音。計算で合成し、サンプル素材は使っていない |
| `SOURCES.md` | 事実と出典の対応表 |

## 動かし方

```sh
pip install numpy scipy pillow        # ffmpeg と gcc も必要
gcc -O3 -march=native -ffast-math -shared -fPIC engine.c -o engine.so -lm
python3 score.py out                  # out/score.wav（音楽＋効果音）, out/sfx.wav（効果音のみ）
python3 film.py sheet out/check.jpg 0 2.3 6.4 8.9     # 静止画を並べて確認
python3 film.py render out --jobs 4   # out/film.mp4
python3 film.py render out --scenes history          # 直した場面だけ描き直して、全体を書き出す
```

## 曲を差し替えるとき

場面の切り替わりは拍で決めている（128BPM・24小節）。Ableton の曲も128BPM・24小節なら、書き出したWAVを
`out/score.wav` に置いて `render` すればそのまま合う。BPMを変えるときは `topic_kagawa.json` の `bpm` を直す。
ただし `film.py` の `KEYS`（カメラ）は秒で書いてあるので、そこは手で直す。

## 別の県・別の話題にするとき

- そのまま使えるもの: 街、海、波、文字組み、音、書き出し。
- 作り直すもの: `topic_*.json`、`world.py` の `Ship`（主役の建物）、`film.py` のカメラと、3D上の寸法線・番号の位置。
- いまは `topic_kagawa.json` を直接読んでいる。2本目を作るときに、話題ごとに切り替えられる形へ分けるとよい。

## 書体

Zen Kaku Gothic New と Barlow Condensed（どちらも SIL Open Font License。`fonts/` にライセンス文を同梱）。
