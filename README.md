# documentary-geo — Cinematic 2.5D Parallax Archival Documentary Studio

A Qoder / Gemini CLI **skill** that produces museum-grade historical, biographical, scientific and geopolitical documentary episodes as **HyperFrames + GSAP** compositions at `24 fps`, in `9:16 720x1280` or `16:9 1920x1080`.

The look it targets is **one continuous living painting**, not a slide deck: 70–80 % of cuts are *frameless* panorama glides and circular optical portals, with multi-plane 2.5D parallax on every scene, hand-torn deckled parchment ornaments, paper-grain overlay, authentic `archive.org` archival media, and a whisper-soft non-musical ambient bed mixed ~24 dB under the voiceover.

Everything the skill needs is described in [SKILL.md](SKILL.md) — this README covers setup.

---

## Requirements

This skill orchestrates several external tools. **It will not run end-to-end on the Python scripts alone.**

| Requirement | Needed for | Install |
| --- | --- | --- |
| **Python 3.10+** | `scripts/*.py` | [python.org](https://www.python.org/) |
| Python packages | `numpy`, `scipy`, `Pillow`, `soundfile`, `soxr` | `pip install -r requirements.txt` |
| **`ffmpeg`** on PATH | Two-pass `loudnorm` mastering to `-14.8 LUFS` / `-1.8 dBFS` TP | `winget install Gyan.FFmpeg` · `brew install ffmpeg` · `apt install ffmpeg` |
| **HyperFrames CLI** | Lint, Studio preview, MP4 render | `npx -y hyperframes` (Node.js 18+) — see the [`hyperframes`](https://github.com/) skill |
| **`aistudio` skill** | VO generation (AI Studio TTS, voice `Enzo`) and Flow `/batch` transparent cutouts | Separate skill; the cutout prompt pack assumes it |
| `archive.org` access | Mandatory real archival media per episode | — |
| Openverse access | CC0 non-musical ambient drone source | — |

> **QA gate is self-run — no external agent needed.** Earlier revisions of `SKILL.md` delegated the blocking cutout/seam QA gate to a `collage-qa-reviewer` agent that is not bundled and may not exist in your install. Step 5 now carries the full checklist inline (Gate 1 cutouts, Gate 1 papers, Gate 2, seam pairs, mid-transition frames): audit each captured sheet yourself with `read_file` and write the literal line `VERDICT: PASS` before rendering. Never render MP4 on a `VERDICT: FAIL`.

Tested against Python 3.15.2, numpy 2.5.4, scipy 1.18.1, Pillow 13.0.0, soundfile 0.14.0, soxr 1.1.0, ffmpeg 9.0.2.

## Install

Drop the `documentary-geo` folder into your skills directory:

```
~/.qoder/skills/documentary-geo/          # Qoder
~/.gemini/config/skills/documentary-geo/  # Gemini CLI
~/.agents/skills/documentary-geo/         # shared agent skills
```

Then install the Python dependencies:

```bash
cd documentary-geo
pip install -r requirements.txt
```

Invoke it in your agent with `/documentary-geo`, or by asking for a *sejarah / biografi / arsip / geopolitik* 2.5D parallax documentary.

## The episode registry is created on first use

`references/episode-registry.md` is the dedup ledger that stops two episodes from getting the same title or slug. It is **per-user production state**, so it is deliberately **not** in this repo and is git-ignored.

On first use the skill creates it with two empty tables — `## Titles already produced` and `## Planned (not built yet)` — and appends a row only after you approve an episode. See step 7 of [SKILL.md](SKILL.md).

If you fork this repo, keep it ignored: it accumulates your real episode titles, slugs, dates and release plan.

## Scripts

| Script | Type | Purpose |
| --- | --- | --- |
| [`scripts/build_paper_ornaments.py`](scripts/build_paper_ornaments.py) | CLI | Generates the 4 organic all-torn deckled parchment scraps, the soft-light `paper_grain_overlay.png`, and the `gate1_papers.png` QA sheet. No straight vertical borders. |
| [`scripts/cutout_matting_helper.py`](scripts/cutout_matting_helper.py) | **Library** (import, not run) | `#00D84A` chroma-green and studio-neutral cutout extraction with interior-hole punching and green-spill suppression, plus the Emerald Checkerboard Gate 1 contact-sheet builder. |
| [`scripts/mix_ambient_master.py`](scripts/mix_ambient_master.py) | CLI | Mixes the CC0 ambient drone: `1800 Hz` low-pass, equal-power crossfade loop, `vo_rms * 0.065` bed, `-35 %` speech ducking, `* 0.55` air swells, then two-pass `ffmpeg loudnorm`. |

```bash
# Parchment ornaments + grain overlay + QA sheet
python scripts/build_paper_ornaments.py --assets-dir <episode>/assets [--audit-dir <episode>/audit]

# Ambient master mix -> assets/master_mix.wav
python scripts/mix_ambient_master.py --base-dir <episode> \
  [--beat-sheet beat_sheet.json] [--manifest sound/openverse_manifest.json] \
  [--vo <episode>/vo.wav] [--out <episode>/assets/master_mix.wav]
```

`cutout_matting_helper.py` exposes `chroma_green_cutout()`, `poly_neutral_cutout()`, `fit_bg()` and `save_emerald_gate1_sheet()` for the agent to import directly.

## References

| File | Contents |
| --- | --- |
| [`references/transition-and-visual-catalog.md`](references/transition-and-visual-catalog.md) | HTML/CSS/GSAP recipes for the 5 continuous 1:1 transitions + multi-episode unified Studio wiring |
| [`references/direct-transparent-prompt-pack.md`](references/direct-transparent-prompt-pack.md) | Copy-paste image prompts that return transparent cutouts on the **first pass** (Tier A native alpha, Tier B guaranteed `#00D84A` one-pass key, Tier C neutral fallback) + Flow `/batch` format + alpha verification snippet |

## Layout

```
documentary-geo/
├── SKILL.md                              # the actual skill: workflow, gates, specs
├── README.md
├── LICENSE
├── requirements.txt
├── .gitignore                            # keeps episode-registry.md + __pycache__ out
├── references/
│   ├── transition-and-visual-catalog.md
│   ├── direct-transparent-prompt-pack.md
│   └── episode-registry.md               # git-ignored, created at runtime — per-user state
└── scripts/
    ├── build_paper_ornaments.py          # CLI
    ├── cutout_matting_helper.py          # library
    └── mix_ambient_master.py             # CLI
```

## License

MIT — see [LICENSE](LICENSE).
