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

    def inpaint(self, region, source, sigma=6, lines=0.36):
        """A sheet-res RGBA canvas: `region` painted with the colours of the `source` pixels round it:
        a normalised blur at sigma, then 2x and 4x sigma where no source is near (single nearest
        pixels left stair-stepped chunks), the nearest source pixel only as a last resort; lines are
        not sources."""
        S = self.S
        src = source & self.a & ~ndimage.binary_dilation(self.luma < lines, iterations=2)
        idx = ndimage.distance_transform_edt(~src, return_distances=False, return_indices=True)
        rgb = S[..., :3][idx[0], idx[1]].astype(np.float32)
        done = np.zeros(src.shape, bool)
        for sg in (sigma, 2 * sigma, 4 * sigma):
            wgt = ndimage.gaussian_filter(src.astype(np.float32), sg)
            sm = np.stack([ndimage.gaussian_filter(S[..., k].astype(np.float32) * src, sg) for k in range(3)], axis=2)
            ok = (wgt > 0.05) & ~done
            rgb = np.where(ok[..., None], sm / np.maximum(wgt[..., None], 1e-6), rgb)
            done |= ok
        out = np.zeros((self.H, self.W, 4), np.uint8)
        out[..., :3] = np.clip(rgb, 0, 255).round().astype(np.uint8)
        out[..., 3] = region * 255
        return out

    # ---------------------------------------------------------------- face pieces (Gemini)
    def place(self, piece, scale, x, y):
        """A Gemini piece on a RES canvas: scale (piece -> sheet) and top-left (sheet px)."""
        im = Image.fromarray(piece)
        s = scale * self.RES
        im = im.resize((max(2, round(im.width * s)), max(2, round(im.height * s))), Image.LANCZOS)
        return rk.paste((self.H * self.RES, self.W * self.RES), np.asarray(im), round(x * self.RES), round(y * self.RES))

    def face_patch(self, placed, clip, max_off=30, own_edge=None, colour_ok=None):
        """Clip a placed patch; match its skin to the sheet's: the median offset over the pixels in the
        clip's soft edge where both are skin and close already (a tongue or teeth under the edge is
        not skin to match: it pulled whole mouths yellow), at most `max_off` per channel. colour_ok
        (rgb -> bool): what counts as skin (default skin-like; a light fur needs its own)."""
        ok = colour_ok or rk.skin_like
        a = placed[..., 3] > 200
        ring = a & (clip > 0.05) & (clip < 0.95)
        ring &= ok(placed) & ok(self.S2)
        ring &= (np.abs(placed[..., :3].astype(int) - self.S2[..., :3].astype(int)) < 50).all(axis=-1)
        if ring.sum() >= 20:
            off = np.median(self.S2[..., :3][ring].astype(np.float32), axis=0) - np.median(placed[..., :3][ring].astype(np.float32), axis=0)
            placed = rk.shift(placed, np.clip(off, -max_off, max_off))
        if own_edge:
            # never the patch's own rim (Gemini's keyed edge showed as a faint dotted ring)
            inner = ndimage.binary_erosion(placed[..., 3] > 200, iterations=own_edge * self.RES)
            clip = np.minimum(clip, ndimage.gaussian_filter(inner.astype(np.float32), self.RES))
        return rk.with_alpha(placed, clip)


def inpaint(S, A, dark, region, source, sigma=6):
    """A sheet-res RGBA canvas: `region` painted with the colours of the `source` pixels round it
    (a normalised blur, the nearest source pixel where none is close); lines are not sources."""
    H, W = S.shape[:2]
    src = source & A & ~ndimage.binary_dilation(dark, iterations=2)
    wgt = ndimage.gaussian_filter(src.astype(np.float32), sigma)
    sm = np.stack([ndimage.gaussian_filter(S[..., k].astype(np.float32) * src, sigma) for k in range(3)], axis=2)
    idx = ndimage.distance_transform_edt(~src, return_distances=False, return_indices=True)
    near = S[..., :3][idx[0], idx[1]].astype(np.float32)
    rgb = np.where(wgt[..., None] > 0.02, sm / np.maximum(wgt[..., None], 1e-6), near)
    out = np.zeros((H, W, 4), np.uint8)
    out[..., :3] = np.clip(rgb, 0, 255).round().astype(np.uint8)
    out[..., 3] = region * 255
    return out


