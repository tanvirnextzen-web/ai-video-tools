"""Rahim Dadu side (profile) cut-out rig (NOT locked, candidate): the locked left sheet's head (beard
and glasses; the left sheet faces right) + Gemini's side pieces (assets-library/candidates/
rahim-dadu-layers 05-08), built by tools/layers/side_rig.py. The legs are cloth legs under the
lungi; the near arm is bent forward at rest, its hand gripping the cane (06 r3c1 and r4c1) as in
the sheet.

    python build_rig.py
    npx tsx ../../../packages/cli/src/bin.ts import rahim-side-rig.svg --name rahimSide -o rahim-side-rig.toon.json
    python make_walktest.py

Sheet px of rahim-dadu-left.png (287x706): the left sheet is the one facing right.
"""
import pathlib, sys

D = pathlib.Path(__file__).resolve().parent
CART = D.parents[2]
sys.path.insert(0, str(CART / "tools/layers"))
from side_rig import build  # noqa: E402

CFG = {
    "name": "rahim",
    "sheet": CART / "assets-library/characters/rahim-dadu-left.png",
    "layers": CART / "assets-library/candidates/rahim-dadu-layers",
    "slice": D / "build/slice",
    # placed by silhouette overlap with the kurta and lungi (the edge registration scores only 0.26)
    "body": {"file": "05-side-body", "part": "r1c1", "mirror": False, "place": {"scale": 0.412, "x": 4, "y": 126}},
    # the head: the bald crown, the white hair, glasses and the beard down to its tip
    "head_cut": [(0, 0), (287, 0), (287, 216), (205, 218), (178, 219), (150, 208), (132, 196), (118, 178),
                 (95, 170), (55, 170), (0, 162)],
    "neck": (128, 190),
    "top": 8,
    "arms": {"file": "06-side-arms", "mirror": False, "rotate": "auto",
             "scale": 0.5, "shoulder": (82, 236),      # measured: the sleeve's width and the shoulder seam
             "upper": "r1c1", "fore": "r1c2",
             "hands": {"cane": ("r3c1", "top"), "relaxed": ("r1c3", "top"), "open": ("r1c3", "top"), "fist": ("r1c4", "top"),
                       "point": ("r1c5", "top"), "wave": ("r1c6", "bottom", 0)},
             "far": {"upper": "r2c1", "fore": "r2c2", "hands": {"relaxed": ("r2c3", "top"), "open": ("r2c3", "top"), "fist": ("r2c4", "top")}},
             "far_dx": -10,
             "bend": {"N": 55},                        # the forearm forward, as the sheet holds the cane
             "props": [{"name": "cane", "part": "r4c1", "hand": "N", "off": (30, 0), "top": 0.08}]},
    "legs": {"cloth": True, "file": "07-side-legs", "mirror": False, "scale": 0.55,
             "hip": (78, 480), "knee_y": 600, "ankle_y": 690, "far_dx": 30,
             "near": {"leg": "r2c1"}, "far": {"leg": "r2c3"}},
    "face": {"file": "08-side-face", "mirror": False,
             "eyes": {"open": "r2c1", "half": "r2c2", "closed": "r2c3", "wide": "r2c4"},
             "eye": (172, 105, 13, 13), "eye_scales": (0.07, 0.35),
             "mouths": {"closed": "r4c1", "slight": "r4c2", "open": "r4c3", "wide": "r4c4", "o": "r4c5", "smile": "r4c6"},
             "mouth": (185, 160, 16, 10), "mouth_scales": (0.06, 0.3)},
}

if __name__ == "__main__":
    import json
    r = build(CFG, D)
    print(json.dumps({k: r[k] for k in ("body", "arm_scale", "leg_scale", "ground", "origin", "props")}, default=float))
    print(json.dumps({k: v for k, v in r.items() if k.startswith("face") or k == "arm_reg"}, default=float))
