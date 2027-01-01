"""Karim Chacha front cut-out rig v2: LOCKED sheet pixels + Gemini layer candidates (NOT locked).

From the locked sheet (assets-library/characters/karim-chacha-front.png, 382x745), untouched:
  head (hair, ears, face, the sheet's own eyes and closed smile), moustache, gamchha,
  both arms (sleeve + upper arm, forearm, the relaxed hand).
From Gemini candidates (assets-library/candidates/karim-layers/, sliced by tools/layers/slice.py):
  body      01-body-v2: torso with shoulders, the neck, the lungi and feet painted where the
            arms, head and gamchha were (lines up with the sheet at shift 0, see REVIEW-ALL.md)
  mouths    04-face: slight/open/wide/o/smile, placed under the sheet's moustache
  eyelids   04-face: half and closed, cropped to the lids (the sheet's brows stay)
  glances   24-eyes-look (locked): left, right, up, worried, tear
  hands     03-hands: open, point, fist, grip, glass for both hands
Writes parts/ (review PNGs), karim-rig.svg (bone:/part:/switch: layers for `toon import`).

    python build_rig.py     (cartoon/.venv, PYTHONUTF8=1)
"""
import json, pathlib, sys
import numpy as np
from PIL import Image
from scipy import ndimage

D = pathlib.Path(__file__).resolve().parent
CART = D.parents[1]
sys.path.insert(0, str(CART / "tools/layers"))
import rigkit as rk  # noqa: E402
from register import register  # noqa: E402
from slice import slice_folder  # noqa: E402

RES = 2                                   # Gemini pieces stored at 2x the sheet's pixels
SHEET = CART / "assets-library/characters/karim-chacha-front.png"
LAYERS = CART / "assets-library/candidates/karim-layers"
SL = D / "build/slice"
P = D / "parts"
P.mkdir(exist_ok=True)

if not (SL / "manifest.json").exists():
    slice_folder(LAYERS, SL)

S = rk.load_rgba(SHEET)
H, W = S.shape[:2]
S2 = rk.resize(S, (W * RES, H * RES))     # the sheet at storage scale, for colour matching
part = lambda f, n: rk.load_rgba(SL / f / f"{n}.png")

# ---------------------------------------------------------------- body (Gemini edit of the sheet)
body_full = rk.load_rgba(SL / "01-body-v2/body.png")
BODY = rk.resize(body_full, (W * RES, H * RES))
body1 = rk.resize(body_full, (W, H))      # sheet scale, for masks
diff = np.abs(S[..., :3].astype(int) - body1[..., :3].astype(int)).sum(axis=2)
sheet_a = S[..., 3] > 128
body_a = body1[..., 3] > 128

# ---------------------------------------------------------------- gamchha (sheet pixels)
# where the sheet differs from the painted shirt inside the gamchha's box
GBOX = [(232, 196), (262, 196), (290, 206), (306, 226), (312, 250), (312, 420), (226, 420), (226, 226)]
g = (diff > 90) & sheet_a & rk.poly_mask(S.shape, GBOX)
g = ndimage.binary_closing(g, iterations=3)
g = ndimage.binary_fill_holes(g)
g = rk.largest(g)
# only the red cloth and its own outline: the box also held a strip of his left sleeve and some shirt,
# which stayed behind on the body when that arm came up
g_box = ndimage.binary_dilation(g, iterations=1) & sheet_a
_rgb = S[..., :3].astype(int)
red = g & (_rgb[..., 0] - _rgb[..., 1] > 45)
red = rk.largest(ndimage.binary_fill_holes(ndimage.binary_closing(red, iterations=3)))
_dark = (0.299 * _rgb[..., 0] + 0.587 * _rgb[..., 1] + 0.114 * _rgb[..., 2]) < 0.4 * 255
g = red | (ndimage.binary_dilation(red, iterations=4) & _dark & g)
g = ndimage.binary_dilation(g, iterations=1) & sheet_a & ndimage.binary_dilation(red, iterations=5)   # its outline's soft edge
g |= g_box & (np.arange(W)[None, :] < 296)     # left of his arm, keep the box's shirt (the gamchha's shadow on it)
GAMCHHA = rk.with_alpha(S, g)

# ---------------------------------------------------------------- head (sheet pixels)
# everything that is not the painted body above the collar: hair, ears, face, the jaw line
# the zone follows the jaw line (measured on the sheet), so no collar or gamchha corner rides along
JAW = [(65, 186), (60, 198), (50, 208), (30, 218), (0, 224)]   # (dx from the face centre, y)
hz = rk.poly_mask(S.shape, [(60, 0), (330, 0), (330, 180), *[(191 + dx + 2, y + 2) for dx, y in JAW],
                            *[(191 - dx - 2, y + 2) for dx, y in reversed(JAW)], (60, 180)])
