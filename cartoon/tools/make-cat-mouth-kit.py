#!/usr/bin/env python3
"""Cat/animal mouth kit cut from a locked drawing (no new art).

Why: the old path (tools/make-mouthless.py + yt02 human visemes) painted
Puchu's white muzzle with an orange blob, erased the nose tip and the
"ω" upper lip, and hung a human smile arc 32 px right of the nose
(slot x from 0.5*width; Puchu's face is off-centre at x~150).

What it writes (all the drawing's full size, registered to it like the
blink lids, so placement needs no anchors):
  <out>/mouthless.png  locked art with ONLY the open mouth (interior +
                       lower lip) erased and refilled from the muzzle
                       around it; nose and the ω line stay = the closed
                       cat mouth (shapes A/X draw nothing extra).
  <out>/B.png C.png D.png E.png  the locked open mouth itself, resampled
                       column by column so every column still hangs
                       from the ω line: B slight (0.4 tall), C open
                       (0.72), D wide (= locked), E round O (0.7 wide).
  <out>/kit.json       box, centre, shapes, source.
  <out>/review.jpg     locked | mouthless | every shape, for the lock.

Usage: make-cat-mouth-kit.py <source.png> <out dir> x0 y0 x1 y1 [cx]
  box = region holding the open mouth (interior must be inside it);
  cx  = mouth centre column (default: centre of the interior).
"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

SHAPES = {"B": (1.0, 0.40), "C": (1.0, 0.72), "D": (1.0, 1.0),
          "E": (0.70, 0.85)}


def dark(rgb):
    lum = rgb[..., :3].astype(int).sum(-1)
    return lum < 330


STROKE = 230   # rgb sum below = ink line (ω, outline); interior 240-560
CREAM = 690    # rgb sum at/above = light muzzle (717; AA edge 600-690)


def open_mouth_mask(rgb, box):
    """Interior + its lower outline, never the ω line above it.

    Per column, top to bottom: light muzzle, then the first ink run =
    the ω stroke (kept: it IS the closed cat mouth; at the centre it
    merges with the philtrum), then the open mouth until the muzzle
    is light again. A column with < 2 px between the ω run and the
    muzzle has no opening (ω corners)."""
    x0, y0, x1, y1 = box
    lum = rgb[..., :3].astype(int).sum(-1)
    m = np.zeros(lum.shape, bool)
    for x in range(x0, x1):
        y = y0
        while y < y1 and lum[y, x] >= STROKE:   # down to the ω stroke
            y += 1
        while y < y1 and lum[y, x] < STROKE:    # through the ω stroke
            y += 1
        top = y
        while y < y1 and lum[y, x] < CREAM:     # interior + lower lip
            y += 1
        if y - top >= 2 and y < y1:
            m[top:y, x] = True
    # ω corners: beside the opening the side outline continues the ω
    # run downward (dark stubs once the inside is gone); cut those runs
    # to the ω stroke width measured on the opening's own columns
    cols = np.nonzero(m.any(0))[0]
    if len(cols):
        cx = (cols.min() + cols.max()) / 2
        widths = []
        for x in cols:
            top = np.nonzero(m[:, x])[0].min()
            y = top - 1
            while y > y0 and lum[y, x] < STROKE:
                y -= 1
            if abs(x - cx) > 5:
                widths.append(top - 1 - y)
        t = int(np.median(widths)) if widths else 4
        for x in range(cols.min() - 8, cols.max() + 9):
            if abs(x - cx) <= 5:      # philtrum + ω peak stay whole
                continue
            y = y0
            while y < y1 and lum[y, x] >= STROKE:
                y += 1
            s0 = y
            while y < y1 and lum[y, x] < STROKE:
                y += 1
            if y - s0 > t + 1:        # ω run runs on = side outline
                end = y
                while end < y1 and lum[end, x] < CREAM:
                    end += 1
                m[s0 + t:end, x] = True
    pale = (lum < 712) & ~m
    g = np.zeros_like(m)
    g[1:] |= m[:-1]
    g[:, 1:] |= m[:, :-1]
    g[:, :-1] |= m[:, 1:]
    return m | (g & pale & (lum >= STROKE))


def fill_from_around(rgba, mask, ring=3):
    """Refill the hole from the light muzzle around it: inverse-square
    distance blend of the ring of non-ink pixels just outside the hole
    (keeps the soft muzzle shading; ink lines are never sources)."""
    lum = rgba[..., :3].astype(int).sum(-1)
    grow = mask.copy()
    for _ in range(ring):
        g = grow.copy()
        g[1:] |= grow[:-1]; g[:-1] |= grow[1:]
        g[:, 1:] |= grow[:, :-1]; g[:, :-1] |= grow[:, 1:]
        grow = g
    src = grow & ~mask & (lum >= CREAM)
    sy, sx = np.nonzero(src)
    cols = rgba[sy, sx, :3].astype(float)
    out = rgba.copy()
    hy, hx = np.nonzero(mask)
    for y, x in zip(hy, hx):
        w = 1.0 / ((sy - y) ** 2 + (sx - x) ** 2 + 1.0) ** 1.5
        out[y, x, :3] = (cols * w[:, None]).sum(0) / w.sum()
    # 1 px soft edge under the ω stroke (the erased AA left a staircase)
    for y, x in zip(hy, hx):
        if y and not mask[y - 1, x] and lum[y - 1, x] < STROKE:
            out[y, x, :3] = (out[y, x, :3].astype(int)
                             + rgba[y - 1, x, :3].astype(int)) // 2
    return out


def _bilinear(img, xs, ys):
    """Sample img (H, W[, C]) at float coords, edge-clamped."""
    h, w = img.shape[:2]
    x0 = np.clip(np.floor(xs).astype(int), 0, w - 2)
    y0 = np.clip(np.floor(ys).astype(int), 0, h - 2)
    fx = np.clip(xs - x0, 0, 1)
    fy = np.clip(ys - y0, 0, 1)
    if img.ndim == 3:
        fx, fy = fx[..., None], fy[..., None]
    a = img[y0, x0] * (1 - fx) + img[y0, x0 + 1] * fx
    b = img[y0 + 1, x0] * (1 - fx) + img[y0 + 1, x0 + 1] * fx
    return a * (1 - fy) + b * fy


def shape_overlay(rgba, m, cx, sx, sy):
    """The locked open mouth, resampled smoothly: destination column x
    reads source column cx+(x-cx)/sx, scaled by sy downward from THIS
    column's ω line (so the lip never detaches). Bilinear colour and a
    bilinear mask as alpha = anti-aliased edges, no column stairs."""
    h, w = m.shape
    cols = np.nonzero(m.any(0))[0]
    tops = np.full(w, np.nan)
    for x in cols:
        tops[x] = np.nonzero(m[:, x])[0].min()
    xs_ok = np.arange(w)[~np.isnan(tops)]
    tops_i = np.interp(np.arange(w), xs_ok, tops[xs_ok])
    out = np.zeros_like(rgba)
    y_lo = int(np.nanmin(tops))
    y_hi = int(np.nonzero(m.any(1))[0].max()) + 2
    lo, hi = cols.min(), cols.max()
    xx, yy = np.meshgrid(np.arange(lo, hi + 1), np.arange(y_lo, y_hi))
    src_x = cx + (xx - cx) / sx
    src_top = np.interp(src_x, np.arange(w), tops_i)
    src_y = src_top + (yy - tops_i[xx]) / sy
    inside = (yy >= tops_i[xx]) & (src_x >= lo) & (src_x <= hi)
    alpha = _bilinear(m.astype(float), src_x, src_y) * inside
    col = _bilinear(rgba[..., :3].astype(float), src_x, src_y)
    region = out[y_lo:y_hi, lo:hi + 1]
    region[..., :3] = col.clip(0, 255).astype(np.uint8)
    region[..., 3] = (alpha * 255).round().astype(np.uint8)
    return out


def main(src, out_dir, x0, y0, x1, y1, cx=None):
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    im = Image.open(src).convert("RGBA")
    rgba = np.array(im)
    box = (x0, y0, x1, y1)
    m = open_mouth_mask(rgba, box)
    if not m.any():
        raise SystemExit("no mouth interior in box")
    cols = np.nonzero(m.any(0))[0]
    if cx is None:
        cx = float(cols.mean())
    Image.fromarray(fill_from_around(rgba, m)).save(out_dir / "mouthless.png")
    for s, (sx, sy) in SHAPES.items():
        Image.fromarray(shape_overlay(rgba, m, cx, sx, sy)).save(
            out_dir / f"{s}.png")
    rows = np.nonzero(m.any(1))[0]
    meta = {"source": str(src).replace("\\", "/"), "box": list(box),
            "cx": round(cx, 1),
            "mouth_bbox": [int(cols.min()), int(rows.min()),
                           int(cols.max()), int(rows.max())],
            "closed": ["A", "X"], "shapes": list(SHAPES),
            "fallback": {"F": "E", "G": "B", "H": "C"}}
    (out_dir / "kit.json").write_text(json.dumps(meta, indent=1))
    review(im, out_dir, meta)
    print(json.dumps(meta))


def review(im, out_dir, meta):
    bx0, by0, bx1, by1 = meta["mouth_bbox"]
    pad = 60
    crop = (bx0 - pad, by0 - pad - 20, bx1 + pad, by1 + pad)
    base = Image.open(out_dir / "mouthless.png")
    tiles = [("locked", im), ("closed A/X", base)]
    for s in SHAPES:
        t = base.copy()
        t.alpha_composite(Image.open(out_dir / f"{s}.png"))
        tiles.append((s, t))
    k = 4
    tw = (crop[2] - crop[0]) * k
    th = (crop[3] - crop[1]) * k
    sheet = Image.new("RGB", (tw * len(tiles), th + 40), "white")
    d = ImageDraw.Draw(sheet)
    for i, (name, t) in enumerate(tiles):
        c = Image.new("RGBA", t.size, "white")
        c.alpha_composite(t)
        c = c.crop(crop).resize((tw, th), Image.LANCZOS)
        sheet.paste(c.convert("RGB"), (i * tw, 40))
        d.text((i * tw + 10, 12), name, fill=(0, 0, 0))
    sheet.save(out_dir / "review.jpg", quality=92)


if __name__ == "__main__":
    a = sys.argv[1:]
    if len(a) < 6:
        raise SystemExit(__doc__)
    main(a[0], a[1], *map(int, a[2:6]),
         float(a[6]) if len(a) > 6 else None)
