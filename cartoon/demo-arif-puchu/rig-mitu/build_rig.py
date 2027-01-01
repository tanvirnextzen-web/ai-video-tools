"""Mitu front cut-out rig (NOT locked, proof only): the locked front sheet cut into pieces by the
shared human builder (tools/layers/human_rig.py: the Karim method), Gemini layers only where the
sheet has nothing (mouths, lids, brows, hands, the body under the arms and braids).

    python build_rig.py
    npx tsx ../../packages/cli/src/bin.ts import mitu-rig.svg --name mituRig -o mitu-rig.toon.json
    python make_rigtest.py

Sheet px throughout (329x705). Her right arm is "R" (viewer's left). Each arm (puff sleeve + bare
arm) is where the sheet differs from the Gemini body, the braids kept out of it; the sleeve under a
braid is painted with the sleeve's own colours (human_rig's overlay). The braids are the sheet's own
pixels (hair + bow), each on a bone hung from the head, swung by a spring (make_rigtest.py).
"""
import pathlib, sys

import numpy as np
from scipy import ndimage

D = pathlib.Path(__file__).resolve().parent
CART = D.parents[1]
sys.path.insert(0, str(CART / "tools/layers"))
import rigkit as rk  # noqa: E402
from human_rig import build  # noqa: E402

# the head (hair, ears, face): above the jaw's ink (its lower edge per column, measured, + 2 px) and
# the hair's lower edge at the sides, where the braids start
HEADZ = [(-5, -5), (334, -5), (334, 240), (240, 240), (232, 252), (222, 262), (210, 263), (200, 266), (190, 270),
         (180, 273), (170, 275), (160, 275), (150, 273), (140, 270), (130, 266), (120, 263), (108, 264), (98, 252),
         (90, 240), (-5, 240)]

# the braids' roots (under the ears) and tips
BRAID = {"R": ((86, 238), (88, 396)), "L": ((244, 238), (242, 396))}


def braids(C):
    """Both braids (hair + bow + their outline): the dark hair and the pink bows, thin lines opened
    away, closed and filled, then the outline round them."""
    r, g, b = [C.S[..., i].astype(int) for i in range(3)]
    lum = (r * 3 + g * 6 + b) / 10
    hair = C.a & (lum < 75)
    pink = C.a & (r > 180) & (g < 150) & (b > 90) & (r - g > 60)
    zone = np.zeros(C.a.shape, bool)
    zone[225:410, 50:290] = True
    m = (ndimage.binary_opening(hair, iterations=3) | ndimage.binary_opening(pink, iterations=1)) & zone
    m = ndimage.binary_fill_holes(ndimage.binary_closing(m, iterations=4) & C.a)
    m |= ndimage.binary_dilation(m, iterations=3) & (lum < 110) & zone
    lab, n = ndimage.label(m)
    sz = ndimage.sum(m, lab, range(1, n + 1))
    return np.isin(lab, 1 + np.argsort(sz)[-2:])


def overlay(C):
    """What lies over the arms and the body: the braids and 2 px round them (their outline's soft
    outer edge and the bows' fringe stay off the sleeves)."""
    return ndimage.binary_dilation(braids(C), iterations=2) & C.a


def extra(ctx):
    """The braids on their bones, over the head's lower edge (4 px into the head zone: the seam is
    under braid pixels the same as the head's)."""
    C, RES = ctx["C"], ctx["RES"]
    over = ctx["over"]       # with the 2 px round them: the rest is the sheet's exactly
    ctx["X"] = np.arange(ctx["W"])[None, :]
    inner = ndimage.binary_erosion(ctx["headz"], iterations=4, border_value=1)
    for s, (root, tip) in BRAID.items():
        side = (ctx["X"] < ctx["W"] / 2) if s == "R" else (ctx["X"] >= ctx["W"] / 2)
        m = over & side & ~inner
        piece = C.rgba(C.up(m, push=2))
        ctx["pieces"][f"braid_{s}"] = piece
        ctx["bones"].append((f"braid_{s}", root, tip, "head"))
        ctx["head_front"].append(lambda g, s=s, piece=piece: g.part(f"braid_{s}", f"braid_{s}", piece))


# her right sleeve where a braid hides it (its inner seam, shoulder to hem, is all under the braid):
# the arm runs on under the braid inside this; the left one mirrored
SLEEVE_R = [(46, 302), (66, 290), (96, 286), (112, 296), (104, 340), (94, 392), (44, 392), (36, 350)]
SLEEVE_L = [(329 - x, y) for x, y in SLEEVE_R]

CFG = {
    "name": "mitu",
    "sheet": CART / "assets-library/characters/mitu-front.png",
    "layers": CART / "assets-library/candidates/mitu-layers",
    "body": "01-body",
    "origin": (165, 702),
    "headz": HEADZ,
    "neck": (165, 270),
    "overlay": overlay,
    "static_min": 40,
    "arms": {"R": {"diff": True, "box": (0, 285, 125, 545), "sh": (76, 322), "wr": (31, 488), "tip": (25, 535), "hem": (88, 392),
                   "under_r": 0, "under_add": [SLEEVE_R], "inner_ink": 398, "smooth": 2.0},
             "L": {"diff": True, "box": (204, 285, 329, 545), "sh": (253, 322), "wr": (298, 488), "tip": (304, 535), "hem": (241, 392),
                   "under_r": 0, "under_add": [SLEEVE_L], "inner_ink": 398, "smooth": 2.0}},
    "elbow_y": 410, "wrist_y": 488, "fore_end": 482,
    "hands": {"folder": "02-hands", "variants": ["relaxed", "open", "point", "fist", "grip", "wave"], "mirror": None,
              "boxes": {"R": (0, 470, 75, 545), "L": (254, 470, 329, 545)},
              "caps": {"R": {"grip": "left"}, "L": {"grip": "right"}}, "scales": (0.165, 0.18)},
    "face": {"folder": "03-face",
             # the Gemini mouth and eyes are drawn too unlike hers to register (NCC 0.40 / 0.35): placed by
             # measure (the closed lip line on her smile's 66 px, corners y 226; the eyes' 101 px spacing)
             "mouth": {"ref": "closed", "reg": {"scale": 0.284, "x": 116.6, "y": 208}, "ell": (164, 235, 52, 26), "top": 214,
                       "variants": ["closed", "slight", "open", "wide", "o", "smile"]},
             "eyes": {"reg": {"scale": 0.256, "x": 80, "y": 133}, "centres": [(114, 173), (216, 173)], "r": (30, 28), "looks": {"folder": "24-eyes-look", "parts": {"left": "r1c1", "right": "r1c2", "up": "r1c3", "worried": "r1c4", "tear": "r1c5"}}},
             "brows": {"box": (75, 110, 260, 160), "scales": (0.15, 0.4), "centres": [(112, 132), (216, 132)], "r": (36, 19),
                       "no_hair": True, "own_edge": 2}},
    "extra": extra,
}

if __name__ == "__main__":
    build(CFG, D)
