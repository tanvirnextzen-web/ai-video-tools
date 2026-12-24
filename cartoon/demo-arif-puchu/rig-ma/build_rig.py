"""Ma front cut-out rig (NOT locked, proof only): the locked front sheet cut into pieces by the
shared human builder (tools/layers/human_rig.py: the Karim method), Gemini layers only where the
sheet has nothing (mouths, lids, brows, hands, the sleeveless body v2 under the arms).

    python build_rig.py
    npx tsx ../../packages/cli/src/bin.ts import ma-rig.svg --name maRig -o ma-rig.toon.json
    python make_rigtest.py

Sheet px throughout (314x731). Her right arm is "R" (viewer's left). Her arms touch the saree
(no gap to cut along), so each arm is where the sheet differs from the Gemini body v2 (which has
no arms and no sleeves: its shoulder outline is closed, the pallu hangs whole behind her left
arm); her left sleeve, under the pallu's border, is added as a polygon (teal over teal).
REVIEW-ALL: the Gemini hands' two rows are the same hand: each side takes the pieces (its own
or the other row's, mirrored) that match the sheet's hand better.
"""
import pathlib, sys

D = pathlib.Path(__file__).resolve().parent
CART = D.parents[1]
sys.path.insert(0, str(CART / "tools/layers"))
from human_rig import build  # noqa: E402

# the head: above the jaw and the hair behind it (measured on the sheet), earrings included
HEADZ = [(-5, -5), (319, -5), (319, 170), (232, 170), (225, 190), (212, 197), (198, 198), (190, 196), (180, 195),
         (170, 199), (160, 201), (150, 200), (140, 197), (132, 195), (122, 198), (108, 198), (95, 190), (88, 170),
         (-5, 170)]
# her left sleeve: right of the pallu's outer gold border, down to the sleeve's hem
SLEEVE_L = [(266, 224), (290, 224), (290, 332), (239, 332), (243, 322), (250, 300), (256, 276), (262, 250)]

CFG = {
    "name": "ma",
    "sheet": CART / "assets-library/characters/ma-front.png",
    "layers": CART / "assets-library/candidates/ma-layers",
    "body": "01-body-v2",
    "origin": (157, 728),
    "headz": HEADZ,
    "neck": (160, 198),
    "arms": {"R": {"diff": True, "box": (0, 212, 110, 525), "sh": (62, 262), "wr": (27, 442), "tip": (22, 505), "hem": (76, 330)},
             "L": {"diff": True, "box": (215, 212, 314, 525), "add": [SLEEVE_L],
                   "sh": (266, 266), "wr": (283, 442), "tip": (290, 505), "hem": (241, 330)}},
    "elbow_y": 380, "wrist_y": 442, "fore_end": 436,
    "hands": {"folder": "02-hands", "variants": ["relaxed", "open", "point", "fist", "plate", "glass"], "mirror": "auto",
              "boxes": {"R": (0, 415, 75, 520), "L": (240, 415, 314, 520)},
              "caps": {"R": {"plate": "right", "glass": "right"}, "L": {"plate": "right", "glass": "right"}}},
    "face": {"folder": "03-face",
             "mouth": {"ref": "closed", "box": (110, 135, 215, 195), "ell": (163, 167, 34, 17), "top": 151,
                       "variants": ["closed", "slight", "open", "wide", "o", "smile"]},
             "eyes": {"box": (70, 80, 250, 160), "scales": (0.17, 0.3), "centres": [(127, 119), (192, 119)], "r": (23, 17)},
             "brows": {"box": (70, 70, 250, 135), "scales": (0.17, 0.3), "centres": [(125, 98), (194, 98)], "r": (28, 11)}},
}

if __name__ == "__main__":
    build(CFG, D)
