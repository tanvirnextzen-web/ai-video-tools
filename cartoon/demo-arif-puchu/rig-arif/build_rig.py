"""Arif front cut-out rig (NOT locked, proof only): the locked front sheet cut into pieces with the
shared cut-out tools (tools/layers/cutout.py: the Karim rig's arm, elbow and face methods), Gemini
layers only where the sheet has nothing (mouths, lids, brows, hands, the sleeveless body under
the arms).

    python build_rig.py
    npx tsx ../../packages/cli/src/bin.ts import arif-rig.svg --name arifRig -o arif-rig.toon.json
    python make_rigtest.py

Sheet px throughout (297x697). His right arm is "R" (viewer's left), as for Karim.
"""
import json, pathlib, sys
import numpy as np
from scipy import ndimage

D = pathlib.Path(__file__).resolve().parent
CART = D.parents[1]
sys.path.insert(0, str(CART / "tools/layers"))
import rigkit as rk  # noqa: E402
from cutout import Cut, Svg, build_arm, build_hands, save_parts  # noqa: E402
from register import register  # noqa: E402
from slice import slice_folder  # noqa: E402

RES = 2
SHEET = CART / "assets-library/characters/arif-front.png"
LAYERS = CART / "assets-library/candidates/arif-layers"
SL = D / "build/slice"
P = D / "parts"
if not (SL / "manifest.json").exists():
    slice_folder(LAYERS, SL)
part = lambda f, n: rk.load_rgba(SL / f / f"{n}.png")

C = Cut(SHEET, RES)
S, H, W, A = C.S, C.H, C.W, C.a
R2 = (H * RES, W * RES)

# ---------------------------------------------------------------- body (Gemini L1: sleeveless, neck stub)
BODY = rk.resize(part("01-body", "body"), (W * RES, H * RES))

# ---------------------------------------------------------------- head (sheet pixels)
# everything above the jaw line (hair, ears, face), the jaw's ink included (measured on the sheet:
# the ink's lower edge per column, + 1.5 px); the neck below stays on the body
JAW = [(240, 236), (232, 250), (220, 260), (210, 268), (200, 274), (190, 278), (180, 282), (170, 286),
       (160, 288), (150, 289), (140, 288), (130, 286), (120, 282), (110, 278), (100, 273), (90, 268),
       (80, 260), (68, 250), (60, 236)]
HEADZ = [(-5, -5), (W + 5, -5), (W + 5, 236), *JAW, (-5, 236)]
headz = rk.poly_mask(S.shape, HEADZ)
head_a = A & headz
head_inner = ndimage.binary_erosion(headz, iterations=4, border_value=1)   # the neck runs on 4 px under the jaw
HEAD = C.rgba(C.up(head_a, push=2) * ndimage.gaussian_filter(
    rk.poly_mask(R2, [(x * RES, y * RES) for x, y in HEADZ]).astype(np.float32), 0.6 * RES))
NECK = (150, 286)

# ---------------------------------------------------------------- arms (sheet pixels)
# the cut runs along the torso-side edge of the sleeve's inner seam line, then down the gap between
# the bare arm and the shirt (measured row by row on the sheet; the left is not an exact mirror)
SEAM_R = [(80, 296), (80, 372), (78, 374), (78, 386), (76, 392), (76, 404), (74, 410), (68, 416), (66, 428),
          (64, 440), (61, 452), (58, 464), (55, 476), (53, 488), (57, 494), (58, 506), (57, 518), (55, 530),
          (50, 548), (50, H)]
SEAM_L = [(219, 296), (219, 372), (222, 374), (222, 386), (223, 392), (224, 404), (225, 410), (230, 416),
          (233, 428), (235, 440), (238, 452), (241, 464), (244, 476), (246, 488), (243, 494), (241, 506),
          (242, 518), (243, 530), (250, 548), (250, H)]
REGION = {"R": [(-5, 296), *SEAM_R, (-5, H)], "L": [(W + 5, 296), *SEAM_L, (W + 5, H)]}
JOINTS = {"R": {"sh": (66, 340), "wr": (30, 490), "tip": (27, 550), "hem": (74, 410)},
          "L": {"sh": (233, 340), "wr": (270, 490), "tip": (272, 550), "hem": (225, 410)}}
ELBOW_Y, WRIST_Y, FORE_END = 450, 490, 484
ARM, HANDS = {}, {}
for s in "RL":
    am = rk.largest(A & rk.poly_mask(S.shape, REGION[s]) & ~headz)
    j = JOINTS[s]
    torso_side = A & ~am & ~headz
    ARM[s] = build_arm(C, am, j["sh"], ELBOW_Y, j["wr"], j["hem"], s, BODY, torso_side=torso_side,
                       fore_end=FORE_END, wrist_y=WRIST_Y)
    j["el"] = ARM[s]["el"]
arms_any = ARM["R"]["mask"] | ARM["L"]["mask"]

# ---------------------------------------------------------------- hands (Gemini)
CAPS = {"R": {"grip": "right", "thumbsup": "right"}, "L": {"grip": "right", "thumbsup": "left"}}
for s, box in (("R", (0, 465, 80, 575)), ("L", (217, 465, W, 575))):
    pieces = {v: part("02-hands", f"hand_{s}_{v}") for v in ["relaxed", "open", "point", "fist", "grip", "thumbsup"]}
    HANDS[s] = build_hands(C, pieces, box, JOINTS[s]["wr"], JOINTS[s]["tip"], ARM[s]["hand"], cap=CAPS[s])

# ---------------------------------------------------------------- static body (the sheet, holes cut)
holes = head_inner | arms_any | (ndimage.binary_dilation(arms_any, iterations=4) & ~A)
STATIC = S.copy()
STATIC[..., 3] = (S[..., 3] * ~holes).astype(np.uint8)

