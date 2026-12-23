"""Cut Gemini layer sheets (flat magenta background) into named, transparent parts.

    python slice.py <candidates/name-layers> [--out parts] [--only 02-hands.png]

For every PNG in the folder:
  1. key: magenta -> alpha, with the magenta fringe removed from soft edges (despill);
  2. islands: connected shapes; ones closer than GAP px are one part (whiskers, a split stroke);
     specks smaller than MIN_AREA of the canvas are dropped (background noise);
  3. rows: islands are grouped into rows by vertical overlap, each row left to right;
  4. names: if layouts.json has this character + file and the row counts match, parts get its
     names (hand_R_open, mouth_C ...); otherwise r<row>c<col>, and the report says why.
Body edits (01-*.png) are one part on the full canvas, so they stay aligned with the sheet.
Writes <out>/<file-stem>/<name>.png, <out>/manifest.json (box of each part in the source canvas)
and <out>/contact.jpg (every part on grey with its name) for review.

Keying idea and the fringe formula follow saymi313/cartoon-story-reel lean/character.py (MIT).
"""
import argparse, json, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

HERE = Path(__file__).parent
GAP = 10            # px (at the Gemini canvas size): shapes closer than this are one part
MIN_AREA = 0.00015  # of the canvas: smaller islands are noise
MAGENTA = np.array([255.0, 0.0, 255.0])


def key(rgb):
    """RGB uint8 -> RGBA uint8. Magenta-ness = min(R,B) - G: 255 for #FF00FF, below 0 for skin,
    fur and cloth; pinks (tongues, ears, bows) stay under the 40 threshold."""
    a = rgb.astype(float)
    m = np.clip((np.minimum(a[..., 0], a[..., 2]) - a[..., 1] - 40) / 120, 0, 1)
    alpha = 1 - m
    out = a.copy()
    edge = (alpha > 0) & (alpha < 1)
    k = alpha[edge][:, None]
    out[edge] = np.clip((a[edge] - (1 - k) * MAGENTA) / np.maximum(k, 0.05), 0, 255)
    # a last tint check on nearly-opaque edge pixels: pull any remaining magenta cast to grey
    tint = (out[..., 0] + out[..., 2]) / 2 - out[..., 1]
    cast = (alpha < 0.98) & (tint > 30)
    out[cast, 0] = out[cast, 2] = out[cast, 1] + 30
    return np.dstack([out, alpha * 255]).round().astype(np.uint8)


