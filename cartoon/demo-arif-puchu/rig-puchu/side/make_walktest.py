"""Walk test for the Puchu side rig: finishes the imported rig (IK legs, a lateral-sequence walk clip
with its stride, blink, mouth visemes, a tail sway; tools/layers/side_walk.py) and writes
walktest.scene.json: Puchu stands, walks right, stops, meows, turns round and walks back.

    python make_walktest.py
"""
import pathlib, sys

D = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(D.parents[2] / "tools/layers"))
from side_walk import quad_walktest  # noqa: E402

print("ok", quad_walktest(D, "puchu"))
