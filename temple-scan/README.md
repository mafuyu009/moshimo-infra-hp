# TEMPLE SCAN 01: Tō-ji

地球儀から京都の東寺まで切れ目なく寄り、五重塔を分析する縦動画（1080×1920、30fps、31.25秒）。
絵、BGM、効果音はすべてコードで計算していて、写真・映像素材・既存の曲は使っていない。英語ナレーションは合成音声。

## 場面
| 秒 | 場面 | 見せるもの |
|---|---|---|
| 0〜5.0 | 01 LOCATE | 地球儀 → 日本 → 京都盆地 → 境内の真上（1カット） |
| 5.0〜7.5 | | 街並みが立ち上がり、境内を朱色で囲む。796年創建 |
| 7.5〜10.0 | 02 PLAN | 南大門・金堂・講堂・食堂が一直線に並ぶ |
| 10.0〜13.75 | 03 HEIGHT | 下から走査して高さ54.8m、軒の出5.2m |
| 13.75〜16.9 | 04 FLOORS | 5つの層に分かれ、また積み重なる |
| 16.9〜20.0 | 05 PILLAR | 透視して心柱。3本の幹を継ぎ、相輪だけを支える |
| 20.0〜24.4 | 06 QUAKE | 層ごとに別々に揺れる。地震で倒れた回数は0 |
| 24.4〜28.4 | 07 FIRE | 火災で4回焼失（1055・1270・1563・1635）、そのたびに再建 |
| 28.4〜31.25 | | 夜の五重塔と題字 |

時刻はすべて `timeline.json` にあり、絵と音の両方がこれを読む（96BPM、1拍0.625秒）。

## 作り方
```
npm install
node render.mjs --at 0,8.7,21.9 --out out/stills --sheet out/sheet.png     # 静止画で確認
python3 voice.py <kokoro model dir> vo/male 16 1.02 .96                    # 任意。台本を変えたときだけ。女声は vo/female 3
python3 audio.py out/mix.wav vo/male out/stems                            # numpy, scipy, ffmpeg。out/stems に声・BGM・効果音を別々に出す
node render.mjs --work out/frames --jobs 4 --audio out/mix.wav --out out/film.mp4
```
書き出しは途中で止めても、済んだコマを飛ばして続きから再開する。絵を直したら `out/frames` の該当コマを消してから実行する。
地図データを作り直すときは `fetch_overture.py` で取得し、`prep.py <取得先> data` で変換する。

## ファイル
- `film.js`：カメラ、場面、画面の文字
- `pagoda.js`：五重塔と堂の立体
- `gfx.js`：線・面・地形の描画と、画面を斜めから接写したような仕上げ
- `audio.py`：BGMと効果音の合成、ナレーションの機械的な加工、音量の調整
- `narration.json`：ナレーションの台本と読み始めの時刻、固有名詞の読み方、ロボット声の強さ（`robot`、0〜1）
- `voice.py`：台本を合成音声で読む。`vo/` に加工前の声（男声・女声）が入っている
- `data/`：変換済みの地図データ

## 事実の出典
- 高さ約55m、4度の焼失、地震で倒れていないこと、各層が別々に動くこと：[東寺公式](https://toji.or.jp/en/inside/pagoda.html)
- 焼失年1055・1270・1563・1635、1644年再建：[京都市埋蔵文化財研究所 講座資料](https://kyoto-arc.or.jp/News/s-kouza/kouza261.pdf)
- 軒の出 約5.2m、基壇を含む高さ56m：[同研究所 リーフレット336](https://kyoto-arc.or.jp/news/leaflet/336.pdf)
- 釘に頼らない継ぎ手、3本を継いだ心柱が相輪を支えること：[観光庁 多言語解説文](https://www.mlit.go.jp/tagengo-db/en/R1-00304.html)
- 54.8mは基壇の上面から相輪の先まで。創建796年は寺伝による

## 近似・模式のところ
- 塔の形は、公表されている高さと軒の出、写真から測った比率で組んだもので、実測図ではない。組物や窓は簡略化している
- 堂と周辺建物の輪郭は地図データ、高さは一部が推定
- 地震の揺れは仕組みを示す模式で、幅を大きく誇張している（画面に `MOTION EXAGGERATED` と表示）。周期1.6秒は二次資料の値
- 火災の広がり方は演出

## ナレーションの声
[sherpa-onnx](https://github.com/k2-fsa/sherpa-onnx) の `kokoro-multi-lang-v1_0`（Apache License 2.0）で生成した合成音声。実在の人の声ではない。

## 投稿するとき
画面の最後に入れてあるが、キャプションにも次を書く。
`Map data © OpenStreetMap contributors, Overture Maps Foundation. Terrain: Mapzen / AWS Terrain Tiles. Natural Earth.`
