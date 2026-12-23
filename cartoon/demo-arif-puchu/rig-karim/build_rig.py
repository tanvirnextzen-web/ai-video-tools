"""Karim Chacha front cut-out rig v2: LOCKED sheet pixels + Gemini layer candidates (NOT locked).

From the locked sheet (assets-library/characters/karim-chacha-front.png, 382x745), untouched:
  head (hair, ears, face, the sheet's own eyes and closed smile), moustache, gamchha,
  both arms (sleeve + upper arm, forearm, the relaxed hand).
From Gemini candidates (assets-library/candidates/karim-layers/, sliced by tools/layers/slice.py):
  body      01-body-v2: torso with shoulders, the neck, the lungi and feet painted where the
            arms, head and gamchha were (lines up with the sheet at shift 0, see REVIEW-ALL.md)
  mouths    04-face: slight/open/wide/o/smile, placed under the sheet's moustache
  eyelids   04-face: half and closed, cropped to the lids (the sheet's brows stay)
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
g = ndimage.binary_dilation(g, iterations=1) & sheet_a          # its outline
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
HEAD = rk.with_alpha(S, hm)
# the gamchha's tip tucked under the jaw showed as a loose white sliver when the head tilted:
# it rides with the head instead (drawn just under it), so it stays tucked under the jaw
tip = g & ndimage.binary_dilation(hm, iterations=4) & (np.arange(H)[:, None] < 206)
GAMCHHA = rk.with_alpha(S, g & ~tip)
TIP = rk.with_alpha(S, tip)
NECK = (191, 214)

# moustache: the dark hair under the nose, so mouths can sit under it
mbox = rk.poly_mask(S.shape, [(138, 150), (246, 150), (246, 186), (138, 186)])
grey = (0.299 * S[..., 0] + 0.587 * S[..., 1] + 0.114 * S[..., 2]) / 255
mm = (grey < 0.36) & mbox & hm
mm = rk.largest(ndimage.binary_closing(mm, iterations=2))
mm = ndimage.binary_fill_holes(mm)
mm = ndimage.binary_dilation(mm, iterations=1) & hm
MOUSTACHE = rk.with_alpha(S, mm)

# ---------------------------------------------------------------- arms (sheet pixels)
SEAM_R = [(104, 212), (80, 255), (86, 300), (87, 368), (76, 374), (72, 440), (69, 486), (57, 491), (57, 506), (66, 512), (66, H)]
REGION_R = [(0, 205), (112, 205), *SEAM_R, (0, H)]
REGION_L = [(W - 1 - x, y) for x, y in REGION_R]
JOINTS = {  # shoulder, elbow, wrist, fingertip (sheet px)
    "R": {"sh": (84, 262), "el": (37, 440), "wr": (31, 490), "tip": (30, 556)},
    "L": {"sh": (297, 262), "el": (344, 440), "wr": (350, 490), "tip": (351, 556)},
}
ELBOW_Y, WRIST_Y = 440, 490


def band(y0, y1):
    m = np.zeros((H, W), bool)
    m[max(0, y0):min(H, y1)] = True
    return m


ARM = {}
for side, region in (("R", REGION_R), ("L", REGION_L)):
    am = sheet_a & rk.poly_mask(S.shape, region) & ~g & ~hm
    am = rk.largest(am)
    j = JOINTS[side]
    ex, ey = j["el"]
    # the arm's half width at the elbow: the elbow disc fills the whole joint
    row = np.nonzero(am[ey])[0]
    er = (row[-1] - row[0]) / 2 + 1
    disc = rk.ellipse_mask(S.shape, ex, ey, er, er) > 0.5
    # both pieces end round around the elbow (the cut corners stuck out when it bent)
    upper = am & (band(0, ey) | disc)
    lower = am & band(ey - 6, WRIST_Y - 2) & (band(ey, H) | disc)
    hand = am & band(WRIST_Y - 10, H)   # the sheet's own hand; its top hides under a Gemini hand's wrist
    cap = np.zeros((H, W, 4), np.uint8)
    from PIL import ImageDraw
    ci = Image.fromarray(cap)
    skin = tuple(int(v) for v in S[ey - 20, ex][:3]) + (255,)
    ImageDraw.Draw(ci).ellipse([ex - er, ey - er, ex + er, ey + er], fill=skin, outline=rk.INK, width=3)
    cap = np.asarray(ci)
    low = rk.with_alpha(S, lower)
    low_im = Image.fromarray(cap)
    low_im.alpha_composite(Image.fromarray(low))
    ARM[side] = {"U": rk.with_alpha(S, upper), "L": np.asarray(low_im), "hand": rk.with_alpha(S, hand), "mask": am}

# body holes: where the painted body is empty but the sheet has a pixel that no moving part takes
# (beside the neck under the gamchha's corner), the sheet fills in, so the rest pose has no gap
static = sheet_a & ~hm & ~g & ~ARM["R"]["mask"] & ~ARM["L"]["mask"]
hole = static & ~body_a & band(150, 260)    # only round the neck (lower down it picked up arm outline specks)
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
    for v in ["open", "point", "fist", "grip", "glass"]:
        arr, box2 = rk.attach(rk.shift(part("03-hands", f"hand_{side}_{v}"), off), rh["scale"], CAP[v], anchor, bone, RES)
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
        save(f"arm{k}_{side}" if k != "hand" else f"hand_{side}_relaxed", v)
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
    x0, y0, x1, y1 = b
    return rk.svg_image_placed(arr[y0:y1, x0:x1], x0 / RES, y0 / RES, (x1 - x0) / RES, (y1 - y0) / RES)


EMPTY = "<rect width='0' height='0'/>"
OX, OY = 191, 742
jr, jl = JOINTS["R"], JOINTS["L"]
L = []
L.append(f"<circle id='origin' cx='{OX}' cy='{OY}' r='2'/>")
L.append(f"<line id='bone:body' x1='{OX}' y1='{OY}' x2='{OX}' y2='300'/>")
L.append(f"<line id='bone:head@body' x1='{NECK[0]}' y1='{NECK[1]}' x2='{NECK[0]}' y2='60'/>")
for s, j in (("R", jr), ("L", jl)):
    L.append(f"<line id='bone:armU_{s}@body' x1='{j['sh'][0]}' y1='{j['sh'][1]}' x2='{j['el'][0]}' y2='{j['el'][1]}'/>")
    L.append(f"<line id='bone:armL_{s}@armU_{s}' x1='{j['el'][0]}' y1='{j['el'][1]}' x2='{j['wr'][0]}' y2='{j['wr'][1]}'/>")
    L.append(f"<line id='bone:hand_{s}@armL_{s}' x1='{j['wr'][0]}' y1='{j['wr'][1]}' x2='{j['tip'][0]}' y2='{j['tip'][1]}'/>")


def arm_layers(s):
    out = [f"<g id='part:armL_{s}@armL_{s}'>{img1(ARM[s]['L'])}</g>",
           f"<g id='switch:hand_{s}/relaxed@hand_{s}'>{img1(ARM[s]['hand'])}</g>"]
    for v, (arr, (x, y, w, h)) in HANDS[s]["variants"].items():
        out.append(f"<g id='switch:hand_{s}/{v}@hand_{s}'>{rk.svg_image_placed(arr, x, y, w, h)}</g>")
    out.append(f"<g id='part:armU_{s}@armU_{s}'>{img1(ARM[s]['U'])}</g>")
    return out


# back to front: body, his left arm (viewer's right), the gamchha over that shoulder, his right arm, head
L.append(f"<g id='part:body@body'>{img2(BODY)}</g>")
L += arm_layers("L")
L.append(f"<g id='part:gamchha@body'>{img1(GAMCHHA)}</g>")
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

report = {"mouth_reg": rm, "eyes_reg": re_,
          "hands": {s: {k: HANDS[s][k] for k in ("scale", "score", "skin_offset")} for s in "RL"},
          "svg_kb": round(len(svg) / 1024)}
(D / "build/report.json").write_text(json.dumps(report, indent=1), encoding="utf-8")
print(json.dumps(report))