def unit(a, b):
    v = np.subtract(b, a).astype(float)
    return v / np.linalg.norm(v)


def build_arm(C, am, sh, el_y, wr, hem, side, body, src=None, own=None, torso_side=None, sh_r=14, sh_cover=20,
              gusset_drop=22, elbow_ink=3.0, elbow_max=144, fore_end=None, wrist_y=None, colour_ok=None):
    """A sleeved arm cut from the sheet (the Karim rig's arm, for any character), sheet px in:
    am the arm's sheet-res mask (sleeve + bare arm + hand, cut along the sleeve's inner seam),
    sh the shoulder pivot, el_y the elbow's row (its x is the arm's middle there), wr the wrist,
    hem the inner seam's lower end at the sleeve's hem; side "R" (his right, viewer's left: the
    forearm bends clockwise) or "L"; body the painted body (RES), for the armpit gusset; colour_ok
    (rgb -> bool) the sleeve's colour for the elbow patches (default skin-like; a white sleeve needs its own).
    Returns {gusset, shoulder, cover, U, L, hand, elbows, mask, el, er}: see the Karim README."""
    R = C.RES
    src = C.S2 if src is None else src
    own = am if own is None else own
    fore_end = wr[1] - 6 if fore_end is None else fore_end
    wrist_y = wr[1] if wrist_y is None else wrist_y
    am2 = C.up(am)
    row = np.nonzero(own[el_y])[0]
    el = ((row[0] + row[-1]) / 2, el_y)
    er = (row[-1] - row[0]) / 2 + 1
    bu, bl = unit(sh, el), unit(el, wr)
    X2, Y2 = C.X2, C.Y2
    # shoulder ball turning in place; the sleeve above it stays on the body (runs 1.5 px under the ball)
    ball = C.inside(sh, sh_r)
    below_sh = C.beyond(sh, bu)
    hump = am2 * (1 - C.inside(sh, sh_r - 1.5)) * (1 - C.beyond(sh, bu, 1.5))
    # armhole cover: the torso's side of the shoulder round the pivot with the seam's ink, over the arm
    torso_side = (C.a & ~am) if torso_side is None else torso_side
    seam_ink = am & ndimage.binary_dilation(torso_side, iterations=3)
    cover = C.up(torso_side | seam_ink) * np.clip((sh_cover - np.hypot(X2 - sh[0], Y2 - sh[1])) / 2, 0, 1)
    # upper arm: ball, sleeve and arm to the elbow line, then the round end's lower half without the
    # outline band (the halves add up across the line: a max left a hairline)
    lower = C.beyond(el, bu)
    d_in = ndimage.distance_transform_edt(am2 > 0.5) / R
    am_in = np.clip(d_in - elbow_ink, 0, 1)
    upper = np.maximum(ball * am2, np.clip(am2 * below_sh * (1 - lower) + am_in * C.inside(el, er) * lower, 0, 1))
    # forearm with a round top of the sheet's own pixels, down to fore_end
    fore = am2 * np.maximum(C.beyond(el, bl), C.inside(el, er - 1)) * (1 - C.beyond((0, fore_end), (0, 1)))
    fore_rgba = C.rgba(fore, src=src)
    elbows = C.joint_patches(C.rgba(upper, src=src), fore_rgba, el, er, bu, signs=(1,) if side == "R" else (-1,),
                             max_deg=elbow_max, ink=elbow_ink, colour_ok=colour_ok)
    # armpit gusset: a thin triangle of shirt beside the seam (shoulder, hem end, a point into the
    # body), riding the upper arm behind the body, outlined along its hem-to-torso edge
    n = np.array([bu[1], -bu[0]]) if side == "R" else np.array([-bu[1], bu[0]])
    hem = np.array(hem, float)
    tpt = np.array(sh, float) + n * gusset_drop
    tri = np.ones_like(X2)
    for a_, b_, c_ in ((sh, hem, tpt), (hem, tpt, sh), (tpt, sh, hem)):
        e = np.subtract(b_, a_); nn = np.array([-e[1], e[0]]) / np.linalg.norm(e)
        if np.dot(np.subtract(c_, a_), nn) < 0:
            nn = -nn
        tri = tri * C.beyond(a_, nn, -0.5)
    gus = body.copy()
    gus[..., 3] = np.clip(tri * body[..., 3], 0, 255).round().astype(np.uint8)
    gus = C.over(gus, C.rgba(tri, src=src))
    e = tpt - hem; e /= np.linalg.norm(e)
    nrm = np.array([-e[1], e[0]])
    line = np.clip((1.2 - np.abs((X2 - hem[0]) * nrm[0] + (Y2 - hem[1]) * nrm[1])) * R, 0, 1)
    line = line * C.beyond(hem, e, -1) * C.beyond(tpt, -e, -1)
    gusset = C.over(C.rgba(line, np.array(rk.INK)), gus)
    hand = am2 * C.beyond((0, wrist_y - 10), (0, 1))
    return {"gusset": gusset, "shoulder": C.rgba(hump, src=src), "cover": C.rgba(cover, src=src),
            "U": C.rgba(upper, src=src), "L": fore_rgba, "hand": C.rgba(hand), "elbows": elbows,
            "mask": own, "el": el, "er": er}


