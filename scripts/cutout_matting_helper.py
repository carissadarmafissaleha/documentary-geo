"""Chroma-green (#00D84A) & polynomial studio-neutral cutout extractor + Emerald Checkerboard Gate 1 contact sheet."""
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import binary_closing, binary_erosion, binary_fill_holes, gaussian_filter, label


def chroma_green_cutout(im_rgb: Image.Image, min_hole_px: int = 180, crop: bool = True) -> Image.Image:
    """Key out #00D84A / studio chroma-green backdrop with interior hole punching and green spill suppression."""
    arr = np.array(im_rgb.convert("RGB"), dtype=np.float32)
    r, g, b = arr[..., 0], arr[..., 1], arr[..., 2]
    greenness = g - np.maximum(r, b)
    is_green = (greenness > 28.0) & (g > 70.0)

    labeled_bg, _ = label(is_green)
    border_ids = set(np.unique(labeled_bg[0, :])) | set(np.unique(labeled_bg[-1, :])) | set(np.unique(labeled_bg[:, 0])) | set(np.unique(labeled_bg[:, -1]))
    border_ids.discard(0)
    bcounts = np.bincount(labeled_bg.ravel())
    for bid in range(1, len(bcounts)):
        if bcounts[bid] >= min_hole_px:
            border_ids.add(bid)

    fg = ~np.isin(labeled_bg, list(border_ids))
    labeled_fg, n_fg = label(fg)
    if n_fg > 0:
        fcounts = np.bincount(labeled_fg.ravel())
        fcounts[0] = 0
        fg = labeled_fg == int(np.argmax(fcounts))

    alpha = gaussian_filter(binary_erosion(fg, iterations=1).astype(np.float32), sigma=0.85)
    alpha = np.clip((alpha - 0.08) / 0.88, 0.0, 1.0)

    # Despill green fringe
    max_rb = np.maximum(r, b)
    g_clean = np.where(g > max_rb, max_rb * 0.96 + g * 0.04, g)
    rgba = np.dstack([np.clip(r, 0, 255).astype(np.uint8), np.clip(g_clean, 0, 255).astype(np.uint8), np.clip(b, 0, 255).astype(np.uint8), (alpha * 255).astype(np.uint8)])
    out = Image.fromarray(rgba, mode="RGBA")
    if crop and out.getbbox():
        out = out.crop(out.getbbox())
    return out


def fit_bg(arr: np.ndarray) -> np.ndarray:
    h, w, _ = arr.shape
    ys_s, xs_s, vals_s = [], [], []
    for yy, xx in (np.mgrid[0:40:3, 0:w:6], np.mgrid[40:h:6, 0:70:4], np.mgrid[40:h:6, w - 70 : w : 4]):
        ys_s.append(yy.ravel())
        xs_s.append(xx.ravel())
        vals_s.append(arr[yy, xx].reshape(-1, 3))
    sx = np.concatenate(xs_s) / float(w)
    sy = np.concatenate(ys_s) / float(h)
    sv = np.concatenate(vals_s, axis=0)
    A = np.column_stack([np.ones_like(sx), sx, sy, sx ** 2, sx * sy, sy ** 2])
    coeffs, _, _, _ = np.linalg.lstsq(A, sv, rcond=None)
    gy, gx = np.mgrid[0:h, 0:w]
    nx, ny = (gx / float(w)).ravel(), (gy / float(h)).ravel()
    return (np.column_stack([np.ones_like(nx), nx, ny, nx ** 2, nx * ny, ny ** 2]) @ coeffs).reshape(h, w, 3)


