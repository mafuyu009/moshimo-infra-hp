# Fantastical Japanese Shrine (神社) Environment in Blender — for a 9:16 "person vs. Kirin" confrontation cinematic

Research date: 2026-12-05. Prices and terms are dated where the source gave a date. Method note: in this session, WebFetch could not reach superhivemarket.com, fab.com or digitalproduction.com (DNS blocked by session network policy). Pages from those hosts were read with the Firecrawl scraper where possible; otherwise the claims come from search-result summaries and are marked "(search summary, not opened)".

---

## 1. Asset sources (Fab/Megascans, KitBash3D, Superhive, BlenderKit, Poly Haven, Sketchfab, BOOTH, CGTrader/TurboSquid) and licensing for Blender + social media

### Takeaway
As of mid-November 2026 the **entire Quixel Megascans library is free again on Fab** under the Fab Standard License. That license allows commercial projects in any tool, so Megascans is the default source for scanned rocks, ground, bark and moss. For the shrine itself, the cheapest ready-made Blender-native option is the **"Japanese Shrines – Assets Kitbash Library" on Superhive ($18, Royalty Free, 60+ assets, Cycles and EEVEE)**. Procedural add-ons from about $10–17 can generate torii, halls and sandō approaches. KitBash3D's **Shogun** (Edo) kit ($245) is the premium option. I found no Kyoto- or shrine-specific KitBash3D kit.

