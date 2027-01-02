# ものがたり7本 — 手描きの顔がつく、机の上の科学

`../desk/`（中野サンプラザの別演出）と同じ見せ方で、「もしも」シリーズとは別の題材を7本。
実写のような静物に、手描きの線で顔と棒の腕をのせる。物とカメラはほぼ止めて、ポーズだけをパッと切り替える。

| | 題名 | 尺 | 世界 |
|---|---|---|---|
| `toast.py` | なぜ、いつもバターの面から落ちる？ | 25.2秒（ゆっくり版 39.0秒） | 朝の台所のどたばた。トースト・バター・ジャム・いす・ねこの手 |
| `ice.py` | この氷が、とけたら水は、あふれる？ | 26.2秒（ゆっくり版 41.4秒） | 夜の机の静かなクイズ。氷・グラス・手紙 |
| `honey.py` | なぜ、はちみつは、くさらない？ | 25.6秒 | 夜の台所のラウンジ。はちみつ・牛乳・手描きの菌 |
| `can.py` | たたいたのに、なぜ、ふき出す？ | 25.4秒 | 原っぱのピクニック。缶・マグ・手描きの指 |
| `mochi.py` | なぜ、もちは、ふくらむ？ | 25.4秒 | 雪の庭の縁側。もち・しょうゆ差し |
| `ketchup.py` | ケチャップは、なぜ、急に、ドバッ？ | 25.4秒 | 赤い壁の洋食屋。オムライス・ケチャップ・手描きの指 |
| `miso.py` | なぜ、おわんは、勝手にすべる？ | 25.4秒 | 緑の壁の、黒いぬりの卓。おわん・ごはん茶わん |

どちらも 1080×1920・30fps。最後のコマが最初の問いへ戻る形にしてある（ジャムも落ちる／また凍らせる／スプーンが入ってあふれる／カシュッと開く／次のもちが網にのる／指がまた押す／また右へすべる）。

## 作り方

```
pip install bpy==5.2.6 skia-python numpy scipy pillow OpenEXR      # bpy は Python 3.13
export EP=nakano                                                    # ../desk の道具が使う設定（中身には関係しない）

# 1. 絵（Blender Cycles・CPU）。SHOT[:a-b]。--keep で続きから
python shoot.py PLATES fall:0 --size 1.0 --spp 30 --thr .06         # 0番のコマは画面全体
python shoot.py PLATES fall:1-19 --size .85 --spp 16 --thr .08      # 以降は動く範囲だけ
#   トースト: fall(20) bath(26) edge(12) room1 splat pile(13) tall spin(36)
#   氷:       glass(27) close night(2)   … --spp 48 / 24
#   はちみつと缶は shoot2.py（使い方は同じ。--threads 2 を付けて2場面を並べると速い）
#   はちみつ: hook(21) pair(11) surf gauge … --spp 48 / 24
#   缶:       burst(20) duel(10) talk crowd … --spp 30 / 15

#   もち・ケチャップ・みそ汁は shoot4.py: grill(30) duo(6) / splat(20) table(4) / slide(27) pair2(2) … 0番は --spp 48、動く範囲は --size .85 --spp 16

# 2. 現像 → 確認 → 書き出し
python toast.py bake PLATES
python toast.py sheet PLATES 一覧.jpg 1.0 5.4 10.5 17.9
python toast.py render PLATES v.mp4 [--from 秒 --to 秒]             # 分けて並べて書き出せる
python toast.py cover PLATES cover.jpg

# 3. 音（全部、計算で合成。サンプル素材なし）
python snd.py toast PLATES OUT                                       # mix / mix_na（声なし）/ sfx（効果音だけ）
python snd2.py honey PLATES OUT                                      # はちみつと缶はこちら
python snd3.py mochi PLATES OUT                                      # もち・ケチャップ・みそ汁はこちら
```

- `shapes.py` 形の式（食パン・溶けるバター・氷）。氷は、体積の約8.3%がいつも水の上に出る高さを計算して浮かべている
- `shapes2.py` / `shoot2.py` / `snd2.py` はちみつと缶のぶん（流れるはちみつ、泡、1,031本の缶の並び）
- `shapes3.py` / `shoot4.py` / `snd3.py` もち・ケチャップ・みそ汁のぶん（ふくらむもち、卵の面を流れるケチャップ、おわんの外を流れるみそ汁）
- `shoot.py` 材質・部屋・カメラ・動き　`play.py` 7本に共通の土台（現像・顔・字幕・書き出し）
- 台詞・ポーズ・文字の時刻は `toast.py` / `ice.py` の表だけで決まる。音もそこから拾う

## 早口と尺

声は**1.7倍の早口が基本**（`play.py` の `Clock.RATE`）。声の高さは変えず、1音の長さだけを詰める。
場面の速さは `toast.py` / `ice.py` の `C.set([(台本の時刻, 速さ), …])` で決める。台詞の多い場面は1.7倍、
「ベチャ。」の沈黙や最後の出典など、間が要る所は1.15〜1.5倍に抑えている。
台詞・ポーズ・文字・音の表は元の時刻のまま書き、仕上がりの時刻へは自動で直る。`PACE=slow` を付けると詰める前の速さに戻る。
字幕の枠に入りきらない長い台詞は、枠に収まるまでさらに速くなる（いちばん速いのは「イギリスの学校で、9,821回落とした」の約2.5倍）。
題名や結論など主な画面の文字も、語りの声（`N`）か登場人物が読む。

`honey.py` から後の5本は、はじめから仕上がりの秒で書いた（`C.set([(0, 1.)], DUR)`）。1.7倍で言い切れる枠だけにしたので、それより速い台詞は無い。

## SNS 用の画像

