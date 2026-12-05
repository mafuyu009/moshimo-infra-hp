# 麒麟リールは Blender で設計し AI で仕上げる

参考リール（@bywind_art、By Wind | 往事随风）は、**Blender ではなく AI 動画生成で作られた作品**である。2026 年 12 月 5 日時点で 1,390 万回再生されている。投稿者は自分を「AI Filmmaker & Prompt Artist」「Higgsfield Partner | PixVerse CPP」と紹介し、このリールに #AIArt を付けている。同じ題材の後続作には「Created with @higgsfield.ai」と明記している。つまり「この絵を出している Blender の技術」はそもそも存在しない。一方、Blender で「AAA／UE5 シネマティック風」の絵作りを教えるクリエイター（Gleb Alexandrov、Kaizen、CG Boost、Extra 3d、カミワダ テルなど）を調べると、教えている内容はほぼ同じ 3 点に集約される。光源に理由を持たせたライティングと霧、AgX と EXR を前提にした控えめなグレーディング、レンズ由来の後処理である。神社の環境と全体のルックは、無料から数千円の教材とアセットで再現できる。再現が難しいのは、参考リールの主役にあたる「写実的な霊獣」のほうだ。毛、リグ、四足のアニメーションまで含めて麒麟を作り込む方法を体系的に教えているクリエイターは見つからなかった。純 Blender で一人で参考品質に届かせるには、数百時間かかる見込みである。純 AI なら数日・数千円で近い質感に届く。ただし、角や四肢の破綻、左右の反転、部分修正ができないこと、モデルの提供終了、AI ラベルが必須になることが弱点になる。推奨するのは**ハイブリッド**である。麒麟・神社・カメラは Blender で設計して自分の資産として持ち、最終の質感は Seedance 2.5 か Kling 4.0 に描かせる。末尾の段階フローでは、同じショットを両方の方式で作り比べる「パイロット比較ゲート」でルートを確定させる。急ぎでない今は、モデルの世代が変わっても使い回せる麒麟のデザインと Blender アセット、それにルックのテンプレートの構築に時間を使うのが最も効率が良い。

## 1,390 万再生の参考リールは AI 映像作家の作品だった

