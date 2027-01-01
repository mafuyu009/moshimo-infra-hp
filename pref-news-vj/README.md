# 県ごとの時事ネタ × ブリーフィング風の縦型リール

第1弾は「船の体育館」（旧香川県立体育館）。45秒・1080×1920・30fps・128BPM。
黒地に細い線で描いた実在の高松市（建物・道路・海岸線・等高線）と、金属・粒子・写真の場面で説明する。

第2弾は「中野サンプラザ」（東京都）。見た目・場面の順番・時刻・音は第1弾と同じ型で、題材だけを替えた。

第3弾は「軍艦島 30号棟」（長崎県）。型は同じで、街の代わりに島と海を描く。

## 題材を選ぶ（環境変数 `EP`）

どの道具も `EP` で題材を選ぶ。書かなければ第1弾（`kagawa`）。

```sh
EP=nakano python3 film.py sheet out/check.jpg 0 2.6 9.4 18.9
EP=nakano python3 film.py cams cams_n.json && VENV/bin/python metal_nakano.py cams_n.json cache/metal_n rise --size .67 --spp 12
EP=nakano FILM_METAL=cache/metal_n python3 film.py render out --jobs 4
```

| 題材ごとに作るもの | 第1弾 | 第2弾 | 第3弾 |
|---|---|---|---|
| 場所・座標・データの範囲 | `place.py` の `kagawa` | `place.py` の `nakano` | `place.py` の `hashima` |
| テロップ・数字・出典／台本 | `topic_kagawa.json`／`dialogue_kagawa.json` | `topic_nakano.json`／`dialogue_nakano.json` | `topic_hashima.json`／`dialogue_hashima.json` |
| 主役の建物の形 | `ship.py` | `sunplaza.py` | `hashima30.py` |
| カメラと、場面ごとの図解 | `film.py` の中 | `nakano.py`（`film.py` が読み込む） | `hashima.py`（同じ） |
| 金属の場面 | `metal.py` の中 | `metal_nakano.py`（`metal.py` の道具を使う） | `metal_hashima.py`（同じ） |
| 出典の表／録音用の台本 | `SOURCES.md`／`RECORDING.md` | `SOURCES_nakano.md`／`RECORDING_nakano.md` | `SOURCES_hashima.md`／`RECORDING_hashima.md` |

- **次からは、街なら `nakano.py` と `metal_nakano.py`、島や一軒だけの建物なら `hashima.py` と `metal_hashima.py` を写して直す。** 場面の順番と拍を変えなければ、音は v2 のまま使える（`EP=nakano python3 score.py out` の結果は v2 と一致する）。
- 下描きのときは `FILM_DRAFT=1` を付けると、まだ描いていない金属の場面が線画のまま出る。
- 主役の建物は、正面が低い建物に隠れない向きを先に探す。争点と費用の場面では、手前の建物を透かしている（`nakano.py` の `THRU`）。
- 建物の高さが94mあるので、カメラは第1弾の約2倍離している。
- **第3弾だけの作り:** 島の建物は `build_hashima.py` がまとめる（PLATEAU に島の建物がないので OpenStreetMap の輪郭）。波の場面の金属の街は Blender で `city` として描く（`--step 3` で3コマに1枚）。間のコマは `hashima.py` の `plate()` が、奥行きを使って前後の絵から作る。カメラがゆっくり動くだけの場面で使え、描く量が3分の1になる。
- Blender は2つ同時に動かせる。`--keep` を付けると、描き終えたコマと、もう片方が描いているコマを飛ばす。

