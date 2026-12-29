"""Walk test for the Bhulu side rig (tools/layers/side_walk.py): Bhulu stands, trots right, barks,
turns round and walks back. No blink (no side eye pieces yet).

    python make_walktest.py
"""
import pathlib, sys

D = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(D.parents[2] / "tools/layers"))
from side_walk import quad_walktest  # noqa: E402

DOG = {"X": "rest", "A": "closed", "B": "bark", "C": "bark", "D": "bark", "E": "bark", "F": "closed", "G": "closed", "H": "tongue"}
print("ok", quad_walktest(D, "bhulu", walk={"T": 0.72, "STEP": 60.0}, visemes=DOG, tail_sway=10.0))
