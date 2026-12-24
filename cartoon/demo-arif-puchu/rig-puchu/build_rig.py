"""Puchu front cut-out rig (NOT locked, proof only): the locked front sheet cut into pieces with the
shared cut-out tools (tools/layers/cutout.py), Gemini layers only where the sheet has nothing
(mouths, lids, the body under everything).

    python build_rig.py
    npx tsx ../../packages/cli/src/bin.ts import puchu-rig.svg --name puchuRig -o puchu-rig.toon.json
    python make_rigtest.py

Sheet px throughout (367x590). A sitting cat seen from the front: head with two ears, two front
legs (the paws lift by foreshortening: the leg scales along its bone under a chest cover), a
two-segment tail behind the right haunch (a drawn joint between the segments), the rest of the
body (haunches, hind paws, chest) the sheet's own pixels, static.
"""
import json, pathlib, sys
import numpy as np
from PIL import Image
from scipy import ndimage

D = pathlib.Path(__file__).resolve().parent
CART = D.parents[1]
sys.path.insert(0, str(CART / "tools/layers"))
import rigkit as rk  # noqa: E402
from cutout import Cut, Svg, save_parts  # noqa: E402
from register import register  # noqa: E402
from slice import slice_folder  # noqa: E402

RES = 2
SHEET = CART / "assets-library/characters/puchu-front.png"
LAYERS = CART / "assets-library/candidates/puchu-layers"
SL = D / "build/slice"
P = D / "parts"
if not (SL / "manifest.json").exists():
    slice_folder(LAYERS, SL)
part = lambda f, n: rk.load_rgba(SL / f / f"{n}.png")

C = Cut(SHEET, RES)
S, H, W, A = C.S, C.H, C.W, C.a
R2 = (H * RES, W * RES)
dark = C.luma < 0.36


def band(y0, y1):
    m = np.zeros((H, W), bool)
    m[max(0, y0):min(H, y1)] = True
    return m


def soft_poly(pts, blur=0.6):
    """A RES polygon mask with an anti-aliased edge (sheet px in)."""
    m = rk.poly_mask(R2, [(x * RES, y * RES) for x, y in pts]).astype(np.float32)
    return ndimage.gaussian_filter(m, blur * RES)


def unit(a, b):
    v = np.subtract(b, a).astype(float)
    return v / np.linalg.norm(v)


def inpaint(region, source, sigma=6):
    """A sheet-res RGBA canvas: `region` painted with the colours of the `source` pixels round it
    (a normalised blur, the nearest source pixel where none is close); lines are not sources."""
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


# ---------------------------------------------------------------- body (Gemini L1, under everything)
body_full = part("01-front-body", "body")
BODY_L1 = rk.resize(body_full, (W * RES, H * RES))

# ---------------------------------------------------------------- head and ears
# the head's lower edge: under the cheeks' outline at the sides; across the chin, where cream fur
# runs on into the chest with no line, just under the chin's crease
HEADZ = [(-20, -20), (312, -20), (312, 246), (284, 262), (276, 266), (244, 294), (200, 307), (150, 309), (100, 307),
         (58, 294), (24, 266), (16, 262), (-20, 246)]
headz = rk.poly_mask(S.shape, HEADZ)
head_a = A & headz
# the body runs on 6 px under the head (hidden at rest), so the head's soft lower edge blends into it
head_inner = ndimage.binary_erosion(headz, iterations=6, border_value=1)
soft_head = soft_poly(HEADZ)
# ears: cut along their base, each from where its inner edge meets the head's top to where its
# pink ends on the head's side; below y 142 the head's side is the head's
EAR = {"L": {"a": (101, 67), "b": (28, 138), "tip": (15, 5)},
       "R": {"a": (199, 67), "b": (272, 138), "tip": (285, 5)}}
EAR_UNDER = 5                          # how far an ear runs on under the head (hidden at rest)
below142 = np.clip((142 - C.Y2) * RES + 0.5, 0, 1)
ear_soft = {}
for s, e in EAR.items():
    d = unit(e["a"], e["b"])
    n = np.array([-d[1], d[0]])
    if np.dot(np.subtract(e["tip"], e["a"]), n) < 0:
        n = -n
    e["n"] = n
    e["pivot"] = tuple(np.add(e["a"], e["b"]) / 2 - n * 4)
    ear_soft[s] = (C.beyond(e["a"], n, 0) * below142, C.beyond(e["a"], n, -EAR_UNDER) * below142)
