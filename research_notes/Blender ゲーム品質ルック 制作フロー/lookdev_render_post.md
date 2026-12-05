# Blender "game-quality cinematic" look: render, lighting, compositing, grading, AI passes, UE5 comparison (as of Dec 2026)

Scope note: researched 2026-12-05. Primary sources are Blender developer release notes and the Blender 5.3 manual (fetched directly), Blender Open Data, Epic announcements, and the Instagram Help Center (fetched directly). Several secondary sources (vendor blogs, forum threads, search-engine summaries) are flagged as such. developer.blender.org and cgchannel.com could not be fetched with the plain web fetcher in this session; they were read through Firecrawl instead.

## 1. Current Blender version and what changed in EEVEE, Cycles and the compositor

### Takeaway
The current release is **Blender 5.3** (released about 10–11 Nov 2026). The current LTS is **5.2 LTS** (14 Jul 2026, supported until Jul 2028). For a night shrine "game cinematic", the important changes since 4.2 are these. EEVEE Next became the only EEVEE in 4.2, with ray tracing, screen-space GI, virtual shadow maps and light probes. 5.0 rebuilt colour management (ACES 1.3/2.0 views, AgX HDR, working spaces). 5.1/5.2 brought EEVEE light-path intensity sliders, an SSR/Fast GI overhaul, faster instancing and bigger shadow pools. 5.3 added an effects-stack compositor with a one-click **Bloom** asset, Material Lighting nodes (toon/stylized control) and a viewport-only DLSS denoiser for Cycles.