### Cited Findings
**Fab / Quixel Megascans**
- Quixel announced that the full Megascans catalogue on Fab is free again, with listing updates finishing on 12 Nov 2026. Most of the library had gone back behind price tags in January 2025, leaving an initial free selection of more than 1,500 assets. — [Digital Production, 13 Nov 2026](https://digitalproduction.com/2026/11/13/quixel-megascans-free-again)
- Scale and formats: more than 23,000 assets. Meshes come in formats such as FBX and glTF, "so the files can go into compatible tools outside Unreal". — [Digital Production, 13 Nov 2026](https://digitalproduction.com/2026/11/13/quixel-megascans-free-again)
- The Fab Standard License allows commercial projects and sharing with collaborators working on the project. Standalone redistribution of the assets is prohibited. Quixel says the updated terms permit training AI models on Megascans and Megaplants. — [Digital Production, 13 Nov 2026](https://digitalproduction.com/2026/11/13/quixel-megascans-free-again)
- Megascans or Quixel Bundle purchases made on or after 1 Jan 2025 will be refunded to the buyer's Epic Account Balance by the end of 2026, after the buyer accepts the latest terms. — [Digital Production, 13 Nov 2026](https://digitalproduction.com/2026/11/13/quixel-megascans-free-again)
- Quixel **Megaplants** is a separate free procedural vegetation library for **Unreal Engine 5.7 and later only**: Nanite assets for the Procedural Vegetation Editor. For a Blender scene, use Megascans and not Megaplants. — [Digital Production, 13 Nov 2026](https://digitalproduction.com/2026/11/13/quixel-megascans-free-again)
- Fab in Launcher (Windows/macOS) handles downloads and export to supported DCCs. Quixel Bridge still serves previously acquired legacy assets. — [Digital Production, 13 Nov 2026](https://digitalproduction.com/2026/11/13/quixel-megascans-free-again)
- Caveat on legacy assets: Megascans downloaded through Bridge under the old Epic Content License could only be used for free in Unreal Engine. A forum reply advises re-acquiring them on Fab so that the Standard license applies. — [Unreal Engine forums: Megascans License?](https://forums.unrealengine.com/t/megascans-license/2081542) (search summary, forum-level source)
- Japan-specific Megascans on Fab: "Japanese Cedar Tree Trunk" (open mesh, ~0.47×0.56×1.96 m, 5587 px/m) and two "Japanese Mossy Boulder" listings (closed meshes, one with a fuzz map). — Fab listings [b40ccf58…](https://www.fab.com/listings/b40ccf58-cd3d-4761-9588-0398b7ea5604), [73f4d998…](https://www.fab.com/listings/73f4d998-00e7-4356-85ea-c8c1e9be1c4f), [eb51bbdc…](https://www.fab.com/listings/eb51bbdc-7038-4142-9184-af26e0fb2280) (search summary, not opened; it was not clear which ID is which asset). I found no dedicated "Japan collection" page.

**KitBash3D**
- **Shogun** covers Edo/Tokugawa Japan: markets, temples, castles, inns, tea houses, dojos, cemetery, bath house, **shrine, gates, lanterns** and more. The listing says it is aimed at cinematics, including in Unreal Engine 5. — [KitBash3D: Shogun](https://kitbash3d.com/products/shogun); [KitBash3D blog: Behind the Kit – Shogun](https://kitbash3d.com/a/blog/shogun-edo-japan-3d-assets-behind-the-kit)
- Price seen: **$245** on the KitBash3D cart page (current-ness not confirmed). Minimum specs: 6-core CPU, 8 GB VRAM, 32 GB RAM, ~15 GB disk per kit. Kits download "in any of the formats we offer", with Cargo 1-click import into DCCs. There is also an "Unlimited" subscription; I did not find its price. — [KitBash3D cart: Shogun](https://cart-checkout.kitbash3d.com/products/shogun); [KitBash3D Unlimited](https://kitbash3d.com/pages/unlimited) (search summary)
- KitBash3D's other Japan kit, **Japanese Neighborhoods**, is modern: shops, tea houses, hotels. — [KitBash3D: Japanese Neighborhoods](https://kitbash3d.com/products/japanese-neighborhoods)

**Superhive (formerly Blender Market)**
- **Japanese Shrines – Assets Kitbash Library** (BlackDeer Studio / BlackDeerPD): "over 60 high-quality assets, including buildings, torii gates, lanterns, stairs, fences, and decorative elements". Lantern colours can be customised. A **Geometry Nodes rope** asset imitates shrine ropes with offerings, with controls for thickness, length, shape, offering size/rotation and subdivision. EEVEE + Cycles, Blender 3.4–4.3. **$18**, **Royalty Free** license, 300+ sales, 4 ratings, published "almost 2 years ago" (≈ early 2025). Blender-only support. — [Superhive listing (scraped 2026-12-05)](https://superhivemarket.com/products/japanese-shrines---assets-kitbash-library)
- **Sugoi Japanese Temple Generator** (KacaDev, **$9.99**): torii in **Myōjin and Shinmei** styles plus a **Kasuga-style stone lantern**. Torii panel controls style, pillar spacing, height, radius and wood colour. Requires Blender 4.2+. It is a Python generator that writes a normal mesh, not Geometry Nodes. — [Superhive: Sugoi Japanese Temple Generator](https://superhivemarket.com/products/ultimate-japanese-temple-generator); [FAQ](https://superhivemarket.com/products/ultimate-japanese-temple-generator/faq) (search summary)
- **Japanese District Builder** (NORELL, **$16.99**): its shrine assembly includes a torii, a prayer hall, and a paved approach with stone lanterns. The torii, hall, approach, stairs or lantern can each be generated separately. **Japanese Village Builder** (NORELL, $16.99) is similar and is Blender Extension compatible. — [Japanese District Builder docs](https://superhivemarket.com/products/japanese-district-builder/docs); [Japanese Village Builder FAQ](https://superhivemarket.com/products/japanese-village-builder/faq) (search summary)
- **Japanese Myojin Torii** single model, **$8**, Blender 4.2, PBR textures. — [Superhive: Japanese Myojin Torii](https://superhivemarket.com/products/japanese-myojin-torii/docs) (search summary)

**Poly Haven / BlenderKit**
- Poly Haven: all assets are **CC0** and may be used for any purpose, including commercial work, with no attribution required. You only may not claim authorship or relicense the assets. — [Poly Haven License](https://polyhaven.com/license); [Poly Haven FAQ](https://docs.polyhaven.com/en/faq)
- BlenderKit: everything downloaded may be used commercially. The **Royalty Free** license bars reselling the assets themselves, but rendered products may be sold. Some assets are **CC0**. — [BlenderKit Licenses](https://www.blenderkit.com/docs/licenses/); [Licensing FAQ](https://www.blenderkit.com/docs/licenses/licensing-faq/)
- BlenderKit pricing conflicts: the pricing page shows Full at **$9/month**, while a Feb 2023 notice gave **$14.9/month** monthly or $9/month billed yearly. — [BlenderKit pricing](https://www.blenderkit.com/plans/pricing); [BlenderKit price increase, 14 Feb 2023](https://www.blenderkit.com/articles/price-increase/)

**Sketchfab / CGTrader / TurboSquid / RenderHub / Unity**
- Sketchfab has a "Japanese shrine" model under **CC Attribution** (credit required). — [Sketchfab: japanese shrine](https://sketchfab.com/3d-models/japanese-shrine-56baeb7b13ba4238a2f54c363e7a3e0b) (search summary)
- CGTrader sells many shrine assets under its Royalty Free license, e.g. "15 Japanese Shinto Shrine Props – VOL 01", "Japanese shrine Mito Hachimangu", "temizuya japanese shrine", and a Blender .blend with **Kasuga, Hachiman and Myōjin** torii. — [CGTrader: 15 Shinto Shrine Props](https://www.cgtrader.com/3d-models/exterior/landscape/15-japanese-shinto-shrine-props-game-asset); [CGTrader: Kasuga/Hachiman/Myojin torii](https://cgtrader.com/product/japanese-torii-in-styles-of-kasuga-and-hachiman-and-myojin); [CGTrader: temizuya](https://www.cgtrader.com/3d-models/character/woman/temizuya-japanese-shrine) (search summary)
- TurboSquid: "Japanese Architecture Megapack: 59 Buildings Kitbash". — [TurboSquid](https://www.turbosquid.com/de/3d-models/3d-japanese-architecture-megapack-59-buildings-kitbash-2610924) (search summary)
- Unity Asset Store has a "Japanese Shrine Pack" modelled on a Hachiman shrine (八幡神社) and a "Japanese Shrine Kit". — [Unity: Japanese Shrine Pack](https://assetstore.unity.com/packages/3d/props/exterior/japanese-shrine-pack-184069); [Unity: Japanese Shrine Kit](https://assetstore.unity.com/packages/3d/environments/historic/japanese-shrine-kit-75487) (license terms for non-Unity use not checked)

**BOOTH (Japanese marketplace)**
- BOOTH listings found: a stone-lantern (灯籠) set of 3 by auur-blender (FBX + .blend); "[VRChat対応] 小さな神社" by rootgentle (two torii types added; **redistribution and resale prohibited**); a 和風神社セット of props (wooden signboard, storage box, bucket, straw bundles, stone lantern) meant for Blender work; and mochimarket's free "夏神社" (shrine + torii). — [BOOTH 4362368](https://booth.pm/en/items/4362368); [BOOTH 5653746 小さな神社](https://rootgentle.booth.pm/items/5653746); [BOOTH 3909474](https://booth.pm/en/items/3909474); [BOOTH 8734085](https://booth.pm/en/items/8734085); [BOOTH 3617918](https://booth.pm/en/items/3617918); [BOOTH 8699992 和風小物](https://booth.pm/en/items/8699992) (search summary; the mapping of item IDs to products is uncertain except 5653746 and 8699992)
- I found no BOOTH product bundling **狛犬 (komainu)** in these results.

### Inferences
- Megascans' Standard License permits commercial projects and the restriction is on *standalone redistribution*. Rendering assets into a vertical video for social media therefore appears to be allowed. Re-acquire any legacy Bridge assets on Fab first so that the Standard License covers them.
- Suggested stack: Superhive shrine kit ($18) for the hero buildings, torii, lanterns and rope. Use a generator (Sugoi/NORELL) for torii variants and the sandō. Megascans (free) for ground, rocks, moss boulders and cedar bark. Poly Haven (CC0) for HDRIs and filler. A 1–2 shot cinematic does not need KitBash3D Shogun ($245).
- Asset packs are often only "Japanese-flavoured". Every hero element should be checked against Section 3 before use: torii type consistency, shimenawa twist, shide shape, komainu pairing.

### Gaps
- Could not open the official [Fab EULA](https://www.fab.com/eula) text directly (host blocked). The license points above rely on Digital Production's summary and forum posts.
- No 2026 list price found for Geo-Scatter or KitBash3D Unlimited. KitBash3D's $245 Shogun price is undated.
- Did not verify BlenderKit's "editorial" vs "royalty-free" distinctions or individual Sketchfab/CGTrader license texts.
- No authoritative Kyoto-specific or Fushimi-Inari-style pack found on Fab in this pass.

---

## 2. Vegetation and scattering (cedar/moss forest, sakura, bamboo) and performance for heavy scenes

### Takeaway
For a cedar (杉) and moss shrine forest in Blender, a practical stack is: **botaniq** (polygoniq) or Poly Haven for trees and ground cover, **Geo-Scatter** with the free **Biome-Reader** for biome scattering, and Megascans for moss boulders, cedar bark and ground. A 2026 Blender shrine render shows two cheap tricks: shape volumetrics only along the light path, and use **image-plane billboards** for mid and far forest layers. In EEVEE, volumetric cost depends on the view frustum and is VRAM-heavy, so tune the custom depth range and light clamping.

### Cited Findings
- **botaniq 7.1** (Aug 2025) tiers: Starter (~4% of assets) $1.99, Lite (~42%) $49.99, Full $129, Studio from $249.99. — [CG Channel, 9 Aug 2025](https://cgchannel.com/2025/08/polygoniq-releases-botaniq-7-1-for-blender/)
- Conflicting Superhive pricing: Lite $39.99, Full $99.99, 2–5 seat studio $199.99. — [Superhive: botaniq](https://superhivemarket.com/products/botaniq-trees/ratings?page=1) (search summary); see also [Digital Production on botaniq 7.1](https://digitalproduction.com/2025/08/11/botaniq-7-1-plants-global-reach-in-blender/)
- botaniq 7.2.0, dated 2026-01-14, added 67 assets (51 models, 16 curve scatters), mostly decorative grasses. — [polygoniq botaniq docs](https://docs.polygoniq.com/botaniq/7.0.0/troubleshooting/faq/) / [polygoniq](https://polygoniq.com/3d/botaniq/) (search summary)
- **Geo-Scatter 5.6** is sold on Superhive. A 50% "BLACK26" promotion ended 2 Dec 2026. The regular price was not shown. — [Superhive: Geo-Scatter](https://superhivemarket.com/products/scatter?num=2&src=on_sale) (search summary)
- **Biome-Reader** is free ($0+) on Gumroad, described as a tool to "install, read, and scatter biomes", with 143 ratings averaging 4.8. — [Gumroad: biome reader](https://bd3d.gumroad.com/l/biome-reader) (search summary)
- 2026 Blender shrine case study (Stanford CS148, summer 2026, "A Secluded Forest Shrine"):
  - Ground cover was scattered with a **Particle System with normal-aligned rotation** after a Geometry Nodes approach failed to sit flush on sloped, sculpted terrain.
  - Mid-ground trees and the distant forest were **transparent PNGs on image planes**, which added density without high-poly models.
  - Poly Haven trees and grass were appended. The ground material mixed moss and mud diffuse maps with Noise + Color Ramp.
  - The team kept adjusting tree placement and canopy so the torii and stairs stayed readable under dappled light.
  — [Stanford CS148 showcase PDF](https://web.stanford.edu/class/cs148/summer26/showcase/33.pdf)
- Ghost of Tsushima's environment lead (Joanna Wang) said the team **limited foliage variety**, **pushed colour values**, **increased translucency**, and **reduced noise on textures**. — [DualShockers: GoT Lead Environment Artist](https://www.dualshockers.com/ghost-of-tsushima-lead-environment-artist-details-how-they-crafted-the-world/) (search summary)
- EEVEE volumetrics (Blender manual):
  - Volumes are evaluated only inside the view frustum, using 3D textures with high VRAM use.
  - Automatic depth range can be noisy; a **custom depth range** improves precision.
  - **Light Clamping** reduces flicker and noise.
  - The Steps/distribution setting puts more samples near the camera.
  - Older manuals call volumetric shadows "very expensive".
  — [Blender Manual: EEVEE Volumes (4.2)](https://docs.blender.org/manual/en/4.2/render/eevee/render_settings/volumes.html); [Blender Manual: Volumetrics (2.81)](https://docs.blender.org/manual/en/2.81/render/eevee/render_settings/volumetrics.html)

### Inferences
- Cedar forest recipe: a few hero cedar trunks near camera (Megascans "Japanese Cedar Tree Trunk", or Poly Haven/botaniq conifers recoloured), the canopy kept mostly out of frame, and tall straight verticals only. Behind them, 2–3 depth layers of billboards or low-poly instances fading into fog. A 9:16 frame crops the tops anyway, so trunk rhythm matters more than canopy detail.
- Following Tsushima, limit species to cedar, moss, ferns and one accent (maple or a single sakura). Push saturation and leaf translucency rather than adding variety.
- Performance: instance via Geometry Nodes/Geo-Scatter with camera-frustum and distance culling. Use billboards past ~30–50 m. Bake or realize only hero areas. In EEVEE, restrict volumetric range to the shot depth.

### Gaps
- No current price or data found for **Graswald** or **The Grove** in this pass. No sakura- or bamboo-specific Blender asset packs were researched in depth.
- No authoritative benchmark numbers for Cycles vs EEVEE forest render times.

---

## 3. Architectural accuracy: Shinto shrine elements and materials

### Takeaway
Japanese viewers mainly read authenticity from a few correct signals:
- The **torii lineage**: 神明系 has a straight 笠木; 明神系 has a 笠木 whose ends curve upward, plus a 島木.
- A correct **precinct sequence**: 鳥居 → 参道 → 手水舎 → 狛犬 pair → 拝殿, with the 本殿 behind.
- Properly hung **しめ縄 + 紙垂**.
- **千木・鰹木** used only on the right roof style: they belong to the shaden roof, not the torii, and are typical of 神明造.
Vermilion (丹塗り) is customary but not universal. Stone and bare-wood torii are equally authentic.

### Cited Findings
- Torii fall into two broad families by whether the top lintel (笠木) curves. **神明系**: straight members, typified by Ise Jingū's torii, simplest and considered the oldest. **明神系**: the lintel ends curve upward, e.g. Fushimi Inari. One count gives **60+ torii types**. — [Discover Japan: 鳥居の種類](https://discoverjapan-web.com/article/114459); [livedoor: 鳥居がわかる](https://news.livedoor.com/article/detail/5243474/) (search summary)
- **千木 and 鰹木 are parts of the shrine building, not the torii.** **神明造** has a gabled (切妻造) "book face-down" roof, 千木 boards projecting at the gable ends, and 鰹木 logs on the ridge. Its prototype is Ise Jingū's 正殿. — [Discover Japan](https://discoverjapan-web.com/article/114459) (search summary)
- Reference glossary entries (JAANUS, Columbia): [shinmei torii 神明鳥居](https://projects.mcah.columbia.edu/jaanus/node/1244); [kashima torii 鹿島鳥居](https://projects.mcah.columbia.edu/jaanus/node/3269)
- Precinct elements (nippon.com, "神社のキホン"):
  - **参道** is often gravel (玉砂利) or stone paving.
  - **手水舎** is a radically simplified form of full-body misogi purification.
  - **狛犬** are lion-like guardians flanking the entrance or the 拝殿.
  - **本殿** houses the 神体; **拝殿** is where people worship. Some shrines have **no 本殿** and venerate a sacred mountain or tree through the 拝殿.
  - **しめ縄** marks something as sacred and pure.
  - **紙垂** are lightning-shaped folded washi strips on the しめ縄, marking the boundary of the sacred.
  — [nippon.com: 神社の基本](https://www.nippon.com/ja/views/b05201/) (search summary; Jinja Honchō primary page not retrieved)
- **Vermilion**: secondary sources explain 朱 as a colour that wards off evil or malign power. Inari shrines customarily paint shaden and torii vermilion. The 丹塗り pigment is traditionally **鉛丹 (red lead, Pb₃O₄)**, which also protects wood. **Not all torii are vermilion**: plain-wood and stone torii exist. — [Japaholic: Why is a torii red](https://en.japaholic.com/why-is-a-torii-red/); [japanese-products.blog](https://japanese-products.blog/2018/07/06/reason-torii-color-red); [マイナビ子育て](https://kosodate.mynavi.jp/articles/16483) (search summary; these are popular, not academic, sources)
- Construction notes from a 2026 Blender build:
  - Stone torii lintel curvature made with Loop Cut + Proportional Editing.
  - Shimenawa made from **3 circles in a triangle joined and twisted with Simple Deform (Twist/Bend)**.
  - Aged-copper roof and wood shaders built procedurally with no image textures.
  - Stone lantern hollow chamber made via Inset + Extrude, roof from a mirrored quarter.
  — [Stanford CS148 showcase](https://web.stanford.edu/class/cs148/summer26/showcase/33.pdf)

### Inferences
- Keep one torii family per approach: don't mix 神明 and 明神 on the same sandō. For a fantastical but authentic look, a weathered **vermilion 明神鳥居** at the sandō entrance with a stone 明神鳥居 or 神明鳥居 deeper in the forest gives a "layered sacred boundary" read.
- Use 千木/鰹木 only on a 神明造-style honden or hokora. Don't put them on a 流造-style haiden.
- Materials checklist:
  - Vermilion lacquer: slightly desaturated orange-red with chipped edges showing black undercoat or bare wood.
  - Weathered hinoki/sugi wood, greyed.
  - Copper roof with **緑青 (verdigris)** green patina streaking downward.
  - Moss concentrated on north faces and stone bases.
  - Granite lanterns and komainu with lichen.
  - Fresh white 紙垂 contrasting with an aged しめ縄.
- Japanese viewers notice details like 紙垂 folded as zigzags (not random paper strips), komainu as a pair (阿形 open-mouthed / 吽形 closed), and a plain wooden 扁額 plaque.

### Gaps
- Could not retrieve 神社本庁 or 文化庁 文化遺産オンライン primary pages. Terminology is from nippon.com and Discover Japan.
- No authoritative source found on **緑青 copper roofing** in this pass, nor on komainu 阿吽 conventions and shimenawa twist direction (左綯い/右綯い). These need verification before final use.
- Kirin (麒麟) is Chinese-origin imagery. I did not research its iconographic placement in Japanese shrines or temples.

---

## 4. Art direction for 幻想的 (mystical): fog, god rays, particles, lanterns, palettes; game and film references

### Takeaway
Across Sucker Punch's interviews and the 80.lv breakdowns, the recipe is consistent:
- **Motion everywhere**: wind in foliage, particles and cloth.
- **Bold, restrained palettes**: few species and a single signature accent colour.
- **"Living painting" minimalism**: strip distractions so the subject reads.
- **Atmosphere first**: clouds, fog, god rays.
- **Practical lights as secondary accents**: lanterns and candles.
In Blender, a thin volumetric volume placed only in the visible light path and a strong backlit sun (Cycles), with targeted spot fills instead of a brighter sun, produced convincing cedar-forest god rays.

### Cited Findings
- **Ghost of Tsushima**: an art-direction goal from the start was that **"everything needed to move"**, and wind was built into nearly every effect. The art director requested the Guiding Wind. — [PlayStation Blog VFX post via search](https://blog.playstation.com/?p=345372) (search summary; the original URL now 404s)
- GoT AD Jason Connell put **wind** "right up there" with **bold colors**. The goal was a world that feels like 1274 Japan while being "more expressive". — [DualShockers: GoT Art Director](https://www.dualshockers.com/ghost-tsushima-art-director/) (search summary)
- GDC 2021 (Bill Rockenbeck): Tsushima's wind prioritised volume over accuracy, using a constant main wind vector whose magnitude varies with time-varying Perlin noise. — [Game Developer: vorticles wind in GoT](https://gamedeveloper.com/design/using-vorticles-to-simulate-wind-in-i-ghost-of-tsushima-i-)
- GoT world building: research trips, nature sound recording, photo-scanning. "Natural beauty" and "manmade structures" were the two world pillars. — [PlayStation Blog, 9 Jul 2020](https://blog.playstation.com/2020/07/09/crafting-the-world-of-tsushima/)
- **Ghost of Yōtei** (AD Joanna Wang, Sept 2025):
  - Keeps the **"living painting" look inspired by the minimalism of Japanese art**: "By stripping away distractions, the main themes stand out more clearly, while details enrich the world."
  - Each region has its own seasonal feel and **colour palette**.
  - A signature **lemon-yellow** (not orange-yellow or egg-yellow) recurs in important places and is tied to ginkgo leaves.
  - Inspiration came from Japanese film, cinematography, photography and traditional art; the team studied how grass blades were painted in classical works.
  — [AUTOMATON WEST interview, 22 Sep 2025](https://automaton-media.com/en/news/how-does-ghost-of-yotei-feel-so-japanese-even-to-japanese-people-we-talk-to-the-devs-about-the-responsibility-of-making-games-outside-your-own-culture/)
- Yōtei emphasises bold colour, dramatic lighting and nature, "captured emotion over realism". Cited film influences: Lady Snowblood, 13 Assassins, Unforgiven, Yojimbo. — [GamesRadar](https://www.gamesradar.com/games/open-world/ghost-of-yoteis-art-director-wanted-the-rpg-to-look-like-a-living-painting-but-the-detail-required-stresses-even-me-out-when-the-wind-blows-the-trees-know-how-strong-the-wind-is); [MobileSyrup, 25 Sep 2025](https://mobilesyrup.com/2025/09/25/ghost-of-yotei-sucker-punch-joanna-wang-art-director-interview/) (search summary)
- 80.lv, autumn Japanese temple inspired by *Assassin's Creed Shadows*: atmosphere was built with **clouds, fog and god rays**, then **candles, lanterns and braziers were added as secondary lights**. Alignment was checked in Blender. — [80.lv](https://80.lv/articles/atmospheric-autumn-japanese-temple-inspired-by-assassin-s-creed-shadows) (search summary)
- 80.lv mountain shrine: **point lights around the lanterns** separate them from the background. — [80.lv](https://80.lv/articles/recreating-mountain-shrine-in-3d-inspired-by-journey-through-japan) (search summary)
- 80.lv Oni Shrine (Unity): "fog/volumetric light is the best to achieve a special atmosphere". — [80.lv](https://80.lv/articles/001agt-environment-production-oni-shrine-breakdown) (search summary)
- 80.lv, Artem Ostapchuk's Hokora (small shrine) environment inspired by Ghost of Tsushima (UE5, 25 Jun 2025): blockout first, then Nanite vegetation, vegetation movement, and a deliberately simple lighting setup. — [80.lv, 25 Jun 2025](https://80.lv/articles/breakdown-tranquil-forest-shrine-environment-inspired-by-ghost-of-tsushima)
- Other 80.lv references to study: a stylized torii scene with "Suzume vibes" (anime reference), and a stylized Japanese temple with day/night lighting. — [80.lv Suzume-vibes torii](https://80.lv/articles/peaceful-stylized-torii-gate-3d-scene-with-suzume-vibes); [80.lv day/night temple](https://80.lv/articles/stylized-japanese-temple-environment-with-day-night-lighting-in-ue5) (not opened)
- Blender god-ray recipe (Cycles, no compositing):
  - **Sun strength 120** as a strong backlight.
  - A **thin, elongated volumetric cube, density 0.004**, shaped to intersect only the light path the camera sees.
  - **Two spot lights** to restore readability on the torii and plaque instead of raising the sun, which "would have overexposed the volumetric fog".
  - Too much fog or direct light washes out the scene, so god rays need unobstructed light paths between trees.
  — [Stanford CS148 showcase, 2026](https://web.stanford.edu/class/cs148/summer26/showcase/33.pdf)

### Inferences (recipes, not copied assets)
- **Night / moonlight "神域" variant**:
  - Cool blue-cyan moon key from behind the shrine, rim-lighting the Kirin.
  - Warm 2200–2700 K stone-lantern point lights as the only warm sources.
  - Low ground fog (height-gradient volume in a thin slab) plus a few floating motes or fireflies near lanterns.
  - Vermilion torii kept as the single saturated accent, following Yōtei's one-signature-colour idea.
- **Dawn variant**:
  - Low sun raking through cedar trunks with a thin volume slab along the sandō for 天使の梯子 (god rays).
  - Wet stone from recent rain and drifting mist.
  - Restrained palette: desaturated greens, warm haze, vermilion accent.
- **Motion**: animate wind on shimenawa, 紙垂, foliage and fog (noise-driven, à la Tsushima). Subtle particle drift sells "living painting" even in a short clip.
- **Kirin as light source**: an emissive or iridescent mane and hooves glow (a common fantasy device), with the sandō reflecting it. This keeps the creature the brightest object and the human in silhouette.
- Okami, Sekiro, Elden Ring, Black Myth: Wukong and Rise of the Ronin were in the brief, but I found no primary art-direction sources for them in this pass (see Gaps).

### Gaps
- No primary GDC art-direction talk for Ghost of Tsushima found. The GDC source found is technical (wind).
- No primary sources gathered for **Okami, Sekiro, Elden Ring, Black Myth: Wukong, Rise of the Ronin**, or for anime films (e.g. Makoto Shinkai's *Suzume*, Ghibli) concept-art palettes. These remain unresearched.
- Concrete Blender EEVEE settings for fireflies and particles were not sourced.

---

## 5. Composition for a 9:16 vertical "confrontation" shot (人物と麒麟が相対する)

### Takeaway
I found no source specifically on 9:16 shrine confrontation staging. The cited Blender case study supports: an **off-centre, layered composition along a stair/sandō leading line**, a ~46 mm lens, a strong **backlight** for silhouettes, and **tree-occlusion tuning** so key architecture stays readable. The rest below is inference.

### Cited Findings
- The 2026 Blender shrine render used a **45.92 mm** main camera placed near the base of the stairs and offset slightly left for a "layered, non-symmetrical composition". The composition centres on a **strongly backlit staircase** with god rays. Tree placement and occlusion were tuned so the torii and staircase stayed readable. — [Stanford CS148 showcase](https://web.stanford.edu/class/cs148/summer26/showcase/33.pdf)
- Yōtei's AD credits Japanese film and cinematography (e.g. *13 Assassins*, *Yojimbo*, *Lady Snowblood*) as influences on staging and lighting. — [AUTOMATON WEST](https://automaton-media.com/en/news/how-does-ghost-of-yotei-feel-so-japanese-even-to-japanese-people-we-talk-to-the-devs-about-the-responsibility-of-making-games-outside-your-own-culture/); [MobileSyrup](https://mobilesyrup.com/2025/09/25/ghost-of-yotei-sucker-punch-joanna-wang-art-director-interview/)
- Yōtei's design also uses silhouette (Atsu's shamisen) so a character is "instantly recognizable even from a distance". — [AUTOMATON WEST](https://automaton-media.com/en/news/how-does-ghost-of-yotei-feel-so-japanese-even-to-japanese-people-we-talk-to-the-devs-about-the-responsibility-of-making-games-outside-your-own-culture/)

### Inferences
- **Vertical axis staging**: a 9:16 frame favours depth and height. Put the human low in the foreground third (back or ¾ view, small) and the Kirin higher up the sandō or stairs near the torii in the upper third. Scale contrast and the "looking up" eyeline make the creature feel divine.
- **Framing through the torii**: the torii's two pillars and lintel form a natural vertical frame-within-frame. Place the Kirin inside it and the human outside it to visualise the sacred/profane boundary that torii represent.
- **Leading lines**: the sandō paving, stone-lantern rows and cedar trunks converge to the Kirin. Lantern spacing gives rhythm.
- **Silhouette**: backlight both figures (moon or dawn sun behind the shrine). The human reads as a dark shape; the Kirin's horn, mane and tail have rim light or self-glow. Keep the shapes separated with no overlap.
- **Camera moves** (for a short reel):
  - Slow push-in up the sandō from behind the human (over-the-shoulder), ending framed through the torii.
  - Slow crane or tilt-up from the 紙垂 and shimenawa to the Kirin.
  - A slight dolly-zoom at the moment of eye contact.
  - Keep motion slow and let wind and particles provide life.
- Lens: ~35–50 mm for the reveal (the case study used ~46 mm); longer (85 mm+) for a compressed two-shot that stacks the human, torii and Kirin.

### Gaps
- No primary source on vertical (9:16) cinematic composition rules for this subject. Recommendations above are inference and should be validated with storyboard tests.

---

## 6. Cultural sensitivity and legal: real vs. fictional shrines, photography/likeness rules, respectful depiction

### Takeaway
Prefer an **invented, unnamed shrine** that uses authentic generic elements. Many real shrines regulate commercial photography and filming: Kasuga Taisha, for example, bans unauthorised advertising or commercial shoots and requires prior consultation. Priests and miko have portrait and privacy rights. Iconic sites (Fushimi Inari's torii tunnel, Itsukushima's floating torii) are instantly identifiable. Sucker Punch's practice of using Japanese advisors and studying Japanese art is a good respect benchmark.

### Cited Findings
- Many shrines and temples require permission or fees for commercial use of photos or video. At one Kyoto shrine, unauthorised commercial shooting "continues". Posting photos of priests (神職), miko or monks without consent raises **portrait-right and privacy** issues, according to a lawyer quoted in the article. — [弁護士JPニュース: 寺社で“無断撮影”](https://www.ben54.jp/news/3034) (date not shown on the scraped summary; written for the 初詣 season)
- Kasuga Taisha's filming notice prohibits product advertising or commercial shooting without prior permission, requires prior consultation, and requires permission before photographing or interviewing priests or miko. — [Kasuga Taisha 撮影注意事項 PDF](https://www.kasugataisha.or.jp/wp-content/uploads/2021/07/撮影注意事項（中国語）.pdf) (search summary)
- Some temples and shrines are reported to restrict even exterior photography and charge commercial shooters. — [Money Forward / ben54 via search](https://biz.moneyforward.com/contract/basic/2516/) (search summary)
- A 2021 court case related to **Kifune (貴船) Shrine** ended with the plaintiff's claims dismissed. I did not verify the issues in dispute. — [Courts of Japan, hanrei 090667](https://www.courts.go.jp/app/files/hanrei_jp/667/090667_hanrei.pdf) (search summary)
- Photogrammetry-based shrine assets are sold on the Unreal marketplace (CGWorld interview). — [CGWorld, Dec 2019](https://cgworld.jp/interview/201912-motonak.html) (search summary)
- Joanna Wang: "Creating something outside your own culture is never easy, and it comes with the responsibility to portray things respectfully." The team relied on Japanese advisors and research trips. — [AUTOMATON WEST, 22 Sep 2025](https://automaton-media.com/en/news/how-does-ghost-of-yotei-feel-so-japanese-even-to-japanese-people-we-talk-to-the-devs-about-the-responsibility-of-making-games-outside-your-own-culture/)

### Inferences
- **Invent the shrine**: no real shrine name on the 扁額 plaque, no real 神紋 (crest), no exact replica of a famous layout. The Stanford project traced a real plaque ("熊野宮"); avoid that for public social media.
- If you photograph real shrines for textures or reference, follow each shrine's rules. Don't capture priests, miko or worshippers, and avoid using real-shrine photos directly as textures without permission. Megascans, Poly Haven and similar sources are safer.
- Respectful depiction:
  - No violence or desecration of the honden or shintai.
  - Don't have characters walk on 鳥居 or sit on the 賽銭箱.
  - Have the human walk the side of the sandō rather than the centre (正中, said to be the deity's path). This last convention was not sourced in this pass; verify it.
- The Kirin is Chinese-derived iconography. Placing it at a Shinto shrine is a fantasy blend, which is fine for fiction, but avoid implying it is a specific shrine's 祭神.

### Gaps
- No definitive Japanese legal analysis was found on whether a **CG reconstruction of a real shrine's exterior** needs permission. Building exteriors are generally not protected as works in many cases, but this was not confirmed here; ask a lawyer for commercial use.
- Fushimi Inari and Itsukushima filming and commercial-use policies were not individually retrieved.
- 神社本庁 guidance on depictions in media was not found.

---

## 7. Existing tutorials and breakdowns (Blender / Japanese shrine), with dates

### Takeaway
Dedicated **Blender** shrine tutorials are scarce. Most structured courses target UE5. The most useful Blender-specific material: the 2026 Stanford Blender shrine write-up (a recipe with numbers), 3D Tudor's Skillshare course "Stylized Japanese Environments in Blender", Superhive generator docs, and BOOTH Geometry Nodes guidebooks in Japanese. I found no well-indexed Japanese-language YouTube Blender 神社 tutorial in this pass.

### Cited Findings
- **Stanford CS148 (summer 2026)**, "A Secluded Forest Shrine": a full Blender/Cycles breakdown (torii, shimenawa, cedar stairs, volumetric god rays). It lists six YouTube videos the authors consulted for Geometry Nodes, shimenawa construction, name-tag modelling and wet-forest environments. — [PDF](https://web.stanford.edu/class/cs148/summer26/showcase/33.pdf)
- **3D Tudor**, "Stylized Japanese Environments in Blender" (Skillshare). — [Skillshare](https://www.skillshare.com/en/classes/stylized-japanese-environments-in-blender/580010511) (date not captured)
- UE5 shrine courses for the workflow: UNF Games' free YouTube "Unreal Engine 5 Environment Tutorial – Japanese Shrine" (light mixing, post-processing, optimisation); Aniket Rawat's "Creating a Japanese Shrine Environment in UE5" (Skillshare/Udemy); Unreal community tutorial. — [Class Central (UNF Games)](https://classcentral.com/course/youtube-unreal-engine-5-environment-tutorial-japanese-shrine-128173); [Udemy](https://www.udemy.com/course/creating-a-japanese-shrine-environment-in-unreal-engine-5/); [UE forums community tutorial](https://forums.unrealengine.com/t/community-tutorial-japanese-shrine-environment/738530)
- A Fushimi Inari PCG environment in UE5 had its torii modelled in Blender and textured in Quixel Mixer. — [UE forums: Fushimi Inari PCG](https://forums.unrealengine.com/t/fushimi-inari-pcg-environment-in-ue5/1717921) (search summary)
- 80.lv breakdowns:
  - Tranquil forest Hokora shrine, GoT-inspired, UE5 (25 Jun 2025).
  - Atmospheric autumn temple, AC Shadows-inspired (Blender used for alignment).
  - Mountain shrine.
  - Oni shrine (Unity).
  - Sacred cave shrine (UE4).
  - Recreating Kyoto's red gates.
  - Japanese liminal spaces in Blender.
  - Stylized Edo + Mt. Fuji.
  — [80.lv Hokora](https://80.lv/articles/breakdown-tranquil-forest-shrine-environment-inspired-by-ghost-of-tsushima); [80.lv autumn temple](https://80.lv/articles/atmospheric-autumn-japanese-temple-inspired-by-assassin-s-creed-shadows); [80.lv Kyoto red gates](https://80.lv/articles/recreating-kyotos-red-gates-in-3d); [80.lv liminal spaces Blender](https://80.lv/articles/japanese-liminal-spaces-imagined-in-blender/); [80.lv Edo Fuji](https://80.lv/articles/creating-stylized-3d-environment-of-edo-japan-featuring-mount-fuji)
- Older but relevant: "Shinto shrine gate – Blender 2.80" on BlenderNation (20 Dec 2019). — [BlenderNation](https://www.blendernation.com/2019/12/20/shinto-shrine-gate-blender-2-80/)
- Japanese-language Geometry Nodes learning resources: "Blender ジオメトリノード 解説&作例集" Vol.1–3 on BOOTH (Vol.3 covers Blender 3.4/3.5 nodes, intermediate level). — [BOOTH Vol.1](https://booth.pm/ja/items/3479886); [Vol.2](https://booth.pm/ja/items/4141324); [Vol.3](https://booth.pm/ja/items/4656536)
- PlayStation Blog concept-art post on GoT, a reference for painterly composition: "From brush to blade: The concept art process behind Ghost of Tsushima". — [PlayStation Blog](https://blog.playstation.com/?p=342594) (not opened)

### Inferences
- Combine the Superhive generators (structure), the Stanford recipe (fog and light numbers), and the 80.lv atmosphere-first, lanterns-second approach. This covers most of what a single tutorial would.

### Gaps
- I could not verify dates or titles of specific Japanese YouTube creators' Blender 神社 tutorials. Searches in Japanese returned general Geometry Nodes material only. Searching YouTube directly with terms like 「Blender 神社 作り方」「Blender 鳥居 モデリング」「Blender 和風 背景」 is the next step.
- The six YouTube links in the Stanford PDF were not opened, so their titles and dates are unknown.
