# Deep Time

10秒・縦型(1080×1920、30fps)の3D映像。Three.jsで1フレームずつ計算して描く。無言版と、英語ナレーション＋字幕版がある。

## 書き出し

```bash
npm i
python tools/bake.py assets        # 岩・雲・ノイズを生成（numpy, numba, scipy, pillow）
python tools/score.py              # 音楽・効果音・ミックス（numpy, scipy, soundfile, pyloudnorm）
node tools/render.mjs --from 0 --to 10 --jobs 4          # out/frames/0000.jpg …
node tools/render.mjs --at 1.4,6.2 --s 0.5 --out out/try # 途中の絵だけ確認
ffmpeg -framerate 30 -i out/frames/%04d.jpg -i audio/mix_nonverbal.wav -c:v libx264 -crf 20 -maxrate 24M -bufsize 36M \
  -pix_fmt yuv420p -vf scale=out_color_matrix=bt709:out_range=tv -colorspace bt709 -color_primaries bt709 -color_trc bt709 \
  -c:a aac -b:a 320k -t 10 -movflags +faststart out/deep-time_nonverbal.mp4
```

英語版は `remotion/`。`public/` に `picture.mp4`(無音の映像)、`mix_english.wav`、`archivo.woff2` を置いて `npm i && npm run render`。

## 直す場所

| 変えたいもの | ファイル |
|---|---|
| カットの時刻、カメラ、光、カウンター | `film.js` |
| 地球、大気、粉塵、火球、仕上げの質感 | `shaders.js` |
| ナレーションの文と声 | `tools/vo.py`(Kokoro) → `tools/score.py` の `VO` |
| 字幕 | `audio/captions.json` |

## 素材

地球の昼夜テクスチャはnpmの`three-globe`に同梱のもの(NASA由来)。書体はArchivo(OFL)。参考動画の映像と音は使っていない。
