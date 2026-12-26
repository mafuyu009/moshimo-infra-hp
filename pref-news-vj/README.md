# 県ごとの時事ネタ × ブリーフィング風の縦型リール

第1弾は「船の体育館」（旧香川県立体育館）。45秒・1080×1920・30fps・128BPM。
実在の高松市の建物・道路・海岸線・山を線画にし、その上で説明する。

| ファイル | 役割 |
|---|---|
| `topic_kagawa.json` | 場面の長さ（小節数）、テロップ、数字、出典 |
| `dialogue_kagawa.json` | 二人の掛け合いの台本。字幕、読み始めの時刻、声の高さと機械の強さ、音量 |
| `RECORDING.md` | 録音用の台本と録り方 |
| `fetch_map.py` | 公開データから、指定範囲の建物・道路・水面・標高を取る（約30秒） |
| `build_city.py` | 取った地図を、描画用の線と面にまとめる |
| `ship.py` | 体育館の簡略モデル |
| `film.py` / `engine.c` | カメラ、画面の文字、書き出し（CPUだけで動く） |
| `score.py` | BGMと効果音。計算で合成し、サンプル素材は使っていない |
| `voice.py` | 1人の録音から二役の声を作り、BGM・効果音に重ねる |
| `SOURCES.md` | 事実と出典の対応表、絵の正確さ |

## 動かし方

```sh
pip install numpy scipy pillow pyworld   # ffmpeg と gcc も必要
gcc -O3 -march=native -ffast-math -shared -fPIC engine.c -o engine.so -lm
python3 score.py out                                # out/bgm.wav, out/sfx.wav（別々の音。Ableton にそのまま並べられる）
python3 voice.py split take.wav dry                 # 1本の録音を18行に切り分ける
python3 voice.py cast dry wet                       # 二役の声にする
python3 voice.py check wet && python3 voice.py mix wet out   # 長さを確かめて重ねる → out/mix.wav, out/mix_novoice.wav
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

場面の切り替わりは拍で決めている（128BPM・24小節）。同じ長さの曲なら、WAVを `out/bgm.wav` に置いて `voice.py mix` からやり直せば合う（体感は半分の64BPM）。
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

## 声

- 字幕の横の波形は `voice.py mix` が書く `vo_env.json` から描く。声を差し替えたら `film.py render` もやり直す。
- `cast` は WORLD（pyworld）で高さ・声道の長さ・抑揚を別々に動かす。分析官は半音2つ低く、システムは中心218Hz・声道を女性の長さにして、抑揚を平らにし、金属の響きを足す。強さは `cast.F.mech`（0〜1）。
- Mac の `voice-convert`（Seed-VC）で変えた声を使うときは、行ごとの WAV を同じ名前で置き、`python3 voice.py fx VC wet` で質感だけを足す。
  手本の声は、使ってよいものに限る。依頼元のある作品のキャラクターの声は、このシリーズに流用しない。
- 仮の声（`guide`）は VOICEVOX:剣崎雌雄。確認用で、公開するときは表記と規約の確認が要る。
- 争点のある回は、両者の主張を同じ役が、同じ長さ・同じ調子で読む。
- 次の候補は `CANDIDATES.md`。