### Cited Findings
**Version/date**
- Blender 5.3 is out; its headline features are 3D Gaussian splats, Vulkan as the default backend on Windows (not ARM) and Linux, a Layered Compositor/effects stack, EEVEE Material Lighting nodes and dispersion in Cycles' Principled BSDF. Outlets date the release to 10–11 Nov 2026 (the dates differ slightly) — [AlternativeTo](https://alternativeto.net/news/2026/11/blender-5-3-adds-3d-gaussian-splats-vulkan-by-default-on-windows-linux-and-a-dlss-denoiser/); [Phoronix](https://phoronix.com/news/Blender-5.3-Released); [Digital Production](https://digitalproduction.com/2026/11/11/blender-5-3-splat-happens-and-everything-else-gets-better/)
- Blender 5.2 LTS was released on July 14, 2026 and "will be maintained until July 2028" — [Blender 5.2 LTS release notes](https://developer.blender.org/docs/release_notes/5.2/)
- Blender 5.1 shipped 17 Mar 2026 (5.1.1 followed on 14 Apr 2026 with 71 bug fixes) — [blender.org 5.1](https://www.blender.org/download/releases/5-1/); [CG Channel 5.1](https://www.cgchannel.com/2026/03/discover-5-key-features-in-blender-5-1/)
- Blender 5.0 shipped Nov 2025 as mainly a colour-management/HDR release — [CG Channel 5.0](https://www.cgchannel.com/2025/11/blender-5-0-is-out-check-out-its-5-key-features); [Blender 5.0 Color Management notes](https://developer.blender.org/docs/release_notes/5.0/color_management/)

**EEVEE (EEVEE Next lineage)**
- EEVEE Next (the from-scratch rewrite) shipped as the default EEVEE in Blender 4.2. It added ray-traced reflections/refraction, screen-space GI with light probes that update more automatically, soft ray-traced shadows and improved volumetrics *(vendor blog summary)* — [StraySpark, Jun 2026](https://www.strayspark.studio/blog/cycles-vs-eevee-next-2026)
- 5.0: the EEVEE engine identifier changed from `BLENDER_EEVEE_NEXT` to `BLENDER_EEVEE`. Light Probe Volume baking time and UI responsiveness improved. Sky Texture multiple scattering works in both engines. The Repeat Zone now works in shader nodes *(per search summary of the release notes page)* — [Blender 5.0 EEVEE notes](https://developer.blender.org/docs/release_notes/5.0/eevee/)
- 5.1: new sliders for **direct and indirect light intensity** (rebalance bounce light without changing sampling). Texture pooling reduces VRAM, with release notes suggesting a 30–40% texture-memory saving. A new shader **Raycast node** was added — [CG Cookie 5.1](https://blog.cgcookie.com/posts/everything-new-in-blender-5-1/); [CG Channel 5.1](https://www.cgchannel.com/2026/03/discover-5-key-features-in-blender-5-1/)
- 5.2 LTS: **Screen Space Raytracing overhaul**. It breaks some compatibility, and "Due to fixes in energy conservation, some scenes might render darker than in 5.1". A new **Backface** option (Screen Tracing subpanel) reduces light leaking and affects both Screen Space GI and Fast GI. The reflection denoiser preserves contact sharpness better — [Blender 5.2 EEVEE notes](https://developer.blender.org/docs/release_notes/5.2/eevee/)
- 5.2 LTS: Fast GI/AO fixes change the look of existing files. The `Far Thickness` parameter was removed because it caused dark halos — [Blender 5.2 EEVEE notes](https://developer.blender.org/docs/release_notes/5.2/eevee/). Note: the 5.3 manual's Raytracing page still documents "Thickness Near / Far", so the manual may lag the code — [Blender 5.3 manual, Raytracing](https://docs.blender.org/manual/en/5.3/render/eevee/render_settings/raytracing.html)
- 5.2 LTS: lights support **camera ray visibility**. Instancing-heavy scenes render "up to twice as fast". New **1.5 GB and 2 GB shadow pool** options. Light Probe Planes now work with Blended material mode. Fixes landed for over-blurred backgrounds with motion blur, for polygonal-bokeh DoF and for shadow artifacts at light threshold 0 — [Blender 5.2 EEVEE notes](https://developer.blender.org/docs/release_notes/5.2/eevee/)
- 5.3: **Material Lighting nodes** (Light Accumulation, Light Info, Light Evaluation, Shadow Raycast, Attribute in Light Mode, Vector Transform in Light Space) let you author how a material reacts to each light, "for toon and stylized shading, but also for complex physical effects like iridescence" — [Blender 5.3 EEVEE notes](https://developer.blender.org/docs/release_notes/5.3/eevee/)
- 5.3: EEVEE renders panoramic cameras, but without DoF, ray tracing or viewport volumetric temporal reprojection. Sky Texture **sun disc now contributes to lighting**, a breaking change: to get the old look, disable Sun Disc. Fix: "High sample count no longer produces banding on soft shadows". Sphere probes are now captured in 32-bit float — [Blender 5.3 EEVEE notes](https://developer.blender.org/docs/release_notes/5.3/eevee/)
- 5.3: Vulkan is the default backend on Windows (not ARM) and Linux. In EEVEE viewport benchmarks on an RTX 6000 Ada, Vulkan 5.3 vs OpenGL 5.3 measured rain_restaurant 35.1 vs 23.7 fps and sponza 493 vs 417 fps — [Blender 5.3 EEVEE notes](https://developer.blender.org/docs/release_notes/5.3/eevee/)

**Cycles**
- Light linking and shadow linking arrived in 4.0. Path guiding arrived as CPU-only in 3.4 and was extended to glossy surfaces in 4.0. Blue-noise dithered sampling "improves the visual quality of renders, mainly at low maximum sample counts and in interactive viewport renders" (introduced around 4.2; 4.4 replaced the sample offset with a Sample Subset toggle) *(search-summary of release notes; exact version of blue-noise landing not independently verified)* — [Blender 4.0 Cycles notes](https://wiki.blender.org/release_notes/4.0/cycles/); [Blender 4.2 Cycles notes](https://developer.blender.org/docs/release_notes/4.2/cycles/); [Blender 4.4 Cycles notes](https://developer.blender.org/docs/release_notes/4.4/cycles/)
- 4.4 added Cycles support for NVIDIA RTX 50-series (Blackwell) and AMD RX 90-series (RDNA4) — [Blender 4.4 Cycles notes](https://developer.blender.org/docs/release_notes/4.4/cycles/)
- 5.0: a new volume rendering algorithm based on **null scattering** became the default, and Adaptive Subdivision was declared production-ready *(per search summary)* — [Blender 5.0 Cycles notes](https://developer.blender.org/docs/release_notes/5.0/cycles/)
- 5.2 LTS: a **Texture Cache** (.tx files, Performance > Texture Cache + Auto Generate) cuts memory use and startup time at a small render-speed cost. Also new: a Simplify "Texture Resolution %" setting, a world "Cast Shadows" option, OptiX minimum driver **575**, and no GPU OIDN on AMD RDNA2 — [Blender 5.2 Cycles notes](https://developer.blender.org/docs/release_notes/5.2/cycles/)
- 5.3: a **DLSS denoiser for the viewport** on NVIDIA ("cleaner image faster through upscaling and reusing samples from previous frames"). It needs NVIDIA driver **620+** and is a *viewport* feature, not listed for final renders. Also new: Principled BSDF **Dispersion** (Transmission panel) and roughness anisotropy for transmission, and viewport renders pause during final renders — [Blender 5.3 Cycles notes](https://developer.blender.org/docs/release_notes/5.3/cycles/); Phoronix calls it "DLSS 4.5 Ray Reconstruction" — [Phoronix](https://phoronix.com/news/Blender-5.3-Released)

**Compositor**
- 5.0: new **Convert to Display** node (Raw view + manual display conversion for advanced cases). "Working Space" option in Convert Color Space. A VSE **Compositor modifier** brings node effects (colour correction, chromatic aberration, vignette) into the sequencer — [Blender 5.0 Color Management notes](https://developer.blender.org/docs/release_notes/5.0/color_management/); [It's FOSS](https://itsfoss.com/news/blender-5-0-release/)
- 5.1: a new **Mask to SDF** node (edge glows, erode/dilate, distance-based blurs). Glare, Directional Blur, Lens Distortion, Anti-Alias, Blur and Vector Blur are "1.2x to 2x faster". The Nuke lens-distortion model supports **anamorphic** lenses. The Mix node now mixes alpha — [CG Channel 5.1](https://www.cgchannel.com/2026/03/discover-5-key-features-in-blender-5-1/); [CG Cookie 5.1](https://blog.cgcookie.com/posts/everything-new-in-blender-5-1/)
- 5.3: a **Scene Effects Stack** (like GN modifiers: each effect is a node group whose output feeds the next, under Properties > Compositor tab). **Built-in Bloom asset**, a one-click effect that "brings back EEVEE Bloom" (the EEVEE-Legacy feature removed when EEVEE Next shipped). Playback caching with up to 2× faster GPU playback. Kuwahara 2× (NVIDIA) / 10× (Apple) faster. 17 Geometry Nodes now usable in the compositor. The default node tree no longer contains a Render Layers node — [Blender 5.3 Compositor notes](https://developer.blender.org/docs/release_notes/5.3/compositor/)
- Glare node (5.3 manual) types: **Bloom, Ghosts, Streaks, Fog Glow** ("more physically accurate version of Bloom... at the cost of increased computation time"), **Simple Star, Sun Beams, Kernel** (custom convolution from numbers or an image). It has a Quality High/Medium/Low setting, Threshold, Smoothness, Clamp Maximum, Strength, Saturation, Tint and Size, plus separate Glare and Highlights outputs — [Blender 5.3 manual, Glare Node](https://docs.blender.org/manual/en/5.3/compositing/types/filter/glare.html)

### Inferences
- For a template built in Dec 2026, target **5.2 LTS** if stability or add-on compatibility matters most. Target **5.3** for the effects-stack compositor and one-click Bloom. Files moving from ≤5.1 to 5.2+ may render **darker** (SSR energy fix) and look different with Fast GI, so re-check exposure after upgrading.
- The 5.3 effects stack suits a reusable "look template" well. A creator can save Bloom → Glare (Sun Beams/Streaks) → Lens Distortion → grain/vignette as ordered node-group effects and reuse them across shots.
- DLSS in Cycles 5.3 speeds up *lookdev* on RTX cards, not final frames. Final-frame denoising is still OIDN/OptiX.
- The Material Lighting nodes make "stylized game shading" (wrap lighting, rim boosts, toon ramps per light) possible in EEVEE without Shader-to-RGB hacks. This is useful if the creature should read as a "hero asset" with art-directed rim light.

### Gaps
- Could not open the 5.0 Cycles/EEVEE/compositor pages in full. The 5.0 details above come from search summaries.
- No official confirmation of whether the DLSS denoiser can be used for F12/final renders; release notes say viewport only.
- Light-probe workflow specifics (sphere probe and volume probe bake resolution recommendations for exteriors) were not found in a sourced form.

## 2. EEVEE vs Cycles for this scene: quality, render time, who recommends what

### Takeaway
EEVEE renders animation roughly 10–100× faster than Cycles. That figure comes from a vendor blog; forum anecdotes are consistent with it, and no controlled benchmark was found. Cycles stays the reference for volumes, multi-bounce GI and caustics. For a fog-heavy night shrine reel, the dominant pattern in 2026 is to light and lookdev in EEVEE and render in EEVEE when the volumes look acceptable. Use Cycles only for hero shots or when volumetric god rays must interact physically. Cycles speed scales almost linearly with the GPU (Open Data: RTX 5090 ≈ 3.3× RTX 4070).

### Cited Findings
- Vendor blog verdict: EEVEE Next is "almost always" faster, "often by 10x to 100x per frame". Cycles wins on volumetrics accuracy ("EEVEE Next improved volumes substantially and is far quicker, with some accuracy trade-offs in dense or multi-scattered media"). EEVEE is recommended for "stylized, NPR, and game-cinematic looks", with the workflow "lookdev in EEVEE Next, finalize in Cycles" *(affiliate/vendor blog, treat as opinion)* — [StraySpark, Jun 2026](https://www.strayspark.studio/blog/cycles-vs-eevee-next-2026)
- Forum anecdotes: a 12-second animation with volumetric clouds took ~48 h in Cycles vs ~2 h in EEVEE. A mine-cart animation got much faster after switching to EEVEE but "still looked a little video game-y" *(anecdotal; search summary)* — [Blender Artists, 48h render thread](https://blenderartists.org/t/a-very-long-rendering-of-a-short-animation-48-hours/1621329); [Blender Artists, Wild Mine Cart Ride](https://blenderartists.org/t/wild-mine-cart-ride/1616068)
- Blender Studio's EEVEE production test (*legacy EEVEE, 2021–22; outdated engine but useful as a lower bound on how heavy a production scene can be*): 13 shots at 1920×1080, 24 fps, **average 3 min/frame** on an RTX 3080 10 GB workstation. Single-thread CPU speed (object evaluation, subdivision modifiers) dominated render time "no matter the GPU power". Simplify was recommended. EEVEE passes lacked the refinement of the sample-accumulated Combined pass (DoF, motion blur, alpha-blend), which limited compositing — [Blender Studio blog](https://studio.blender.org/blog/rendering-snow-parkour-animation-with-eevee)
- Same source, an EEVEE lighting trick: per-light Diffuse/Glossy/Volume influence sliders (values >1.0 boost a channel). They used **two spotlights per drone, one lighting the scene and one affecting the volume only**, plus small "shadow caster" objects near the light to break up beams — [Blender Studio blog](https://studio.blender.org/blog/rendering-snow-parkour-animation-with-eevee)
- **Blender Open Data, Blender 5.3.0, median Cycles score** (higher = faster, GPU): RTX PRO 6000 Blackwell 19,990; **RTX 5090 19,279**; Apple M5 Ultra 80-core 14,676; **RTX 4090 13,976**; RTX 5080 10,252; RTX 4080 SUPER 9,810; RTX 5070 Ti 8,479; RTX 4070 Ti SUPER 8,319; **Apple M5 Max 40-core 8,067**; RTX 4070 SUPER 6,501; RTX 5070 6,312; **RTX 4070 5,906** — [Blender Open Data, 5.3.0 query](https://opendata.blender.org/benchmarks/query/?group_by=device_name&blender_version=5.3.0)
- An earlier Blender 5 snapshot (12 Sep 2026): RTX 5090 median 16,171 vs RTX 4090 11,534 (~40% higher) — [Urna guide](https://geturna.com/en/guides/rtx-5090-blender)
- Cycles is the "heavier, more sustained GPU load" and VRAM-sensitive. EEVEE lowers the hardware floor, but ray tracing, high-res shadows and volumetrics "raise its VRAM and compute demands considerably" *(vendor blog)* — [StraySpark](https://www.strayspark.studio/blog/cycles-vs-eevee-next-2026)
- The 5.3 Vulkan backend raises EEVEE viewport fps in heavy scenes (rain_restaurant 23.7 → 35.1 fps vs OpenGL) — [Blender 5.3 EEVEE notes](https://developer.blender.org/docs/release_notes/5.3/eevee/)

### Inferences
- Ratios derived from the Open Data medians: 5090 ≈ 1.38× 4090 ≈ 3.26× 4070. M5 Max 40-core ≈ 1.37× 4070 and ≈ 0.58× 4090. Cycles frame times should scale roughly inversely to these scores for GPU-bound scenes. Volumes and high-sample fog shots will diverge more.
- Budget sketch for a 15–30 s 9:16 reel at 24 fps (360–720 frames) at 1080×1920. At 2 min/frame in Cycles, total time is ~12–24 h. EEVEE at 10–30 s/frame would take ~1–6 h. These are illustrative assumptions, not measured. Test-render 3 representative frames per engine and per GPU before committing.
- "More game-like" in EEVEE comes from screen-space GI/reflection artifacts, rasterized volumes with froxel-like softness, and crisper, cleaner (noise-free) images. These are the same traits real-time engines have, which is why EEVEE output reads as "UE-ish" while Cycles reads as "offline film".
- For the shrine scene, keep heavy CPU-evaluated modifiers (subdivision, GN scatter of trees) applied or simplified for final renders. Blender Studio found CPU single-thread time dominates EEVEE frame time.

### Gaps
- No controlled, sourced EEVEE Next (4.2+) per-frame timing for a fog/volumetric exterior on specific GPUs was found. Per-frame numbers above are anecdotal or legacy.
- Apple M-series EEVEE (Metal) render-time data was not found.
- The Open Data "score" unit (samples/minute summed over benchmark scenes) was not re-verified on the site in this session.

## 3. Colour management: AgX vs Filmic vs Standard, Punchy, ACES/OCIO, EXR to Resolve, LUTs

### Takeaway
AgX has been Blender's default view transform since 4.0. 5.0 added ACES 1.3/2.0 views, an AgX HDR view, Rec.2100 PQ/HLG displays and per-file working spaces (Linear Rec.709 default, Rec.2020, ACEScg). For a game-cinematic grade, the robust pipeline is: render **linear 32-bit (or 16-bit half) multilayer EXR** (no view transform baked), then grade in Resolve. In Resolve, either re-apply Blender's AgX (+Punchy) via an OCIO node/config or use an ACES (ACEScg → Rec.709) pipeline. Then add the look (teal/orange or cool-blue night with warm lantern accents) in the grade, not in Blender.

### Cited Findings
- Blender's default OCIO config was replaced with **AgX ("Filmic v2")** — [Blender PR #106355](https://projects.blender.org/blender/blender/pulls/106355)
- 5.0 adds **ACES 1.3 and 2.0 views** "as an alternative to AgX and Filmic and for compatibility with ACES pipelines", in SDR and HDR versions. It also adds a new **AgX HDR** view and **Rec.2100-PQ / Rec.2100-HLG** displays for HDR grading/export — [Blender 5.0 Color Management notes](https://developer.blender.org/docs/release_notes/5.0/color_management/)
- 5.0 **Working Space** per blend file: Linear Rec.709 (default), Linear Rec.2020, ACEScg. "Generally the working space should be chosen at the start of a project". Conversion between spaces "is only an approximation and manual fix-ups are often needed" — [Blender 5.0 Color Management notes](https://developer.blender.org/docs/release_notes/5.0/color_management/)
- 5.0 display guidance: choose sRGB for images "viewed on all monitors", Display P3 for P3 monitors, Rec.2100-PQ/HLG for HDR TV/YouTube. HDR display requires Vulkan on Windows/Linux (Wayland on Linux) or any Apple Silicon Mac. There are "inconsistencies in the HDR implementations in operating systems, browsers and video players" — [Blender 5.0 Color Management notes](https://developer.blender.org/docs/release_notes/5.0/color_management/)
- 5.0 `BLENDER_OCIO` env var lets you use a custom OCIO config for Blender only. A warning shows when a file was made with another config — [Blender 5.0 Color Management notes](https://developer.blender.org/docs/release_notes/5.0/color_management/)
- **EXR skips the view transform** (AgX is not baked into EXR). Users recommend saving 32-bit EXR for Resolve/Nuke and re-applying the Blender config in Fusion's **OCIO Colorspace** node to match the Blender viewer. One workflow: 16-bit linear EXR → Fusion OCIO node with AgX config, Input "Linear BT.709", Output "sRGB: Appearance Punchy" *(forum sources)* — [Blender Artists, Working in AgX](https://blenderartists.org/t/working-in-agx-color-management/1408582); [OTOY forum](https://render.otoy.com/forum/viewtopic.php?p=413885)
- **Punchy** look history: originally a post-formation look with CDL power 1.35, later revised to a darkening punchy look in AgX Log space, so the exact math differs between versions *(forum, search summary)* — [Blender Artists, Dealing with ACES/AgX/sRGB](https://blenderartists.org/t/dealing-with-aces-agx-srgb/1480752/542)
- "AgX Base is less saturated than ACES Filmic by design", so a scene lit for ACES may look flatter in AgX — [three.js forum](https://discourse.threejs.org/t/is-agx-tonemapping-implemented-correctly/60609)
- A community tip: for ACES in Blender, set input to ACEScg and balance/correct as needed *(forum)* — [Blender devtalk ACES thread](https://devtalk.blender.org/t/blender-support-for-aces-academy-color-encoding-system/13972/209)
- The 5.3 manual organizes colour management into Color Spaces (Linear Workflow, Working Space), Displays and Views, OpenColorIO (ACES, roles, writing configs) and System Configuration (Wide Gamut, HDR & Tone Mapping, Gamma discrepancies) — [Blender 5.3 manual, Color Management](https://docs.blender.org/manual/en/5.3/render/color_management/index.html)

### Inferences
- Recommended template settings, inferred from the cited capabilities: Working Space = Linear Rec.709 (or ACEScg only if the whole pipeline, including Resolve, is ACES-managed). View = AgX, Look = Punchy or None while lighting, with a **None/Base** look preferred if grading in Resolve. Display = sRGB for Instagram (most phones show SDR sRGB/P3, and HDR handling is inconsistent).
- Night scenes in AgX tend to look desaturated. Lantern emissives should be keyed with high-intensity saturated colours (and Glare/Bloom). Saturation is added in the grade rather than by switching to Standard (Standard clips highlights harshly and loses the "filmic" lantern roll-off).
- Mid-2020s game cinematics are usually graded in ACES-style pipelines; UE uses ACES-based tonemapping by default. Picking the Blender 5.0 **ACES 2.0** view would give closer parity with UE5 output if the reel mixes UE and Blender shots. (UE's ACES default is background knowledge, not sourced here.)

### Gaps
- No primary Blackmagic documentation was fetched on Resolve's current OCIO/ACES 2.0 support or recommended Blender→Resolve settings. A Blender devtalk post claiming Resolve lacks OCIO appears outdated, since Fusion's OCIO node is used in newer posts.
- No professional game-cinematic studio grading recipe (specific LUTs) was found. LUT recommendations remain unsourced.

## 4. Atmosphere: volumetric fog, mist pass, fake fog cards, god rays, particles, lantern glow

### Takeaway
In EEVEE, World/Domain volume scatter is cheap enough for animation if Volume **Resolution** and **Steps** are tuned and a **Custom Range** clamps the depth. Volumetric shadows are "very computationally expensive". God rays are cheapest as (a) a volume-only spotlight with blockers (shrine/torii/tree gobos), or (b) the compositor Glare **Sun Beams** node in post. Mist pass and fog cards are the fastest fallbacks. Lantern glow = emissive material + compositor Bloom/Fog Glow (now one-click Bloom in 5.3).

### Cited Findings
- EEVEE **Volumes** panel (5.3): **Resolution** ("Lower resolution increases video memory usage and quality", i.e., a smaller froxel size), **Steps** (samples along view depth, more = more VRAM and quality), **Distribution** (linear vs exponential, higher puts more samples near camera), **Max Depth** (surface intersection count for the accurate volume-intersection method, artifacts if exceeded). **Custom Range Start/End** restricts volume computation along camera depth to increase precision, "particularly the case when using a volume shader inside the World" — [Blender 5.3 manual, Volumes](https://docs.blender.org/manual/en/5.3/render/eevee/render_settings/volumes.html)
- EEVEE **Sampling > Shadows**: Rays (per light, reduces random shadow noise), Steps (shadow-map samples per ray, softer but costlier). **Volumetric Shadows** "is a very computationally expensive option and has limitations", with its own Steps. A shadow-map Resolution % setting exists. Jittered shadows are always on for final renders. **Light Threshold** (lower values improve performance) — [Blender 5.3 manual, Sampling](https://docs.blender.org/manual/en/5.3/render/eevee/render_settings/sampling.html)
- Old "Volumetric Tile Size" (EEVEE Legacy) moved/renamed in Blender 5 (users ask where it went). Legacy advice was Tile Size 4 px + Volumetric Shadows ON for quality (EEVEE Legacy, 2.8x–3.x era) — [Reddit JA translation](https://www.reddit.com/r/blender/comments/1rtnhj8/blender_5_where_is_volumetric_tile_size_setting/?tl=ja); [pixiv Blender小技集](https://www.pixiv.net/artworks/79243462); [Blender 3.3 manual JA](https://docs.blender.org/manual/ja/3.3/render/eevee/render_settings/volumetrics.html)
- Simple EEVEE fog: World Properties > Volume > Volume Scatter, adjust Density (Japanese tutorial) — [note: yugaki, Eevee簡単なフォグ表現](https://note.com/info_/n/nff2514d2f689)
- Volume-only spotlight + small "shadow caster" objects near the light source to vary the beam (Blender Studio, EEVEE) — [Blender Studio blog](https://studio.blender.org/blog/rendering-snow-parkour-animation-with-eevee)
- Compositor **Sun Beams** glare: simulates crepuscular rays. The manual notes "full volumetric lighting is a rather arduous approach and takes a long time to render". Recommended input is an isolated light-source image (brightness/contrast, muted shadows/midtones, or masks), then **Add** the result over the original ("physically correct because the scattered light adds"). It has a Sun Position gizmo, plus Jitter (faster but grainier) — [Blender 5.3 manual, Glare Node](https://docs.blender.org/manual/en/5.3/compositing/types/filter/glare.html)
- Fog Glow is a more physically accurate Bloom that costs more compute. Bloom has Size (1 = full image), Threshold, Smoothness, Clamp Maximum, Strength, Tint — [Blender 5.3 manual, Glare Node](https://docs.blender.org/manual/en/5.3/compositing/types/filter/glare.html)
- One-click **Bloom** effect (5.3 built-in asset) restores EEVEE-Legacy-style bloom via the effects stack — [Blender 5.3 Compositor notes](https://developer.blender.org/docs/release_notes/5.3/compositor/)
- Cycles volumes: a null-scattering volume algorithm became default in 5.0 *(search summary)* — [Blender 5.0 Cycles notes](https://developer.blender.org/docs/release_notes/5.0/cycles/). Cycles volumes are more accurate but slower — [StraySpark](https://www.strayspark.studio/blog/cycles-vs-eevee-next-2026)
- 5.1 **Mask to SDF** compositor node enables edge glows and distance-based effects (useful for soft fog falloff and lantern halos from masks) — [CG Channel 5.1](https://www.cgchannel.com/2026/03/discover-5-key-features-in-blender-5-1/)
- 5.2: EEVEE lights gain camera ray visibility, so a light can light the fog without its source being visible to camera — [Blender 5.2 EEVEE notes](https://developer.blender.org/docs/release_notes/5.2/eevee/)

### Inferences
- Layered recipe for the shrine, in cost order:
  1. Low-density World volume scatter (base haze) with Custom Range Start/End around the shrine depth.
  2. A local volume cube for ground fog near the torii/stone steps, which is denser and only where needed.
  3. A spot or sun light with a volume-only duplicate behind torii and trees for shafts.
  4. Mist pass + Map Range in comp for distance haze grading.
  5. Sun Beams glare on an isolated moon/lantern highlight pass for extra shafts.
  6. Emissive lanterns + Bloom/Fog Glow.
  7. Fireflies/spirit particles as emissive instanced geometry (GN or particle system), which become bokeh with DoF.
- Turning on Volumetric Shadows plus high Steps is likely the single largest EEVEE cost driver in this scene. Test with it off and fake the shading with volume-only lights first.
- Fake fog cards (alpha planes with noise textures) remain the cheapest, art-directable layer for mid-ground fog banks and match how game engines layer "fog sheets" over volumetric fog.

### Gaps
- No sourced numeric "good defaults" (e.g., Resolution 1:4 vs 1:8, Steps 64 vs 128) for EEVEE Next volumes, and no measured cost per setting.
- No sourced comparison of Cycles null-scattering volume render times vs 4.x.
- Firefly/particle-specific best practices (GN instancing vs particle systems in EEVEE) were not researched in sourced form.

## 5. Camera & lens: focal length, anamorphic bokeh, DoF, motion blur, shake, distortion, CA, grain, vignette, halation

### Takeaway
Blender covers most "game cinematic lens" effects natively. That means in-render DoF with polygonal (bladed) bokeh, motion blur and lens-shift. The compositor has Lens Distortion (Radial barrel/pincushion; **Dispersion = chromatic aberration**; a Horizontal channel-shift mode), Glare (Bloom/Streaks/Ghosts for flares) and Mask-to-SDF/Ellipse masks for vignettes. In the VSE, the 5.0 compositor modifier offers chromatic aberration and vignette. Grain and halation are easiest in Resolve Studio or with compositor noise.

### Cited Findings
- **Lens Distortion node** (5.3): Type **Radial** (barrel/pincushion) or **Horizontal** ("horizontally distorts the image to create a channel/color shifting effect"). **Dispersion** "simulates chromatic aberrations... rainbow colored fringe". **Jitter** is faster but noisier. **Fit** scales to hide black borders (positive distortion only) — [Blender 5.3 manual, Lens Distortion](https://docs.blender.org/manual/en/5.3/compositing/types/transform/lens_distortion.html)
- 5.1: Nuke lens-distortion model in the Movie Distortion node supports **anamorphic lenses**. Lens Distortion and Vector Blur nodes are 1.2–2× faster — [CG Cookie 5.1](https://blog.cgcookie.com/posts/everything-new-in-blender-5-1/); [CG Channel 5.1](https://www.cgchannel.com/2026/03/discover-5-key-features-in-blender-5-1/)
- Glare **Streaks/Ghosts** with Color Modulation simulate lens flares and chromatic dispersion. **Kernel** glare can use a custom image (e.g., an anamorphic streak or a dirty-lens kernel) as convolution — [Blender 5.3 manual, Glare Node](https://docs.blender.org/manual/en/5.3/compositing/types/filter/glare.html)
- EEVEE polygonal-bokeh DoF and motion blur exist, with 5.2 fixes for undefined behaviour in polygonal bokeh and over-blurred backgrounds under motion blur — [Blender 5.2 EEVEE notes](https://developer.blender.org/docs/release_notes/5.2/eevee/)
- EEVEE panoramic cameras (5.3) do not support DoF or ray tracing — [Blender 5.3 EEVEE notes](https://developer.blender.org/docs/release_notes/5.3/eevee/)
- EEVEE render passes do not carry the accumulated refinement for DoF/motion blur, so doing DoF/MB in comp from passes is lower fidelity *(legacy EEVEE observation; likely still relevant for pass-based comp)* — [Blender Studio blog](https://studio.blender.org/blog/rendering-snow-parkour-animation-with-eevee)
- VSE Compositor modifier (5.0) applies node effects such as chromatic aberration and vignette directly to strips — [It's FOSS](https://itsfoss.com/news/blender-5-0-release/)
- In DaVinci Resolve, film grain (OFX), lens flare/lens blur, halation and the Film Look Creator (halation, bloom, grain, flicker, gate weave, vignetting) are reported as **Studio-only** *(secondary sources)* — [CineD](https://www.cined.com/davinci-resolve-an-in-depth-comparison-between-the-free-and-studio-version/); [Artlist](https://artlist.io/blog/davinci-resolve-free-vs-studio/); [MakeUseOf](https://www.makeuseof.com/davinci-resolve-free-vs-studio-differences/)

### Inferences
- Do DoF and motion blur **in-render** (EEVEE accumulates them per sample) rather than from Z/vector passes, because pass-based DoF/MB is lower fidelity.
- Keep chromatic aberration subtle: low Dispersion with Fit on, mostly visible at frame edges. Strong CA reads as "cheap". Combine with Ghosts/Streaks only on lantern highlights.
- Grain is best added last, after any upscaling (Topaz/AI), so the upscaler does not "clean" or smear it. With Resolve Free, generate grain in Blender's compositor (noise texture overlay in the effects stack) or use a grain plate overlay.

### Gaps
- No sourced focal-length/camera-move guidance specific to game cinematics or 9:16 framing was found. (Common unsourced practitioner heuristics, e.g., 24–35 mm for establishing shots and 50–85 mm for character close-ups, are NOT verified here.)
- No sourced info on Blender camera-shake add-ons (e.g., Camera Shakify) compatibility with 5.x.
- Blender has no native anamorphic oval-bokeh option documented in the pages fetched. Typical workarounds (non-uniform camera aperture ratio) were not verified for EEVEE Next.
- No native halation node was found. Halation would have to be built (Glare highlights → red-tinted blur → add) or done in Resolve Studio.

## 6. Post: DaVinci Resolve (free) grading, Fusion, After Effects, sharpening/upscaling

### Takeaway
Resolve Free can grade linear EXRs and do colour-managed work, including the OCIO node in Fusion per forum workflows. Several "film look" tools (Film Grain OFX, Halation, Film Look Creator, temporal/AI noise reduction) are Studio-only. Upscaling and sharpening (Topaz etc.) were not verified with primary sources here.

### Cited Findings
- Free vs Studio: Film grain, camera blur, lens flare and lens blur OFX are not in Free. Halation is Studio-only, within the Film Look Creator. Free has only basic "Remove Noise". Studio has Temporal NR and AI Spatial/UltraNR. A 2026 comparison references Resolve **21.1/21.2** *(secondary sources)* — [CineD](https://www.cined.com/davinci-resolve-an-in-depth-comparison-between-the-free-and-studio-version/); [Artlist](https://artlist.io/blog/davinci-resolve-free-vs-studio/); [MakeUseOf](https://www.makeuseof.com/davinci-resolve-free-vs-studio-differences/); [Neat Video blog](https://www.neatvideo.com/blog/post/noise-reduction-davinci-resolve)
- Matching Blender's AgX in Fusion: OCIO Colorspace node using the Blender config reproduces the Blender look *(forum)* — [Blender Artists, Working in AgX](https://blenderartists.org/t/working-in-agx-color-management/1408582)
- Blender's own compositor/VSE can now do much of the finishing: an effects stack (5.3), playback caching up to 2× faster on GPU (5.3), and the VSE compositor modifier (5.0) — [Blender 5.3 Compositor notes](https://developer.blender.org/docs/release_notes/5.3/compositor/); [It's FOSS](https://itsfoss.com/news/blender-5-0-release/)
- The 5.0 pipeline can save HDR and wide-gamut images/video — [Blender 5.0 Color Management notes](https://developer.blender.org/docs/release_notes/5.0/color_management/)

### Inferences
- For a solo creator on Resolve Free: do bloom, CA, vignette and grain in Blender's 5.3 effects stack, and do primary/secondary grading (lift/gamma/gain, qualifiers on lanterns, power windows for faces) in Resolve Free. Upgrade to Studio only if Film Look Creator/halation or temporal NR becomes essential.
- Render at native 1080×1920 (or 1440×2560 if time allows) instead of relying on AI upscaling. Instagram recompresses heavily, and AI upscalers can introduce shimmering in fog gradients (inference; see Gaps).

### Gaps
- No sourced data on Topaz Video (current version, models, pricing) or on its behaviour with CG fog/grain.
- No After Effects-specific workflow sources were fetched.
- No primary Blackmagic feature list for Resolve 21 was fetched.

## 7. AI enhancement passes (Runway Aleph, Kling, Luma, Krea, Magnific, ComfyUI/Wan): use, consistency, cost, Instagram disclosure

### Takeaway
Creators use AI video-to-video in two ways. Hosted restyle models (Runway **Aleph 2**, priced at **28 credits/s ≈ $0.28/s** via API) push realism on Blender renders. Open-source **ComfyUI + Wan VACE** workflows use Blender depth passes (or Depth Anything) as control. Temporal flicker and identity drift are the main problems: ComfyUI added a Video Deflicker node, and clips must be generated in short segments. On Instagram, a **photorealistic** video "materially edited using AI" must carry the **AI content** label, or it becomes **ineligible for Reels/Feed recommendations**. A pure Blender render (no generative AI) or minor edits like colour correction do not need it.

### Cited Findings
**Tools and workflows**
- Runway **Aleph** restyles existing footage from a text prompt ("add, remove, restyle, relight"). **Aleph 2** builds on Gen-4 Aleph for higher fidelity while keeping source structure. Runway help reportedly limits Aleph to **5 s per generation** (first 5 s used) and crops unsupported resolutions *(search summary of Runway help/partner docs)* — [Krea docs: Runway Aleph](https://docs.krea.ai/api-reference/video/runway-aleph.md); [Comfy hub: Runway Aleph2 video edit](https://comfy.org/hub/workflows/runway-aleph2-video-edit/); [Layer.ai: Runway Aleph 2](https://layer.ai/models/runway-aleph2.md)
- Aleph 2 pricing: **28 credits per second, 56-credit minimum per generation**, credits $0.01 each (Runway API docs). A web tracker shows 140 credits per 5 s. A third-party guide claims a 30 s clip cap (unverified). OpenRouter lists a model id "aleph-2-20260729" — [Runway API pricing docs](https://docs.dev.runwayml.com/guides/pricing/); [OpenRouter: Aleph 2](https://openrouter.ai/runway/aleph-2-20260729); [Atlas Cloud](https://www.atlascloud.ai/blog/tips/runway-aleph)
- Anecdotal 3D→AI pipeline: build a 3D scene, program a camera move, render or screen-record it, extract the first frame as a style reference, then restyle in Runway. The author says it "works off the 3D structure very well" (used Three.js and Runway Restyle on Gen-3, not Aleph) — [LinkedIn post](https://cy.linkedin.com/in/georgeadamia)
- **Blender → ComfyUI AI Renderer 2.0** workflow (RunComfy): Wan 2.1 VAE, **Wan VACE** (WanVideoVACEStartToEndFrame) and **Depth Anything 3** for "temporally consistent depth control". Frame counts must follow Wan's **4n+1** rule to avoid tail artifacts — [RunComfy workflow](https://www.runcomfy.com/comfyui-workflows/blender-to-comfyui-ai-renderer-2-0-workflow-cinematic-video-output)
- Japanese RunComfy guide: in Blender's Compositing tab, route the depth output through **Map Range** to normalize into a black-white gradient for ControlNet/VACE input — [RunComfy JA: BlenderとComfyUIを使ったAIレンダリング](https://www.runcomfy.com/ja/comfyui-workflows/ai-rendering-3d-animations-with-blender-and-comfyui)
- Wan 2.2 Fun VACE video-to-video style transfer and Wan 2.2 14B Fun Control use depth/pose control. Official ComfyUI VACE docs describe preserving motion/timing while restyling — [StableDiffusionTutorials: Wan2.2 Fun VACE](https://www.stablediffusiontutorials.com/2025/09/wan2.2-vace-fun.html); [ComfyUI docs: Wan VACE](https://docs.comfy.org/tutorials/video/wan/vace.md); [Nathan Shipley VACE guide](https://nathanshipley.notion.site/Guide-VACE-with-Wan-2-2-in-ComfyUI-27191e115364802186aacc04c00d71f3)
- ComfyUI v0.46 added a **Video Deflicker** node that tracks motion between frames and levels each frame against its neighbours — [Tech Picks (JA)](https://techpicks.dev/blogs/42adcf88-1423-8113-bb03-cf66056db91b)
- Practitioner comment: a depth ControlNet stabilizes the scene "to certain extent". Unwanted objects in the depth video still influence generation, so masking or inpainting is needed *(YouTube comment)* — [YouTube: ComfyUI + Wan VACE](https://www.youtube.com/watch?v=IybDLzP05cQ)
- Industry use: BOT VFX blended FLUX.2 Klein and Wan with a traditional Maya–Nuke pipeline for the drama *Young Washington* (Nov 2026) — [CG Channel Nov 2026 index](https://www.cgchannel.com/2026/11/)

**Instagram disclosure (official Help Center, fetched)**
- "Meta requires you to label content you share that has a **photorealistic** image or video, or realistic-sounding audio that has been digitally created or **materially edited using AI**" — [Instagram Help: Label AI content](https://help.instagram.com/761121959519495/?cms_platform=iphone-app&helpref=platform_switcher)
- Penalty: "If you do not label content as required, your content becomes **ineligible for recommendations**... Reels or Feed recommendations. If you consistently choose not to label... your profile may also become ineligible" — [Instagram Help](https://help.instagram.com/761121959519495/?cms_platform=iphone-app&helpref=platform_switcher)
- No label required for: "Video of an outdoor landscape, created in a style resembling a cartoon", art that looks hand-drawn, animated or painted, and "Content with minor edits, such as background blurring, beauty filters, or color correction" — [Instagram Help](https://help.instagram.com/761121959519495/?cms_platform=iphone-app&helpref=platform_switcher)
- Auto-labeling: content with industry-standard AI signals (including third-party tools) gets an **AI content** label. Content signaled as only *modified* with AI does not get the label on the post, but the info appears in the post's Options menu. Labeling is a toggle **"Add AI label"** when creating a reel — [Instagram Help](https://help.instagram.com/761121959519495/?cms_platform=iphone-app&helpref=platform_switcher)
- Separate **AI-generated profile** label (renamed from "AI creator"). Instagram began limiting reach of accounts featuring AI-generated people without the label (reported late Aug/early Sep 2026; exact date differs between outlets) — [TechCrunch](https://techcrunch.com/2026/08/31/instagram-puts-new-limits-on-undisclosed-ai-profiles/); [TechRepublic](https://techrepublic.com/article/news-instagram-ai-generated-profile-label-recommendations/)

### Inferences
- Cost example: a 15 s reel through Aleph 2 ≈ 15 × 28 = 420 credits ≈ **$4.20 per pass** at API rates. Iterations (typically several per shot) multiply this. With 5 s/generation limits, a reel needs 3+ segments that must match each other, which is a consistency risk at cuts.
- A fully Blender-rendered fantasy scene arguably falls outside the AI-label requirement. It is CG, not "AI-created", and "game-cinematic" stylization is not hand-drawn, so this is not a clean exemption. Once a generative video-to-video realism pass is applied to a photoreal person + creature, the "materially edited using AI" clause likely applies, and leaving it unlabeled risks losing Reels recommendations. Using the "Add AI label" toggle is the low-risk default whenever generative AI touches the pixels.
- For consistency, use the AI pass on **short single shots** with locked seeds and reference frames. Prefer depth/normal/edge passes exported directly from Blender (exact, flicker-free) over monocular depth estimation. Apply deflicker afterwards, and composite the AI pass back over the Blender render with masks (e.g., only on skin/fur/foliage) instead of replacing the whole frame.

### Gaps
- No primary-source current pricing or limits were gathered for **Kling, Luma (Ray), Krea, Magnific (video upscaler)**.
- No sourced, quantified flicker comparison between Aleph, Kling and Wan on CG input.
- Runway's help article on Aleph limits returned 404 when fetched. Limits are from search summaries.
- Whether C2PA metadata written by Runway/Kling triggers Instagram auto-labels for *edited* (vs generated) content was not verified.

## 8. Unreal Engine 5 as alternative or complement

### Takeaway
UE **5.8** (released 23 Jun 2026) is described by Epic as the last major UE5 release before UE6. Movie Render Graph and MegaLights are production-ready, and a new **Lumen Lite** (beta) runs at ~2× the speed of high-quality Lumen. MetaHumans are licensed for use in any engine/DCC (since the UE 5.6 license change), free under $1M revenue. Megascans-via-Fab licensing for use outside UE is confusing in community sources. For a solo creator focused on a single stylized 9:16 reel, Blender EEVEE gets most of the "UE look" with less pipeline overhead. UE wins when you need MetaHuman faces, Nanite-scale environments, or real-time iteration on many lights.

### Cited Findings
- UE 5.8 is available (announced 23 Jun 2026; patch releases up to 5.8.4). **Movie Render Graph** is production-ready (graph-based cinematic rendering, render layers, post controls, redesigned Queue window). **MegaLights** is production-ready, with a light-finder tool, ray visualizer and shadow-caster mismatch views. **Lumen Lite (Beta)** uses probe-occluded irradiance fields and runs at "twice the speed of Lumen's high-quality mode", targeting 60 fps on PS5. Experimental Substrate Toon Shading. "5.8 is the last planned major UE5 release before UE6" — [Epic: UE 5.8 is now available](https://www.unrealengine.com/en-US/news/unreal-engine-5-8-is-now-available); [UE 5.8 release notes](https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-8-release-notes?lang=en-US); [Epic forum](https://forums.unrealengine.com/t/unreal-engine-5-8-released/2729274.md)
- MetaHumans "can be used with any engine or creative software" (e.g., Blender, Maya). MetaHuman is part of the standard UE license, free under **$1M USD** revenue. MetaHuman characters/animations are "non-engine products", so using them in other engines incurs no 5% UE royalty. It is unclear whether the change applies to pre-5.6 MetaHumans — [MetaHuman license](https://www.metahuman.com/en-US/license); [Creative Bloq](https://www.creativebloq.com/3d/metahuman-just-broke-free-from-unreal-engine-5-why-everyone-can-now-create-lifelike-characters); [CG Channel, Jun 2025](https://www.cgchannel.com/2025/06/you-can-now-sell-metahumans-or-use-them-in-unity-or-godot/); [Epic forum: licensing changes](https://forums.unrealengine.com/t/licensing-changes-to-metahumans/2547356)
- Megascans/Fab: community sources conflict. Some say legacy Megascans claimed for UE carry UE-only terms; others say Fab assets use the Fab Standard License (usable outside UE). Users are directed to the Fab license FAQ and EULA — [Epic forum: Megascans License?](https://forums.unrealengine.com/t/megascans-license/2081542); [Epic forum: commercial licenses](https://forums.unrealengine.com/t/commercial-licenses/2693485.md)
- Gnomon's Nov 2026 UE5 intro course covers Lumen, Nanite, Movie Render Graph/Queue, Sequencer and Substrate, which confirms these as the current cinematic stack — [CG Channel Nov 2026 index](https://www.cgchannel.com/2026/11/)

### Inferences
- **Blender→UE5 complement pattern:** model and rig the creature, and set dress the shrine, in Blender. Export FBX/USD to UE 5.8 for Lumen/MegaLights lighting of many lanterns, and use the MetaHuman for the human lead. Render EXR via Movie Render Graph, then grade in Resolve with the same ACES/AgX choice as the Blender shots.
- **Stay in Blender** if the reel is short (≤30 s), the human is stylized or seen at mid/long distance, and EEVEE fog + Bloom already reads as "game cinematic". UE adds learning and pipeline cost (asset conversion, material rebuild, shader compile), and Blender 5.3 now has one-click Bloom and Material Lighting nodes.
- **Choose UE5** if photoreal close-ups of the human face are central (MetaHuman + Animator), if the scene needs hundreds of shadowed lights (MegaLights), or if heavy vegetation density benefits from Nanite. In those cases the "AAA" look is native to UE.
- With UE6 announced as next, a template built around UE 5.8 may need migration in 2027. Blender 5.2 LTS (supported to Jul 2028) is the more stable long-term template base.

### Gaps
- No sourced UE 5.8 Movie Render Graph render-time numbers for a comparable fog/volumetric shot.
- No authoritative, current Fab EULA text was fetched, so Megascans-in-Blender licensing remains unresolved.
- UE6 preview status as of Dec 2026 was not verified.
- Blender→UE interchange specifics (USD vs FBX, material conversion add-ons) were not researched.
