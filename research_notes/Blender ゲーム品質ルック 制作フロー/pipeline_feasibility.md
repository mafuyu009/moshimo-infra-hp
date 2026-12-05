# 一人（＋AI コーディングエージェント）で作る、ゲームシネマ品質の 3DCG Instagram リール：Blender 制作パイプラインと各工程の実現性

調査日: 2026-12-05。価格・仕様・バージョンはすべてこの日時点で、出典ごとの日付を併記する。
想定作品: 15〜30 秒、4〜8 ショット、登場するのは人間 1 人、四足の霊獣 1 体、神社（祠）の環境。縦型 1080×1920。

取得方法のメモ: このセッションのネットワークでは docs.blender.org、developer.blender.org、studio.blender.org、help.instagram.com、www.meta.com、irendering.net、garagefarm.net、phoronix.com、techcrunch.com、80.lv、strayspark.studio に直接つながらなかった（DNS 解決不可）。これらの一次情報は、WebSearch の結果要約を通して間接的に確認しただけである。直接読めた一次情報は、Blender 本体のソースコード（`creator_args.cc`、raw.githubusercontent.com 経由）と mcp-for-blender の README の 2 つ。数値を確定させる前に、上記ホストを許可して読み直すことを勧める。

---

## Q1. 一人制作の短編 CG では、プリビズから完成までをどんな工程に分けるか。経験者はどんな納品ゲート（工程の区切り）を置いているか

### 要点 (Takeaway)
経験のある一人制作者に共通するのは、**大きな工程を、小さな「通し」で先に検証すること**（『Flow』の監督は本編の前に約 1 分半のパイロットで全工程を通した）と、**アニマティック／レイアウトの段階で尺とカメラを固めること**（『SEN』では最後のアニマティックと最終編集のショット尺がほぼ同一だった）の 2 つ。15〜30 秒のリールでも、「縦型アニマティックでロック → 3D レイアウトでカメラをロック → 1 ショットだけ最終品質で通す（縦切り検証）→ 量産」という順番にするのが最もリスクが低い。

