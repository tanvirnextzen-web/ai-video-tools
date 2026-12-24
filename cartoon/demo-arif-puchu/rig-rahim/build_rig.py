"""Rahim Dadu front cut-out rig (NOT locked, proof only): the locked front sheet cut into pieces by
the shared human builder (tools/layers/human_rig.py: the Karim method), Gemini layers only where
the sheet has nothing (mouths, lids, brows, his left hand's variants, the body under the arms).

    python build_rig.py
    npx tsx ../../packages/cli/src/bin.ts import rahim-rig.svg --name rahimRig -o rahim-rig.toon.json
    python make_rigtest.py

Sheet px throughout (347x704). His right arm is "R" (viewer's left): it holds the cane. Each arm
(long kurta sleeve + hand) is where the sheet differs from the Gemini body (sleeveless). The cane's
shaft below his fist is the sheet's own pixels on a bone of the hand's (human_rig's overlay keeps it
out of the arm): the fist with the cane in it is the right hand's only drawing.
"""
import pathlib, sys

import numpy as np
from scipy import ndimage

D = pathlib.Path(__file__).resolve().parent
CART = D.parents[1]
sys.path.insert(0, str(CART / "tools/layers"))
from human_rig import build  # noqa: E402

# the head (bald head, side hair, ears, glasses, face, moustache, beard): above the beard's ink
# (its lower edge per column, measured, + 2 px), the ears' lower edge at the sides
HEADZ = [(-5, -5), (352, -5), (352, 125), (262, 135), (252, 156), (242, 176), (232, 192), (222, 200), (210, 200),
         (200, 214), (190, 214), (180, 221), (170, 219), (160, 216), (150, 212), (140, 205), (130, 198), (120, 189),
         (110, 173), (100, 145), (90, 129), (-5, 125)]

FIST_END = 422          # the curled fingers' lower edge round the cane
CANE = ((38, 400), (38, 703))


def cane(C):
    """The cane's shaft below the fist: the sheet's pixels in its column, the one piece down to the
    feet (its outline in)."""
    m = np.zeros(C.a.shape, bool)
    m[FIST_END:, 15:60] = True
    m &= C.a
    m = ndimage.binary_opening(m, iterations=1)
    lab, n = ndimage.label(m)
    sz = ndimage.sum(m, lab, range(1, n + 1))
    return lab == 1 + int(np.argmax(sz))


def extra(ctx):
    C = ctx["C"]
    piece = C.rgba(C.up(ctx["over"], push=2))
    ctx["pieces"]["cane"] = piece
    ctx["bones"].append(("cane", CANE[0], CANE[1], "hand_R"))
    ctx["front"].append(lambda g: g.part("cane", "cane", piece))


CFG = {
    "name": "rahim",
    "sheet": CART / "assets-library/characters/rahim-dadu-front.png",
    "layers": CART / "assets-library/candidates/rahim-dadu-layers",
    "body": "01-body",
    "origin": (175, 703),
    "headz": HEADZ,
    "neck": (175, 195),
    "overlay": cane,
    "static_min": 40,
    "arms": {"R": {"diff": True, "box": (0, 195, 100, FIST_END + 2), "sh": (80, 235), "wr": (38, 345), "tip": (30, 420),
                   "hem": (88, 265), "elbow_y": 292, "wrist_y": 345, "fore_end": 340, "under_r": 0, "light_sleeve": True,
                   "smooth": 1.5},
             "L": {"diff": True, "box": (250, 195, 347, 510), "sh": (266, 240), "wr": (308, 432), "tip": (312, 505),
                   "hem": (264, 272), "elbow_y": 330, "add": [[(276, 424), (347, 424), (347, 442), (276, 442)]], "wrist_y": 432, "fore_end": 426, "light_sleeve": True,
                   "smooth": 1.5}},
    "hands": {"folder": "02-hands", "variants": {"R": ["relaxed"], "L": ["relaxed", "open", "point", "fist", "grip", "glass"]},
              "mirror": None, "scales": (0.2, 0.27), "boxes": {"R": (0, 290, 80, 430), "L": (270, 380, 347, 515)},
              "caps": {"R": {"grip": "right", "glass": "right"}, "L": {"grip": "left", "glass": "left"}}},
    "face": {"folder": "03-face",
             "mouth": {"ref": "closed", "box": (100, 110, 255, 230), "ell": (177, 158, 32, 14), "top": 146,
                       "variants": ["closed", "slight", "open", "wide", "o", "smile"]},
             "eyes": {"box": (110, 75, 245, 130), "centres": [(145, 102), (207, 101)], "r": (19, 14)},
             "brows": {"box": (100, 45, 250, 100), "centres": [(145, 70), (211, 70)], "r": (28, 11), "own_edge": 2}},
    "extra": extra,
}

if __name__ == "__main__":
    build(CFG, D)
