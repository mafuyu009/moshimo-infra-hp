# Blender creators who teach a "AAA game / cinematic / UE5-like" look (EN + JA), what they teach, and which techniques matter most

Research date: 2026-12-05. YouTube subscriber counts and view counts were read on **2026-12-05** through a YouTube metadata provider (Firecrawl Alexandria `youtube-com`), so they are snapshots as of that day. "N months ago" dates are relative to 2026-12-05. Exact dates are given where a video's metadata was fetched. Superhive (formerly Blender Market) and cgboost.com could not be fetched directly from this session's network. Course facts for those come from 80.lv, Gumroad, or a Firecrawl scrape and are marked where that applies.

Blender version context: Eevee Next arrived in 4.2. Blender 5.0 brought EEVEE on Vulkan (Gleb Alexandrov calls this "stunningly realistic graphics at realtime speeds"), 5.2 is an LTS with a new color-management workflow, and 5.3 (released around Nov 2026) adds a new compositor and an "Effects" tab. Tutorials made before 5.x may not match current menus.

---

## Q1. Who are the most-cited, actually-active creators for cinematic / game-like Blender realism (late 2025–2026)? Catalog

### Takeaway
The most active and specific teachers of this look in 2025–2026 are Gleb Alexandrov / Creative Shrimp (EEVEE realism, cinematic lighting, post-production), Kaizen (the "Triforce of realism", camera, compositing), CG Boost (Eevee quality settings, cinematic storytelling course), Extra 3d (photoreal Eevee in 5.1, a one-click "Cinematic Compositor", MetaHumans) and the niche "Unreal look in Blender" tool-maker FR3NKD. Poly Hammer is the key Blender⇄Unreal bridge (MetaHumans in Blender). Several names in the brief are big but **not** game-look specialists (Ducky 3D, SouthernShotty, Ryan King Art, Thomas Potter), and some are inactive or older (Ian Hubert, Kev Binge). On the Japanese side, カミワダ テル is the strongest match for a "game-world" look (making-of videos of JRPG and fantasy backgrounds). The rest of the Japanese ecosystem leans toward NPR/anime, compositing basics, or Blender→UE pipelines.

### Cited Findings

#### English-speaking creators (most relevant first)

