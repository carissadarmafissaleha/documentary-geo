# Transition & Visual Catalog (`documentary-geo`)

All compositions target `720×1280` (`9:16`, `24 fps`) with explicit Google Fonts `<link>` in `<head>` of every HTML file and shared styles in `styles/shared.css`.

---

## 1. Shared CSS Base (`styles/shared.css`)

```css
@import url('https://fonts.googleapis.com/css2?family=Cinzel:wght@600;700&family=Cormorant+Garamond:wght@600;700&family=UnifrakturMaguntia&display=swap');

* { margin: 0; padding: 0; box-sizing: border-box; }
html, body { width: 720px; height: 1280px; overflow: hidden; background: #0c0c0c; }
.cam { position: absolute; inset: 0; width: 720px; height: 1280px; will-change: transform, filter; }

.sub-layer { position: absolute; inset: 0; width: 720px; height: 1280px; pointer-events: none; z-index: 40; }
.sub-line {
  position: absolute;
  left: 50%;
  bottom: 160px;
  width: 580px;
  transform: translateX(-50%);
  text-align: center;
  font-family: 'Cinzel', 'Cormorant Garamond', Georgia, serif;
  font-size: 19px;
  font-weight: 600;
  line-height: 1.38;
  letter-spacing: 0.08em;
  text-transform: uppercase;
  color: #f4f2ec;
  padding: 12px 24px;
  background: radial-gradient(ellipse at 50% 50%, rgba(0, 0, 0, 0.68) 0%, rgba(0, 0, 0, 0.34) 60%, transparent 84%);
  text-shadow: 0 2px 14px rgba(0, 0, 0, 0.99), 0 0 8px rgba(0, 0, 0, 0.95), 0 4px 26px rgba(0, 0, 0, 0.9);
  opacity: 0;
}
.wm {
  position: absolute;
  left: 0;
  width: 720px;
  bottom: 60px;
  text-align: center;
  font-family: 'Cinzel', Georgia, serif;
  font-size: 12px;
  font-weight: 600;
  letter-spacing: 0.26em;
  color: rgba(244, 242, 236, 0.24);
  z-index: 35;
  pointer-events: none;
}
.paper-grain {
  position: absolute;
  inset: 0;
  background: url('../assets/paper_grain_overlay.png') center / cover no-repeat;
  mix-blend-mode: soft-light;
  opacity: 0.24;
  z-index: 26;
  pointer-events: none;
}
.vignette {
  position: absolute;
  inset: 0;
  background: radial-gradient(ellipse at 50% 46%, transparent 44%, rgba(8, 6, 4, 0.68) 100%);
  z-index: 28;
  pointer-events: none;
}

/* Framed gallery portal (ONLY for 2-3 true gallery wall paintings per episode) */
.portal-box { position: absolute; width: 360px; height: 640px; }
.portal-window { position: absolute; inset: 0; overflow: hidden; background: #0c0c0c; z-index: 5; }
.portal-inner { position: absolute; left: 0; top: 0; width: 720px; height: 1280px; transform: scale(0.5); transform-origin: 0 0; }
.portal-frame { position: absolute; left: -43px; top: -43px; width: 446px; height: 726px; z-index: 12; pointer-events: none; }

/* Frameless 1:1 full-stage continuous transitions (70-80% of episode seams) */
.portal-box.frameless { width: 720px; height: 1280px; }
.portal-box.frameless .portal-window { background: #0c0c0c; }
.portal-box.frameless .portal-inner { transform: none; }
.seam-veil-v {
  position: absolute;
  top: 0;
  width: 680px;
  height: 1280px;
  background: linear-gradient(to right, transparent 0%, rgba(10, 9, 8, 0.72) 16%, #0a0908 30%, #0a0908 70%, rgba(10, 9, 8, 0.72) 84%, transparent 100%);
  z-index: 19;
  pointer-events: none;
}
.seam-veil-h {
  position: absolute;
  left: -40px;
  width: 800px;
  height: 640px;
  background: linear-gradient(to bottom, transparent 0%, rgba(9, 10, 14, 0.74) 18%, #090a0e 32%, #090a0e 68%, rgba(9, 10, 14, 0.74) 82%, transparent 100%);
  z-index: 19;
  pointer-events: none;
}
```

---

