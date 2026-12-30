"""Ma side (profile) cut-out rig (NOT locked, candidate): the locked left sheet's head (with the
bun; the left sheet faces right) + Gemini's side pieces (assets-library/candidates/ma-layers 05-08), built by
tools/layers/side_rig.py. The legs are cloth legs: shin+foot pieces under the saree, the thigh a
bone with nothing drawn.

    python build_rig.py
    npx tsx ../../../packages/cli/src/bin.ts import ma-side-rig.svg --name maSide -o ma-side-rig.toon.json
    python make_walktest.py

Sheet px of ma-left.png (231x730): the left sheet is the one facing right.
"""
import pathlib, sys

D = pathlib.Path(__file__).resolve().parent
CART = D.parents[2]
sys.path.insert(0, str(CART / "tools/layers"))
from side_rig import build  # noqa: E402

CFG = {
    "name": "ma",
    "sheet": CART / "assets-library/characters/ma-left.png",
    "layers": CART / "assets-library/candidates/ma-layers",
    "slice": D / "build/slice",
    "body": {"file": "05-side-body", "part": "r1c1", "mirror": False, "search": (0, 150, 231, 730), "scales": (0.2, 0.7)},
    # the head: hair, bun and face down to the jaw; the neck is Gemini's
    "head_cut": [(0, 0), (231, 0), (231, 175), (205, 190), (185, 196), (165, 205), (140, 212), (100, 202),
                 (60, 197), (0, 197)],
    "neck": (150, 206),
    # the pallu hanging down her back (the locked sheet's own pixels), behind the body
    "overlays": [{"name": "pallu", "under": True, "swing": ((75, 222), (40, 600)),
                  "poly": [(4, 212), (95, 212), (88, 300), (80, 420), (78, 520), (82, 612), (4, 612)]}],
    "top": 8,
    "arms": {"file": "06-side-arms", "mirror": False, "rotate": "auto",
             "reg": {"part": "r1c1", "search": (45, 195, 195, 430), "scales": (0.28, 0.33)},
             "upper": "r1c1", "fore": "r1c2",
             "hands": {"relaxed": ("r1c3", "top"), "open": ("r1c3", "top"), "fist": ("r1c4", "top"), "point": ("r1c5", "top"), "wave": ("r1c6", "bottom", 0)},
             "far": {"upper": "r2c1", "fore": "r2c2", "hands": {"relaxed": ("r2c3", "top"), "open": ("r2c3", "top"), "fist": ("r2c4", "top")}},
             "far_dx": 10, "wrist_y": 452, "hand_scale": 0.33},
    "legs": {"cloth": True, "file": "07-side-legs", "mirror": False, "scale": 0.4,
             "hip": (102, 440), "knee_y": 610, "ankle_y": 716, "far_dx": 18,
             "near": {"leg": "r2c1"}, "far": {"leg": "r2c3"}},
    "face": {"file": "08-side-face", "mirror": False,
             "eyes": {"open": "r2c1", "half": "r2c2", "closed": "r2c3", "wide": "r2c4"},
             "eye": (190, 118, 13, 15), "eye_scales": (0.12, 0.45),
             "mouths": {"closed": "r4c1", "slight": "r4c2", "open": "r4c3", "wide": "r4c4", "o": "r4c5", "smile": "r4c6"},
             "mouth": (205, 161, 12, 8), "mouth_scales": (0.12, 0.45)},
}

if __name__ == "__main__":
    import json
    r = build(CFG, D)
    print(json.dumps({k: r[k] for k in ("body", "arm_scale", "leg_scale", "ground", "origin")}, default=float))
    print(json.dumps({k: v for k, v in r.items() if k.startswith("face") or k == "arm_reg"}, default=float))
