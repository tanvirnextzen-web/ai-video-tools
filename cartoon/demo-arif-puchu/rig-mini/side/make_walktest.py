"""Hop test for the Mini side rig (tools/layers/side_walk.py): Mini sits, hops right, nibbles,
turns round and hops back. The hind feet push together (the folded front paws ride in the body drawing); no blink (no side
eye pieces yet).

    python make_walktest.py
"""
import pathlib, sys

D = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(D.parents[2] / "tools/layers"))
from side_walk import quad_walktest  # noqa: E402

RABBIT = {"X": "rest", "A": "closed", "B": "open", "C": "open", "D": "open", "E": "open", "F": "nibble", "G": "closed", "H": "nibble"}
HOP = {"T": 0.6, "STANCE": 0.45, "STEP": 60.0, "LIFT": {"f": 14.0, "b": 26.0}, "HOP": 26.0,
       "PHASE": {"bN": 0.0, "bF": 0.04}}
print("ok", quad_walktest(D, "mini", walk=HOP, visemes=RABBIT, tail_sway=3.0, SC=0.7))
