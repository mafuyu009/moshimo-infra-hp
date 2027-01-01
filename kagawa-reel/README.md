# 香川 海外向け旅行映像「Where art comes ashore.」

主人公は四つ足の黒猫。44秒／1920×1080／24fps（絵は12コマ/秒）。絵・音楽・効果音はすべてコードで生成。タッチは切り絵風（面で割った影、ちぎれ雲、細い縁の光、和紙の繊維）、配色はオリーブグリーン。ナレーションは英語女性の合成音声（Kokoro `af_heart`）。

| 秒 | 場面 | ナレーション |
|---|---|---|
| 0.0 | 夕日の瀬戸内海を眺める黒猫 | In Japan, there is a sea as still as a lake. |
| 4.2 | フェリーの手すりを歩く猫 → 6.3秒から顔のアップ | The Seto Inland Sea. Take the ferry from Takamatsu, |
| 8.4 | 空から見た島々 | and seven hundred islands open up around you. |
| 11.9 | オリーブの実を追って棚田の坂を下る | Naoshima. Teshima. Shodoshima. |
| 15.4 | 海辺のアートと猫 | Here, art stands on the shore, |
| 18.9 | 襖が開き、古民家のアートを見上げる猫 | and waits inside old houses. |
| 22.4 | 栗林公園の橋、和船の舳先の猫、跳ねる鯉 | Back in Takamatsu, one masterpiece is still growing. Ritsurin Garden. |
| 28.0 | 松の手入れと枝の上の猫 | Its pines, shaped by hand for over three hundred years. |
| 32.2 | 抹茶と、菓子をつつく前足 | Stay for tea. |
| 35.0 | 茶屋からの眺め | （音楽のみ） |
| 38.5 | 締め | Kagawa, Japan. Where art comes ashore. |

## 事実の出典
- 栗林公園の松「300年以上手入れ」: VISIT KAGAWA 公式 https://my-kagawa.jp/static/en/ritsurin/special
- 瀬戸内海の島「700以上」（外周100m以上、海上保安庁の集計）: https://japan.visaja.com/en/nature/national-parks/setonaikai
- 画面のアート作品（緑のアーチ、古民家の吊り作品）は創作。実在の作品ではない。

## 作り直し方
1. 絵: `film/`（色は `lib.js` の `C`、切り絵風のタッチと雲は `touch.js`、猫は `cat.js`、場面の秒数は `film.js` の `SC`）
2. 書き出し: `NODE_PATH=$(npm root -g) node render.js fr 0 1` で `fr/` に全コマ
3. 音: `audio/vo.py`（Kokoroのモデルが必要）→ `audio/mix.py`（numpy, scipy, soundfile）
4. ffmpeg で `fr/%05d.jpg`（24fps）と音を結合

フォント: Bricolage Grotesque、Yuji Syuku（ともに SIL OFL 1.1）