CAP = {"relaxed": "top", "open": "bottom", "point": "bottom", "fist": "bottom", "grip": "top", "glass": "right",
       "thumbsup": "right", "wave": "bottom"}


def build_hands(C, pieces, box, wr, tip, sheet_hand, cap=None, scales=(0.12, 0.35), back=12):
    """Gemini hands for one side: `pieces` {variant: RGBA} with "relaxed" registered on the sheet's
    own hand inside `box`; each variant's wrist cap trimmed and `back` px up the forearm from the
    wrist, fingers along wr->tip. Returns {scale, score, skin_offset, trim, variants: {v: (arr, box)}}."""
    from register import register
    cap = {**CAP, **(cap or {})}
    rh = register(C.S, pieces["relaxed"], box, scales)
    bone = np.subtract(tip, wr).astype(float)
    bone /= np.linalg.norm(bone)
    anchor = np.array(wr, float) - bone * back
    off = rk.skin_offset(pieces["relaxed"], sheet_hand)
    out = {"scale": rh["scale"], "score": rh["score"], "skin_offset": [round(float(v), 1) for v in off],
           "trim": {}, "variants": {}}
    for v, pc in pieces.items():
        if v == "relaxed":
            continue
        piece, cut = rk.trim_cap(rk.shift(pc, off), cap[v])
        out["trim"][v] = round(cut * rh["scale"], 1)
        out["variants"][v] = rk.attach(piece, rh["scale"], cap[v], anchor, bone, C.RES)
    return out


# 23-hands-talk (locked, Gemini): whole drawn arms (sleeve, arm and hand) for the talking poses. Row 1 is
# the figure's right arm (the viewer's left), row 2 its left; row 3 c1 both arms in namaste.
TALK = {"palm": 1, "chest": 2, "hip": 3, "finger": 4}
# the rig's own arm pieces a talking arm stands in for (per side; `armpit` is shared by both)
TALK_HIDE = ("armU", "armL", "gusset", "hand", "elbow", "shoulder", "cover")


def _window_median(S, pt, r=4):
    x, y = int(round(pt[0])), int(round(pt[1]))
    w = S[max(y - r, 0): y + r + 1, max(x - r, 0): x + r + 1]
    a = w[..., 3] > 200
    lum = w[..., :3].astype(np.float32) @ np.array([0.299, 0.587, 0.114], np.float32)
    ok = a & (lum > 90)
    return np.median(w[..., :3][ok if ok.any() else a].astype(np.float32), 0)


