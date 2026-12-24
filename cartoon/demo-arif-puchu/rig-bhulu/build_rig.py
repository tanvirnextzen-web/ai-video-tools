"""Bhulu front cut-out rig (NOT locked, proof only): the locked front sheet cut into pieces by the
shared quadruped builder (tools/layers/quad_rig.py, the Puchu rig generalised), Gemini layers only
where the sheet has nothing (mouths, lids, the body under everything).

    python build_rig.py
    npx tsx ../../packages/cli/src/bin.ts import bhulu-rig.svg --name bhuluRig -o bhulu-rig.toon.json
    python make_rigtest.py

Sheet px throughout (418x599). A sitting dog seen from the front: head with two floppy ears (each
hung from its top, swinging), two front legs (the paws lift by foreshortening under a chest
cover), a two-segment tail behind the right haunch (a drawn joint between the segments), the
rest of the body (collar and tag, haunches, hind paws, chest) the sheet's own pixels, static.
"L" / "R" are the picture's left / right.
"""
import pathlib, sys

D = pathlib.Path(__file__).resolve().parent
CART = D.parents[1]
sys.path.insert(0, str(CART / "tools/layers"))
from quad_rig import build  # noqa: E402

CFG = {
    "name": "bhulu",
    "sheet": CART / "assets-library/characters/bhulu-front.png",
    "layers": CART / "assets-library/candidates/bhulu-layers",
    "body": "01-front-body", "head": "02-head",
    "origin": (205, 596), "neck": (200, 270), "head_tip_y": 40, "body_top_y": 300,
    # the head with its ears: above the ears' lower ends and, across the chin, just over the collar
    "headz": [(-20, -20), (438, -20), (438, 262), (330, 262), (316, 250), (300, 262), (280, 272), (255, 280),
              (230, 284), (200, 286), (170, 284), (145, 280), (120, 272), (100, 262), (84, 250), (70, 262), (-20, 262)],
    "head_under": 6,
    # each floppy ear cut along the head's side outline (top of the ear's inner edge -> where it
    # leaves the cheek), hung from its top
    "ears": {"L": {"a": (110, 48), "b": (76, 215), "tip": (35, 250), "pivot": (100, 75)},
             "R": {"a": (290, 48), "b": (324, 215), "tip": (365, 250), "pivot": (300, 75)}},
    "ear_cut_y": 262, "ear_under": 5, "ear_fill_band": (50, 230), "ear_fill_depth": 24,
    # each front leg above the paw a polygon (its outer outline shades into the haunch's dark fur,
    # so it is not followed): outer line to the inner line next to the chest's cream strip
    "legs": {"top": 425, "cut": 462, "paw_y": 548,
             "poly": {"L": [(78, 425), (150, 425), (164, 440), (165, 460), (167, 480), (168, 500), (170, 520),
                            (173, 540), (175, 548), (102, 548), (101, 540), (98, 520), (92, 500), (86, 480),
                            (80, 460), (76, 440)],
                      "R": [(244, 425), (322, 425), (318, 440), (314, 460), (311, 480), (305, 500), (299, 520),
                            (294, 540), (292, 548), (218, 548), (221, 540), (224, 520), (226, 500), (228, 480),
                            (229, 460), (229, 440)]},
             "paws": {"L": ((138, 570), (106, 178)), "R": ((255, 570), (215, 296))}, "paw_parts": True,
             "pivot": {"L": (124, 462), "R": (268, 462)}, "tip": {"L": (140, 595), "R": (256, 595)},
             "behind_src": (365, 540)},
    # the tail: right of the right haunch (an ellipse, measured), from behind it up to its cream tip
    "tail": {"box": [(336, 300), (418, 300), (418, 530), (336, 530)],
             "haunch_rows": (400, 535), "haunch_ellipse": (333, 475, 24, 57), "root_rows": (470, 535),
             "base": (362, 500), "joint": (380, 455), "tip": (350, 318), "er": 22, "max_deg": 40, "grow": 3, "l1_clear": 3, "fringe_r": 10},
    "static_min": 40,
    "neck_fill": {"poly": [(70, 235), (330, 235), (320, 295), (80, 295)], "src_rows": (295, 360), "sigma": 8},
    # mouths: the tongue mouth (the sheet's) registered on the muzzle, nose and whiskers
    "mouth": {"ref": "tongue", "ell": (200, 226, 64, 32), "box": (90, 140, 320, 290), "scales": (0.35, 0.6),
              "head_cut_y": 272, "own_edge": 2, "variants": ["closed", "slight", "smile", "tongue", "wide", "bark"]},
    "eyes": {"centres": [(137, 135), (247, 137)], "r": (36, 34), "box": (70, 80, 330, 200), "scales": (0.3, 0.55),
             "own_edge": 2},
}

if __name__ == "__main__":
    build(CFG, D)