hm = sheet_a & hz & ((~body_a) | (diff > 60))
hm = ndimage.binary_closing(hm, iterations=2)
hm = ndimage.binary_fill_holes(hm)
hm = rk.largest(hm, seed=(191, 120))
hm = ndimage.binary_fill_holes(ndimage.binary_closing(hm, iterations=4))
hm &= ~g
# the jaw's outline pixels just outside the zone that are not body or gamchha belong to the head too
# (left behind, they floated as a sliver beside the chin when the head tilted)
hm |= ndimage.binary_dilation(hm, iterations=3) & sheet_a & ~g & ~body_a


def fringe(mask):
    """The mask with the sheet's soft outer edge next to it (alpha under 50 %, which the masks above
    leave out): without it the piece's silhouette was a hard, stair-stepped edge."""
    return mask | (ndimage.binary_dilation(mask, iterations=2) & (S[..., 3] > 0) & ~sheet_a)


def underlap(mask, above, px=2):
    """The mask grown `px` under the pieces drawn above it: two hard edges meeting left a hairline
    (the faint box by the neck, at rest too); hidden at rest, it also fills a small move."""
    return mask | (ndimage.binary_dilation(mask, iterations=px) & above & sheet_a)


HEAD = rk.with_alpha(S, fringe(hm))
# the gamchha's tip tucked under the jaw showed as a loose white sliver when the head tilted:
# it rides with the head instead (drawn just under it), so it stays tucked under the jaw
tip = g & ndimage.binary_dilation(hm, iterations=4) & (np.arange(H)[:, None] < 206)
# the gamchha keeps a copy of the tip under it: tilted past ~3 degrees, the head took the tip along
# and left a gap by the jaw; grown 2 px under the head and the tip, edged with the sheet's soft fringe
GAMCHHA = rk.with_alpha(S, fringe(underlap(g, hm, 3)))
TIP = rk.with_alpha(S, fringe(underlap(tip, hm)))
NECK = (191, 214)
GAM_TOP, GAM_BOT = (262, 205), (268, 420)   # the gamchha's hang point on the shoulder and its lower end

# moustache: the dark hair under the nose, so mouths can sit under it
mbox = rk.poly_mask(S.shape, [(138, 150), (246, 150), (246, 186), (138, 186)])
grey = (0.299 * S[..., 0] + 0.587 * S[..., 1] + 0.114 * S[..., 2]) / 255
mm = (grey < 0.36) & mbox & hm
mm = rk.largest(ndimage.binary_closing(mm, iterations=2))
mm = ndimage.binary_fill_holes(mm)
mm = ndimage.binary_dilation(mm, iterations=1) & hm
MOUSTACHE = rk.with_alpha(S, mm)

# ---------------------------------------------------------------- arms (sheet pixels)
# the cut runs along the right edge of the sleeve's inner seam line (measured on the sheet, each arm
# on its own: the left is not an exact mirror), so a raised sleeve keeps that line as its outline and
# takes no shirt from beside it; below the sleeve it follows the bare arm
ARM_INNER = [(76, 374), (72, 440), (69, 486), (57, 491), (57, 506), (66, 512), (66, H)]
SEAM_R = [(79, 205), (79, 240), (81, 260), (82, 280), (84, 300), (87, 320), (88, 340), (88, 360), (87, 368), *ARM_INNER]
SEAM_L = [(80, 205), (84, 240), (86, 250), (86, 330), (85, 340), (83, 350), (82, 360), (81, 368), *ARM_INNER]   # mirrored x
REGION_R = [(0, 205), *SEAM_R, (0, H)]
REGION_L = [(W - 1 - x, y) for x, y in [(0, 205), *SEAM_L, (0, H)]]
# Joints (sheet px). The shoulder sits in the ball of the shoulder, level with the torso's shoulder line (lower, a raised sleeve dipped under it)
# corner; the elbow halfway down the bare arm (with the old one at y440 the forearm was a stub
# half hidden under the upper arm's round end); its x is the arm's middle at that row.
JOINTS = {
    "R": {"sh": (78, 248), "wr": (31, 490), "tip": (30, 556)},
    "L": {"sh": (W - 1 - 78, 248), "wr": (350, 490), "tip": (351, 556)},
}
SH_R = 14                        # the shoulder ball's radius
SH_COVER = 20                    # the armhole cover's radius round the shoulder pivot
GUSSET_DROP = 22                 # how far below the shoulder a raised sleeve's underside meets the torso
HEM = {"R": (88, 360), "L": (W - 1 - 88, 360)}  # (the left one is the mirrored right sleeve's, see below)   # the inner seam's lower end, at the sleeve's hem
ELBOW_Y, WRIST_Y = 382, 490
FORE_END = 484                   # the forearm's lower cut: under the hand's wrist, above the sheet hand's flare
ELBOW_INK = 3.0                  # the arm's outline band (sheet px) left out of the upper arm's round end
ELBOW_MAX = 144                  # the largest elbow bend drawn (degrees)


def band(y0, y1):
    m = np.zeros((H, W), bool)
    m[max(0, y0):min(H, y1)] = True
    return m


