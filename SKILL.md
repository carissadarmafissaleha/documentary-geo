---
name: documentary-geo
description: >-
  Creates cinematic 2.5D parallax archival & historical documentary videos (9:16
  720x1280 or 16:9 1920x1080 @ 24fps) in HyperFrames + GSAP with continuous
  "one-living-painting" camera transitions (70-80% frameless horizontal/vertical
  panoramas & circular optical portals, max 20-30% museum gallery frames),
  multi-plane 2.5D cutout parallax on every scene, organic all-torn deckled
  parchment ornaments + paper-grain overlay, authentic archive.org photos/videos,
  transparent-first cutouts (native alpha PNG, else one-pass #00D84A key) via
  /aistudio + Emerald Checkerboard QA,
  whisper-soft non-musical CC0 ambient drone backsound (-24 dB under Enzo VO,
  -14.8 LUFS), small 19px bottom captions, and unified multi-episode HyperFrames
  Studio preview before MP4 render. Use whenever the user asks for a
  documentary-geo video, sejarah/biografi/arsip/geopolitik 2.5D parallax
  documentary, KALOS/Geo-style archival storytelling, or invokes /documentary-geo.
---

# Documentary-Geo — Cinematic 2.5D Parallax Archival Documentary Studio

`documentary-geo` builds museum-grade historical, biographical, scientific, and geopolitical documentary episodes in **HyperFrames + GSAP (`24 fps`)** that flow like **one continuous living painting** rather than a slide deck or a repetitive picture-frame slideshow.

## Bundled Resources
- [references/transition-and-visual-catalog.md](./references/transition-and-visual-catalog.md) — Ready-to-use HTML/CSS/GSAP recipes for the **5 Continuous 1:1 Transitions** (Frameless Right/Left Panorama Glides, Vertical Crane Tilts Up/Down, Circular Optical Eyepiece Push-In, and Bookend Gallery Push-In/Pull-Out) + Multi-Episode Unified Studio wiring.
- [references/direct-transparent-prompt-pack.md](./references/direct-transparent-prompt-pack.md) — Copy-paste image prompts that return **transparent cutouts on the first pass** (Tier A native alpha contract, Tier B guaranteed `#00D84A` one-pass key, Tier C neutral fallback) + Flow `/batch` file format + alpha verification snippet. No manual cutout.
- `references/episode-registry.md` — Running list of **every title already produced** (slug, title, subject/angle, length, Studio entry). Check it before naming an episode; append after approval. Prevents duplicate titles across sessions and projects. **Not bundled**: this is per-user production state, so it is git-ignored and created on first use (see step 7).
- [scripts/build_paper_ornaments.py](./scripts/build_paper_ornaments.py) — Generates 4 organic all-torn deckled parchment scraps (`paper_scrap_top.png`, `paper_scrap_corner_l.png`, `paper_scrap_corner_r.png`, `paper_ribbon_note.png`) with zero straight vertical borders + soft-light `paper_grain_overlay.png` + emerald QA sheet `gate1_papers.png`.
- [scripts/cutout_matting_helper.py](./scripts/cutout_matting_helper.py) — Fast `#00D84A` chroma-green & studio-neutral cutout extractor (`transparent_holes=True`, `min_hole_px` interior hole punching, green spill suppression) + high-contrast Emerald Checkerboard Gate 1 contact sheet builder.
- [scripts/mix_ambient_master.py](./scripts/mix_ambient_master.py) — Whisper-soft non-musical CC0 ambient drone mixer (`1800 Hz` low-pass, equal-power crossfade loop, `vo_rms * 0.065` ~`-24 dB` under VO, `-35%` speech ducking, subtle `* 0.55` transition air swells, two-pass `ffmpeg loudnorm` to `-14.8 LUFS` / `-1.8 dBFS TP`).

---

## 7 Non-Negotiable Production Laws

### 1. Frameless-First Continuous Transitions (Anti-Frame-Spam Law)
- **NEVER wrap every transition in a picture frame.** Restrict museum gold picture frames (`gold_frame_p56.png`) to **at most 20–30% (`2–3` transitions per episode)** where a physical framed painting actually hangs on a gallery wall:
  1. **Scene 1 (`S1 -> S2`)**: Opening Museum Gallery Push-In over an admirer's shoulder.
  2. **Optional 1 Interior Gallery/Council Scene**: Only when characters inside the story stand before a wall-hung painting/chart.
  3. **Penultimate Bookend (`S(N-1) -> S(N)`)**: Reverse 1:1 Pull-Out (`scale: 2.0 -> 1.0`) back into the closing museum hall (dipping to dark inside the frame if swapping final archival artwork so foreground tripods/silhouettes never ghost).
- **70–80% of transitions MUST be 100% FRAMELESS `1:1` continuous transitions**, alternating directions (**Right, Left, Up, Down, Radial**) so movement stays organic and never hides key props/hands:
  - **Frameless Horizontal Panorama Glide (Left or Right)**: Mount next scene's `t=0` DOM at full `720×1280` (`scale(1)`, `.portal-box.frameless`) adjacent in `#world`, bridge the join with `.seam-veil-v` (`z-index: 19`) fading out in the last `0.8–1.1s` while a foreground 2.5D cutout sweeps past at `1.3x` parallax speed.
  - **Frameless Vertical Crane Tilt (UP or DOWN)**: Mount `.portal-box.frameless` at `top: -1380px` (tilt UP into night sky, tower, or cosmos) or `top: +1380px` (tilt DOWN into underground court, earth, or cellar) with `.seam-veil-h`.
  - **Frameless Circular Optical / Eyepiece Portal**: For telescopes, microscopes, lenses, or celestial portals, omit `.portal-frame` and animate `.portal-window` `clip-path: circle(165px at 180px 320px) -> circle(430px at 180px 320px)` as `#cam` zooms `1.0 -> 2.0` (`hypot(180,320) = 367px < 430px`, landing 100% unclipped `1:1`).
- **Loose Desk Documents Stay Unframed**: Historical engravings, letters, and folio notes lying on desks (`arch_sidereus_moon.jpg`, manuscript sheets) must be styled as raw slightly rotated paper sheets (`border: 1px solid rgba(212,188,144,0.30); transform: rotate(-1.5deg)`), **never** heavy wall picture frames.

### 2. Multi-Plane 2.5D Cutout Parallax & Unique Assets on Every Scene
- **Every narrative scene** (`s01` through `s(N-1)`) MUST contain a foreground transparent cutout (`z-index: 14..22`) and animate **at least 4 separated depth planes**:
  1. **Deep Background Plate** (`z-index: 1..3`, `scale: 1.0 -> 1.08`, slow drift).
  2. **Torn-Paper Collage Ornament** (`z-index: 4..7`, `opacity: 0.42–0.48`, counter-drifting `±35..65px`, alternating non-consecutive `paper_scrap_*` files so a scene and its `#portal-inner` preview never duplicate the same `<img src>`), plus global `.paper-grain` (`mix-blend-mode: soft-light; opacity: 0.24; z-index: 26`).
  3. **Depth-Masked Display Title / Year** (`UnifrakturMaguntia`, `130–300px`, `opacity: 0.16–0.36`, `z-index: 5..6` **behind** the hero cutout; use a single centered word unless an intentional wide year strip `1609  1609` is masked cleanly).
  4. **Hero 2.5D Foreground Cutout (+ optional blurred `z-index: 22` foreground occluder)** (`scale: 1.0 -> 1.12`, rushing `±280..520px` during transitions for true 2.5D parallax pinning).
- **Zero Asset Reuse Across Scenes**: Never repeat the same portrait, cutout, or background plate in multiple scenes.
- **Mandatory Real `archive.org` Media**: Every episode must integrate authentic public-domain archival photographs, first-edition manuscript scans, or 35mm historical video clips downloaded from `archive.org` (with `archive_moon_frame0.jpg` extracted via `ffmpeg -frames:v 1` when mirroring `<video>` at `t=0` inside `#portal-inner`).

### 3. Transparent-First Asset Generation & Emerald Gate 1 QA (No Manual Cutout)
- **Generate cutouts transparent-first; never hand-mask.** Use the copy-paste prompts in [references/direct-transparent-prompt-pack.md](./references/direct-transparent-prompt-pack.md):
  1. **Tier A (preferred)**: ask for a real **RGBA PNG with an alpha channel** — "transparent background, no backdrop, no floor, no drop/cast shadow, no halo, no fringe". Zero keying passes.
  2. **Tier B (guaranteed)**: when the tool flattens alpha, request a **perfectly flat, evenly lit solid `#00D84A`** backdrop with zero gradient/shadow, then key it in **one pass** with [scripts/cutout_matting_helper.py](./scripts/cutout_matting_helper.py).
  3. **Tier C**: uniform `#808080` only for subjects that green would contaminate (foliage, brass patina, emerald costumes).
- **Ban the backgrounds that force manual work**: no white/light-gray/soft studio sweep, no seamless paper, no floor line, no gradient, no vignette, no particles or light rays crossing the silhouette. One subject per file, nothing cropped.
- **Verify alpha before QA**: `mode == "RGBA"`, `alpha.getextrema() == (0, 255)`, all four corners `alpha == 0`. A flattened/opaque file = failed generation → regenerate the same subject as Tier B; **do not** patch it by hand.
- **One-pass key parameters**: `transparent_holes=True` with calibrated `min_hole_px` (`120–3500`) and `strip_mid_neutral=False` on dark-haired/dark-suited subjects so interior gaps (underarms, chair legs, brass rings, dividers) become 100% transparent without eating into dark clothing or beards.
- **Never audit cutouts on a gray checkerboard** (gray hides `#808080` matte residue). Always render Gate 1 contact sheets on a **high-contrast Emerald Checkerboard** (`(30, 155, 110)` / `(55, 200, 145)`) and inspect them yourself with `read_file` against the Gate 1 checklist in step 5 — no external reviewer agent is required or assumed.

### 4. Subtle Bottom Editorial Captions & Self-Contained Fonts
- Place captions at the **bottom** (`bottom: 160px; width: 580px; font-size: 19px; line-height: 1.38; letter-spacing: 0.08em`), uppercase `Cinzel` / `Cormorant Garamond` in warm cream `#f4f2ec` over a soft elliptical dark shadow gradient (`radial-gradient(ellipse at 50% 50%, rgba(0,0,0,0.68) 0%, rgba(0,0,0,0.34) 60%, transparent 84%)`) — **never** middle-of-screen over faces and **never** SaaS pill boxes. Keep every cue to **1–2 balanced lines** (use concise digits like `1633` instead of wrapping an orphan word onto a 3rd line). Keep `.wm` subtle at `12px` (`bottom: 60px`).
- Put `<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Cinzel:wght@600;700&family=Cormorant+Garamond:wght@600;700&family=UnifrakturMaguntia&display=swap" />` directly inside `<head>` of **every** root HTML and **every** sub-composition `s01.html..sNN.html` so `npx -y hyperframes lint` passes with zero `font_family_without_font_face` errors.

### 5. Whisper-Soft Non-Musical Ambient Backsound + AI Studio VO
- Generate narration VO via the `aistudio` skill (`Gemini 3.8 Flash TTS`, default voice **`Enzo`**, preserving `<short pause>`, `<long pause>`, and `<breath>` tags; clean any spoken tag artifacts if needed).
- **Do NOT use loud melodic/orchestral BGM** unless the user explicitly asks for music. Use a **CC0 non-musical atmospheric drone / dark room tone** from Openverse, mixed via [scripts/mix_ambient_master.py](./scripts/mix_ambient_master.py):
  - `1800 Hz` 2nd-order Butterworth low-pass filter so the voice frequency band stays crystal clear.
  - Calibrated whisper-soft level (`vo_rms * 0.065`, peak `<= 0.07`, ~`-24 dB` below active speech) + `-35%` dynamic VO envelope ducking + subtle transition air swells (`gain * 0.55`).
  - Two-pass `ffmpeg loudnorm` to **`-14.8 LUFS` integrated, `-1.8 dBFS` True Peak**, audited by ear via `read_file`.

### 6. Unified Multi-Episode Studio Architecture & Preview-First Gate
- When hosting multiple documentary episodes (`<slug-1>`, `<slug-2>`, ...) inside one studio workspace:
  - Keep **exactly ONE root `index.html`** containing `data-composition-id` (otherwise HyperFrames raises `multiple_root_compositions`).
  - Put per-episode Studio entry files inside `compositions/<slug>.html` using `<audio src="../<slug>/assets/master_mix.wav"></audio>` and `data-composition-src="<slug>/compositions/s01.html"` (see [references/transition-and-visual-catalog.md](./references/transition-and-visual-catalog.md)).
  - Keep each `<slug>/index.html` intact inside its own subfolder for standalone `hyperframes snapshot` and `hyperframes render`.
- **Mandatory Pre-Render Gate (DO NOT Render MP4 Unprompted)**:
  1. Run `npx -y hyperframes lint "<studio_root>" --include-unmounted` and `npx -y hyperframes lint "<episode_dir>"` → must return **`0 errors, 0 warnings`**.
  2. Capture Gate 1 (`gate1_cutouts*.png`, `gate1_papers.png`), Gate 2 (`24` scene frames → `gate2_sheet.png`), Seam Pairs (`[OUT]`/`[IN]` ±42ms around every scene cut → `gate2_seams.png`), and mid-transition frames across frameless glides/cranes.
  3. **Audit every sheet yourself with `read_file`** and work through the checklist below. Do not delegate this to an external reviewer agent — the gate is yours to run. Re-generate or re-key the offending asset and re-capture until all items hold, then write the literal line **`VERDICT: PASS`** in your response before moving to step 4. If any item fails, write `VERDICT: FAIL` with the failing asset named, fix it, and re-audit — never render MP4 on a FAIL.
     - **Gate 1 cutouts** (`gate1_cutouts*.png`, on the Emerald Checkerboard): every subject fully transparent outside its silhouette; **zero `#808080` matte residue**; **zero green fringe or halo** along edges, hair and fine detail; interior gaps (underarms, chair legs, brass rings, dividers) genuinely transparent; dark clothing, beards and hair **not** eaten away by the key; nothing cropped at the sheet edge.
     - **Gate 1 papers** (`gate1_papers.png`): all four ornaments show organic all-torn deckled edges with **no straight vertical border**; grain overlay is even and free of banding.
     - **Gate 2** (`gate2_sheet.png`, 24 scene frames): subject fills ≥ ⅓ frame height at key moments; captions never cover the subject; no color-on-same-color (e.g. red on red); nothing too dark to read; **no empty frame at any transition**.
     - **Seam pairs** (`gate2_seams.png`, `[OUT]`/`[IN]` ±42 ms around every cut): each scene `N` `[OUT]` state matches scene `N+1` `[IN]` state `1:1` at `t=0` — no jump, no double image, no flash.
     - **Mid-transition frames** across every frameless glide/crane/portal: continuous parallax with no seam line, no blank gap, and no element popping in or out mid-move.
  4. Start/verify `npx -y hyperframes preview --foreground --no-open --port=3003` (`IsDaemon: true`) and **stop for user review in HyperFrames Studio** before running `hyperframes render` to MP4 (unless the user explicitly says to render immediately).

### 7. Unique Episode Title Registry (No Duplicate Titles)
- **Read [references/episode-registry.md](./references/episode-registry.md) before naming anything.** It lists every title already produced with its slug, subject/angle, length, and Studio entry.
- **If the file does not exist yet, create it first.** It is per-user production state and is deliberately git-ignored, so a fresh install never ships one. Create `references/episode-registry.md` with a `## Titles already produced` table (`| # | Added | Slug | Title | Subject / angle | Length | Studio entry |`) and a `## Planned (not built yet)` table (`| Slug | Title | Subject / angle | Reserved |`), both starting empty, then carry on as normal.
- **Duplicate test = subject, not wording.** Same person + same event/angle = duplicate even if the title sounds new. Once a figure has had a `<Name>: <dramatic claim>` episode, a second pass needs a genuinely different scope (another period, another consequence, a rival's perspective), not a new adjective — `<Name>: Sang Penemu` and `Kisah <Name>` are the same episode.
- **On a collision, offer 2–3 hard-divided angles** (different period, different invention/consequence, a rival's or witness's perspective) or an explicit sequel (`Bagian II`, `1901–1917`) covering what the first episode did not. Let the user choose; never silently ship a near-identical title or slug.
- **Check slug collision in the same breath**: `compositions/<slug>.html` and `<slug>/` must not exist.
- **Append to the registry only after approval** (or after render): one row, sorted by date, past rows untouched. If the user reserves a topic mid-session, park it under "Planned (not built yet)" so parallel episodes cannot collide.

---

## Step-by-Step Execution Workflow

1. **Plan Episode & Beat Sheet (`beat_sheet.json`)**:
   - **First: open [references/episode-registry.md](./references/episode-registry.md)** (creating it as described in step 7 if it is absent) and confirm the title/subject is not already produced; lock a unique slug before anything else.
   - Write dramatic Indonesian archival script meeting the user's target duration (e.g., `60s` = `10` scenes; `>= 90s` = `12–14` scenes, `7–12s` per scene so transitions breathe smoothly + short `2.5s` `#000000` archival end card).
   - Assign **transition types upfront** in `beat_sheet.json`: max `2–3` Framed Gallery Portals (`s01`, optional mid-episode gallery hall, `s(N-1)` bookend pull-out); make all remaining `70–80%` **Frameless** (alternating Right Glide, Left Glide, Vertical Crane Up, Vertical Crane Down, Circular Optical Eyepiece).
2. **Acquire Authentic `archive.org` Media + Generate VO & Visual Assets**:
   - Search & download real public-domain engravings, photos, and historical film clips from `archive.org` (`metadata/<identifier>` JSON API) and record attributions in `CREDITS.md`.
   - Generate `Enzo` TTS VO via `aistudio`, measure exact phrase timestamps, and lock scene `data-start` / `data-duration` (`24 fps` frame-quantized: multiples of `1/24 = 0.041667s`) + `.sub-line` cues.
   - Generate unique per-scene background plates and **transparent subject cutouts** using [references/direct-transparent-prompt-pack.md](./references/direct-transparent-prompt-pack.md) via `aistudio` (Flow `/batch`) or `image-generator` — Tier A alpha first, Tier B `#00D84A` fallback, never a hand-masked plate.
3. **Build Cutouts, All-Torn Paper Ornaments & Ambient Master Mix**:
   - Run [scripts/build_paper_ornaments.py](./scripts/build_paper_ornaments.py) to create the 5 parchment/grain assets and `audit/gate1_papers.png`.
   - Verify each PNG is real RGBA (`alpha.getextrema() == (0, 255)`, transparent corners); key any Tier B plate once via [scripts/cutout_matting_helper.py](./scripts/cutout_matting_helper.py) and pass Emerald Gate 1 QA (`VERDICT: PASS`).
   - Fetch CC0 non-musical ambient drone + soft air swells from Openverse (`sound/openverse_manifest.json`) and run [scripts/mix_ambient_master.py](./scripts/mix_ambient_master.py) → `assets/master_mix.wav` (`-14.8 LUFS`).
4. **Author Sub-Compositions (`s01.html..sNN.html`) & Mount in Unified Studio**:
   - Follow the exact CSS/GSAP patterns in [references/transition-and-visual-catalog.md](./references/transition-and-visual-catalog.md). Every scene `N` embeds the exact `1:1` `t=0` state of scene `N+1` inside `.portal-inner`.
   - Register `compositions/<slug>.html` in the unified root Studio.
5. **Lint, Gate 2 + Seam QA & Live Studio Preview**:
   - Verify `0 errors, 0 warnings` on `hyperframes lint`, inspect 24-frame + all-seam + mid-pan contact sheets, run the step 5 Gate checklist yourself until you can write **`VERDICT: PASS`**, verify HTTP `200` on `http://localhost:3003/#project/<studio>`, and present to the user for approval before rendering MP4.
