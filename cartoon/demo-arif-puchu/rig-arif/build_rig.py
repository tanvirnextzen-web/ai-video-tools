"""Arif front cut-out rig (NOT locked, proof only): the locked front sheet cut into pieces with the
shared cut-out tools (tools/layers/cutout.py: the Karim rig's arm, elbow and face methods), Gemini
layers only where the sheet has nothing (mouths, lids, brows, hands, the sleeveless body under
the arms).

    python build_rig.py
    npx tsx ../../packages/cli/src/bin.ts import arif-rig.svg --name arifRig -o arif-rig.toon.json
    python make_rigtest.py

Sheet px throughout (297x697). His right arm is "R" (viewer's left), as for Karim. The rig is
built by tools/layers/human_rig.py from the config below (the same builder for every human).
"""
import pathlib, sys

D = pathlib.Path(__file__).resolve().parent
CART = D.parents[1]
sys.path.insert(0, str(CART / "tools/layers"))
from human_rig import build  # noqa: E402

H = 697
# the head: everything above the jaw line (hair, ears, face), the jaw's ink included (measured on the
# sheet: the ink's lower edge per column, + 1.5 px); the neck below stays on the body
JAW = [(240, 236), (232, 250), (220, 260), (210, 268), (200, 274), (190, 278), (180, 282), (170, 286),
       (160, 288), (150, 289), (140, 288), (130, 286), (120, 282), (110, 278), (100, 273), (90, 268),
       (80, 260), (68, 250), (60, 236)]
# the arm cut runs along the torso-side edge of the sleeve's inner seam line, then down the gap between
# the bare arm and the shirt (measured row by row on the sheet; the left is not an exact mirror)
SEAM_R = [(80, 296), (80, 372), (78, 374), (78, 386), (76, 392), (76, 404), (74, 410), (68, 416), (66, 428),
          (64, 440), (61, 452), (58, 464), (55, 476), (53, 488), (57, 494), (58, 506), (57, 518), (55, 530),
          (50, 548), (50, H)]
SEAM_L = [(219, 296), (219, 372), (222, 374), (222, 386), (223, 392), (224, 404), (225, 410), (230, 416),
          (233, 428), (235, 440), (238, 452), (241, 464), (244, 476), (246, 488), (243, 494), (241, 506),
          (242, 518), (243, 530), (250, 548), (250, H)]

CFG = {
    "name": "arif",
    "sheet": CART / "assets-library/characters/arif-front.png",
    "layers": CART / "assets-library/candidates/arif-layers",
    "body": "01-body",
    "origin": (150, 694),
    "headz": [(-5, -5), (302, -5), (302, 236), *JAW, (-5, 236)],
    "neck": (150, 286),
    "arms": {"R": {"region": [(-5, 296), *SEAM_R, (-5, H)], "sh": (66, 340), "wr": (30, 490), "tip": (27, 550), "hem": (74, 410)},
             "L": {"region": [(302, 296), *SEAM_L, (302, H)], "sh": (233, 340), "wr": (270, 490), "tip": (272, 550), "hem": (225, 410)}},
    "elbow_y": 422, "wrist_y": 490, "fore_end": 484,
    "hands": {"folder": "02-hands", "variants": ["relaxed", "open", "point", "fist", "grip", "thumbsup"],
              "boxes": {"R": (0, 465, 80, 575), "L": (217, 465, 297, 575)},
              "caps": {"R": {"grip": "right", "thumbsup": "right"}, "L": {"grip": "right", "thumbsup": "left"}}},
    "face": {"folder": "03-face",
             # mouths: scale and position from the smile registered on the sheet's open smile, every
             # mouth lined up on its upper lip line, clipped to the mouth
             "mouth": {"ref": "smile", "box": (70, 195, 230, 285), "ell": (150, 244, 62, 27), "top": 224,
                       "variants": ["closed", "slight", "open", "wide", "o", "smile"]},
             "eyes": {"box": (55, 145, 245, 225), "centres": [(103, 185), (197, 185)], "r": (27, 20), "looks": {"folder": "24-eyes-look", "parts": {"left": "r1c1", "right": "r1c2", "up": "r1c3", "worried": "r1c4", "tear": "r1c5"}}},
             # brows cover the sheet's own (rest = the sheet's)
             "brows": {"box": (55, 110, 245, 175), "centres": [(100, 137), (200, 137)], "r": (36, 23)}},
}

if __name__ == "__main__":
    build(CFG, D)