ha = C.up(head_a, push=2)
# behind each ear's base, on the head: the head's own fur, painted where the ear's lower part is
# (hidden at rest), so a twitched ear does not open a gap at its root
EAR_FILL = np.zeros((H, W, 4), np.uint8)
for s_, e in EAR.items():
    q = np.stack(np.mgrid[0:H, 0:W][::-1], axis=-1).astype(float) - np.asarray(e["a"], float)
    dist = q @ e["n"]
    base = ndimage.binary_erosion(head_a, iterations=2) & (dist > -3) & (dist < 24) & (np.arange(H)[:, None] < 142)
    f = inpaint(base, head_a & (dist < -2) & band(50, 150), sigma=6)
    EAR_FILL = np.maximum(EAR_FILL, f)
EARS = {s: C.rgba(ha * ear_soft[s][1] * soft_head) for s in EAR}
HEAD = C.rgba(ha * soft_head * (1 - ear_soft["L"][0]) * (1 - ear_soft["R"][0]))

# ---------------------------------------------------------------- front legs
# each leg from its outer outline (followed row by row up from the paw: the dark run nearest the
# last row's, so the hind paw's outline beside it is not taken) to its inner outline next to the
# cream strip between the legs; each paw (below y 538) the sheet's paw, cut at its own outline
LEG_TOP, LEG_CUT = 418, 452            # the leg piece starts under the chest cover, which ends at LEG_CUT
PAW_Y = 538
legm = {"L": np.zeros((H, W), bool), "R": np.zeros((H, W), bool)}
edge = {"L": 84, "R": 214}             # the outer line's x at PAW_Y (measured on the sheet)
for y in range(PAW_Y - 1, LEG_TOP - 8, -1):
    for s, inner in (("L", (edge["L"], 142)), ("R", (159, edge["R"] + 1))):
        x0 = edge[s]
        win = np.arange(x0 - 5, x0 + 4)
        hits = win[dark[y, win]]
        if len(hits):
            # the line's outer edge: its outermost dark pixel next to the last row's
            edge[s] = int(hits.min()) if s == "L" else int(hits.max())
        if s == "L":
            legm["L"][y, edge["L"] - 1:142] = True
        else:
            legm["R"][y, 159:edge["R"] + 2] = True
for s, seed, box in (("L", (112, 566), (70, 153)), ("R", (191, 566), (154, 236))):
    m = A & ~dark & band(PAW_Y, H)
    m[:, :box[0]] = False
    m[:, box[1]:] = False
    paw = rk.largest(m, seed)
    paw = ndimage.binary_dilation(paw, iterations=3) & A & band(PAW_Y, H)   # with its outline
    paw &= np.arange(W)[None, :] >= box[0]
    paw &= np.arange(W)[None, :] < box[1]
    legm[s] |= paw
for s in "LR":
    legm[s] &= A & band(LEG_TOP, H)
leg_any = legm["L"] | legm["R"]
# behind a lifted paw: the belly and the haunch's inside, painted from the fur round the leg
# (down to where the paws stand; below that is the floor)
behind = ndimage.binary_dilation(leg_any, iterations=1) & band(LEG_TOP, PAW_Y + 4) & A
BEHIND = inpaint(behind, A & ~leg_any & band(LEG_TOP - 60, 528), sigma=7)
leg_soft = {s: C.up(legm[s], push=2) for s in "LR"}
LEGS = {s: C.rgba(leg_soft[s]) for s in "LR"}
# the chest cover: the sheet over each leg's top, fading out over 3 px at LEG_CUT
cover_cols = {s: ndimage.binary_dilation(legm[s], iterations=3) & band(LEG_TOP - 6, LEG_CUT + 4) for s in "LR"}
fade_cut = np.clip((LEG_CUT - C.Y2) / 3.0, 0, 1)
COVERS = {s: C.rgba(C.up(cover_cols[s] & A, push=0) * fade_cut) for s in "LR"}
LEG_PIVOT = {"L": (104, LEG_CUT), "R": (199, LEG_CUT)}
PAW_TIP = {"L": (114, 588), "R": (190, 588)}

