"""Rasel 3/4 (three-quarter) cut-out rig: Gemini's locked 3/4 pieces (assets-library/candidates/
rasel-layers 20-22), put together by tools/layers/q_rig.py. Faces the viewer's right.

    python build_rig.py
    npx tsx ../../../packages/cli/src/bin.ts import rasel-q-rig.svg --name raselQ -o rasel-q-rig.toon.json
    python finish.py

Sheet px at the front sheet's height (685).
"""
import pathlib, sys

D = pathlib.Path(__file__).resolve().parent
CART = D.parents[2]
sys.path.insert(0, str(CART / "tools/layers"))
from q_rig import build  # noqa: E402

CFG = {
    "name": "rasel",
    "layers": CART / "assets-library/candidates/rasel-layers",
    "slice": D.parent / "build/slice",
    "height": 685,
    "head_k": 1.22, "neck_in": 0.27,
    "face": {"mouth_dy": -3},
    "shoulder": {"y": 0.16, "near": 0.09, "far": 0.14},
}

if __name__ == "__main__":
    import json
    r = build(CFG, D)
    print(json.dumps({k: r[k] for k in ("scale", "size", "ground", "arm_scale", "face_scale", "head_nose")}, default=float))
