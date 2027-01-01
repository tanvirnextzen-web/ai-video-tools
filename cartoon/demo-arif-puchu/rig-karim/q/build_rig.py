"""Karim chacha 3/4 (three-quarter) cut-out rig: Gemini's locked 3/4 pieces (assets-library/candidates/
karim-layers 20-22), put together by tools/layers/q_rig.py. Faces the viewer's right.

    python build_rig.py
    npx tsx ../../../packages/cli/src/bin.ts import karim-q-rig.svg --name karimQ -o karim-q-rig.toon.json
    python finish.py

Sheet px at the front sheet's height (745).
"""
import pathlib, sys

D = pathlib.Path(__file__).resolve().parent
CART = D.parents[2]
sys.path.insert(0, str(CART / "tools/layers"))
from q_rig import build  # noqa: E402

CFG = {
    "name": "karim",
    "layers": CART / "assets-library/candidates/karim-layers",
    "slice": D.parent / "build/slice",
    "height": 745,
    "head_k": 1.08, "neck_in": 0.27,
    # his nose runs into the moustache on the head piece: its tip by hand (head piece px)
    "face": {"nose": (283, 286), "eyes_up": 0.13, "eyes_dx": -0.08, "eye_span": 0.37},
    "shoulder": {"y": 0.16, "near": 0.09, "far": 0.14},
}

if __name__ == "__main__":
    import json
    r = build(CFG, D)
    print(json.dumps({k: r[k] for k in ("scale", "size", "ground", "arm_scale", "face_scale", "head_nose")}, default=float))