def _sleeves(pc, skin_rgb, cloth_rgb):
    """A drawn arm's sleeve pieces: [(far end, cuff)] (piece px), the far end being the middle of its cut
    at the shoulder (the sleeve pixels farthest from the skin), the cuff where the skin comes out."""
    a = pc[..., 3] > 128
    rgb = pc[..., :3].astype(np.float32)
    lum = rgb @ np.array([0.299, 0.587, 0.114], np.float32)
    paint = a & (lum > 70)
    # by the colour's hue, not its brightness (the arm's shade is nearer a red sleeve's brightness)
    ch = lambda c: np.stack([c[..., 1] / np.maximum(c[..., 0], 1), c[..., 2] / np.maximum(c[..., 0], 1),
                             c.sum(-1) / 765 * 0.3], -1)
    q, qs = ch(rgb), ch(np.asarray(skin_rgb, np.float32))
    ds = np.abs(q - qs).sum(-1)
    # the sleeve's colour from the piece itself: its paint least like the skin (a sample on the sheet
    # can land on a braid or a gamchha over the sleeve)
    far_ = paint & (ds > np.percentile(ds[paint], 75))
    cloth_rgb = np.median(rgb[far_], 0)
    qc = ch(np.asarray(cloth_rgb, np.float32))
    dc = np.abs(q - qc).sum(-1)
    skin = paint & (ds <= dc)
    cloth = ndimage.binary_opening(paint & (dc < ds), iterations=2)
    # the arms' skin: its big shapes (not a sleeve's light edge, which reads as skin too)
    lab_s, ns = ndimage.label(ndimage.binary_opening(skin, iterations=2))
    if ns:
        sizes = ndimage.sum(np.ones_like(lab_s), lab_s, range(1, ns + 1))
        skin = np.isin(lab_s, 1 + np.nonzero(sizes >= 0.25 * sizes.max())[0])
    lab, n = ndimage.label(cloth)
    out = []
    dist = ndimage.distance_transform_edt(~skin)
    for k in range(1, n + 1):
        m = lab == k
        if m.sum() < 0.01 * a.sum():
            continue
        d = dist[m]
        ys, xs = np.nonzero(m)
        far = d >= np.percentile(d, 92)
        near = d <= np.percentile(d, 4)
        out.append(((xs[far].mean(), ys[far].mean()), (xs[near].mean(), ys[near].mean()), int(m.sum())))
    out.sort(key=lambda o: -o[2])
    return out


def _clean_rim(pc):
    """A piece without the pale rim Gemini left on a cut outside its outline (it showed as a white
    sliver at the shoulder): near-white pixels reached from the outside without crossing a line."""
    rgb = pc[..., :3].astype(np.int16)
    pale = (pc[..., 3] > 0) & (rgb.min(-1) > 200) & (rgb.max(-1) - rgb.min(-1) < 40)
    lab, _ = ndimage.label(pale | (pc[..., 3] == 0))
    outside = np.unique(lab[pc[..., 3] == 0])
    rim = pale & np.isin(lab, outside[outside > 0])
    if rim.any():
        pc = pc.copy()
        pc[ndimage.binary_dilation(rim, iterations=1) & pale, 3] = 0
    return pc


def _placed(C, pc, k, x, y):
    """A piece scaled by k (piece -> sheet px) at RES, with its box (x, y, w, h) in sheet px: it may
    reach past the sheet's edges (an arm held out)."""
    im = Image.fromarray(_clean_rim(pc))
    im = im.resize((max(2, round(im.width * k * C.RES)), max(2, round(im.height * k * C.RES))), Image.LANCZOS)
    a = np.asarray(im)
    return a, (x, y, a.shape[1] / C.RES, a.shape[0] / C.RES)


def _same_shape(a, b, iou=0.88):
    """Two pieces drawn the same way round (their shapes, at one size, overlap by `iou`)."""
    size = (64, 64)
    m = [np.asarray(Image.fromarray(((x[..., 3] > 128) * 255).astype(np.uint8)).resize(size)) > 127 for x in (a, b)]
    u = (m[0] | m[1]).sum()
    return u > 0 and (m[0] & m[1]).sum() / u >= iou