| ファイル | 役割 |
|---|---|
| `topic_kagawa.json` | 場面の長さ（小節数）、テロップ、数字、出典 |
| `dialogue_kagawa.json` | 二人の掛け合いの台本。字幕、読み始めの時刻、声の高さと機械の強さ、音量 |
| `RECORDING.md` | 録音用の台本と録り方 |
| `fetch_map.py` | 公開データから、指定範囲の建物・道路・水面・標高を取る（約30秒） |
| `build_city.py` | 取った地図を、描画用の線と面にまとめる（道路・海岸線・鉄道・車の経路） |
| `build_roads.py` | 道路・線路・水面をまとめる（第2弾から。Overture の書き出しを渡す） |
| `build_plateau.py` | 国土交通省 PLATEAU の3D都市モデルから、建物の形と高さを作る |
| `build_terrain.py` | 国土地理院の標高タイルから、街と山の等高線を作る |
| `relief.py` | 上の2つを読み込む。裁判所の場面の波と、街の金属の映り込みを計算する |
| `fetch_photo.py` | 衛星写真と年代別の空中写真を取り、線画と同じ座標に敷き直す |
| `build_chart.py` | 地図を面で塗るための下地（陸・海・公園・海岸からの距離・山）を作る |
| `chart.py` | 配色と演出の表（テーマ）。塗り地図、時間の線、章のタブ、写真の窓 |
| `looks.py` | 写真と粒子の描画。見た目の切り替え |
| `metal.py` | 金属の絵。Blender の Cycles で、本編と同じカメラから描く |
| `ship.py` | 体育館の簡略モデル |
| `film.py` / `engine.c` | カメラ、画面の文字、書き出し（CPUだけで動く） |
| `score.py` | BGMと、効果音の土台。計算で合成し、サンプル素材は使っていない |
| `sfx_add.py` | 土台に重ねる効果音（文字入力・点線・粒子化・データ化） |
| `synth.py` | 上の2つが共有する時刻表と音の部品 |
| `editor/` | v2〜v7の音と映像効果を部品ごとに付け替える編集画面と、その書き出し（`editor/README.md`） |
| `events_kagawa.json` | 画面の出来事と時刻の表。`film.py events` が書き出し、`sfx_add.py` が音にする |
| `voice.py` | 1人の録音から二役の声を作り、BGM・効果音に重ねる |
| `SOURCES.md` | 事実と出典の対応表、絵の正確さ |

## 動かし方