# ---------------------------------------------------------------- face (Gemini mouths, lids, brows)
head2_in = C.up_hard(ndimage.binary_erosion(head_a, iterations=3))
# mouths: scale and position from the smile registered on the sheet's open smile; every mouth lined
# up on the smile's upper lip line (its first dark row), centred on the same x
MOUTH_ELL = dict(cx=150, cy=244, rx=62, ry=27)
clip_m = rk.ellipse_mask(R2, MOUTH_ELL["cx"] * RES, MOUTH_ELL["cy"] * RES, MOUTH_ELL["rx"] * RES,
                         MOUTH_ELL["ry"] * RES, feather=3 * RES) * head2_in
ms = part("03-face", "mouth_smile")
rm = register(S, ms, (70, 195, 230, 285), (0.15, 0.5))
lip_y = rm["y"] + rk.first_dark_row(ms) * rm["scale"]
mid_x = rm["x"] + ms.shape[1] * rm["scale"] / 2
MOUTHS = {}
for name in ["closed", "slight", "open", "wide", "o", "smile"]:
    pc = part("03-face", f"mouth_{name}")
    sc = rm["scale"]
    MOUTHS[name] = C.face_patch(C.place(pc, sc, mid_x - pc.shape[1] * sc / 2, lip_y - rk.first_dark_row(pc) * sc), clip_m)
# eyes: the open eyes registered on the sheet; half/closed at that scale, centred on them
EYES = [(103, 185), (197, 185)]
eo = part("03-face", "eyes_open")
re_ = register(S, eo, (55, 145, 245, 225), (0.15, 0.5))
lids = np.clip(sum(rk.ellipse_mask(R2, ex * RES, ey * RES, 27 * RES, 20 * RES, feather=2 * RES) for ex, ey in EYES), 0, 1) * head2_in
LIDS = {}
for name in ["half", "closed"]:
    pc = part("03-face", f"eyes_{name}")
    sc = re_["scale"]
    LIDS[name] = C.face_patch(C.place(pc, sc, re_["x"] + (eo.shape[1] - pc.shape[1]) * sc / 2,
                                      re_["y"] + (eo.shape[0] - pc.shape[0]) * sc / 2), lids)
# brows: neutral registered on the sheet's brows; raised / angry / sad at that scale, centred on it,
# clipped to the brows' band (it covers the sheet's own brows; rest = the sheet's)
bn = part("03-face", "brows_neutral")
rb = register(S, bn, (55, 110, 245, 175), (0.15, 0.5))
BROW_ELL = [(100, 140), (200, 140)]
clip_b = np.clip(sum(rk.ellipse_mask(R2, bx * RES, by * RES, 34 * RES, 19 * RES, feather=2 * RES) for bx, by in BROW_ELL), 0, 1) * head2_in
BROWS = {}
for name in ["raised", "angry", "sad"]:
    pc = part("03-face", f"brows_{name}")
    sc = rb["scale"]
    BROWS[name] = C.face_patch(C.place(pc, sc, rb["x"] + (bn.shape[1] - pc.shape[1]) * sc / 2,
                                       rb["y"] + (bn.shape[0] - pc.shape[0]) * sc / 2), clip_b)

# ---------------------------------------------------------------- review PNGs
pieces = {"body": BODY, "static": STATIC, "head": HEAD}
for s in "RL":
    for k in ("gusset", "shoulder", "cover", "U", "L", "hand"):
        pieces[f"arm_{s}_{k}"] = ARM[s][k]
    for k in ("d040", "d088", "d128"):
        pieces[f"elbow_{s}_{k}"] = ARM[s]["elbows"][k]
pieces.update({f"mouth_{k}": v for k, v in MOUTHS.items()})
pieces.update({f"eyes_{k}": v for k, v in LIDS.items()})
pieces.update({f"brows_{k}": v for k, v in BROWS.items()})
save_parts(P, pieces)

# ---------------------------------------------------------------- SVG for `toon import`
OX, OY = 150, 694
g = Svg(C, (OX, OY))
g.bone("body", (OX, OY), (OX, 300))
g.bone("head", NECK, (NECK[0], 30), "body")
for s in "RL":
    j = JOINTS[s]
    g.arm_bones(s, j["sh"], j["el"], j["wr"], j["tip"])
# back to front: gussets (behind the body), the painted body, the sheet's body, his left arm, his
# right arm, head, face
for s in "LR":
    g.gusset(s, ARM[s])
g.part("bodyL1", "body", BODY)
g.part("static", "body", STATIC)
for s in "LR":
    g.arm(s, ARM[s], HANDS[s])
g.part("head", "head", HEAD)
g.switch("mouth", "rest", "head")
for k, v in MOUTHS.items():
    g.switch("mouth", k, "head", v)
g.switch("eyes", "open", "head")
for k, v in LIDS.items():
    g.switch("eyes", k, "head", v)
g.switch("brows", "rest", "head")
for k, v in BROWS.items():
    g.switch("brows", k, "head", v)
n = g.write(D / "arif-rig.svg")

report = {"joints": {s: {k: [round(float(c), 1) for c in v] for k, v in JOINTS[s].items()} for s in "RL"},
          "elbow_er": {s: round(float(ARM[s]["er"]), 1) for s in "RL"},
          "mouth_reg": rm, "eyes_reg": re_, "brows_reg": rb,
          "hands": {s: {k: HANDS[s][k] for k in ("scale", "score", "skin_offset", "trim")} for s in "RL"},
          "svg_kb": round(n / 1024)}
(D / "build").mkdir(exist_ok=True)
(D / "build/report.json").write_text(json.dumps(report, indent=1, default=float), encoding="utf-8")
print(json.dumps(report, default=float))
