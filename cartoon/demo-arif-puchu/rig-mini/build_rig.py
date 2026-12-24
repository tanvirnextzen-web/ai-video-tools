"""Mini front cut-out rig (NOT locked, proof only): the locked front sheet cut into pieces by the
shared quadruped builder (tools/layers/quad_rig.py, the Puchu rig generalised), Gemini layers only
where the sheet has nothing (mouths, lids, the belly behind the front paws).

    python build_rig.py
    npx tsx ../../packages/cli/src/bin.ts import mini-rig.svg --name miniRig -o mini-rig.toon.json
    python make_rigtest.py

Sheet px throughout (384x664). A sitting rabbit seen from the front: head with two tall ears (each
cut across its base where it runs into the head, swinging about it), two front paws held on the
belly (pivots at the shoulders, under a cover fading out), the rest of the body (chest bib,
haunches, hind feet) the sheet's own pixels, static; no tail seen from the front.
The hop is the body bone's (the whole rabbit off the root at the feet, squash and stretch).
"L" / "R" are the picture's left / right.
"""
import pathlib, sys

D = pathlib.Path(__file__).resolve().parent
CART = D.parents[1]
sys.path.insert(0, str(CART / "tools/layers"))
from quad_rig import build  # noqa: E402

CFG = {
    "name": "mini",
    "sheet": CART / "assets-library/characters/mini-front.png",
    "layers": CART / "assets-library/candidates/mini-layers",
    "body": "01-front-body", "head": "02-head",
    "origin": (192, 658), "neck": (192, 392), "head_tip_y": 150, "body_top_y": 420,
    # the head with its ears and whiskers: across the chin just over the chest's shadow band
    "headz": [(-20, -20), (404, -20), (404, 375), (318, 375), (305, 386), (285, 393), (260, 396), (230, 392),
              (192, 391), (155, 392), (125, 396), (100, 393), (80, 386), (66, 375), (-20, 375)],
    "head_under": 6, "head_under_x": (78, 306),
    # each ear cut across its base: from where its outer line runs into the head's side to where its
    # inner line meets the head's top outline
    "ears": {"L": {"a": (75, 205), "b": (140, 146), "tip": (38, 10)},
             "R": {"a": (310, 207), "b": (244, 146), "tip": (348, 10)}},
    "ear_cut_y": 210, "ear_under": 5, "ear_fill_band": (150, 215), "ear_fill_depth": 12,
    # each front paw a polygon just outside its outlines (outer line, the paw's bottom curve, the
    # inner line by the bib), its top under a cover fading out at `cut`
    "legs": {"top": 440, "cut": 468, "paw_y": 562,
             "poly": {"L": [(64, 440), (131, 440), (138, 460), (147, 480), (159, 500), (165, 520), (164, 540),
                            (160, 552), (150, 560), (120, 561), (106, 556), (93, 540), (78, 520), (65, 500),
                            (58, 482), (59, 460)],
                      "R": [(253, 440), (318, 440), (324, 460), (327, 482), (316, 500), (301, 520), (287, 540),
                            (276, 554), (262, 561), (235, 561), (224, 553), (219, 540), (219, 520), (224, 500),
                            (233, 480), (244, 460)]},
             "pivot": {"L": (96, 455), "R": (288, 455)}, "tip": {"L": (138, 556), "R": (246, 556)},
             "l1_keep": True, "l1_match": 10, "trim": (6, 3)},
    "static_min": 40,
    "light_fur": True,
    "neck_fill": {"poly": [(60, 330), (324, 330), (320, 398), (64, 398)], "src_rows": (402, 440), "sigma": 8},
    # mouths: the open mouth (the sheet's) registered on the muzzle, nose and whiskers
    "mouth": {"ref": "open", "ell": (192, 343, 48, 34), "box": (20, 265, 365, 420), "scales": (0.5, 0.9),
              "head_cut_y": 388, "own_edge": 2,
              "variants": ["closed", "slight", "open", "wide", "nibble", "smile"]},
    "eyes": {"centres": [(122, 272), (261, 272)], "r": (37, 37), "box": (40, 200, 345, 340), "scales": (0.5, 0.8),
             "own_edge": 2},
}

if __name__ == "__main__":
    build(CFG, D)
