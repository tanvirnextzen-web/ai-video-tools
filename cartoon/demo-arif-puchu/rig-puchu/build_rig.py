"""Puchu front cut-out rig (NOT locked, proof only): the locked front sheet cut into pieces by the
shared quadruped builder (tools/layers/quad_rig.py), Gemini layers only where the sheet has nothing
(mouths, lids, the body under everything).

    python build_rig.py
    npx tsx ../../packages/cli/src/bin.ts import puchu-rig.svg --name puchuRig -o puchu-rig.toon.json
    python make_rigtest.py

Sheet px throughout (367x590). A sitting cat seen from the front: head with two ears, two front
legs (the paws lift by foreshortening: the leg scales along its bone under a chest cover), a
two-segment tail behind the right haunch (a drawn joint between the segments), the rest of the
body (haunches, hind paws, chest) the sheet's own pixels, static.
"""
import pathlib, sys

D = pathlib.Path(__file__).resolve().parent
CART = D.parents[1]
sys.path.insert(0, str(CART / "tools/layers"))
from quad_rig import build  # noqa: E402

CFG = {
    "name": "puchu",
    "sheet": CART / "assets-library/characters/puchu-front.png",
    "layers": CART / "assets-library/candidates/puchu-layers",
    "body": "01-front-body", "head": "02-head",
    "origin": (183, 590), "neck": (150, 285), "head_tip_y": 40, "body_top_y": 300,
    # the head's lower edge: under the cheeks' outline at the sides; across the chin, where cream fur
    # runs on into the chest with no line, just under the chin's crease
    "headz": [(-20, -20), (312, -20), (312, 246), (284, 262), (276, 266), (244, 294), (200, 307), (150, 309),
              (100, 307), (58, 294), (24, 266), (16, 262), (-20, 246)],
    "head_under": 6,
    # ears: cut along their base, each from where its inner edge meets the head's top to where its
    # pink ends on the head's side; below y 142 the head's side is the head's
    "ears": {"L": {"a": (101, 67), "b": (28, 138), "tip": (15, 5)},
             "R": {"a": (199, 67), "b": (272, 138), "tip": (285, 5)}},
    "ear_cut_y": 142, "ear_under": 5, "ear_fill_band": (50, 150), "ear_fill_depth": 24,
    # each leg from its outer outline (followed row by row up from the paw: the dark run nearest the
    # last row's, so the hind paw's outline beside it is not taken) to its inner outline next to the
    # cream strip between the legs; each paw (below y 538) the sheet's paw, cut at its own outline
    "legs": {"top": 418, "cut": 452, "paw_y": 538, "edge": {"L": 84, "R": 214}, "inner": {"L": 142, "R": 159},
             "paws": {"L": ((112, 566), (70, 153)), "R": ((191, 566), (154, 236))},
             "pivot": {"L": (104, 452), "R": (199, 452)}, "tip": {"L": (114, 588), "R": (190, 588)},
             "behind_src": (358, 528)},
    # right of the haunch's outline (found row by row below y 436), the sheet's tail; above, all the
    # sheet right of x 279
    "tail": {"box": [(279, 280), (372, 280), (372, 540), (300, 540), (262, 540), (262, 436), (279, 436)],
             "haunch_rows": (436, 541), "haunch_x": (255, 300), "root_rows": (470, 541),
             "base": (276, 508), "joint": (314, 426), "tip": (328, 316), "er": 23, "max_deg": 40},
    # under the chin: a tilted head shows what is under its lower edge; the chest's own fur, painted
    "neck_fill": {"poly": [(40, 236), (260, 236), (270, 312), (30, 312)], "src_rows": (300, 360), "sigma": 8},
    "mouth": {"ell": (150, 258, 47, 29), "box": (0, 160, 327, 320), "scales": (0.5, 0.64), "head_cut_y": 296, "own_edge": 2,
              "variants": ["closed", "slight", "meow", "wide", "smile3", "tongue"]},
    "eyes": {"centres": [(90, 172), (211, 172)], "r": (42, 37), "box": (20, 110, 297, 240), "scales": (0.38, 0.65), "own_edge": 2},
}

if __name__ == "__main__":
    build(CFG, D)