サムネ7枚・アイコン・ハイライトの表紙4枚・YouTube のバナーは、動画とは別に `shoot3.py`（絵）と `sns.py`（顔と文字）で作る。

```
python shoot3.py SNS/t5 cov_toast --spp 48      # cov_ice / cov_can / icon_toast も同じ。はちみつは honey.py の絵（hook の20番）を使う
python toast.py bake SNS/t5
python sns.py SNS 出力先 [toast|ice|honey|can|mochi|ketchup|miso|icon|high|banner]
```

- もち・ケチャップ・みそ汁の絵は `shoot4.py` の `cov_mochi` `cov_ketchup` `cov_miso`（置き場は t6 / t7 / t8）
- 目の高さは7本とも y≒1330。一覧で並んだとき目が横一列になり、同じ人の投稿だと分かるようにするため
- 一覧は3:4で、上下240pxが切れる。文字と顔は y 240〜1680 に入れる
- 文字は2行・合わせて12字ほど。1本1色で、登場するのは1人だけ

## 事実と出典

**トースト**
- 腰の高さの皿からすべり落とす実験で、9,821回中6,101回（62%）がバターの面から着地。
  R. A. J. Matthews, "Testing Murphy's Law: Urban Myths as a Source of School Science Projects", *School Science Review* 83(302), 2001
- 食卓の高さ（約75cm）では回転が足りず、バターの面が下になりやすい。避けるには高さ約3mが要るという計算。
  R. A. J. Matthews, "Tumbling toast, Murphy's Law and the fundamental constants", *European Journal of Physics* 16, 1995
- 落下時間 約0.4秒は √(2×0.75m÷9.81) = 0.39秒 の計算
- 「いつも」は問いかけの言い回しで、実際は62%。画面でも必ず数字を見せる。回転の図は模式

**氷**
- 水に浮いた氷がとけても水位は変わらない（アルキメデスの原理）。
  国立環境研究所「気候変動適応情報プラットフォーム」Q&A <https://adaptation-platform.nies.go.jp/climate_change_adapt/qa/pdf/i3.pdf>
- 凍ると約9%ふくらむ: 0.9998 ÷ 0.9167 = 1.091（0℃の水と氷の密度）
- 真水の氷を真水に浮かべた場合の話。海の氷や陸の氷の話ではない（画面に注記）

**はちみつ**
- 100g中、水分17.6g・炭水化物81.9g。日本食品標準成分表（八訂）「はちみつ」
- 糖度が高く水分活性が低いこと、弱酸性であることから菌が増えにくい。製造業者の多くが賞味期限を充填後2年としている。水分が増えると発酵する。
  全国はちみつ公正取引協議会（2023年12月）
- 1歳未満の赤ちゃんには与えない（画面に注記）。厚生労働省 <https://www.mhlw.go.jp/stf/seisakunitsuite/bunya/0000161461.html>
- 「くさらない」は問いかけの言い回しで、画面では「ふえにくい」と言い直す。牛乳の「あさって」は話の中の設定

**缶**
- 330mlのビール1,031缶を無作為に分け、2分ふって、横を3回はじいてから開けた実験。ふった缶での差は平均0.159gで、統計的な差なし。
  E. Sopina ほか, "To beer or not to beer: does tapping beer cans prevent beer loss? A randomised controlled trial", arXiv:1912.01999, 2019
- 効くのは泡が落ち着くまで待つこと。何分待てばよいかは、論文でも今後の課題
- 泡のしくみは論文の考察から。ビール以外の炭酸では試されていない。吹き出す量は絵の誇張（画面に注記）

**もち**
- 100g中、水分44.5g。日本食品標準成分表（八訂）増補2023年「もち」（食品番号01117）
- 水が水蒸気になると約1,700倍: 100℃・1気圧の水蒸気の比体積 約1.67m³/kg と、水 約1L/kg からの計算（水1gが約1.7L）
- ふくらむのは、生地の中の水の気化による膨張と、生地の物性のつりあいによる。西谷ほか（2005）*J. Appl. Glycosci.* 52(2), 129（対象は米菓なので、画面にも「米菓の研究」と書いた）
- 「小さく切り、ゆっくりかんで」は東京消防庁の呼びかけ。丸い窓の中は模式図

**ケチャップ**
- しぼると中の空気が縮んで力をため、中身が減って抵抗が小さくなると、しきい値をこえて一気に出る。
  C. Cuttle, C. W. MacMinn, "Dynamics of compressible displacement in a capillary tube", arXiv:2112.12898, 2021／オックスフォード大学 工学部の記事 <https://eng.ox.ac.uk/news/new-mathematical-model-could-help-avoid-spattering-squeezy-sauce-bottles>
- 対策（ゆっくりしぼる、残りわずかならふたを外して広い口から出す）も同じ記事から
- 実験は細いガラス管と油で、ケチャップそのものではない（画面に注記）。ばねの図は模式

**みそ汁**
- 底に水がつき、机との間の空気が汁の熱でふくらんで、おわんが持ち上がり、摩擦が減る。日本科学未来館 公式X（2021年2月7日）<https://x.com/miraikan/status/1358249126748692482>
- 約3℃で足りる: 閉じこめた空気の圧力の増え方 3/293×101,325Pa ≒ 1,037Pa、底の内径5.5cmの面積 23.8cm² をかけて約2.46N ≒ 251g。空気がもれない場合の目安（画面に注記）
- 「底の水をふいてみて」は、上のしくみからの提案で、実験で確かめた数字は無い

## 権利
- 文字: Yusei Magic、Zen Maru Gothic（どちらも SIL OFL）
- 台所の環境光: Blender 付属の studiolight `interior.exr`（CC0）
- 登場する物・絵・音は、すべてこのコードで作ったもの
