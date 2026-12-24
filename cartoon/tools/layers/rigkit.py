"""Shared helpers to build a cut-out rig from a LOCKED sheet + sliced Gemini layers.

Coordinates are the locked sheet's pixels. Pieces cut from the sheet keep its resolution;
Gemini pieces are stored at RES x the sheet's scale (sharper), placed with width/height in
sheet units in the SVG, so `toon import` sees one coordinate system.
"""
import base64, io
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage

INK = (46, 26, 16, 255)


def load_rgba(p):
    return np.asarray(Image.open(p).convert("RGBA"))


def resize(arr, size):
    return np.asarray(Image.fromarray(arr).resize(size, Image.LANCZOS))


def poly_mask(shape, pts):
    m = Image.new("L", (shape[1], shape[0]), 0)
    ImageDraw.Draw(m).polygon([tuple(p) for p in pts], fill=255)
    return np.asarray(m) > 0


def ellipse_mask(shape, cx, cy, rx, ry, feather=0.0):
    m = Image.new("L", (shape[1], shape[0]), 0)
    ImageDraw.Draw(m).ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=255)
    if feather:
        m = m.filter(ImageFilter.GaussianBlur(feather))
    return np.asarray(m).astype(np.float32) / 255


def largest(mask, seed=None):
    lab, n = ndimage.label(mask)
    if n == 0:
        return mask
    if seed is not None and lab[seed[1], seed[0]]:
        return lab == lab[seed[1], seed[0]]
    sizes = ndimage.sum(mask, lab, range(1, n + 1))
    return lab == (1 + int(np.argmax(sizes)))


def with_alpha(rgba, mask):
    """rgba with alpha multiplied by mask (bool or 0..1 float)."""
    out = rgba.copy()
    m = mask.astype(np.float32) if mask.dtype != bool else mask.astype(np.float32)
    out[..., 3] = (out[..., 3].astype(np.float32) * m).round().astype(np.uint8)
    return out


def skin_like(rgb):
    """Mid-bright warm pixels (skin or fur), not lines, hair, teeth or the mouth's inside."""
    a = rgb[..., :3].astype(np.float32)
    lum = (0.299 * a[..., 0] + 0.587 * a[..., 1] + 0.114 * a[..., 2]) / 255
    return (lum > 0.35) & (lum < 0.88) & (a[..., 0] > a[..., 2] + 25) & (a[..., 0] >= a[..., 1])


def colour_match(patch, target, ring):
    """Shift patch colours so its skin pixels in `ring` (bool, patch-sized) match the target's
    skin median there (both sides skin-like, so moustache, lips and lines do not pull it)."""
    ring = ring & skin_like(patch) & skin_like(target)
    if ring.sum() < 20:
        return patch
    off = np.median(target[..., :3][ring].astype(np.float32), axis=0) - np.median(patch[..., :3][ring].astype(np.float32), axis=0)
    off = np.clip(off, -40, 40)
    out = patch.copy()
    out[..., :3] = np.clip(patch[..., :3].astype(np.float32) + off, 0, 255).round().astype(np.uint8)
    return out


def skin_offset(src, ref):
    """Colour offset that brings src's skin median to ref's (both RGBA arrays, any size)."""
    ms = skin_like(src) & (src[..., 3] > 200)
    mr = skin_like(ref) & (ref[..., 3] > 200)
    if ms.sum() < 20 or mr.sum() < 20:
        return np.zeros(3, np.float32)
    off = np.median(ref[..., :3][mr].astype(np.float32), axis=0) - np.median(src[..., :3][ms].astype(np.float32), axis=0)
    return np.clip(off, -40, 40)


def shift(rgba, off):
    out = rgba.copy()
    out[..., :3] = np.clip(rgba[..., :3].astype(np.float32) + off, 0, 255).round().astype(np.uint8)
    return out


def paste(canvas_shape, piece, x, y):
    """Place an RGBA piece on an empty canvas (sheet size) at top-left (x, y); clips at edges."""
    H, W = canvas_shape[:2]
    out = np.zeros((H, W, 4), np.uint8)
    h, w = piece.shape[:2]
    x0, y0 = max(0, x), max(0, y)
    x1, y1 = min(W, x + w), min(H, y + h)
    if x1 > x0 and y1 > y0:
        out[y0:y1, x0:x1] = piece[y0 - y:y1 - y, x0 - x:x1 - x]
    return out


def first_dark_row(piece, band=0.3, luma=0.35):
    """First row (from the top) where the central band has a dark pixel: a mouth's lip line or opening."""
    h, w = piece.shape[:2]
    c0, c1 = int(w * (0.5 - band / 2)), int(w * (0.5 + band / 2))
    g = (0.299 * piece[..., 0] + 0.587 * piece[..., 1] + 0.114 * piece[..., 2]) / 255
    dark = (g < luma) & (piece[..., 3] > 200)
    rows = np.nonzero(dark[:, c0:c1].any(axis=1))[0]
    return int(rows[0]) if len(rows) else h // 2


def cap_end(piece, side):
    """Centre of the wrist cap: the middle of the opaque pixels on the outermost 6% of `side`."""
    a = piece[..., 3] > 128
    h, w = a.shape
    if side in ("top", "bottom"):
        rows = np.nonzero(a.any(axis=1))[0]
        r0 = rows[0] if side == "top" else rows[-1]
        k = max(2, int(h * 0.06))
        band = a[r0:r0 + k] if side == "top" else a[r0 - k + 1:r0 + 1]
        xs = np.nonzero(band.any(axis=0))[0]
        return np.array([(xs[0] + xs[-1]) / 2, float(r0)])
    cols = np.nonzero(a.any(axis=0))[0]
    c0 = cols[0] if side == "left" else cols[-1]
    k = max(2, int(w * 0.06))
    band = a[:, c0:c0 + k] if side == "left" else a[:, c0 - k + 1:c0 + 1]
    ys = np.nonzero(band.any(axis=1))[0]
    return np.array([float(c0), (ys[0] + ys[-1]) / 2])