```sh
pip install numpy scipy pillow pyworld   # ffmpeg と gcc も必要
gcc -O3 -march=native -ffast-math -shared -fPIC engine.c -o engine.so -lm
python3 film.py events events_kagawa.json           # 文字・線・粒の動きを時刻つきの表にする（約10秒）
python3 score.py out                                # out/bgm.wav, out/sfx_base.wav（土台）
python3 sfx_add.py out                              # out/sfx_text.wav, sfx_line.wav, sfx_grains.wav, sfx_data.wav（追加の層）
python3 voice.py split take.wav dry                 # 1本の録音を20行に切り分ける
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

### 建物と等高線のデータの取り直し（`pip install shapely lxml mapbox-earcut contourpy` も必要）

```sh
A=https://api.plateauview.mlit.go.jp
curl -s "$A/datacatalog/citygml/r:134.02,34.31,134.10,34.40" -o files.json      # 範囲（西,南,東,北）の CityGML の一覧
# 建物（bldg）の url を選んで {"urls": [...]} にし、まとめて受け取る
curl -s -X POST -H 'Content-Type: application/json' --data @req.json $A/citygml/pack     # → {"id": ...}
curl -s $A/citygml/pack/ID/status ; curl -sL -o pack.zip $A/citygml/pack/ID.zip         # 受け取った GML は1つのフォルダに広げる
python3 build_plateau.py GML                 # 建物 → geo/takamatsu_bldg.npz（約15秒）
python3 build_terrain.py                     # 標高 → geo/takamatsu_terrain.npz（約15秒）
```

塗り地図 `chart` の遠景に使う `geo/takamatsu_wide.npz` は、`fetch_map.terrain((134.005,34.305,134.135,34.405), 13)` の結果。

## 自分の声を女性の機械音声にする

| 方法 | 命令 | 声の元 | 向き・不向き |
|---|---|---|---|
| 演技を写す（本線） | `voice.py act DRY WET` | VOICEVOX:九州そら | 録音の間・抑揚・強弱を約0.01秒刻みで写す。声は完全に別人。台詞の文字が必要で、台本どおりに読む |
| 直接加工 | `voice.py cast DRY WET` | 自分の声 | 高さと声道の長さを変えるだけ。発音はそのまま残るが、声質に元の声が残りやすい |

- `act` は VOICEVOX（アプリ版でも可）を起動してから使う。追加で要るもの: `pip install librosa pyworld vosk "setuptools<80"`、Vosk の日本語モデル（`VOSK_MODEL` に場所を書く。無くても動くが、時間合わせが粗くなる）。
- 声・高さは `dialogue_*.json` の `cast.F.act`、機械の質感は `cast.F.mech`。
- **九州そらを使ったら「VOICEVOX:九州そら」を動画か投稿文に書く。** 規約（https://zunko.jp/con_ongen_kiyaku.html 、2026年12月27日に確認）は商用可だが、政治活動と、特定の個人・団体を非難または応援する目的での利用を禁じている。両者の主張を同じ扱いで読む台本を崩さない。
- ナースロボ＿タイプＴは、規約の制限が多いので使わない。

## 配色と演出（テーマ）

`topic_*.json` の `look.theme` か、環境変数 `FILM_THEME` で選ぶ。表は `chart.py` の `THEMES`。

| 名前 | 見た目 |
|---|---|
| `base` | **黒地に細線・オレンジ（採用中）** |
| `chart` | 夜の海図。黄土の陸、深い青緑の海、朱の差し色（試して見送り。2026-12-30） |
| `phosphor` | 燐光の緑一色 |
| `ice` | 青白の作戦室 |

`chart` では、場面ごとに画面全体の色が変わる。

| 場面 | 色 | 演出 |
|---|---|---|
| 冒頭 | 黄土と青緑 | 光る線が降りて、衛星写真が塗り地図に変わる |
| 概要 | 黄土 | 年代別の写真4枚を下に帯で残す |
| かたち | 青緑の一色 | 真鍮の金属。真上からの場面に方位盤 |
| 経緯 | 黄土 → 色が抜ける | 光る縦線が年表を進み、過ぎた時間の側から色が抜ける。位置は実際の日付の間隔どおり |
| 争点 | 左が青緑、右が琥珀 | 二者を同じ広さ・同じ明るさで塗り分ける（`even()` が毎コマ揃える） |
| 工法 | 深い赤 | 鋼棒は金、支えは青緑 |
| 鑑定 | 黄土と青緑 | 二地点の空中写真の窓と引き出し線 |
| 締め | 夜の青緑 | 体育館だけが光る |

- 上の6つのタブが章、その下の24目盛りが曲の24小節（＝動画の進み）。
- カットの瞬間は、画面が升目にほどけて組み直る。
- 県ごとに色を変えるときは、`THEMES` に1つ足す。金属の絵は色を後から当てているので、Blender で描き直さなくてよい。
- もしフラ本編の「暗い地図にピンクの線」と紛れないよう、ピンクと紫は使わない。

## 4つの見た目の使い分け

| 見た目 | 役割 | 使う場面 |
|---|---|---|
| 線画 | 事実と図解 | 概要、かたち、争点、工法、鑑定 |
| 粒子 | 変化と問い | 冒頭の変わり目、解体開始の一撃、締め |
| 実写の空中写真 | 現実の証拠。一瞬だけ（1枚 0.2〜0.5秒） | 冒頭の降下、名前の前の年代比べ、裁判所への移動 |
| 金属 | 形と重さ。1〜3秒見せて線画に戻す | 下の表の8か所 |

- 冒頭は「写真 → 写真の色を持った粒 → 線」とつなぐ。時刻と順番は `topic_*.json` の `look`（拍）で決まり、絵と音の両方が同じ表を読む。
- **絵の大きな変化を3〜5秒に1回は置く。** 線画だけの時間が続くと、画面の変化が写真の場面の10分の1ほどに落ちる。
- 年代比べの写真は、画面の明るさを揃えてちらつきを防ぐ（`gain` で調整）。

```sh
python3 fetch_photo.py years                                   # 中心が写っている年代を調べる
python3 fetch_photo.py gsi nendophoto2021 photo_now 2021年度    # 街全体
python3 fetch_photo.py gsi ort_old10 photo_60s 1961-69年 center # 建物のまわりだけ
python3 fetch_photo.py sat TCI.tif                             # Sentinel-2（AWS の sentinel-cogs から TCI.tif を取っておく）
```

### 金属の場面

| 名前 | 拍 | 絵 | 重なる内容 |
|---|---|---|---|
| `rise` | 16 | 黒い液面が下がり、船首と船尾から現れる | 屋根の長さ |
| `cols` | 24 | 真上から輪切りにし、最後に柱4本だけが残る | 支える大柱 4本 |
| `sweep` | 31 | 光の帯が街と屋根を渡り、消える | 閉館 |
| `tile` | 37 | 屋根の板が波になって起き上がる | 民間団体が再生案 |
| `duel` | 48 | 左から青、右から砂色の光。左右は同じ明るさ | 県と再生委員会の主張 |
| `slice` | 60 | 手前の端から外側が消え、中の鋼棒が残る | 強い張力をかけた梁 |
| （`turn()`） | 73.5 | 裁判所へ伸びる線と同時に、体育館から波が広がる。通った所から建物が跳ね上がり、金属の街に変わる。場面の終わりまで金属のまま | 裁判所の鑑定 |
| `last` | 84 | 光の帯が屋根を渡り、粒にほどける | 残すか、壊すか |

```sh
python3.13 -m venv VENV && VENV/bin/pip install bpy==5.2.6            # Blender 本体。リポジトリの外に置く（約1GB）
python3 film.py cams cams.json                                        # 本編のカメラを書き出す
VENV/bin/python metal.py cams.json cache/metal rise --size .67 --spp 12   # 1場面ずつ。CPUで1コマ約10〜25秒、7場面で約390コマ
python3 film.py render out --metal                                    # 金属の場面だけ描き直して、全体を書き出す
```

- **裁判所の場面だけは Blender を使わず、`film.py` の `turn()` が直接計算する**（1コマ約5秒）。街が広くて建物が小さいので、Blender の縮小した絵ではぼやけるため。画面全体を切り替えず、波の通った所だけを金属にする。線の先・波の先頭・建物の跳ねは `relief.py` の同じ式で動く。出る時刻と届く時刻は `T0`・`T1`（v2 の音に合わせてある）。
- 建物は実物の高さなので、低いカメラでは手前の建物が主役を隠す。工法の場面は、手前の建物だけ面を塗らずに透かしている（`front()`）。別の県でも、場面ごとに確かめる。
- 時刻・長さ・線画へ戻る速さは `topic_*.json` の `look.metal`（拍）。`metal.py` の `SHOTS` のコマ範囲と揃える。
- `post()` が画面全体を明るくするので、金属の明るい面は `film.py` の `plate()` で先に抑えてある。
- 動きと光の強さは `--size .34 --spp 10 --step 5` で先に確かめる（1場面30秒ほど）。
- 効果音は、v2の音だけを金属の場面の頭に鳴らし直した版がある（`editor/edit_metal.json`、第2弾は `editor/edit_metal_nakano.json`、第3弾は `editor/edit_metal_hashima.json` を `editor/render.py --audio` で書き出す）。

別の県では、`place.py` に場所と範囲を足す（衛星写真の座標の式も同じ所にある）。

### 冒頭を日本列島から始める（試作。採用は未定）

- `FILM_OPEN=japan` を付けて `film.py` を動かすと、高さ2,600kmの日本列島から4拍目（1.88秒）までに現地へ降りる。付けなければ、これまでどおり現地の上空9.8kmから始まる。採用するときは `topic_*.json` に `"open": "japan"` を書く。
- カメラは `zoom.py`。高さの対数で加速と減速をつける（`A_`・`B_`。`A_` を上げると列島を長く見せる）。9.8kmより下は、これまでの冒頭と同じ道を通る。写真と粒が始まる時刻は、同じ高さで起きるように `retime()` が逆算する。
- 絵は `EP=題材 python3 build_zoom.py fetch` → `build NE_DIR` で作る（`geo/zoom_*`）。現地を中心にした地図を、1段ごとに倍の広さで8枚重ねる。`cache/jpn.json` は Natural Earth の県の形から日本だけを抜いたもの。
- 動きのぶれ（`zoom.blur`、計算は `engine.c` の `zblur`）は、地面に沿って重ねる。降りている間だけ。1コマ約2.5秒。`engine.c` を直したら `engine.so` を作り直す。
- 国境線は引かない。海岸線は国や地域で区別せず、同じ明るさで描く。
- 音は `FILM_OPEN=japan EP=題材 python3 zoom.py editor/edit_metal*.json editor/edit_japan*.json` → `editor/render.py --audio`。v2の音だけで、落ちていく風・写真の切り替わり・着地を1つずつ足し、粒の音を粒の新しい時刻へ動かす。変わるのは頭の7秒まで。
- 試作の音は `versions/trial_japan_*.m4a`。
- 冒頭だけ描くときは、完成版のコマを `OUT/frames` に置いて（リンクでよい）`film.py render OUT --scenes hook`。
- 出典に次を足す: 国土地理院「全国ランドサットモザイク画像」を加工して作成。データソース：Landsat8画像（GSI,TSIC,GEO Grid/AIST）, Landsat8画像（courtesy of the U.S. Geological Survey）, 海底地形（GEBCO）

## 効果音のつけ方

**土台（`score.py`）は v2 の音で確定。変えない。** 足したい音は `sfx_add.py` に書き、別の層として重ねる。

- 粒子化とデータ化の音色は、操作画面の電子音。どの音も同じ部品で作る: 一瞬の接点音（`tick`、2.2kHzより上）→ 約25ミリ秒おくれて、音程が落ちて止まる短い電子音（`bip`、300〜800Hz）。締めの音（`confirm`）だけ、低い1打と澄んだ伸びがつく。
- **接点音は、中音の本体より約11dB小さくする（`TICK`）。** 参考にもらった音の比率と同じ。上げると高音が耳に立つ。
- 粒と図面と文字の音は、手で時刻を打たず、画面から拾った表（`events_kagawa.json`）に従って鳴る。**テロップ、カメラ、粒の設定を直したら、`film.py events` → `sfx_add.py` の順にやり直す。** 別の県でも同じ手順で音がつく。
- 粒: 1/60秒ごとの速さ・浮いた高さ・着地の量・画面の左右を、短い電子音の数・音階の高さ・接点音つきの1打・左右に写す（`swarm`）。始まりは信号の乱れ（`glitch`）。
- **文字入力と点線は「物の鳴り」で作る（`tap` / `settle`）。純音を並べたり、音階を上らせたりしない**（v6 で安っぽく聞こえた原因）。音程の合わない2つ以上の響き、左右で別の雑音、低い胴、部屋の響きを重ね、間隔も毎回ずらす。
- 文字: 続けて出る文字をひとまとまりにして（`phrases`）、頭に重い1打、途中は軽い打音、字ごとに小さな擦れ、終わりに置く音。
- 点線（`court_line`）: 遠くの暗い音で始まり、近づいて、裁判所に届いた所で重く閉じる。
- 争点の場面は、左右に同じ波形を置く。
- 音量は `dialogue_kagawa.json` の `mix`。`sfx` は土台、`add` は層ごとの倍率。変えたら `python3 voice.py mix - out` だけでやり直せる（声なしの版）。

### これまでの版

**本編の音は「v2の土台＋金属と波の頭にv2の効果音を足した版」に決定（2026-12-31。どの回も同じ）。** 作り方は `editor/render.py --audio`（1本目 `editor/edit_metal.json`、2本目 `editor/edit_metal_nakano.json`、3本目 `editor/edit_metal_hashima.json`）、書き出した音は `versions/final_題材.m4a`。

v3〜v7で足した層（文字・点線・粒子化・データ化）は使わない。`dialogue_kagawa.json` の `mix.add` を 0 にして止めてある。v7 に戻すときは `{"text": 2.2, "line": 1.4, "grains": 1.0, "data": 1.3}`。

| 版 | 内容 | 聞く | 元のコード |
|---|---|---|---|
| v2 | 土台。粒・文字・図面の音を増やす前 | `versions/v2_bgm_sfx.m4a`、`versions/v2_sfx.m4a`（効果音のみ） | コミット `7e2e8a3` |
| v3 | 1〜5kHzの細かい音を追加（高音が立ちすぎた） | `versions/v3_bgm_sfx.m4a`、`versions/v3_sfx.m4a` | コミット `99fdc6d` |
| v4 | 全体を中音〜低音で組み直し | `versions/v4_bgm_sfx.m4a` | コミット `2feb705` |
| v5 | v2の土台はそのまま、中音の木・砂・鉄骨の音を重ねた | `versions/v5_bgm_sfx.m4a` | コミット `e4dc71d` |
| v6 | v5の追加分を、操作画面の電子音で作り直した。書体も変更 | `versions/v6_bgm_sfx.m4a` | コミット `df120af` |
| v7 | 文字入力と点線だけを、物の鳴りで作り直した。ほかは v6 と同じ | `versions/v7_bgm_sfx.m4a` | コミット `527c70f` |

BGMはどの版も同じ。土台で v2 と違うのは、台詞の前後の合図音の時刻だけ（いまの字幕に合わせて動く）。

## 曲を差し替えるとき

場面の切り替わりは拍で決めている（128BPM・24小節）。同じ長さの曲なら、WAV（48kHz・ステレオ）を `out/bgm.wav` に置いて `voice.py mix` からやり直せば合う（体感は半分の64BPM）。
テンポを変えるときは `topic_kagawa.json` の `bpm` を直す。カメラも拍で動くので、絵はそのまま追従する。

## 別の県・別の話題にするとき

- そのまま使えるもの: 地図の取得、線画の描画、画面の文字、進行表、音の部品、書き出し。
- 県ごとに選ぶもの: 配色（`chart.py` の `THEMES`）と、地面に置く地名（`PLACE`）。
- 作り直すもの: `topic_*.json`、主役の建物（`ship.py` にあたるもの）、`film.py` のカメラ（`CUTS`）と、図の上の寸法線・引き出し線。
- 都道府県番号（37）は画面左上の `PREF.37` に出る。シリーズの通し番号として使える。

## 使っている権利物

- 書体: 英単語の見出しと札は Orbitron、数字と計器の表示は Michroma、日本語は IBM Plex Sans JP（すべて SIL Open Font License。`fonts/` にライセンス文）。**寸法や日付の数字に Orbitron を使わない**（7 が 1 に見え、2027 が 2021 と読める）
- **右上に日付は出さない（2026-12-31に外した）。** コマ番号・場面・座標・方位・300m以内の棟数だけ。出来事の時期は年表と概要の行、情報の時点は最後の出典の欄（AS OF）で示す。
- 地図: Overture Maps 2026-12-16.0（OpenStreetMap ほか, ODbL）。`geo/takamatsu_city.npz` はその加工データで、同じく ODbL。
  投稿には「© OpenStreetMap contributors, Overture Maps Foundation」の表記を残す。
- 建物: 国土交通省 PLATEAU 3D都市モデル（高松市 2022年度）。投稿には「3D都市モデル：国土交通省 PLATEAU」と残す
- 標高: 国土地理院 標高タイル（`chart` の遠景だけ AWS Terrain Tiles）
- 写真: 国土地理院の空中写真、Copernicus Sentinel-2。書き方は `SOURCES.md`

## 声

- 字幕の横の波形は `voice.py mix` が書く `vo_env.json` から描く。声を差し替えたら `film.py render` もやり直す。
- `cast` は WORLD（pyworld）で高さ・声道の長さ・抑揚を別々に動かす。分析官は半音2つ低く、システムは中心218Hz・声道を女性の長さにして、金属の響きを足す。抑揚は `cast.F.keep` の倍率で残す（いまは1.0。話し方は人間のまま、質感だけ機械）。強さは `cast.F.mech`（0〜1）。
- Mac の `voice-convert`（Seed-VC）で変えた声を使うときは、行ごとの WAV を同じ名前で置き、`python3 voice.py fx VC wet` で質感だけを足す。
  手本の声は、使ってよいものに限る。依頼元のある作品のキャラクターの声は、このシリーズに流用しない。
- 仮の声（`guide`）は VOICEVOX:剣崎雌雄。確認用で、公開するときは表記と規約の確認が要る。
- 争点のある回は、両者の主張を同じ役が、同じ長さ・同じ調子で読む。
- 次の候補は `CANDIDATES.md`。