def islands(rgba):
    solid = rgba[..., 3] > 110
    grown = ndimage.binary_dilation(solid, iterations=GAP // 2) if GAP else solid
    lab, n = ndimage.label(grown)
    lab = np.where(rgba[..., 3] > 0, lab, 0)
    min_px = MIN_AREA * solid.size
    out = []
    for i, sl in enumerate(ndimage.find_objects(lab), 1):
        if sl is None:
            continue
        area = int(((lab[sl] == i) & solid[sl]).sum())
        if area < min_px:
            continue
        ys, xs = sl
        out.append(dict(i=i, x0=xs.start, y0=ys.start, x1=xs.stop, y1=ys.stop, area=area))
    return lab, out


def rows(bs):
    """Group into rows: sorted by centre, an island joins the current row if its centre lies
    between the row's median top and median bottom (medians, so one tall piece such as a side
    head does not swallow the next row)."""
    bs = sorted(bs, key=lambda b: (b["y0"] + b["y1"]) / 2)
    out = []
    for b in bs:
        if out:
            r = out[-1]
            top = float(np.median([x["y0"] for x in r]))
            bot = float(np.median([x["y1"] for x in r]))
            if top <= (b["y0"] + b["y1"]) / 2 <= bot:
                r.append(b)
                continue
        out.append([b])
    return [sorted(r, key=lambda b: b["x0"]) for r in out]


def crop(rgba, lab, b):
    sl = (slice(b["y0"], b["y1"]), slice(b["x0"], b["x1"]))
    piece = rgba[sl].copy()
    piece[..., 3] = np.where(lab[sl] == b["i"], piece[..., 3], 0)
    return Image.fromarray(piece)


def layout_for(layouts, char, stem):
    """layouts.json: {"_kinds": {kind: [[row names]...]}, char: {stem: kind or [[...]]}}"""
    spec = layouts.get(char, {}).get(stem)
    if spec is None:
        spec = layouts.get("_default", {}).get(stem)
    if isinstance(spec, str):
        spec = layouts["_kinds"][spec]
    return spec


def slice_folder(folder, out, only=None, layouts=None):
    folder, out = Path(folder), Path(out)
    char = folder.name.removesuffix("-layers")
    layouts = layouts or json.loads((HERE / "layouts.json").read_text(encoding="utf-8"))
    manifest, report, thumbs = {"character": char, "files": {}}, [], []
    for src in sorted(folder.glob("*.png")):
        if only and src.name not in only:
            continue
        stem = src.stem
        rgba = key(np.asarray(Image.open(src).convert("RGB")))
        H, W = rgba.shape[:2]
        d = out / stem
        d.mkdir(parents=True, exist_ok=True)
        entry = {"source": src.name, "canvas": [W, H], "parts": {}}
        if H > W:  # portrait canvas = an edit of the locked sheet: one part, full canvas
            Image.fromarray(rgba).save(d / "body.png")
            ys, xs = np.nonzero(rgba[..., 3] > 110)
            entry["parts"]["body"] = {"box": [int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1], "full_canvas": True}
            thumbs.append((f"{stem}/body", Image.fromarray(rgba).crop(entry["parts"]["body"]["box"])))
            manifest["files"][stem] = entry
            report.append(f"{src.name}: body, full canvas {W}x{H}")
            continue
        lab, bs = islands(rgba)
        rs = rows(bs)
        counts = [len(r) for r in rs]
        spec = layout_for(layouts, char, stem)
        names = None
        if spec is not None and [len(r) for r in spec] == counts:
            names = spec
            note = "named"
        elif spec is not None:
            note = f"layout {[len(r) for r in spec]} != found {counts}: generic names"
        else:
            note = "no layout: generic names"
        for ri, r in enumerate(rs):
            for ci, b in enumerate(r):
                name = names[ri][ci] if names else f"r{ri + 1}c{ci + 1}"
                img = crop(rgba, lab, b)
                img.save(d / f"{name}.png")
                entry["parts"][name] = {"box": [b["x0"], b["y0"], b["x1"], b["y1"]], "row": ri + 1, "col": ci + 1}
                thumbs.append((f"{stem}/{name}", img))
        entry["rows"] = counts
        entry["note"] = note
        manifest["files"][stem] = entry
        report.append(f"{src.name}: rows {counts} ({note})")
    (out / "manifest.json").write_text(json.dumps(manifest, indent=1), encoding="utf-8")
    contact(thumbs, out / "contact.jpg")
    return report


def contact(thumbs, path, cell=220, cols=10):
    if not thumbs:
        return
    rows_n = (len(thumbs) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * cell, rows_n * (cell + 18)), (128, 128, 128))
    dr = ImageDraw.Draw(sheet)
    for k, (label, im) in enumerate(thumbs):
        x, y = (k % cols) * cell, (k // cols) * (cell + 18)
        t = im.copy()
        t.thumbnail((cell - 8, cell - 8))
        sheet.paste(t, (x + (cell - t.width) // 2, y + (cell - t.height) // 2), t)
        dr.text((x + 4, y + cell), label[-34:], fill="white")
    sheet.save(path, quality=88)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("folder")
    ap.add_argument("--out")
    ap.add_argument("--only", nargs="*")
    a = ap.parse_args()
    out = Path(a.out) if a.out else Path(a.folder) / "parts"
    for line in slice_folder(a.folder, out, a.only):
        print(line)