def trim_cap(piece, side, frac=0.9, ramp=10, look=40):
    """Cut a hand's wrist stub back to where it is `frac` of its full width (the drawn stub ends in a
    rounded, outlined tip with a key fringe that showed on the forearm), fading in over `ramp` px.
    Returns (piece, px cut from the cap end, in piece px)."""
    a = piece[..., 3] > 128
    flip_t = side in ("left", "right")
    rev = side in ("bottom", "right")
    v = a.T if flip_t else a
    v = v[::-1] if rev else v
    rows = np.nonzero(v.any(axis=1))[0]
    r0 = rows[0]
    wid = np.array([np.ptp(np.nonzero(v[r])[0]) if v[r].any() else 0 for r in range(r0, min(r0 + look, v.shape[0]))])
    full = wid.max()
    cut = int(np.argmax(wid >= frac * full))
    ramp_a = np.clip((np.arange(v.shape[0]) - (r0 + cut)) / ramp, 0, 1).astype(np.float32)
    ramp_a = ramp_a[::-1] if rev else ramp_a
    out = piece.copy()
    if flip_t:
        out[..., 3] = (out[..., 3] * ramp_a[None, :]).round().astype(np.uint8)
    else:
        out[..., 3] = (out[..., 3] * ramp_a[:, None]).round().astype(np.uint8)
    return out, cut


FINGER_DIR = {"top": np.array([0.0, 1.0]), "bottom": np.array([0.0, -1.0]), "left": np.array([1.0, 0.0]), "right": np.array([-1.0, 0.0])}


def attach(piece, scale, cap_side, anchor, bone_dir, res):
    """A hand variant scaled to the sheet (x res for storage), rotated so its cap->fingers
    direction runs along bone_dir, with its cap at `anchor` (sheet units).
    Returns (rgba stored at res, (x, y, w, h) in sheet units)."""
    im = Image.fromarray(piece)
    s = scale * res
    im = im.resize((max(2, round(im.width * s)), max(2, round(im.height * s))), Image.LANCZOS)
    arr = np.asarray(im)
    cap = cap_end(arr, cap_side)
    fd = FINGER_DIR[cap_side]
    ang_from = np.degrees(np.arctan2(fd[1], fd[0]))
    ang_to = np.degrees(np.arctan2(bone_dir[1], bone_dir[0]))
    rot = ang_to - ang_from          # degrees, counter-clockwise in image coords (y down: clockwise on screen)
    # PIL rotates counter-clockwise for positive angles in the usual (y up) sense; image y is down,
    # so a positive screen-clockwise angle is a negative PIL angle.
    w0, h0 = im.size
    im2 = im.rotate(-rot, resample=Image.BICUBIC, expand=True)
    w1, h1 = im2.size
    # where the cap moved: rotate (cap - centre) by rot (screen-clockwise, y down)
    t = np.radians(rot)
    c, s_ = np.cos(t), np.sin(t)
    v = cap - np.array([w0 / 2, h0 / 2])
    v2 = np.array([c * v[0] - s_ * v[1], s_ * v[0] + c * v[1]])
    cap2 = v2 + np.array([w1 / 2, h1 / 2])
    x = anchor[0] - cap2[0] / res
    y = anchor[1] - cap2[1] / res
    return np.asarray(im2), (x, y, w1 / res, h1 / res)


def png_href(arr):
    buf = io.BytesIO()
    Image.fromarray(arr).save(buf, "PNG", optimize=True)
    return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode()


def crop_box(arr):
    ys, xs = np.nonzero(arr[..., 3] > 0)
    if len(xs) == 0:
        return None
    return int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1


def svg_image_sheet(arr):
    """An <image> of a sheet-resolution canvas piece, cropped to its content."""
    b = crop_box(arr)
    if b is None:
        return "<rect width='0' height='0'/>", None
    x0, y0, x1, y1 = b
    return f"<image x='{x0}' y='{y0}' width='{x1 - x0}' height='{y1 - y0}' href='{png_href(arr[y0:y1, x0:x1])}'/>", b


def svg_image_placed(arr, x, y, w, h):
    return f"<image x='{x:.2f}' y='{y:.2f}' width='{w:.2f}' height='{h:.2f}' href='{png_href(arr)}'/>"


def bend_switch(keys, thresh=12.0, fps=24, on="on", off="off"):
    """A variant track for a joint-outline switch from a rotation track's keys ([t, deg] or
    [t, deg, easing]; eased segments taken as sineInOut): `on` while |angle| > thresh."""
    def at(t):
        if t <= keys[0][0]:
            return keys[0][1]
        for (t0, v0, *_), (t1, v1, *e) in zip(keys, keys[1:]):
            if t0 <= t <= t1:
                u = 0.0 if t1 == t0 else (t - t0) / (t1 - t0)
                if e:
                    u = (1 - np.cos(np.pi * u)) / 2
                return v0 + (v1 - v0) * u
        return keys[-1][1]
    out, cur = [], None
    for i in range(int(round(keys[-1][0] * fps)) + 1):
        t = i / fps
        v = on if abs(at(t)) > thresh else off
        if v != cur:
            out.append([round(t, 4), v])
            cur = v
    return out
