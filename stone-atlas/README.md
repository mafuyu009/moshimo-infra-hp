# STONE ATLAS（仮）

1か国を、その国を代表する石で見せる縦動画シリーズ。画面の文字は石の名前・産地・国名だけ（英語）。

**最新版は `build/`（石が割れて国を組み立てる・25秒）。** `oneshot/` はその前の版（うねる石の表面と光の柱・20秒）、「第1話：場面表」以降は Blender で作った最初の版（7カット・14秒）の説明。

## fuji：What is Mt. Fuji made of?（23.2秒・1080×1920・30fps・ループなし）

実写の富士山が割れ、鉱物ごとに分かれて棒グラフになり、もう一度混ざって富士山に戻る。最後は初日の出と `HAPPY NEW YEAR 2027`。

| 秒 | 場面 | 画 | 狙い |
|---|---|---|---|
| 0–2.1 | 実写→分解 | 実写の富士山に問い `WHAT IS MT. FUJI MADE OF?`。0.5秒で山だけが割れ始める。手前の木と湖は動かない | 最初の1秒で止める |
| 2.1–3.9 | 寄り | 雪の斜面。欠片が1枚ずつはがれる（実際より遅い再生） | 音と質感で見せる |
| 3.9–5.5 | 引き | 鉱物ごとに5つのかたまりに分かれる | 息継ぎ |
| 5.5–8.1 | 寄り×3 | 石英、かんらん石、酸化鉄が1個ずつ積まれ、数字が増える | 何になるのか気にさせる |
| 8.1–12.9 | 寄り→引き | 輝石と斜長石の柱が伸び、引くとグラフだと分かる | 保存 |
| 12.9–14.9 | 渦の中 | 5種類が混ざる | 転換 |
| 14.9–17.9 | 寄り | ふもとから山頂へ組み上がる。`5TH STATION 2,305 m`、`SUMMIT 3,776 m` | 登った人のコメント |
| 17.9–23.2 | 引き | 初日の出、`HAPPY NEW YEAR 2027`。この絵のまま終わり、音も余韻で消える | シェア |

    python dem.py data/dem.npy                                 # 実際の標高を取得（32km四方）
    python plate.py photo/fuji.jpg data                        # 写真を縦長に広げ、山・木・空に切り分ける
    python pieces.py data                                      # 山を3,712個の欠片に切る
    node render.mjs --at 0,1.2,6.5,11.6,21 --out out --sheet out/sheet.png    # 静止画（--fast で粗く速く）
    python audio.py mix.wav
    node render.mjs --work frames --jobs 4 --audio mix.wav --out film.mp4     # 止まっても続きから再開

- **写真と立体の重ね方**：写真の稜線と実際の標高を照合して、撮影位置を割り出した（山頂から北東へ約11.5km、`camera.json`）。同じ位置から立体を見ると、写真と輪郭が重なる（平均4.7px差）。写真を各欠片に貼ってあるので、動いた瞬間に写真そのものが割れて見える。
- **写真に加えた加工**：縦長にするため空を上に延ばし、下に湖と映り込みを描き足した。実際のこの場所に湖が見えるわけではない。手前の木は別の層（`data/trees.png`）に切り抜き、木に隠れていた山肌と山の後ろの空は色を補って描き足した。木の先から伸びる1〜2画素の細い枝は消してある。
- **欠片の数＝配分**：3,712個を鉱物の重量比で割り振っているので、棒の高さは積んだ個数そのもの。
- **配分の出典**：富士山の青木ヶ原溶岩（864年の噴火）から作られた標準試料 JB-3 の実測値（X線回折、重量％）。Fourny et al. 2016, doi:10.1002/2015GC006181, Table 2。**この溶岩1試料の値で、山全体の平均ではない。** 輝石は3種類の合計、斜長石は論文では andesine（An48）、酸化鉄は ulvöspinel。
- 石の色と透明感は演出。高さは実寸比で、誇張していない。湖面は標高1,720mに置いた架空のもの。

**公開時のキャプションに入れる出典**

    Photo: "Mt. Fuji." by skyseeker, CC BY 2.0, modified (flickr.com/photos/skyseeker/300856592)
    Mineral data: Fourny et al. 2016 (lava of the AD 864 eruption). Terrain: Mapzen, USGS SRTM.

