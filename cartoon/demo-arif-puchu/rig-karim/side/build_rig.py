"""Karim side (profile) cut-out rig (NOT locked, candidate): the locked right sheet's head and gamchha
+ Gemini's right-side pieces (assets-library/candidates/karim-layers 11-14, with 07's shin+foot
pieces), built by tools/layers/side_rig.py. The legs are cloth legs under the lungi.

    python build_rig.py
    npx tsx ../../../packages/cli/src/bin.ts import karim-side-rig.svg --name karimSide -o karim-side-rig.toon.json
    python make_walktest.py

Sheet px of karim-chacha-right.png (278x739), facing right.
"""
import pathlib, sys

D = pathlib.Path(__file__).resolve().parent
CART = D.parents[2]
sys.path.insert(0, str(CART / "tools/layers"))
from side_rig import build  # noqa: E402

CFG = {
    "name": "karim",
    "sheet": CART / "assets-library/characters/karim-chacha-right.png",
    "layers": CART / "assets-library/candidates/karim-layers",
    "slice": D / "build/slice",
    "body": {"file": "11-right-body", "part": "r1c1", "mirror": False, "search": (0, 150, 278, 739), "scales": (0.2, 0.7),
             # the search's result (NCC 0.649), kept so a rebuild needs no 6 GB search; drop it to search again
             "place": {"scale": 0.42294906153320405, "x": 48, "y": 150}},
    # the head: hair, face and moustache down to the jaw; the neck is Gemini's
    "head_cut": [(0, 0), (278, 0), (278, 186), (240, 205), (215, 222), (195, 226), (178, 218), (160, 200),
                 (140, 190), (100, 186), (0, 186)],
    "neck": (165, 205),
    "top": 8,
    # the gamchha over the shoulders (the locked sheet's own pixels): the back drape and the front end
    # (two pieces, each swinging from where it lies over the shoulder: the back drape and the front end)
    "overlays": [{"name": "gamchha_back", "keep": "red", "swing": ((90, 205), (45, 435)),
                  "poly": [(10, 180), (130, 180), (130, 230), (95, 230), (95, 445), (10, 445)]},
                 {"name": "gamchha_front", "keep": "red", "swing": ((212, 240), (262, 430)),
                  "poly": [(140, 180), (175, 180), (175, 215), (215, 225), (272, 235), (272, 440), (195, 440),
                           (195, 300), (140, 230)]}],
    "arms": {"file": "12-right-arms", "mirror": False, "rotate": "auto",
             "reg": {"part": "r1c1", "search": (45, 270, 185, 470), "scales": (0.2, 0.45)},
             "upper": "r1c1", "fore": "r1c2",
             "hands": {"relaxed": ("r1c4", "top"), "open": ("r1c3", "top"), "fist": ("r1c4", "top"), "point": ("r1c5", "top"), "wave": ("r1c6", "bottom", 0)},
             "far": {"upper": "r2c1", "fore": "r2c2", "hands": {"relaxed": ("r2c4", "top"), "open": ("r2c3", "top"), "fist": ("r2c4", "top")}},
             "far_dx": 12, "wrist_y": 548},
    "legs": {"cloth": True, "file": "07-side-legs", "scale": 0.4,
             "hip": (130, 500), "knee_y": 620, "ankle_y": 716, "far_dx": 22,
             "near": {"leg": "r2c1"}, "far": {"leg": "r2c3"}},
    "face": {"file": "14-right-face", "mirror": False,
             "eyes": {"open": "r2c1", "half": "r2c2", "closed": "r2c3", "wide": "r2c4"},
             "eye": (217, 112, 13, 15), "eye_scales": (0.12, 0.45),
             "mouths": {"closed": "r4c1", "slight": "r4c2", "open": "r4c3", "wide": "r4c4", "o": "r4c5", "smile": "r4c6"},
             "mouth": (233, 180, 14, 8), "mouth_scales": (0.12, 0.45)},
}

if __name__ == "__main__":
    import json
    r = build(CFG, D)
    print(json.dumps({k: r[k] for k in ("body", "arm_scale", "leg_scale", "ground", "origin")}, default=float))
    print(json.dumps({k: v for k, v in r.items() if k.startswith("face") or k == "arm_reg"}, default=float))
