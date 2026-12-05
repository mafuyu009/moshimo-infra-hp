# Characters & Kirin: solo-creator pipelines in Blender for a realistic human and a Japanese Kirin (麒麟), AAA-cinematic quality (as of 5 Dec 2026)

Research notes. Scope: creating, rigging and animating (a) one realistic human and (b) a Kirin for a short cinematic in which they face each other; tools, add-ons, asset sources, costs, licenses, Kirin design conventions, IP risks, and time/cost estimates. Searches were run in English and Japanese. Some hosts (cgchannel.com, strayspark.studio) could not be fetched directly, so claims from them rely on search snippets and are marked as such. Prices are list prices as found; many came from third-party aggregators and are flagged.

Version context: Blender 5.3 was released around 10-11 Nov 2026 (native Gaussian splats, Vulkan default, DLSS 4.5 denoiser, Geometry Nodes volume grids as "first building blocks" toward FLIP fluids, Layered Compositor) — [CG Channel (snippet)](https://www.cgchannel.com/?p=180007); [Digital Production](https://digitalproduction.com/2026/11/11/blender-5-3-splat-happens-and-everything-else-gets-better/); [Phoronix](https://phoronix.com/news/Blender-5.3-Released). Unreal Engine/MetaHuman current docs reference UE 5.6-5.8.

---

## Q1. Human character: which creation path (MetaHuman, Character Creator 5/iClone, Human Generator Ultimate, MPFB2, Daz3D, purchased scans, AI image-to-3D) gives AAA-cinematic realism in Blender, and at what cost/license?

### Takeaway
For photoreal close-ups with a production face rig, MetaHuman (free under $1M revenue, explicitly usable "with any engine or creative software") and Reallusion Character Creator 5 (paid, with a free official Blender Auto Setup) are the two strongest options; MetaHuman's Blender route depends on Poly Hammer's community add-on (Character DNA, base edition free since July 2026, beta), while CC5→Blender is a vendor-supported pipeline. Human Generator Ultimate ($68 personal / $128 commercial) is the best Blender-native option; MPFB2 is free/CC0 but less photoreal; Daz is cheap but carries AI-use and game-distribution restrictions; AI image-to-3D is not yet viable for a hero human close-up.

### Cited Findings

**MetaHuman (Epic Games)**
- Official license page: "MetaHuman is included as part of your standard Unreal Engine license, meaning it's free to use for anyone making under $1 million USD in revenue and Unreal Engine standard terms apply above that threshold. MetaHumans can be used with any engine or creative software." — [metahuman.com/license](https://www.metahuman.com/license)
- Epic's AI-reference page says the cross-engine permission "is the most often misreported fact about MetaHuman"; MetaHumans "can only be created in Unreal Engine" but can be used elsewhere; above the revenue threshold, runtime products become royalty-based and "other commercial users buy Unreal Subscription seats" — [metahuman.com/ai-info](https://www.metahuman.com/ai-info)
- UE seat license above $1M revenue (past 12 months) for non-runtime commercial use: $1,850/seat/year — [Unreal Engine licensing](https://www.unrealengine.com/license)
- MetaHuman requires UE 5.6 or later (MetaHuman Creator Core Data + plugin) and an internet connection because "in-editor authoring relies on cloud services for autorigging and texture synthesis"; the old browser-based MetaHuman Creator "no longer accepts new users"; MetaHumans are "delivered fully rigged, with hair and clothing"; Epic ships MetaHuman plugins for Maya, Houdini and Marvelous Designer, and an open-source OpenRigLogic repo (MIT) — [metahuman.com/ai-info](https://www.metahuman.com/ai-info)
- The June 2025 license change (UE 5.6) allowed selling MetaHumans and using them in other engines such as Unity/Godot — [CG Channel headline, Jun 2025 (snippet only)](https://www.cgchannel.com/2025/06/you-can-now-sell-metahumans-or-use-them-in-unity-or-godot/); [Creative Bloq](https://www.creativebloq.com/3d/metahuman-just-broke-free-from-unreal-engine-5-why-everyone-can-now-create-lifelike-characters)
- Conflicting claim: a Strayspark blog (Apr 2026) asserts claims that MetaHuman assets are opened for shipped products in other engines are "wrong" — [Strayspark (snippet; host not fetchable)](https://www.strayspark.studio/blog/metahuman-2026-web-app-shutdown-migration-guide); contradicted by Epic's own pages above ([license](https://www.metahuman.com/license), [ai-info](https://www.metahuman.com/ai-info)). Treat Epic's primary pages as authoritative.
- AI-training restriction removed: On 29 Oct 2026 Epic deleted from EULA §6e "the restriction on using MetaHuman digital characters and animation curves, or rendered output made to replicate MetaHuman functionality, to build or enhance a database or to train or test AI..."; existing users must opt in on the EULA acceptance page; Fab assets unaffected (sellers can still apply "NoAI") — [Unreal Engine news, 29 Oct 2026](https://www.unrealengine.com/ue-devs-can-now-choose-to-train-ai-models-on-their-projects)
- Blender route: Poly Hammer's add-on (formerly "Meta-Human DNA", renamed "Character DNA" in Mar 2026, v0.6.2 added an RBF editor; compatible with DNA from UE 5.6/5.7 and Blender 4.5/5.0) — [Digital Production, Apr 2026](https://digitalproduction.com/2026/04/02/metahuman-dna-add-on-for-rbf-editor/); [CG Channel, Mar 2026 (snippet)](https://www.cgchannel.com/2026/03/metahuman-dna-add-on-for-blender-gets-new-rbf-editor/)
- Character DNA base edition made free in July 2026; public code GPLv3; release 0.10.3 adds Blender 5.2 support; installs via a Poly Hammer Portal account/extension server; Pro edition individual perpetual $79, team from $259; still described as beta; "due to the terms of the Unreal Engine EULA, you have to compile the add-on yourself" (automated build tool provided) — [CG Channel, 17 Jul 2026 (snippet)](https://www.cgchannel.com/2026/07/the-character-dna-metahuman-add-on-for-blender-is-now-free/); [Digital Production, 22 Jul 2026 (snippet)](https://digitalproduction.com/2026/07/22/character-dna-goes-free/)
- No official Epic "MetaHuman for Blender" plugin found; in the UE 5.6 release thread users note "Export to Other DCCs" was officially only Maya and Houdini — [Unreal forum, MetaHuman 5.6 release](https://forums.unrealengine.com/t/metahuman-5-6-release/2539165)
- Selling/Fab: Fab sells MetaHuman characters and compatible clothing and grooms — [metahuman.com/ai-info](https://www.metahuman.com/ai-info)

**Reallusion Character Creator 5 (CC5) + iClone**
- CC5 released Aug 2025 — [CG Channel (snippet)](https://www.cgchannel.com/2025/08/reallusion-releases-character-creator-5/)
- Official page (Dec 2026): "HOLIDAY SALE EXCLUSIVE Ends Dec 31, 2026 — CC5 Perpetual Now $179.4"; CC5 Deluxe "Now $323.5"; CC5 "valued at $299"; CC5 includes Auto Setup for Blender, Unreal, Unity, 3ds Max, Maya, Marmoset; ActorMIXER is new in CC5 — [reallusion.com/character-creator](https://www.reallusion.com/character-creator/)
- Standard perpetual list $299, Deluxe $479 (one source says $499 at launch); CC 365 subscription figures vary across aggregators — [The Geeks Club (aggregator)](https://www.thegeeksclub.com/platforms/reallusion-character-creator/); [Reallusion store](https://www.reallusion.com/plan-and-pricing/individual/perpetual/character-creator-5-3101)
- Auto Setup for Blender is a free download; requires Character Creator 5.13+ or 4.73+ — [Reallusion Auto Setup for Blender](https://www.reallusion.com/auto-setup/blender/download.html); Reallusion has a tutorial "Blender Auto Setup for CC5 HD Character" — [Reallusion Courses](https://courses.reallusion.com/skill-paths/advanced-character-workflow-with-character-creator-and-blender-4)
- CC runs on 64-bit Windows 10/11; free 30-day trial has export restrictions and no commercial use — [Meshy blog roundup (secondary)](https://www.meshy.ai/blog/3d-character-creator); [The Geeks Club](https://www.thegeeksclub.com/platforms/reallusion-character-creator/)
- Reallusion content license: Standard license allows exporting 3D characters/objects to any other software and rendering "to any general purpose image or video"; Extended license is needed for games/XR "mass distribution" (with free registration); embedding in apps/services is Enterprise — [Reallusion Content License Policy](https://reallusion.com/license/content.html); staff note "The new 'standard' is the old 'export'" (2022 change) — [Reallusion forum](https://forum.reallusion.com/PrintTopic520859.aspx)
- iClone Personal (free, June 2026) replaced the 30-day trial; 3D project exports to external software limited to 30 times on the free tier; "Renders created with RTX or the real-time renderer are licensed for personal and social use only and require an upgrade to a subscription plan or a perpetual license for commercial use"; AI Studio commercial rights depend on AI Cloud plan (Basic/Pro commercial; Starter/Free personal/social only) — [Digital Production, 25 Jun 2026](https://digitalproduction.com/2026/06/25/iclone-personal-is-free-now/)

**Human Generator Ultimate (Blender add-on)**
- $128 commercial (royalty-free) tier; $68 personal/portfolio/educational tier; updates free for owners — [Blender Market FAQ](https://blendermarket.com/products/humgen3d/faq); [Superhive ratings page](https://superhivemarket.com/products/humgen3d/ratings?page=11); [Blender Bazaar](https://bazaar.blendernation.com/listing/human-generator-ultimate/)
- Listing data conflicts (one Superhive page lists "GPL" and Blender 3.6-5.0 compatibility; Blender Market says 3.4-4.2 and royalty-free) — same sources above; listing dates unknown. Current price for Dec 2026 not confirmed.

**MPFB2 (MakeHuman for Blender)**
- Code GPL-3.0; bundled assets CC0 (no payment, notice or attribution required); some asset packs may be CC-BY — [MakeHuman license page](https://static.makehumancommunity.org/about/license.html)
- Blender Extensions listing: what you make is yours, including commercial work; targets Blender 4.2+ — [Blender Extensions: MPFB](https://extensions.blender.org/add-ons/mpfb/)
- Reviewed as a parametric tool (single base mesh), better suited to stylized/flexible characters than photoreal output; reviewer suggests Human Generator for realistic paid characters — [3dxdev MPFB review (secondary)](https://3dxdev.com/assets/mpfb-makehuman-plugin-for-blender/)

**Daz3D**
- Daz EULA reportedly "expressly excludes the use, incorporation, or input of any Content, in whole or in part, in connection with any AI engine, program, or system" (forum quote; not verified against full EULA text) — [Daz forum](https://www.daz3d.com/forums/discussion/comment/9526751/); [Daz EULA](https://www.daz3d.com/eula)
- 2D renders can be used commercially; games require per-product Interactive Licenses — [Daz Interactive License info](https://www.daz3d.com/interactive-license-info)
- Some Daz content is restricted to editorial/non-commercial use — [Daz EULA update thread](https://hpclscruffy.daz3d.com/forums/discussion/comment/7589366/)

**Purchased scanned characters (Fab, Renderpeople, TurboSquid, etc.)**
- Fab Standard license has Personal tier (buyer has not generated more than $100,000 gross revenue in the last 12 months) and Professional tier (above that); NoAI tag means the asset "must not be used for generative AI data collection" and is only available under Standard (not CC-BY) — [Fab docs: Licenses and Pricing](https://dev.epicgames.com/documentation/en-us/fab/licenses-and-pricing-in-fab)
- Scope ambiguity: Fab EULA says "training inputs" while Fab ToS says "inputs" for NoAI — [Unreal forum](https://forums.unrealengine.com/t/noai-content-inputs-or-training-inputs/2838630)
- Renderpeople terms cover rendering stills/animations for commercial or private use (video production, advertising, TV, film) and real-time use in games/XR; each model "corresponds to a real human being captured by our 3D Scanner"; rigged scanned people are offered — [Renderpeople](https://renderpeople.com); [Digital Production on rigged Renderpeople](https://digitalproduction.com/2021/11/24/rigged-am-rhein/)
- Some scan vendors restrict game use (e.g., Evermotion Humano license: "3d People cannot be used in games or integrated into software" without a custom license) — [Humano License PDF](https://evermotion.org/files/licence/Humano_License.pdf)

**AI image-to-3D (Meshy, Tripo, Hunyuan3D, Rodin/Hyper3D)**
- Meshy: free plan output CC BY 4.0 (commercial allowed with credit to Meshy); paid plans (Pro, Premium, Ultra, Studio, Enterprise) private ownership with full commercial use, provided you don't publish to the Meshy Community and inputs (incl. reference images) don't infringe; models made on a paid plan keep rights after downgrading — [Meshy help](https://help.meshy.ai/en/articles/9992001-can-i-use-my-generated-assets-for-commercial-projects); [Meshy pricing docs](https://docs.meshy.ai/webapp/pricing); [Meshy ownership](https://help.meshy.ai/en/articles/10137554-what-is-the-ownership-of-the-generated-models); Meshy ToS dated 7 Mar 2026 — [Meshy Terms](https://www.meshy.ai/cs/terms-of-use)
- Meshy auto-rigger offers humanoid, quadruped and "smart-rig" skeletons; quadrupeds have fewer animation options than humanoids — [Meshy rigging docs](https://docs.meshy.ai/webapp/guides/3d-model/rigging)
- Tripo: conflicting statements; help center says commercial use "Yes, if you are on a paid plan" and Tripo retains rights to Free-user outputs (ToS §5.2.1); a Tripo blog says free = CC BY 4.0 — [Tripo help](https://www.tripo3d.ai/help/privacy-policy/how-to-use-tripo-models-commercially); [Tripo blog](https://www.tripo3d.ai/blog/commercial-use-ai-3d-models). Pro ~ $19.90-20 (third-party) — same sources.
- Hunyuan3D open weights (2.0/2.1): Tencent community license excludes the EU, UK and South Korea; separate license needed above 1M MAU — [Hunyuan3D-2 LICENSE](https://huggingface.co/tencent/Hunyuan3D-2/blob/main/LICENSE); [Hunyuan3D-2.1 LICENSE mirror](https://gitserver.onethingai.com/ai-models/Hunyuan3D-2.1/raw/branch/main/LICENSE); open weights have no built-in rigging, hosted API offers auto-rigging — [Agentpedia comparison (secondary)](https://agentpedia.codes/blog/best-ai-3d-model-generators-meshy-tripo-hunyuan3d-2026). License text for Hunyuan3D 3.0 not found.
- Rodin (Hyper3D): official pricing page lists "Commercial license included" explicitly under Business/Enterprise; third-party sites disagree on whether Free/Creator include commercial rights; aggregator prices Education $12, Creator $24, Business $120/month; current flagship Gen-2.5 — [Hyper3D pricing](https://hyper3d.ai/pricing); [CostBench](https://www.costbench.com/software/ai-3d-generation/rodin-hyper3d/); [Picasso IA blog](https://blog.picassoia.com/rodin-gen-2-5-hyper3d-image-to-3d-pricing-and-quality)
- Meshy has published a "Meshy to MetaHuman in Blender (2026)" workflow (vendor tutorial), i.e., using AI mesh as a likeness input to Mesh to MetaHuman — [Meshy tutorial](https://www.meshy.ai/tutorials/meshy-to-metahuman-blender-workflow)

### Inferences
- Realism ranking for a hero close-up (subjective synthesis of the above): MetaHuman ≈ CC5 HD > Human Generator Ultimate > purchased high-end scans (body good, face rig varies) > Daz (asset-dependent) > MPFB2 > AI image-to-3D. MetaHuman and CC5 deliver production facial rigs; AI meshes do not (only body auto-rigs).
- For a solo Blender-centric creator, CC5 + Auto Setup is the lowest-friction "AAA-like" path; MetaHuman is the highest-fidelity free path but forces Unreal (5.6+) for authoring and a beta community add-on for Blender, so budget extra setup/debug time. A hybrid is viable: author/animate the face in UE with MetaHuman Animator, and render in Blender via Character DNA — or render the human in UE and composite.
- AI image-to-3D is best used for (i) costume props or (ii) a likeness input to Mesh to MetaHuman, not as the final hero human.

### Gaps
- Could not read the expanded MetaHuman FAQ answers (accordion not scraped), so exact wording on royalties/seats for out-of-UE rendering came from the license/ai-info summary pages.
- Whether MetaHuman grooms (strand hair) transfer cleanly to Blender via Character DNA was not confirmed.
- Current (Dec 2026) Human Generator Ultimate price and exact license text not confirmed; Daz EULA AI clause not verified against the live EULA.
- Typical prices for purchased rigged photoscanned characters (Fab/TurboSquid/ArtStation/Sketchfab) not collected; TurboSquid Standard/Editorial license terms for scanned real people not retrieved.

---

## Q2. Hair, cloth, skin and a costume suitable for a Japanese shrine scene

### Takeaway
Blender's curves-based (Geometry Nodes) hair system, available since 3.5, is the native route for hair and creature fur, but default hair node groups are built for static meshes and need modification for deforming (animated) characters. For cloth, Marvelous Designer (2026.x, rental-only; $39/mo or $280/yr personal) is the standard for kimono/hakama garments and has an official MetaHuman plugin; ready-made CLO/MD kimono and Japanese historical-costume packs exist, while Blender-ready hakama models are scarce.

### Cited Findings
- Blender Studio: Blender 3.5's curves-based hair system "lets you create any kind of hair, fur, or grass" via Geometry Nodes procedural hair node groups — [Blender Studio blog](https://studio.blender.org/blog/procedural-hair-nodes)
- Default Geometry Nodes hair setup fails on animated meshes; one artist "modified most of the hair nodes to work on deforming geometry" — [80.lv fluffy tail simulation](https://80.lv/articles/fluffy-tail-simulation-showcase-with-custom-hair-geometry-nodes)
- Cinematic fur grooming using Blender's new hair system (Gizmo, Gremlins) — [80.lv](https://80.lv/articles/grooming-fur-for-gremlins-gizmo-with-blender-s-hair-system); free hair-cards-from-curves setup — [80.lv](https://80.lv/articles/free-hair-cards-from-curves-setup-for-blender)
- Marvelous Designer: personal $39/month or $280/year; 2026.0 added 3D Pencil and lacing; 2026.1 is rental-only (Windows 11, RHEL/Rocky 9.5+, macOS 14+); indie tier exists, price on request; student $8.25/month — [CG Channel, 24 Aug 2026 (snippet)](https://www.cgchannel.com/2026/08/clo-virtual-fashion-releases-marvelous-designer-2026-1/); [Digital Production, Apr 2026](https://digitalproduction.com/2026/04/15/marvelous-designer-2026-0-adds-3d-pencil-and-lacing/); [MD support](https://support.marvelousdesigner.com/hc/en-us/articles/47358269350041); [CGPress indie pricing](https://cgpress.org/archives/marvelous-designer-introduces-indie-pricing.html)
- Epic provides a MetaHuman plugin for Marvelous Designer — [metahuman.com/ai-info](https://www.metahuman.com/ai-info)
- Ready-made Japanese costume assets: CGTrader "Ethereal Kimono Set" (ZPRJ for CLO/MD + FBX/OBJ + 4K textures, royalty-free) — [CGTrader](https://www.cgtrader.com/3d-models/character/clothing/ethereal-kimono-set); Flippednormals "Asia Kimono set #2" (MD/CLO project, fitted to Genesis 8 Female) — [Flippednormals](https://flippednormals.com/product/genesis-8-female-asia-kimono-set-2-clo3d-md-project-obj-glb-fbx-11218); CLIP STUDIO ASSETS "3D服飾図鑑" packs built from paper patterns with cloth simulation, including an Edo-period samurai hakama (men) and a Taisho hakama female student (women) — [Clip Studio men's pack](https://assets.clip-studio.com/en-us/detail?id=2144603); [women's pack](https://assets.clip-studio.com/en-us/detail?id=2144604)
- 3D World tutorial on building a realistic kimono notes real kimono usually cover ankles and knees (the article's subject is a fantasy version) — [3D World via Magzter](https://magzter.com/ja/stories/Art/3D-World-UK/MAKE-A-REALISTIC-KIMONO)
- BOOTH miko (巫女) outfits are mostly VRoid/VRChat-oriented; licenses vary per creator (e.g., commercial use allowed with prior notice but no redistribution; others sell a separate commercial license at ¥5,760) — [BOOTH 巫女風コスチューム](https://booth.pm/ja/items/1299964); [BOOTH commercial license example](https://booth.pm/en/items/7747948)
- Character Creator HD characters ship with skin/SSS material setups carried into Blender by Auto Setup (tutorial) — [Reallusion Courses](https://courses.reallusion.com/skill-paths/advanced-character-workflow-with-character-creator-and-blender-4)

### Inferences
- Costume choice: a hakama-wearing traveler or shrine-attendant figure fits the shrine scene; avoid an exact miko (shrine maiden) uniform if the shrine depicted is real and the piece could be read as an endorsement. A layered kimono + hakama is best built in Marvelous Designer (or bought as an MD/CLO project) and then baked/simulated in Blender; Blender's own cloth sim is adequate for secondary motion (sleeves, hakama hem) but slower to iterate on pattern accuracy.
- Hair: for cinematic Cycles/EEVEE renders, strand hair (curves) is preferable to cards; for the human, MetaHuman/CC5 grooms or Human Generator hair can serve as a base.
- Skin: all four leading human paths (MetaHuman, CC5 HD, Human Generator, scans) ship scan-based albedo/normal/roughness maps; in Blender the Principled BSDF's subsurface (random-walk) is the standard SSS route (not separately verified this session).

### Gaps
- No primary source fetched for Blender 5.x Principled BSDF SSS settings or hair BSDF changes.
- No verified free hakama pattern or Blender-native hakama/miko asset with a clear commercial license found.

---

## Q3. Animation: mocap options, libraries, retargeting and facial capture for a solo creator (2026)

### Takeaway
Single-camera video mocap is now cheap (DeepMotion ~$9/mo, Rokoko Vision ~$10/mo, QuickMagic ~$12-15/mo, Move One ~$18/mo+) with FBX/BVH export to Blender, but free tiers are often non-commercial. Retarget in Blender with the free Rokoko add-on or Expy Kit/its Blender-5 fork "Retarget", or Auto-Rig Pro's Remap. For the face, MetaHuman Animator (UE 5.6+) now works from mono video/webcam or iPhone, while Blender-native ARKit capture uses Faceit (~$60-78).

### Cited Findings
- Video mocap pricing (third-party comparisons, mid/late 2026): DeepMotion Starter $9/mo (credit-based; free tier personal/non-commercial); Rokoko Vision Basic ~$10/mo billed annually (free tier: 30 s video-to-motion/month, FBX/BVH export); QuickMagic Basic $14.90/mo ($11.90 annual) for 200 V Coins, Pro $49.90/mo, free clips capped at 30 s, exports FBX/BVH incl. Blender; Move One ~$18-$490/mo; Move Pro (multi-cam) enterprise, 30-day trial $995 — [mimem.ai guide](https://www.mimem.ai/guides/best-mocap-software); [Uthana](https://uthana.com/resources/best-ai-motion-capture-tools); [3dxdev comparison](https://3dxdev.com/ai-motion-capture-from-video-in-2026-every-tool-compared/); [AI Central Resources](https://www.aicentralresources.com/compare/deepmotion-vs-move-ai). Figures conflict between sources; verify on vendor sites.
- BlendCap: offline video mocap add-on (body, hands, face) for Blender 4.2+, $60 individual (studio $250/$450), NVIDIA GPU recommended — [3dxdev BlendCap review (secondary)](https://3dxdev.com/assets/blendcap-review-offline-full-body-hand-facial-mocap-from-any-video/)
- Autodesk Flow Studio (formerly Wonder Studio): tiers Free, Lite, Standard, Pro, Enterprise; credits e.g., 20 credits/s live action, 10 credits/s AI MoCap; Free tier appears limited to 720p exports, 1 GB storage; Blender listed as export target via USD, but "Export Blender Scenes" appears tied to Enterprise on one regional compare page (conflict) — [Autodesk Flow Studio compare (CA)](https://www.autodesk.com/ca-en/products/flow-studio/compare); [Flow Studio overview](https://www.autodesk.com/ca-en/products/flow-studio/overview)
- Mixamo: characters and animations royalty-free for personal, commercial and non-profit projects; content cannot be sold/redistributed as raw asset files; community/Adobe answers say ML-model training is the excluded research use — [Adobe Mixamo FAQ](https://helpx.adobe.com/en/creative-cloud/faq/mixamo-faq.html); [Adobe community FAQ thread](https://community.adobe.com/t5/mixamo-discussions/mixamo-faq-licensing-royalties-ownership-eula-and-tos/td-p/13234775)
- ActorCore (Reallusion mocap/3D people store) items sold with a Standard license (Export Enabled) per item — [Reallusion KB](https://kb.reallusion.com/Purchase/53026/What-is-the-difference-between-the-Content-Store-Marketplace-and-ActorCore); Reallusion content Standard license allows rendering to video and export to other software — [Reallusion Content License](https://reallusion.com/license/content.html)
- Retargeting: Rokoko Blender add-on is free (requires free Rokoko account) and retargets to Rigify/Mixamo/FK rigs — [BlenderNation Rokoko guide (2021)](https://www.blendernation.com/2021/12/23/retargeting-using-rokoko-complete-guide/); Expy Kit is free and bridges Rigify, Mixamo, game engines, Daz — [BlenderNation Expy Kit](https://www.blendernation.com/2022/06/04/blender-expy-kit-addon-easy-mixamo-to-rigify-retargeting/); "Retarget" on Blender Extensions is a fork of Expy Kit + AnimAide, Blender 5+ only, presets for Mixamo, Unreal, VRoid — [Blender Extensions: Retarget](https://extensions.blender.org/add-ons/retarget/)
- Auto-Rig Pro: Lite $25 / Full $50 (Full includes Smart, Remap retargeting, FBX export); multi-seat tiers — [Superhive ARP FAQ](https://superhivemarket.com/products/auto-rig-pro/faq); [Blender Market ARP](https://blendermarket.com/products/auto-rig-pro)
- MetaHuman Animator from mono video: needs UE 5.6+ (a newer doc lists 5.8) with MetaHuman Animator plugin, Live Link Hub and Capture Manager; set Performance Input Type to "Monocular Footage"; export animation or level sequence; Windows-only for body / face+body capture; webcams via Windows 11 virtual camera; iPhone Live Link Face in non-TrueDepth mode for mono; ARKit-mode recordings can't be used for MetaHuman Animator — [Epic docs: mono video](https://dev.epicgames.com/documentation/metahuman/metahuman-animation-from-mono-video-capture-in-unreal-engine); depth-data route — [Epic docs: depth data](https://dev.epicgames.com/documentation/metahuman/animation-from-depth-data); known 5.7 crash on monocular calibration — [MetaHuman 5.7 known issues](https://dev.epicgames.com/documentation/metahuman/known-issues-5-7)
- Faceit: Blender add-on generating ARKit-style (52) shape keys and performance capture; listed ~$60 (Blender Market) and $78 (Gumroad); higher "Unlimited Expressions" tier — [Blender Market Faceit](https://blendermarket.com/products/faceit); [Gumroad Faceit](https://fbra.gumroad.com/l/Faceit); [Faceit docs](https://faceit-doc.readthedocs.io/)

### Inferences
- Recommended solo stack for a short two-character face-off: (1) body: record 2-4 takes per shot with a single camera into Rokoko Vision/QuickMagic/Move One (paid tier for commercial use), (2) clean up in Blender with NLA/Graph Editor, (3) retarget with Rokoko add-on or ARP Remap, (4) face: MetaHuman Animator if the human is a MetaHuman; otherwise iPhone ARKit → Faceit (or CC5's own facial tools if using Reallusion). The scene is mostly "standing, staring, slow approach, bow" — low-locomotion acting that video mocap handles well; hand/finger detail will need keyframe polish.
- Wonder/Flow Studio is overkill unless the creator wants to film themselves on location and replace with CG.

### Gaps
- Plask and Radical: no current (2026) pricing or availability data found.
- Rokoko hardware (Smartsuit/Smartgloves/Headrig) 2026 prices not retrieved.
- CC5/iClone facial capture (AccuFACE, iPhone Live Face) current pricing not retrieved.

---

## Q4. Kirin creature build: modeling approaches, quadruped rigging, animation sources, fur/mane, scales, horn and flame/cloud aura in Blender

### Takeaway
The most efficient solo path is a hybrid: start from a horse/deer base (purchased rigged model or AI image-to-3D base mesh), sculpt the dragon-like head, horn, scales and flame tufts in Blender/ZBrush, retopologize, then rig with Rigify's built-in Horse meta-rig or Auto-Rig Pro (horse supported manually) and drive it with purchased horse animation packs plus keyframing. Fur/mane use curves hair (with deformation-aware node modifications); the aura/cloud trail can be built with Geometry Nodes (5.3 adds volume grids) or particles/volumes.

### Cited Findings
- Rigify ships predefined meta-rigs: Basic Human, Basic Quadruped, Human, Cat, Wolf, Horse, Shark (Add menu) — [Blender Manual 5.0: Rigify Basic Usage](https://docs.blender.org/manual/en/5.0/addons/rigging/rigify/basics.html)
- Auto-Rig Pro: non-humanoids "can also be rigged without the Smart feature, manually (horse, dog...)"; user reviews praise its horse rig — [Blender Market ARP](https://blendermarket.com/products/auto-rig-pro)
- Animal Rigger Pro: $29 quadruped add-on (standing quadrupeds incl. horse-style unguligrade legs), requires Blender 5.1+ — [Superhive Animal Rigger Pro](https://superhivemarket.com/products/animal-rigger-pro)
- Auto-Rig Pro Horse Animations Pack: 15 animations, $18, listed as GPL — [Superhive ARP Horse Animations Pack](https://superhivemarket.com/products/arp--horse-animations-pack)
- Rigged horse assets: Superhive horse listings with ~33 motions (walk, run, idle, jump, lying, eat, etc.), $39.99, royalty-free (exact listing not individually verified; e.g., [Superhive Pack_10 Horse](https://superhivemarket.com/products/pack_10-horse)); TurboSquid animated horse with Standard/Upgrade/Enhanced license options — [TurboSquid horse](https://www.turbosquid.com/3d-models/horse-e2-2485115); CGTrader animated horse pack "Royalty Free License (no AI)", walk and run only — [CGTrader horses pack](https://www.cgtrader.com/3d-model-packs/horses-animated-collection)
- AI base meshes: Meshy auto-rig supports quadrupeds (fewer animations than humanoids) — [Meshy rigging docs](https://docs.meshy.ai/webapp/guides/3d-model/rigging); Tripo Studio rigs biped and quadruped; a "Tripo Rigging 2.5" model auto-rigs quadruped, hexapod, avian, serpentine, etc. (vendor/third-party claims) — [Tripo blog](https://www.tripo3d.ai/blog/rig-quadruped-or-non-humanoid-3d-characters-for-games); [Scenario listing](https://www.scenario.com/models/tripo-rigging-v25)
- Creature sculpt/groom references: orc creature with ZBrush sculpt, Substance texturing and Geometry-Nodes hair — [80.lv monster breakdown](https://80.lv/articles/detailed-breakdown-sculpting-texturing-a-scary-but-cool-monster); procedural creature fur with curve guides, lift and frizz (dinosaur) — [80.lv Ubirajara](https://80.lv/articles/recreating-ubiraja-jubatus-dinosaur-in-blender-houdini); realistic short dense fur with Blender's new hair system (cat) — [Blender Artists](https://blenderartists.org/t/blender-new-hair-system-in-practice-creating-realistic-fur-for-a-british-shorthair-cat/1653822); deforming-mesh hair caveat — [80.lv](https://80.lv/articles/fluffy-tail-simulation-showcase-with-custom-hair-geometry-nodes)
- Blender 5.3: Geometry Nodes volume grids ("first building blocks" toward FLIP fluids), EEVEE Material Lighting nodes for stylized looks, DLSS 4.5 Ray Reconstruction denoiser — [Digital Production](https://digitalproduction.com/2026/11/11/blender-5-3-splat-happens-and-everything-else-gets-better/); [Phoronix](https://phoronix.com/news/Blender-5.3-Released)
- Professional reference: Monster Hunter designers base monster concepts and movement on real animals, using zoo visits and documentaries — [Vice interview](https://vice.com/en/article/the-developers-of-monster-hunter-explain-what-its-like-to-build-monsters)
- The Fantastic Beasts qilin took "a two-year journey" in design (final design by Sam Rowan, ex-Framestore) — [MuggleNet interview](https://mugglenet.com/?p=1371667) (indicates difficulty of getting a qilin to read as believable)

### Inferences
- Approach comparison (synthesis):
  - Sculpt from scratch (Blender sculpt or ZBrush): best design control and topology, slowest; requires strong anatomy skills (deer/horse).
  - Kitbash purchased horse/deer: fastest route to correct equine anatomy, rig and gait cycles; must check license allows modification and use in rendered video (most "royalty-free" asset licenses do); replace head/horn, add scales/flames.
  - AI image-to-3D base (Meshy/Tripo paid plan): quick silhouette blockout from concept art; output topology/UVs unsuitable for hero close-ups → retopo (e.g., Quad Remesher/manual) + resculpt; auto-rig only as a previs test.
  - Recommended: horse/deer base (purchased or AI) → resculpt → retopo → Rigify Horse or ARP → horse animation pack retargeted + hand-keyed hero moments (rearing, head turn, slow approach, bow).
- Kirin-specific technical elements: scales as a displacement/normal texture or Geometry Nodes instanced scales on the torso; mane and tail tuft as curves hair with clumping; flame tufts at elbows/hocks/shoulders as either sculpted solid "flame-hair" (traditional carving look) or emissive volume/shader effects; aura/cloud trail via Geometry Nodes points→volume (5.3 volume grids) or Mantaflow smoke; 五色の雲 (five-colored clouds) can be a stylized volumetric or curve-based cloud motif.
- Because the Kirin is gentle and "does not tread on living insects or grass" (see Q5), a hovering gait just above the ground or flame/cloud footfalls would be a culturally grounded animation choice rather than heavy stomping.

### Gaps
- No dedicated quadruped mocap library license (e.g., Truebones) was verified; no 80.lv breakdown of a realistic horse or qilin/Kirin in Blender found.
- No primary source fetched for public-domain gait references (e.g., Muybridge horse sequences) or deer locomotion references.
- No sourced timing for building scale systems or flame VFX specifically.

---

## Q5. Kirin design: Japanese depiction vs Chinese qilin, notable shrine carvings/artworks, color conventions, and IP risks

### Takeaway
Classical texts (本草綱目 via 和漢三才図会, 延喜式) define the 麒麟 as a deer (麕) body, ox tail, horse hooves, single horn with a fleshy tip, five-colored back hair and yellow belly; Japanese architectural carvings (e.g., Nikko Toshogu Yomeimon, 1636) typically show a dragon-like face, round eyes, one horn (sometimes branched), curly hair, hooves and five-colored clouds, painted green, blue, gold or red. Main IP risks are not the folklore creature itself but specific modern designs: the Kirin Brewery "聖獣麒麟" label (in use since 1888/1889, with hidden キ・リ・ン in the mane, adopted as the Kirin Group symbol in 2019), Capcom's Monster Hunter "Kirin" (white unicorn-like with glowing aura), and the Warner Bros. Fantastic Beasts qilin.

### Cited Findings

**Classical/textual definition**
- 和漢三才図会 (1712) citing 本草綱目: "麒麟は瑞獣で、くじかの身体に牛の尾、馬の蹄をもっている。身体は五彩で腹の下は黄色である。高さは一丈二尺、蹄は円く、角は一つである。角の端に肉がある" and it does not tread on living insects or grass; 延喜式 (927) 祥瑞: "麟 仁獣なり。麕身にして羊頭。牛尾・一角。端に肉あり" — [雄峯閣 装飾彫刻のみかた: 麒麟](https://www.syo-kazari.net/sosyoku/dobutsu/kirin/kirin1.html)
- Japanese Wikipedia: body like a deer, face like a dragon, ox tail and horse hooves; "背毛は五色に彩られ、毛は黄色く、身体には鱗がある"; anciently one horn or hornless, later two or three horns also depicted; color variants: 聳孤 (blue), 炎駒 (red), 索冥 (white), 角端 (black), 麒麟 (yellow) (citing 東洋画題綜覧) — [ja.wikipedia 麒麟](https://ja.wikipedia.org/wiki/%E9%BA%92%E9%BA%9F)
- Academic: Kita Shinichi's paper on qilin iconography distinguishes "deer-type" and "horse-type" qilin, Han-dynasty deer-type with a single ball-tipped horn and cloven hooves, and later lion influence — [北進一「麒麟・その聖なる獣」(PDF)](https://college.toho.ac.jp/media/20100219-161646-9189.pdf); note: "horse hooves" vs "cloven hooves" varies by period — same source as summarized in search.
- Kirin Holdings summarizes the textual keywords as 麕身・牛尾・一角, 仁獣, 不履生蟲不踐生草, 太平の験, 百獣の長, and notes some carvings/paintings show lion- or horse-like bodies, wings, or two horns — [Kirin Holdings 2019 PDF](https://www.kirinholdings.com/jp/newsroom/release/2019/0516_04.pdf)
- Character: gentle, avoids killing, fears treading on insects/plants; appears under benevolent rule; one of the 四霊 with 鳳凰, 霊亀, 応竜 — [ja.wikipedia 麒麟](https://ja.wikipedia.org/wiki/%E9%BA%92%E9%BA%9F)
- Japanese netsuke depiction (V&A): "dragon's head, a deer's body, horse's hooves and a single horn on their foreheads" — [V&A collections](https://collections.vam.ac.uk/item/O492924); Chinese and Japanese versions "diverged into slightly different creatures" (collector site, secondary) — [Collectors Weekly](https://www.collectorsweekly.com/stories/65050-twisted-dragon-netsuke-signed-at-the-bot); LACMA catalogues related netsuke with dense scale and flame carving — [LACMA](https://collections.lacma.org/object/84892); Met holds an 18th-c. Edo ivory kirin netsuke — [Met](https://www.metmuseum.org/art/collection/search/60373)

**Japanese shrine/temple carvings (dates, features)** — all from [雄峯閣 麒麟の顔](https://www.syo-kazari.net/sosyoku/dobutsu/kirin/kirin13.html) unless noted
- General: face almost constant; main variation is horn (one horn far more common; branched or unbranched) and catfish-like whiskers (present ~50/50); eyes round; combined with 五色の雲; hooves; curly hair; colors vary — also [kirin1](https://www.syo-kazari.net/sosyoku/dobutsu/kirin/kirin1.html)
- 中山寺本堂 (Hyogo, 1603): green, dragon-like face, whiskers, single branched horn, fangs.
- 北野天満宮拝殿 (Kyoto, 1607): blue, chin beard only, single horn, no fangs.
- 西本願寺唐門 (Kyoto, 17th c.): gold, beard (carved) and metal whiskers, single branched horn, straight (not curled) hair.
- 日光東照宮陽明門 (Tochigi, 1636): green, no whiskers, single unbranched horn, round eyes, no fangs — [kirin13](https://www.syo-kazari.net/sosyoku/dobutsu/kirin/kirin13.html); a second Yomeimon photo page says horn barely visible, no whiskers, "牙があり、雲駆ける" (has fangs, running on clouds) — [kirin15](https://www.syo-kazari.net/sosyoku/dobutsu/kirin/kirin15.html) (the two pages differ on fangs, possibly different carvings on the same gate).
- 浅草神社 (Tokyo, 1649): blue, whiskers, two branched horns. 大猷院霊廟仁王門 (Nikko, 1651): green, no whiskers, single unbranched horn, fangs. 高尾山薬王院 (1729): green, short single horn, fangs. 高山祭鳳凰台 (19th c.?): red. 日本橋 bronze (1911): has wings and claws instead of hooves (non-canonical).
- Further locations catalogued (麒麟百態): 秩父神社, 瀧谷寺観音堂, 高岡御車山, 北野天満宮, 日吉東照宮, 三十三間堂, 大阪天満宮, 鵜戸神宮, etc. — [雄峯閣 麒麟百態](https://www.syo-kazari.net/sosyoku/dobutsu/kirin/kirin01.html)
- 鳥獣戯画 乙巻 (late Heian) shows two kirin, one tiger-faced with cloud-tipped horn, one horse-faced with a sword-shaped horn, both with longer necks — [kirin13](https://www.syo-kazari.net/sosyoku/dobutsu/kirin/kirin13.html)
- Nikko Toshogu: Tokugawa Ieyasu revered the kirin; Yomeimon and the 拝殿 have kirin carvings/paintings, the kirin treated as central among sacred beasts — [ja.wikipedia 麒麟](https://ja.wikipedia.org/wiki/%E9%BA%92%E9%BA%9F); Yomeimon kirin: deer-like body, single horn — [tabiiro](https://tabiiro.jp/kankou/article/nikko-toshogu-yomeimon/)
- 太宰府天満宮 has a kirin statue near the chozuya donated by late-Edo Hakata merchants — [たびらい](https://www.tabirai.net/sightseeing/column/0000073.aspx)
- Painting: 「常信/麒麟図」 (copy by 小川栄羽, paper, color; Tokyo National Museum) — [文化遺産オンライン](https://online.bunka.go.jp/heritages/detail/448783)
- 織田信長 used a 麟-shaped kaō (signature) — [ja.wikipedia 麒麟](https://ja.wikipedia.org/wiki/%E9%BA%92%E9%BA%9F)

**IP risks**
- Kirin Brewery: first "キリンビール" label with a kirin 1888; 1889 redesigned to the large kirin still used, reportedly at Thomas Blake Glover's suggestion; designer said to be lacquer artist 六角紫水 but "明確には分かっていません"; hidden katakana 「キ」「リ」「ン」 in the mane confirmed at least on the 1933 label; label design "ほとんど変わっていません" after 130+ years; in 2019 the Kirin Group made "聖獣麒麟" its group symbol (new CI); used across products (Kirin Lager, 一番搾り, 本麒麟, Kirin Lemon etc.) — [Kirin Holdings 2019 PDF](https://www.kirinholdings.com/jp/newsroom/release/2019/0516_04.pdf)
- Monster Hunter (Capcom) "Kirin": described as resembling a white unicorn with a horn and a glowing white aura — [TV Tropes / fan summary (secondary)](https://tvtropes.org/pmwiki/pmwiki.php/Main/KIrin); Kirin is a flagship enough design to be used as an Exoprimal crossover opponent — [Siliconera](https://siliconera.com/?p=1006603)
- Fantastic Beasts: The Secrets of Dumbledore (2022) features a qilin designed over two years — [MuggleNet](https://mugglenet.com/?p=1371667)
- Modern depictions of qilin "have often fused with the Western concept of unicorns" — [Wikipedia: Qilin](https://Www.Wikipedia.org/wiki/Qilin)

### Inferences
- Design brief rooted in Japanese tradition (Edo shrine-carving lineage): deer/horse-proportioned body with equine single hooves (or cloven if following Han deer-type), ox-like tufted tail, dragon-like head with round eyes, single horn (optionally branched, fleshy/rounded tip per texts), curly mane and joint tufts, scale plates on chest/flanks, five-colored back hair with yellow belly, standing on 五色の雲. For a "Nikko" flavor: green-and-gold polychrome, no whiskers, unbranched horn. Temperament: serene, non-aggressive (仁獣), which suits a quiet face-off with a human rather than combat.
- IP avoidance: the creature concept is centuries-old folklore, but avoid (a) the Kirin Lager label silhouette/pose, flame-mane rendering and any hidden letters, and avoid beer-related context; (b) a white horse-unicorn with blue-white mane and lightning aura (Monster Hunter); (c) the Fantastic Beasts fawn-like qilin. Base design on pre-modern public-domain carvings/paintings (Edo-period works are out of copyright), but photos of those works and shrine imagery may carry photographer or shrine usage terms.
- Flame motifs (火焔) on joints/shoulders appear in some Japanese works (LACMA netsuke with "scale and flame carving") but none of the primary Japanese sources fetched (syo-kazari, ja.wikipedia, Kirin PDF) list flames as a defining trait; treat flames as an optional stylistic layer, not canonical.

### Gaps
- Kirin Holdings trademark registration numbers/scope (J-PlatPat) not checked; no news found of Kirin enforcing against third-party mythological kirin art.
- Final Fantasy "Kirin" summon design and 十二国記 kirin portrayals: no sources retrieved.
- Primary Nikko Toshogu (official) description of its kirin carvings not found; the main carving data come from a specialist enthusiast site (雄峯閣), cross-checked partially with Wikipedia.
- Whether Japanese tradition prefers single (horse) or cloven (deer) hooves remains inconsistent across sources.

---

## Q6. Licensing flags for commercial social media (e.g., Instagram) use

### Takeaway
Most paths allow rendered video on social media commercially if you are on the right tier; the traps are free tiers (iClone Personal renders, Tripo free, DeepMotion free, Meshy free requires attribution), revenue thresholds (Fab Personal ≤ $100k; MetaHuman free < $1M), AI-training clauses (Daz, Fab NoAI, Mixamo), and real-person likeness in scanned humans.

### Cited Findings
- MetaHuman: free under $1M revenue; usable in any creative software; AI-training restriction removed 29 Oct 2026 (opt-in for existing users) — [metahuman.com/license](https://www.metahuman.com/license); [UE news](https://www.unrealengine.com/ue-devs-can-now-choose-to-train-ai-models-on-their-projects)
- Reallusion: Standard content license allows rendered video; Extended for games/XR — [Reallusion Content License](https://reallusion.com/license/content.html); iClone Personal renders "personal and social use only", commercial requires upgrade — [Digital Production](https://digitalproduction.com/2026/06/25/iclone-personal-is-free-now/)
- Fab: Personal tier for buyers ≤ $100k gross revenue (12 months), Professional above; NoAI = not for generative AI data collection — [Fab docs](https://dev.epicgames.com/documentation/en-us/fab/licenses-and-pricing-in-fab)
- Meshy free = CC BY 4.0 (credit required); paid = private, full commercial — [Meshy pricing docs](https://docs.meshy.ai/webapp/pricing)
- Tripo free: treat as non-commercial (help center ties commercial use to paid plans) — [Tripo help](https://www.tripo3d.ai/help/privacy-policy/how-to-use-tripo-models-commercially)
- Hunyuan3D open weights: license excludes EU, UK, South Korea — [Hunyuan3D-2 LICENSE](https://huggingface.co/tencent/Hunyuan3D-2/blob/main/LICENSE)
- Rodin: commercial license explicitly listed for Business/Enterprise — [Hyper3D pricing](https://hyper3d.ai/pricing)
- DeepMotion free tier personal/non-commercial — [mimem.ai](https://www.mimem.ai/guides/best-mocap-software)
- Mixamo royalty-free commercial use, no redistribution of raw files — [Adobe Mixamo FAQ](https://helpx.adobe.com/en/creative-cloud/faq/mixamo-faq.html)
- Daz content: reported clause excluding any use with AI systems (forum quote) — [Daz forum](https://www.daz3d.com/forums/discussion/comment/9526751/)
- BOOTH assets: commercial terms vary by creator (prior notice, separate commercial license) — [BOOTH example 1](https://booth.pm/ja/items/1299964); [BOOTH example 2](https://booth.pm/en/items/7747948)
- Scanned people are real individuals — [Renderpeople](https://renderpeople.com)
- CGTrader horse pack "Royalty Free License (no AI)" — [CGTrader](https://www.cgtrader.com/3d-model-packs/horses-animated-collection)

### Inferences
- A business account posting a promotional cinematic is "commercial use"; "personal and social use" language (iClone Personal) should not be assumed to cover a company's marketing posts.
- If the final video will be fed into AI video tools (e.g., for upscaling/stylization), check NoAI/AI clauses (Daz, Fab NoAI, CGTrader "no AI") because "input to an AI system" may be restricted even when "training" isn't the purpose.
- For scanned humans, prefer vendors whose license explicitly covers advertising/video; avoid portraying a scanned real person in a way that implies endorsement.

### Gaps
- Instagram/Meta-specific rules (e.g., AI-content labeling) not researched in this scope.
- TurboSquid, ArtStation Marketplace and Sketchfab Standard license text for scanned humans not retrieved.

---

## Q7. Realistic hours and cost estimates for a solo creator, per path

### Takeaway
No authoritative benchmark exists; industry anecdotes put a fully hand-made AAA hero human at ~6-10 weeks for an experienced artist, so a solo creator should rely on generators (MetaHuman/CC5/HG) for the human and invest hand-crafting time in the Kirin, which has no generator. Estimated totals (inference): human 30-80 h and $0-$800; Kirin 120-300 h and $50-$400; animation/mocap/cleanup 40-120 h and $0-$600 for a short (≈30-60 s) cinematic.

### Cited Findings
- Anecdotal AAA timelines: full hero body 4-6 weeks plus head/hair 2-4 weeks; a realistic head sculpt "within a week's work" without revisions; NPC ≈ 2 weeks high-poly + 2 weeks low-poly/UV/texture; 3-4 weeks at some shops — [Polycount threads (anecdotal)](https://polycount.com/discussion/comment/2277351); one studio: eight weeks across six art disciplines for one character — [Mighty Bear Games on Medium](https://medium.com/mighty-bear-games/how-the-use-of-ai-evolved-our-art-production-pipelines-a335c8a257ce); Reallusion case-study claim that a traditional character takes 2-4 months (vendor marketing) — [Reallusion blog](https://blog.reallusion.com/2019/07/17/aaa-game-studio-veteran-embarks-on-fast-and-efficient-unreal-game-pipeline-through-character-creator-and-iclone/)
- The Fantastic Beasts qilin design took about two years at a VFX studio scale — [MuggleNet](https://mugglenet.com/?p=1371667)
- Tool prices used below: CC5 $299 list ($179.40 holiday sale to 31 Dec 2026), Deluxe $323.50 sale — [Reallusion](https://www.reallusion.com/character-creator/); Human Generator $68/$128 — [Blender Market](https://blendermarket.com/products/humgen3d/faq); Character DNA free / Pro $79 — [CG Channel (snippet)](https://www.cgchannel.com/2026/07/the-character-dna-metahuman-add-on-for-blender-is-now-free/); Auto-Rig Pro $25/$50 — [Superhive](https://superhivemarket.com/products/auto-rig-pro/faq); Animal Rigger Pro $29 — [Superhive](https://superhivemarket.com/products/animal-rigger-pro); ARP Horse Animations $18 — [Superhive](https://superhivemarket.com/products/arp--horse-animations-pack); Marvelous Designer $39/mo or $280/yr — [MD support](https://support.marvelousdesigner.com/hc/en-us/articles/47358269350041); Faceit ~$60-78 — [Blender Market](https://blendermarket.com/products/faceit); video mocap ~$9-18/mo entry tiers — [mimem.ai](https://www.mimem.ai/guides/best-mocap-software)

### Inferences (all estimates below are the researcher's synthesis, not sourced benchmarks; assume an intermediate-to-advanced Blender user)
- Human paths (character build incl. costume, before animation):
  - MetaHuman → UE authoring → Blender via Character DNA: software $0-79 (+ MD $39-280 if tailoring costume); 30-60 h (UE learning + DNA pipeline debugging + costume). Highest face fidelity; pipeline risk (beta add-on, compile step).
  - CC5 (+ Auto Setup) → Blender: $179-480 + optional content packs; 20-40 h. Most predictable Blender pipeline; remember commercial renders need a paid CC/iClone license, not iClone Personal.
  - Human Generator Ultimate (Blender-native): $128; 15-35 h; slightly less close-up facial fidelity; facial animation via Faceit (+$60-78).
  - MPFB2: $0; 40-80 h to push to photoreal (custom skin textures, hair, shading).
  - Daz + Diffeomorphic: $30-200 in assets; 20-40 h; watch AI and interactive-license clauses.
  - Purchased rigged scan: price not gathered; 10-30 h integration; facial rig quality varies.
  - AI image-to-3D: $20-60/mo; fast blockout but 40+ h of retopo/rig/face work to approach hero quality — not recommended for the hero human.
- Kirin paths:
  - Full sculpt from scratch: 150-300 h (anatomy, sculpt, retopo, UV, texture, groom, rig).
  - Kitbash rigged horse/deer + sculpted head/horn/scales/tufts: 100-180 h; $40-150 assets.
  - AI base mesh (paid Meshy/Tripo) + retopo + resculpt: 100-200 h; $20-60/mo during the project.
  - Sub-tasks: Rigify Horse or ARP rig + weight painting 10-25 h; mane/tail/fur groom 15-40 h; scales 10-25 h; flame/cloud aura FX 15-40 h.
- Animation for a ~30-60 s face-off (≈6-12 shots): body mocap capture + cleanup + retarget 20-50 h; facial performance 10-30 h; Kirin keyframe animation (approach, head turn, bow/rear, idle breathing) 30-80 h; lighting/render/comp 20-40 h.
- Overall: roughly 250-550 h and $300-1,500 in software/assets for a solo creator, dominated by Kirin modeling/grooming and creature animation.

### Gaps
- No published solo-creator time studies for Blender creature cinematics were found; numbers above are expert-judgment estimates and should be presented as such.
- Prices for photoscanned rigged humans, quadruped mocap libraries (e.g., Truebones), Rokoko hardware and Move.ai multi-cam were not verified for Dec 2026.
