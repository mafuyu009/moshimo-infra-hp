# 参考リール (instagram.com/reel/DeaCPNhsXfm) と投稿クリエイターの制作手法

調査日: 2026-12-05。数値はすべてこの日に取得したもの。
取得方法のメモ: instagram.com への直接アクセスは、このセッションでは WebFetch（DNS 解決不可）でも Playwright（ERR_TUNNEL_CONNECTION_FAILED）でもブロックされた。/embed/captioned/ の URL も Firecrawl に拒否された。正規の reel URL とプロフィール URL は Firecrawl の scrape（データプロバイダ "influencers-club" 経由）で取得できた。ただし得られたのはキャプション、日付、各種カウントだけで、**動画そのもの（映像・尺・音声・コメント本文）は見られていない**。Oriane のインデックスにこのリールは登録されていなかった（字幕・フレーム・音声データは取れず）。

**最重要の結論（何より先に）:** このリールは Blender の作品ではない。投稿者は **By Wind | 往事随风 (@bywind_art)** で、自身を「AI Filmmaker & Prompt Artist」と名乗り、bio に「Higgsfield Partner | PixVerse CPP」と書いている。リールには #AIArt のタグが付いている。Blender、Unreal、手作業の 3DCG パイプラインを使ったという証拠は見つからなかった。ブリーフの前提（「ハイエンドなゲームに見える Blender 3DCG」）は当てはまらない。

---

## Q1. リール DeaCPNhsXfm は誰が投稿し、何が映っているのか。キャプションやコメントに制作方法は書かれているか

### 要点
投稿者は @bywind_art（By Wind | 往事随风 · AI Art）、投稿日は 2026-10-12。中国神話の霊獣「角端（Jiaoduan）」を題材にした漢英併記のポエム調キャプションで、AI と明示したハッシュタグが付いている。このキャプションにはツール名もソフトのバージョンも書かれていない。同アカウントの後発投稿の多くは「🎬 Created with @higgsfield.ai」とクレジットしている。

