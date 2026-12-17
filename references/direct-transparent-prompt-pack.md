# Direct-Transparent Asset Prompt Pack

Goal: every subject cutout arrives usable on the **first** generation pass — no lasso, no brushing, no multi-pass background removal.

## Tier order (cheapest first)

| Tier | Output | Use when | Cost |
| --- | --- | --- | --- |
| **A — native alpha** | RGBA PNG, real transparency | Model/tool can emit alpha (Gemini image export, Recraft transparent, Photoshop generative fill, any "transparent PNG" endpoint) | 1 generation, 0 keying |
| **B — one-pass chroma key** | Flat solid `#00D84A` plate → `cutout_matting_helper.py` | Model flattens alpha to a backdrop (most Flow / Imagen / Nano Banana batches) | 1 generation, 1 key pass |
| **C — studio neutral** | Flat `#808080` plate → `poly_neutral_cutout` | Subject itself is green (foliage, brass patina, emerald costume) | 1 generation, 1 key pass |

Never ask for "white background", "light gray", "soft studio sweep", or "transparent-looking background". Those are the exact prompts that force manual cutout.

---

## Tier A — native alpha contract

Paste **verbatim** at the end of the subject sentence:

```text
PNG with a real transparent background (alpha channel). Subject isolated, nothing behind it: no background color, no gradient, no backdrop, no floor, no ground plane, no drop shadow, no cast shadow, no reflection, no border, no frame, no vignette, no text, no watermark. Edges clean and fully antialiased with no halo, no white fringe, no green fringe. Subject fills about 85% of the frame height, centered, full silhouette visible, nothing cropped.
```

Append this negative list:

```text
not on a colored backdrop, no studio sweep, no seamless paper, no checkerboard pattern, no semi-transparent veil, no smoke, no dust particles, no light rays crossing the silhouette
```

## Tier B — guaranteed one-pass key

```text
Isolated subject on a perfectly flat, uniform, evenly lit solid chroma-green backdrop #00D84A (RGB 0,216,74). The backdrop must be one pure color with zero gradient, zero vignette, zero texture, zero noise, zero shadow, zero floor line, zero ambient glow. No green spill on the subject. Subject evenly lit with soft neutral studio light, crisp edges, 85% frame height, centered, nothing cropped, no text, no watermark, no props outside the silhouette.
```

Keying parameters (`scripts/cutout_matting_helper.py`):

- Default: `transparent_holes=True, min_hole_px=180` — handles most portraits.
- Dark hair / black suits / beards: `strip_mid_neutral=False`, keep `dist_soft` default.
- Interior gaps (chair legs, brass rings, columns, dividers): raise `min_hole_px` to `1200–3500`.
- Edge spill on brass/gold props: keep the built-in despill on; do not add another pass.

## Tier C — studio neutral

Same wording as Tier B with `#808080` and `poly_neutral_cutout(transparent_holes=True, strip_mid_neutral=False)`; only for subjects that would be eaten by a green key.

---

## Batch file format (`aistudio` → Flow `/batch`)

`scripts/flow_batch_image.mjs` parses: everything before the first numbered line is the **global prefix** (aspect ratio + shared style), then `N. filename.png — prompt` lines inside one ` ```text ` fence.

```text
Aspect Ratio: 9:16
Style: photorealistic 19th-century archival chiaroscuro, museum engraving texture.

/batch
1. `01_astronomer_cutout.png` — <Tier B contract> Photorealistic waist-up portrait of a 17th-century astronomer, dark scholar robe, white collar, holding a brass telescope, three-quarter view, warm candlelight rim.
2. `02_cardinal_cutout.png` — <Tier B contract> Photorealistic seated three-quarter portrait of a stern elderly cardinal in deep crimson robes and skullcap, hands folded, cool window light.
3. `03_doge_cutout.png` — <Tier A contract> Photorealistic full-length rear three-quarter silhouette of a Venetian nobleman in black velvet, gold trim, seen from behind.
```

Rules for the pack:

- One subject per file. No second figure, no animal, no prop crossing the silhouette edge.
- Keep the contract text **identical** across items; only the subject sentence changes.
- Filename must end in `_cutout.png` so the build step can find it.

## Subject sentence recipe

```text
<shot type> of <who>, <period>, <wardrobe>, <pose/action>, <lighting>, <Tier contract>
```

## Verification before Gate 1 (non-negotiable)

```python
from PIL import Image
im = Image.open(p)
assert im.mode == "RGBA", f"{p}: flattened to {im.mode}"
a = im.getchannel("A")
assert a.getextrema() == (0, 255), f"{p}: alpha not fully transparent somewhere"
for xy in [(0, 0), (im.width - 1, 0), (0, im.height - 1), (im.width - 1, im.height - 1)]:
    assert a.getpixel(xy) == 0, f"{p}: corner {xy} not transparent"
```

- Fails → the generation failed Tier A. Regenerate the same subject as **Tier B**, or key the flat plate with `cutout_matting_helper.py`. **Do not** hand-mask, and do not ship a baked backdrop.
- Passes → build the Emerald Checkerboard Gate 1 sheet (`save_emerald_gate1_sheet`) and inspect. Gray checkerboards hide `#808080` residue; emerald does not.
