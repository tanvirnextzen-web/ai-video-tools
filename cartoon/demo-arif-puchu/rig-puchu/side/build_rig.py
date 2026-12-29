"""Puchu side (profile) cut-out rig (NOT locked, proof only): the locked left sheet mirrored to face
right (head, ears and tail are its own pixels) + Gemini's side pieces (assets-library/candidates/
puchu-layers 03-05), built by tools/layers/side_quad.py.

    python build_rig.py
    npx tsx ../../../packages/cli/src/bin.ts import puchu-side-rig.svg --name puchuSide -o puchu-side-rig.toon.json
    python make_walktest.py

Sheet px of puchu-left.png mirrored (439x519), facing right.
"""
import pathlib, sys

D = pathlib.Path(__file__).resolve().parent
CART = D.parents[2]
sys.path.insert(0, str(CART / "tools/layers"))
from side_quad import build  # noqa: E402

CFG = {
    "name": "puchu",
    "sheet": CART / "assets-library/characters/puchu-left.png", "mirror": True,
    "layers": CART / "assets-library/candidates/puchu-layers",
    "slice": D / "build/slice",
    "body": {"file": "03-side-body", "part": "body"},
    # the head (ears, face, the bib under the chin): above the neck line, which runs inside the
    # body's shoulder, so a nod opens no gap
    "head": {"poly": [(215, 0), (439, 0), (439, 264), (404, 264), (372, 263), (336, 259), (300, 253), (262, 250),
                      (232, 247), (214, 232)], "pivot": (300, 236)},
    # the tail: left of the rump, its root under the body
    "tail": {"poly": [(0, 0), (92, 0), (92, 205), (90, 240), (80, 268), (60, 290), (36, 300), (0, 300)],
             "pivot": (78, 262), "tip": (25, 55)},
    "legs": {"file": "04-side-parts", "scale_from": "fN", "scales": (0.12, 0.45), "order": ["bF", "fF", "bN", "fN"],
             "fN": {"upper": "fnear_upper", "lower": "fnear_lower", "search": (200, 290, 360, 519), "bend": -1},
             "fF": {"upper": "ffar_upper", "lower": "ffar_lower", "search": (262, 290, 380, 519), "bend": -1},
             "bN": {"upper": "bnear_thigh", "lower": "bnear_lower", "search": (0, 280, 160, 519), "bend": 1},
             "bF": {"upper": "bfar_thigh", "lower": "bfar_lower", "search": (90, 320, 240, 519), "bend": 1}},
    "face": {"file_eyes": "05-side-face", "eyes": {"open": "r1c1", "half": "r1c2", "closed": "r1c3", "wide": "r1c4"},
             "eye": (369, 150, 30, 32), "eye_scales": (0.25, 0.42),
             "file_mouths": "04-side-parts", "mouths": {"closed": "side_mouth_closed", "meow": "side_mouth_meow", "tongue": "side_mouth_tongue"},
             "mouth": (402, 198, 34, 22), "mouth_scales": (0.12, 0.45)},
    "top": 8,
}

if __name__ == "__main__":
    import json
    r = build(CFG, D)
    print(json.dumps({k: v for k, v in r.items() if k.startswith(("leg_", "face", "ground"))}, default=float))