# The arm pieces are cut at RES with soft (anti-aliased) cut edges; the silhouette stays the sheet's.
_yy, _xx = np.mgrid[0:H * RES, 0:W * RES]
X2, Y2 = (_xx + 0.5) / RES, (_yy + 0.5) / RES          # sheet units
del _yy, _xx


def up(mask):
    """Sheet-res mask -> soft RES mask, pushed 2 px out into the empty side (the sheet's alpha is the silhouette)."""
    ext = mask | (ndimage.binary_dilation(mask, iterations=2) & ~sheet_a)
    m = Image.fromarray((ext * 255).astype(np.uint8)).resize((W * RES, H * RES), Image.BILINEAR)
    return np.asarray(m).astype(np.float32) / 255


def beyond(p, d, off=0.0):
    """Soft 1 where (q - p) . d >= off (d a unit vector, sheet units)."""
    return np.clip(((X2 - p[0]) * d[0] + (Y2 - p[1]) * d[1] - off) * RES + 0.5, 0, 1)


def inside(c, r):
    return np.clip((r - np.hypot(X2 - c[0], Y2 - c[1])) * RES + 0.5, 0, 1)


def unit(a, b):
    v = np.subtract(b, a).astype(float)
    return v / np.linalg.norm(v)


def rgba2(alpha, colour=None, src=None):
    src = S2 if src is None else src
    out = src.copy() if colour is None else np.zeros((H * RES, W * RES, 4), np.uint8)
    if colour is not None:
        out[..., :3] = np.asarray(colour)[:3]
    out[..., 3] = np.clip(alpha * (src[..., 3] / 255.0 if colour is None else 1.0) * 255, 0, 255).round().astype(np.uint8)
    return out


def over(top, bottom):
    im = Image.fromarray(bottom)
    im.alpha_composite(Image.fromarray(top))
    return np.asarray(im)


def rot_rgba(arr, ang, centre):
    """An RGBA window turned `ang` degrees clockwise on screen about `centre` (window px), premultiplied
    (straight alpha darkened the edges)."""
    a = arr[..., 3:4].astype(np.float32) / 255
    pre = np.concatenate([arr[..., :3].astype(np.float32) * a, a * 255], axis=2)
    out = np.stack([np.asarray(Image.fromarray(np.ascontiguousarray(pre[..., k]), mode="F")
                               .rotate(-ang, resample=Image.BILINEAR, center=centre)) for k in range(4)], axis=2)
    al = out[..., 3:4] / 255
    rgb = np.where(al > 1e-3, out[..., :3] / np.maximum(al, 1e-3), 0)
    return np.concatenate([np.clip(rgb, 0, 255), np.clip(out[..., 3:4], 0, 255)], axis=2).round().astype(np.uint8)


_DISC3 = np.hypot(*np.mgrid[-3 * RES:3 * RES + 1, -3 * RES:3 * RES + 1]) <= 3 * RES


