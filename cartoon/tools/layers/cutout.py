"""Shared cut-out rig building blocks (from the Karim rig, generalised for every character).

A `Cut` holds one locked sheet and works at RES x its pixels (soft, anti-aliased cut edges):
  up / beyond / inside / poly    soft masks in sheet units
  rgba / over / rot_rgba         pieces from the sheet (or any source) and compositing
  fringe / underlap              sheet-res masks with the sheet's soft outer edge, grown under the
                                 pieces drawn above them (no hairline where two hard edges meet)
  joint_patches                  the bent-joint drawings of a two-piece limb (elbow, knee, tail):
                                 one patch per bend bucket, the two pieces as one shape with one
                                 sheet-thick outline round it, no line inside
  place / face_patch             Gemini face pieces (mouths, lids) onto the sheet, skin matched
`Svg` writes the bone:/part:/switch: layers that `toon import` reads.
"""
import json
import numpy as np
from PIL import Image
from scipy import ndimage

import rigkit as rk

DISC = lambda r: np.hypot(*np.mgrid[-r:r + 1, -r:r + 1]) <= r


class Cut:
    def __init__(self, sheet_path, res=2):
        self.RES = res
        self.S = rk.load_rgba(sheet_path)
        self.H, self.W = self.S.shape[:2]
        self.S2 = rk.resize(self.S, (self.W * res, self.H * res))
        self.a = self.S[..., 3] > 128                       # the sheet's silhouette (sheet res)
        yy, xx = np.mgrid[0:self.H * res, 0:self.W * res]
        self.X2, self.Y2 = (xx + 0.5) / res, (yy + 0.5) / res
        rgb = self.S[..., :3].astype(np.float32)
        self.luma = (0.299 * rgb[..., 0] + 0.587 * rgb[..., 1] + 0.114 * rgb[..., 2]) / 255

    # ---------------------------------------------------------------- soft masks (RES, 0..1)
    def up(self, mask, push=2):
        """Sheet-res mask -> soft RES mask, pushed `push` px out into the empty side."""
        ext = mask | (ndimage.binary_dilation(mask, iterations=push) & ~self.a) if push else mask
        m = Image.fromarray((ext * 255).astype(np.uint8)).resize((self.W * self.RES, self.H * self.RES), Image.BILINEAR)
        return np.asarray(m).astype(np.float32) / 255

    def up_hard(self, mask):
        return np.asarray(Image.fromarray((mask * 255).astype(np.uint8)).resize((self.W * self.RES, self.H * self.RES), Image.NEAREST)) > 0

    def beyond(self, p, d, off=0.0):
        """Soft 1 where (q - p) . d >= off (d a unit vector, sheet units)."""
        return np.clip(((self.X2 - p[0]) * d[0] + (self.Y2 - p[1]) * d[1] - off) * self.RES + 0.5, 0, 1)

    def inside(self, c, r):
        return np.clip((r - np.hypot(self.X2 - c[0], self.Y2 - c[1])) * self.RES + 0.5, 0, 1)

    def poly(self, pts):
        """Sheet-res bool mask of a polygon (sheet px)."""
        return rk.poly_mask(self.S.shape, pts)

    # ---------------------------------------------------------------- pieces
    def rgba(self, alpha, colour=None, src=None):
        """A RES piece: the source's pixels (default the sheet at RES) under a soft alpha, or a flat colour."""
        src = self.S2 if src is None else src
        out = src.copy() if colour is None else np.zeros((self.H * self.RES, self.W * self.RES, 4), np.uint8)
        if colour is not None:
            out[..., :3] = np.asarray(colour)[:3]
        out[..., 3] = np.clip(alpha * (src[..., 3] / 255.0 if colour is None else 1.0) * 255, 0, 255).round().astype(np.uint8)
        return out

    def sheet_piece(self, mask):
        """A sheet-res piece with the sheet's soft fringe."""
        return rk.with_alpha(self.S, self.fringe(mask))

    def fringe(self, mask):
        """The mask plus the sheet's soft outer edge next to it (alpha under 50 %)."""
        return mask | (ndimage.binary_dilation(mask, iterations=2) & (self.S[..., 3] > 0) & ~self.a)

    def underlap(self, mask, above, px=2):
        """The mask grown `px` under the pieces drawn above it."""
        return mask | (ndimage.binary_dilation(mask, iterations=px) & above & self.a)

    @staticmethod
    def over(top, bottom):
        im = Image.fromarray(bottom)
        im.alpha_composite(Image.fromarray(top))
        return np.asarray(im)

    @staticmethod
    def rot_rgba(arr, ang, centre):
        """An RGBA window turned `ang` degrees clockwise on screen about `centre` (window px), premultiplied."""
        a = arr[..., 3:4].astype(np.float32) / 255
        pre = np.concatenate([arr[..., :3].astype(np.float32) * a, a * 255], axis=2)
        out = np.stack([np.asarray(Image.fromarray(np.ascontiguousarray(pre[..., k]), mode="F")
                                   .rotate(-ang, resample=Image.BILINEAR, center=centre)) for k in range(4)], axis=2)
        al = out[..., 3:4] / 255
        rgb = np.where(al > 1e-3, out[..., :3] / np.maximum(al, 1e-3), 0)
        return np.concatenate([np.clip(rgb, 0, 255), np.clip(out[..., 3:4], 0, 255)], axis=2).round().astype(np.uint8)

    # ---------------------------------------------------------------- joints
    def joint_patches(self, U, F, el, er, bu, signs=(1,), step=None, max_deg=144, ink=3.0, lines=0.42, colour_ok=None):
        """Bent-joint patches: U the near piece (drawn over), F the far piece (turned about `el`), both
        RES canvases; `er` the joint's half width; `bu` the near bone's unit direction (towards the
        joint). signs (1,): F bends clockwise on screen (positive angles) only, (-1,) anticlockwise,
        (1, -1) both ways (signed bucket names). Returns {bucket name: RES canvas}. `colour_ok(rgb)` says which pixels are the limb's colour (default
        skin/fur-like): the rest (lines and their soft edges) is painted over from them."""
        R = self.RES
        step = step or rk.ELBOW_STEP
        colour_ok = colour_ok or rk.skin_like
        pr = er + 3.5
        m = int(np.ceil(pr + 4))
        x0, y0 = max(0, int((el[0] - m) * R)), max(0, int((el[1] - m) * R))
        x1, y1 = min(self.W * R, int((el[0] + m) * R)), min(self.H * R, int((el[1] + m) * R))
        Uw, Fw = U[y0:y1, x0:x1], F[y0:y1, x0:x1]
        perp = np.array([-bu[1], bu[0]])
        ts = np.arange(-2 * er, 2 * er, 0.25)
        pts = np.array(el) - np.asarray(bu) * 1.0 + ts[:, None] * perp
        ix = (pts[:, 0] * R).astype(int).clip(0, self.W * R - 1)
        iy = (pts[:, 1] * R).astype(int).clip(0, self.H * R - 1)
        on = ts[U[iy, ix, 3] > 127]
        if len(on) == 0:
            on = np.array([-er + 1, er - 1])
        c = np.array(el, float) + perp * (on.min() + on.max()) / 2
        rd = (on.max() - on.min()) / 2
        xw, yw = self.X2[y0:y1, x0:x1] - el[0], self.Y2[y0:y1, x0:x1] - el[1]
        r = np.hypot(xw, yw)
        rc = np.hypot(self.X2[y0:y1, x0:x1] - c[0], self.Y2[y0:y1, x0:x1] - c[1])
        disc = np.clip((rd - rc) * R + 0.5, 0, 1) * np.clip((xw * bu[0] + yw * bu[1] + 0.5) * R + 0.5, 0, 1)
        fade = np.clip((pr - r) / 1.5, 0, 1)
        centre = (el[0] * R - 0.5 - x0, el[1] * R - 0.5 - y0)
        disc3 = DISC(3 * R)
        out = {}
        jobs = [(b * sg) for sg in signs for b in range(step, max_deg + 1, step)]
        for ang in jobs:
            comp = self.over(Uw, self.rot_rgba(Fw, ang, centre))
            ua = np.maximum(comp[..., 3] / 255.0, disc)
            solid = ndimage.binary_closing(ua > 0.5, structure=disc3, border_value=1)
            ua = np.maximum(ua, ndimage.gaussian_filter(solid.astype(np.float32), 0.5 * R))
            lum = comp[..., :3].astype(np.float32) @ np.array([0.299, 0.587, 0.114], np.float32) / 255
            dark = ndimage.binary_dilation(lum < lines, iterations=2 * R)
            good = solid & colour_ok(comp[..., :3]) & ~dark & (comp[..., 3] > 250)
            wgt = ndimage.gaussian_filter(good.astype(np.float32), 2 * R)
            sm = np.stack([ndimage.gaussian_filter(comp[..., k].astype(np.float32) * good, 2 * R) for k in range(3)], axis=2)
            if good.any():
                idx = ndimage.distance_transform_edt(~good, return_distances=False, return_indices=True)
                near = comp[..., :3][idx[0], idx[1]].astype(np.float32)
            else:
                near = comp[..., :3].astype(np.float32)
            fill = np.where(wgt[..., None] > 0.05, sm / np.maximum(wgt[..., None], 1e-6), near)
            rgb = np.where(good[..., None], comp[..., :3].astype(np.float32), fill)
            dist = ndimage.distance_transform_edt(solid) / R
            inkA = ndimage.gaussian_filter(np.clip(ink - dist + 0.5, 0, 1), 0.6 * R)[..., None]
            rgb = rgb * (1 - inkA) + np.array(rk.INK[:3], np.float32) * inkA
            patch = np.zeros((self.H * R, self.W * R, 4), np.uint8)
            patch[y0:y1, x0:x1, :3] = np.clip(rgb, 0, 255).round().astype(np.uint8)
            patch[y0:y1, x0:x1, 3] = np.clip(ua * fade * 255, 0, 255).round().astype(np.uint8)
            out[rk.elbow_bucket(ang, step, signed=len(signs) > 1)] = patch
        return out

    # ---------------------------------------------------------------- face pieces (Gemini)
    def place(self, piece, scale, x, y):
        """A Gemini piece on a RES canvas: scale (piece -> sheet) and top-left (sheet px)."""
        im = Image.fromarray(piece)
        s = scale * self.RES
        im = im.resize((max(2, round(im.width * s)), max(2, round(im.height * s))), Image.LANCZOS)
        return rk.paste((self.H * self.RES, self.W * self.RES), np.asarray(im), round(x * self.RES), round(y * self.RES))

    def face_patch(self, placed, clip):
        """Clip a placed patch; match its skin to the sheet in a ring at the clip edge."""
        a = placed[..., 3] > 200
        ring = a & (clip > 0.05) & (clip < 0.95)
        placed = rk.colour_match(placed, self.S2, ring)
        return rk.with_alpha(placed, clip)