**1. Gleb Alexandrov / Creative Shrimp** — YouTube [@GlebAlexandrov](https://www.youtube.com/@GlebAlexandrov), 242K subscribers (2026-12-05)
- "Cinematic Lighting in Environments" (2026-10-16, Blender 5.x EEVEE, 33.8K views). He lights a photoscanned monastery dungeon from scratch: "motivating the light", EEVEE "custom distance, falloffs, and exposure to match Cycles' realism", and "global illumination - and fake GI… hand-placed fake GI sources". A companion theory video is "Cinematic Lighting for Interiors in EEVEE" (about 1 month ago). — [YouTube](https://www.youtube.com/watch?v=OCuABMuWKg0); [Part 1](https://www.youtube.com/watch?v=awe33mCMSoQ)
- "Minimal Post-pro Setup for Blender | Free" (2026-03-02). A free compositor node chain. The input must be EXR. View transform choice: "ACES, Filmic and AgX… behave a bit like film"; Standard "blows out highlights in a very nasty digital way"; Khronos PBR Neutral "is mostly for product shots… tends to oversaturate". He picks "AgX with base contrast". The chain runs: exposure (+0.2), RGB curves in film-like mode with a gentle S-curve, Tune Image (color boost "like DaVinci Resolve's Color Boost"; clarity, detail and sharpen to be used sparingly), Glare with the threshold set so only the hottest pixels bloom, a blur-mix "diffusion" for a soft retro glow, lens chromatic aberration "to break up that CG sharpness", a power-window brighten, an asymmetric vignette ("a gradient of the viewer's attention"), HSV desaturation for a bleach-bypass look, and color temperature and tint. He also recommends switching the compositor device to GPU. — [YouTube](https://www.youtube.com/watch?v=GUbL_gVU2cU); free file: [Gumroad](https://creativeshrimp.gumroad.com/l/postpro)
- "How to Render REALISM in Seconds with EEVEE | Blender 5 Course" (2025-12-15, 73.8K views). Trailer for the **EEVEE Realistic Lighting & Rendering** course: 7+ hours, 25+ lessons, Blender 5.0+ / EEVEE, "near-Cycles quality". — [YouTube](https://www.youtube.com/watch?v=b5uoGkXB5Hc)
- Price of that course: **$65 individual / $130 studio** on Gumroad (read 2026-12-05). It covers HDRI, GI and reflections. — [Gumroad](https://creativeshrimp.gumroad.com/l/eevee-realistic-lighting-rendering)
- **Cinematic Lighting in Blender** course. Launched in 2024 and has "over 4,800 students". It was remastered for Blender 5.x (80.lv, 2026-02-25) with a new "Sea Shore (Cinematic Outdoor Lighting)" chapter, and the "Post-Production Essentials" and "Monastery Dungeon" chapters were remade. It is a free update for existing owners. — [80.lv](https://80.lv/articles/cinematic-lighting-in-blender-course-just-got-fully-updated). An earlier search snippet gave the Gumroad price as **$60 (unverified, date unknown)**. — [WebSearch snippet via Superhive](https://superhivemarket.com/products/cinematic-lighting-in-blender?search_id=50843580)
- Other 2025–26 videos on the channel: "Blender EEVEE Character Lighting - From One Light to Full Cinematic" (about 8 months ago), "Blender 5.0 EEVEE Looks INSANE - Demo Reel (Vulkan Rendering)" (101K views), "How to Use Render Raw in Blender for Professional Color Grading", "Dust Particles+ 1.3", "True Depth 3.0 for Blender". His add-ons and products: True Depth, Dust Particles+, Lighting Bundle. — [channel listing](https://www.youtube.com/@GlebAlexandrov)

**2. Kaizen (Kaizen Tutorials)** — YouTube [@KaizenTutorials](https://www.youtube.com/@KaizenTutorials), 272K subscribers (2026-12-05)
- "The Key to Realism in Blender (or 3D)" (2024-08-29, 216K views) teaches a "Triforce of 3D realism: subject, lighting, camera".
  - Subject: photoscan with KIRI Engine (the sponsor), preferably outdoors on overcast days.
  - Lighting: "an HDRI as the basis with low strength… then an area light with or without a gobo… an additional area light for filling in… bounce lighting planes", and "a volumetric cube… volume scatter… very low intensity and a high anisotropy".
  - Camera: mimic a specific real camera (focal length, depth of field, grain, bloom). Lens distortion goes "at the end of your compositing tree" with "very very low values or it will look fake". Vignette is a blurred ellipse mask combined with Alpha Over. Grain is a texture node through Mix Color, set to linear light (grain in the shadows) or overlay (grain in the highlights). — [YouTube](https://www.youtube.com/watch?v=0OVEJVbklV0)
- "Making Blenders Camera ACTUALLY Good!" (2025-03-03, 217K views) builds an "Ultimate Blender Camera Rig" for cinematography. — [YouTube](https://www.youtube.com/watch?v=QFPbocBHuT0)
- Also on the channel: "Compositing for Complete Beginners in Blender" (about 1 year ago, 116K), "How Blender 3D was Used for the Backrooms: Backrooms VFX Supervisor" (about 4 weeks ago), "How to Create PRO Materials in Blender" (about 3 months ago). — [channel listing](https://www.youtube.com/@KaizenTutorials)
- Older posts on cinematic topics: "I Let a Real Cinematographer Roast my 3D Art" and "The Full Polyfjord Interview" (both Mar 10, 2024), "3 Ways to add Fog projectfile" (May 2022), "Creating Game Ready Assets in Blender" (Jan 2023). — [Patreon sitemap](https://www.patreon.com/kaizentutorials/sitemap)
- Paid products: a render preset, a Hard-Surface Modeling course, a "Fundamentals of Lighting" course, Patreon, and Gumroad project files. Prices were not checked. — [video description](https://www.youtube.com/watch?v=0OVEJVbklV0)

**3. CG Boost (Zach Reinhardt; course author Martin Klekner)** — YouTube [@cgboost](https://www.youtube.com/@cgboost), 415K subscribers (2026-12-05)
- "Eevee Render Quality: Small Settings, Huge Difference" (2026-05-20). Covers overall quality, shadow quality, reflections/refractions/indirect-light quality, and speed comparisons for sampling, shadows and raytracing. — [YouTube](https://www.youtube.com/watch?v=RsCNKHSRk_s)
- "How We Made a Cinematic Trailer in Blender" (2026-10-15). Covers storyboarding, camera setup, a car crash with secondary motion, the environment, scene lighting and the compositing setup. — [YouTube](https://www.youtube.com/watch?v=XTRGahRzIns)
- Other relevant recent videos: "Quick Lens Flares in Blender (Eevee & Cycles)" (posted about 2026-12-04), "How to Light Almost Anything in Blender" (about 4 months ago), "Change Your Lighting Without Re-Rendering | Blender Light Groups", "8 Cinematic Fundamentals for 3D Short Films", "Creating Smoke VFX in Blender VS EmberGen". — [channel listing](https://www.youtube.com/@cgboost)
- **Master Cinematic Storytelling in Blender** (by Martin Klekner): $69, 129 lessons, 10+ hours, 4.9 rating from 76 reviews (scraped 2026-12-05). — [cgboost.com via Firecrawl](https://cgboost.com/cinematic). It was officially released in April 2025, and chapter 12 (making an animated short) was added in May 2026. — [WebSearch summary of CG Boost newsletter / sales page](https://cgboost.kit.com/posts/new-course-master-cinematic-storytelling-in-blender-now-live)
- CG Boost also announced a "Master Compositing in Blender" course (price and date not checked). — [CG Boost newsletter](https://cgboost.kit.com/posts/our-new-master-compositing-in-blender-course-launches-tomorrow)
- CG Boost's community has a thread "Trying to make EEVEE look like Unreal Engine" (May 2024). It suggests the Sun Position add-on and mixing Background shaders with the camera ray to get darker shadows. — [CG Boost community](https://community.cgboost.com/c/share-and-learn/trying-to-make-eevee-look-like-unreal-engine)

**4. Extra 3d** (the descriptions link to "Alan Wayne" social accounts and products, so it appears to be run by Alan Wayne; this is inferred, not confirmed) — YouTube [@extra3d537](https://www.youtube.com/@extra3d537), 47.7K subscribers (2026-12-05)
- "Photorealistic Eevee Renders In Blender 5.1" (2026-03-23, 156K views). A full Eevee realism workflow. Assets come from Quixel (Fab), AmbientCG, Polyhaven, KIRI and Sketchfab. It uses a Camera Controller add-on for realistic camera moves and cites Gleb's SSS trick. — [YouTube](https://www.youtube.com/watch?v=AoGPxjgqVYE)
- "Get Cinematic Results In Blender | Cinematic Compositor v2.1" (2026-06-29). The paid add-on applies "color grading, lens flares, film emulation, film grain, vignette" in one click. It is sold on Superhive and Gumroad; the price was not verified. — [YouTube](https://www.youtube.com/watch?v=0YDnUIDiO-E)
- Other videos: "Photoreal Metahumans In Blender" (2026-07-28, 101K views, using the Poly Hammer workflow) — [YouTube](https://www.youtube.com/watch?v=kaDtwG3JimM); "Remove Noise from Volumetrics in Blender 5.0+", "Blender 5.3 DLSS Denoising | Comparison & Test" (about 11 days ago), "Gauntlet of Gods Challenge Render Breakdown". — [channel listing](https://www.youtube.com/@extra3d537)
- Japanese reach: Japanese-titled/dubbed versions of his videos appear in JP YouTube search (e.g., "Blender 5.0 でフォトリアルな空を再現", 117K views) — [JP search via YouTube](https://www.youtube.com/watch?v=nXubB9krxVI); a Japanese tutorial index also lists "Cinematic Compositor v2" — [blender-michishirube](https://www.blender-michishirube.com/tutorials/t403/)

**5. FR3NKD** (tool maker; small on YouTube, larger on X) — YouTube [@FR3NKD](https://www.youtube.com/@FR3NKD), 1.48K subscribers (2026-12-05); X [@FR3NKD](https://x.com/FR3NKD)
- "Unreal Engine 5 Look in Blender! (Free project file)". The X post is dated May 13, 2025 and had about 2K likes. He made "a custom node group which in its default state looks a lot like Unreal Engine" (QuickPostFX/QuickCinema) and used the OmniStep add-on for game-like first-person movement. — [Gumroad post](https://fr3nkd.gumroad.com/p/unreal-engine-5-look-in-blender-free-project-file)
- **QuickCinema 1.1**: $12.99, rated 4.9 from 144 reviews across his products. It does real-time viewport compositing "like Unity or Unreal": bloom, fog, a cinematic lens flare, film grain, temperature and tint. It needs Blender 4.5. The creator says a 5.x version needs a rewrite "because Blender 5 changed A LOT OF STUFF". On 2026-12-05 the page said "This product is not currently for sale". — [Gumroad](https://fr3nkd.gumroad.com/l/fymrgl)

**6. Poly Hammer** (Blender⇄Unreal MetaHuman bridge) — YouTube [@poly-hammer](https://www.youtube.com/@poly-hammer), 64.4K subscribers (2026-12-05)
- "Easiest Way to Make AMAZING MetaHuman Renders in Blender" (2026-09-16, 413K views). Export from a MetaHuman blueprint with the free Poly Hammer Interchange plugin for UE (on Fab). Then drag the manifest into Blender, where the paid Character Assembly add-on sets up materials and hair physics with Geometry Nodes and "Blender 5.2's new XPBD solver". The base Character DNA add-on is free. — [YouTube](https://www.youtube.com/watch?v=zMQnvucjEbY); [blog](https://www.polyhammer.com/blog/create-amazing-metahuman-renders-in-blender)
- Also: "Step-By-Step Tutorial: Ultimate MetaHuman Cinematic in Blender" (about 2 months ago, 89.9K), and a "Meshy AI Orc MetaHuman" 3-part series (about 1 month ago; Part 1 has 167K views). — [channel listing](https://www.youtube.com/@poly-hammer)

**7. Blender Guru (Andrew Price)** — YouTube [@blenderguru](https://www.youtube.com/@blenderguru), 3.45M subscribers (2026-12-05)
- Relevant recent videos: "Fundamentals of Lighting in Blender" (about 6 months ago, 217K), "How To Make the Backrooms In Blender" (about 3 months ago, 575K; found-footage realism), "How to make a private jet in Blender" (about 1 month ago), "Why You Can't Render Pokemon Cards in Blender" (about 3 months ago). — [channel listing](https://www.youtube.com/@blenderguru)
- "How to use Eevee - Full Blender Course" (April 10, 2025) and "10 Easy Ways to Render Faster in Blender" (May 31, 2025). — [blenderguru.com](https://www.blenderguru.com/tutorials)
- No dedicated Blender Guru AgX or "game look" tutorial was found. His paid ecosystem is Poliigon (textures/models). — [Wikipedia](https://en.wikipedia.org/wiki/Andrew_Price_(3D_designer))

**8. Josh Gambrell / Blender Bros** (hard-surface detail for "AAA prop" quality) — YouTube [@JoshGambrell](https://www.youtube.com/@JoshGambrell) ("Josh - Blender Bros"), 249K subscribers (2026-12-05)
- Recent videos: "Unfortunately, Rendering Really Is This Simple..." (about 2 weeks ago), "Creating 3D Textures is Basically Cheating Now..." (about 3 weeks ago), "Floaters - The BIGGEST 3D Modeling Cheat Code" (about 1 month ago, 112K), "Blender Trim Sheets Explained: Add Detail Without Geometry" (about 2 months ago), "Everything I Know About Shading in Blender", "Everything I Know About Bevels in Blender", "My Exact Blender 5.2 Setup", "FULL Hard Ops & Boxcutter Beginners Guide (August 2026)". — [channel listing](https://www.youtube.com/@JoshGambrell)
- Paid products: the Blender Bros add-ons Hard Ops and Boxcutter. Prices were not verified.

**9. Polyfjord (Asbjørn Lote)** — YouTube [@Polyfjord](https://www.youtube.com/@Polyfjord), 798K subscribers (2026-12-05)
- VFX and cinematography-adjacent videos: "This Blender VFX compositing hack is surprisingly good!" (about 1 year ago, 351K views; the Patreon lists a Blender 4.5 compositing workflow dated Sep 11, 2025), "3D tracking will never be the same for me again... (COLMAP workflow)" (532K), "Blender's new real-time denoiser just blew my mind!" (about 9 months ago, 161K), "How to make HDR videos in Blender 5.0", "Tutorial: How to make a volumetric projector in Blender 4.5". — [channel listing](https://www.youtube.com/@Polyfjord); [Patreon via search](https://www.patreon.com/polyfjord/sitemap)
- Paid courses: "Robots by Polyfjord" (about 4 months ago) and "Audio Visualizer Masterclass". — [channel listing](https://www.youtube.com/@Polyfjord)
- A Japanese note curator recommends his video on making "a cinematic scene with only one light source". — [note 一周](https://note.com/atvw01/n/na5f3761ec359)

**10. Default Cube** — YouTube [@DefaultCube](https://www.youtube.com/@DefaultCube), 252K subscribers (2026-12-05)
- Mostly Geometry Nodes, with realism-related videos: "The best decal trick in Blender" (about 6 months ago), "Don't use height maps" (69K), "Realistic Clouds - Blender Geometry Nodes Tutorial" (about 3 days ago), "The Bathrooms - Backrooms (Found Footage)", "Blender Camera Tracker" (131K). — [channel listing](https://www.youtube.com/@DefaultCube)

**11. Analysts of the "Unreal look" and color pipelines** (not Blender channels as such, but central to this topic)
- **Dallas Drapeau**, "The 'Unreal Engine Look' Explained — And How to Fix It" (2026-02-17, 113K views). He defines the UE look as "Flat highlights. Crushed blacks. Plastic skin. Over-saturated midtones", blames "Unreal's default ACES tonemapper", and notes that "AgX has become the preferred tonemapping solution in tools like Blender, Nuke". He sells an AgX tonemapper for UE on Patreon. — [YouTube](https://www.youtube.com/watch?v=ciCRiQmwTrs)
- **Lane Wallace**, "The Industry Secret to Realistic 3D Renders: Blender to DaVinci Resolve ACES Pipeline" (2026-06-15, 21.9K). Covers Blender color management, an EXR sequence, Resolve color space transforms, a creative grade (hue shifts, vignettes), and Rec.709 vs Rec.709A output. — [YouTube](https://www.youtube.com/watch?v=Hlm-e8YXoh0)
- **CG Cookie / Orange Turbine**, "How to 'Fix' Blender's AgX and Render Exact Colors - Hue Skewing and Rotation Explained" (about 6 months ago, 19.7K). Promotes the Render Raw add-on. — [YouTube](https://www.youtube.com/watch?v=bIYysN4KheI)
- **Jacob Zirkle**, "This Blender 5.2 feature FIXES Color for VFX" (about 4 months ago) and "The Only Blender Color Management Tutorial You'll Need" (ACES workflow). — [YouTube](https://www.youtube.com/watch?v=vA8RW0EZq64)

**12. Course sellers focused on cinematic Blender scenes**
- **Šime Bugarija**, "Complete Blender Beginner Workflow for Cinematic Art 2025". Covers modeling, texturing, volumetrics, lighting, animation and post-processing; last updated 10/2025; sold on Udemy, Skillshare and Superhive. — [Udemy](https://www.udemy.com/course/complete-blender-beginner-workflow-for-cinematic-art-2025/); [Skillshare](https://www.skillshare.com/en/classes/complete-blender-beginner-workflow-for-cinematic-art-2025/2011701983)
- **Daren Perincic**, movie-shot recreations (Dune parts 1–3, "The Creator"), updated Feb 2025. — [Skillshare](https://www.skillshare.com/en/classes/blender-3d-cinematography-masterclass-dune-part-1-3/1405621366)

**Names from the brief that were checked and found to be a weak fit or inactive**
- **Ducky 3D** ([@TheDucky3D](https://www.youtube.com/@TheDucky3D), 645K): motion graphics and abstract work ("Using Blender Like A Graphic Designer!", audio visualizers). Not a game-look teacher. — [channel listing](https://www.youtube.com/@TheDucky3D)
- **SouthernShotty** ([@SouthernShotty](https://www.youtube.com/@SouthernShotty), 321K): stylized and painterly work, plus feature roundups for Blender 5.2/5.3. One relevant item is "Easy Light Rays in Blender (Eevee + Cycles)" (about 3 months ago). — [channel listing](https://www.youtube.com/@SouthernShotty)
- **Ryan King Art** ([@RyanKingArt](https://www.youtube.com/@RyanKingArt), 409K, 1.2K videos): beginner object and material tutorials. Relevant: "New Compositor and Effects Tab in Blender 5.3!" (2026-11-11). — [YouTube](https://www.youtube.com/watch?v=wprKPpSoz8s). No Ryan King cinematic lighting course was found (search attributed "Cinematic Lighting in Blender" to Gleb Alexandrov).
- **Ian Hubert** ([@IanHubert2](https://www.youtube.com/@IanHubert2), 750K): the last long-form upload was about 2 years ago (Dynamo Dream Ep2). His classic "Lazy Tutorials" cover realism through imperfection: "CG Realism with Warbles", "Animate Handheld Cameras", "Wild Tricks for Greenscreen" (6–7 years ago). — [channel listing](https://www.youtube.com/@IanHubert2)
- **Thomas Potter** ([@ThomasPotter](https://www.youtube.com/@ThomasPotter)): low-poly and retro game art ("How to make PS2 Characters in Blender!", about 5 months ago; "Full Guide to GAME ASSET Topology"). This is a retro-game look, not AAA. — [YouTube search](https://www.youtube.com/watch?v=4nmGalgbP9A)
- **Kev Binge** ([@KevBinge](https://www.youtube.com/@KevBinge)): mostly older creature and environment content ("Stranger Things Style Monster in Blender 3D Fully Explained - Mind Flayer", 480K, about 5 years ago; "Create Large Scale Industrial Environments in Blender", about 3 years ago). — [YouTube](https://www.youtube.com/watch?v=deRt6Urn-cw)

#### Japanese creators / sources

**J1. カミワダ テル (Teru Kamiwada)** — YouTube [@Teru_Kamiwada](https://www.youtube.com/@Teru_Kamiwada), 24.1K subscribers (2026-12-05); X [@T_Kamiwada](https://x.com/T_Kamiwada)
- 【解説付き背景メイキング】Blenderで作る幻想的な神社風景 (2025-12-30, 356K views). Blender 4.5.2 plus a Photoshop finish. Add-ons: Botaniq, Real Water, One Click Damage, Pencil+4 Line. — [YouTube](https://www.youtube.com/watch?v=0uMz-HwM6Mg)
- 【解説付き背景メイキング】Blenderでドラクエの世界を作ってみた (2026-03-07). Blender 5.0.1 plus Photoshop 2026; Physics Dropper, Botaniq, Pencil+4, and a free water material from noveldrum. Chapters run from rough model → materials → buildings → torches → nature/sea → detail models → camera settings → Photoshop finish. This is the closest Japanese match to a "game world" look (JRPG). — [YouTube](https://www.youtube.com/watch?v=xWzTkWxFg9A)
- He posts new making-ofs monthly ("Rainy School Ground" about 2 weeks ago, "Shelter City in the Sea of Clouds" about 1 month ago). Paid: a Blender background course on **Coloso** (price not checked). — [channel listing](https://www.youtube.com/@Teru_Kamiwada)

**J2. カサハラ CG (Kasahara CG)** — YouTube [@kasaharacg](https://www.youtube.com/@kasaharacg), 51.4K subscribers (2026-12-05)
- General Blender teaching and books: a second book, "Blender Complete Introduction", announced about 10 months ago; an earlier book teaches video production through a 15-second commercial. Older realism and lighting videos include 木漏れ日の作り方 (light shafts) and グランドキャニオンの作り方 (realistic environment), plus a "[Blender & UE5] M4 MacBook test" (67K). — [channel listing](https://www.youtube.com/@kasaharacg)

**J3. SUGA (gursoodesign, 世界観コンセプトデザイナー)**: "BlenderとUnrealEngineで創作するリアルタイムファンタジー世界観デザイン" (note + Udemy). The author describes himself as a background CG artist at a major game company. The course is 8 short videos (about 1 hour): build the scene in Blender, use Megascans, export to UE, adjust layout and lighting. Targets Blender 3.0, UE4.27, UE5-compatible. It is older; exact date and price were not verified. — [note](https://note.com/gursoodesign/n/na5fe43705a94); [Udemy](https://www.udemy.com/course/blender-unrealengine/)

**J4. BlenderDog** — YouTube [@blenderdog](https://www.youtube.com/@blenderdog), 3.03K subscribers. A long-running Japanese compositing course ("第100回: 全コンポジットノードの解説"; a "102" series in 2026 covering Color Balance, texture nodes, Crop and more). — [channel listing](https://www.youtube.com/@blenderdog); [YouTube](https://www.youtube.com/watch?v=SAU8lGpN2e4)

**J5. CGWORLD / Blender Fes sessions**
- "CGっぽさを感じさせない、Eeveeで実現するNPR表現 by 腱鞘炎と戦うデザイナー" (80K views, about 8 months ago). — [YouTube](https://www.youtube.com/watch?v=c9v2GjmylEg)
- Blender Fes (March 2024) session "シネマティックな絵作りの方法。実写のノウハウを使った「リアリティ」を感じさせるシーンづくり", given by a former live-action director. A blog recap says it covers lighting and camera work for realism, POV shots, and adding "noise" from real filming such as camera shake and depth of field. The speaker's name was not captured. — [mononoco recap](https://mononoco.com/creative/blender/fes-how-to-create-cinematic-picture)

**J6. note / blog authors (smaller reach)**
- アカルカネ, "Blender NPR コンポジットの基礎講座": a series using the Blender 4.3+ compositor (NPR parts 1–2, DOF, Spider-Verse style). — [note](https://note.com/acarcane/n/ndf54aef70d46)
- 木谷 修, "文系の blender 4.0 映画に学ぶ、照明と色彩補正" (Blender 4.0.2): three-point lighting and compositor grading (saturation, contrast, color balance) modeled on stills from Amélie, Alien, The Grand Budapest Hotel and others. — [note](https://note.com/kitaniosam/n/neb41b052e7b9)
- 中尾そら (2025-03-06): a curated list of Blender/UE video tutorials, including つむりん ころころCH's "にくQと映像つくろうぜ!" (Blender + DaVinci), Bad Decisions Studio's UE5 series, and William Faucher's UE5 lighting. — [note](https://note.com/nakao_sora/n/n14d821c00c25)
- テンプ空間 blog: "【Blender5.0】コンポジットの基本" (covers Vignette and other nodes). — [blog](https://blog.tenp-kukan.com/7845/)
- cgbox.jp: light groups and lighting tips. — [cgbox](https://cgbox.jp/2023/02/23/blender-lighting-tips/)
- cginterest (2025-12-23): the Baga Cam OSL add-on, which reproduces cinematic lens effects in 3D space without compositing. — [cginterest](https://cginterest.com/2025/12/23/%E3%82%B3%E3%83%B3%E3%83%9D%E3%82%B8%E3%83%83%E3%83%88%E5%87%A6%E7%90%86%E3%81%AB%E9%A0%BC%E3%82%89%E3%81%9A%E3%81%AB%E3%82%B7%E3%83%8D%E3%83%9E%E3%83%86%E3%82%A3%E3%83%83%E3%82%AF%E3%81%AA%E3%83%AC/)
- 3Dにゃん ([@3dn](https://www.youtube.com/@3dn)): live-action compositing and VFX tutorials (green screen, object tracking), about 2–3 years old. — [YouTube](https://www.youtube.com/watch?v=4SoHBaZBFAE)

### Inferences
- If one creator had to be the "spine" for an Eevee-based AAA-cinematic look in Blender 5.x, the evidence points to Gleb Alexandrov. His 2025–26 output covers lighting theory, Eevee 5.x settings, a free post chain, and a creature lighting breakdown, all on current versions.
- For a "game-like" look specifically, as opposed to film realism, the strongest direct sources are FR3NKD's UE-style post preset, the Pirani Arts and other Eevee-vs-UE5 comparisons, Poly Hammer's MetaHuman bridge, and, in Japanese, Kamiwada's JRPG-world making-ofs.
- The Japanese ecosystem has many strong NPR/anime and compositing-basics teachers, but few Japanese-language creators teach the AAA-realistic game look in Blender itself. Japanese learners mostly consume English creators through dubbed or translated titles (Extra 3d, Šime Bugarija, Kaizen and LightArchitect titles show up in Japanese search).

### Gaps
- Instagram, TikTok and X follower counts were not collected; only YouTube counts were.
- Not verified or not found: Jamie Dunbar (no Blender cinematic course found under that name), Pierrick Picaut (handle `@PierrickPicaut` did not resolve), and Martin Klekner's own channel size.
- Prices not verified: Superhive pages (blocked), Hard Ops/Boxcutter, Cinematic Compositor, Kaizen's courses, Coloso (Kamiwada), CG Boost Master Compositing.
- Searches on Zenn and Qiita returned almost nothing on cinematic or game-look Blender rendering; the Japanese material is concentrated on YouTube, note, and personal blogs.

---

## Q2. What concrete "game-quality look" recipe does each creator teach?

### Takeaway
The recipes converge. (1) Motivated lighting: a key light plus a low-strength HDRI fill, bounce or fake GI, and attention to falloff and exposure. (2) A filmic view transform (AgX or ACES) with rendering to EXR. (3) A light grade: S-curve, color boost, temperature. (4) Optical "imperfections" in post: glare/bloom with a high threshold, slight chromatic aberration, very low lens distortion, vignette, grain, lens flares. (5) Atmosphere through low-density volumetrics. (6) Credible subject detail: scans, Megascans/Fab, MetaHumans, bevels, decals, trim sheets. (7) Real-camera behavior: focal length, depth of field, rigs, handheld motion.

### Cited Findings
- **Gleb Alexandrov, post chain (Blender 5.x).** AgX "base contrast" → exposure → film-like RGB S-curve → Tune Image color boost (preserve colors) → Glare (threshold on the hottest pixels) → blur-mix "diffusion" → lens chromatic aberration → power window → asymmetric vignette → HSV desaturation (bleach bypass) → temperature and tint. Start from EXR, never PNG or JPEG. — [YouTube](https://www.youtube.com/watch?v=GUbL_gVU2cU)
- **Gleb Alexandrov, environment lighting (Blender 5.x EEVEE).** Motivated light sources, custom distance/falloffs/exposure, GI plus hand-placed fake GI, plus ambient light and blockers per the chapters. — [YouTube](https://www.youtube.com/watch?v=OCuABMuWKg0)
- **Kaizen, realism recipe.** Subject: phone photogrammetry with KIRI. Lighting: low-strength HDRI fill, area key with optional gobo, fill area, bounce planes, and a volume-scatter cube at low density with high anisotropy. Camera/post: mimic a real camera; vignette via blurred ellipse mask; lens distortion at very low values; grain via texture + Mix Color (linear light or overlay). — [YouTube](https://www.youtube.com/watch?v=0OVEJVbklV0)
- **Kaizen, camera.** A custom camera rig for controllable cinematography. — [YouTube](https://www.youtube.com/watch?v=QFPbocBHuT0)
- **CG Boost, render settings.** Eevee sampling, shadow, raytracing and indirect-light quality settings and their speed cost. — [YouTube](https://www.youtube.com/watch?v=RsCNKHSRk_s). Also lens flares in Eevee and Cycles — [YouTube](https://www.youtube.com/watch?v=oWE0Sqcd99s); light groups to relight without re-rendering — [YouTube](https://www.youtube.com/watch?v=IjFXi2axl-8)
- **FR3NKD, UE-style post defaults.** Bloom, fog, lens flare, film grain, and temperature/tint applied in real time in the viewport (QuickCinema, Blender 4.5). — [Gumroad](https://fr3nkd.gumroad.com/l/fymrgl)
- **Extra 3d, photoreal Eevee in 5.1.** Built on high-quality scanned assets (Quixel/Fab, Polyhaven, AmbientCG), a camera-motion add-on, and a one-click cinematic compositor (grade, flares, film emulation, grain, vignette). — [YouTube](https://www.youtube.com/watch?v=AoGPxjgqVYE); [YouTube](https://www.youtube.com/watch?v=0YDnUIDiO-E)
- **Josh Gambrell, hard-surface detail.** Bevels and shading, floaters, trim sheets ("Add Detail Without Geometry"), Hard Ops and Boxcutter. — [channel listing](https://www.youtube.com/@JoshGambrell)
- **Default Cube.** Decals ("The best decal trick in Blender") and avoiding height maps. — [channel listing](https://www.youtube.com/@DefaultCube)
- **Lane Wallace, color pipeline.** Blender color management → EXR sequence → DaVinci Resolve color space transform → creative grade → Rec.709/709A delivery. — [YouTube](https://www.youtube.com/watch?v=Hlm-e8YXoh0)
- **CG Boost / Šime Bugarija.** The "cinematic art" workflows include volumetrics and post-processing as standard steps. — [Udemy](https://www.udemy.com/course/complete-blender-beginner-workflow-for-cinematic-art-2025/)
- **Kamiwada, Japanese background workflow.** Model → materials → vegetation (Botaniq) → water → damage detailing (One Click Damage) → camera → Photoshop paint-over and finish. — [YouTube](https://www.youtube.com/watch?v=xWzTkWxFg9A); [YouTube](https://www.youtube.com/watch?v=0uMz-HwM6Mg)
- **Blender Fes (2024, JP).** Imitate live-action "noise": camera shake, DOF, POV camera moves. — [mononoco recap](https://mononoco.com/creative/blender/fes-how-to-create-cinematic-picture)
- **SouthernShotty.** Light rays in Eevee and Cycles. — [channel listing](https://www.youtube.com/@SouthernShotty)
- **Extra 3d.** Removing noise from volumetrics in Blender 5.0+. — [channel listing](https://www.youtube.com/@extra3d537)

### Inferences
- Every "UE look" one-click tool (FR3NKD QuickCinema, Extra 3d Cinematic Compositor, Gleb's free post chain) bundles the same small effects: bloom/glare, flare, fog, grain, vignette, CA, temperature. The perceived "game engine look" comes mostly from tone-mapping plus a default post stack layered on decent lighting.
- Blender 5.3's new compositor "Effects" tab ([Ryan King Art, 2026-11-11](https://www.youtube.com/watch?v=wprKPpSoz8s)) appears to push this post stack into a quicker UI. Its exact contents were not verified.

### Gaps
- Anamorphic bokeh, motion blur settings, and specific LUT packs were not explicitly covered in the sources retrieved. Kaizen's and Gleb's material covers DOF and grain but not anamorphic.
- No transcript-level detail was gathered for CG Boost's "Master Cinematic Storytelling" chapters or Gleb's paid courses.

---

## Q3. Who discusses Blender vs Unreal Engine, combines Blender with Unreal, or adds AI enhancement passes?

### Takeaway
Head-to-head comparisons exist (Pirani Arts, 2024, Eevee Next vs UE5), but the 2026 conversation has moved on in three directions. (a) Critique of the "Unreal look" itself, attributed to UE's default ACES tonemapper (Dallas Drapeau), with AgX as the fix. (b) Bringing UE assets into Blender (Poly Hammer and Extra 3d MetaHuman workflows; Fab/Megascans assets). (c) AI enhancement passes on clay or playblast renders (Brandon Lerry, Mickmumpitz, archviz channels). Blender→UE pipelines are taught in Japanese by SUGA and in many Udemy courses.

### Cited Findings
- **Pirani Arts** ([@piraniarts](https://www.youtube.com/@piraniarts), 6.39K subs), "Unreal Engine 5 vs Blender Eevee Next - Which Should You Use?" (2024-06-14, about 16.4K views): the same scene rendered in both (shaders, fog, camera, compositing), with a conclusion that weighs "Blender's versatility for modeling against Unreal's strengths as a game engine and its higher resource demands". — [YouTube](https://www.youtube.com/watch?v=6gtyxQJOuHw)
- A separate video, "Unreal 5 Lumen vs. Eevee Next Ray Tracing - An In-Depth Comparison", builds an identical scene in both. The creator was not verified. — [YouTube](https://www.youtube.com/watch?v=TR-wKiTZWEw)
- A 2024 comparison describes Blender 4.2 Eevee as raytraced while UE5 used Lumen. — [YouTube](https://www.youtube.com/watch?v=NBYrD-49PJs) (via search summary)
- **Dallas Drapeau** (2026-02-17): the "Unreal Engine look" = flat highlights, crushed blacks, plastic skin, oversaturated midtones, caused by UE's default ACES tonemapper. AgX is "preferred… in Blender, Nuke". He offers an AgX tonemapper for UE. — [YouTube](https://www.youtube.com/watch?v=ciCRiQmwTrs)
- **FR3NKD** packages an "Unreal Engine 5 look" as Blender compositor defaults (May 2025). — [Gumroad](https://fr3nkd.gumroad.com/p/unreal-engine-5-look-in-blender-free-project-file)
- **Poly Hammer**: UE MetaHuman → Blender with free and paid add-ons (2026-09-16). — [YouTube](https://www.youtube.com/watch?v=zMQnvucjEbY). **Extra 3d**: "Photoreal Metahumans In Blender" (2026-07-28), where the character is created in UE5 MetaHuman Creator, exported, and imported into Blender with working grooms. — [YouTube](https://www.youtube.com/watch?v=kaDtwG3JimM)
- **Blender Conference 2024** lab: real-time cinematics with EEVEE raytracing, including a USD export path to UE5. — [Blender Conference](https://conference.blender.org/2024/presentations/3851/)
- **Superhive** "Unreal Engine Master Class for Blender Artists": migrating Blender assets, materials, collisions, decals, Lumen lighting, cinematics. — [Superhive](https://superhivemarket.com/products/unreal-engine-master-class-for-blender-artists) (via search summary)
- **SUGA (JP)**: Blender scene → UE real-time fantasy world, using Megascans. — [note](https://note.com/gursoodesign/n/na5fe43705a94)
- **80.lv**, Sam Goldwater's "New Moon": a cinematic made in Blender plus UE5. — [80.lv](https://80.lv/articles/new-moon-creating-a-cinematic-short-film-with-blender-ue5/)
- **AI enhancement passes**:
  - Brandon Lerry, "The NEW Way To Use AI For 3D Artists" (2026-01-27, 194.8K views): "Unreal Engine clay render → AI texturing workflow for creating hyper-real, cinematic 3D renders", "Look To Motion Transfer", and a free Weavy workflow. — [YouTube](https://www.youtube.com/watch?v=YB5Jp9_WN78)
  - Mickmumpitz, "This new AI Render Engine is amazing!" (about 3 months ago, 74K): render 3D scenes with AI from a viewport playblast, locally and for free. — [YouTube](https://www.youtube.com/watch?v=Q2oVBVQNQ_U)
  - Arch Viz Artist, "3D to Final Image 2026 AI Workflow" (about 9 months ago, 45.6K; includes a ComfyUI workflow). — [YouTube](https://www.youtube.com/watch?v=elm00WQ03vw)
  - ComfyUI official, "Seedance Tutorial: Playblast to Final Render" (about 5 months ago). — [YouTube](https://www.youtube.com/watch?v=eb_i8Rpxh5U)
  - Render Reboot, "Increase REALISM OF 3D images with KREA AI" (about 2 months ago). — [YouTube](https://www.youtube.com/watch?v=7mS9zBlZewA)
- **Counter-positioning**: "No AI Here! We Built a CGI Battlefield in Blender – Full VFX Breakdown ft. Chris Moss" (LightArchitect, about 6 months ago) — [YouTube](https://www.youtube.com/watch?v=HB03x_AQO4c); Default Cube, "i made this video WITHOUT AI" — [channel listing](https://www.youtube.com/@DefaultCube)

### Inferences
- Among the creators researched, the established Blender educators (Gleb, Kaizen, CG Boost, Blender Guru) do **not** teach AI enhancement as part of their realism pipeline. AI passes are taught by a separate group of AI/UE-oriented creators, and some Blender creators publicly brand their work as "no AI". Recommending an AI pass to a Blender audience is therefore a stylistic and ethical choice, not a consensus best practice.
- "UE5-like" as a target is ambiguous. Some viewers mean Lumen-style GI plus a punchy post stack. Expert commentary (Drapeau) treats the default UE look as a flaw and points toward AgX and film-like tonemapping, which Blender already defaults to (Gleb chooses AgX).

### Gaps
- No 2025–2026 head-to-head Eevee (Blender 5.x) vs UE 5.6–5.8 comparison from a major Blender educator was found. The comparisons found date from 2024 (Eevee Next, Blender 4.2).
- No Japanese creator was found who explicitly teaches an "AI enhancement pass" for Blender renders.

---

## Q4. Who publishes complete scene breakdowns of a character or creature facing another in an environment (confrontation-type shot)?

### Takeaway
No creator was found who publishes a full breakdown of exactly a character-faces-creature confrontation shot in 2025–26. The closest current resources are Gleb Alexandrov's EEVEE lighting breakdown of an animated alien creature, the Sector Eight post-apocalyptic short film breakdown, CG Boost's cinematic trailer breakdown, Extra 3d's "Gauntlet of Gods" challenge breakdown, and ProductionCrate's dragon-and-castle cinematic tutorial. Older creature breakdowns include Kev Binge's Mind Flayer.

### Cited Findings
- **Gleb Alexandrov**, "REALISTIC Alien Animation - EEVEE Lighting & Rendering Breakdown" (2025-11-11, 37.3K views). Sculpted in ZBrush, textured in Mari, rigged and animated in Blender by DemNikoArt, then lit and rendered "all in EEVEE" by Gleb. — [YouTube](https://www.youtube.com/watch?v=P2HscUfyUPg)
- **CGI Checklist**, "I Made a Post-Apocalyptic Short Film in Blender (Full Breakdown) | Sector Eight" (2025-12-20, 179.7K views). Blender 4.5/5.0 with AE compositing and DaVinci grading. Assets: KitBash3D Warzone/Wreckage, Big Medium Small, Botaniq, VFX Grace animated animals, ActionVFX, EmberGen/LiquiGen. — [YouTube](https://www.youtube.com/watch?v=kDAnDeI0zmM)
- **CG Boost**, "How We Made a Cinematic Trailer in Blender" (2026-10-15): storyboard → camera → crash and secondary motion → environment → lighting → compositing. — [YouTube](https://www.youtube.com/watch?v=XTRGahRzIns)
- **Extra 3d**, "Gauntlet of Gods Challenge Render Breakdown Blender" (about 2 months ago; a Pwnisher community challenge). The shot's content was not verified. — [channel listing](https://www.youtube.com/@extra3d537)
- **ProductionCrate**, "How to Create Cinematic Scenes in Blender (Beginner Tutorial)" (about 7 months ago): uses a dragon model and a castle kit. — [YouTube search result](https://www.youtube.com/watch?v=QrjuEtUjdXU)
- **Jurrian Witmans**, "CG Tiger Breakdown | Blender Zbrush" (about 11 months ago, 35K). — [YouTube](https://www.youtube.com/watch?v=_2P_Y_Xgof8)
- **Kev Binge**, "Stranger Things Style Monster in Blender 3D Fully Explained - Mind Flayer" (about 5 years ago, 480K). — [YouTube](https://www.youtube.com/watch?v=deRt6Urn-cw)
- **CG Boost Academy** sells "Creature Forge" (a creature course by Zach Reinhardt; contents not verified). — [CG Boost Academy author page](https://academy.cgboost.com/courses/author/2086535) (via search summary)
- **80.lv** has a Lovecraft/Beowulf-inspired 3D scene guide where the creature was rigged in Blender and its materials matched to a dark environment (date not verified). — [80.lv](https://80.lv/articles/guide-how-to-make-a-3d-scene-inspired-by-beowulf-lovecraft)

### Inferences
- For a confrontation shot, the most transferable current references are Gleb's creature lighting breakdown (how to light a creature in EEVEE to read as real) combined with environment-lighting material (Gleb's monastery and sea-shore lessons, Kamiwada's environments) and cinematic staging (CG Boost storytelling course, Kaizen's camera rig).

### Gaps
- No tutorial was found that specifically breaks down two-subject staging (hero vs creature) with matching rim and key lighting in Blender 5.x. This looks like an open niche.

---

## Q5. Synthesis: which techniques do creators agree produce the biggest jump in perceived quality? (ranked)

### Takeaway
Ranked by how many independent creators emphasize each one and how strongly they frame it: (1) lighting design with atmosphere; (2) filmic tonemapping plus a grade; (3) a lens/camera imperfection pass; (4) subject and asset fidelity; (5) camera and cinematography; (6) render-quality settings and denoising; (7) optional AI enhancement, which is contested.

### Cited Findings
1. **Motivated lighting with a soft fill/bounce structure, plus atmospheric volume.** This is the most-repeated message.
   - Gleb: motivated light, falloff, exposure, fake GI. — [YouTube](https://www.youtube.com/watch?v=OCuABMuWKg0)
   - Kaizen: lighting is one of the three forces of realism; HDRI fill, area key with gobo, bounce planes, volume cube. — [YouTube](https://www.youtube.com/watch?v=0OVEJVbklV0)
   - Blender Guru, "Fundamentals of Lighting in Blender" — [channel](https://www.youtube.com/@blenderguru); CG Boost, "How to Light Almost Anything in Blender" — [channel](https://www.youtube.com/@cgboost)
   - Light rays (SouthernShotty) — [channel](https://www.youtube.com/@SouthernShotty); volumetric noise cleanup (Extra 3d) — [channel](https://www.youtube.com/@extra3d537); 木漏れ日 (カサハラCG) — [channel](https://www.youtube.com/@kasaharacg)
2. **Filmic view transform (AgX/ACES), EXR output, then a restrained grade.**
   - Gleb: AgX base contrast, S-curve, color boost. — [YouTube](https://www.youtube.com/watch?v=GUbL_gVU2cU)
   - Drapeau: tonemapping is the root of the "UE look". — [YouTube](https://www.youtube.com/watch?v=ciCRiQmwTrs)
   - Lane Wallace (ACES to Resolve) — [YouTube](https://www.youtube.com/watch?v=Hlm-e8YXoh0); CG Cookie on AgX hue skew — [YouTube](https://www.youtube.com/watch?v=bIYysN4KheI); Jacob Zirkle on Blender 5.2 color management — [YouTube](https://www.youtube.com/watch?v=vA8RW0EZq64)
   - JP: 木谷 修's compositor grading — [note](https://note.com/kitaniosam/n/neb41b052e7b9)
3. **Lens and camera imperfections in post**: glare/bloom with a high threshold, slight chromatic aberration, very low lens distortion, vignette, grain, flares.
   - Gleb — [YouTube](https://www.youtube.com/watch?v=GUbL_gVU2cU); Kaizen — [YouTube](https://www.youtube.com/watch?v=0OVEJVbklV0)
   - FR3NKD — [Gumroad](https://fr3nkd.gumroad.com/l/fymrgl); Extra 3d Cinematic Compositor — [YouTube](https://www.youtube.com/watch?v=0YDnUIDiO-E); CG Boost lens flares — [YouTube](https://www.youtube.com/watch?v=oWE0Sqcd99s)
   - Blender Fes JP — [recap](https://mononoco.com/creative/blender/fes-how-to-create-cinematic-picture)
4. **Subject and asset fidelity**: photoscans, Megascans/Fab, MetaHumans, bevels, decals, trim sheets, vegetation and damage add-ons.
   - Kaizen/KIRI — [YouTube](https://www.youtube.com/watch?v=0OVEJVbklV0); Extra 3d asset list — [YouTube](https://www.youtube.com/watch?v=AoGPxjgqVYE); Poly Hammer — [YouTube](https://www.youtube.com/watch?v=zMQnvucjEbY)
   - Josh Gambrell — [channel](https://www.youtube.com/@JoshGambrell); Default Cube decals — [channel](https://www.youtube.com/@DefaultCube)
   - Kamiwada (Botaniq, One Click Damage) — [YouTube](https://www.youtube.com/watch?v=0uMz-HwM6Mg); Sector Eight asset kits — [YouTube](https://www.youtube.com/watch?v=kDAnDeI0zmM)
5. **Camera and cinematography**: real-lens focal lengths, DOF, rigs, handheld motion, shot design.
   - Kaizen camera rig — [YouTube](https://www.youtube.com/watch?v=QFPbocBHuT0); CG Boost cinematic storytelling — [cgboost](https://cgboost.com/cinematic)
   - Ian Hubert handheld cameras — [channel](https://www.youtube.com/@IanHubert2); Extra 3d camera-controller add-on — [YouTube](https://www.youtube.com/watch?v=AoGPxjgqVYE)
6. **Render-quality settings and denoising**: Eevee shadows, raytracing, indirect light; DLSS and real-time denoisers in 5.x.
   - CG Boost — [YouTube](https://www.youtube.com/watch?v=RsCNKHSRk_s); Extra 3d DLSS test — [channel](https://www.youtube.com/@extra3d537); Polyfjord real-time denoiser — [channel](https://www.youtube.com/@Polyfjord)
7. **AI enhancement pass**: popular among AI/UE creators, absent from the mainstream Blender educators' realism recipes, and in some places explicitly rejected.
   - Brandon Lerry — [YouTube](https://www.youtube.com/watch?v=YB5Jp9_WN78); Mickmumpitz — [YouTube](https://www.youtube.com/watch?v=Q2oVBVQNQ_U); "No AI Here!" — [YouTube](https://www.youtube.com/watch?v=HB03x_AQO4c)

### Inferences
- This ranking is my synthesis of how often, and how centrally, the sources above stress each item. It is not a poll or a measured A/B study. Items 1–3 appear in almost every recipe and are cheap to apply to an existing scene, which is why the creators frame them as the "biggest jump". Item 4 often matters most for close-ups (e.g., a creature's face) but costs more.
- In Blender 5.x, items 2–3 can be applied non-destructively in the compositor (and in 5.3's new Effects tab) or in Resolve. Rendering EXR keeps both paths open.

### Gaps
- No quantitative study (e.g., viewer ratings) comparing the impact of these techniques was found.
- Whether Blender 5.3's Effects tab includes bloom, flare, grain, CA and vignette presets that would make third-party "cinematic compositor" add-ons redundant was not verified.