def elbow_patches(side, U, F, el, er, bu):
    """The elbow drawn bent by each bucket's angle (sheet units in, RES canvases out), see the arm loop."""
    pr = er + 3.5                                  # the patch's radius; it fades out over its last 1.5 px
    m = int(np.ceil(pr + 4))
    x0, y0 = max(0, int((el[0] - m) * RES)), max(0, int((el[1] - m) * RES))
    x1, y1 = min(W * RES, int((el[0] + m) * RES)), min(H * RES, int((el[1] + m) * RES))
    Uw, Fw = U[y0:y1, x0:x1], F[y0:y1, x0:x1]
    # the round end: a half disc under the elbow line exactly as wide as the upper arm's silhouette
    # there (measured on the piece, its outline and soft edge included), so the outline runs on
    # into it without a step
    perp = np.array([-bu[1], bu[0]])
    ts = np.arange(-2 * er, 2 * er, 0.25)
    pts = np.array(el) - bu * 1.0 + ts[:, None] * perp
    ix, iy = (pts[:, 0] * RES).astype(int).clip(0, W * RES - 1), (pts[:, 1] * RES).astype(int).clip(0, H * RES - 1)
    on = ts[U[iy, ix, 3] > 127]
    c = np.array(el, float) + perp * (on.min() + on.max()) / 2
    rd = (on.max() - on.min()) / 2
    xw, yw = X2[y0:y1, x0:x1] - el[0], Y2[y0:y1, x0:x1] - el[1]
    r = np.hypot(xw, yw)
    rc = np.hypot(X2[y0:y1, x0:x1] - c[0], Y2[y0:y1, x0:x1] - c[1])
    disc = np.clip((rd - rc) * RES + 0.5, 0, 1) * np.clip((xw * bu[0] + yw * bu[1] + 0.5) * RES + 0.5, 0, 1)
    fade = np.clip((pr - r) / 1.5, 0, 1)
    centre = (el[0] * RES - 0.5 - x0, el[1] * RES - 0.5 - y0)
    out = {}
    for b in range(rk.ELBOW_STEP, ELBOW_MAX + 1, rk.ELBOW_STEP):
        ang = b if side == "R" else -b             # his right forearm bends clockwise on screen, the left anticlockwise
        comp = over(Uw, rot_rgba(Fw, ang, centre))
        ua = np.maximum(comp[..., 3] / 255.0, disc)
        # notches closed (where the arm touched the torso its inside edge is a straight cut, which
        # showed as a step in the outline once bent); what is added is painted skin like the rest
        solid = ndimage.binary_closing(ua > 0.5, structure=_DISC3, border_value=1)
        ua = np.maximum(ua, ndimage.gaussian_filter(solid.astype(np.float32), 0.5 * RES))
        lum = comp[..., :3].astype(np.float32) @ np.array([0.299, 0.587, 0.114], np.float32) / 255
        dark = ndimage.binary_dilation(lum < 0.42, iterations=2 * RES)          # lines and their soft brown edges
        good = solid & rk.skin_like(comp[..., :3]) & ~dark & (comp[..., 3] > 250)
        # lines and gaps painted with the skin round them: a smooth blur of the good pixels (nearest
        # pixel copies left streaks), the nearest good pixel where none is close
        wgt = ndimage.gaussian_filter(good.astype(np.float32), 2 * RES)
        sm = np.stack([ndimage.gaussian_filter(comp[..., k].astype(np.float32) * good, 2 * RES) for k in range(3)], axis=2)
        idx = ndimage.distance_transform_edt(~good, return_distances=False, return_indices=True)
        near = comp[..., :3][idx[0], idx[1]].astype(np.float32)
        fill = np.where(wgt[..., None] > 0.05, sm / np.maximum(wgt[..., None], 1e-6), near)
        rgb = np.where(good[..., None], comp[..., :3].astype(np.float32), fill)
        dist = ndimage.distance_transform_edt(solid) / RES
        ink = ndimage.gaussian_filter(np.clip(ELBOW_INK - dist + 0.5, 0, 1), 0.6 * RES)[..., None]   # soft, no stair steps
        rgb = rgb * (1 - ink) + np.array(rk.INK[:3], np.float32) * ink
        patch = np.zeros((H * RES, W * RES, 4), np.uint8)
        patch[y0:y1, x0:x1, :3] = np.clip(rgb, 0, 255).round().astype(np.uint8)
        patch[y0:y1, x0:x1, 3] = np.clip(ua * fade * 255, 0, 255).round().astype(np.uint8)
        out[rk.elbow_bucket(ang)] = patch
    return out