## 2. The 5 Continuous 1:1 Transition Archetypes

### Archetype A — Frameless Horizontal Panorama Glide RIGHT (`#world` `x: 0 -> -980`)
- Scene `N` occupies `x: 0..720` inside `#world` (`width: 1700px; height: 1280px;`).
- Atmospheric extension `#bg-ext` (`left: 520px; width: 1060px; mask-image: linear-gradient(to right, transparent 0%, black 21%); z-index: 4`) feathers over the right border of Scene `N`'s background plate so no vertical cut appears.
- `#portal-box` (`class="portal-box frameless"`) sits at `left: 980px; top: 0; z-index: 10;` (`260px` off-screen right at `t=0`). Its `.portal-inner` holds the exact `720×1280` `t=0` layers of Scene `N+1`.
- `<div id="seam-veil" class="seam-veil-v" style="left: 510px;"></div>` bridges `x = 720..980` (`510 + 340 = 850` midpoint).
- **GSAP Exit (`t_pan .. D`)**:
  ```js
  const panDur = D - t_pan;
  tl.to("#world", { x: -980, duration: panDur, ease: "power2.inOut" }, t_pan);
  tl.to("#hero-cutout", { x: -360, scale: 1.18, duration: panDur, ease: "power2.inOut" }, t_pan);
  tl.fromTo("#seam-veil", { x: 0, opacity: 1 }, { x: -240, opacity: 0, duration: 1.05, ease: "power2.in" }, D - 1.05);
  tl.to("#cam", { scale: 1.05, duration: panDur * 0.5, ease: "sine.out" }, t_pan);
  tl.to("#cam", { scale: 1.0, duration: panDur * 0.5, ease: "sine.inOut" }, t_pan + panDur * 0.5);
  ```

### Archetype B — Frameless Horizontal Panorama Glide LEFT (`#world` `x: -980 -> 0`)
Use when a right-anchored cutout (such as a sketching hand/sleeve or right-side figure) should exit cleanly off-screen right instead of revealing its cut edge:
- `#world` (`width: 1760px`) starts at `tl.set("#world", { x: -980 }, 0);`. Scene `N` elements have `+980px` added to their `left` coordinates (`world x = 980..1700`).
- `#bg-ext` sits on the left (`left: 0; width: 980px; mask-image: linear-gradient(to right, black 0%, black 78%, transparent 100%); z-index: 4`).
- `#portal-box` (`class="portal-box frameless"`) sits at `left: 0; top: 0; z-index: 10;`.
- `<div id="seam-veil" class="seam-veil-v" style="left: 500px;"></div>` bridges `x = 720`.
- **GSAP Exit (`t_pan .. D`)**:
  ```js
  const panDur = D - t_pan;
  tl.to("#world", { x: 0, duration: panDur, ease: "power2.inOut" }, t_pan);
  tl.to("#hero-cutout", { x: 360, scale: 1.16, duration: panDur, ease: "power2.inOut" }, t_pan);
  tl.fromTo("#seam-veil", { x: 0, opacity: 1 }, { x: 240, opacity: 0, duration: 1.05, ease: "power2.in" }, D - 1.05);
  tl.to("#cam", { scale: 1.05, duration: panDur * 0.5, ease: "sine.out" }, t_pan);
  tl.to("#cam", { scale: 1.0, duration: panDur * 0.5, ease: "sine.inOut" }, t_pan + panDur * 0.5);
  ```

### Archetype C — Frameless Vertical Crane Tilt (UP to Sky/Tower or DOWN to Chamber)
- **Tilt UP (`#world` `y: 0 -> +1380`)**:
  - `#portal-box` (`class="portal-box frameless"`) at `left: X_align; top: -1380px; z-index: 10;`.
  - `<div id="ceiling-veil" class="seam-veil-h" style="left: calc(X_align - 40px); top: -370px;"></div>` (centers `640px` veil at `y = -50`, covering both `-100` and `0`).
  - `#world` animates `y: 0 -> 1380` (`ease: "power2.inOut"`), foreground cutout drops `y: +260`, and `#ceiling-veil` animates `y: 220, opacity: 0` over the final `0.95s`.
