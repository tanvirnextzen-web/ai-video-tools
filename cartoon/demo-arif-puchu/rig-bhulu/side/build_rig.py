"""Bhulu side (profile) cut-out rig (NOT locked, candidate): the locked left sheet mirrored to face
right (head, ears, collar side and tail are its own pixels) + Gemini's side pieces
(assets-library/candidates/bhulu-layers 03-04), built by tools/layers/side_quad.py.

    python build_rig.py
    npx tsx ../../../packages/cli/src/bin.ts import bhulu-side-rig.svg --name bhuluSide -o bhulu-side-rig.toon.json
    python make_walktest.py

Sheet px of bhulu-left.png mirrored (435x508), facing right. Eyes: Gemini's 05-side-face.
"""
import pathlib, sys

D = pathlib.Path(__file__).resolve().parent
CART = D.parents[2]
sys.path.insert(0, str(CART / "tools/layers"))
from side_quad import build  # noqa: E402

CFG = {
    "name": "bhulu",
    "sheet": CART / "assets-library/characters/bhulu-left.png", "mirror": True,
    "layers": CART / "assets-library/candidates/bhulu-layers",
    "slice": D / "build/slice",
    "body": {"file": "03-side-body", "part": "body"},
    # the head (ears, face): above the collar's top edge, so a nod turns over the collar
    "head": {"poly": [(190, 0), (435, 0), (435, 180), (400, 182), (365, 212), (346, 226), (300, 216), (262, 206),
                      (224, 199), (205, 186)], "pivot": (288, 212)},
    # the tail: left of the rump, its root under the body
    "tail": {"poly": [(0, 140), (92, 140), (92, 252), (84, 286), (56, 300), (0, 300)],
             "pivot": (78, 272), "tip": (45, 158)},
    "legs": {"file": "04-side-parts", "scale_from": "fN", "scales": (0.235, 0.25), "order": ["bF", "fF", "bN", "fN"],
             "fN": {"upper": "fnear_upper", "lower": "fnear_lower", "search": (270, 340, 370, 508), "bend": -1},
             "fF": {"upper": "ffar_upper", "lower": "ffar_lower", "search": (220, 360, 320, 508), "bend": -1},
             "bN": {"upper": "bnear_thigh", "lower": "bnear_lower", "search": (0, 340, 140, 508), "bend": 1},
             "bF": {"upper": "bfar_thigh", "lower": "bfar_lower", "search": (90, 360, 200, 508), "bend": 1}},
    # eyes: Gemini's 05-side-face (r1: open, half, closed, wide), placed on the sheet's eye (measured: the search found a smaller match)
    "face": {"file_eyes": "05-side-face", "eyes": {"open": "r1c1", "half": "r1c2", "closed": "r1c3", "wide": "r1c4"},
             "eye": (354, 100, 16, 25), "eye_match": True, "eye_reg": {"scale": 0.25, "x": 321.0, "y": 64.0},
             "file_mouths": "04-side-parts", "mouths": {"closed": "side_mouth_closed", "bark": "side_mouth_bark", "tongue": "side_mouth_tongue"},
             "mouth": (392, 162, 34, 24), "mouth_scales": (0.12, 0.45)},
    "top": 8,
}

if __name__ == "__main__":
    import json
    r = build(CFG, D)
    print(json.dumps({k: v for k, v in r.items() if k.startswith(("leg_", "face", "ground"))}, default=float))