ARM = {}
for side, region in (("R", REGION_R), ("L", REGION_L)):
    am = sheet_a & rk.poly_mask(S.shape, region) & ~g & ~hm
    am = rk.largest(am)
    own = am
    src = S2
    if side == "L":
        # the gamchha hangs over this shoulder, so the sheet never drew this sleeve's inner side and
        # seam: a raised arm showed a raw cut along the gamchha's edge. His right sleeve, mirrored,
        # fills in where the gamchha hides it (still hidden at rest; the gamchha is drawn on top).
        near_g = ndimage.binary_dilation(g, iterations=4)
        _luma = 0.299 * _rgb[..., 0] + 0.587 * _rgb[..., 1] + 0.114 * _rgb[..., 2]
        own = own & ~(near_g & (_luma < 0.5 * 255))  # the gamchha's outline and shadow left on the sleeve
        mir = ARM["R"]["mask"][:, ::-1] & near_g & ~own
        keep = np.asarray(Image.fromarray((own * 255).astype(np.uint8)).resize((W * RES, H * RES), Image.NEAREST)) > 0
        keep = ndimage.gaussian_filter(ndimage.binary_erosion(keep, iterations=RES).astype(np.float32), 1.5 * RES)[..., None]
        src = (S2 * keep + S2[:, ::-1] * (1 - keep)).round().astype(np.uint8)   # a soft seam between the two
        am = own | mir
    am2 = up(am)
    j = JOINTS[side]
    row = np.nonzero(own[ELBOW_Y])[0]
    j["el"] = ((row[0] + row[-1]) / 2, ELBOW_Y)
    er = (row[-1] - row[0]) / 2 + 1          # the round end spans the whole arm at the elbow
    sh, el = j["sh"], j["el"]
    bu, bl = unit(sh, el), unit(el, j["wr"])
    # shoulder: a ball round the pivot (sleeve only: shirt in it stuck out under the arm) turns in place; the sleeve
    # above it (outside the ball) stays on the body. Before, the sleeve's long thin top swung out
    # and left a wedge and an empty notch at the shoulder when the arm came up.
    ball = inside(sh, SH_R)
    below_sh = beyond(sh, bu)
    hump = am2 * (1 - inside(sh, SH_R - 1.5)) * (1 - beyond(sh, bu, 1.5))   # runs 1.5 px under the ball
    # armhole cover: the torso's side of the shoulder round the pivot, with the seam's ink beside the
    # cut, drawn on the body over the arm. A raised sleeve turns under it: its top's outline hooked
    # over the torso's shoulder line (a beak at the seam), and the armhole seam stays on the shirt.
    torso_side = sheet_a & ~am & ~g & ~hm
    seam_ink = am & ndimage.binary_dilation(torso_side, iterations=3)
    cover = up(torso_side | seam_ink) * np.clip((SH_COVER - np.hypot(X2 - sh[0], Y2 - sh[1])) / 2, 0, 1)
    # upper arm: the ball, the sleeve and the arm down to the elbow line, then the round end's lower
    # half without the arm's outline band (the forearm under it draws that line at rest; bent, the
    # elbow switch draws the round end's own line). With the sheet's outline in it, a bent elbow
    # showed bits of that line inside the forearm: a "C" or a disc on a nearly straight arm.
    lower = beyond(el, bu)
    d_in = ndimage.distance_transform_edt(am2 > 0.5) / RES
    am_in = np.clip(d_in - ELBOW_INK, 0, 1)
    # (the two halves add up across the elbow line: a max left a half-transparent hairline there)
    upper = np.maximum(ball * am2, np.clip(am2 * below_sh * (1 - lower) + am_in * inside(el, er) * lower, 0, 1))
    # forearm: the arm below the elbow line down to FORE_END, with a round top of the sheet's own
    # pixels (as wide as the arm): turned, it stays inside the round end, never a corner poking out.
    # At rest that top is under the upper arm, except the outline band the upper arm leaves out.
    fore = am2 * np.maximum(beyond(el, bl), inside(el, er - 1)) * (1 - beyond((0, FORE_END), (0, 1)))
    fore_rgba = rgba2(fore, src=src)
    # the bent elbow, one patch per bend bucket (rk.elbow_bucket), drawn over both arm pieces: the
    # upper arm over the forearm turned by that bend, plus the whole round end, as one shape; every
    # line inside it painted over with the skin next to it, and one outline drawn round that shape
    # (sheet-thick). So no line of either piece shows inside the joint and the silhouette's line
    # runs on unbroken round the elbow. Off at rest: the sheet's own pixels.
    elbows = elbow_patches(side, rgba2(upper, src=src), fore_rgba, el, er, bu)
    # armpit gusset: the sleeve narrows to a point at the shoulder, so a raised arm left an empty
    # wedge between its underside (the seam) and the torso. A thin triangle of shirt (the painted
    # body's) beside the seam - shoulder, the seam's hem end, a point GUSSET_DROP into the body - rides
    # the upper arm but is drawn behind the body: hidden at rest, it becomes the raised sleeve's
    # underside, straight from the hem to the torso, outlined along that edge.
    n = np.array([bu[1], -bu[0]]) if side == "R" else np.array([-bu[1], bu[0]])   # towards the body
    hem = np.array(HEM[side], float)
    tpt = np.array(sh, float) + n * GUSSET_DROP
    tri = np.ones_like(X2)
    for a_, b_, c_ in ((sh, hem, tpt), (hem, tpt, sh), (tpt, sh, hem)):
        e = np.subtract(b_, a_); nn = np.array([-e[1], e[0]]) / np.linalg.norm(e)
        if np.dot(np.subtract(c_, a_), nn) < 0:
            nn = -nn
        tri = tri * beyond(a_, nn, -0.5)
    gus = BODY.copy()
    gus[..., 3] = np.clip(tri * BODY[..., 3], 0, 255).round().astype(np.uint8)
    gus = over(gus, rgba2(tri, src=src))          # where the painted body stops, the sleeve's own fabric
    e = tpt - hem; el_ = np.linalg.norm(e); e /= el_
    nrm = np.array([-e[1], e[0]])
    line = np.clip((1.2 - np.abs((X2 - hem[0]) * nrm[0] + (Y2 - hem[1]) * nrm[1])) * RES, 0, 1)
    line = line * beyond(hem, e, -1) * beyond(tpt, -e, -1)
    gusset = over(rgba2(line, np.array(rk.INK)), gus)
    hand = am2 * beyond((0, WRIST_Y - 10), (0, 1))     # the sheet's own hand; its top hides under a Gemini hand's wrist
    ARM[side] = {"gusset": gusset, "shoulder": rgba2(hump, src=src), "cover": rgba2(cover, src=src), "U": rgba2(upper, src=src), "L": fore_rgba,
                 "hand": rgba2(hand), "elbows": elbows, "mask": own}

