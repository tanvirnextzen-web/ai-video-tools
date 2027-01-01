"""Rasel front cut-out rig (NOT locked, proof only): the locked front sheet cut into pieces by the
shared human builder (tools/layers/human_rig.py: the Karim method), Gemini layers only where the
sheet has nothing (mouths, lids, brows, hands, the sleeveless body under the arms).

    python build_rig.py
    npx tsx ../../packages/cli/src/bin.ts import rasel-rig.svg --name raselRig -o rasel-rig.toon.json
    python make_rigtest.py

Sheet px throughout (308x685). His right arm is "R" (viewer's left). Each arm (with its sleeve) is
where the sheet differs from the Gemini body (sleeveless). The Gemini hands' two rows are the
same (right) hand: his left hand is the right row mirrored (with the row as drawn, the left
thumbs-up pointed down).
"""
import pathlib, sys

D = pathlib.Path(__file__).resolve().parent
CART = D.parents[1]
sys.path.insert(0, str(CART / "tools/layers"))
from human_rig import build  # noqa: E402

# the head (cap, hair, ears, face): above the jaw's ink (its lower edge per column, measured, + 1 px)
# and the hair's lower edge at the sides
HEADZ = [(-5, -5), (313, -5), (313, 215), (265, 222), (250, 237), (240, 242), (230, 245), (210, 247), (200, 250),
         (190, 254), (180, 260), (170, 261), (160, 263), (150, 263), (140, 262), (130, 259), (120, 255), (110, 251),
         (100, 247), (80, 246), (70, 243), (60, 239), (50, 229), (40, 215), (-5, 215)]

CFG = {
    "name": "rasel",
    "sheet": CART / "assets-library/characters/rasel-front.png",
    "layers": CART / "assets-library/candidates/rasel-layers",
    "body": "01-body",
    "origin": (154, 682),
    "headz": HEADZ,
    "neck": (155, 258),
    "arms": {"R": {"diff": True, "box": (0, 270, 105, 545), "sh": (62, 322), "wr": (36, 472), "tip": (30, 528), "hem": (76, 372)},
             "L": {"diff": True, "box": (203, 270, 308, 545), "sh": (246, 322), "wr": (272, 472), "tip": (278, 528), "hem": (232, 372)}},
    "elbow_y": 402, "wrist_y": 472, "fore_end": 466, "armpit": 24,
    "hands": {"folder": "02-hands", "variants": ["relaxed", "open", "point", "fist", "grip", "thumbsup"], "mirror": "L",
              "boxes": {"R": (0, 450, 80, 545), "L": (228, 450, 308, 545)},
              "caps": {"R": {"grip": "right", "thumbsup": "right"}, "L": {"grip": "right", "thumbsup": "right"}}},
    "face": {"folder": "03-face",
             "mouth": {"ref": "closed", "box": (95, 180, 220, 250), "ell": (155, 222, 50, 25), "top": 201,
                       "variants": ["closed", "slight", "open", "wide", "o", "smile"]},
             "eyes": {"box": (55, 120, 255, 205), "scales": (0.15, 0.4), "centres": [(110, 161), (195, 161)], "r": (30, 26), "looks": {"folder": "24-eyes-look", "parts": {"left": "r1c1", "right": "r1c2", "up": "r1c3", "worried": "r1c4", "tear": "r1c5"}}},
             "brows": {"box": (55, 100, 255, 155), "scales": (0.15, 0.4), "centres": [(112, 123), (195, 123)], "r": (35, 20)}},
}

if __name__ == "__main__":
    build(CFG, D)
