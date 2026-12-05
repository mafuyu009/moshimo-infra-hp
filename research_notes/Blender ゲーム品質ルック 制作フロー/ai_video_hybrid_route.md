# AI video and hybrid (Blender + AI video) routes for an "oriental fantasy" cinematic Reel, as of December 2026

Research date: 2026-12-05. Every price and spec below is dated. Most pages were read on 2026-12-05 through Firecrawl, because the session's direct fetcher could not reach higgsfield.ai and some vendor blogs. Many secondary sources (vendor blogs, SEO pages) disagree with each other, and conflicts are flagged where they occur. Prefer the primary sources: Higgsfield pricing page and blog, Kuaishou IR release, Google AI Studio docs, Runway pricing page, TechCrunch on Instagram.

---

## 1. Pure AI route (B): which models and tools creators use in late 2026, the typical workflow, and the cost, length, resolution and 9:16 support of each

### Takeaway
By December 2026, the high end of AI cinematic video is led by **Seedance 2.5** (ByteDance) and **Kling 4.0** (Kuaishou). Both generate up to 30 s in one pass with native audio and heavy reference input. Creators usually reach them through aggregators such as **Higgsfield**, whose camera/look layer is **Cinema Studio 4.0**, or Runway. Google moved its API from Veo 3.1 to **Gemini Omni Flash**, and OpenAI's Sora API was reportedly shut down. The usual workflow is still stills first, then motion: generate keyframes in an image model (Nano Banana Pro/2, GPT Image, Seedream 5, Midjourney), run image/reference-to-video with first/last-frame or keyframe control, then upscale and edit. A 15 s, 1080p, 9:16 take costs about US$3–12 per attempt depending on the model, and creators discard most attempts.

### Cited Findings