### 出典付きの事実 (Cited Findings)
- 『Flow』の監督 Gints Zilbalodis は、本編の前に「約 1 分半の短いパイロット」を作って全工程を通した。技術的には素朴だったが、工程の検証に役立ったと語っている。プリビズ／アニマティックでは速度を優先し、絵が得意でない分を Blender で素早く案を試すことで補った — [Making Flow – Interview with director Gints Zilbalodis (blender.org)](https://www.blender.org/?p=93732)
- 『Flow』の最終レンダーは 4K で 1 フレームあたり約 0.5〜10 秒。レンダーファームは使わず、本人の PC でレンダーした — [Making Flow – Interview (blender.org)](https://www.blender.org/?p=93732)（検索結果の要約経由）
- 5 年かけた一人制作の 3D 短編『SEN』（Maxim Gehricke）について: 最初のアニマティックが最も大変だった（最終レンダーに残らないと分かっているカメラ・シーン・カットをゼロから作るため）。最後のアニマティックのレイアウトと最終編集は、ショット尺も大まかなカメラ位置もほぼ同じだった — [How I Spent Five Years Making a Solo 3D Film (Digital Production, 2026-01-14)](https://digitalproduction.com/2026/01/14/sen-five-years-making-a-solo-3d-film/)
- Blender Studio は『Wing It!』で、レイアウトとプリビズを混ぜた進め方を記事にしている。『Project Gold』では Blender 内でストーリーボードを描いた — [Wing It: a lesson in the mixture of layout and previs (Blender Studio)](https://studio.blender.org/blog/wing-it-a-lesson-in-the-mixture-of-layout-and-previs) / [Project Gold: storyboarding in Blender](https://studio.blender.org/blog/project-gold-storyboarding-in-blender)（タイトルと要約のみ確認）
- Blender Conference には一人制作のパイプラインを扱った講演がある。「Journey Towards an Efficient 1-Person Pipeline」（2023、レイアウトからレンダーまでを個人作品で解説）、「Overcoming the Challenges of Solo Filmmaking」（2024、13 歳で始め約 3 年かけた 10 分の短編『New Man』の振り返り）、「How I pulled off a 4 minute single-take」（2024） — [BCON 2023 #1785](https://conference.blender.org/2023/presentations/1785/) / [BCON 2024 #1962](https://conference.blender.org/2024/presentations/1962/) / [BCON 2024 #3657](https://conference.blender.org/2024/presentations/3657/)
- 日本の事例: CGWORLD の Blender Fes 講演「一人でアニメ作るには ～戦略的魔法少年ができるまで～」は、Blender でモデリングからアニメーションまで一貫して行うワークフローを扱い、データのリンク構成や、ジオメトリノードによるテキストアニメーションを解説している — [CGWORLD Blender Fes vol.6](https://cgworld.jp/special/blenderfes/vol6/?p=948)
- 藤田将氏は、脚本から実制作まで完全に一人で手がけた自主制作作品『MARIONETTE』（全 18 分 3 秒）を完成させ、ジオメトリノードの構成を公開している（記事に制作期間の記載はない） — [HP Tech&Device TV（藤田将『MARIONETTE』）](https://jp.ext.hp.com/techdevice/technology/Fujita-hpz2-g1i-workstation-review/)
- 一般的なワークフロー解説（GarageFarm の日本語ブログ）は、事前にフォルダ構成を決め、分かりやすいファイル名を付け、どの工程でどのソフトを使うかを先に決めておくよう勧めている — [3D アニメーションワークフロー初心者ガイド (GarageFarm JP)](https://garagefarm.net/jp-blog/3d-animation-workflow-your-complete-beginners-guide-to-animation-production)
- AI による概念設計: mcp-for-blender は、MCP から画像生成（fal.ai 経由の Nano Banana）、動画生成（MiniMax）、3D モデル生成（Tripo／Hunyuan3D／Hyper3D Rodin／Meshy）、Gaussian ワールド生成（World Labs）のツールを公開している。概念画像や叩き台のメッシュを Blender の中に直接持ち込める — [mcp-for-blender README](https://raw.githubusercontent.com/ahujasid/blender-mcp/HEAD/README.md)

### 推論 (Inferences)
- **このリール向けの工程と納品ゲート案**（上の事例をもとに組み立てたもので、出典に書かれた手順ではない）:
  - **G0 コンセプト**: ムードボード、AI 概念画（シルエット・色・霧の濃さ）、キーフレームとなる「スタイルフレーム」を 1 枚。ゲート条件は「この 1 枚の質感を Blender で再現できる見込みがあること」。
  - **G1 縦型アニマティック**: 9:16 の絵コンテ、または Grease Pencil・グレーボックスで作る。仮の音楽をビートに合わせ、総尺・カット数・各ショットの秒数を**ロック**する（『SEN』の教訓）。
  - **G2 3D レイアウト／プリビズ**: 最終のカメラ・レンズ・カメラワークをグレーボックスで決める。この段階で縦型のセーフゾーン（Q5 参照）を確認する。ここでカメラを**ロック**する。
  - **G3 アセット承認**: 人物・霊獣・神社それぞれについて、ターンテーブル、リグの可動テスト、毛（ヘア）を含むルックデブのレンダーを確認する。
  - **G4 縦切り検証（1 ショット通し）**: 最も重いショット（霊獣の毛＋霧のボリューム＋人物）を 1 本、最終品質でレンダー・コンポジット・グレーディング・IG アップロードまで通す。ここで 1 フレームあたりのレンダー時間と、IG の圧縮でバンディングが出るかを**実測**する。『Flow』のパイロットに相当する工程で、最も効果が大きい。
  - **G5 ブロッキング → G6 アニメーション確定 → G7 FX／シミュレーション確定 → G8 ライティング（各ショットのキーフレームを最終品質の静止画で）→ G9 本番レンダー → G10 コンポジット・グレーディング → G11 音（SE、音楽、ミックス）→ G12 納品マスターとアップロードテスト**。
- アニマティックの段階で、**ショット数と、霊獣が画面に映る秒数を減らす判断**をしておくと、最も大きく工数を削れる。四足の霊獣は、モデル・毛・リグ・歩行アニメーションのすべてで最も工数がかかる要素である。
- 縦型リールでは最初の 1〜2 秒の「つかみ」が重要なので、G1 の時点で冒頭カットの強さを判断材料に入れるべきである。

### 未解決 (Gaps)
- 一人制作者が明文化している「ゲート基準」（何をもって工程を承認とするか）の一次情報は見つからなかった。上記のゲート案は推論である。
- BCON 2023・2024 の各講演の具体的な中身（講演動画）と、80.lv の一人制作インタビュー本文は、ネットワーク制限のため読めなかった。

---

## Q2. ハードウェア：1080×1920 で Eevee／Cycles を使い、ボリュームとヘアを含めるときの最低・推奨構成、1 フレームのレンダー時間の実例、Blender Open Data の現行 GPU スコア

### 要点 (Takeaway)
1080×1920 のピクセル数はフル HD（1920×1080）と同じなので、解像度そのものは重くない。ボトルネックは**毛と霧のボリュームが使う VRAM と、ボリュームのレンダー時間**である。目安として、Cycles は 1 フレームあたり 2〜3 分台（Blender Studio『Charge』の中央値は約 3 分、RTX 4080 の個人報告は 2〜3 分）、Eevee は数秒〜数十秒（『Flow』は 4K で 0.5〜10 秒）。Open Data の中央値（Blender 5.2、OptiX）は RTX 5090 が 16,110.9、RTX 4090 が 11,553.1、RTX 5080 が 9,155.3。VRAM は、公式の推奨が 8 GB、毛やボリュームのある Cycles では販売店の目安で 12〜16 GB 以上、映画品質では 24 GB 以上とされる。

### 出典付きの事実 (Cited Findings)
- **Open Data の中央値（Blender 5.2、OptiX、2026-11-21 時点の集計）**: RTX 5090 が 16,110.9（238 件）、RTX 4090 が 11,553.1、RTX 5080 が 9,155.3。RTX 5090 は 4090 の約 1.39 倍 — [iRender: How does the RTX 5090 perform in Blender（検索要約経由。iRender はレンダーファーム事業者）](https://irendering.net/how-does-the-rtx-5090-perform-in-blender/)
- 2025 年初頭の報告（Blender 3.6 時点のデータで、件数が少なく 5.2 とは比較できない）: RTX 5090 が 17,822.17、RTX 4090 が 13,064.17（約 36% 差） — [Tom's Hardware](https://www.tomshardware.com/pc-components/gpus/rtx-5090-beats-rtx-4090-by-36-percent-in-the-blender-benchmark-rtx-5090d-is-40-percent-faster-than-rtx-4090d)
- **Apple Silicon**: M5 Ultra（80 コア GPU）が約 15,350 点で RTX 5090 に 5% 未満の差まで迫り、M5 Max は約 8,112 点 — [Notebookcheck: M5 Ultra vs RTX 5090](https://notebookcheck.net/m5-ultra-vs-rtx-5090-80-core-m5-ultra-gpu-crushes-rtx-5080-trails-5090-by-less-than-5.1404951.0.html)。M4 Max（40 コア GPU）は約 5,200 点（2024 年末、38 件の平均）で、RTX 4070 デスクトップを上回り、RTX 4080 Super には届かない — [9to5Mac (2024-11-17)](https://9to5mac.com/2024/11/17/m4-max-blender-benchmark) / [Notebookcheck: M4 Max defeats RTX 4070](https://www.notebookcheck.net/Apple-M4-Max-defeats-RTX-4070-Desktop-GPU-in-Blender-benchmark-trades-blows-with-RTX-4080-Laptop.920575.0.html)
- Open Data のスコアは、各シーンのスコアを合計したものを分位点で集計した値で、Blender のバージョンが変わると数値も動く — [Blender Open Data: About](https://opendata.blender.org/about/)
- **公式の必要環境**: 最低 VRAM 2 GB（OpenGL 4.3）、推奨 8 GB — [renderahouse: Blender System Requirements 2026](https://www.renderahouse.com/blog/blender-system-requirements) / [blender.org Requirements](https://www.blender.org/?p=157)（いずれも検索要約経由）
- Cycles は VRAM が足りなくなるとシステム RAM に退避するため遅くなる。GPU を 2 枚にしても速度は上がるがメモリは増えない（各カードの VRAM しか使えない） — [myarchitectai: Blender System Requirements 2026](https://www.myarchitectai.com/blog/blender-system-requirements)（マニュアルの引用として）
- **VRAM の目安（販売店のブログで、公式ではない）**: 8 GB は単純なシーン向けの最低ライン、12 GB は一般的な作業、16 GB は複雑なシーン、24 GB 以上は映画品質。サブディビジョンとパーティクルヘアのあるキャラクターに HDRI 環境を加えると、Cycles で 12 GB を超えることがある。8 GB ではディスプレイスメント、ボリューム、多数のライトで不足し、CPU レンダーに落ちることがある — [Evetech: System requirements for Blender (2026)](https://evezone.evetech.co.za/build-lab/system-requirements-for-blender-south-africa-build-guide) / [Evetech: Best PC for Blender 2026](https://www.evetech.co.za/best-pc-blender-3d-sa-2026/e/4131)
- **レンダー時間の実例**:
  - Blender Studio『Charge』は約 3,200 フレームで、1 フレームの中央値が約 3 分。社内の NVIDIA GPU と Flamenco でレンダーした — [Blender Studio: Charge render times overview](https://studio.blender.org/blog/charge-render-times-overview)
  - 約 3,000 フレームを RTX 4080 でレンダーした個人は、1 フレーム 2〜3 分と報告している — [Blender Artists: rendering short films and render farms](https://blenderartists.org/t/discussion-regarding-rendering-short-films-and-render-farms/1569387)
  - ボリュームのあるシーンで、RTX 2070 で Eevee が 2K で約 10 秒、Cycles が約 3 分（見た目の差は小さい）という報告 — [Renderosity forum](https://www.renderosity.com/forums/threads/2957016/print?single=Y)。キャラクターのシーンで Eevee 18 秒、Cycles 20 分、煙を足すと Eevee が約 1 分増えたという報告 — [Blender Artists: Animation rendering](https://blenderartists.org/t/animation-rendering/1519563)
  - Blender Studio の雪のパルクール作品では、Eevee でも 1 フレーム約 3 分かかった。中〜大規模のシーンでは Cycles と大差なかった — [Blender Studio: Rendering snow parkour animation with EEVEE](https://studio.blender.org/blog/rendering-snow-parkour-animation-with-eevee)（検索要約経由）
  - **Eevee のボリュームには性能後退の報告がある**: 新しい Eevee（EEVEE-Next、4.2）のボリュームは旧 Eevee より大幅に遅く、4.1 で 1 フレーム約 50 秒だった作業が 4.2 では実用にならなかったという報告 — [Blender issue #125364](https://projects.blender.org/blender/blender/issues/125364)。Cycles 4.0 でもボリュームのレンダー時間が非常に長いという報告がある — [Blender issue #115162](https://projects.blender.org/blender/blender/issues/115162)
  - 短いアニメーションのレンダーに 48 時間かかり、原因はボリュームの雲だった（サンプル数とボリューム設定を下げて大幅に短縮）という事例 — [Blender Artists: A very long rendering of a short animation (48 hours)](https://blenderartists.org/t/a-very-long-rendering-of-a-short-animation-48-hours/1621329)
- Blender 5.3（2026-11-10 リリース）は NVIDIA DLSS 4.5 Ray Reconstruction に対応した（見出しレベルでのみ確認。最終レンダーではなくビューポート向けかどうかは未確認） — [Phoronix: Blender 5.3 Released With NVIDIA DLSS 4.5 Ray Reconstruction, Vulkan Default](https://phoronix.com/news/Blender-5.3-Released) / [Slashdot](https://tech.slashdot.org/story/26/11/10/178254/blender-53-released-with-nvidia-dlss-45-ray-reconstruction-vulkan-default)

### 推論 (Inferences)
- **フレーム数**: 15〜30 秒は、24fps で 360〜720 フレーム、30fps で 450〜900 フレーム（IG ヘルプセンターの「最低 30fps」の記述に従う場合。Q5 参照）。尺の前後に付ける余白（ハンドル）と撮り直しを含めると、**実際には 1.5〜3 倍**のレンダーを見込むべきである。
- **レンダー予算の試算**（上の実例を当てはめた概算）:
  - Cycles で 1 フレーム 3 分（『Charge』の中央値相当）とすると、720 フレームで約 36 GPU 時間、900 フレームで約 45 GPU 時間。毛と霧のある 1080×1920 なら 1 フレーム 3〜6 分も十分ありうるので、**1 パスあたり 36〜90 GPU 時間**。RTX 5090 は Open Data の比で 4090 の約 1.39 倍速いので、そのぶん短くなる。
  - Eevee で 1 フレーム 10〜60 秒とすると、720〜900 フレームで **2〜15 時間**。ただし Eevee のボリュームは 5.x でも重い場合があるので、G4 の縦切り検証で実測が必須。
- **構成の目安**（推論。GPU の VRAM 容量は一般に知られた仕様で、このセッションでは確認していない）:
  - 最低ライン: NVIDIA の 8 GB VRAM（RTX 4060 クラス）と RAM 32 GB。Eevee 中心にし、毛はカード表現や低密度にして、Cycles は静止画の確認用にとどめる。
  - 推奨: RTX 4080／5080（16 GB）以上と RAM 64 GB。
  - 余裕のある構成: RTX 4090（24 GB）または 5090（32 GB）。霊獣の毛と霧を Cycles で最終レンダーするならここ。
  - Apple Silicon はユニファイドメモリなので、VRAM 不足は起きにくい。ただし M4 Max の速度は RTX 4070 程度で、SheepIt が Apple の GPU に対応していない（Q3 参照）。
- ゲームシネマの見た目（強いボリュームライト、霧、ブルーム）は Eevee が得意な領域である。人物と霊獣のアップだけ Cycles にし、引きのショットは Eevee にする、というショットごとの使い分けが現実的。

### 未解決 (Gaps)
- opendata.blender.org の現行（5.2／5.3）中央値を、RTX 4060／4070／5070 と M4 Max／M5 Max について直接確認できていない（M 系の数値は報道上の平均値）。
- 毛やボリュームが 1080×1920 で使う VRAM の定量データは見つからなかった。
- Blender 5.3 で Eevee のボリュームがどれだけ速くなったか（#125364 の後退が解消されたか）は、release notes を読めず未確認。

---

## Q3. クラウド・レンダーファームの選択肢（2026 年 12 月）、GPU 1 時間あたりの費用、Linux のクラウド GPU で Eevee をヘッドレス実行できるか（Blender 5.x の EGL／Vulkan の状況）

### 要点 (Takeaway)
**最も安いのは GPU 時間を借りる方法**で、RTX 5090 は Vast.ai の中央値が約 $0.78/h、RunPod が約 $1.19/h（2026-11-10 時点）、RTX 4090 は RunPod の Community 枠で約 $0.34/h。ただしセットアップは自分で行う。マネージド型のファームは高く、iRender の RTX 4090×1 は $8.20/h（最低 1 時間）、Fox は $8〜12/h 程度（競合による調査）、GarageFarm は GPU ノードで $1.49〜8.94/h。SheepIt は無料だが、レンダーを担当した他人にサムネイルが見え、AMD／Apple の GPU には対応していない。Eevee のヘッドレス実行は、Linux では EGL 経由のフォールバックで動くとされ、`--gpu-backend` で vulkan／opengl を強制できる（公式ソースで確認）。ただし**クラウドの個体ごとに 1 フレームのテストが必須**。また Eevee はマルチ GPU の恩恵を受けない。

### 出典付きの事実 (Cited Findings)
- **GPU レンタル（自分で Blender をセットアップする方式）**:
  - RTX 5090: Vast.ai の中央値が $0.78/GPU-hr、RunPod が $1.19/GPU-hr（2026-11-10 時点の比較） — [Spheron: GPU cloud pricing comparison RunPod vs Vast.ai 2026](https://www.spheron.network/blog/gpu-cloud-pricing-comparison-runpod-vs-vastai-2026/)。別の比較では、各社のオンデマンドが $0.40〜0.72 で、Vast.ai が $0.40 から — [dev.to: Cloud GPU Pricing Compared 2026](https://dev.to/jovan_chan_9500711396d4e6/cloud-gpu-pricing-compared-runpod-vs-vastai-vs-lambda-labs-2026-35bn)。RunPod の 5090 ページでは「$1.39/hr から」とも表示されている — [RunPod RTX 5090](https://www.runpod.io/gpu-models/rtx-5090)
  - RTX 4090: RunPod の Community Cloud が $0.34、Secure Cloud が $0.74（掲載時点で在庫あり） — [RunPod RTX 4090](https://www.runpod.io/gpu-models/rtx-4090) / [Hivenet: cheapest 4090/5090](https://www.hivenet.com/post/cheapest-4090-5090-gpu-ai)
  - Vast.ai はホストが価格を決めるので、安いホストは帯域や CPU の組み合わせが弱いことがある — [Vast.ai: live pricing guide](https://vast.ai/article/how-much-does-it-cost-to-rent-a-gpu-in-the-cloud-live-pricing-guide)（検索要約経由）
- **マネージド型のファーム**:
  - iRender: RTX 4090×1 が $8.20/h（3 時間以上で $7.38）で最低 1 時間。×2 が $15/h、×8 が $52/h（分単位で課金）。Eevee は GPU 1 枚しか使わないので、Eevee 用途なら ×1 のプランが妥当 — [iRender Pricing](https://irendering.net/pricing/) / [iRender: Blender render farm (2026-06-03)](https://irendering.net/blender-render-farm/)（事業者自身の資料、検索要約経由）
  - GarageFarm: 自社の価格ページでは RTX A5000 ノードが $1.49〜8.94/時（優先度で変わる）。競合の 2026 年比較は CPU を $0.024/GHz-h（Low）、GPU を $0.004/OB-h（Low）としている — [GarageFarm pricing](https://garagefarm.net/pricing) / [Super Renders Farm: cheapest render farm 2026](https://superrendersfarm.com/article/cheapest-render-farm-2026)
  - Fox Renderfarm: CPU は 1 コア 1 時間 $0.0306 から、GPU ノードは $0.9/h から、という記述と、GPU は $1.80/h からという記述があり、出典によって食い違う。iRender の 2026 年 5 月の比較では $8〜12/h 程度とされ、同記事は自社テストで Fox の失敗率を 64% と報告している（競合による評価なので中立ではない） — [Fox Renderfarm: how much does render farm cost per hour](https://www.foxrenderfarm.com/share/how-much-does-render-farm-cost-per-hour) / [iRender: cheapest render farms in 2026 (2026-05-25)](https://irendering.net/cheapest-render-farms-in-2026-but-which-one-actually-delivers-quality/)
  - RenderStreet: CPU は 1 サーバー時間 $3.00 から、GPU は $4.49 からという記述と、RTX 5090 枠で $5.20/GPU-h という記述があり、食い違っている — [Super Renders Farm: render farm pricing guide 2026](https://superrendersfarm.com/es/article/render-farm-pricing-guide-2026)
  - 料金の単位（OB-h、GHz-h、サーバー時間）が各社で違うので、同じシーンを実際に流さないと比べられない。料金は年に数回改定される — [Super Renders Farm: cheapest render farm 2026](https://superrendersfarm.com/article/cheapest-render-farm-2026)
- **SheepIt（無料・分散型）**: 対応エンジンは Cycles、Eevee、Workbench — [SheepIt](https://www.sheepit-renderfarm.com/?id=515)。ポイント制で、自分のフレームを頼むと「10×レンダー時間（分）」を消費し、他人のフレームをレンダーすると「38×レンダー時間（分）」を得る。ポイントが多いほど優先度が上がる — [SheepIt FAQ](https://www.sheepit-renderfarm.com/faq)。レンダーした他人にサムネイルが見えるので、非公開の案件には向かない。AMD と Apple の GPU には対応していない — [SourceForge: SheepIt](https://www.sourceforge.net/software/product/SheepIt-Render-Farm)
- **Eevee のヘッドレス実行**:
  - Eevee は GPU のグラフィックスコンテキストを必要とし、ヘッドレスの Linux では EGL を使う。EGL ベースのヘッドレスバックエンドが、バックグラウンドモードのフォールバックとして追加されている（Linux のみ）。推奨されるテスト手順は、`blender -b -E help` でエンジン名を確認 → Eevee で 1 フレームだけレンダー → ログに Mesa／llvmpipe ではなく NVIDIA の GPU が出ているか確認 → 失敗したら `--gpu-backend vulkan` で再試行 — [iRender: EEVEE Next headless dilemma – cloud render farm guide (2026-10-09)](https://irendering.net/eevee-next-headless-dilemma-cloud-render-farm-guide/)（事業者の資料、検索要約経由）
  - Blender 本体のソースによると、`--gpu-backend` の説明は "Force to use a specific GPU backend. Valid options: 'vulkan', 'metal', 'opengl'." で、実際に使える値はビルドに含まれるバックエンドによる。`-b` は "Run in background (often used for UI-less rendering)."、`-E` は "Use '-E help' to list available engines." — [blender/blender: source/creator/creator_args.cc](https://raw.githubusercontent.com/blender/blender/main/source/creator/creator_args.cc)
  - Blender 5.3（2026-11-10 リリース）で、Windows（ARM を除く）と Linux の既定の GPU バックエンドが Vulkan になった。変わるのは主にビューポートと UI の描画バックエンドで、OpenGL は 設定 > システム > バックエンド で選べる。最低要件は「Vulkan 1.1」とする報道と「Vulkan 1.3」とする報道があり、食い違っている — [Linux Journal](https://www.linuxjournal.com/node/1341478) / [FOSS Linux](https://www.fosslinux.com/163781/blender-5-3-vulkan-default-linux.htm) / [Tutkit](https://www.tutkit.com/en/news/1035-blender-5-3-splats-project-system-vulkan) / [GamingOnLinux (2026-11)](https://www.gamingonlinux.com/2026/11/the-incredible-open-source-3d-creation-suite-blender-5-3-is-out-with-vulkan-by-default/)
  - Blender 5.0 の時点では、Vulkan の改良（Wayland での HDR など）が中心で、ヘッドレスについての記述は見当たらない — [Phoronix: Blender 5.0 Released](https://www.phoronix.com/news/Blender-5.0-Released?=0)
  - 2.8〜2.9 の頃は、Eevee がディスプレイなしの環境で止まる問題が報告されていた（その頃から EGL が解決策として議論されていた） — [Blender issue #54633](https://projects.blender.org/blender/blender/issues/54633) / [Blender issue #75952](https://projects.blender.org/blender/blender/issues/75952)
- 『Charge』は Blender Studio の社内 GPU で、レンダー管理ソフト Flamenco を使ってレンダーした — [Blender Studio: Charge render times overview](https://studio.blender.org/blog/charge-render-times-overview)

### 推論 (Inferences)
- **このリールの費用感**: Cycles で 1 パス 36〜90 GPU 時間（Q2 の試算）として、
  - RunPod／Vast.ai の 5090（約 $0.8〜1.2/h）なら **1 パス約 $30〜110**、3 パス分で **$100〜330** 程度。
  - iRender の 4090×1（$8.20/h）なら 1 パスで $300〜740 程度。マネージド型は 5〜10 倍高い。
  - Eevee なら 1 パス 2〜15 時間なので、手元の GPU で十分に回る。
- **GPU レンタルの運用**: Docker か起動スクリプトで、Blender の Linux 版・NVIDIA ドライバ・EGL を揃える。.blend は「Pack Resources」で 1 ファイルにまとめるか、相対パスのフォルダごと同期する。`-o //renders/shotXX_####` で EXR 連番を出力し、`-s`／`-e` でフレーム範囲を分けて、複数台に並列で投げる。
- **Eevee ヘッドレスの注意点**: Vast.ai の個体によってはドライバや EGL が欠けていて、ソフトウェア描画（llvmpipe）に落ちることがある（推論。iRender のテスト手順がこれを前提にしている）。**1 フレームのテストで、ログの GPU 名とレンダー時間を確認してから**本番を投げる。
- **SheepIt** は、公開前提の作品で、自分でも PC を貸し出して時間を稼げるなら選択肢になる。ただし、未公開作品のネタバレになる。

### 未解決 (Gaps)
- Blender 5.3 公式の release notes（Rendering／EEVEE／Core）と、マニュアルのヘッドレス Eevee の説明を、ネットワーク制限で直接読めていない。iRender の記事（2026-10）が唯一の具体的な手順なので、公式で裏付けが必要。
- GarageFarm、Fox、RenderStreet の現行価格は自社ページを読めず、第三者の数値は互いに食い違う。各社の見積もり機能で、実シーンを使って確認する必要がある。
- RunPod／Vast.ai で Eevee が問題なく動いたという、2026 年の具体的な検証報告は見つからなかった。

---

## Q4. 自動化：コマンドラインレンダー、Python によるシーン構築とバッチ処理、ルックのテンプレート化（append／link、アセットライブラリ）、AI エージェントによる Blender 操作（MCP）は何ができ、どこに限界があり、どれだけ信頼できるか

### 要点 (Takeaway)
**再現性と信頼性が高いのは「CLI＋bpy スクリプト」**で、`blender -b file.blend -P setup.py -a -- 引数` の形でエージェントから安全に回せる。MCP は Blender の公式版（Blender Lab、2026 年 4 月公開、Blender 5.1 以上）とコミュニティ版（ahujasid の mcp-for-blender）がある。どちらも「シーンの調査、配置、設定、一括処理、デバッグ」には実用的だが、**造形や美的判断、細かいメッシュ編集には向かない**。Python のエラーを何度も繰り返す、タイムアウトする、ソケットに認証がない、といった制約もある。アセットはリンクとライブラリオーバーライドで共有し、5.3 で追加されたプロジェクトシステム（`.blender_project`）でパスを管理するのが現行のやり方。

### 出典付きの事実 (Cited Findings)
- **CLI（Blender 本体のソースにあるヘルプ文）** — [creator_args.cc](https://raw.githubusercontent.com/blender/blender/main/source/creator/creator_args.cc):
  - `-a` / `--render-anim`: "Render frames from start to end (inclusive)."
  - `-f <frame>`: カンマ区切り（空白なし）の複数指定と `..` による範囲指定ができ、`+`／`-` で相対指定もできる。
  - `-s` / `-e`: 開始と終了のフレームを設定する（相対指定可）。
  - `-o <path>`: `//` で始めると blend ファイルからの相対パス。`#` はフレーム番号に置き換わり、桁数のゼロ埋めになる。`#` がなければ `####` が付く。
  - `-F <format>`: OPEN_EXR／OPEN_EXR_MULTILAYER／FFMPEG などが使える（ビルドによる）。
  - `-P <filepath>`: "Run the given Python script file."。`--python-expr`: 式を実行する。`--python-exit-code <code>`: "Set the exit-code in [0..255] to exit if a Python exception is raised"。
  - `-t <threads>`（0 で全コア）、`--factory-startup`（ユーザーのスタートアップファイルを読まない）。
  - **"Arguments are executed in the order they are given."** たとえば `-f 1` を `-o` より前に書くと、出力先の指定が効かない。
- Cycles のデバイス指定は `--` の後に書く。例: `blender -b file.blend -f 20 -- --cycles-device OPTIX --cycles-print-stats`。指定できるのは CPU／CUDA／OPTIX／HIP／ONEAPI／METAL — [Blender Manual: Command Line Arguments (5.2)](https://docs.blender.org/manual/en/5.2/advanced/command_line/arguments.html)（検索要約経由）
- **アセット管理**:
  - Blender 5.3 に、任意で使えるプロジェクトシステムが追加された。`.blender_project` フォルダでルートを示し、パステンプレートで `project_root` 変数が使える。リンクされたパック済み ID の扱いも変わった — [Blender 5.3 release notes: Core](https://developer.blender.org/docs/release_notes/5.3/core/)（検索要約経由）
  - ライブラリオーバーライド: 実際のアセット（キャラクター、小物、セット）は依存関係を持つ複数のデータブロックでできている。キャラクターに必要なコレクションは、リンクしてインスタンス化したルートコレクションの子にまとめるのがよい。リンク元の構造が変わったらリシンク（再同期）が必要。リンク元にアニメーションデータがあると、オーバーライド側ではドライバーをほとんど編集できない — [Blender Manual 5.0: Library Overrides](https://docs.blender.org/manual/en/5.0/files/linked_libraries/library_overrides.html)
  - 一人制作の講演でも「データのリンク構成」が主要な話題になっている — [CGWORLD Blender Fes vol.6](https://cgworld.jp/special/blenderfes/vol6/?p=948)
- **公式 MCP（Blender Lab）**:
  - 置き場所は projects.blender.org/lab/blender_mcp で、説明は blender.org/lab/mcp-server。v1.0.0 が 2026-04-27、v1.0.2 が 2026-09-08、v1.0.3 が 2026-09-11（スクリーンショット取得の修正）。分析・デバッグ・スクリプト作成が主な用途で、アート生成は狙っていない — [StraySpark: official Blender MCP server comparison 2026](https://www.strayspark.studio/blog/official-blender-mcp-server-comparison-2026)（検索要約経由）
  - 必要なのは Blender 5.1 以上と MCP アドオン（v1.0.3）。通信方式は stdio と Streamable HTTP で、認証はない — [developersdigest: Blender MCP](https://www.developersdigest.tech/mcp-servers/blender-mcp)（未確認、二次情報）
  - Claude のコネクタ一覧には 2026 年 4 月に追加され、使うにはアドオンが必要 — [Claude Connectors: Blender](https://claude.com/connectors/blender)
- **コミュニティ版 MCP（ahujasid、現在の名前は mcp-for-blender）** — [README](https://raw.githubusercontent.com/ahujasid/blender-mcp/HEAD/README.md):
  - 必要なのは Blender 3.0 以上、Python 3.10 以上、uv。構成は、Blender 内でソケットサーバーを動かすアドオンと MCP サーバーの 2 つ。対応クライアントは Claude Desktop、Claude Code、Codex、Cursor、VS Code など。
  - ツール: `get_scene_info`、`execute_blender_code`（任意の Python を実行）、`look`（ビューポート・カメラ・多視点・アニメーションのストリップ・レンダーの確認）、`search_assets`／`import_asset`（Poly Haven、Sketchfab、Poly Pizza）、`generate_3d`（Tripo、Hunyuan3D、Hyper3D Rodin、Meshy）、`generate_gaussian_world`（World Labs、Blender 5.3 以上）、`generate_image`／`generate_video`（fal.ai 経由）など。`BLENDER_MCP_SAFE_MODE=1` でスクリプトを実行前に検査できる。
  - 制限: `execute_blender_code` は危険になりうる（"ALWAYS save your work before using it."）。大きな操作は分割が必要。**ソケットサーバーに認証も暗号化もない**ので、localhost で使い、リモートは SSH トンネル経由にする。
  - 既知の問題: タイムアウト、最初のコマンドが失敗することがある、MCP サーバーは 1 インスタンスのみ（Cursor と Claude Desktop の同時起動は不可）、Poly Haven のダウンロードがメインスレッドで固まる（1k／2k 推奨）、クラウドや VPN の IP では Poly Pizza が Cloudflare に弾かれる。
  - ライセンスは 2.4.0 で MIT から GPLv3 以上に変わった。テレメトリは、最小限の匿名記録が既定で送られる（`DISABLE_TELEMETRY=true` で停止）。
- 信頼性の評価:
  - Claude は今でも Python のエラーを出す。MCP によってエラーが Claude に戻るのでデバッグはできるが、複雑なスクリプトは何度も繰り返さないと動かないことが多い — [MindStudio: Claude + Blender MCP real-world performance](https://www.mindstudio.ai/blog/claude-blender-mcp-real-world-performance)
  - 複雑な美的判断（ライティングの違和感や構図のバランス）は人間が判断する必要がある — [yuv.ai: BlenderMCP](https://yuv.ai/blog/blender-mcp)
  - 窓の杜の連載では、ローカルの小型モデルでは性能が足りず、立方体の手前の面を削除した時点で直接操作のほうが早いと感じ、GUI 操作のほうが優れていると結論づけている — [窓の杜 Blender ウォッチング](https://forest.watch.impress.co.jp/docs/serial/blenderwthing/2111760.html)
  - Claude で 3D プリンター用の部品を設計し、実物として使えるところまで作れた事例もある — [ライフハッカー・ジャパン](https://www.lifehacker.jp/article/2606taught-claude-3d-design-prints-real-parts/)
  - プリミティブ、変形、基本的なマテリアル、ライトとカメラの配置は扱える（完璧ではないが、見て分かる形になる） — [Hackaday (2025-05-18)](https://hackaday.com/2025/05/18/mcp-blender-addon-lets-ai-take-the-wheel-and-wield-the-tools)

### 推論 (Inferences)
- **AI エージェントに任せる範囲の切り分け（推奨）**:
  - **任せやすい（CLI か MCP）**: フォルダとファイル名の規約の作成、ショットファイルの雛形の生成（カメラ・尺・解像度 1080×1920・fps・カラーマネジメント（AgX など）・出力パスを一括設定）、ルックテンプレートのリンクと適用、レンダー設定の点検（サンプル数、ノイズ除去、ボリュームのステップ）、バッチレンダーのジョブ投入、EXR からプレビュー動画への変換（ffmpeg）、ショット一覧とレンダー時間の記録、命名・コレクションの整理、外部パスの欠落チェック、ドライバーの依存関係のデバッグ。
  - **人間がやるべき（AI は補助）**: 造形（霊獣と人物の顔）、毛のスタイリング、キーアニメーション（特に四足の歩き方と重さ）、ライティングとグレーディングの美的判断、カメラの意図。
- **実装の型**: エージェントの操作は、MCP で対話的に試した処理を最終的に `.py` として git に保存し、CLI（`-b -P ... --python-exit-code 1`）で再実行できる形にする。これで「いつ実行しても同じ結果」を保てる。MCP は**調査と試作**、CLI は**本番**、と分ける。
- **ルックのテンプレート化**: `looks.blend`（ワールドと霧のボリューム、コンポジターのノード、ポストプロセス、AgX の設定）と `assets_*.blend`（人物・霊獣・神社の部品）をアセットライブラリとして登録する。各ショットは、それらをリンクしてライブラリオーバーライドする構成にする。プロジェクトシステムの `project_root` で絶対パス問題を避ける（5.3）。
- 公式 MCP とコミュニティ版を同時に起動すると、既定のポートがぶつかる可能性がある（日本語の解説で言及されていたが、出典を特定できていない。Gaps 参照）。

### 未解決 (Gaps)
- 公式 Blender Lab MCP が提供するツールの一覧と安全モデルは、一次情報（blender.org/lab）を読めず未確認。
- 「公式とコミュニティ版は既定で同じポートを使うので同時に使えない」という主張は、日本語の検索要約（[issoh.co.jp](https://www.issoh.co.jp/md/tech/18115) または [zenn.dev](https://zenn.dev/yuichi_ai/articles/2d689e5f848068) のどちらか）に含まれていたが、どの記事の記述かを確認できていない。
- MCP で動画制作を最初から最後まで行い、成功率や時間短縮を定量的に評価した報告は見つからなかった。

---

## Q5. Instagram リールの 2026 年仕様（解像度、アスペクト比、最大尺、ビットレートとコーデック、UI のセーフゾーン、フレームレート）と、暗く霧の多い場面での圧縮アーティファクト（バンディング）対策

### 要点 (Takeaway)
確実なのは **9:16、1080×1920、MP4（H.264）、最低 30fps、最低 720px、4:2:0**。中央の約 1080×1420 をセーフゾーンとし、上の約 210px、下の約 290px、右の約 60px は UI に隠れる。最大尺は 20 分とする情報（Buffer、2026 年 11 月）と 3 分とする情報が食い違うが、15〜30 秒なら関係ない。ビットレートの推奨は 3.5 Mbps から 10〜15 Mbps まで幅がある。HDR のアップロードは Meta が対応を発表している（HLG は動き PQ は不安定、という報告あり）。暗い霧の場面のバンディングには、**高ビット深度のマスター、ごく弱いグレイン（またはディザ）、アプリ内で編集しない、「最高画質でアップロード」をオン**、の組み合わせで対処し、実際にアップロードして確認するのが確実。

### 出典付きの事実 (Cited Findings)
- **Instagram ヘルプセンター（Reels Resolution and Size）**: 最低フレームレート 30fps、最低解像度 720px。「最高画質でアップロード」のトグルがある。技術仕様の節にはクロマサブサンプリング 4:2:0 の記載がある（10-bit の記載は確認できなかった） — [Instagram Help: Reels Resolution and Size](https://help.instagram.com/1038071743007909)（検索要約経由）
- 解像度とアスペクト比は、多くのガイドが 1080×1920（9:16）で一致している。ファイルサイズの上限は 4 GB、形式は MP4 か MOV — [SocialPilot: Instagram video size 2026](https://www.socialpilot.co/instagram-marketing/instagram-video-size) / [ContentStudio: Instagram reel size](https://contentstudio.io/blog/instagram-reel-size)
- **セーフゾーン**: 1080×1920 の中央、約 1080×1420。上 210px（ステータスバーなど）、下 290px（キャプション）、右 60px（アクションボタン）が UI に覆われやすい — [ContentStudio](https://contentstudio.io/blog/instagram-reel-size) / [Argil: Instagram Reel Size 2026](https://argil.ai/blog/instagram-reel-size-e350f)（第三者のガイド）
- **ビットレート**（第三者のガイドで食い違う）: 1080p で 10〜15 Mbps を推奨するものと、約 3,500 kbps とするものがある。コーデックは H.264 が無難 — [invideo](https://invideo.io/blog/instagram-reel-size-guide/) / [fliki](https://fliki.ai/blog/instagram-reel-dimensions-and-size-guide)（検索要約経由）
- **最大尺**: Buffer（2026 年 11 月に内容確認）は最大 20 分とし、フォロワー以外に推薦されるのは 3 分以下のリールのみとしている。リーチが最も伸びるのは 90 秒〜3 分 — [Buffer: How Long Should Instagram Reels Be](https://buffer.com/resources/instagram-reels-length)。一方、上限を 3 分とするガイドもある — [Metricool](https://metricool.com/instagram-reels-length/) / [Lilach Bullock](https://www.lilachbullock.com/instagram-reel-maximum-length/)
- **HDR**: Meta は、HDR 動画をリールにアップロードして HDR のまま再生できるようにした。サーバー側で HDR の色情報を保持したまま、HDR と SDR の両方の配信版を生成する（2023 年の技術ブログ） — [Meta Engineering: HDR video on Reels (2023-07-17)](https://engineering.fb.com/2023/07/17/video-engineering/hdr-video-reels-meta/)
- Meta の動画編集アプリ Edits は、最大 4K・60fps での書き出しと、SDR／HDR の選択に対応している — [Instagram Creators: How to upload high quality videos from Edits](https://creators.instagram.com/blog/best-camera-settings-instagram-reels)
- HLG は表示されるが PQ は表示されない、HDR がフィードで HDR として表示されない、といったユーザー報告がある（逸話レベル） — [Adobe Community: Instagram reels how to upload HDR](https://community.adobe.com/t5/premiere-pro-discussions/instagram-reels-how-to-upload-hdr/td-p/13544657) / [Adobe Community: iPhone HDR not showing](https://community.adobe.com/t5/premiere-pro-discussions/instagram-iphone-hdr-video-not-showing-in-hdr/td-p/14337962)
- **バンディングと圧縮**:
  - 空や暗いライティングなど、なめらかなグラデーションに出るバンディングは、圧縮がかかりすぎている兆候。ビットレートが下がると、速い動き・影・グラデーションから先に崩れる — [Visnalize: Instagram media specs & compression guide](https://visnalize.com/blog/instagram-media-specs-compression-guide)
  - グレインについては意見が分かれる。0.5〜1% 程度のごく弱いフィルムグレインがグラデーションのバンディングを隠すという意見と、アップロード前にノイズを除去したほうが、IG の圧縮でグレインが泥のようなブロックになるのを防げるという意見がある — [VanceAI](https://vanceai.com/posts/how-to-improve-instagram-video-quality/) / [Lilach Bullock: fix Reels quality dropping](https://www.lilachbullock.com/fix-instagram-reels-quality-dropping-after-upload/)
  - IG のリール／ストーリーのエディタでテキストやステッカーを足したり、トリミングしたりすると、動画全体が再エンコードされる — [Lilach Bullock](https://www.lilachbullock.com/fix-instagram-reels-quality-dropping-after-upload/)（検索要約経由）
  - 容量を節約しようと低いビットレートで書き出すと、IG の圧縮が始まる前に自分で画質を落とすことになる — [Lesfm: How to upload high-quality videos to Instagram (2026-04-12)](https://lesfm.net/blog/how-to-upload-high-quality-videos-to-instagram/)

### 推論 (Inferences)
- **推奨する納品設定**（推論。上の情報と一般的なポストプロダクションの知識から組み立てた）:
  - レンダー: マルチレイヤー EXR（16 ビットの half か 32 ビットの float。`-F OPEN_EXR_MULTILAYER`）。ビュー変換は AgX など。コンポジットとグレーディングは浮動小数点のまま行う。
  - **マスター**: ProRes 422 HQ、または 10 ビットの HEVC／DNxHR で、1080×1920 にする。
  - **アップロード用**: H.264 High、1080×1920、ビットレート 15〜25 Mbps 程度の VBR（2 パス）、BT.709、4:2:0、AAC 48kHz 320kbps。複数の設定で書き出し、非公開のテスト投稿や下書きで見比べる。
  - **バンディング対策**: (1) 霧や空のグラデーションには、細かなノイズ（ボリュームの密度にノイズテクスチャを入れる、ライトのフリンジに揺らぎを足す）を**絵作りの段階で**加える。(2) 最終段で、輝度ベースのごく弱いグレインかディザを加える（Blender のレンダー設定にある「ディザ」も候補）。(3) 真っ黒付近の長いグラデーションを避け、黒をわずかに持ち上げる。(4) テキストや字幕は編集ソフト側で焼き込み、IG のエディタではトリミングもしない。(5) 「最高画質でアップロード」をオンにする。
- **フレームレート**: ヘルプセンターに「最低 30fps」とある以上、**30fps でレンダーする**のが最も安全。24fps で作るなら、実際にアップロードして動きのカクつきや変換の有無を確かめる必要がある（24fps の扱いは確認できていない）。
- HDR（HLG）での納品は、霧のグラデーションを保ちやすくなる可能性がある。ただし表示が端末に依存し報告も不安定なので、初回は SDR を基本にするほうがリスクが低い。

### 未解決 (Gaps)
- Instagram の公式ヘルプセンターを直接読めず、10 ビットへの対応、24fps の扱い、ビットレートの上限、最大尺の公式値は未確認。
- 公式のセーフゾーン（Meta 広告のガイドなど）の数値を一次情報で確認できていない（上の数値は第三者のガイド）。

---

## Q6. AI で生成・補正したコンテンツを Instagram に載せるときのラベル（Meta の「AI 情報」ラベル）

### 要点 (Takeaway)
Meta は、**写実的な動画やリアルな音声を、AI を含むデジタル手段で生成・改変した場合**に、投稿時の「AI で作成」ラベルを付けるよう求めることがあり、付けなかった場合のペナルティもありうるとしている。システムが AI の信号を検出すると、「AI 情報」ラベルが自動で付く。2026 年 8 月 31 日からは、**AI で生成した人物を自分の存在として見せるアカウント**に「AI-generated profile」ラベルが必要になり、付けないとリールや発見タブでのリーチが制限される。ただし、AI ツールを使うすべてのクリエイターが対象ではない。Blender で作った CG の最終映像に、AI の生成映像やアップスケールを使わないのであれば、基本的に投稿へのラベルは不要と考えられる。

### 出典付きの事実 (Cited Findings)
- Meta は、写実的な動画やリアルな音声がデジタルに作成・改変されたもの（AI を含む）であるとき、AI ラベルを求めることがある。この要件は画像には適用されない。ラベルが必要なのに付けずに共有すると、ペナルティが科されることがある — [Meta Help: How to identify AI content on Meta products](https://www.meta.com/help/artificial-intelligence/1783222608822690/)（検索要約経由）
- 2024 年 2 月の Meta の発表: 写実的な動画やリアルな音声を投稿する際に開示ツールを使うよう求め、使わなかった場合にペナルティを科すことがある。欺瞞のリスクが特に高い場合は、より目立つラベルを付ける権利を留保する — [Meta Newsroom: Labeling AI-Generated Images on Facebook, Instagram and Threads (2024-02)](https://about.fb.com/news/2024/02/labeling-ai-generated-images-on-facebook-instagram-and-threads/)
- 投稿者は「AI で作成とラベル付け」を選べる。Instagram が AI の信号を検出できない場合は、自分でラベルを付ける必要がある。投稿者がラベルを付けなくても、Meta が AI 製と検出すればラベルが付く。また、AI で生成したコンテンツすべてにラベルが付くわけではない — [Instagram Help](https://help.instagram.com/761121959519495)（検索要約経由）
- 2024 年に「Made with AI」は「AI info」に改称された。AI で**編集**しただけのコンテンツは、ラベルが投稿のメニューの中に移され、目立たなくなった — [TechCrunch (2024-09-12)](https://techcrunch.com/2024/09/12/meta-is-making-its-ai-info-label-less-visible-on-content-edited-or-modified-by-ai-tools)
- 2026 年 5 月: アカウント単位の任意の「AI creator」ラベルをテストした — [Hypebeast (2026-05)](https://hypebeast.com/2026/5/instagram-tests-voluntary-ai-creator-label-on-profiles) / [Engadget](https://engadget.com/2162426/instagram-is-testing-optional-ai-creator-labels)
- 2026 年 8 月 31 日: このラベルが「AI-generated profile」に改称された。AI で生成した人物を見せるのにラベルを付けていないアカウントは、リールや発見タブでのリーチが下がる。自主的にラベルを付けたアカウントのリーチに影響はない。AI ツールを使うすべてのクリエイターにプロフィール全体へのラベルを求めるものではない — [TechCrunch (2026-08-31)](https://techcrunch.com/2026/08/31/instagram-puts-new-limits-on-undisclosed-ai-profiles/) / [MediaPost](https://www.mediapost.com/publications/article/417580/instagram-limits-creators-reach-for-profiles-with.html)
- 広告については、Meta が 2025 年 2 月に生成 AI の透明性の扱いを広告製品にも広げた — [Meta Newsroom (2025-02)](https://about.fb.com/news/2025/02/gen-ai-transparency-metas-ads-products/)

### 推論 (Inferences)
- **このリールでの判断の目安**:
  - AI を**概念画やムードボードだけ**に使い、最終の映像は Blender で作る場合: ラベルは不要と考えられる（最終の映像が「AI で生成・改変した写実的動画」に当たらないため）。
  - AI で生成した 3D メッシュ（Hunyuan3D／Rodin など）を素材にして、Blender で仕上げる場合: 最終映像は CG レンダーなので、判断が分かれる。安全側に倒すなら自主的にラベルを付ける。少なくとも、キャプションで制作方法（Blender 製）を明示しておくとよい。
  - AI 動画生成、AI による補間・アップスケール、AI 音声などを**最終の映像や音に使う**場合で、それが写実的なら、「AI で作成」ラベルを付けるべき。
  - 人物は CG のキャラクターであって「実在の人物を装う」わけではないので、「AI-generated profile」ラベル（AI で生成した人物をアカウントの主体として見せる場合）の対象にはならない可能性が高い。
- 参考にしたリール（@bywind_art）は AI 生成の作品で、#AIArt を付けている（同じフォルダの reference_reel_and_creator.md を参照）。Blender で作る本作は「手作りの CG」であることを差別化要素として打ち出せる。

### 未解決 (Gaps)
- Meta のヘルプページ本文（最終更新日、AI で補正しただけのものの扱い）を直接読めず、要件の細部は検索要約に頼っている。
- 「AI 生成の 3D アセットを含む CG レンダー」がラベルの対象になるかを明記した公式の記述は見つからなかった。

---

## Q7. 音：ロイヤリティフリーの音楽と SE の入手先、オリジナルのリールでの Instagram の音源ライセンスの基本

### 要点 (Takeaway)
最も安全なのは、**自作した音、または商用に使えると明示された素材（Pixabay、Freesound の CC0）だけでミックスし、オリジナル音源として投稿する**ことである。Meta Sound Collection（14,000 曲以上、ロイヤリティフリー、商用可）は手軽だが、**Facebook と Instagram での利用に限られる**。Epidemic Sound の Creator プランは非商用に限られる。

### 出典付きの事実 (Cited Findings)
- Meta Sound Collection は 14,000 以上の曲と音を収録し、完全にロイヤリティフリーで、リールとストーリーで安全に使える。広告などの商用目的にも使える — [Instagram Help (Sound Collection)](https://help.instagram.com/ipad-app/402084904469945)（検索要約経由）
- Sound Collection の曲が許諾されているのは Facebook と Instagram での利用に限られ、TikTok、YouTube、LinkedIn に転載すると許諾の対象外になる。個人アカウントは使える楽曲ライブラリが広いが、ビジネスアカウントは Sound Collection に限られる。個人向けに許諾された曲は、ブーストや広告にするとミュートされることがある — [Foxi Music: Instagram Reels Music Copyright 2026](https://www.foximusic.com/blog/instagram-reels-music-copyright-legal-guide/)（楽曲を販売する事業者のブログ）
- Instagram に並ぶ他のクリエイターの「オリジナル音源」は、Meta が許諾したものではない — [Foxi Music](https://www.foximusic.com/blog/instagram-reels-music-copyright-legal-guide/)
- 「ロイヤリティフリー」は無料という意味でも、著作権がないという意味でもない — [Sprintlaw (UK)](https://sprintlaw.co.uk/articles/how-to-add-music-to-instagram-reels-without-copyright-issues-the-definitive-guide-for-uk-businesses-creators/)
- Freesound はアップロードした人が CC0、CC BY、CC BY-NC からライセンスを選ぶので、商用利用やクレジットの要否は音ごとに異なる。ダウンロードには登録が必要 — [licenseorg: Freesound vs Epidemic Sound](https://licenseorg.com/compare/freesound-vs-epidemic-sound) / [positioniseverything: Freesound](https://www.positioniseverything.net/tools/freesound/)
- Pixabay はクレジット不要で商用利用でき、主な制限は素材単体での再販売の禁止 — [toolradar: best free music and SFX for commercial use](https://toolradar.com/guides/best-free-music-and-sound-effects-for-commercial-use)
- Epidemic Sound: Creator プランは非商用の公開向けで、クライアント案件やブランド向けのコンテンツには Pro 以上が必要。価格は第三者のサイトによると、Creator が年払いで月 $9.99（月払いなら $17.99）、Pro が $16.99（$39.99） — [Epidemic Sound: personal subscription](https://www.epidemicsound.com/our-plans/personal-subscription/) / [Wyzowl: Epidemic Sound review](https://www.wyzowl.com/epidemic-sound-review/)

### 推論 (Inferences)
- 15〜30 秒のゲームシネマ風の作品なら、**音の設計が見た目の質感を大きく底上げする**（霊獣の足音、鈴、風、霧の低音、神社の木のきしみ）。SE は Freesound の CC0 と Pixabay から集め、各素材の URL とライセンスを `audio/LICENSES.csv` に記録する（AI エージェントに自動で記録させやすい作業）。
- 音楽は、(a) 自作、(b) 商用ライセンスのある素材（Epidemic Pro など）、(c) IG のアプリ内で Sound Collection を重ねる、の 3 案がある。他のプラットフォーム（YouTube Shorts、TikTok）にも転載するなら (a) か (b) にする。
- ラウドネスはモバイル向けに −14 LUFS 前後を目安にする（一般的な配信の慣習であり、IG の公式値は確認していない）。

### 未解決 (Gaps)
- Instagram 公式の「オリジナル音源」の扱い（他人が自分の音源を使えるようにする設定や、Content ID 型のミュート基準）の一次情報は読めなかった。
- Artlist の 2026 年の価格は確認できなかった。

---

## Q8. 一人制作者（初級〜中級と、経験者）にとっての現実的なスケジュールと費用、そしてどこで詰まりやすいか

### 要点 (Takeaway)
スタジオでも 5〜30 秒の 3D アニメーションに 2〜6 週間かかり、外注相場では 30 秒の基本的な 3D 作品が $5,000〜15,000 である。一人制作の短編は、10〜13 分の作品に 3〜5 年かかった例が多い。本作（15〜30 秒、4〜8 ショット、人間 1 人と四足の霊獣 1 体と神社）の見積もりは、**経験者で約 120〜330 時間（フルタイムで 3〜8 週間）、初級〜中級で約 300〜800 時間（週 20 時間で 4〜9 か月）**（推論）。現金で出ていく費用は、手元に GPU があれば $0〜数百（主にクラウドのレンダー代と音素材）。最も詰まりやすいのは、**四足の霊獣（毛・リグ・歩き）、ボリュームのレンダー時間、作品の規模が膨らむこと、アニマティックを確定しないまま先に進むこと**。

### 出典付きの事実 (Cited Findings)
- スタジオの目安: 5〜30 秒の短い 3D アニメーションに 2〜6 週間 — [Pixune: How Long Does 3D Animation Take](https://pixune.com/blog/how-long-does-it-take-to-create-3d-animation/)
- 外注相場: 30 秒の基本的な 3D 製品アニメーションが $5,000〜15,000。スタジオの時間単価は $100〜400 — [framesixty: How Much Does 3D Animation Cost (2026)](https://framesixty.com/how-much-does-3d-animation-cost/) / [twine: How much does 3D animation cost](https://www.twine.net/blog/how-much-does-3d-animation-cost)（ベンダーの資料で、どちらの数値がどちらの記事かは検索要約上で曖昧）
- 細部が多くキャラクター同士のやり取りが複雑な 30 秒は、動きが単純な 60 秒より工数がかかることがある — [Pixune](https://pixune.com/blog/how-long-does-it-take-to-create-3d-animation/)
- 80.lv の記事の見出しは「アニメ調の Blender アニメーションに 150 時間をかけた」（尺と内訳は本文を読めず未確認） — [80.lv](https://80.lv/articles/artist-spent-150-hours-working-on-this-amazing-anime-inspired-blender-animation)
- 一人制作の長期の例: 『SEN』（5 年）、SouthernShotty『Watermelon Girl』（13 分、5 年、Blender を独学しながら）、『New Man』（10 分、約 3 年） — [Digital Production (2026-01-14)](https://digitalproduction.com/2026/01/14/sen-five-years-making-a-solo-3d-film/) / [CG Channel (2024-04-22)](https://www.cgchannel.com/2024/04/the-making-of-for-watermelon-girl-charts-a-five-year-labor-of-love) / [BCON 2024 #1962](https://conference.blender.org/2024/presentations/1962/)
- 短期の例: 橘剛史氏の『Anicca』は、撮影から編集、CG の合成、完成までを 1 週間で仕上げた（実写と CG の合成） — [CGWORLD: Anicca](https://cgworld.jp/feature/202103-aniccai.html)
- 詰まりやすい点の根拠:
  - ボリュームのレンダー時間（48 時間かかった例、Eevee-Next のボリュームの後退） — [Blender Artists](https://blenderartists.org/t/a-very-long-rendering-of-a-short-animation-48-hours/1621329) / [Blender issue #125364](https://projects.blender.org/blender/blender/issues/125364)
  - 毛とボリュームによる VRAM 不足 — [Evetech](https://evezone.evetech.co.za/build-lab/system-requirements-for-blender-south-africa-build-guide)
  - ライブラリオーバーライドのリシンクと、アニメーション付きのリンク素材の制約 — [Blender Manual 5.0: Library Overrides](https://docs.blender.org/manual/en/5.0/files/linked_libraries/library_overrides.html)
  - アニマティックがいちばん大変だった — [Digital Production: SEN](https://digitalproduction.com/2026/01/14/sen-five-years-making-a-solo-3d-film/)
  - MCP で Python のエラーを繰り返す — [MindStudio](https://www.mindstudio.ai/blog/claude-blender-mcp-real-world-performance)

### 推論 (Inferences)
- **工程別の工数見積もり**（推論。上の事例の幅と工程の性質から置いた、桁の目安）:

| 工程 | 経験者 (時間) | 初級〜中級 (時間) | 備考 |
|---|---|---|---|
| コンセプト・ムードボード・AI 概念画 | 4–8 | 8–20 | AI 画像生成で短縮しやすい |
| 縦型絵コンテとアニマティック（仮の音を含む） | 6–12 | 15–30 | 尺をロックする |
| 3D レイアウトとプリビズ（カメラ） | 6–12 | 15–30 | カメラをロックする |
| 人物（ベースメッシュ／既製品を改変、服、髪、リグ） | 15–40 | 40–120 | 既製のベースを使えば下限 |
| 四足の霊獣（スカルプト、リトポ、UV、毛、リグ） | 25–60 | 60–160 | **最大のリスク** |
| 神社の環境（キット化、散布、Poly Haven などの素材） | 15–40 | 30–100 | 写る範囲だけ作る |
| ルックデブ | 6–15 | 15–40 | ルックのテンプレートとして再利用 |
| アニメーション（4〜8 ショット、人物＋四足） | 20–60 | 50–150 | 四足の歩きは参考映像が必須 |
| FX とシミュレーション（霧、舞う粒子、布） | 5–20 | 15–50 | |
| ショットごとのライティング | 8–20 | 15–40 | |
| レンダー管理（テストと修正） | 5–15 | 10–30 | 機械の稼働時間は別 |
| コンポジットとグレーディング | 4–10 | 8–20 | |
| 音（SE、音楽、ミックス） | 4–10 | 8–20 | |
| 編集と納品テスト | 2–6 | 4–10 | |
| **合計** | **約 125–330** | **約 285–820** | |

- **AI エージェントで削れる部分**: ファイル管理・設定・バッチ処理・記録などの定型作業で、全体の 5〜15% 程度と見込む（推論）。造形・アニメーション・美的判断はほとんど削れない。生成 AI の 3D（霊獣の叩き台など）はスカルプトの初期段階を短くできる可能性があるが、トポロジー・UV・毛・リグの作業は残る。
- **費用（現金）**の目安（推論）:
  - Blender は無料。
  - クラウドのレンダー: Eevee 中心なら $0、Cycles を RunPod／Vast で使うなら約 $100〜330、マネージド型のファームなら数百〜千ドル台。
  - 音: $0（CC0、Pixabay）か、Epidemic などの月額。
  - AI 画像／3D 生成の API 費用: 未確認（Gaps 参照）。
  - 機材を新しく買う場合は、GPU だけで十数万〜数十万円。
- **規模を抑える方法**（推論）: 霊獣は**半身が霧に隠れる、シルエットとアップ中心のカメラ**にして、毛と歩行を見せる秒数を減らす。人物は後ろ姿や引きの画を中心にして、顔のアップを 1 カットに絞る。神社はカメラに写る範囲だけを作り、キット化する。ショットは 4〜5 本、尺は 15〜20 秒から始め、縦切り検証の後で増やすかを判断する。
- **詰まりやすい点（優先度順、推論）**:
  1. 四足の霊獣の造形・毛・リグ・歩き（工数の 3〜4 割を占めうる）
  2. ボリュームとヘアのレンダー時間と VRAM（縦切り検証の前に本番レンダーへ進むと破綻する）
  3. アニマティックとカメラを確定しないままアセット作りに入り、作り直しが起きる
  4. リンクとオーバーライドの構成が崩れる（リシンクの失敗、パス切れ）
  5. IG の圧縮で霧がバンディングし、完成後に作り直しになる（G4 で検証しておく）
  6. 作品の規模が膨らむ（『Flow』のパイロットの教訓）

### 未解決 (Gaps)
- 15〜30 秒規模の一人制作で、工程ごとの時間を公開している事例は見つからなかった（80.lv の 150 時間の記事は本文を読めていない）。上の工数表は推論である。
- AI 3D 生成サービス（Tripo、Hunyuan3D、Rodin、Meshy）の 2026 年 12 月時点の価格と、毛のある四足クリーチャーでの品質は調べられていない。
- 日本の一人制作者が 15〜30 秒の作品について note.com などで書いた工数の記録は、今回の検索では見つからなかった。
