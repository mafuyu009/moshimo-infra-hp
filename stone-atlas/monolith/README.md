# 富士山・重厚版（monolith）

実写の富士山が光の線で開き、同じ輪郭の「1つの巨大な岩」に変わる。赤い線が走って5層に断ち切れ、磨いた鉱物の断面、石柱の棒グラフ、金継ぎ、初日の出と続く。29.75秒、24fps、1080×1920。

`../fuji/`（WebGL版）の小片が舞う演出を、Blender（Cycles）で描く重い石に作り替えたもの。

| ファイル | 役割 |
|---|---|
| `geo.py` | 標高データから岩の富士山を彫り、鉱物の割合と同じ体積の5層に切る |
| `tex.py` | 岩、海、金の筋、5つの鉱物の模様を計算で作る |
| `world.py` / `film.py` | 素材・光・カメラと、7つの場面 |
| `steady.py` | 隣のコマを動きに沿って重ね、描画のちらつきを消す |
| `grade.py` / `finish.py` | 色の仕上げ、実写からのつなぎ、文字 |
| `audio.py` | 音（すべて計算で合成） |
| `timeline.json` | 場面と出来事の時刻。映像と音の両方がこれを読む |

## 書き出し

`MONO` は素材と途中のコマを置くフォルダ（数GB。リポジトリには入れない）。Python には `bpy numpy scipy pillow opencv-python-headless` が要る。

```
export MONO=/path/to/work
python geo.py ../fuji/data/dem.npy $MONO && python tex.py $MONO
python film.py $MONO/raw 720 8            # 続きから再開できる。1コマ約8秒（4コア）
python finish.py $MONO/raw $MONO/jpg       # 既にあるコマは飛ばす。描き直したコマは、前後2コマと一緒にjpg側も消してから実行
python audio.py $MONO/score.wav
ffmpeg -framerate 24 -i $MONO/jpg/%05d.jpg -i $MONO/score.wav -c:v libx264 -preset slow -crf 17 -maxrate 24M -bufsize 48M -pix_fmt yuv420p -c:a aac -b:a 256k -shortest out.mp4
```

## 事実と演出

- 割合は、864年の噴火の溶岩（青木ヶ原、標準試料 JB-3）の測定値。山全体の平均ではない。Fourny et al. 2016, doi:10.1002/2015GC006181
- 層の大きさは割合どおり（体積で合わせた）。層の並びは演出で、実際の溶岩では混ざっている。画面にもその旨を出す。
- 岩に変わった後の山は、縦を1.5倍に伸ばし、谷を深く彫っている。鉱物の色と金の筋も演出。
- 冒頭の写真: "Mt. Fuji." by skyseeker, CC BY 2.0, modified。標高: Mapzen, USGS SRTM。書体: Cinzel（OFL）、Inter（OFL）。
