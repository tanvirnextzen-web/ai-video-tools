"""Mitu side (profile) cut-out rig (NOT locked, candidate): the locked right sheet's head (with the
braid) + Gemini's side pieces (assets-library/candidates/mitu-layers 05-08), built by
tools/layers/side_rig.py. The legs are cloth legs: shin+foot pieces under the frock, the thigh a
bone with nothing drawn.

    python build_rig.py
    npx tsx ../../../packages/cli/src/bin.ts import mitu-side-rig.svg --name mituSide -o mitu-side-rig.toon.json
    python make_walktest.py

Sheet px of mitu-right.png (265x701), facing right.
"""
import pathlib, sys

D = pathlib.Path(__file__).resolve().parent
CART = D.parents[2]
sys.path.insert(0, str(CART / "tools/layers"))
from side_rig import build  # noqa: E402

CFG = {
    "name": "mitu",
    "sheet": CART / "assets-library/characters/mitu-right.png",
    "layers": CART / "assets-library/candidates/mitu-layers",
    "slice": D / "build/slice",
    "body": {"file": "05-side-body", "part": "r1c1", "search": (0, 150, 265, 701), "scales": (0.2, 0.7)},
    # the head: hair, face and the braid down its back (the bow included); the neck is Gemini's
    "head_cut": [(0, 0), (265, 0), (265, 255), (232, 262), (200, 263), (172, 268), (150, 276), (96, 276),
                 (82, 290), (78, 412), (12, 412), (0, 350)],
    "neck": (150, 272),
    "top": 8,
    "arms": {"file": "06-side-arms", "mirror": False, "rotate": "auto",
             "reg": {"part": "r1c1", "search": (50, 250, 200, 470), "scales": (0.25, 0.3)},
             "upper": "r1c1", "fore": "r1c2",
             "hands": {"relaxed": ("r1c4", "top"), "open": ("r1c3", "top"), "fist": ("r1c4", "top"), "point": ("r1c5", "top"), "wave": ("r1c6", "bottom", 0)},
             "far": {"upper": "r2c1", "fore": "r2c2", "hands": {"relaxed": ("r2c4", "top"), "open": ("r2c3", "top"), "fist": ("r2c4", "top")}},
             "far_dx": 10, "wrist_y": 482, "hand_scale": 0.3},
    "legs": {"cloth": True, "file": "07-side-legs", "mirror": False, "scale": 0.5,
             "hip": (121, 440), "knee_y": 570, "ankle_y": 674, "far_dx": 14,
             "near": {"leg": "r2c1"}, "far": {"leg": "r2c3"}},
    "face": {"file": "08-side-face",
             "eyes": {"open": "r2c1", "half": "r2c2", "closed": "r2c3", "wide": "r2c4"},
             "eye": (210, 178, 15, 22), "eye_scales": (0.15, 0.45),
             "mouths": {"closed": "r4c1", "slight": "r4c2", "open": "r4c3", "wide": "r4c4", "o": "r4c5", "smile": "r4c6"},
             "mouth": (226, 226, 15, 11), "mouth_scales": (0.15, 0.45)},
}

if __name__ == "__main__":
    import json
    r = build(CFG, D)
    print(json.dumps({k: r[k] for k in ("body", "arm_scale", "leg_scale", "ground", "origin")}, default=float))
    print(json.dumps({k: v for k, v in r.items() if k.startswith("face") or k == "arm_reg"}, default=float))
