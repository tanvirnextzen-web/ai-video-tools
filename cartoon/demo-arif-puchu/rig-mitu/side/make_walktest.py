"""Walk test for the Mitu side rig: finishes the imported rig (IK legs, the walk clip with its stride,
flat feet under the frock, blink, mouth visemes; tools/layers/side_walk.py) and writes
walktest.scene.json: she stands, walks right, turns to the camera (hands over to the front rig behind
a quick squash), talks, turns back and walks out left.

    python make_walktest.py
"""
import pathlib, sys

D = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(D.parents[2] / "tools/layers"))
from side_walk import human_walktest  # noqa: E402

CLOTH = {"STEP": 70.0, "LIFT": 16.0, "SWING": 16.0}   # small steps under a frock, feet kept flat
print("ok", human_walktest(D, "mitu", "../mitu-rig.toon.json", D.parents[2] / "assets-library/characters/mitu-front.png",
                           walk=CLOTH, roll=False))