- **Tilt DOWN (`#world` `y: 0 -> -1380`)**:
  - `#portal-box` (`class="portal-box frameless"`) at `left: 0; top: 1380px; z-index: 10;`.
  - `<div id="floor-veil" class="seam-veil-h" style="top: 1010px;"></div>` (centers `640px` veil at `y = 1330`, covering both `1280` and `1380`).
  - `#world` animates `y: 0 -> -1380` (`ease: "power2.inOut"`), foreground prop rises `y: -320`, and `#floor-veil` animates `y: -220, opacity: 0` over the final `1.1s`.

### Archetype D — Frameless Circular Optical / Telescope Eyepiece Push-In
- Keep `.portal-box` (`360×640`, `.portal-inner` `scale(0.5)`) at `left: 980px; top: 320px;`, **omit `.portal-frame`**, and clip `.portal-window` to a round optical aperture that expands past all 4 corners (`hypot(180,320) = 367.15px < 430px`) as `#cam` scales `1.0 -> 2.0`:
  ```css
  #portal-box .portal-window { background: transparent; clip-path: circle(165px at 180px 320px); }
  #optic-ring {
    position: absolute; left: 970px; top: 450px; width: 380px; height: 380px; border-radius: 50%;
    box-shadow: 0 0 42px 26px #07090e, inset 0 0 28px 14px #07090e;
    border: 2px solid rgba(180, 148, 92, 0.22); z-index: 14; pointer-events: none;
  }
  ```
  ```js
  tl.to("#world", { x: -800, duration: 2.8, ease: "power2.inOut" }, t_pan);
  tl.fromTo("#cam", { scale: 1.0 }, { scale: 2.0, duration: D - t_zoom, ease: "power2.inOut" }, t_zoom);
  tl.fromTo("#portal-box .portal-window", { clipPath: "circle(165px at 180px 320px)" }, { clipPath: "circle(430px at 180px 320px)", duration: 2.1, ease: "power2.in" }, D - 2.1);
  tl.to("#optic-ring", { opacity: 0, scale: 1.35, duration: 1.2, ease: "power2.in" }, D - 1.2);
  ```

### Archetype E — Bookend Gallery Framed Push-In (`s01`) & Reverse Pull-Out (`s(N-1)`)
- **Opening Push-In (`s01`)**: `#cam` `transform-origin: 360px 540px;`, `#portal-box` at `left: 180px; top: 220px;` with `gold_frame_p56.png`. Animate `#cam` `scale: 1.0, y: 0 -> scale: 2.0, y: 100` while the back-turned museum visitor cutout (`z-index: 22`) scales `1.0 -> 2.2, y: 0 -> 540` and fades `opacity: 1 -> 0` before entering the canvas.
- **Closing Bookend Pull-Out (`s(N-1)`)**: Mirror `s(N-2)`'s **exact end-state transforms** inside `#art-prev` at `t=0`, pull `#cam` out `scale: 2.0, y: 100 -> scale: 1.0, y: 0` over `3.5–4.2s` as a high-res closing scholar cutout fades in, and **dip `#art-prev` to dark (`opacity: 0` over `0.6s`) before fading in `#art-final` (`0.8s`)** so foreground silhouettes/tripods never ghost over archival print pages.

---

## 3. Unified Multi-Episode HyperFrames Studio Layout

```text
<studio-root>/
├── index.html                           # ONLY root HTML with data-composition-id (default/latest episode)
├── compositions/
│   ├── <slug-1>.html                    # Episode 1 Studio entry (selectable in Studio dropdown)
│   └── <slug-2>.html                    # Episode 2 Studio entry
├── <slug-1>/
│   ├── index.html                       # Standalone episode root (for snapshot/render CLI)
│   ├── assets/
│   ├── styles/shared.css
│   └── compositions/s01.html .. sNN.html
└── <slug-2>/
    └── ...
```

Inside `compositions/<slug>.html`:
- Audio uses `../<slug>/assets/master_mix.wav` (rewritten automatically by HyperFrames sub-comp path rewriter).
- Sub-composition mounts use `data-composition-src="<slug>/compositions/s01.html"` (resolved against `<base href="/api/projects/<studio>/preview/">`).
- Every HTML file includes the Google Fonts `<link>` tag in `<head>` so `npx -y hyperframes lint "<studio-root>" --include-unmounted` passes with `0 errors, 0 warnings`.
