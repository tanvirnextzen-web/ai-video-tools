"""Rig test for Karim chacha's 3/4 rig: tools/layers/q_rig.rigtest (shot / reverse, talk, glances, a gesture)."""
import pathlib, sys

D = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(D.parents[2] / "tools/layers"))
from q_rig import rigtest  # noqa: E402

print(rigtest(D, "karim", front="../karim-rig.toon.json"))