# ---------------------------------------------------------------- tail (behind the right haunch)
# right of the haunch's outline (found row by row below y 436), the sheet's tail; above, all the
# sheet right of x 279
TAIL_BOX = [(279, 280), (W + 5, 280), (W + 5, 540), (300, 540), (262, 540), (262, 436), (279, 436)]
tail = A & rk.poly_mask(S.shape, TAIL_BOX)
haunch = np.zeros((H, W), bool)
for y in range(436, 541):
    xs = np.nonzero(dark[y, 255:300])[0]
    if len(xs) == 0:
        continue
    run_end = 255 + xs[0]
    while run_end + 1 < W and dark[y, run_end + 1]:
        run_end += 1
    haunch[y, :run_end + 1] = True                   # the haunch, its outline included
tail &= ~haunch
tail &= ~band(541, H)                                # the baked cast shadow below stays on the body
tail = rk.largest(ndimage.binary_opening(tail, iterations=1))
tail = ndimage.binary_fill_holes(tail)
# the tail's root runs on under the haunch (hidden at rest), so a swung tail stays attached
tail_root = ndimage.binary_dilation(tail, iterations=10) & haunch & A & band(470, 541) & ~leg_any
TAIL_BASE, TAIL_J, TAIL_TIP = (276, 508), (314, 426), (328, 316)
TAIL_ER = 23                                         # the tail's half width at the joint
tail_all = tail | tail_root
d1, d2 = unit(TAIL_BASE, TAIL_J), unit(TAIL_J, TAIL_TIP)
ta = C.up(tail, push=2) + C.up(tail_root, push=0) * (1 - C.up(tail, push=2))
ta_in = C.up(ndimage.binary_erosion(tail, iterations=3), push=0)
far = C.beyond(TAIL_J, d2)
TAIL2 = C.rgba(ta * np.maximum(far, C.inside(TAIL_J, TAIL_ER - 1)))
TAIL1 = C.rgba(np.clip(ta * (1 - far) + ta_in * C.inside(TAIL_J, TAIL_ER) * far, 0, 1))
TAIL_JOINT = C.joint_patches(TAIL1, TAIL2, TAIL_J, TAIL_ER, d1, signs=(1, -1), max_deg=40, ink=3.0,
                             colour_ok=lambda rgb: rk.skin_like(rgb) | (rgb[..., :3].min(axis=-1) > 200))

# ---------------------------------------------------------------- static body (the sheet, holes cut)
holes = head_inner | leg_any | tail | (ndimage.binary_dilation(leg_any | tail, iterations=4) & ~A)   # with their soft outer edge
STATIC = S.copy()
STATIC[..., 3] = (S[..., 3] * ~holes).astype(np.uint8)
# under the chin: a tilted head shows what is under its lower edge; the chest's own fur, painted
# under the whole lower head (hidden at rest)
under = ndimage.binary_erosion(head_a, iterations=4) & rk.poly_mask(S.shape, [(40, 236), (260, 236), (270, 312), (30, 312)])
NECK = inpaint(under, A & ~headz & band(300, 360), sigma=8)
# the Gemini body: only inside the sheet's silhouette (its outline differs a little) and not where
# the legs are (it has its own, repainted)
l1 = ndimage.binary_erosion(A, iterations=3) & ~(ndimage.binary_dilation(leg_any, iterations=4) & band(LEG_TOP - 10, H))
BODY_L1 = rk.with_alpha(BODY_L1, C.up(l1, push=0))

# ---------------------------------------------------------------- face (Gemini mouths and lids)
# mouths: registered on the sheet's muzzle, nose and whiskers, clipped to the mouth's ellipse
MOUTH_ELL = dict(cx=150, cy=258, rx=47, ry=29)
head2_in = C.up_hard(ndimage.binary_erosion(head_a & ~band(296, H), iterations=3))
clip_m = rk.ellipse_mask(R2, MOUTH_ELL["cx"] * RES, MOUTH_ELL["cy"] * RES, MOUTH_ELL["rx"] * RES,
                         MOUTH_ELL["ry"] * RES, feather=3 * RES) * head2_in
mc = part("02-head", "mouth_closed")
rm = register(S, mc, (0, 160, W - 40, 320), (0.5, 0.64))
MOUTHS, MREG = {}, {}
for name in ["closed", "slight", "meow", "wide", "smile3", "tongue"]:
    pc = part("02-head", f"mouth_{name}")
    s = rm["scale"]
    # same scale as the closed mouth; each lined up on its own nose (the top 35 % of the piece)
    wgt = np.zeros(pc.shape[:2], np.float32)
    wgt[: int(pc.shape[0] * 0.35)] = 1
    r = register(S, pc, (rm["x"] - 14, rm["y"] - 14, rm["x"] + 14 + round(pc.shape[1] * s) + 2,
                         rm["y"] + 14 + round(pc.shape[0] * s) + 2), (s * 0.999, s * 1.001), steps=2, weight=wgt)
    MREG[name] = {k: round(float(v), 3) for k, v in r.items()}
    MOUTHS[name] = C.face_patch(C.place(pc, s, r["x"], r["y"]), clip_m)
