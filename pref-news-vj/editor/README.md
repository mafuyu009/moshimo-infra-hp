# 音と映像の付け替え画面

「船の体育館」のこれまでの効果音（v2〜v7）と映像効果（写真・粒子）を、部品ごとにON/OFF・付け替えする一時的な編集画面。
ページ: https://claude.ai/artifact/VvTjysSKgHrDrnrWh2YwYy （所有者だけが見られる）

| ファイル | 役割 |
|---|---|
| `clips.py` | その版の音のスクリプトをそのまま実行し、鳴った音を1つずつの部品に切り分ける。部品を足すと元の音に戻る（差 -150dB） |
| `variants.py` | 映像効果の差し替え用のコマを描く（写真なし、別の粒子、線画だけ） |
| `pack.py` | 部品と時刻表を、画面が読む MP3 と `clips.json` にまとめる |
| `index.html` | 編集画面。音は部品を足して、完成版と同じ仕上げ（倍率と山の抑え）を通す |
| `render.py` | 編集結果（`edit.json`）を本番の画質と音質で書き出す |

```sh
for v in base v3 v4 v5 v6 v7; do python3 editor/clips.py $v CLIPS; done   # 合わせて2〜3分
python3 editor/variants.py VFX                                            # 約3分（3並列）
# VFX の各フォルダと本編のコマを、540×960 の mp4 にして SITE に置く（名前は film.mp4 と VFX のフォルダ名）
python3 editor/pack.py CLIPS SITE MIX_ROOT                                # MIX_ROOT/mix3〜mix7 に各版の完成音
python3 editor/render.py edit.json CLIPS SITE FRAMES VFX out.mp4
```

- 編集はページのデータベース（`edits/main`）とブラウザに自動保存される。`json` の中の `items` は [番号, 部品, 元の部品, 時刻, dB, ON]。
- 版ごとの音は、必ずその版の時刻表（events / topic / dialogue）で作る。今の表を使うと別の音になる。
- 部品の足し合わせは、各版の完成音 `mix_novoice.wav` と -61dB 以下の差で一致する。画面の音は MP3 なので、耳で決めたあとの書き出しは `render.py` で行う。