# body holes: where the painted body is empty but the sheet has a pixel that no moving part takes
# (beside the neck under the gamchha's corner), the sheet fills in, so the rest pose has no gap
static = sheet_a & ~hm & ~g & ~ARM["R"]["mask"] & ~ARM["L"]["mask"]
hole = static & ~body_a & band(150, 260)    # only round the neck (lower down it picked up arm outline specks)
hole = underlap(hole, hm | g)
hole2 = np.asarray(Image.fromarray((hole * 255).astype(np.uint8)).resize((W * RES, H * RES), Image.NEAREST)) > 0
BODY = BODY.copy()
BODY[hole2] = S2[hole2]
# under the jaw: the painted neck is narrow, so a tilted head showed background beside it.
# Paint the neck's own shadowed skin under the whole lower head (hidden by the head at rest).
neck_px = body1[185:212, 178:205][..., :3].reshape(-1, 3)
neck_col = np.median(neck_px[body1[185:212, 178:205][..., 3].reshape(-1) > 200], axis=0).astype(np.uint8)
under = (hm | tip) & ~body_a & band(165, 240)
under = ndimage.binary_erosion(under, iterations=5)
under2 = np.asarray(Image.fromarray((under * 255).astype(np.uint8)).resize((W * RES, H * RES), Image.BILINEAR)) > 128
BODY[under2] = np.concatenate([neck_col, [255]])

# ---------------------------------------------------------------- face patches (Gemini)
FACE_ELLIPSE = dict(cx=191, cy=191, rx=33, ry=21)   # where mouths may show: inside the jaw, under the nose
EYES = [(157, 118), (222, 118)]


def onto(piece_full, scale, x, y):
    """A Gemini piece placed on a RES-scale canvas: scale (piece->sheet) and top-left (sheet px)."""
    im = Image.fromarray(piece_full)
    s = scale * RES
    im = im.resize((max(2, round(im.width * s)), max(2, round(im.height * s))), Image.LANCZOS)
    return rk.paste((H * RES, W * RES), np.asarray(im), round(x * RES), round(y * RES))


def face_patch(placed, clip, feather_ring=True):
    """Clip a placed patch, match its skin to the sheet in a ring at the clip edge."""
    a = placed[..., 3] > 200
    ring = a & (clip > 0.05) & (clip < 0.95)
    if feather_ring:
        placed = rk.colour_match(placed, S2, ring)
    return rk.with_alpha(placed, clip)


# mouths: scale and position from the closed mouth registered on the sheet; every other mouth is
# lined up on the closed mouth's lip line (its first dark row), centred on the same x
mc = part("04-face", "mouth_closed")
rm = register(S, mc, (130, 140, 260, 235), (0.12, 0.35))
lip_y = rm["y"] + rk.first_dark_row(mc) * rm["scale"]
mid_x = rm["x"] + mc.shape[1] * rm["scale"] / 2
head2 = np.asarray(Image.fromarray((hm * 255).astype(np.uint8)).resize((W * RES, H * RES), Image.BILINEAR)) > 128
head2_in = ndimage.binary_erosion(head2, iterations=3 * RES)
clip_m = rk.ellipse_mask((H * RES, W * RES), FACE_ELLIPSE["cx"] * RES, FACE_ELLIPSE["cy"] * RES,
                         FACE_ELLIPSE["rx"] * RES, FACE_ELLIPSE["ry"] * RES, feather=3 * RES) * head2_in
MOUTHS = {}
for name in ["mouth_slight", "mouth_open", "mouth_wide", "mouth_o", "mouth_smile"]:
    pc = part("04-face", name)
    s = rm["scale"]
    x = mid_x - pc.shape[1] * s / 2
    y = lip_y - rk.first_dark_row(pc) * s
    MOUTHS[name.split("_")[1]] = face_patch(onto(pc, s, x, y), clip_m)

# eyelids: open eyes registered on the sheet; half/closed with the same scale, positioned by
# matching only their brows and forehead (top 40 %), then cropped to the lids
eo = part("04-face", "eyes_open")
re_ = register(S, eo, (110, 60, 280, 165), (0.1, 0.25))
lids = sum(rk.ellipse_mask((H * RES, W * RES), ex * RES, ey * RES, 21 * RES, 12 * RES, feather=2 * RES) for ex, ey in EYES)
lids = np.clip(lids, 0, 1) * head2_in
LIDS = {}
for name in ["eyes_half", "eyes_closed"]:
    pc = part("04-face", name)
    wgt = np.zeros(pc.shape[:2], np.float32)
    wgt[: int(pc.shape[0] * 0.4)] = 1
    s = re_["scale"]
    r = register(S, pc, (re_["x"] - 12, re_["y"] - 12, re_["x"] + 12 + round(pc.shape[1] * s) + 2, re_["y"] + 12 + round(pc.shape[0] * s) + 2),
                 (s * 0.999, s * 1.001), steps=2, weight=wgt)
    LIDS[name.split("_")[1]] = face_patch(onto(pc, s, r["x"], r["y"]), lids)