def talk_arms(C, part, folder, joints, skin_pt=None, scale=None, inset=0.18):
    """The talking arms: {side: {pose: (RES image, sheet box)}} (and "namaste" on R, for both arms).
    While one shows, the rig's own arm on that side is hidden (TALK_HIDE, and the shared armpit piece).
    One scale for them all (Gemini drew them on one sheet): the median over the poses of the sheet's
    sleeve (shoulder joint to sleeve hem) over the piece's (its cut to its cuff), or `scale`. Each
    piece's sleeve cut goes on the shoulder joint; drawn as Gemini drew it (not bent by the bones)."""
    out, rep, found = {"R": {}, "L": {}}, {}, []
    for s, row in (("R", 1), ("L", 2)):
        j = joints[s]
        sl = float(np.hypot(j["sh"][0] - j["hem"][0], j["sh"][1] - j["hem"][1]))
        skin_rgb = _window_median(C.S, skin_pt[s] if skin_pt else j["wr"])
        cloth_rgb = _window_median(C.S, ((j["sh"][0] + j["hem"][0]) / 2, (j["sh"][1] + j["hem"][1]) / 2))
        for v, col in TALK.items():
            pc = part(folder, f"r{row}c{col}")
            if s == "R" and _same_shape(pc, part(folder, f"r2c{col}")):
                # Gemini drew the left arm's pose twice (not mirrored): the right arm is its mirror
                pc = np.ascontiguousarray(pc[:, ::-1])
            sv = _sleeves(pc, skin_rgb, cloth_rgb)
            if sv:
                far, cuff, _ = sv[0]
                found.append((s, v, pc, far, sl / max(float(np.hypot(far[0] - cuff[0], far[1] - cuff[1])), 1.0)))
        if s == "R":
            skin_R, cloth_R = skin_rgb, cloth_rgb
    if not found:
        return out, rep
    ks = np.array([f[4] for f in found])
    k0 = float(np.median(ks))
    k = scale or float(np.median(ks[np.abs(ks / k0 - 1) < 0.25]))   # (a sleeve misread: left out)
    rep = {"scale": round(k, 3), **{f"{s}_{v}": round(kk, 3) for s, v, _, _, kk in found}}
    for s, v, pc, far, _ in found:
        j = joints[s]
        # a little in from the shoulder joint, towards the chest: the sleeve's cut goes under the body's
        # edge (the rig's shoulder and armhole pieces are hidden while a talking arm shows)
        sl = float(np.hypot(j["sh"][0] - j["hem"][0], j["sh"][1] - j["hem"][1]))
        inward = inset * sl * (1 if s == "R" else -1)
        out[s][v] = _placed(C, pc, k, j["sh"][0] + inward - far[0] * k, j["sh"][1] - far[1] * k)
    # namaste: both sleeves' cuts centred between the shoulders
    try:
        pc = part(folder, "r3c1")
    except (FileNotFoundError, OSError):
        return out, rep
    sv = _sleeves(pc, skin_R, cloth_R)[:2]
    if len(sv) == 2:
        (fa, _, _), (fb, _, _) = sorted(sv, key=lambda o: o[0][0])
        shR, shL = joints["R"]["sh"], joints["L"]["sh"]
        out["R"]["namaste"] = _placed(C, pc, k, (shR[0] + shL[0]) / 2 - (fa[0] + fb[0]) / 2 * k,
                                      (shR[1] + shL[1]) / 2 - (fa[1] + fb[1]) / 2 * k)
    return out, rep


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

    def arm(self, s, arm, hands, talk=None):
        """One arm's layers (above the body): shoulder, forearm, hand switch, upper arm, elbow switch,
        (the talking arm switch, talk_{s}: "none" or a drawn pose, on the upper arm's bone), armhole
        cover. The gusset goes behind the body: `part:gusset_{s}@armU_{s}`, see gusset()."""
        self.part(f"shoulder_{s}", "body", arm["shoulder"])
        self.part(f"armL_{s}", f"armL_{s}", arm["L"])
        self.switch(f"hand_{s}", "relaxed", f"hand_{s}", arm["hand"])
        for v, (arr, box) in hands["variants"].items():
            self.placed(f"hand_{s}", v, f"hand_{s}", arr, box)
        self.part(f"armU_{s}", f"armU_{s}", arm["U"])
        self.switch(f"elbow_{s}", "off", f"armU_{s}")
        for b, arr in arm["elbows"].items():
            self.switch(f"elbow_{s}", b, f"armU_{s}", arr)
        if talk:
            self.switch(f"talk_{s}", "none", f"armU_{s}")
            for v, (arr, box) in talk.items():
                self.placed(f"talk_{s}", v, f"armU_{s}", arr, box)
        self.part(f"cover_{s}", "body", arm["cover"])

    def gusset(self, s, arm):
        self.part(f"gusset_{s}", f"armU_{s}", arm["gusset"])

    def arm_bones(self, s, sh, el, wr, tip, parent="body"):
        self.bone(f"armU_{s}", sh, el, parent)
        self.bone(f"armL_{s}", el, wr, f"armU_{s}")
        self.bone(f"hand_{s}", wr, tip, f"armL_{s}")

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
