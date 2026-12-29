"""Rasel side (profile) cut-out rig (NOT locked, candidate): the locked right sheet's head + Gemini's
side pieces (assets-library/candidates/rasel-layers 05-08), built by tools/layers/side_rig.py.

    python build_rig.py
    npx tsx ../../../packages/cli/src/bin.ts import rasel-side-rig.svg --name raselSide -o rasel-side-rig.toon.json
    python make_walktest.py

Sheet px of rasel-right.png (314x681), facing right. Rasel's Gemini arms lie flat (rotated upright
here) and his legs already face right (not mirrored).
"""
import pathlib, sys

D = pathlib.Path(__file__).resolve().parent
CART = D.parents[2]
sys.path.insert(0, str(CART / "tools/layers"))
from side_rig import build  # noqa: E402

CFG = {
    "name": "rasel",
    "sheet": CART / "assets-library/characters/rasel-right.png",
    "layers": CART / "assets-library/candidates/rasel-layers",
    "slice": D / "build/slice",
    "body": {"file": "05-side-body", "part": "r1c1", "place": {"scale": 0.33, "x": 89.7, "y": 217.8}},   # silhouette widths 0.325-0.335 at every row
    # the head: the cap, the hair and the face down to the jaw; the neck is Gemini's
    "head_cut": [(0, 0), (314, 0), (314, 224), (282, 230), (266, 242), (244, 252), (214, 258), (196, 262),
                 (172, 263), (152, 254), (130, 250), (0, 250)],
    "neck": (172, 262),
    "top": 10,
    "arms": {"file": "06-side-arms", "mirror": False, "rotate": 90,
             "reg": {"part": "r1c1", "search": (110, 260, 260, 470), "scales": (0.26, 0.45)},
             "upper": "r1c1", "fore": "r1c2",
             # the sheet's hand hangs loosely curled: the rest hand is Gemini's fist, the flat hand is "open"
             "hands": {"relaxed": ("r1c4", "top"), "open": ("r1c3", "top"), "fist": ("r1c4", "top"), "point": ("r1c5", "top"), "wave": ("r1c6", "bottom", 0)},
             "far": {"upper": "r2c1", "fore": "r2c2", "hands": {"relaxed": ("r2c4", "top"), "open": ("r2c3", "top"), "fist": ("r2c4", "top")}},
             "far_dx": -4, "wrist_y": 482, "hand_scale": 0.19},
    "legs": {"file": "07-side-legs", "mirror": False, "scale": 0.37, "foot_scale": 0.42, "knee": (140, 580), "ankle_y": 628,
             "sock": True, "far_dx": 36,
             "near": {"thigh": "r1c1", "shin": "r1c2", "foot": "r1c3", "toes": "r1c4"},
             "far": {"thigh": "r2c1", "shin": "r2c2", "foot": "r2c3", "toes": "r2c4"}},
    "face": {"file": "08-side-face",
             "eyes": {"open": "r2c1", "half": "r2c2", "closed": "r2c3", "wide": "r2c4"},
             "eye": (257, 155, 24, 30), "eye_scales": (0.18, 0.42),
             "mouths": {"closed": "r4c1", "slight": "r4c2", "open": "r4c3", "wide": "r4c4", "o": "r4c5", "smile": "r4c6"},
             "mouth": (258, 214, 22, 14), "mouth_scales": (0.18, 0.42)},
}

if __name__ == "__main__":
    import json
    r = build(CFG, D)
    print(json.dumps({k: r[k] for k in ("body", "arm_scale", "leg_scale", "ground", "origin")}, default=float))
    print(json.dumps({k: v for k, v in r.items() if k.startswith("face") or k == "arm_reg"}, default=float))
