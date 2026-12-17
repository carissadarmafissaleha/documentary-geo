"""Generate 5 museum-grade all-torn deckled parchment ornaments (RGBA PNG + soft-light grain overlay) + Emerald QA sheet."""
import argparse
import math
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import distance_transform_edt, gaussian_filter


def fbm_1d(n: int, rng: np.random.Generator, amps=(14.0, 7.0, 3.5, 1.8)) -> np.ndarray:
    x = np.linspace(0.0, 1.0, n, dtype=np.float32)
    out = np.zeros(n, dtype=np.float32)
    for k, a in enumerate(amps):
        freq = 3.0 * (2.3 ** k)
        ph = rng.uniform(0.0, 2.0 * math.pi)
        out += a * np.sin(2.0 * math.pi * freq * x + ph)
    out += rng.normal(0.0, 0.9, n).astype(np.float32)
    return gaussian_filter(out, sigma=1.2)


def parchment_texture(w: int, h: int, seed: int = 11) -> np.ndarray:
    rng = np.random.default_rng(seed)
    coarse = gaussian_filter(rng.normal(0.0, 1.0, (h, w)).astype(np.float32), sigma=28.0)
    med = gaussian_filter(rng.normal(0.0, 1.0, (h, w)).astype(np.float32), sigma=6.0)
    fine = rng.normal(0.0, 0.6, (h, w)).astype(np.float32)
    yy = np.arange(h, dtype=np.float32)[:, None]
    wire = 0.5 * np.sin(2.0 * math.pi * yy / 6.0)
    val = coarse * 18.0 + med * 12.0 + fine * 5.0 + wire * 2.5

    base_r = np.clip(182.0 + val * 1.05, 80, 232)
    base_g = np.clip(156.0 + val * 0.98, 65, 212)
    base_b = np.clip(114.0 + val * 0.88, 45, 175)

    dots = rng.random((h, w)) > 0.9994
    fox = gaussian_filter(dots.astype(np.float32), sigma=3.5) * 90.0
    base_r = np.clip(base_r - fox * 0.55, 40, 235)
    base_g = np.clip(base_g - fox * 0.72, 32, 220)
    base_b = np.clip(base_b - fox * 0.85, 22, 185)
    return np.stack([base_r, base_g, base_b], axis=-1)


def finish_torn_paper(rgb: np.ndarray, mask: np.ndarray, tear_mask: np.ndarray) -> Image.Image:
    dist_in = distance_transform_edt(mask)
    dist_tear = distance_transform_edt(~tear_mask)
    deckle_band = mask & (dist_tear > 0.0) & (dist_tear <= 10.0)
    burn_band = mask & (dist_tear > 10.0) & (dist_tear <= 24.0)

    out = rgb.copy()
    k_fiber = np.clip(1.0 - dist_tear / 10.0, 0.0, 1.0)[..., None] * deckle_band[..., None]
    out = out * (1.0 - 0.55 * k_fiber) + np.array([224.0, 206.0, 174.0]) * (0.55 * k_fiber)
    k_burn = np.clip(1.0 - abs(dist_tear - 15.0) / 9.0, 0.0, 1.0)[..., None] * burn_band[..., None]
    out[..., 0] *= (1.0 - 0.14 * k_burn[..., 0])
    out[..., 1] *= (1.0 - 0.22 * k_burn[..., 0])
    out[..., 2] *= (1.0 - 0.30 * k_burn[..., 0])

    alpha = np.where(mask, np.clip(dist_in / 2.2, 0.0, 1.0), 0.0)
    alpha = np.where(~tear_mask & mask & (dist_tear > 4.0), 1.0, alpha)
    rgba = np.dstack([np.clip(out, 0, 255).astype(np.uint8), (np.clip(alpha, 0, 1) * 255).astype(np.uint8)])
    return Image.fromarray(rgba, mode="RGBA")


