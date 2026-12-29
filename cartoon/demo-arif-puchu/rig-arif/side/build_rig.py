"""Arif side (profile) cut-out rig (NOT locked, proof only): the locked right sheet's head + Gemini's
side pieces (assets-library/candidates/arif-layers 05-08), built by tools/layers/side_rig.py.

    python build_rig.py
    npx tsx ../../../packages/cli/src/bin.ts import arif-side-rig.svg --name arifSide -o arif-side-rig.toon.json
    python make_walktest.py

Sheet px of arif-right.png (292x696), facing right.
"""
import pathlib, sys

D = pathlib.Path(__file__).resolve().parent
CART = D.parents[2]
sys.path.insert(0, str(CART / "tools/layers"))
from side_rig import build  # noqa: E402

CFG = {
    "name": "arif",
    "sheet": CART / "assets-library/characters/arif-right.png",
    "layers": CART / "assets-library/candidates/arif-layers",
    "slice": D / "build/slice",
    "body": {"file": "05-side-body", "part": "r1c1", "search": (40, 220, 270, 660), "scales": (0.22, 0.45)},
    # the head: everything above the jaw line and the back hair's lower edge; the neck is Gemini's
    "head_cut": [(0, 0), (292, 0), (292, 252), (238, 264), (222, 276), (196, 282), (178, 284), (170, 290),
                 (150, 291), (134, 285), (124, 276), (122, 267), (0, 267)],
    "neck": (150, 284),
    "top": 8,
    "arms": {"file": "06-side-arms",
             "reg": {"part": "r1c1", "search": (60, 260, 200, 470), "scales": (0.26, 0.31)},
             "upper": "r1c1", "fore": "r1c2",
             "hands": {"relaxed": ("r1c3", "top"), "fist": ("r1c4", "top"), "point": ("r1c5", "left"), "wave": ("r1c6", "bottom")},
             "far": {"upper": "r2c1", "fore": "r2c2", "hands": {"relaxed": ("r2c3", "top"), "fist": ("r2c4", "top")}},
             "far_dx": -4, "wrist_y": 502, "hand_scale": 0.20},
    "legs": {"file": "07-side-legs", "scale": 0.34, "foot_scale": 0.46, "knee": (133, 600), "ankle_y": 646, "sock": True, "far_dx": 14,
             "near": {"thigh": "r1c1", "shin": "r1c2", "foot": "r1c3", "toes": "r1c4"},
             "far": {"thigh": "r2c1", "shin": "r2c2", "foot": "r2c3", "toes": "r2c4"}},
    "face": {"file": "08-side-face",
             "eyes": {"open": "r1c2", "half": "r1c3", "closed": "r1c4", "wide": "r1c5"},
             "eye": (210, 188, 22, 24), "eye_scales": (0.26, 0.40),
             "mouths": {"closed": "r3c1", "slight": "r3c2", "open": "r3c3", "wide": "r3c4", "o": "r3c5", "smile": "r3c6"},
             "mouth": (232, 236, 22, 15), "mouth_scales": (0.26, 0.40)},
}

if __name__ == "__main__":
    import json
    r = build(CFG, D)
    print(json.dumps({k: r[k] for k in ("body", "arm_scale", "leg_scale", "ground", "origin")}, default=float))
    print(json.dumps({k: v for k, v in r.items() if k.startswith("face")}, default=float))