参考リール DeaCPNhsXfm の投稿者は **By Wind | 往事随风（@bywind_art）**である。2026 年 10 月 12 日の投稿で、12 月 5 日時点の数字は**再生 13,902,183 回・いいね 789,555・コメント 1,749** ([Instagram reel](https://www.instagram.com/reel/DeaCPNhsXfm/))。プロフィールには「AI Filmmaker & Prompt Artist」「Higgsfield Partner | PixVerse CPP」とあり、フォロワーは約 9.1 万人 ([Instagram プロフィール](https://www.instagram.com/bywind_art/))。このリールのキャプションにツール名は出てこないが、#AIArt が付いている。同じ系列の後続作には「🎬 Created with @higgsfield.ai」と #Higgsfield が明記されている ([Instagram post](https://www.instagram.com/p/Dgiz807gUzH/))。Instagram・Facebook・X・YouTube・Bilibili・genFEED を調べたが、Blender や Unreal のチュートリアル、講座、制作のブレイクダウンはどこにもなかった。Bilibili の紹介文には「以AI为笔（AI を筆として）」東洋神話と映画の世界を再構築する、と書かれている ([Bilibili](https://space.bilibili.com/3494360777754763))。

依頼の前提だった「ハイエンドなゲームに見える Blender の 3DCG」は、ここで崩れる。このリールの UE5 シネマ風の質感は、ゲーム CG や映画 VFX の映像を学習した動画生成モデルが出したものと見るのが自然である。Higgsfield は Kling、Seedance、Veo など 35 以上のモデルとツールを 1 つのサブスクにまとめて提供している ([Higgsfield blog](https://higgsfield.ai/blog/5-Best-AI-Video-Models-2026-Tested-Compared))。さらに Cinema Studio という自社ツールで、カメラボディ、レンズ、絞り、30 種以上のカメラムーブを指定できる ([Higgsfield Cinema Studio 4.0 guide](https://higgsfield.ai/blog/cinema-studio-4-0-complete-guide))。ただし、このリールがどのモデルを使ったか、何カット・何秒か、音楽は何かは確認できていない。調査環境から Instagram の動画本体にアクセスできなかったためで、本レポートでの映像の描写はキャプションに基づいている。後述のゲート G0 で、ユーザー自身がフレームを保存しておく必要がある。

題材の一致にも注目したい。キャプションによれば、雪に覆われた峰と「天门（天の門）」の下で、ひとりの女性の旅人が、雪山から現れる一角の霊獣「角端」を見上げる構成になっている ([Instagram reel](https://www.instagram.com/reel/DeaCPNhsXfm/))。日本語版 Wikipedia は『東洋画題綜覧』を引いて、麒麟の毛色による呼び分けを挙げている。聳孤（青）、炎駒（赤）、索冥（白）、**角端（黒）**、麒麟（黄）である ([ja.wikipedia 麒麟](https://ja.wikipedia.org/wiki/%E9%BA%92%E9%BA%9F))。つまり参考リールは、実質的に「麒麟の一族と人物が相対する」作品だ。ユーザーの最終目標は、この文法をそのまま日本の神社に移すことになる。By Wind の作品群には共通の型がある。山のような神獣と、赤や白の衣を着た小さな女性を並べるスケール対比。雲海・雪山・天門・石段という舞台。漢英併記の詩句のキャプションを、視聴者への問いかけで締める構成。尺は、確認できた例では 15 秒だった ([genFEED](https://genfeed.co/video/9c79eb93-8b66-45af-9fd1-83bc26bbce66))。

ただし、1,390 万再生は品質だけで得た数字ではない。同じ作者の作品でも、飛廉は 371 万再生、巴蛇は 158 万再生、12 月初めの新作は数千〜37 万再生にとどまる。12 月 4 日だけで 7 本以上を投稿している ([Dd1NsCDhq4R](https://www.instagram.com/p/Dd1NsCDhq4R/)、[Dd3TYGOBr-t](https://www.instagram.com/p/Dd3TYGOBr-t/)、[プロフィール](https://www.instagram.com/bywind_art/))。ヒットが一部の作品に集中しており、AI で大量に作って当たりを待つ構造が読み取れる。この作者から学べるのは構図、題材、尺、キャプションの型であって、Blender の技術ではない。また、手作業の多い制作では投稿本数で張り合えない。同じ品質の絵に加えて、「自分が所有する麒麟」と「シリーズとしての一貫性」で差をつける必要がある。

## Blender 発信者の「ゲーム品質」レシピは光・トーンマップ・レンズに収束する

参考リールが AI 製だとしても、「3DCG をゲーム品質に底上げする」という目標そのものは Blender で追える。2025〜2026 年に、現行の Blender 5.x でこのルックを具体的に教えているクリエイターを英語圏と日本語圏で調べ、本作との関係で整理すると次の表になる。

| クリエイター（YouTube 登録者数、2026-12-05） | 本作に効く技術 | 再現性の評価 | 入手コスト |
|---|---|---|---|
| [Gleb Alexandrov / Creative Shrimp](https://www.youtube.com/watch?v=GUbL_gVU2cU)（24.2 万） | 光源に理由を持たせるライティング、手で置く擬似 GI、EXR を前提とした無料のポスト処理チェーン、EEVEE でのクリーチャーのライティング | 高い。ノード一式が無料で公開されている | 無料（EEVEE 講座は $65） |
| [Kaizen](https://www.youtube.com/watch?v=0OVEJVbklV0)（27.2 万） | 「被写体・光・カメラ」の三要素、弱い HDRI＋ゴボ付きのエリアキー＋バウンス＋薄いボリューム、カメラリグ、グレインとビネット | 高い。手順が具体的 | 無料の動画が中心 |
| [CG Boost](https://www.youtube.com/watch?v=XTRGahRzIns)（41.5 万） | EEVEE の品質設定と速度の関係、シネマティックトレーラーの制作過程、ショット設計 | 高い | 講座 $69 |
| [Extra 3d](https://www.youtube.com/watch?v=AoGPxjgqVYE)（4.77 万） | スキャン素材を使った EEVEE のフォトリアル表現、ワンクリックで掛かるシネマティック用コンポジター、MetaHuman の Blender への取り込み | 中。素材の質に左右される | アドオンは有料（価格は未確認） |
| [FR3NKD](https://fr3nkd.gumroad.com/l/fymrgl)（0.15 万） | 既定の状態で UE5 風に見えるポスト処理のノード | 低〜中。QuickCinema は Blender 4.5 専用で、現在は販売停止中 | — |
| [Poly Hammer](https://www.youtube.com/watch?v=zMQnvucjEbY)（6.44 万） | MetaHuman を Blender でレンダーする | 中。ベータ版で、自分でのコンパイルが必要 | 基本は無料、Pro は $79 |
| [カミワダ テル](https://www.youtube.com/watch?v=0uMz-HwM6Mg)（2.41 万） | 解説付きのメイキング「Blender で作る幻想的な神社風景」 | 静止画なら高い。動画にするには Photoshop の仕上げ工程を置き換える必要がある | 無料（Coloso に講座あり） |

中でも完成度が高いのは Gleb のポスト処理チェーンである。AgX（Base Contrast）を前提に、露出補正、フィルム調の S 字カーブ、Tune Image での彩度ブースト、最も明るい画素だけを光らせる Glare、ぼかしを混ぜた拡散光、色収差、パワーウィンドウ、非対称のビネット、HSV での脱色、色温度の調整、の順に重ねる。入力は必ず EXR にするよう指示しており、Standard のビュー変換は「とても嫌なデジタル的な形でハイライトを飛ばす」と退けている ([YouTube](https://www.youtube.com/watch?v=GUbL_gVU2cU)、[無料ファイル](https://creativeshrimp.gumroad.com/l/postpro))。Kaizen のライティングはこうだ。弱い HDRI を土台に、ゴボを付けたエリアライトをキーにし、補助のエリアライトとバウンス板を置き、密度をごく低く異方性を高くしたボリュームのキューブで空気感を出す。レンズ歪みは「ごく小さい値でないと嘘っぽくなる」と注意している ([YouTube](https://www.youtube.com/watch?v=0OVEJVbklV0))。日本語圏では、カミワダ テルの神社メイキングが本作に最も近い題材である（2025-12-30 公開、35.6 万再生）。Blender 4.5.2 で作り、Botaniq、Real Water、One Click Damage、Pencil+4 Line を使い、仕上げを Photoshop で行っている ([YouTube](https://www.youtube.com/watch?v=0uMz-HwM6Mg))。

### 7 つの技法のうち、安く効くのは上位 3 つ

各クリエイターが強調する頻度と重みから、技法を効果の大きい順に並べた。①光源に理由を持たせたライティングと大気（霧）、②フィルム調のトーンマッピングと控えめなグレーディング、③レンズ由来の不完全さ（ブルーム、色収差、ビネット、グレイン、フレア）、④被写体とアセットの精度、⑤カメラとショット設計、⑥レンダー設定とノイズ除去、⑦AI による質感向上パス（評価が割れている）。これは筆者の総合判断であり、視聴者評価のような定量研究ではない。①〜③は既存のシーンに後から安く足せるので、クリエイターたちは「最も大きな底上げ」として扱っている。Blender 5.3（2026 年 11 月）では、エフェクトスタック型のコンポジターと、ワンクリックで掛かる Bloom アセットが加わった。旧 EEVEE にあったブルームが戻ってきたことになる ([5.3 Compositor notes](https://developer.blender.org/docs/release_notes/5.3/compositor/))。Glare ノードの Sun Beams を使えば、ポスト処理で光芒を足すこともできる ([Blender 5.3 manual](https://docs.blender.org/manual/en/5.3/compositing/types/filter/glare.html))。古いチュートリアルを参考にする場合は注意が要る。5.2 では反射まわりのエネルギー保存が修正され、「5.1 より暗くレンダーされるシーンがある」 ([5.2 EEVEE notes](https://developer.blender.org/docs/release_notes/5.2/eevee/))。

「UE5 っぽさ」の正体も押さえておきたい。Dallas Drapeau は「Unreal Engine の見た目」を、平板なハイライト、潰れた黒、プラスチックのような肌、彩度過多の中間調と定義した。原因は UE の既定の ACES トーンマッパーで、Blender や Nuke では AgX が好まれていると指摘している ([YouTube](https://www.youtube.com/watch?v=ciCRiQmwTrs))。FR3NKD のノードグループは、既定の状態で「Unreal Engine にかなり似て見える」 ([Gumroad](https://fr3nkd.gumroad.com/p/unreal-engine-5-look-in-blender-free-project-file))。中身は、ブルーム、霧、フレア、グレイン、色温度という同じ小さな後処理の組み合わせである。つまり目指すべきは UE の既定の出力ではなく、「ボリューム光＋後処理スタック」で作る AAA トレーラー風の絵だ。EEVEE は 1 フレームあたり Cycles の 10〜100 倍速いとされ（ベンダーのブログによる主張）、出力もゲームエンジンに近い ([StraySpark](https://www.strayspark.studio/blog/cycles-vs-eevee-next-2026))。

### 教材の空白は「人物と霊獣が相対するショット」そのもの

再現性を評価するうえで最も重要なのは、本作の核心部分を教えている人がいないことである。2025〜2026 年に、人物とクリーチャーが対峙するショットを最初から最後まで分解して公開したクリエイターは見つからなかった。最も近いのは、Gleb の「REALISTIC Alien Animation」の EEVEE ライティング解説（2025-11-11）である。ただしこの作品でも、スカルプトは ZBrush、テクスチャは Mari、リグとアニメーションは別のアーティスト（DemNikoArt）が担当し、Gleb が担ったのはライティングとレンダーだけだった ([YouTube](https://www.youtube.com/watch?v=P2HscUfyUPg))。最良の事例でさえ、クリーチャー制作を複数の専門家で分担している。カミワダの神社も、Photoshop で仕上げた静止画である。AI による質感向上パスについては、主要な Blender 講師は教えていない。教えているのは AI や UE 寄りのクリエイターで、たとえば Brandon Lerry はクレイレンダーを AI で写実化する手法を紹介している ([YouTube](https://www.youtube.com/watch?v=YB5Jp9_WN78))。逆に「No AI Here!」と打ち出す Blender 作品もある ([YouTube](https://www.youtube.com/watch?v=HB03x_AQO4c))。評価をまとめるとこうなる。神社の環境、霧、光、色、レンズ処理は、クリエイターの手法をそのまま再現できる。写実的な霊獣の造形、毛、四足のアニメーションは、教材の外にある重い作業として残る。

## 人物と神社は既製品で届き、麒麟だけが手仕事として残る

### 人物は 4 つの入手経路から、ルートに応じて選ぶ

人物は既製の仕組みで品質を買える。**MetaHuman** は年間収益 100 万ドル未満なら無料で、「どのエンジンや制作ソフトでも使える」 ([MetaHuman license](https://www.metahuman.com/license))。ただし作成には UE 5.6 以降とクラウド処理が必要である ([metahuman.com/ai-info](https://www.metahuman.com/ai-info))。Blender に持ち込むには Poly Hammer の Character DNA を使う。基本版は 2026 年 7 月に無料化されたが、まだベータ版で、UE の EULA の関係で自分でコンパイルする必要がある ([Digital Production](https://digitalproduction.com/2026/07/22/character-dna-goes-free/))。**Character Creator 5** は 2026 年 12 月 31 日までのセールで $179.40（通常は $299 相当）、Blender 向けの Auto Setup が付いている ([Reallusion](https://www.reallusion.com/character-creator/))。注意点として、無料の iClone Personal でレンダーした映像は「個人利用とソーシャルでの利用に限る」とされ、商用には有料版への切り替えが必要になる ([Digital Production](https://digitalproduction.com/2026/06/25/iclone-personal-is-free-now/))。Blender の中で完結する選択肢は 2 つある。Human Generator Ultimate は個人用 $68、商用 $128 ([Blender Market](https://blendermarket.com/products/humgen3d/faq))。MPFB2 は無料で、同梱アセットは CC0 である ([MakeHuman](https://static.makehumancommunity.org/about/license.html))。ハイブリッドのルートなら、人物は画像生成で作った設定画と MPFB2 の仮モデルで足りる。後述する事例でも、人物の一貫性を支えたのは GPT Image で作った設定画だった ([TKVRPG note](https://note.com/tkvrpg/n/nfa791c421336))。衣装は袴姿の旅人が神社の場面に合う。布を本格的に作るなら Marvelous Designer（月 $39 または年 $280）が標準的な道具である ([MD support](https://support.marvelousdesigner.com/hc/en-us/articles/47358269350041))。

### 神社は Megascans の無料化と 18 ドルのキットで骨格がそろう

神社の環境は、ここ 1 か月で格段に作りやすくなった。Quixel Megascans の全カタログが Fab で再び無料になり（掲載の更新は 2026 年 11 月 12 日に完了、2 万 3,000 点以上）、Fab Standard License で商用プロジェクトに使える。禁止されているのは素材単体の再配布である ([Digital Production](https://digitalproduction.com/2026/11/13/quixel-megascans-free-again))。社殿の骨格には、Superhive の「Japanese Shrines – Assets Kitbash Library」（$18）が使える。鳥居、灯籠、石段、柵など 60 点以上を収録し、ジオメトリノードで作ったしめ縄も付いている。対応バージョンの表記が Blender 3.4〜4.3 なので、5.x での動作は自分で確認する必要がある ([Superhive](https://superhivemarket.com/products/japanese-shrines---assets-kitbash-library))。明神鳥居、神明鳥居、春日灯籠を生成できる Sugoi Japanese Temple Generator（$9.99）もある ([Superhive](https://superhivemarket.com/products/ultimate-japanese-temple-generator))。HDRI と穴埋めの素材は、CC0 の Poly Haven で揃う ([Poly Haven License](https://polyhaven.com/license))。数値の参考になるのが、スタンフォード大の授業 CS148 で 2026 年に作られた Blender の神社作品である。強い逆光の太陽（強度 120）を置き、カメラから見える光の通り道だけに細長いボリューム（密度 0.004）を通した。鳥居と扁額は太陽を強めずにスポットライト 2 灯で読ませ、中景と遠景の森は画像を貼った板（ビルボード）で済ませている ([Stanford CS148](https://web.stanford.edu/class/cs148/summer26/showcase/33.pdf))。

日本の視聴者は、細部の正しさで本物らしさを判断する。鳥居は、笠木がまっすぐな神明系と、両端が反り上がる明神系に分かれる。千木と鰹木は鳥居ではなく社殿の屋根の部材で、典型は神明造である ([Discover Japan](https://discoverjapan-web.com/article/114459))。一つの参道に置く鳥居は、どちらかの系統に揃える。色の設計では、Ghost of Yōtei のアートディレクターが、日本美術のミニマリズムに学んだ「生きた絵画」を掲げ、一つの象徴色（レモンイエロー）を重要な場面に繰り返し置いたと語っている ([AUTOMATON WEST](https://automaton-media.com/en/news/how-does-ghost-of-yotei-feel-so-japanese-even-to-japanese-people-we-talk-to-the-devs-about-the-responsibility-of-making-games-outside-your-own-culture/))。本作に当てはめれば、朱塗りの鳥居を唯一の強い色にするのが筋である。80.lv の寺院の作例も、先に雲・霧・光芒で空気を作り、灯籠やろうそくは後から補助光として足していた ([80.lv](https://80.lv/articles/atmospheric-autumn-japanese-temple-inspired-by-assassin-s-creed-shadows))。舞台は架空の神社にする。三峯神社のように、無許可の商用撮影を禁じている神社がある ([三峯神社](https://www.mitsuminejinja.or.jp/prohibitions/))。実在の社名、神紋、特徴的な配置は使わない。

### 麒麟は江戸の彫刻に根ざし、キリンビールの意匠から離す

麒麟のデザインには、古典の定義という確かな拠り所がある。『和漢三才図会』（1712 年）は『本草綱目』を引き、麒麟を「くじかの身体に牛の尾、馬の蹄」、身体は五彩で腹は黄色、角は一本でその先に肉がある、と記す。さらに、生きた虫や草を踏まない仁獣だとしている ([雄峯閣](https://www.syo-kazari.net/sosyoku/dobutsu/kirin/kirin1.html))。日本語版 Wikipedia は、身体に鱗があるとも書いている ([ja.wikipedia 麒麟](https://ja.wikipedia.org/wiki/%E9%BA%92%E9%BA%9F))。日本の寺社彫刻では、顔は龍に似て目は丸く、角は一本（枝分かれするものとしないものがある）、ひげは半々程度、毛は巻き毛で、五色の雲と組み合わせる表現が定番である。日光東照宮陽明門（1636 年）の麒麟は、緑色、ひげなし、枝分かれしない一本角とされる ([雄峯閣 麒麟の顔](https://www.syo-kazari.net/sosyoku/dobutsu/kirin/kirin13.html))。説得力のある麒麟を作る難しさも見ておきたい。映画『ファンタスティック・ビースト』の麒麟は、デザインに「2 年がかりの旅」を要した ([MuggleNet](https://mugglenet.com/?p=1371667))。

権利面のリスクは、麒麟という伝承そのものではなく、近代の特定の意匠にある。キリンビールは 1888 年からラベルに麒麟を使い、1889 年に今も続く大きな麒麟の意匠に改めた。たてがみには「キ」「リ」「ン」の文字が隠れており、2019 年には「聖獣麒麟」をグループのシンボルに定めた ([Kirin Holdings](https://www.kirinholdings.com/jp/newsroom/release/2019/0516_04.pdf))。2025 年 6 月 16 日の知財高裁判決（キリンフーズ事件）では、「キリン」の文字部分が識別力のある要部と認められた。そのうえで、観念（麒麟）と称呼（キリン）が共通するとして特許庁の審決が取り消され、キリン側の主張が認められている ([判決要旨](https://www.ip.courts.go.jp/app/files/hanrei_jp/198/094198_point.pdf))。モンスターハンターの「キリン」は、光るオーラをまとった白い一角獣に近い姿である ([TV Tropes（二次情報）](https://tvtropes.org/pmwiki/pmwiki.php/Main/KIrin))。したがって設計方針はこうなる。日光系の緑と金、ひげなしの一本角、鱗、五色の背毛と黄色い腹、足元の雲を基調にする。ビールのラベルのような跳躍のポーズ、炎のたてがみ、金の額縁のような配色は避ける。作品名やシリーズ名に「キリン」「KIRIN」を使わない。

ここで、伝承と技術の都合がちょうど重なる。「生きた草を踏まない」麒麟が**雲を踏んで歩く、あるいは地面から少し浮いて進む**という演出には、三つの効用がある。文化的に正しいこと。蹄の接地と歩行サイクルという、四足アニメーションで最も重い作業を減らせること。そして、AI 動画で起きやすい四肢の破綻を目立たなくできることだ。動画モデルは「骨格も関節の可動域も重力も持たない」 ([Soundverse](https://www.soundverse.ai/blog/article/why-ai-video-generators-struggle-human-motion))。回り込むカメラでは、脚が外れたり増えたりする確率が真後ろに近づくほど上がる ([hailuoai.video](https://hailuoai.video/knowledge/fix-mascot-limb-artifacts-ai-360-pans))。

### 麒麟の作り方と工数

制作手順の基本はこうなる。馬か鹿のベースから始め、頭部・角・鱗をスカルプトし、リトポロジーを行い、リグを組む。リグは Blender に同梱の Rigify にある Horse メタリグが使える ([Blender Manual](https://docs.blender.org/manual/en/5.0/addons/rigging/rigify/basics.html))。ほかに Animal Rigger Pro（$29、Blender 5.1 以上） ([Superhive](https://superhivemarket.com/products/animal-rigger-pro)) や、Auto-Rig Pro 用の馬のアニメーションパック（15 種、$18） ([Superhive](https://superhivemarket.com/products/arp--horse-animations-pack)) もある。叩き台のメッシュは AI で作ることもできる。Meshy の自動リグは四足に対応しているが、人型よりアニメーションの種類が少ない ([Meshy docs](https://docs.meshy.ai/webapp/guides/3d-model/rigging))。無料プランで作った出力は CC BY 4.0 になる ([Meshy pricing](https://docs.meshy.ai/webapp/pricing))。たてがみや毛はカーブヘアで作るが、既定のヘアノードは静止したメッシュ向けに作られているため、動くキャラクターに使うには改造が必要になる ([80.lv](https://80.lv/articles/fluffy-tail-simulation-showcase-with-custom-hair-geometry-nodes))。AAA の現場の目安では、主役キャラクターの身体に 4〜6 週間、頭部と髪にさらに 2〜4 週間かかる ([Polycount](https://polycount.com/discussion/comment/2277351))。本調査の推定では、主役として最終品質まで作り込んだ麒麟（毛、テクスチャ、炎や雲のエフェクトまで）は 100〜300 時間。ハイブリッドで AI に渡す参照用の麒麟（シルエットと角・脚の位置が正確で、簡易な材質と待機・首振り・お辞儀ができるリグを持つもの）なら 40〜100 時間である。

## 3 ルート比較：ハイブリッドが品質・制御・所有の釣り合いで勝つ

| 観点 | A. 純 Blender | B. 純 AI 動画 | C. ハイブリッド（Blender で設計し AI が描く） |
|---|---|---|---|
| 参考品質への到達 | 環境・光・霧は届く。写実的な麒麟の毛と動きが最大の難所 | 質感と雰囲気には最短で届く | 質感は B と同等。構図とカメラは A に近い精度で制御できる |
| 麒麟の一貫性（角・脚・左右） | 完全に制御できる | 確率次第。回り込みや速い動きで破綻する | 参照シートとプレビズで改善するが、確率は残る |
| 修正のしやすさ | 部分的に直せる | 採用・却下・再生成の三択だけ | カメラと配置は Blender で無料で直せる |
| 初期構築（推定） | 経験者で約 125〜330 時間、初級〜中級で約 285〜820 時間（15〜30 秒の作品） | 約 10〜30 時間 | 約 90〜220 時間（麒麟は参照用の品質でよい） |
| 2 本目以降の 1 本あたり（推定） | 数十時間以上 | 1〜3 日 | 1〜3 日 |
| 現金の費用 | 素材とソフトで $300〜1,500（推定）＋GPU またはクラウド | Higgsfield 月 $30〜45（年払い時の月額換算）＋クレジット | B に加えて素材 $70〜350 程度 |
| 機材 | VRAM 16GB 級を推奨 | ブラウザだけでよい | 中程度の PC（プレビズは EEVEE のビューポートで足りる） |
| 資産の所有 | すべて自分のもの | 出力が他人と被らない保証はなく、モデルの改廃に左右される | 麒麟・神社・カメラの文法は自分のもの。AI は差し替えられる |
| Instagram の AI ラベル | 原則として不要 | 必須 | 必須 |

**純 AI（B）** の現在の最上位は、Seedance 2.5 と Kling 4.0 である。Seedance 2.5 は最長 30 秒、縦横比は 9:16〜21:9、解像度は 480p〜4K。参照素材を最大 50 点まで渡せ、一部の領域だけを直す編集機能があり、音も同時に生成する ([Higgsfield blog](https://higgsfield.ai/blog/seedance-2-5-on-higgsfield-2026))。Kling 4.0 は 2026 年 10 月 15 日に正式リリースされ、1 回で最長 30 秒を生成し、最大 10-bit の HDR に対応する。Omni Reference では、三面図のキャラクターシート、白モデルの動画、深度マップの動画も参照素材として受け付ける ([Kuaishou IR](https://ir.kuaishou.com/node/11766/pdf))。Higgsfield の料金（年払い時の月額換算）は、Starter $19 で 270 クレジット、Plus $30 で 1,200 クレジット、Ultra $45 で 3,000 クレジット。1080p・5 秒あたりの消費は、Seedance 2.5 が 80 クレジット、Kling 4.0 が 18.75 クレジットである ([Higgsfield pricing](https://higgsfield.ai/pricing))。15 秒を 1 回生成すると、Seedance 2.5 で 240 クレジット（Plus の単価で約 $6）、Kling 4.0 なら約 56 クレジットになる。弱点ははっきりしている。生成した動画は「採用か却下か再生成」しかできない。Higgsfield の出力は他の利用者と被らない保証がなく、標準アカウントの入力と出力はモデルの学習に使われうる ([Digital Production](https://digitalproduction.com/2026/09/23/higgsfield-brings-ai-generation-into-blender-oh-goodey/))。モデルの改廃も速い。Gemini API の Veo 3.1 Preview は 2026 年 10 月 22 日に提供を終えた ([Google AI Studio](https://ai.google.dev/gemini-api/docs/video))。

**ハイブリッド（C）** は 2026 年秋に実用段階に入った。Higgsfield が公式の Blender アドオンを出したためである（Blender 5.1 以上、Windows と macOS）。ビューポートの映像から Seedance 2.5 で動画を生成でき、Bridge という MCP を通して Claude などのエージェントがシーンのブロックアウトを組める ([Higgsfield blog](https://higgsfield.ai/blog/higgsfield-blender-plugin))。ただし、使い放題のプランはこの連携には適用されず、アドオンからの生成は必ずクレジットを消費する ([Higgsfield pricing](https://higgsfield.ai/pricing))。日本語で最も具体的な事例は TKVRPG の note（2026-09-19）である。Claude（Opus 5）が Blender で、色分けした約 900 個の箱のグレーボックスと 6 台のカメラを組んだ。そのプレビズと、GPT Image で作った設定画を Seedance 2.5 に渡し、**30 秒・6 ショットを約 1 日で完成させた。生成は 22 回で採用は 6 本、費用は 537 クレジット（約 4,200 円）**。作者にとって初めての挑戦だった。超過したクレジットは +48% で、大半は途中での仕様変更（髪型や最後のショットの変更）によるものだった。失敗も記録されている。バイクが左右反転したショットは「MIRRORING IS FORBIDDEN」を大文字で書き足すまで 8 回の再生成を要した。カメラについては「位置は継承されるのに、意図は継承されない」と書いている。有名映画に似た構図は `ip_detected` で生成を拒否された ([TKVRPG note](https://note.com/tkvrpg/n/nfa791c421336))。Higgsfield に掲載された別の作例では、人物の代わりに色分けした柱を置き（赤い面が顔の向き）、朱の鳥居のトンネルの画像を場所の参照として渡していた。神社の図像を Blender の箱に「着せる」手法がすでに実践されている ([adilinthewild](https://higgsfield.ai/@adilinthewild/blogs/this-blender-higgsfield-ai-workflow-changes-how-you-make-ai-video))。無料でローカルに完結するルートもある。Blender から正確な深度を出し、Wan 2.1 VACE に渡す方法で、6GB の GPU でも 5 秒を約 15 分で生成できる。ただし解像度は 832×480、16fps で、プレビズや画風の試験用にとどまる ([GitHub](https://github.com/arasarkan/blender-wan-6gb))。

**純 Blender（A）** の重さは、工数とレンダー時間に集中する。4.2 で刷新された EEVEE のボリュームは旧版より大幅に遅いという報告があり ([Blender issue #125364](https://projects.blender.org/blender/blender/issues/125364))、ボリュームの雲が原因で短いアニメーションのレンダーに 48 時間かかった例もある ([Blender Artists](https://blenderartists.org/t/a-very-long-rendering-of-a-short-animation-48-hours/1621329))。スタジオでも、5〜30 秒の 3D アニメーションには 2〜6 週間かかる ([Pixune](https://pixune.com/blog/how-long-does-it-take-to-create-3d-animation/))。外注の相場は、30 秒の基本的な 3D 作品で $5,000〜15,000 である ([framesixty](https://framesixty.com/how-much-does-3d-animation-cost/))。その代わり、純 Blender には Instagram の AI ラベルが原則として要らない。ラベルの対象は、写実的な動画のうち AI で作成されたもの、または AI で大きく改変されたものだ。色補正のような軽い編集は対象外である ([Instagram Help](https://help.instagram.com/761121959519495/?cms_platform=iphone-app&helpref=platform_switcher))。2026 年 12 月 2 日には運用が厳しくなった。本物の写真と見間違えうる AI コンテンツには開示が必須となり、ラベルのない写実的な AI 投稿は新しい視聴者への推薦対象から外れる。一方で Instagram は、ラベル自体は「情報提供であり、配信に影響しない」と説明している ([TechCrunch](https://techcrunch.com/2026/12/02/instagram-cracks-down-on-undisclosed-realistic-ai-generated-content/))。

比較の結論は次のとおり。参考リールの質感に届くのは、AI が描くルート（B か C）だけである。そのうえで、麒麟の一貫性、カメラの意図、自分の資産として持てることを確保できるのは C しかない。C の最大の弱点は AI 側での麒麟の角と脚の破綻だが、それを抑える最善の手段は、Blender で作った正確な麒麟のターンテーブルとプレビズである。つまり **Blender の麒麟は、どのルートを選んでも無駄にならない投資**になる。未知の点も一つ残っている。四足のクリーチャーを Blender のプレビズで Seedance や Kling に動かさせた事例は、今回の調査では見つからなかった。だから、本制作に入る前に、パイロットで実測する必要がある。

## 6 つの判断ゲートで進める段階的な制作フロー

フローの骨格は、一人制作の先例から取った。映画『Flow』の監督は、本編の前に約 1 分半のパイロットを作って全工程を一度通した ([blender.org](https://www.blender.org/?p=93732))。5 年かけた一人制作の短編『SEN』では、最後のアニマティックと最終編集で、ショットの尺もカメラ位置もほぼ同じだった ([Digital Production](https://digitalproduction.com/2026/01/14/sen-five-years-making-a-solo-3d-film/))。そこで本フローでは、どのルートでも無駄にならない資産を先に作り、尺とカメラをアニマティックで固め、同じショットの作り比べでルートを決める。時間と費用は、出典のある事例と単価から積み上げた推定である。

### 工程表

| フェーズ | 主な作業 | ツール・アセット | 時間の目安（推定） | 現金費用の目安（推定） | ゲート（通過条件） |
|---|---|---|---|---|---|
| P0 企画と基盤 | 参考リールのフレームを自分で保存する。目標の仕様（15 秒・9:16・3〜4 ショット）、作品名、AI ラベルの方針、予算の上限を決める。フォルダの規約と Git を整える | Blender 5.2 LTS（必要に応じて 5.3）、DaVinci Resolve 無料版 | 4〜8 時間 | $0 | **G0**：1 枚の企画書と予算の上限が決まっている |
| P1 ルックのテンプレート | 神社のテストシーンで、ライティング・霧・AgX/EXR・ポスト処理を組み、looks.blend として保存する | Gleb の無料チェーン、Kaizen の照明、5.3 の Bloom、Superhive の神社キット、Megascans、Poly Haven | 15〜40 時間 | $18〜100 | **G1**：夜と夜明けのスタイルフレーム 2 枚が参考のキャプチャと並べて見劣りしない。非公開のテスト投稿でバンディングが出ない。EEVEE の 1 フレームあたりの時間を実測済み |
| P2 デザインバイブル | 麒麟の設定（角・蹄・鱗・五色の毛・雲）、意匠の差分チェック、人物の衣装と設定画 | 江戸期の彫刻資料、画像生成 AI（コンセプト用） | 10〜25 時間 | $0〜30 | **G2**：三面図、色、「やらないことリスト」が確定している |
| P3 Blender の資産 | 麒麟：ベースメッシュ → スカルプト → リグ → 待機・首振り・お辞儀 → ターンテーブル。人物の仮モデル | Rigify Horse または Animal Rigger Pro、ARP の馬アニメーション、MPFB2 または HG | 40〜100 時間 | $50〜250 | **G3**：ターンテーブルと 3 つのポーズで、角と脚の位置が誤解なく読める |
| P4 アニマティックとレイアウト | 9:16 の絵コンテを描き、仮の BGM で尺を固定する。Blender でカメラ・目線・セーフゾーンを確定する | Grease Pencil、色分けした仮モデル | 8〜20 時間 | $0 | **G4**：尺、カメラ、目線を固定した |
| P5 パイロット比較 | 同じ 5 秒のショットを (a) プレビズ＋Seedance 2.5／Kling 4.0 と (b) EEVEE の最終品質で作り、比べる | Higgsfield の Blender アドオン、Resolve | 10〜25 時間 | 月 $30〜45 相当（年払いの月額換算。月払いの価格は未確認） | **G5**：ルートを確定する（基準は下記） |
| P6 本制作と納品 | 選んだルートで全ショットを作り、グレーディング、音、マスター、AI ラベル、非公開テストを経て公開する | Resolve、Pixabay／Freesound の CC0 素材 | C：1 本 1〜3 日／A：さらに約 120〜260 時間 | C：1 本 $25〜75 | **G6**：非公開のテスト投稿で、画質・セーフゾーン・ラベルを確認した |

P0〜P5 の合計は約 90〜220 時間で、週 10〜20 時間のペースなら 2〜5 か月かかる。急がない前提に合った配分である。P4 の叩き台として、15 秒・4 ショットの構成を提案しておく。ただし By Wind の作品の文法と神社の構図から組み立てた推論である。S1（0〜4 秒）は、霧の参道と朱の明神鳥居を引きで見せ、人物の後ろ姿を画面下 3 分の 1 に小さく置く。カメラは参道を上るゆっくりした前進。S2（4〜8 秒）では、鳥居の奥の霧から麒麟が雲を踏んで現れ、鳥居の柱と笠木が額縁になる。S3（8〜12 秒）は人物の肩越しのローアングルで、望遠で圧縮してスケールの対比を見せる。S4（12〜15 秒）で麒麟が頭を下げ、二者の視線が合う。スタンフォードの作例では、主カメラに約 46mm を使っていた ([Stanford CS148](https://web.stanford.edu/class/cs148/summer26/showcase/33.pdf))。角と目は、下部のキャプション帯などを除いた中央約 1080×1420 の安全領域に収める ([ContentStudio](https://contentstudio.io/blog/instagram-reel-size))。

### G5 パイロット比較の合否基準

G5 は、このフローで最も重要なゲートである。AI 側の合格ラインを次のように提案する。麒麟の 5 秒ショットで、10 回以内の生成のうちに「角が 1 本で位置が正しい」「脚が 4 本」「左右が正しい」「鳥居の形が崩れない」をすべて満たすテイクが 2 本以上得られること。採用率に直すと 20% 以上で、TKVRPG の事例（6/22 ≈ 27%）とほぼ同じ水準である。Blender 側は、EEVEE で 1080×1920 の 1 フレームを 60 秒以内にレンダーできることを目安にする。さらに両方の結果を参考リールのキャプチャと並べ、3〜5 人に「どれがゲームのシネマティックに見えるか」を尋ねる。結果に応じて道は 3 つに分かれる。AI が合格ならハイブリッドを本採用する。AI が引きの画だけ合格なら、ショットごとに使い分ける。麒麟のアップは Blender で、引きの画は AI で作り、Resolve のグレーディングで色を揃える。AI が不合格なら、純 Blender の縮小版に切り替える。麒麟の半身を霧に隠し、シルエットとアップ中心で、4〜5 ショット・15〜20 秒に抑える。

### 各ゲートで下す判断

| 判断 | 選択肢 | 推奨 | 根拠 |
|---|---|---|---|
| 麒麟の大きさ（G2） | 鳥居の開口部に収まる大きさ／山のような巨体 | カメラの距離で、鳥居の額縁の中に収まって見える大きさを基準にする | 鳥居を結界として見せる構図と、参考リールのスケール対比を両立できる |
| ルート（G5） | A／B／C | 既定は C。パイロットの結果で確定する | 前章の比較 |
| Blender 側のエンジン（G1） | EEVEE／Cycles | EEVEE を基本にし、Cycles はアップの静止画の確認に使う | EEVEE は 10〜100 倍速いとされる。ボリュームは重いので実測する |
| 人物の入手経路（G2） | AI の設定画／HG／CC5／MetaHuman | C なら AI の設定画と MPFB2 の仮モデル。A なら CC5（年末セール）か HG | 前述の価格とライセンス |
| Blender のバージョン（P0） | 5.2 LTS／5.3 | テンプレートは 5.2 LTS で作り、5.3 のエフェクトスタックは G1 で試す | 5.2 は 2028 年 7 月まで保守される ([5.2 LTS notes](https://developer.blender.org/docs/release_notes/5.2/))。Higgsfield のアドオンは 5.1 以上で動く |
| 打ち出し方（G6） | 「AI 映像」として／「手作りの CG」として | C なら AI ラベルを常にオンにし、Blender のプレビズを制作過程として見せて差別化する | 2026 年 12 月 2 日の方針。ラベルは配信に影響しないとされる |
| 参照素材のアップロード先（P5） | 標準アカウント／学習に使われないプラン | 自分のブランドの資産を上げる前に、学習利用の条項を確認する | Higgsfield の標準アカウントは学習に使われうる |

### 主要なリスクと先回りの対策

| リスク | 起きやすい工程 | 対策 |
|---|---|---|
| AI で麒麟の角や脚が破綻する、左右が反転する | P5・P6 | Blender のターンテーブルを参照に渡す。角の本数と位置、「MIRRORING IS FORBIDDEN」を大文字で書く。360° の回り込みを避ける。Seedance 2.5 の領域編集で直す |
| カメラの意図が AI に継承されない | P5・P6 | プレビズの動きを大きめにし、「カメラの経路に 1:1 で従う」と明記する |
| 有名作に似た構図が `ip_detected` で拒否される | P6 | 有名映画の構図を避け、ブランド・ロゴ・文字を禁じる NO-IP の記述を入れる |
| 使っている生成モデルの提供が終わる | 全期間 | 正本は Blender の資産とし、AI は差し替えのきくレンダラーとして扱う |
| 霧のレンダー時間と VRAM（Blender） | P1・P6 | ボリュームの影を切る、Custom Range を使う、霧を板で表現する、P1 で実測する |
| 四足の歩行アニメーションが重い | P3・P6 | 雲を踏む、または浮いて進む歩き方にし、歩く秒数を減らす |
| Instagram の圧縮で霧にバンディングが出る | P1・P6 | 高ビット深度のマスター、弱いグレイン、Instagram のエディタでは編集しない |
| キリン社の商標や意匠と混同される | P2 | ラベルのポーズ・炎のたてがみ・金の額縁を避け、「キリン」を作品名に使わない |
| 実在の神社と特定される | P1・P2 | 架空の神社にし、実在の社名や神紋を使わない |
| AI ラベルを付け忘れて推薦対象から外れる | P6 | AI 生成を含む投稿は、常にラベルをオンにする |
| 制作の規模が膨らむ | 全期間 | 15 秒・3〜4 ショットで始め、P5 の結果を見てから増やす |

### 機材・レンダー・納品・音・自動化の標準仕様

機材の目安を示す。Blender Open Data（5.3）の Cycles スコアの中央値は、RTX 5090 が 19,279、RTX 4090 が 13,976、RTX 5080 が 10,252、M5 Max（40 コア GPU）が 8,067、RTX 4070 が 5,906 である ([Blender Open Data](https://opendata.blender.org/benchmarks/query/?group_by=device_name&blender_version=5.3.0))。パーティクルヘアのあるキャラクターに HDRI の環境を加えると、Cycles では 12GB を超えることがあり、8GB ではボリュームで足りなくなる場合がある ([Evetech](https://evezone.evetech.co.za/build-lab/system-requirements-for-blender-south-africa-build-guide))。純 Blender なら VRAM 16GB 級を推奨する。ハイブリッドなら手持ちの PC で始め、Cycles が必要になったときだけクラウドを借りればよい。クラウドの単価は、RunPod の RTX 4090（Community）が $0.34/時、Vast.ai の RTX 5090 が中央値 $0.78/時である ([RunPod](https://www.runpod.io/gpu-models/rtx-4090)、[Spheron](https://www.spheron.network/blog/gpu-cloud-pricing-comparison-runpod-vs-vastai-2026/))。マネージド型のレンダーファームは、iRender の 4090×1 で $8.20/時と 10 倍以上高い ([iRender](https://irendering.net/pricing/))。Blender Studio の短編『Charge』は、1 フレームの中央値が約 3 分だった ([Blender Studio](https://studio.blender.org/blog/charge-render-times-overview))。これを 15〜30 秒の作品に当てはめると、Cycles では 1 回の通しレンダーに 36〜90 GPU 時間、EEVEE なら 2〜15 時間と見積もれる（推定）。

納品の手順はこうする。レンダーは EXR で出し、グレーディングまで浮動小数点のまま進める。マスターは高ビット深度で作り、アップロード用は 1080×1920 の H.264 にする。Instagram のヘルプセンターには「最低 30fps」「最高画質でアップロード」のトグルがあると記されている ([Instagram Help](https://help.instagram.com/1038071743007909))。AI の生成やプレビズの事例は 24fps が多いので、G1 で実際にアップロードして挙動を確かめる。Instagram のエディタで文字入れやトリミングをすると全体が再エンコードされるので、文字は編集ソフト側で焼き込む ([Lilach Bullock](https://www.lilachbullock.com/fix-instagram-reels-quality-dropping-after-upload/))。音は Pixabay（クレジット不要で商用可）と、Freesound のうち CC0 の素材で構成する ([toolradar](https://toolradar.com/guides/best-free-music-and-sound-effects-for-commercial-use)、[licenseorg](https://licenseorg.com/compare/freesound-vs-epidemic-sound))。Meta の Sound Collection は Facebook と Instagram でしか使えない ([Foxi Music](https://www.foximusic.com/blog/instagram-reels-music-copyright-legal-guide/))。Epidemic Sound の Creator プランは非商用に限られる ([Epidemic Sound](https://www.epidemicsound.com/our-plans/personal-subscription/))。

自動化では、AI エージェントの担当範囲を定型作業に限る。CLI（`blender -b file.blend -P setup.py -a`）は引数を「書かれた順に実行」するので、手順として再現しやすい ([creator_args.cc](https://raw.githubusercontent.com/blender/blender/main/source/creator/creator_args.cc))。公式の Blender MCP は 2026 年 4 月に Claude のコネクタに加わった ([Claude Connectors](https://claude.com/connectors/blender))。ただし Claude は今も Python のエラーを出し、複雑なスクリプトは何度か繰り返さないと動かない ([MindStudio](https://www.mindstudio.ai/blog/claude-blender-mcp-real-world-performance))。エージェントに任せるのは、グレーボックスの作成、ショットファイルの雛形、レンダー設定の点検、バッチレンダー、素材ライセンスの記録である。造形、毛のスタイリング、キーアニメーション、ライティングとグレーディングの美的判断は人間が担う。

## 結論

調査で問いの立て方そのものが変わった。参考リールが AI 製だった以上、「どの Blender 技術を真似れば追いつけるか」は誤った問いである。正しい問いは「誰に最終の絵を描かせ、何を自分の資産として持つか」になる。Blender のクリエイターたちの技法は、純 Blender の主力としてよりも、どのルートでも作品の見た目を揃える「ルックの層」として価値が大きい。Gleb のポスト処理チェーンや Kaizen のライティングで作ったテンプレートは、Blender のレンダーにも、Resolve で AI の出力を整える際の色の基準にも使える。

もう一つ見えてきたのは、急がないことが有利に働くという点である。Veo 3.1 Preview の提供終了、2026 年 8 月の Seedance 2.5、10 月の Kling 4.0 と、AI モデルは数か月単位で入れ替わり、特定のモデル向けのプロンプトのノウハウはすぐに古くなる。一方、江戸の彫刻に根ざし、キリンビールの意匠からも距離を取った独自の麒麟の Blender モデルは違う。どの世代のモデルにも参照として渡せ、権利のリスクを抑え、シリーズの顔として積み上がっていく。最初の 2〜5 か月は P0〜P5 に使い、G5 で作り比べてからルートを決める。この順番なら、どの結果が出ても投資が無駄にならない。
