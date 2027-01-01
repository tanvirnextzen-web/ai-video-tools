"""Finish the imported Karim chacha 3/4 rig: controls and behaviours (tools/layers/q_rig.finish)."""
import pathlib, sys

D = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(D.parents[2] / "tools/layers"))
from q_rig import finish  # noqa: E402

finish(D / "karim-q-rig.toon.json")
print("ok")