# lids: the open eyes registered on the sheet; half/closed at that scale, lined up on the fur round
# the eyes (outer 25 % each side), clipped to each eye
EYES = [(90, 172), (211, 172)]
eo = part("02-head", "eyes_open")
re_ = register(S, eo, (20, 110, W - 70, 240), (0.38, 0.65))
lids = np.clip(sum(rk.ellipse_mask(R2, ex * RES, ey * RES, 38 * RES, 35 * RES, feather=2 * RES) for ex, ey in EYES), 0, 1) * head2_in
LIDS = {}
for name in ["half", "closed"]:
    pc = part("02-head", f"eyes_{name}")
    s = re_["scale"]
    LIDS[name] = C.face_patch(C.place(pc, s, re_["x"] + (eo.shape[1] - pc.shape[1]) * s / 2,
                                      re_["y"] + (eo.shape[0] - pc.shape[0]) * s / 2), lids)

# ---------------------------------------------------------------- review PNGs
save_parts(P, {"body_l1": BODY_L1, "static": STATIC, "neck_fill": NECK, "ear_fill": EAR_FILL, "behind_legs": BEHIND, "head": HEAD,
               **{f"ear_{s}": v for s, v in EARS.items()}, **{f"leg_{s}": v for s, v in LEGS.items()},
               **{f"cover_{s}": v for s, v in COVERS.items()}, "tail1": TAIL1, "tail2": TAIL2,
               **{f"tailj_{k}": v for k, v in TAIL_JOINT.items() if k in ("p020", "m020", "p040", "m040")},
               **{f"mouth_{k}": v for k, v in MOUTHS.items()}, **{f"eyes_{k}": v for k, v in LIDS.items()}})

# ---------------------------------------------------------------- SVG for `toon import`
OX, OY = 183, 590
NECK_P = (150, 285)
g = Svg(C, (OX, OY))
g.bone("body", (OX, OY), (OX, 300))
g.bone("head", NECK_P, (150, 40), "body")
for s, e in EAR.items():
    g.bone(f"ear_{s}", e["pivot"], e["tip"], "head")
for s in "LR":
    g.bone(f"leg_{s}", LEG_PIVOT[s], PAW_TIP[s], "body")
g.bone("tail1", TAIL_BASE, TAIL_J, "body")
g.bone("tail2", TAIL_J, TAIL_TIP, "tail1")

# back to front: the tail, the body, the fills, the legs and their covers, ears, head, face
g.part("tail2", "tail2", TAIL2)
g.part("tail1", "tail1", TAIL1)
g.switch("tailj", "off", "tail1")
for k, v in TAIL_JOINT.items():
    g.switch("tailj", k, "tail1", v)
g.part("bodyL1", "body", BODY_L1)
g.part("neckFill", "body", NECK)
g.part("static", "body", STATIC)
g.part("behindLegs", "body", BEHIND)
for s in "LR":
    g.part(f"leg_{s}", f"leg_{s}", LEGS[s])
    g.part(f"cover_{s}", "body", COVERS[s])
g.part("earFill", "head", EAR_FILL)
for s in "LR":
    g.part(f"ear_{s}", f"ear_{s}", EARS[s])
g.part("head", "head", HEAD)
g.switch("mouth", "rest", "head")
for k, v in MOUTHS.items():
    g.switch("mouth", k, "head", v)
g.switch("eyes", "open", "head")
for k, v in LIDS.items():
    g.switch("eyes", k, "head", v)
n = g.write(D / "puchu-rig.svg")

report = {"mouth_reg": MREG, "eyes_reg": {k: round(float(v), 3) for k, v in re_.items()},
          "tail_joint_variants": len(TAIL_JOINT), "svg_kb": round(n / 1024)}
(D / "build").mkdir(exist_ok=True)
(D / "build/report.json").write_text(json.dumps(report, indent=1), encoding="utf-8")
print(json.dumps(report))