### 出典付きの事実
- 正規 URL は https://www.instagram.com/p/DeaCPNhsXfm/ に解決される。ページタイトルは「Reel by By Wind | 往事随风 · AI Art (@bywind_art)」 — [Instagram reel（Firecrawl 経由）](https://www.instagram.com/reel/DeaCPNhsXfm/)
- 投稿日 2026-10-12。2026-12-05 時点で **789,555 いいね・コメント 1,749 件・再生 13,902,183 回** — [Instagram reel](https://www.instagram.com/reel/DeaCPNhsXfm/)
- キャプション冒頭（原文）: 「雪尽天门外，角端踏云来。」 / "Beyond the Snowbound Gates of Heaven, the Sacred Jiaoduan Emerges from the Clouds." 続けて 「千峰覆雪，万壑无声。古老的角端自雪岭深处缓缓现身，独角指天，巨蹄踏破寒雾。她独立天门之下，仰望那道如山般的身影。」 英訳部分: "Beneath the celestial gate, a lone traveler gazes upward." 最後は質問で締めている: "If the sacred Jiaoduan opened a path through the snowy mountains, where would you wish to go?" — [Instagram reel](https://www.instagram.com/reel/DeaCPNhsXfm/)
- ハッシュタグ: #角端 #东方神话 #东方美学 #上古瑞兽 #中国神话 #雪境仙宫 #Jiaoduan #ChineseMythology #OrientalFantasy #MythicalCreatures #CinematicArt #AIArt — [Instagram reel](https://www.instagram.com/reel/DeaCPNhsXfm/)
- このキャプションには Blender・Eevee/Cycles・Unreal・アドオン・アセット、どの AI ツールの名前も出てこない（取得したキャプション全文で確認） — [Instagram reel](https://www.instagram.com/reel/DeaCPNhsXfm/)
- 画面に映る内容（**キャプションの記述に基づくもので、映像は未確認**）: 雪に覆われた峰々と霧の谷、雪の山から現れる巨大な一角の霊獣（角端）、そして「天门（天の門）」の下でその巨体を見上げるひとりの女性の旅人。
- プロフィール（2026-12-05 時点）: 「By Wind | 往事随风 / AI Filmmaker & Prompt Artist / Oriental Fantasy · Cinematic Worlds / Higgsfield Partner | PixVerse CPP / PixVerse 25% OFF: bywinda85」、フォロワー 90,949、フォロー 62 — [Instagram プロフィール](https://www.instagram.com/bywind_art/)
- 2026-10-20 にフォローアップの角端リールを投稿（「寒山不闻语，独角问苍生。」）。2,147 いいね・コメント 19 件・再生 44,836 回。こちらにもツールのクレジットはない — [Instagram reel Deuz1fOhecF](https://www.instagram.com/reel/Deuz1fOhecF/)
- 2026-12-03 の角端の別バージョンは「🎬 Created with @higgsfield.ai」とクレジットしている（FB ミラーのタイトルと X の投稿で確認）。526 いいね・再生 17,625 回 — [Facebook video](https://www.facebook.com/bywindart/videos/%E7%8B%AC%E8%A7%92%E9%97%AE%E8%8B%8D%E7%A9%B9%E6%B8%85%E9%A3%8E%E6%B8%A1%E5%B1%B1%E6%B2%B3-jiaoduan-the-celestial-herald-of-wisdom-and-peace-created-with-higgsf/1626590912115994/); [X post](https://x.com/bywind_art/status/2128613597932638478); [Instagram プロフィールの最近の投稿一覧](https://www.instagram.com/bywind_art/)
- 2026-12-03〜04 の最近の投稿（鳳凰、飛廉、戦龍、雪の龍、雲上の宮殿）の多くに「🎬 Created with @higgsfield.ai」と #Higgsfield が付いている。例: 「凤羽落人间，浮生见惊鸿。」（2026-12-04） — [Instagram post Dgiz807gUzH](https://www.instagram.com/p/Dgiz807gUzH/)

### 推論
- このリールには #AIArt が付き、ツール名がなく、投稿者の自己紹介は AI 映像作家で、Higgsfield と PixVerse のパートナーである。以上から、DeaCPNhsXfm は AI 動画生成サービス（Higgsfield か PixVerse の可能性が高い）で作られたと考えられる。ただしこの投稿自体にはモデル名が書かれていないので、どのツールかは確定できない。
- 2026-10-12 の投稿の後、角端を何度もリメイク・再投稿している（10/20、12/03）。バズった題材を AI で作り直して量産していると読める。

### 未解明
- 動画そのもの（尺、縦横比、カット数、カメラワーク、音楽・SE）は見られていない。Instagram がブロックされており、Oriane にも未登録だったため。
- コメント欄の中身（「どうやって作ったの？」系の質問や投稿者の返信）も読めていない。
- どの生成モデルを使ったか（Higgsfield 上の Kling、Seedance、Veo、Cinema Studio、あるいは PixVerse など）はこのリール単体からは不明。

---

## Q2. このクリエイターは Blender のノウハウ（チュートリアル、ブレイクダウン、講座）を公開しているか。どこで、何を教えているか

### 要点
Blender、Unreal、3DCG に関するノウハウは見つからなかった。投稿者は AI 映像作家で、Instagram、Facebook、X、YouTube、genFEED、Bilibili にアカウントがある。ただし確認できた範囲では、チュートリアル、Patreon/Gumroad の商品、講座、制作ブレイクダウンはどこにもない。公開している「ノウハウ」らしきものは、PixVerse のアフィリエイト割引コードと、キャプションに一度だけ出てくる「→ Prompt」の表記くらいである。

### 出典付きの事実
- X: @bywind_art（表示名「往事随风」）。bio は「AI Filmmaker · Visual Artist / Oriental Fantasy · AI Cinema / Myth · Cinematic Worlds」、FB へのリンクあり。フォロワー 4,283 — [X プロフィール](https://x.com/bywind_art)
- Facebook: ページ「By Wind｜往事随风」(@bywindart)。検索スニペット時点でフォロワー 127,610 — [Facebook ページ](https://www.facebook.com/bywindart/)
- YouTube: @ByWindAI「By Wind 往事随风」。検索スニペットでは登録者 2 人・動画 4 本、ショートのみ。チャンネルのタグは「AI Filmmaker」「AI filmmaking」「AI short film」「Oriental Fantasy」「Chinese mythology」など — [YouTube @ByWindAI/shorts](https://www.youtube.com/@ByWindAI/shorts)
- Bilibili: 「ByWind_往事随风」。紹介文は「AI影像创作者· 东方幻想美学 山海神兽｜云上仙宫｜古代中国｜诗意短片 以AI为笔，重构东方神话与电影世界」。動画は 0 本（「Ta还没有投过稿」） — [Bilibili space](https://space.bilibili.com/3494360777754763)
- genFEED（AI 動画の共有サイト）: @bywindart。動画 1 本「Luwu — The Nine-Tailed Guardian of Kunlun」（**尺 0:15**）。説明は「Original AI Film by By Wind | 往事随风」。モデル名やプロンプトは載っていない — [genFEED プロフィール](https://genfeed.co/bywindart); [genFEED 動画](https://genfeed.co/video/9c79eb93-8b66-45af-9fd1-83bc26bbce66)
- 2026-09-28 の投稿（飛廉、3,712,021 再生、143,509 いいね）にはキャプションの中に「→ Prompt」という一行がある。プロンプトが本文に貼られているわけではない — [Instagram reel Dd1NsCDhq4R](https://www.instagram.com/p/Dd1NsCDhq4R/)
- 「bywind_art / bywindart」×「prompt / Higgsfield」で Web 検索したが、チュートリアルもプロンプト集も見つからなかった（Firecrawl 検索、2026-12-05）。
- 中国語圏の「AI 神獣」ジャンル全般のチュートリアルは他の作者のものがある（By Wind 本人ではない）。例: 「【AI搞钱实操】AI神兽爆款视频制作流程，Midjourney+海螺AI一键生成」。Midjourney で神獣の静止画を作り、海螺 AI（Hailuo）で動画にする流れと、バズる要素の分析を扱っている。公開日は未確認 — [YouTube](https://www.youtube.com/watch?v=ppDQsJvexx0)

### 推論
- Patreon、Gumroad、講座が見つからないので、By Wind の収益源は AI ツールのパートナー契約（Higgsfield Partner、PixVerse CPP = Creator Partner Program と思われる）やアフィリエイトコードだと考えられる。教材を売るタイプのクリエイターではない。
- 「→ Prompt」はコメント誘導（「Prompt とコメントしたら DM で送る」のような）や、プロンプト共有のティザーの可能性がある。未確認。

### 未解明
- Instagram のハイライト、ストーリーズ、DM 配布のプロンプト、Higgsfield コミュニティ内の投稿は見られていない。
- Facebook グループに「Mythic East by Wind」という名義で 2026-10-12 に麒麟の動画（#MuseAI タグ）が投稿されている。同一人物かどうかは確認できていない — [Facebook group post](https://www.facebook.com/groups/1013841164288607/posts/1405955771743809/)

---

## Q3. 「ゲームっぽいルック」は Blender 単体、Unreal、AI の video-to-video・アップスケール処理のどれから来ているのか

### 要点
手に入った証拠はすべて **AI 動画生成**を示している。Blender や Unreal の使用を示すものは一つもない。作者は自分の作品を「AI Art / AI Film / AI Cinema」と呼び、Higgsfield をクレジットし、Higgsfield と PixVerse のパートナーを名乗っている。Higgsfield は Kling、Seedance、Veo などのモデルと、自社のカメラ・レンズ制御ツール（Cinema Studio）をまとめて提供するプラットフォームである。

### 出典付きの事実
- 自己紹介: 「AI Filmmaker & Prompt Artist … Higgsfield Partner | PixVerse CPP」 — [Instagram プロフィール](https://www.instagram.com/bywind_art/)
- 作品のタグは #AIArt #AIFilm #AICinema #AIFilmmaking #Higgsfield（複数の投稿で確認） — [Instagram post Dgiz807gUzH](https://www.instagram.com/p/Dgiz807gUzH/); [Instagram reel Dd3TYGOBr-t](https://www.instagram.com/p/Dd3TYGOBr-t/)
- Higgsfield は「35 以上のモデルとツールを 1 つのサブスクで」提供し、自社ツールとしてカメラ制御用の Cinema Studio、キャラクター一貫性用の Soul ID、LipSync Studio、Claude 用の MCP コネクタを持つ（記事の公開日は不明、2026-12-05 取得） — [Higgsfield blog: The 10 Best AI Video Models in 2026](https://higgsfield.ai/blog/5-Best-AI-Video-Models-2026-Tested-Compared)
- Higgsfield Cinema Studio 4.0 の設定項目: カメラボディ（Modern / 35mm Film / 8mm Film / DV Camcorder）、5 種のレンズ（Clean Sharp / Anamorphic / Vintage Anamorphic / Warm Vintage / Halation Vintage）、絞り（f/1.4 / f/4 / f/11）、30 以上のカメラムーブのプリセット（POV、Robot arm、Pan、Dolly in、Helicopter shot など）。プロンプトの中で「SHOT 2 (3.0s to 5.0s), CLOSE-UP: …」のように秒単位でショットを指定する書き方を推奨している — [Higgsfield Cinema Studio 4.0: Complete Guide](https://higgsfield.ai/blog/cinema-studio-4-0-complete-guide)
- Higgsfield のサイトで扱っているモデルとアプリ（2026-12-05 時点）: Kling 4.0 / 3.0、Veo 3.1、Seedance 2.5 / 2.0、Wan 2.6、Grok Imagine 1.5、Nano Banana Pro、GPT Image 2、Video to Video AI、「3D Render」アプリ、Camera Controls など — [Higgsfield Cinema Studio ページ](https://higgsfield.ai/cinematic-video-generator)
- Higgsfield の Camera Controls は「50+ Cinematic AI-Motion Presets」（クラッシュズーム、クレーン、FPV ドローン、スノーリカムなど） — [Higgsfield Camera Controls](https://higgsfield.ai/camera-controls)

### 推論
- 見た目の印象（UE5 のシネマティックや AAA ゲームのトレーラー風）は、最新の動画生成モデルが学習データから再現した「ゲーム CG・映画 VFX 風」の質感であって、ゲームエンジンでレンダリングした結果ではない可能性が高い。Blender のレンダーに AI の video-to-video をかけたハイブリッドだという証拠は見つかっていない。
- 典型的な作り方は次の流れだと推測される（**推論・未確認**）: ① 画像モデル（Nano Banana Pro、GPT Image、Midjourney など）で巨大な霊獣と小さな人物の構図の静止画を作る → ② Higgsfield 上の動画モデルで image-to-video、カメラムーブのプリセットを指定 → ③ 複数カットを編集でつなぎ、音楽と SE を付ける。ジャンル全体の参考として、別作者のチュートリアル「Midjourney+海螺AI」も同じ「静止画→動画化」の型である — [YouTube（別作者）](https://www.youtube.com/watch?v=ppDQsJvexx0)

### 未解明
- DeaCPNhsXfm で具体的にどのモデルを使ったか、アップスケール（Topaz など）をしたかは不明。
- 作者本人が制作工程を説明した一次情報（インタビュー、制作過程の投稿）は見つからなかった。80.lv、CG Channel、BlenderNation では該当する人物の記事がない（このアカウント名での検索に何も出てこなかった）。

---

## Q4. この作者のリールの典型的なショット構成、尺、縦横比、テンポ、カメラ、音はどうなっているか

### 要点
映像そのものは確認できていない。キャプションとタイトルからは、作品をまたいで繰り返される型がはっきり読み取れる。「山のように巨大な東洋の神獣」と「赤（または白）の衣をまとった小さなひとりの女性」を並べたスケール対比、雲海や雪山に浮かぶ古い宮殿・天門・石段という舞台、そして漢英併記の詩句キャプションの最後に視聴者への問いを置く構成である。尺は 15 秒前後が 1 例確認できた。

### 出典付きの事実
- genFEED に載っている Luwu の動画は 0:15。説明は「an ancient nine-tailed mythical beast emerges among towering celestial palaces. A lone woman stands upon a narrow bridge as the colossal guardian lowers its gaze … the scale of legendary creatures」 — [genFEED 動画](https://genfeed.co/video/9c79eb93-8b66-45af-9fd1-83bc26bbce66)
- 「一袭红衣立于白崖之上，静候风神低首」（飛廉、2026-12-04）、「一袭白衣，于万千翎羽间回眸」（鳳凰、2026-12-04）と、人物の衣装の色を作品ごとに指定している — [Instagram プロフィールの最近の投稿一覧](https://www.instagram.com/bywind_art/); [Instagram post Dgiz807gUzH](https://www.instagram.com/p/Dgiz807gUzH/)
- 墨麒麟の投稿: 「玄黑巨躯如山岳横移…一袭绛红，独立白石天台。她仰望着那道遮天蔽日的身影」 — [Facebook video（タイトル抜粋）](https://www.facebook.com/bywindart/videos/%E5%A2%A8%E9%BA%9F%E8%B8%8F%E4%BA%91%E9%98%99%E4%B8%87%E9%87%8C%E5%B1%B1%E6%B2%B3%E7%9A%86%E4%BD%9C%E5%B0%98-mo-qilin-the-ancient-beast-beyond-the-clouds-%E5%8D%83%E9%87%8D%E5%AE%AB%E9%98%99%E6%82%AC%E4%BA%8E%E4%BA%91%E6%B5%B7%E4%B9%8B%E4%B8%8A-%E4%B8%87%E4%B8%88%E7%BB%9D%E5%A3%81%E4%B9%8B%E9%97%B4%E5%8F%A4%E8%80%81%E7%9A%84%E6%A5%BC%E9%98%81/1648139433715692/)
- 角端の別バージョン（2026-10-20）: 「雪封千阶，云锁天门。角端踏破寒雾，自古老雪阙间俯首而来」 — [Instagram reel Deuz1fOhecF](https://www.instagram.com/reel/Deuz1fOhecF/)
- キャプションの決まった型: 「」で囲んだ五言・七言の詩句 → 英訳タイトル → 中国語の散文 → 英訳 → 「→」で視聴者への問いかけ → 中国語と英語のハッシュタグ（DeaCPNhsXfm、Deuz1fOhecF、Dd3TYGOBr-t で共通） — [Instagram reel](https://www.instagram.com/reel/DeaCPNhsXfm/); [Instagram reel Dd3TYGOBr-t](https://www.instagram.com/p/Dd3TYGOBr-t/)
- 再生数の分布: DeaCPNhsXfm は 1,390 万再生、飛廉（09-28）は 371 万再生、巴蛇（09-29）は 158 万再生。一方で 12 月初めの新作は数千〜37 万再生。ヒットが一部に集中している — [Instagram reel](https://www.instagram.com/reel/DeaCPNhsXfm/); [Dd1NsCDhq4R](https://www.instagram.com/p/Dd1NsCDhq4R/); [Dd3TYGOBr-t](https://www.instagram.com/p/Dd3TYGOBr-t/); [プロフィール](https://www.instagram.com/bywind_art/)
- 1 日に複数本投稿している（2026-12-04 だけで 7 本以上） — [Instagram プロフィール](https://www.instagram.com/bywind_art/)

### 推論（すべて未確認・計画立案用）
- 縦横比はほぼ 9:16（Instagram Reels の標準）と思われる。尺は 10〜20 秒、2〜4 カット程度。大まかな流れ: 引きの超ロングで雪山と雲海、霊獣のシルエット → 霊獣が現れて頭を下げるか一歩踏み出す（ゆっくりしたドリーインかクレーンアップ） → 人物越しのローアングルで見上げるスケールショット → 霊獣と人物の視線が合う。
- 音はおそらく、オーケストラか和楽器（古箏・笛）系の壮大な BGM、低音の足音・咆哮・風の SE、ナレーションなし（キャプションで物語を語る）。**これも映像を確認していない推測である。**
- 1,390 万再生のヒットは、「神話の固有名詞（角端）」「雪と天門という舞台」「スケール対比の構図」「視聴者に問いかけてコメントを誘う」の組み合わせが効いたと考えられる。

### 未解明
- DeaCPNhsXfm の実際の尺、カット数、カメラワーク、音楽（オリジナルかライブラリか、Instagram のトレンド音源か）。
- 字幕やテキストオーバーレイの有無。

---

## Q5. ソロクリエイターが再現できる部分、できない部分。必要なソフト・ハード・費用

### 要点
By Wind のやり方（AI 動画生成）なら、ソロで、GPU なしでも、月 19〜45 ドル程度から真似できる。ただしその場合、成果物は「Blender で作ったゲーム品質の 3DCG」ではなく「AI 動画」になる。もし目的が「Blender で同じルックを出す」ことなら、この作者から学べるのは構図・題材・尺・キャプションの型だけで、Blender の技術は何も得られない。巨大クリーチャー（毛並みやたてがみ、雪と雲のボリューム、歩行アニメーション）を Blender で AAA 品質まで作り込むのはソロではかなり重い。

### 出典付きの事実
- Higgsfield の料金（2026-12-05 時点のページ要約）: Starter 19 ドル/月で 270 クレジット、Plus 30 ドル/月で 1,200 クレジット（割引表示、通常 59 ドル）、Ultra 45 ドル/月で 3,000 クレジット（割引表示、通常 129 ドル）。クレジットは翌月に繰り越せない。無料プランもある — [Higgsfield pricing](https://higgsfield.ai/pricing)
- PixVerse については、作者がアフィリエイトコード「bywinda85」（25% OFF）を配っている — [Instagram プロフィール](https://www.instagram.com/bywind_art/)
- Higgsfield には Video to Video AI と「3D Render」アプリがある。Blender のラフなレンダーを入力にして AI で質感を上げる、というハイブリッドの入口になりうる — [Higgsfield Cinema Studio ページ](https://higgsfield.ai/cinematic-video-generator)
- Cinema Studio 4.0 では、カメラ・レンズ・絞り・カメラムーブをプリセットで指定でき、プロンプトの中で秒単位にショットを割ることもできる — [Higgsfield Cinema Studio 4.0 guide](https://higgsfield.ai/blog/cinema-studio-4-0-complete-guide)
- 中国語圏の Bilibili には「【blender+AI建模】国风场景教程——全流程」のような、Blender と AI モデリングを組み合わせて中国風の背景を作るチュートリアルがある（別作者、公開日未確認）。Blender で同ジャンルを作る場合の参考になる — [Bilibili](https://www.bilibili.com/video/BV1YPsWzNEmx/)

### 推論
- **再現しやすい部分（AI ルート）:** 題材（山海経の神獣）、構図（巨大な霊獣と小さな人物、雲海・雪山・天門の舞台）、15 秒前後の縦型短尺、漢英併記の詩的キャプションと問いかけ、ハッシュタグ設計、1 日複数本の投稿頻度。いずれもブラウザ上の AI ツールとサブスク代でできる。
- **難しい部分（AI ルート）:** バズ作品の再現性（10 本のうち 1 本が当たる構造）、カット間でキャラクターと霊獣のデザインを一致させること（Soul ID などで部分的に補える）、生成物の細かい制御、AI 生成物としての明示と著作権・規約の扱い。
- **Blender ルートで同じ絵を狙う場合に難しい部分:** 山のような霊獣のモデリング、リギング、ヘア（たてがみ）、歩行アニメーション。雪や雲や霧のボリューメトリクスと、その大規模シーンのレンダー時間（Cycles）。巨大な宮殿群の環境アセット。どれもソロでは数週間〜数か月かかる規模で、ハイエンド GPU（VRAM 16GB 以上が望ましい）も必要になる。
- **現実的な折衷案（推論）:** Blender ではレイアウト・構図・カメラワークのブロッキング（ラフなモデルと Eevee）だけ作り、Higgsfield や Kling などの video-to-video / image-to-video で質感を上げる。こうすると、カメラ制御は Blender、見た目の質感は AI、と役割を分けられる。ただし By Wind 本人がこの方法を使っているという証拠はない。

### 未解明
- By Wind の 1 本あたりの制作時間、生成回数、クレジット消費量（公開情報なし）。
- 「Blender だけで AAA ゲーム風に見せる」技術（ライティング、ポスト処理、カラーグレーディングなど）は、この作者からは何も得られない。並行する別のリサーチで扱う必要がある。