def poly_neutral_cutout(
    im_rgb: Image.Image,
    dist_soft: float = 32.0,
    strip_mid_neutral: bool = False,
    transparent_holes: bool = True,
    min_hole_px: int = 250,
    protect_box: tuple[int, int, int, int] | None = None,
    close_right_edge: bool = False,
) -> Image.Image:
    """Extract subject from studio gray/neutral backdrop while punching out interior background holes."""
    arr = np.array(im_rgb.convert("RGB"), dtype=np.float32)
    h, w, _ = arr.shape
    bg_pred = fit_bg(arr)
    dist = np.sqrt(np.sum((arr - bg_pred) ** 2, axis=-1))
    chroma = np.max(arr, axis=-1) - np.min(arr, axis=-1)
    lum = 0.299 * arr[..., 0] + 0.587 * arr[..., 1] + 0.114 * arr[..., 2]

    cand_bg = (dist < dist_soft) & (chroma < 26.0)
    in_prot = None
    if protect_box is not None:
        gy, gx = np.mgrid[0:h, 0:w]
        x0, y0, x1, y1 = protect_box
        in_prot = (gx >= x0) & (gx <= x1) & (gy >= y0) & (gy <= y1)
    if strip_mid_neutral:
        mid_mask = (chroma < 22.0) & (lum > 62.0) & (lum < 162.0)
        if in_prot is not None:
            mid_mask = mid_mask & (~in_prot)
        cand_bg = cand_bg | mid_mask
    if transparent_holes:
        hole_bg = (dist < 28.0) & (chroma < 24.0)
        if in_prot is not None:
            hole_bg = hole_bg & (~in_prot)
        cand_bg = cand_bg | hole_bg

    labeled_bg, _ = label(cand_bg)
    border_ids = set(np.unique(labeled_bg[0, :])) | set(np.unique(labeled_bg[:, 0])) | set(np.unique(labeled_bg[:, -1]))
    border_ids |= set(np.unique(labeled_bg[-1, : int(w * 0.2)])) | set(np.unique(labeled_bg[-1, int(w * 0.8) :]))
    border_ids.discard(0)
    if transparent_holes:
        bcounts = np.bincount(labeled_bg.ravel())
        for bid in range(1, len(bcounts)):
            if bcounts[bid] >= min_hole_px:
                border_ids.add(bid)

    fg_raw = ~np.isin(labeled_bg, list(border_ids))
    labeled_fg, n_fg = label(fg_raw)
    if n_fg > 0:
        counts = np.bincount(labeled_fg.ravel())
        counts[0] = 0
        fg_core = labeled_fg == int(np.argmax(counts))
    else:
        fg_core = fg_raw

    if close_right_edge:
        ys_r = np.where(np.any(fg_core[:, -15:], axis=1))[0]
        if len(ys_r) > 0:
            padded = np.pad(fg_core, ((0, 0), (0, 1)), mode="constant", constant_values=False)
            padded[int(ys_r.min()) : int(ys_r.max()) + 1, -1] = True
            padded = binary_fill_holes(binary_closing(padded, iterations=4))
            fg_core = padded[:, :-1]
    elif not transparent_holes:
        fg_core = binary_fill_holes(fg_core)

    alpha = gaussian_filter(binary_erosion(fg_core, iterations=1).astype(np.float32), sigma=0.9)
    alpha = np.clip((alpha - 0.08) / 0.88, 0.0, 1.0)
    rgba = np.dstack([np.clip(arr, 0, 255).astype(np.uint8), (alpha * 255).astype(np.uint8)])
    out = Image.fromarray(rgba, mode="RGBA")
    return out.crop(out.getbbox()) if out.getbbox() else out


def save_emerald_gate1_sheet(png_paths: list[Path], out_path: Path, cols: int = 4, cell_w: int = 340, cell_h: int = 420):
    """Render high-contrast Emerald Checkerboard Gate 1 contact sheet (exposes any leftover #808080 gray residue)."""
    rows = (len(png_paths) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * cell_w, rows * cell_h), (18, 18, 18))
    for idx, p in enumerate(png_paths):
        cell = Image.new("RGB", (cell_w, cell_h), (55, 200, 145))
        dc = ImageDraw.Draw(cell)
        for y in range(0, cell_h, 20):
            for x in range(0, cell_w, 20):
                if ((x // 20) + (y // 20)) % 2 == 0:
                    dc.rectangle([x, y, x + 19, y + 19], fill=(30, 155, 110))
        im = Image.open(p).convert("RGBA")
        im.thumbnail((cell_w - 24, cell_h - 44), Image.Resampling.LANCZOS)
        cell.paste(im, ((cell_w - im.width) // 2, 32 + (cell_h - 44 - im.height) // 2), im)
        dc.rectangle([0, 0, cell_w, 26], fill=(12, 12, 12))
        dc.text((8, 7), p.name, fill=(245, 220, 120))
        sheet.paste(cell, ((idx % cols) * cell_w, (idx // cols) * cell_h))
    out_path.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out_path, quality=92)
