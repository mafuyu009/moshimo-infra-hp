# 県ごとの時事ネタ × ブリーフィング風の縦型リール

第1弾は「船の体育館」（旧香川県立体育館）。45秒・1080×1920・30fps・128BPM。
実在の高松市の建物・道路・海岸線・山を線画にし、その上で説明する。

| ファイル | 役割 |
|---|---|
| `topic_kagawa.json` | 場面の長さ（小節数）、テロップ、字幕、数字、出典。文言の直しはここだけで済む |
| `fetch_map.py` | 公開データから、指定範囲の建物・道路・水面・標高を取る（約30秒） |
| `build_city.py` | 取った地図を、描画用の線と面にまとめる |
| `ship.py` | 体育館の簡略モデル |
| `film.py` / `engine.c` | カメラ、画面の文字、書き出し（CPUだけで動く） |
| `score.py` | 仮の音。計算で合成し、サンプル素材は使っていない |
| `SOURCES.md` | 事実と出典の対応表、絵の正確さ |

## 動かし方

```sh
pip install numpy scipy pillow        # ffmpeg と gcc も必要
gcc -O3 -march=native -ffast-math -shared -fPIC engine.c -o engine.so -lm
python3 score.py out                                # out/score.wav（音楽＋効果音）, out/sfx.wav（効果音のみ）
python3 film.py sheet out/check.jpg 0 2.6 9.4 18.9  # 静止画を並べて確認
python3 film.py render out --jobs 4                 # out/film.mp4
python3 film.py render out --scenes log,court       # 直した場面だけ描き直して、全体を書き出す
```

地図から作り直すとき（`pip install pyarrow shapely contourpy` も必要）:

```sh
python3 fetch_map.py takamatsu 134.043 34.332 134.082 34.362   # 西 南 東 北
python3 build_city.py
```

遠景の山に使う `geo/takamatsu_wide.npz` は、`fetch_map.terrain((134.005,34.305,134.135,34.405), 13)` の結果。

## 曲を差し替えるとき

場面の切り替わりは拍で決めている（128BPM・24小節）。同じ長さの曲なら、WAVを `out/score.wav` に置いて `render` すれば合う。
テンポを変えるときは `topic_kagawa.json` の `bpm` を直す。カメラも拍で動くので、絵はそのまま追従する。

## 別の県・別の話題にするとき

- そのまま使えるもの: 地図の取得、線画の描画、画面の文字、進行表、音の部品、書き出し。
- 作り直すもの: `topic_*.json`、主役の建物（`ship.py` にあたるもの）、`film.py` のカメラ（`CUTS`）と、図の上の寸法線・引き出し線。
- 都道府県番号（37）は画面左上の `PREF.37` に出る。シリーズの通し番号として使える。

## 使っている権利物

- 書体: IBM Plex Mono / IBM Plex Sans JP（SIL Open Font License。`fonts/` にライセンス文）
- 地図: Overture Maps 2026-12-16.0（OpenStreetMap ほか, ODbL）。`geo/takamatsu_city.npz` はその加工データで、同じく ODbL。
  投稿には「© OpenStreetMap contributors, Overture Maps Foundation」の表記を残す。
- 標高: AWS Terrain Tiles（Mapzen）

## ナレーション（任意）
- 台本と読み始めの時刻は `narration_kagawa.json`。声は1行1ファイル（`01.wav`〜`08.wav`）で同じフォルダに置く。
- `python3 narrate.py check DIR` で各行が場面に収まるかを測り、`python3 narrate.py mix DIR OUT_DIR` で `score_na.wav`（声の間だけ音楽を9dB下げる）を作る。
- `python3 narrate.py draft DIR` は長さ確認用の仮の声（pyopenjtalk、この計算機の中だけで合成）。HTS Voice "Mei"（名古屋工業大学 / MMDAgent、CC BY 3.0）なので、そのまま公開するなら表記が要る。
- 本番の声は、録音か、録音を変声したもの。依頼元のある作品のキャラクターの声は、このシリーズに流用しない。
- 争点のある回は、両者の主張を同じ長さ・同じ調子で読む。
- 次の候補は `CANDIDATES.md`。
