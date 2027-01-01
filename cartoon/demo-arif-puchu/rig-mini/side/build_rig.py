"""Mini side (profile) cut-out rig (NOT locked, candidate): the locked left sheet mirrored to face
right (head with the ears, and the tail are its own pixels) + Gemini's side pieces
(assets-library/candidates/mini-layers 03-04), built by tools/layers/side_quad.py.

    python build_rig.py
    npx tsx ../../../packages/cli/src/bin.ts import mini-side-rig.svg --name miniSide -o mini-side-rig.toon.json
    python make_walktest.py

Sheet px of mini-left.png mirrored (401x658), facing right. Mini sits up: the front paws hang
above the ground, the hind leg is a round haunch on a long foot. Eyes: Gemini's 05-side-face.
"""
import pathlib, sys

D = pathlib.Path(__file__).resolve().parent
CART = D.parents[2]
sys.path.insert(0, str(CART / "tools/layers"))
from side_quad import build  # noqa: E402

CFG = {
    "name": "mini",
    "sheet": CART / "assets-library/characters/mini-left.png", "mirror": True,
    "layers": CART / "assets-library/candidates/mini-layers",
    "slice": D / "build/slice",
    "body": {"file": "03-side-body", "part": "body", "shoulder": (300, 420)},   # no front leg bones: the body bone ends at the chest
    # the head with both ears and the cheek fluff, down to the chin line
    "head": {"poly": [(96, 0), (401, 0), (401, 372), (342, 376), (300, 384), (250, 390), (200, 387), (152, 372),
                      (116, 346), (96, 300)], "pivot": (250, 382)},
    "tail": {"poly": [(0, 458), (86, 458), (86, 604), (0, 604)], "pivot": (80, 540), "tip": (20, 520)},
    "legs": {"file": "04-side-parts", "scale_from": "bN", "scales": (0.35, 0.62), "order": ["bF", "bN"],
             # hind legs only: Gemini's front legs are a standing rabbit's (twice the sheet's), and the
             # body drawing already has the folded front paws
             "bN": {"upper": "bnear_thigh", "lower": "bnear_foot", "search": (90, 570, 320, 658), "bend": 1},
             "bF": {"upper": "bfar_thigh", "lower": "bfar_foot", "search": (150, 570, 340, 658), "bend": 1}},
    # eyes: Gemini's 05-side-face (r1: open, half, closed, wide), placed on the sheet's eye (measured: the search found a smaller match)
    "face": {"file_eyes": "05-side-face", "eyes": {"open": "r1c1", "half": "r1c2", "closed": "r1c3", "wide": "r1c4"},
             "eye": (316, 266, 21, 30), "eye_match": True, "eye_reg": {"scale": 0.27, "x": 280.6, "y": 221.4},
             "file_mouths": "04-side-parts", "mouths": {"closed": "side_mouth_closed", "open": "side_mouth_open", "nibble": "side_mouth_nibble"},
             "mouth": (366, 318, 30, 22), "mouth_scales": (0.12, 0.45)},
    "top": 8,
}

if __name__ == "__main__":
    import json
    r = build(CFG, D)
    print(json.dumps({k: v for k, v in r.items() if k.startswith(("leg_", "face", "ground"))}, default=float))