class Svg:
    """bone:/part:/switch: layers for `toon import`, in the sheet's units."""

    def __init__(self, cut, origin):
        self.c = cut
        self.L = [f"<circle id='origin' cx='{origin[0]}' cy='{origin[1]}' r='2'/>"]

    def bone(self, name, a, b, parent=None):
        pid = f"bone:{name}" + (f"@{parent}" if parent else "")
        self.L.append(f"<line id='{pid}' x1='{a[0]:.2f}' y1='{a[1]:.2f}' x2='{b[0]:.2f}' y2='{b[1]:.2f}'/>")

    def img(self, arr):
        """An <image> of a RES or sheet-res canvas piece, cropped to its content."""
        b = rk.crop_box(arr)
        if b is None:
            return "<rect width='0' height='0'/>"
        x0, y0, x1, y1 = b
        s = arr.shape[0] / self.c.H                     # 1 (sheet res) or RES
        return rk.svg_image_placed(arr[y0:y1, x0:x1], x0 / s, y0 / s, (x1 - x0) / s, (y1 - y0) / s)

    def part(self, name, bone, arr):
        self.L.append(f"<g id='part:{name}@{bone}'>{self.img(arr)}</g>")

    def switch(self, name, variant, bone, arr=None):
        body = "<rect width='0' height='0'/>" if arr is None else self.img(arr)
        self.L.append(f"<g id='switch:{name}/{variant}@{bone}'>{body}</g>")

    def placed(self, name, variant, bone, arr, box):
        x, y, w, h = box
        self.L.append(f"<g id='switch:{name}/{variant}@{bone}'>{rk.svg_image_placed(arr, x, y, w, h)}</g>")

    def write(self, path):
        svg = f"<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 {self.c.W} {self.c.H}'>\n" + "\n".join(self.L) + "\n</svg>"
        path.write_text(svg, encoding="utf-8")
        return len(svg)


def save_parts(folder, pieces):
    """Review PNGs of {name: canvas}, cropped."""
    folder.mkdir(exist_ok=True)
    for name, arr in pieces.items():
        b = rk.crop_box(arr)
        if b:
            Image.fromarray(arr[b[1]:b[3], b[0]:b[2]]).save(folder / f"{name}.png")


def finish_rig(toon_path, controls=None, behaviors=None):
    """Add controls and behaviours to an imported rig."""
    doc = json.loads(toon_path.read_text(encoding="utf-8"))
    if controls is not None:
        doc["controls"] = controls
    if behaviors is not None:
        doc["behaviors"] = behaviors
    toon_path.write_text(json.dumps(doc, ensure_ascii=False), encoding="utf-8")