# glances (24-eyes-look, locked): left / right (to the viewer's side), up, worried, tear; the first
# piece's two eyes laid on the sheet's eye centres (human_rig._eye_fit), the rest centred on it
from human_rig import _eye_fit  # noqa: E402
LOOKS = {"left": "r1c1", "right": "r1c2", "up": "r1c3", "worried": "r1c4", "tear": "r1c5"}
lref = part("24-eyes-look", LOOKS["left"])
rl = _eye_fit(lref, EYES)
for name, pn in LOOKS.items():
    pc = part("24-eyes-look", pn)
    s = rl["scale"]
    LIDS[name] = face_patch(onto(pc, s, rl["x"] + (lref.shape[1] - pc.shape[1]) * s / 2,
                                 rl["y"] + (lref.shape[0] - pc.shape[0]) * s / 2), lids)

# ---------------------------------------------------------------- hands (Gemini)
# scale from the relaxed hand registered on the sheet's own hand; each variant's wrist cap sits
# 12 px up the forearm from the wrist, fingers along the hand bone (down at rest)
CAP = {"relaxed": "top", "open": "bottom", "point": "bottom", "fist": "bottom", "grip": "top", "glass": "right"}
HANDS = {}
for side, box in (("R", (0, 430, 95, 585)), ("L", (290, 430, W, 585))):
    rh = register(S, part("03-hands", f"hand_{side}_relaxed"), box, (0.12, 0.35))
    j = JOINTS[side]
    bone = np.subtract(j["tip"], j["wr"]).astype(float)
    bone /= np.linalg.norm(bone)
    anchor = np.array(j["wr"], float) - bone * 12
    HANDS[side] = {"scale": rh["scale"], "score": rh["score"], "variants": {}}
    # Gemini's skin runs a little lighter: bring every variant to the sheet hand's skin
    off = rk.skin_offset(part("03-hands", f"hand_{side}_relaxed"), ARM[side]["hand"])
    HANDS[side]["skin_offset"] = [round(float(v), 1) for v in off]
    HANDS[side]["trim"] = {}
    for v in ["open", "point", "fist", "grip", "glass"]:
        # the stub's rounded tip goes (it showed as a narrow, fringed step on the forearm); the
        # trimmed wrist, as wide as the forearm, starts 6 px over the forearm's end
        piece, cut = rk.trim_cap(rk.shift(part("03-hands", f"hand_{side}_{v}"), off), CAP[v])
        HANDS[side]["trim"][v] = round(cut * rh["scale"], 1)
        arr, box2 = rk.attach(piece, rh["scale"], CAP[v], anchor, bone, RES)
        HANDS[side]["variants"][v] = (arr, box2)

# ---------------------------------------------------------------- review PNGs
def save(name, arr):
    b = rk.crop_box(arr)
    if b:
        Image.fromarray(arr[b[1]:b[3], b[0]:b[2]]).save(P / f"{name}.png")


save("body", BODY); save("gamchha", GAMCHHA); save("head", HEAD); save("moustache", MOUSTACHE)
for side in "RL":
    for k, v in ARM[side].items():
        if k == "mask":
            continue
        if k == "elbows":
            for b, arr in v.items():
                save(f"elbow_{side}_{b}", arr)
            continue
        save({"hand": f"hand_{side}_relaxed", "shoulder": f"shoulder_{side}", "elbow": f"elbow_{side}", "gusset": f"gusset_{side}", "cover": f"cover_{side}"}.get(k, f"arm{k}_{side}"), v)
    for v, (arr, _) in HANDS[side]["variants"].items():
        Image.fromarray(arr).save(P / f"hand_{side}_{v}.png")
for k, v in MOUTHS.items():
    save(f"mouth_{k}", v)
for k, v in LIDS.items():
    save(f"eyes_{k}", v)

# ---------------------------------------------------------------- SVG for `toon import`
def img1(arr):          # sheet-resolution canvas
    return rk.svg_image_sheet(arr)[0]


def img2(arr):          # RES canvas, placed in sheet units
    b = rk.crop_box(arr)
    if b is None:                       # an empty piece (e.g. no sleeve left above the shoulder ball)
        return "<rect width='0' height='0'/>"
    x0, y0, x1, y1 = b
    return rk.svg_image_placed(arr[y0:y1, x0:x1], x0 / RES, y0 / RES, (x1 - x0) / RES, (y1 - y0) / RES)


EMPTY = "<rect width='0' height='0'/>"
OX, OY = 191, 742
jr, jl = JOINTS["R"], JOINTS["L"]
L = []
L.append(f"<circle id='origin' cx='{OX}' cy='{OY}' r='2'/>")
L.append(f"<line id='bone:body' x1='{OX}' y1='{OY}' x2='{OX}' y2='300'/>")
L.append(f"<line id='bone:head@body' x1='{NECK[0]}' y1='{NECK[1]}' x2='{NECK[0]}' y2='60'/>")
# the gamchha hangs from where it goes over his left shoulder: its own bone, so it can swing a little
# after the body (secondary motion, driven from the performance)
L.append(f"<line id='bone:gamchha@body' x1='{GAM_TOP[0]}' y1='{GAM_TOP[1]}' x2='{GAM_BOT[0]}' y2='{GAM_BOT[1]}'/>")
for s, j in (("R", jr), ("L", jl)):
    L.append(f"<line id='bone:armU_{s}@body' x1='{j['sh'][0]}' y1='{j['sh'][1]}' x2='{j['el'][0]}' y2='{j['el'][1]}'/>")  # el from the arm's mask
    L.append(f"<line id='bone:armL_{s}@armU_{s}' x1='{j['el'][0]}' y1='{j['el'][1]}' x2='{j['wr'][0]}' y2='{j['wr'][1]}'/>")
    L.append(f"<line id='bone:hand_{s}@armL_{s}' x1='{j['wr'][0]}' y1='{j['wr'][1]}' x2='{j['tip'][0]}' y2='{j['tip'][1]}'/>")