## build：Australia / Opal（25秒・1080×1920・30fps・ループ）

構成は OP（輝く表面）→ A（割れて色ごとに分かれる）→ B（欠片が国を組み立てる）→ C（名物と看板に光が巡る）→ ED（完成し、最後の光が冒頭へ戻る）。石の表面は動かさず、光だけが走る。

| 時間 | パート | 画面 | 音 |
|---|---|---|---|
| 0–2.9 | OP | 石の表面を光の帯が走り、しわ・粒・ひびが順に輝く | 左から右へ抜ける風の音、ガラスの粒 |
| 2.9–6.5 | A | 中央から割れ、欠片が緑・青・黄の3つの流れに分かれる | 石の割れる音が外へ走る。3つの和音 |
| 6.5–9.1 | B | 欠片が吸い寄せられ、大陸がはまっていく。9.5秒に `OPAL` | 欠片が1つはまるごとに1音 |
| 9.5–13.2 | B | 東海岸へ寄り、山 → 街 → 木の順に組み上がる | 1秒に4音の静かな拍 |
| 13.1–17.5 | C | 採掘場、看板 `OPAL`、大きなオパールが組み上がり、光が巡る | 和音で着地、ガラスの倍音 |
| 17.5–23 | ED | 引いて国の全景。主な産地に光の柱、`OPAL`、20.6秒に `AUSTRALIA` | 柱ごとに1音、和音 |
| 23–25 | ED | 石の中へ落ち、割れ目が光って閉じ、冒頭の一枚石に戻る | 上昇する風、冒頭へつながる |

Python に `numpy scipy pillow shapely fonttools mapbox_earcut`、Node に Playwright、ほかに ffmpeg と Inter Display（看板の文字の形に使う）が要る。`build/` の中で実行する。

    python pieces.py ../assets/AUS.json data        # 国と街と看板を約4300個の欠片に切る（国を組み立てるのは約4000個）（約12秒）。最初に必ず実行
    node render.mjs --at 0,4,12,16 --out stills --sheet sheet.png     # 静止画の一覧。--fast で半分の大きさの下書き
    python audio.py mix.wav                          # 音。pieces.bin から着地の時刻を読む
    node render.mjs --work frames --out film.mp4 --audio mix.wav --jobs 4   # 全編（4コアで約20分）。止まっても続きから再開

- 時刻は `timeline.json` に集約。欠片の動きは `pieces.vert.glsl`、石の色と光は `stone.glsl`、カメラ・海・柱・文字は `film.js`。
- `crack`、`ground`〜`works` を変えたら `pieces.py` を、どの時刻を変えても `audio.py` を実行し直す。
- 起伏は実際の標高（`dem.py` で取得済みの `data/dem.npy`）。高さは見やすいように大きく誇張している。山の結晶は標高の高い所ほど多く大きい。
- 街の位置は実際の8都市の緯度経度。ビルの数と高さ、木の並び、採掘場の形は見た目で決めたもの。看板と大きなオパールは架空。
- ウルルとシドニー・オペラハウスは、先住民の聖地・商標の扱いがあるため入れていない。
- **公開時の表記**：`Terrain: Mapzen; © Commonwealth of Australia (Geoscience Australia) 2017; USGS; NOAA ETOPO1`。輪郭は Natural Earth（表記不要）。

## oneshot：Australia / Opal（20秒・1080×1920・30fps・ループ）

凍りたての海氷を真上から撮った空撮リールの作風（1ショット、暗い青緑、斜めのひび、板ごとの明暗、革のような表面、うねる光だまり、静かな音）を取り入れた版。参考の映像・音は使っていない。

| 時間 | 画面 | 音 |
|---|---|---|
| 0–4.8 | ひび割れた暗い石の表面。うねりで光だまりが動き、奥からオパールの色が増えていく | 水のうねり、氷が鳴る高い音、石のきしみ、ガラスの倍音 |
| 4.8–11 | 止まらずに引いていく。大陸の形が見える9.8秒に `OPAL` | 低い響きが広がり、和音へ |
| 11–13.6 | カメラが傾き、厚みのある石の板だと分かる。12.1秒から主な産地に光の柱が1本ずつ立つ | 柱ごとにガラスの音と、立ちのぼる空気の音 |
| 13.6–17.3 | 柱5本がそろい、14.3秒に `AUSTRALIA` | 余韻 |
| 17.3–20 | 石の中へ落ちていき、冒頭の絵に戻る | 風のような上昇音。音も冒頭へつながる |

    python oneshot/prep.py assets/AUS.json oneshot/data                       # 輪郭を距離の地図に変換（変換済み）
    node oneshot/render.mjs --at 0,5,14 --out stills --sheet sheet.png        # 静止画の一覧。--fast で半分の大きさの下書き
    python oneshot/audio.py mix.wav                                           # 音（numpy, scipy）
    node oneshot/render.mjs --work frames --out film.mp4 --audio mix.wav --jobs 3   # 全編。止まっても続きから再開