**Higgsfield (the aggregator the reference creator credits), from the official pricing page read 2026-12-05**
- Plans, billed annually: **Starter $19/mo for 270 credits/mo**; **Plus $30/mo (list $59) for 1,200 credits/mo**; **Ultra $45/mo (list $129) for 3,000 credits/mo**. A Free tier exists. The comparison table has a "Commercial use" row, and third-party pages say Free excludes commercial use. — [Higgsfield pricing](https://higgsfield.ai/pricing); free-tier claim from [Voyager](https://voyager.so/blog/higgsfield-pricing)
- Per-model video credit costs (official table, 2026-12-05):
  - Seedance 2.5: **35 credits/5 s at 720p**, **80 credits/5 s at 1080p**
  - Kling 4.0: **12.5 credits/5 s at 720p**, **18.75 credits/5 s at 1080p**; Kling 4.0 Flash 720p: 7.5 credits/5 s
  - Kling 3.0: ~7 (720p), ~8 (1080p), ~30 (4K) credits/5 s
  - Kling Omni 3 First/Last-Frame: ~5–6 credits/5 s; Kling 3.0 Motion Control: ~7–12 credits/5 s
  - Google Veo 3.1: ~40 credits/4 s (720p or 1080p); Veo 3.1 Fast: ~16 credits/4 s
  - Wan 3.0: 3.75–15 credits/5 s; Wan 3.0 Prime: 6.25–27.5 credits/5 s
  - MiniMax Hailuo 2.3: ~6–10 credits/6 s
  - Seedance 2.0: ~22 (720p), ~60 (1080p), ~110 (4K) credits/5 s
  - Higgsfield's own models (DoP, Genjutsu) are also listed.
  - [Higgsfield pricing](https://higgsfield.ai/pricing)
- Image models on the same credits: Nano Banana Pro 2 credits/image (4 at 4K); GPT Image 2.6 1.75; Seedream 5.0 Pro 2.5; FLUX.2 Pro 1. — [Higgsfield pricing](https://higgsfield.ai/pricing)
- "Unlimited models and Free Generations on plans are accessible only via higgsfield.ai and are not accessible on MCP/CLI, Canvas or Supercomputer." The Blender plugin therefore always consumes credits. — [Higgsfield pricing](https://higgsfield.ai/pricing); same point in [Digital Production, 2026-09-23](https://digitalproduction.com/2026/09/23/higgsfield-brings-ai-generation-into-blender-oh-goodey/)
- The page showed a promotional "up to 100% cashback on Seedance 2.5" banner and "Seedance 2.5 Unlimited 30 days" on 2026-12-05. A Higgsfield blog post instead says "Unlimited access now runs 33 days on Seedance 2.5". **These conflict, and the promotional terms are unclear.** — [Higgsfield pricing](https://higgsfield.ai/pricing); [Higgsfield blog: Seedance 2.5](https://higgsfield.ai/blog/seedance-2-5-on-higgsfield-2026)
- Third-party Higgsfield plan figures conflict, for example Starter at $15 for 200 credits and Plus at $49 for 1,000 credits. Use the official page. — [imagine.art](https://www.imagine.art/insights/higgsfield-ai-pricing); [whizi.io](https://whizi.io/resources/higgsfield-pricing/)

**Seedance 2.5 (ByteDance), as offered on Higgsfield**
- Clips up to **30 s**. Native generation at **480p / 720p / 1080p / 4K**. Any aspect ratio **from 9:16 to 21:9**. Audio (ambience, foley, score) is generated in the same pass.
- **Up to 50 reference images/clips** per generation. **Region edit** fixes one object or face without re-rendering the clip. Also available: shot re-generate; Extend / Transition / Reverse; "Draw to Video"; Seedance motion control (camera path plus subject movement); R2V motion guidance from a reference clip; a web 3D scene builder; selectors for era, genre, lighting, lens, physics and emotion.
- Higgsfield claims "~20% better" prompt adherence than Seedance 2.0.
- Prices "verified in November 2026" at $49 per 1,000 credits: 10 s at 480p = 30 credits ($1.47); 720p = 70 ($3.43); **1080p = 160 ($7.84)**; 4K = 280 ($13.72).
- [Higgsfield blog: Seedance 2.5 on Higgsfield in 2026](https://higgsfield.ai/blog/seedance-2-5-on-higgsfield-2026)
- Launch dates come only from secondary sources: ByteDance launch 2026-07-31, on Higgsfield 2026-08-06. 4K is disputed: one source says 1080p plus a separate upscale, another says 4K outside the US since 2026-11-11. Higgsfield's own blog now says native 4K. — search summary of [professionalstoolkit](https://professionalstoolkit.com/articles/higgsfield-seedance-2), [dreamini.ai](https://dreamini.ai/cinema-studio-4-vs-seedance-2-5/), [Higgsfield blog](https://higgsfield.ai/blog/seedance-2-5-on-higgsfield-2026)

**Higgsfield Cinema Studio 4.0** (secondary sources only; I did not read an official page)
- It is a filmmaking workspace, not a model. It runs on Seedance 2.5 with a "Director's Panel", up to 50 references, clips up to 30 s, an emotion wheel, era selection, 4 editing-pace modes and 30+ camera-movement presets.
- **Release date conflicts:** most sources give 2026-08-12, one gives 2026-10-28.
- [vibepaper.io](https://vibepaper.io/articles/higgsfield-cinema-studio-4-director-guide); [aliteq.com](https://aliteq.com/higgsfield-cinema-studio); [dreamini.ai](https://dreamini.ai/cinema-studio-4-vs-seedance-2-5/)

**Kling 4.0 (Kuaishou), from the official press release dated 2026-10-16**
- Officially launched **2026-10-15**.
- **Native single-pass generation up to 30 s.** "Steadier large-scale motion" in high-speed action and complex camera moves (tracking, orbit). Up to **10-bit HDR**. It "will also support 4K, 1080p and the 21:9 ultrawide format". Prompts up to **8,000 tokens**.
- **Omni Reference:** up to **15 references** (up to 10 images, 5 videos, 7 subjects) and **up to 10 keyframes**. Accepted image references include "subject images, **three-view character sheets**, grid images, storyboards and **wireframes**". Video references can supply performance, action, camera movement and pacing. "**White-model videos and depth-map videos can also be used as references**."
- Video extension "will soon support" multiple extensions up to 2 min. Integrated with Kling MCP and CLI.
- [Kuaishou IR press release](https://ir.kuaishou.com/node/11766/pdf)
- Third-party API prices conflict: $0.157/s (720p), $0.235/s (1080p), $0.549/s (4K) per [innfactory.ai](https://innfactory.ai/en/ai-models/kuaishou-kling/), versus $0.2125/s (1080p) and $0.495/s (4K) per [kie.ai](https://kie.ai/kling-4-0). The SandBase catalog lists Kling V4 T2V/I2V/R2V at $1.18 per run, released 2026-10-21. — [SandBase blog](https://blog.sandbase.ai/kling-4-0-launch-what-shipped-2026/)
- Kling's own subscription reportedly starts at $6.99 for the first month, then $8.80/mo, and the free plan excludes 1080p/4K. These are unverified third-party claims. — [aitoolanalysis](https://aitoolanalysis.com/kling-ai-complete-guide/); [framesurfer](https://framesurfer.com/blogs/kling-ai-pricing)

**Runway, from the official pricing page read 2026-12-05**
- Plans billed annually: **Standard $12/mo for 625 credits** ("52 s of Gen-4.5"); **Pro $28/mo for 2,250 credits**; **Max $76/mo for 9,500 credits**, which rolls over one month and includes "HDR, ProRes, image sequences".
- Paid plans have no watermark and 4K upscaling. Pro and Max add "Unlimited 4K video upscaling" and a Topaz upscale.
- Per-model costs: **Gen-4.5 60 credits/5 s (12 credits/s)**; **Aleph 2.0 140 credits/5 s**; **Kling 4.0 at 1080p 118 credits/5 s**; Seedance 2.0 Pro at 1080p 160 credits/4 s; Nano Banana Pro 2K 20 credits/image. Runway's model menu also shows Seedance 2.5.
- [Runway pricing](https://runwayml.com/pricing)
- Secondary sources say Gen-4.5 makes 2–10 s at 720p and Aleph 2.0 edits clips up to 30 s at 1080p. The API sells credits at $0.01 each, so Gen-4.5 is $0.12/s and Aleph is $0.28/s. — [eesel.ai](https://www.eesel.ai/blog/runway-ai-pricing); [techbloat](https://www.techbloat.com/runway-gen-4-5-or-aleph-2-0-best-fit-for-each-video-task.html)

**Google**
- "The Veo 3.1 Preview in the Gemini API has been shut down" on **2026-10-22**. Developers are told to migrate to **Gemini Omni Flash** (`gemini-omni-1.2-flash`) or to GA Veo on the Gemini Enterprise Agent Platform. — [Google AI Studio: Video generation](https://ai.google.dev/gemini-api/docs/video)
- Gemini Omni 1.2 Flash makes **3–15 s** with native audio and supports multi-turn conversational editing. Effective price is **~$0.07/s at 720p**, ~$0.104/s at 1080p "with upsampling" and ~$0.209/s at 4K "with upsampling". From 2026-12-03, Omni 1.1 requests route to 1.2. — [Gemini API pricing](https://ai.google.dev/gemini-api/docs/pricing)
- Veo 3.1 is still sold through Higgsfield (~40 credits/4 s at 1080p), per [Higgsfield pricing](https://higgsfield.ai/pricing). Earlier Veo 3.1 API rates of $0.40/s Standard and $0.10–0.30/s Fast come from secondary sources, and one source claims $0.75/s. — [benchlm.ai](https://benchlm.ai/media-pricing/veo); [veo3gen.app](https://www.veo3gen.app/blog/veo-3-1-pricing-plans)

**Others**
- **Sora:** a comparison table says the Sora 2 API was shut down on 2026-09-24. This is a single secondary source. — [wavespeed.ai](https://wavespeed.ai/blog/posts/ai-video-generation-models-2026/)
- **Wan (Alibaba):** several secondary sources say Wan 3.0 is closed and API-only, with no weights on Hugging Face, GitHub or ModelScope as of Aug–Oct 2026. Wan 2.2 (Apache 2.0, 2025) is the newest open-weight Wan, and claims of an open Wan 3.0 are weakly sourced. — [Versely](https://www.versely.studio/blog/wan-3-0-open-weights-unconfirmed); [morphic.com](https://morphic.com/resources/models/wan-3-0); [atlascloud](https://www.atlascloud.ai/blog/tips/is-wan-3.0-open-source)
- **LTX:** Lightricks released LTX-2.3 in March 2026 with a desktop editor that runs locally. — [Wikipedia: LTX-2](https://en.wikipedia.org/wiki/LTX-2)

**Typical stills-first workflow (secondary sources)**
- Creators generate start and end frames in Nano Banana Pro, then interpolate with Seedance or Kling. — [techtutorzone (Dom the AI Tutor)](https://techtutorzone.com/ai-filmmaking-workflow-seedance-2-0-kling-3-0-nano-banana-2/)
- A June 2026 capability map rates "Kling 3.0 = best subject consistency for keyframes". — [primores.org](https://primores.org/wiki/tools/ai-video-production-stack/)
- Midjourney V7 is described as the look-development step before video. — [boldlywithai](https://www.boldlywithai.com/blog/ai-filmmaking-workflow-2026)
- An official Seedance 2.5 example prompt shows the house style. It uses labelled blocks (SCENE / ACTION with second-by-second timing / CAMERA / OPTICS / LIGHT & GRADE / PHYSICS / AUDIO / NO-IP) and `@Image 1`-style role assignment. — [Higgsfield blog](https://higgsfield.ai/blog/seedance-2-5-on-higgsfield-2026)

### Inferences
- **Cost per 15 s take at 1080p 9:16 on Higgsfield, from 2026-12-05 list rates:**
  - Seedance 2.5: 240 credits, about $11.8 at $49/1k or about $6 at the Plus-annual effective rate of $30/1.2k.
  - Kling 4.0: about 56 credits, roughly $1.4–2.8.
  - Veo 3.1 (4 s units): about 150 credits.
  - Seedance 2.5 costs about 4x Kling 4.0 per second on Higgsfield, so a reasonable split is to explore on Kling 4.0 (or Seedance at 480p/720p) and use Seedance 2.5 at 1080p/4K only for final takes.
- With a 1:3–1:4 keep rate (see Q3), a finished 15 s reel of 3–5 shots plausibly needs 1,000–2,000 Higgsfield credits. That is a Plus or Ultra month, or a few thousand yen to about ¥15k.
- The reference reel (about 15 s, credited to Higgsfield) fits a single Seedance 2.5 or Kling 4.0 generation, or a short sequence of them. I could not confirm which model @bywind_art actually used.

### Gaps
- I could not reach the reference creator's per-reel model or settings. No page about @bywind_art was found.
- The official Kling subscription page and the ByteDance Dreamina/CapCut Seedance 2.5 pricing pages were not read. Japan-specific availability and yen pricing of Dreamina are unknown.
- Midjourney video, Luma Ray, and MiniMax Hailuo/H3 status in late 2026 were not found in any reliable source. Hailuo 2.3 still appears on Higgsfield's price list.
- A secondary summary claimed an Artificial Analysis video leaderboard snapshot dated 2026-11-13 ranked Wan 3.0 first, with Utopai X and MiniMax H3 close behind. A guide updated 2026-11-16 reportedly named Seedance 2.5 and Kling 4.0 the best all-rounders and Veo 3.1 the best for short polished 8 s shots. I could not verify either against the primary pages.

---

## 2. Consistency: keeping the same person and the same Kirin across shots, and common failure modes

### Takeaway
Consistency now comes mostly from **reference inputs, not prompt text**:
- Seedance 2.5 takes up to 50 references.
- Kling 4.0 Omni Reference takes 15 references, including three-view character sheets.
- Higgsfield Soul ID trains a character identity.
- In the open stack, LoRAs and Wan VACE reference-to-video fill the same role.

The practical recipe has four parts: a clean turnaround or "model sheet" for each character and creature, role-tagged references (`@Image1 = …`), short appearance-free prompts, and region edits or re-rolls on single shots. Anatomy (limbs, extra or detached parts), left/right mirroring and fine details remain the main failure points. These matter most for a quadruped with a horn seen from behind.

### Cited Findings
- Seedance 2.5: "Reference a face once and it holds identity, wardrobe, and lighting through every shot". References should be uploaded first, before the prompt. Region edit fixes "a face that drifted in one frame" without re-rendering. — [Higgsfield blog](https://higgsfield.ai/blog/seedance-2-5-on-higgsfield-2026) (vendor claim)
- Kling 4.0 Omni Reference accepts "three-view character sheets, grid images, storyboards and wireframes" and up to 7 "subjects". — [Kuaishou IR](https://ir.kuaishou.com/node/11766/pdf)
- Higgsfield's in-house tools include "Soul ID for a trained character identity that carries across generations". — [Higgsfield blog](https://higgsfield.ai/blog/seedance-2-5-on-higgsfield-2026)
- Seedance 2.0 practice guide in Japanese (2026-03-11):
  - Low resolution, strong filters or mixed lighting in references carry straight into drift in the output.
  - Use high-resolution images with clear identity markers and avoid extreme shadows.
  - Assign roles explicitly with @mentions rather than "use the image".
  - [生成AIビジネス活用研究所](https://gai.workstyle-evolution.co.jp/2026/03/11/seedance2-character-consistency-guide/)
- "The prompt says place, action and camera. Never appearance." Two to four references are usually enough, at minimum a clear front view and a side profile. — [DEV Community (ref_vid)](https://dev.to/ref_vid/how-to-keep-the-same-character-across-ai-video-clips-with-reference-images-kling-30-omni-minimax-187f); [wavespeed.ai guide](https://wavespeed.ai/blog/ai-guides/keep-the-same-character-across-ai-video-shots/)
- Kling 3.0 guide: write a master character description, paste it as an identical block in every shot, add references and use negative prompts against face, hair and costume changes. — [Atlas Cloud](https://www.atlascloud.ai/blog/guides/how-to-use-kling-3.0-for-character-consistency)
- A Blender + Seedance 2.5 case study gave every shot the same single "設定画" (model sheet) for the rider and for the motorbike. That produced "6つのショットで同じ人物・同じバイク" (the same person and bike across six shots). — [TKVRPG on note, 2026-09-19](https://note.com/tkvrpg/n/nfa791c421336)
- Nano Banana Pro was reported to help "maintain creature consistency" across keyframes in a creature film. Midjourney's reference parameter "can soften fine details". — search summary of [higgsfield.ai consistent-characters blog](https://higgsfield.ai/blog/tools-for-consistent-ai-characters) and [flick.art](https://flick.art/blog/img2img-consistent-character) (secondary, vendor)

**Failure modes**
- **Left/right mirroring.** Even with a Blender previz driving camera and layout, Seedance 2.5 generated the bike mirrored. The fix was "MIRRORING IS FORBIDDEN" in caps at the top of the prompt plus naming where the front and rear wheels sit on screen. That one shot took **8 regenerations**. — [TKVRPG, 2026-09-19](https://note.com/tkvrpg/n/nfa791c421336)
- **Camera intent not inherited.** A tracking camera in the previz became a locked-off camera with the subject passing through: "カメラの「位置」は継承されるのに、「意図」は継承されない" (the camera's position is inherited, but not its intent). — [TKVRPG](https://note.com/tkvrpg/n/nfa791c421336)
- **IP filter refusals.** A neon-skyline overhead shot was refused with `ip_detected`, which the author read as resemblance to a famous film. Reframing the opening as a close-up got it through. — [TKVRPG](https://note.com/tkvrpg/n/nfa791c421336)
- **No anatomy model.** "Video models learn what footage looks like, not how a body works. They have no skeleton, joint limits or gravity". Fast moves, crossing limbs and spins fail, and errors compound frame to frame. — [Soundverse](https://www.soundverse.ai/blog/article/why-ai-video-generators-struggle-human-motion)
- **Limbs in orbits.** "Limb detachment" and "limb duplication" happen during rotations, and the probability rises as the camera nears the 180° rear view. — [hailuoai.video knowledge page](https://hailuoai.video/knowledge/fix-mascot-limb-artifacts-ai-360-pans) (vendor, anecdotal)
- **Crowded frames.** More visible elements mean more errors: faces change, bodies merge, objects pop in and out. — [PCWorld](https://www.pcworld.com/article/3057497/why-your-ai-videos-look-distorted-and-5-fixes-that-actually-work.html)
- **Animals.** "Unnatural limb stiffness or delayed follow-through" breaks the illusion. — [Kapwing](https://www.kapwing.com/resources/best-ai-video-models-for-realistic-animals/)
- **Headcount control.** A Higgsfield creator prompt spells out numbered rules for how many figures may appear ("SIX ninjas and ONLY six… Never a seventh figure… no duplicates"). This shows that extra or duplicated figures are a known failure. — [adilinthewild on Higgsfield](https://higgsfield.ai/@adilinthewild/blogs/this-blender-higgsfield-ai-workflow-changes-how-you-make-ai-video)
- **Local open-model artifacts (Wan VACE + Blender depth).** Round shapes can come out square. Flat floors "stick to the screen". Clips longer than 5 s can drift in colour. Very fast camera moves smear. — [arasarkan/blender-wan-6gb README, 2026-11-20](https://github.com/arasarkan/blender-wan-6gb)

### Inferences
- For a Kirin, the high-risk elements are:
  - the **horn** (count, position and shape across frames)
  - **four legs plus hooves** in motion
  - **flames or mane** (often the Japanese kirin's mane or flame motif)
  - **scales**
  - orbit shots that pass the creature's rear
- Mitigations that follow from the sources:
  - Supply a Kirin three-view or turnaround sheet as a reference (Kling 4.0 accepts these explicitly).
  - Keep the Kirin mostly still or slowly moving for the "facing each other" beat.
  - Avoid full 360° orbits.
  - State the horn count and placement in caps in the prompt, as with the mirroring fix.
  - Use region edit (Seedance 2.5) on frames where the horn morphs.
- A Blender-rendered turnaround of a Blender Kirin model makes an ideal reference sheet: exact, repeatable, and owned. That is the strongest argument for keeping the Kirin as a Blender asset even on a mostly-AI route.

### Gaps
- No benchmark or systematic study specifically measures horn or quadruped-leg failure rates in Seedance 2.5 or Kling 4.0.
- I found no LoRA-based creature consistency tutorial for Wan 2.2 in this pass.
- No measurements of how well Higgsfield Soul ID works on non-human creatures.

---

## 3. Hybrid route (C): Blender layout, camera or characters driving AI video. Real case studies, tools and quality reached

### Takeaway
The hybrid route went mainstream in autumn 2026. **Higgsfield released an official Blender add-on (Blender 5.1+) with an MCP "Bridge"** (released August 2026, reviewed by Digital Production on 2026-09-23). Creators now block scenes in Blender with grey or colour-coded proxies, render a viewport video, and feed it to **Seedance 2.5 as a video reference (video-to-video)**, with character and location images "dressing" the shot. Camera path and timing transfer well. Camera intent, handedness and fine choreography do not always transfer.

Other hybrid options:
- **Kling 4.0** officially accepts white-model (clay) and depth-map videos as references.
- **Runway Aleph 2.0** restyles or relights existing footage.
- The **local/open** route (Blender exact depth to Wan 2.1/2.2 VACE in ComfyUI) gives free, controllable but low-resolution (832×480) output on consumer GPUs.

### Cited Findings

**Higgsfield for Blender (official) and press coverage**
- Seven tools:
  - **Scene Builder:** editable geometry, layout and light that "can also feed directly into a Video generation".
  - **3D Model:** mesh with quads, UVs and PBR materials; the model list names Meshy 5.
  - **Character Animation:** rig plus keyframes on standard Blender bones.
  - **Image**
  - **Video:** "Generate video from your viewport with Seedance 2.5".
  - **Camera:** handheld motion captured by physically moving your phone.
  - **Asset**
- Requirements: Blender 5.1+ on Windows/macOS, cloud inference, existing Higgsfield credits.
- Bridge MCP URL `https://bridge.higgsfield.ai/mcp` lets Claude or other agents build blockouts in the open scene.
- [Higgsfield blog: Higgsfield for Blender](https://higgsfield.ai/blog/higgsfield-blender-plugin)
- Digital Production (2026-09-23) offers a critique:
  - "A finished video exposes no scene graph, animation curves, light rig or object history. Precise revisions usually mean another generation… A generated clip can mainly be accepted, rejected or regenerated."
  - The add-on is "strongest when its output quickly becomes something Blender already knows how to edit".
  - Unlimited plans don't apply to integrations.
  - [Digital Production](https://digitalproduction.com/2026/09/23/higgsfield-brings-ai-generation-into-blender-oh-goodey/)
- Release date: a Japanese weekly digest dated 2026-08-23 lists the "Higgsfield Blender Plugin", and a secondary source gives a release of 2026-08-21. — [CHIHIRO note digest No.159](https://note.com/chihirodesign/n/nce6f84259c60); search summary of [vibeops.one](https://vibeops.one/2026/10/06/from-polygon-scene-to-ai-video-a-blender-higgsfield-workflow-ill-test-soon/)
- Higgsfield's own framing on X: "Lock your camera path, actors and timing in Blender with the Higgsfield plugin, before spending a single credit." — [Higgsfield on X](https://x.com/higgsfield_ai/status/2095141451583963229)

**Case study 1: TKVRPG, "Claude x Blender x Higgsfield x Seedance 2.5" (Japanese, note, 2026-09-19)**
- Output: a 30 s, 6-shot motorbike chase, "全編AI生成" (fully AI-generated), with BGM from Suno. Engine and tyre sounds were generated natively in the video pass.
- Process:
  - Claude (Opus 5) drove Blender to build a ~900-box colour-coded greybox, 6 cameras with one main move per shot, and renders.
  - Claude then called the Higgsfield CLI to send each previz plus model sheets (made in GPT Image 2.5) to Seedance 2.5 as a "参照動画" (reference video).
- Result: previz and final frames match in camera work. "カメラワークの試行錯誤はBlender側で無料でできる" (camera trial-and-error happens for free in Blender). One slide shot was re-blocked three times in Blender but generated once.
- **Cost:** **537 credits ≈ ¥4,200**, **22 generations, 6 kept (6/22)**. The no-rework theoretical cost was 363 credits, so actual was +48%. Most of the overrun came from the author changing specs mid-way (hairstyle, final shot changed three times).
- **Time:** about **1 day from environment setup to finish**, the author's first time.
- Problems: mirroring (8 retries), camera intent lost, `ip_detected` refusal (see Q2).
- Verdict: "映像制作の知識がある人ほど強い" (the more filmmaking knowledge you have, the stronger the method). It is "AIに丸投げするより圧倒的に速く、思った通りのものが出ます" (far faster than handing everything to the AI, and you get what you intended). Blender scenes and model sheets are reusable.
- [TKVRPG on note](https://note.com/tkvrpg/n/nfa791c421336)

**Case study 2: @adilinthewild, Higgsfield-hosted tutorial (undated, autumn 2026), "Torii Tunnel One-Take"**
- A 30 s one-take previz in Blender built by Claude through the Bridge, rendered as an MPEG-4 viewport render at **1920×1080, 24 fps**, then sent with character and location images.
- The prompt declares "@Video 1 = the previz (30s, 720 frames, frame-aligned)… defines the ENTIRE camera path… Nothing else is inherited" and "CAMERA — strictly follow… 1:1… Any deviation from the path = failure."
- **The proxy character is a colour-coded monolith: RED face = direction he faces, BLACK = back, GREEN = sides/top.** This tells the model which way the character faces.
- Uses a **vermilion torii tunnel location reference**, which shows Japanese shrine iconography being dressed onto Blender greyboxes.
- Five use cases are shown: one-take, dialogue, camera moves, hypermotion ad, car commercial.
- [adilinthewild on Higgsfield](https://higgsfield.ai/@adilinthewild/blogs/this-blender-higgsfield-ai-workflow-changes-how-you-make-ai-video)
- A second Higgsfield-hosted guide by @thomas_lundstrom covers the same Claude-to-Blender blockout to Seedance 2.5 loop. Its setup is written for Apple Silicon Macs, while other sources say Windows and macOS. — [thomas_lundstrom on Higgsfield](https://higgsfield.ai/@thomas_lundstrom/blogs/how-i-direct-ai-video-in-blender-with-seedance-2-5-free-setup-every-prompt-and-asset)

**Case study 3: local/open, Blender exact depth to Wan 2.1 VACE 1.3B (GitHub, updated 2026-11-20)**
- "Turn a gray Blender blockout into an AI video that follows your exact camera move, on a 6 GB laptop GPU".
- Depth is rendered from Blender geometry, not estimated, so it is "exact and stays stable from frame to frame".
- Wan runs at its native **16 fps**, then RIFE interpolates to 24 fps. Clips over 5 s use `WanContextWindowsManual`. Only core ComfyUI nodes are needed, plus about 11 GB of models.
- Performance at **832×480** on an RTX 4050 (6 GB): **5 s takes about 15 min**; 10 s takes about 45 min (estimated).
- Tips:
  - "Silhouettes matter more than detail."
  - Scatter objects on flat floors.
  - Use `--depth-curve inverse` for close-ups and interiors.
  - Keep shots ≤5 s.
  - State "round" in the prompt.
- License: MIT for the tool, Apache 2.0 for Wan 2.1.
- [arasarkan/blender-wan-6gb](https://github.com/arasarkan/blender-wan-6gb)
- A Blender/Unreal previz repo uses Wan 2.2 VACE with depth plus pose. Depth alone keeps layout, while depth plus skeleton also keeps the character's stance. — [mcanozkulekci/blender-unreal-comfyui-workflows](https://github.com/mcanozkulekci/blender-unreal-comfyui-workflows) (community, not verified in depth)
- Official ComfyUI docs provide Wan2.1 VACE templates for depth-control video and reference-to-video. — [ComfyUI docs: Wan VACE](https://docs.comfy.org/tutorials/video/wan/vace)

**Other hybrid hooks**
- Kling 4.0 accepts "**white-model videos and depth-map videos**" plus wireframes and storyboards as references. — [Kuaishou IR](https://ir.kuaishou.com/node/11766/pdf)
- Higgsfield lists Kling 2.6 and 3.0 Motion Control (~5–12 credits/5 s) and Seedance 2.5 motion control and R2V motion guidance. — [Higgsfield pricing](https://higgsfield.ai/pricing); [Higgsfield blog](https://higgsfield.ai/blog/seedance-2-5-on-higgsfield-2026)
- Runway Aleph 2.0 is a video-to-video editing model for restyling, relighting and adding or removing elements, at 140 credits/5 s. — [Runway pricing](https://runwayml.com/pricing); [Runway product](https://runway.com/product)
- Gemini Omni Flash offers "conversational video editing" across turns, which could be used to iterate on an existing clip. — [Google AI Studio video docs](https://ai.google.dev/gemini-api/docs/video)
- Using AI to create Blender assets: the Higgsfield add-on's 3D Model tab (Meshy 5) and Image tab can create meshes or texture planes in-scene. Digital Production cautions that "production friendly" topology "remains a vendor claim until tested". — [Higgsfield blog](https://higgsfield.ai/blog/higgsfield-blender-plugin); [Digital Production](https://digitalproduction.com/2026/09/23/higgsfield-brings-ai-generation-into-blender-oh-goodey/)

### Inferences
- For "one person and a Kirin facing each other in front of a fantastical shrine", the strongest hybrid recipe found is:
  1. Block the shrine, Kirin proxy, person proxy and camera in Blender. Use colour-coded facing proxies, or ideally the real Blender Kirin in clay or with basic materials.
  2. Render a viewport video at 1080p/24 fps, 9:16.
  3. Generate in Seedance 2.5 (Higgsfield add-on or Cinema Studio) or Kling 4.0 Omni Reference. Pass the previz as the motion/layout video, plus a Kirin turnaround, a person model sheet and a shrine concept still.
- This removes "camera gacha" (re-rolling until the camera comes out right). Look, anatomy and handedness remain probabilistic.
- The local Wan VACE route is useful for free layout tests. At 832×480 it is far below the reference reel's polish, so it suits previz and style exploration rather than finals (my inference from the specs).
- Feeding a proper Blender Kirin render (not a box) gives the model shape and silhouette information that a depth pass alone doesn't, such as horn position, which should reduce horn and limb morphing. This is my inference and is untested in the sources.

### Gaps
- No case study was found of a quadruped or creature (rather than humans or vehicles) driven by a Blender previz into Seedance 2.5 or Kling 4.0.
- No 80.lv article on this specific workflow was found.
- No YouTube breakdowns from PJ Ace, Curious Refuge, Mickmumpitz, Theoretically Media or Tao Prompts were retrieved in this pass. A YouTube review of Cinema Studio 4.0 exists but was not read: [YouTube](https://www.youtube.com/watch?v=T4NxZguv2dg).
- Unknown whether Higgsfield's Blender Video tab exposes any model other than Seedance 2.5. Its docs list only Seedance 2.5 for video.

---

## 4. Quality and control tradeoffs: what AI does better and worse than Blender

### Takeaway
AI wins on time to photoreal, atmosphere, native sound, and the "free" complexity of surfaces such as fur, snow and haze. It also wins on cost per finished second: a 30 s, 6-shot piece took one day and about ¥4,200. Blender wins on everything that needs exactness or later edits: exact choreography and handedness, camera intent, multi-shot continuity, revision of a single element, resolution and temporal stability for long takes, and owning a reusable asset. The hybrid route moves camera and layout into Blender's "won" column while keeping AI's look.

### Cited Findings
- **Editability:** a generated clip "can mainly be accepted, rejected or regenerated". By contrast, "a mesh can be repaired, a keyframe moved and a scene relit". — [Digital Production](https://digitalproduction.com/2026/09/23/higgsfield-brings-ai-generation-into-blender-oh-goodey/)
- **Speed and cost:** about 1 day and ¥4,200 for a 30 s, 6-shot, fully AI-rendered piece with a Blender previz. — [TKVRPG](https://note.com/tkvrpg/n/nfa791c421336)
- **Iteration cost:** a 6/22 keep rate, and actual credits 48% over the no-rework baseline. — [TKVRPG](https://note.com/tkvrpg/n/nfa791c421336)
- **Partial control transfer:** camera position transfers, but camera intent and handedness do not reliably transfer. — [TKVRPG](https://note.com/tkvrpg/n/nfa791c421336)
- **Vendor claims of improved control in Seedance 2.5:** a shot "that used to take three or four full regenerations… now takes one base generation plus a region edit". — [Higgsfield blog](https://higgsfield.ai/blog/seedance-2-5-on-higgsfield-2026) (vendor claim)
- **Motion stability:** Kling 4.0 claims "steadier large-scale motion" and up to 10-bit HDR "leaving more room for color grading in post-production". — [Kuaishou IR](https://ir.kuaishou.com/node/11766/pdf) (vendor claim)
- **Resolution:**
  - Seedance 2.5 native up to 4K. — [Higgsfield blog](https://higgsfield.ai/blog/seedance-2-5-on-higgsfield-2026)
  - Gemini Omni 1080p/4K are "with upsampling". — [Gemini pricing](https://ai.google.dev/gemini-api/docs/pricing)
  - Local Wan VACE 1.3B is 832×480 at 16 fps native. — [blender-wan-6gb](https://github.com/arasarkan/blender-wan-6gb)
  - Runway Max offers "HDR, ProRes, image sequences" outputs. — [Runway pricing](https://runwayml.com/pricing)
- **Temporal drift on long takes:** longer continuous shots "can drift slightly in color" (Wan), and the advice is to cut at ≤5 s "like real editing". — [blender-wan-6gb](https://github.com/arasarkan/blender-wan-6gb)
- **Model churn:** "Higgsfield's terms allow that catalogue to change. Model availability should therefore be treated as part of the cloud service". — [Digital Production](https://digitalproduction.com/2026/09/23/higgsfield-brings-ai-generation-into-blender-oh-goodey/)
  - Example: the Veo 3.1 Preview API was shut down on 2026-10-22. — [Google AI Studio](https://ai.google.dev/gemini-api/docs/video)
- **Originality:** Higgsfield's terms say outputs "may not be unique", with no guarantee of originality or exclusivity. — [Digital Production](https://digitalproduction.com/2026/09/23/higgsfield-brings-ai-generation-into-blender-oh-goodey/)

### Inferences
- For a series with a recurring Kirin, **model churn plus non-unique outputs** argue for keeping the canonical Kirin as a Blender asset. Renders of that asset can be re-fed as references to whatever model is current next year. The AI layer should be treated as a replaceable renderer.
- A reasonable split:
  - Blender: hero framing, exact eyelines between the person and the Kirin, and any shot where the horn or face must be exact.
  - AI: final look, snow and atmosphere, cloth, fur and mane motion, and ambient sound.
  - Pure Blender only if exact repeatability or very high resolution is critical.

### Gaps
- No independent, side-by-side quality evaluation of Blender final renders versus Seedance 2.5 or Kling 4.0 output was found. "Fur and atmosphere better in AI" is a common creator view, but no rigorous source was found for it.
- No source found on temporal flicker metrics for Seedance 2.5 or Kling 4.0.

---

## 5. Policy and rights: Instagram AI labelling, tool output terms, real shrines, the Kirin Brewery mark, and how labelled AI content performs

### Takeaway
**Instagram changed policy on 2026-12-02.** AI content that "could be mistaken for an authentic photo" must carry a disclosure. Unlabelled realistic AI becomes **ineligible for recommendations to new audiences**, and repeat offenders lose profile-level recommendation eligibility. Instagram states the label itself is "informational and don't affect distribution". Clearly stylized art (cartoons, digital artwork) is exempt.

Tool terms (Higgsfield, Kling paid tiers) generally allow commercial use of outputs. They also reserve the right to train on user content, and they do not guarantee uniqueness.

In Japan, real shrines are private property with their own filming and commercial-use rules. A fictional shrine avoids this. The "Kirin" name and the Kirin Brewery 聖獣麒麟 (sacred-beast kirin) design are actively protected brand assets: the mythical creature is free to use, but the specific beer-label look and the "KIRIN" word as a brand are not.

### Cited Findings

**Instagram / Meta**
- 2026-12-02: "AI-generated content that could be mistaken for an authentic photo needs to have an AI disclosure… Clearly stylized content doesn't require disclosures, such as cartoons and digital artwork, or content that has undergone only minor AI modifications."
- "AI content labels are informational and don't affect distribution."
- Unlabelled realistic AI content is "ineligible for recommendations to new audiences". "Profiles that repeatedly post content without disclosing that it's AI generated will no longer be eligible to appear in recommendations."
- Creators are notified and can restore eligibility by adding the disclosure or requesting review.
- Instagram will warn before publishing if files contain "industry-standard AI signals". There is also a new "Captured with a camera" label.
- [TechCrunch, 2026-12-02](https://techcrunch.com/2026/12/02/instagram-cracks-down-on-undisclosed-realistic-ai-generated-content/)
- Coverage differs on scope: TechCrunch says "new audiences", while Lapaas Voice says "non-followers". — [Lapaas Voice](https://lapaasvoice.com/instagram-cracks-down-on-undisclosed-realistic-ai-generated-content); also [MediaNama](https://www.medianama.com/2026/12/223-meta-limit-unlabelled-ai-content-instagram-facebook/)
- Meta's labelling basis (since 2024): "AI info" labels are applied when Meta detects industry-standard AI indicators (C2PA/IPTC metadata, invisible watermarks) or when people self-disclose. — [About Meta (2024, updated 2024-07-01)](https://about.fb.com/news/2024/04/metas-approach-to-labeling-ai-generated-content-and-manipulated-media/)
- Meta's Transparency Center reports "over 1 trillion user label views" on Instagram for "AI info" labels on organic content (from the search snippet; the page itself could not be scraped). — [Meta Transparency Center](https://transparency.meta.com/governance/tracking-impact/labeling-ai-content/)
- Facebook is replacing the "AI creator" Page label with "AI-generated Page". This applies to Pages featuring AI-generated people. — [TechCrunch](https://techcrunch.com/2026/12/02/instagram-cracks-down-on-undisclosed-realistic-ai-generated-content/)
- A secondary blog says C2PA auto-reading can flag files with stale manifests after benign edits. This is anecdotal. — [junibloom](https://www.junibloom.com/blog/instagram-ai-labels-what-triggers-them)

**Audience and algorithm evidence**
- An EU-law audit of platform AI labelling (arXiv 2609.38571, 2026) found only **33% of expert-identified deepfakes labelled** across Instagram, TikTok, X and YouTube. — [arXiv](https://arxiv.org/html/2609.38571v1)
- A search summary also cited a "14% of AI uploads auto-labelled on Instagram" figure, which **I could not verify** in the paper summary.
- A Springer Nature study of about 700 participants reportedly found that an AI-generated label reduced emotional and behavioural engagement. Known only from a search summary and not verified. — (unverified; see Gaps)
- "AI slop" folk-concept research finds audiences split: some enjoy AI content, while others are suspicious of engagement patterns. — [arXiv 2610.14231](https://arxiv.org/html/2610.14231)

**Tool output terms**
- **Higgsfield** (per Digital Production's reading of the current Terms, 2026-09-23):
  - Higgsfield "does not claim ownership of user inputs or outputs and does not restrict commercial use", and rights survive cancellation.
  - Standard-account inputs and outputs "may be used to improve and train Higgsfield models". Enterprise accounts are excluded from training.
  - Outputs "may not be unique".
  - [Digital Production](https://digitalproduction.com/2026/09/23/higgsfield-brings-ai-generation-into-blender-oh-goodey/)
  - The pricing table lists "Commercial use" as a plan feature. — [Higgsfield pricing](https://higgsfield.ai/pricing)
- **Kling:**
  - Terms of Service and Paid-Service terms are dated **2026-04-21**. — [Kling user policy](https://kling.ai/docs/user-policy); [Kling payment policy](https://kling.ai/docs/payment-policy)
  - A summary says the user owns IP in content. Kling takes a broad non-exclusive royalty-free license and may use Input for training. Users may not use Output to train third-party models. — [ConductAtlas](https://conductatlas.com/platform/kling-ai/kling-ai-terms-of-service/)
  - Free tier is reportedly non-commercial and watermarked (third-party, unverified). — [glbgpt](https://www.glbgpt.com/hub/can-i-use-kling-ai-for-commercial-use/)
- **Runway:** paid plans have "No watermarks". — [Runway pricing](https://runwayml.com/pricing)
- **Google Gemini API:** paid-tier content is "Used to improve our products: No"; free tier "Yes". — [Gemini pricing](https://ai.google.dev/gemini-api/docs/pricing)

**Platform IP filters**
- Seedance 2.5 on Higgsfield refused a shot with `ip_detected` when its composition resembled a famous film. — [TKVRPG](https://note.com/tkvrpg/n/nfa791c421336)
- Higgsfield's own sample prompts include a "NO-IP: No brands, logos, readable text, or recognizable songs" block. — [Higgsfield blog](https://higgsfield.ai/blog/seedance-2-5-on-higgsfield-2026)

**Real shrines (Japan)**
- Shrines set their own rules as landowners:
  - Mitsumine Shrine prohibits unauthorised commercial or for-profit filming and sale on stock-photo services. — [三峯神社](https://www.mitsuminejinja.or.jp/prohibitions/)
  - Shoin Shrine has a press and commercial filming page. — [松陰神社](https://www.shoinjinja.org/press/)
  - Zenkoji requires an application for photos or illustrations of its precincts. — [善光寺](https://www.zenkoji.jp/press/)
- Japanese legal explainers say:
  - Buildings permanently located outdoors can in principle be freely reproduced under copyright, with exceptions. — [弁護士ドットコム](https://www.bengo4.com/c_1015/c_17/b_217979/)
  - Filming inside precincts against the rules can create tort liability under the site-management right.
  - Shrines and temples have no statutory "publicity right" over their image.
  - [令和出版](https://reiwasyuppan.jp/jinjyabukkaku/); [President](https://president.jp/articles/-/2180?page=1)
- A gyoseishoshi (administrative scrivener) explainer: filming premised on ad revenue is likely to be "商用利用" (commercial use). — [OTK行政書士](https://www.otk-gyosho.com/2025/05/07/%E7%A5%9E%E7%A4%BE%E3%81%A7%E3%81%AE%E5%86%99%E7%9C%9F%E3%83%BB%E5%8B%95%E7%94%BB%E6%92%AE%E5%BD%B1%E3%81%AB%E8%A8%B1%E5%8F%AF%E3%81%AF%E5%BF%85%E8%A6%81%EF%BC%9Fsns%E6%8A%95%E7%A8%BF%E3%83%BB/)

**Kirin Brewery mark**
- Kirin has used a 麒麟 on its beer label since 1888. The idea is attributed to Mitsubishi executive 荘田平五郎 (Shoda Heigoro), who wanted an Eastern sacred beast rather than the wolves and cats on imported beers. In 2019 the group repositioned the 聖獣麒麟 as the Kirin Group symbol. — [Kirin Holdings release (2019)](https://www.kirinholdings.com/jp/newsroom/release/2019/0516_04.pdf)
- IP High Court judgment, 2025-06-16 (the キリンフーズ / Kirin Foods case): the "キリン" text was extracted as the distinctive core, the concept of 麒麟 and the pronunciation キリン were found to coincide, and the JPO invalidation decision was overturned. This shows Kirin actively and successfully enforces the word mark. — [裁判所 判決要旨 PDF](https://www.ip.courts.go.jp/app/files/hanrei_jp/198/094198_point.pdf); [判決全文](https://www.courts.go.jp/app/files/hanrei_jp/198/094198_hanrei.pdf)

**Japanese AI and copyright framework**
- The Agency for Cultural Affairs issued 「AIと著作権に関する考え方について」 (Approach to AI and copyright) on 2024-03-15 and the 「チェックリスト&ガイダンス」 (Checklist & Guidance) on 2024-07-31. Both are explicitly non-binding. — [文化庁: AIと著作権について](https://www.bunka.go.jp/seisaku/chosakuken/aiandcopyright.html); [カレントアウェアネス](https://current.ndl.go.jp/car/224456)

### Inferences
- A **photoreal person in a realistic snowy shrine** plausibly "could be mistaken for an authentic photo", even with a fantasy creature in frame. The safe default is to **always apply Instagram's AI label**:
  - Per Instagram, the label does not affect distribution, while omitting it risks losing recommendations to new audiences, which is where a viral Reel gets its plays.
  - Outputs from tools that embed C2PA or watermarks will likely be auto-detected anyway.
- A heavily stylized, painterly look might fall under the "clearly stylized" exemption, but labelling is still the lower-risk choice.
- **Design an original, fictional shrine** that combines motifs (torii, shimenawa, komainu-style guardians, cloud-sea gates) without copying a specific real shrine's recognisable layout, name or crest (神紋). This avoids site-management, permission and reputational issues and matches the reference reel's "heavenly gate". Do not name a real shrine in captions.
- **Kirin design:** the 麒麟 as a mythological creature is public domain. To stay clear of Kirin Holdings' branding, avoid:
  - reproducing the beer-label 聖獣麒麟's specific stylisation and pose (the flaming-mane leaping profile, label framing)
  - gold-on-label colour framing that evokes the beer
  - using "KIRIN" or "キリン" as a series or brand name, especially for food or drink merchandise
  - Naming the creature with a project-specific name such as 「〇〇の麒麟」 is safer.
- Because Higgsfield (standard) and Kling train on user content, unreleased Blender Kirin model sheets uploaded as references can be used to train their models. Consider this before uploading a signature brand asset, or use Enterprise or Gemini paid tiers, which exclude training.

### Gaps
- No primary Meta help-center text for the 2026-12-02 rules was read; TechCrunch reports Meta's statements.
- No data on how Instagram's ranking treats labelled AI Reels versus unlabelled human Reels. Meta says labels don't affect distribution; there is no independent dataset. The Springer Nature engagement study and the "14% auto-labelled" figure could not be verified.
- No legal source addresses AI-generated depictions of real shrines specifically.
- Exact registration numbers and scope of Kirin's figurative 聖獣麒麟 marks were not found; check J-PlatPat.
- I did not verify whether Seedance 2.5, Kling 4.0 or Higgsfield outputs embed C2PA or invisible watermarks.
- ByteDance/Dreamina commercial terms for Seedance 2.5 were not read.

---

## 6. An efficient workflow for a solo Japanese creator: reference quality in days, original, with a reusable Blender-based asset and brand

### Takeaway
The evidence supports a **"Blender as director, AI as renderer"** pipeline. The canonical Kirin, the hero person design and a modular fictional shrine kit live in Blender as reusable brand assets. Each Reel is blocked and timed in Blender, with Claude or another agent via MCP optionally doing the grunt work, and rendered as clay/viewport video plus turnaround sheets. Seedance 2.5 or Kling 4.0 then generates the final look at 9:16.

Single-creator case data (30 s, 6 shots in one day for about ¥4,200) suggests a 15 s Reel is a **1–3 day job** once the assets exist. The upfront asset build (Kirin model, shrine kit) is the multi-day investment that pays back across the series.

### Cited Findings
- The previz-first loop (Blender greybox → viewport render → Seedance 2.5 video reference plus model sheets → review → edit plus audio) produced a 30 s, 6-shot film in about 1 day, the creator's first time. "Blenderのシーンもキャラクターの設定画も再利用できる" (both the Blender scenes and the character model sheets are reusable). — [TKVRPG, 2026-09-19](https://note.com/tkvrpg/n/nfa791c421336)
- Locking specs before generating avoids most credit overrun: of the +48% overrun, the bulk came from mid-project spec changes. — [TKVRPG](https://note.com/tkvrpg/n/nfa791c421336)
- An agent can build the Blender blockout. The Higgsfield Bridge MCP connects Claude to the open Blender scene. — [Higgsfield blog](https://higgsfield.ai/blog/higgsfield-blender-plugin)
- Practical previz settings: 1920×1080 at 24 fps, colour-coded facing proxies, "@Video 1 = camera path, nothing else inherited". — [adilinthewild](https://higgsfield.ai/@adilinthewild/blogs/this-blender-higgsfield-ai-workflow-changes-how-you-make-ai-video)
- Kling 4.0 references can include three-view sheets, wireframes, white-model videos and depth videos, and up to 10 keyframes. — [Kuaishou IR](https://ir.kuaishou.com/node/11766/pdf)
- Seedance 2.5 supports 9:16 natively up to 4K and up to 30 s, with native audio and region edit. — [Higgsfield blog](https://higgsfield.ai/blog/seedance-2-5-on-higgsfield-2026)
- A free or local route exists for layout tests: Blender depth to Wan VACE, 5 s at 832×480 in about 15 min on a 6 GB GPU. — [blender-wan-6gb](https://github.com/arasarkan/blender-wan-6gb)
- Instagram requires disclosure for realistic AI, and the label does not affect distribution. — [TechCrunch](https://techcrunch.com/2026/12/02/instagram-cracks-down-on-undisclosed-realistic-ai-generated-content/)

### Inferences

**Proposed solo workflow (synthesis; not from a single source)**

**Day 0, one-off, reusable for the series**
1. Design an original Kirin. Write a design bible covering horn count and shape, scale pattern, mane or flame motif, hooves and colour. Deliberately diverge from the Kirin Brewery 聖獣麒麟 silhouette.
2. Model the Kirin in Blender. A low-to-mid-poly model with good silhouette, simple materials and a basic walk/idle rig is enough. AI 3D tools (Higgsfield 3D Model / Meshy 5) can be used only for a starting mesh, with the caveats above.
3. Render a turnaround or three-view sheet and a few hero stills as the canonical AI references.
4. Build a modular fictional shrine kit in Blender (torii, honden, stairs, lanterns, snow terrain) and the person's model sheet. The person can be generated in an image model, then locked.

**Per Reel (1–3 days)**
1. Write a beat sheet for about 15 s, in 2–4 shots. Use ≤5–10 s shots where anatomy matters and one long take only if the motion is simple.
2. Block shots in Blender. Use a 9:16 camera, exact eyelines and the Kirin's actual model in clay rather than a box, so horn and leg placement is defined. Render 1080×1920 at 24 fps viewport or clay videos.
3. Make one or two keyframe stills per shot in Nano Banana Pro, Seedream or GPT Image, using the Blender render plus the Kirin sheet as references. This locks the look before video.
4. Generate on Kling 4.0 (cheap) or Seedance 2.5 at 480p/720p to test motion, then do final takes on Seedance 2.5 at 1080p/4K or Kling 4.0 at 1080p/4K.
   - Pass: previz video (camera and layout) + Kirin sheet + person sheet + shrine still.
   - Prompt: say action, camera and timing only. Put rules in caps, for example "ONE HORN, centred on the forehead; MIRRORING IS FORBIDDEN; FOUR LEGS".
5. Use region edit or shot re-generate for horn or face drift. Upscale if needed. Edit, grade and sound in DaVinci Resolve or CapCut, using native audio as a base.
6. Post with Instagram's AI label on.

**Budget**
- About 1,000–2,000 Higgsfield credits per Reel at the 2026-12-05 list rates, so a Plus or Ultra plan.
- Alternatively a Runway Pro plan (2,250 credits; Kling 4.0 at 1080p is 118 credits/5 s).

**Originality and brand**
- The reusable, owned elements are the Blender Kirin, the shrine kit, the colour grade and the shot grammar.
- The AI renderer can be swapped as models churn.

### Gaps
- No documented case of a solo creator running this exact pipeline with a quadruped fantasy creature in a shrine setting.
- No sourced estimate of how long a Blender Kirin model and rig take a solo artist; the companion notes cover Blender production.
- Japanese-yen pricing of Higgsfield plans was not found, apart from TKVRPG's conversion: 537 credits ≈ ¥4,200, roughly ¥7.8 per credit, effective.