def arm_layers(s):
    out = [f"<g id='part:shoulder_{s}@body'>{img2(ARM[s]['shoulder'])}</g>",
           f"<g id='part:armL_{s}@armL_{s}'>{img2(ARM[s]['L'])}</g>",
           f"<g id='switch:hand_{s}/relaxed@hand_{s}'>{img2(ARM[s]['hand'])}</g>"]
    for v, (arr, (x, y, w, h)) in HANDS[s]["variants"].items():
        out.append(f"<g id='switch:hand_{s}/{v}@hand_{s}'>{rk.svg_image_placed(arr, x, y, w, h)}</g>")
    out.append(f"<g id='part:armU_{s}@armU_{s}'>{img2(ARM[s]['U'])}</g>")
    # the elbow's outline: off at rest (the sheet's pixels), one drawing per bend bucket
    out.append(f"<g id='switch:elbow_{s}/off@armU_{s}'>{EMPTY}</g>")
    for b, arr in ARM[s]["elbows"].items():
        out.append(f"<g id='switch:elbow_{s}/{b}@armU_{s}'>{img2(arr)}</g>")
    if TALKS[s]:                       # the talking arms (23-hands-talk): "none" or a drawn pose
        out.append(f"<g id='switch:talk_{s}/none@armU_{s}'>{EMPTY}</g>")
        for v, (arr, (x, y, w, h)) in TALKS[s].items():
            out.append(f"<g id='switch:talk_{s}/{v}@armU_{s}'>{rk.svg_image_placed(arr, x, y, w, h)}</g>")
    out.append(f"<g id='part:cover_{s}@body'>{img2(ARM[s]['cover'])}</g>")   # over the arm
    return out


# the talking arms: whole drawn arms (sleeve, arm, hand), their sleeve's cut on the shoulder joint
from types import SimpleNamespace  # noqa: E402
from cutout import talk_arms  # noqa: E402
TALKS, TALK_REP = ({"R": {}, "L": {}}, {})
if (SL / "23-hands-talk").exists():
    TALKS, TALK_REP = talk_arms(SimpleNamespace(S=S, RES=RES), part, "23-hands-talk",
                                {s: {**JOINTS[s], "hem": HEM[s]} for s in "RL"})


# back to front: body, his left arm (viewer's right), the gamchha over that shoulder, his right arm, head
for s in "LR":   # behind the body: shown only when the arm comes up
    L.append(f"<g id='part:gusset_{s}@armU_{s}'>{img2(ARM[s]['gusset'])}</g>")
L.append(f"<g id='part:body@body'>{img2(BODY)}</g>")
L += arm_layers("L")
L.append(f"<g id='part:gamchha@gamchha'>{img1(GAMCHHA)}</g>")
L += arm_layers("R")
L.append(f"<g id='part:gamchhaTip@head'>{img1(TIP)}</g>")
L.append(f"<g id='part:head@head'>{img1(HEAD)}</g>")
L.append(f"<g id='switch:mouth/rest@head'>{EMPTY}</g>")
for k, v in MOUTHS.items():
    L.append(f"<g id='switch:mouth/{k}@head'>{img2(v)}</g>")
L.append(f"<g id='part:moustache@head'>{img1(MOUSTACHE)}</g>")
L.append(f"<g id='switch:eyes/open@head'>{EMPTY}</g>")
for k, v in LIDS.items():
    L.append(f"<g id='switch:eyes/{k}@head'>{img2(v)}</g>")
svg = f"<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 {W} {H}'>\n" + "\n".join(L) + "\n</svg>"
(D / "karim-rig.svg").write_text(svg, encoding="utf-8")

report = {"talk_scale": TALK_REP, "joints": {s: {k: [round(float(c), 1) for c in v] for k, v in JOINTS[s].items()} for s in "RL"},
          "mouth_reg": rm, "eyes_reg": re_, "looks_reg": rl,
          "hands": {s: {k: HANDS[s][k] for k in ("scale", "score", "skin_offset", "trim")} for s in "RL"},
          "svg_kb": round(len(svg) / 1024)}
(D / "build/report.json").write_text(json.dumps(report, indent=1), encoding="utf-8")
print(json.dumps(report))
