"""Find where a Gemini part sits on the locked sheet: scale + offset, by template matching.

Matching runs on edge images (gradient magnitude of the grey picture), so it follows the
drawing's lines (brows, lids, lips, knuckles) and not the exact colours, which Gemini shifts
a little. Only the template's opaque pixels count (masked normalised cross-correlation).

    from register import register
    r = register(sheet_rgba, part_rgba, search=(x0, y0, x1, y1), scales=(0.12, 0.3))
    # r = {"scale": s, "x": left, "y": top, "score": ncc}  (in sheet pixels)

A weight mask can restrict matching to the part's stable areas (for a closed-eye patch:
the brows and forehead, not the lids).
"""
import numpy as np
from PIL import Image
from numpy.lib.stride_tricks import sliding_window_view


def _grey(rgba):
    a = rgba.astype(np.float32)
    return (0.299 * a[..., 0] + 0.587 * a[..., 1] + 0.114 * a[..., 2]) / 255


def edges(rgba):
    g = _grey(rgba)
    gx = np.zeros_like(g); gy = np.zeros_like(g)
    gx[:, 1:-1] = g[:, 2:] - g[:, :-2]
    gy[1:-1] = g[2:] - g[:-2]
    return np.hypot(gx, gy)


def _resize(rgba, s):
    im = Image.fromarray(rgba)
    w, h = max(2, round(im.width * s)), max(2, round(im.height * s))
    return np.asarray(im.resize((w, h), Image.LANCZOS))


def _ncc(img, tpl, w):
    """Masked NCC of template tpl (weights w) at every position in img."""
    th, tw = tpl.shape
    win = sliding_window_view(img, (th, tw))            # (H', W', th, tw)
    sw = w.sum()
    tm = (tpl * w).sum() / sw
    t0 = (tpl - tm) * w
    tn = np.sqrt((t0 ** 2).sum()) + 1e-9
    im_mean = np.einsum("ijkl,kl->ij", win, w) / sw
    num = np.einsum("ijkl,kl->ij", win, t0)             # sum w*(I - mean)*(T - tm) = sum I*t0 (t0 sums to 0)
    i2 = np.einsum("ijkl,kl->ij", win ** 2, w) - sw * im_mean ** 2
    return num / (np.sqrt(np.maximum(i2, 1e-12)) * tn)


def register(sheet, part, search, scales, steps=24, weight=None, min_alpha=200):
    """sheet, part: RGBA uint8 arrays. search: box in the sheet the part's top-left may lie in
    (with the part inside it). scales: (lo, hi) range of part->sheet scale, searched in log steps,
    then refined. weight: optional float array the size of `part` (0..1) to restrict matching."""
    x0, y0, x1, y1 = search
    region = edges(sheet[y0:y1, x0:x1])
    best = None

    def try_scale(s):
        nonlocal best
        p = _resize(part, s)
        a = (p[..., 3] >= min_alpha).astype(np.float32)
        if weight is not None:
            wv = np.asarray(Image.fromarray((weight * 255).astype(np.uint8)).resize((p.shape[1], p.shape[0]), Image.BILINEAR)) / 255.0
            a = a * wv
        # ignore the part's own cut edge: erode the mask by 2 px
        from scipy import ndimage
        a = a * ndimage.binary_erosion(a > 0, iterations=2)
        if p.shape[0] >= region.shape[0] or p.shape[1] >= region.shape[1] or a.sum() < 30:
            return
        sc = _ncc(region, edges(p), a)
        j = np.unravel_index(np.argmax(sc), sc.shape)
        v = float(sc[j])
        if best is None or v > best["score"]:
            best = {"scale": s, "x": x0 + int(j[1]), "y": y0 + int(j[0]), "score": v}

    lo, hi = scales
    for s in np.geomspace(lo, hi, steps):
        try_scale(float(s))
    if best:
        s0 = best["scale"]
        step = (hi / lo) ** (1 / (steps - 1))
        for s in np.geomspace(s0 / step, s0 * step, 9):
            try_scale(float(s))
    return best


def place(part, r):
    """The part resized to the registered scale (RGBA array) and its top-left in the sheet."""
    return _resize(part, r["scale"]), (r["x"], r["y"])
