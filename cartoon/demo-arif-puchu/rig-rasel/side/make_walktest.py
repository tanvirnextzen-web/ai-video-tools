"""Walk test for the Rasel side rig: finishes the imported rig (IK legs, the walk clip with its stride,
level feet, blink, mouth visemes; tools/layers/side_walk.py) and writes walktest.scene.json: he
stands, walks right, turns to the camera (hands over to the front rig behind a quick squash), talks,
turns back and walks out left.

    python make_walktest.py
"""
import pathlib, sys

D = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(D.parents[2] / "tools/layers"))
from side_walk import human_walktest  # noqa: E402

print("ok", human_walktest(D, "rasel", "../rasel-rig.toon.json", D.parents[2] / "assets-library/characters/rasel-front.png",
                            mocap=("walk", "run")))    # (from motion data: assets-library/motion)