def build_all(assets_dir: Path, audit_dir: Path | None = None):
    assets_dir.mkdir(parents=True, exist_ok=True)

    # 1. paper_scrap_top.png (flush top for top: -18px mounting; organic torn left, right, bottom)
    w, h = 900, 240
    rng = np.random.default_rng(101)
    rgb = parchment_texture(w, h, seed=101)
    for ry in (42, 48, 86):
        rgb[ry : ry + 2, :, 0] *= 0.72
        rgb[ry : ry + 2, :, 1] *= 0.65
        rgb[ry : ry + 2, :, 2] *= 0.54
    xx, yy = np.arange(w)[None, :], np.arange(h)[:, None]
    bot_curve = (h * 0.64) + fbm_1d(w, rng, amps=(24.0, 11.0, 5.5, 2.5))
    left_lim = 26.0 + 0.22 * yy + fbm_1d(h, rng, amps=(10.0, 5.0, 2.5))[:, None]
    right_lim = (w - 26.0) - 0.22 * yy + fbm_1d(h, rng, amps=(10.0, 5.0, 2.5))[:, None]
    mask = (yy <= bot_curve[None, :]) & (xx >= left_lim) & (xx <= right_lim)
    tear = (~mask) & (np.roll(mask, 1, axis=0) | np.roll(mask, -1, axis=0) | np.roll(mask, 1, axis=1) | np.roll(mask, -1, axis=1))
    tear[0, :] = False
    finish_torn_paper(rgb, mask, tear).save(assets_dir / "paper_scrap_top.png")

    # 2. paper_scrap_corner_l.png (all 4 sides organically torn)
    w, h = 440, 520
    rng = np.random.default_rng(202)
    rgb = parchment_texture(w, h, seed=202)
    for ry in range(70, 380, 34):
        rgb[ry : ry + 1, 28 : int(w * 0.72), :] *= 0.80
    yy, xx = np.mgrid[0:h, 0:w]
    left_lim = 22.0 + 0.06 * yy + fbm_1d(h, rng, amps=(10.0, 5.0, 2.5))[:, None]
    right_lim = (w * 0.72) - 0.35 * yy + fbm_1d(h, rng, amps=(18.0, 9.0, 4.5, 2.0))[:, None]
    top_lim = 18.0 + fbm_1d(w, rng, amps=(8.0, 4.0, 2.0))[None, :]
    bot_lim = (h * 0.82) - 0.18 * xx + fbm_1d(w, rng, amps=(16.0, 8.0, 4.0, 1.8))[None, :]
    mask = (xx >= left_lim) & (xx <= right_lim) & (yy >= top_lim) & (yy <= bot_lim)
    tear = (~mask) & (np.roll(mask, 1, axis=0) | np.roll(mask, 1, axis=1) | np.roll(mask, -1, axis=0) | np.roll(mask, -1, axis=1))
    finish_torn_paper(rgb, mask, tear).save(assets_dir / "paper_scrap_corner_l.png")

    # 3. paper_scrap_corner_r.png (all 4 sides organically torn)
    rng = np.random.default_rng(303)
    rgb = parchment_texture(w, h, seed=303)
    im_tmp = Image.fromarray(rgb.astype(np.uint8))
    dr = ImageDraw.Draw(im_tmp)
    dr.arc([120, 40, 480, 400], 120, 250, fill=(102, 78, 52), width=2)
    dr.arc([155, 75, 445, 365], 125, 245, fill=(115, 88, 58), width=1)
    rgb = np.array(im_tmp, dtype=np.float32)
    left_lim = (w * 0.28) + 0.34 * yy + fbm_1d(h, rng, amps=(18.0, 9.0, 4.5, 2.0))[:, None]
    right_lim = (w - 22.0) - 0.06 * yy + fbm_1d(h, rng, amps=(10.0, 5.0, 2.5))[:, None]
    top_lim = 18.0 + fbm_1d(w, rng, amps=(8.0, 4.0, 2.0))[None, :]
    bot_lim = (h * 0.82) - 0.18 * (w - 1 - xx) + fbm_1d(w, rng, amps=(16.0, 8.0, 4.0, 1.8))[None, :]
    mask = (xx >= left_lim) & (xx <= right_lim) & (yy >= top_lim) & (yy <= bot_lim)
    tear = (~mask) & (np.roll(mask, 1, axis=0) | np.roll(mask, 1, axis=1) | np.roll(mask, -1, axis=0) | np.roll(mask, -1, axis=1))
    finish_torn_paper(rgb, mask, tear).save(assets_dir / "paper_scrap_corner_r.png")

    # 4. paper_ribbon_note.png
    w, h = 560, 150
    rng = np.random.default_rng(404)
    rgb = parchment_texture(w, h, seed=404)
    rgb[34:36, 36 : w - 36, :] *= 0.72
    rgb[h - 36 : h - 34, 36 : w - 36, :] *= 0.72
    yy, xx = np.mgrid[0:h, 0:w]
    top_l = 16.0 + fbm_1d(w, rng, amps=(5.0, 2.5, 1.4))[None, :]
    bot_l = (h - 18.0) + fbm_1d(w, rng, amps=(5.5, 2.8, 1.5))[None, :]
    left_l = 18.0 + fbm_1d(h, rng, amps=(6.0, 3.0, 1.5))[:, None]
    right_l = (w - 18.0) + fbm_1d(h, rng, amps=(6.0, 3.0, 1.5))[:, None]
    mask = (yy >= top_l) & (yy <= bot_l) & (xx >= left_l) & (xx <= right_l)
    tear = (~mask) & (np.roll(mask, 1, axis=0) | np.roll(mask, -1, axis=0) | np.roll(mask, 1, axis=1) | np.roll(mask, -1, axis=1))
    finish_torn_paper(rgb, mask, tear).save(assets_dir / "paper_ribbon_note.png")

    # 5. paper_grain_overlay.png (mid-grey neutral soft-light laid-paper fiber texture)
    w, h = 720, 1280
    rng = np.random.default_rng(505)
    yy = np.arange(h, dtype=np.float32)[:, None]
    wire = 3.5 * np.sin(2.0 * math.pi * yy / 5.0)
    chain = 2.0 * np.sin(2.0 * math.pi * np.arange(w, dtype=np.float32)[None, :] / 44.0)
    fiber = rng.normal(0.0, 10.0, (h, w)).astype(np.float32) + gaussian_filter(rng.normal(0.0, 14.0, (h, w)).astype(np.float32), sigma=5.0)
    g = np.clip(128.0 + wire + chain + fiber, 72, 184)
    rgb = np.stack([np.clip(g + 4.0, 0, 255), g, np.clip(g - 5.0, 0, 255)], axis=-1).astype(np.uint8)
    Image.fromarray(rgb, mode="RGB").save(assets_dir / "paper_grain_overlay.png", optimize=True)

    if audit_dir is not None:
        audit_dir.mkdir(parents=True, exist_ok=True)
        files = ["paper_scrap_top.png", "paper_scrap_corner_l.png", "paper_scrap_corner_r.png", "paper_ribbon_note.png"]
        tw, th = 460, 260
        sheet = Image.new("RGB", (tw * 2, th * 2), (20, 20, 20))
        for i, fn in enumerate(files):
            cell = Image.new("RGB", (tw, th), (55, 200, 145))
            dc = ImageDraw.Draw(cell)
            for cy in range(0, th, 20):
                for cx in range(0, tw, 20):
                    if ((cx // 20) + (cy // 20)) % 2 == 0:
                        dc.rectangle([cx, cy, cx + 19, cy + 19], fill=(30, 155, 110))
            im = Image.open(assets_dir / fn).convert("RGBA")
            im.thumbnail((tw - 20, th - 40), Image.Resampling.LANCZOS)
            cell.paste(im, ((tw - im.width) // 2, 32 + (th - 40 - im.height) // 2), im)
            dc.rectangle([0, 0, tw, 24], fill=(12, 12, 12))
            dc.text((8, 6), fn, fill=(245, 220, 120))
            sheet.paste(cell, ((i % 2) * tw, (i // 2) * th))
        sheet.save(audit_dir / "gate1_papers.png", quality=92)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--assets-dir", required=True, type=Path)
    ap.add_argument("--audit-dir", default=None, type=Path)
    args = ap.parse_args()
    build_all(args.assets_dir, args.audit_dir)
    print("PAPER_ORNAMENTS_READY:", args.assets_dir)