- 絵は `stone.glsl`（石の表面）と `film.js`（カメラ、文字）、時間は `timeline.json`。すべて時刻 t の関数で、うねりは20秒で整数回なのでつなぎ目が出ない。
- 光の柱は `data/sites.json`（産地の緯度経度、高さ、名前を出すか）。変えたら `prep.py` を実行する。柱の高さは見た目で決めたもので、産出量の比ではない。
- 産地の根拠：Geoscience Australia「Opal」（2025-05-14 更新）。世界のオパールの大部分は Coober Pedy と Lightning Ridge 産。ほかに Andamooka、クイーンズランドの中心地 Quilpie・Yowah・Winton を挙げている。Yowah は Quilpie に近く重なるため、Mintabie（同資料に記載あり）とともに柱を省いた。
- 別の国へ変えるときは、`prep.py` の国の範囲と開始位置、`data/sites.json`、`stone.glsl` の `hue` と地の色、`film.js` の文字を変える。
- 国の輪郭は Natural Earth（パブリックドメイン）。この版は衛星写真を使っていないので、Copernicus の表記は不要。

## 第1話 Australia / Opal：場面表

| 時間 | 場面 | 画面 | 音 |
|---|---|---|---|
| 0–1.5 | 1 Crack | 1コマ目から光が割れ目を走り、0.5秒で大きく割れる | 打撃音、石の割れる音 |
| 1.5–4 | 2 Peel | 鉄鉱石の皮がはがれ、オパールが画面を埋める | 石片の乾いた音 |
| 4–6 | 3 Close-up | オパールの表面すれすれを横移動。細い筋、色の層、光の点滅を見せる | ほぼ無音、ガラスの倍音 |
| 6–8.5 | 4 Mirror | 上＝石の断面、下＝シャーク湾の衛星写真。石の境目は実際の海岸線の上下反転 | 水の音へつなぐ |
| 8.5–11 | 5 Cut | 金の光が海岸線をなぞり、余分な石が水に落ちる | 金属の一音、着水 |
| 11–13 | 6 Reveal | 大陸の形が現れる。`AUSTRALIA / Opal` | 余韻のある和音 |
| 13–14 | 7 Close | 皮が戻り、割れ目だけが光って冒頭へ | 冒頭の唸りへ |

## 使い方

Python 3.13 の仮想環境に `bpy==5.3.1 shapely rasterio pillow` を入れる。

    python fetch_assets.py assets                              # 国の輪郭と衛星写真を取得（取得済み）
    python scene.py assets frame.png 12.2 67 20 4              # 12.2秒の1コマ（67%・20サンプル・4スレッド）
    python render.py work out.mp4 40 8 24 4                    # 全編（40%・8サンプル・24fps・4並列）。止まっても続きから再開
    python audio.py out.wav                                    # 効果音だけ
    python compose.py assets frame.png out.png 12.2            # 上下分割と文字を合成

`scene.py` の絵はすべて時刻 t の関数。原石の割れ方は `CRACK` で変えられる（初期の割れ方はドクロの顔に見えたため変更した）。

## 出典・表記

- 衛星写真：Sentinel-2（2025-09-27 撮影）。公開時に `Contains modified Copernicus Sentinel data 2025` と書く。
- 国の輪郭：Natural Earth 1:50m（パブリックドメイン）。択捉島・国後島はロシア側なので、日本の回は別データにする。
- オパール：1993-07-23 に国の宝石に制定（豪首相内閣省）、貴重オパールの世界生産の約95%（Geoscience Australia）。
- オパールと岩の質感、地形以外の絵はすべてコードで生成。写真素材は使っていない。音もすべて計算で合成し、既存の曲や音源は使っていない。
