#!/usr/bin/env python3
"""Proof v6 assertions: layer order fixed, everything else = v5."""
import json, subprocess
from pathlib import Path
D = Path(__file__).parent; V5 = D.parent / "proof-v5"
s = json.loads((D / "scene-proof-v6.json").read_text())
old = json.loads((V5 / "scene-proof-v5.json").read_text())

# 1. Diff vs v5 is ONLY the four z values (voice/framing/movement identical)
import copy
a, b = copy.deepcopy(old), copy.deepcopy(s)
for d in (a, b):
    for p in d["props"]:
        p.pop("z", None)
assert a == b, "scene differs from v5 beyond prop z"
z = {p["id"]: p["z"] for p in s["props"]}
za = {x["id"]: x["z"] for x in s["actors"]}

# 2. Pot plane: pad < pot < water < spills < arif/puchu (front of hari)
assert z["pad"] < z["pot"] < z["water"] < z["spill0"] == z["spill1"] == z["spill2"]
assert z["spill0"] < za["arif"] and z["water"] < za["arif"], "water/drops over Arif"
assert z["spill0"] < za["puchu"] and z["water"] < za["puchu"]
# 3. Same plane vs Mitu/Ma as pot itself (pot in front of them, drops too)
assert za["mitu"] < z["pot"] and za["mitu"] < z["spill0"]
assert za["ma"] < z["pot"]
# 4. Ground plane under everyone; nose drop/mark intentionally front
assert z["puddle"] < 0 and all(z[f"shadow_{n}"] < 0 for n in
                               ("puchu", "arif", "mitu", "ma"))
assert z["lastdrop"] > za["puchu"] and z["nosemark"] > za["puchu"]
# 5. v5 logic kept: no cat reach/grab, no talk/idle, 4 hard cuts, says X-end
script = s["script"]
assert not [e for e in script if e.get("actor") == "puchu"
            and e["action"] in ("reach", "grab")]
assert not [e for e in script if e["action"] == "play"
            and e.get("clip") in ("talk", "idle")]
cams = [e for e in script if e["action"] == "camera"]
assert len(cams) == 4 and all(e["duration"] == 0 for e in cams)
says = [e for e in script if e["action"] == "say"]
assert all(e["cues"][-1]["value"] == "X" for e in says)

out = D / "proof-v6.mp4"
if out.exists():
    probe = subprocess.run(["ffprobe", "-v", "quiet", "-show_entries",
                            "stream=width,height:format=duration",
                            "-of", "json", str(out)], capture_output=True, text=True)
    info = json.loads(probe.stdout); st = info["streams"][0]
    assert (st["width"], st["height"]) == (720, 1280), st
    dur = float(info["format"]["duration"]); assert abs(dur - 18.0) < 0.2, dur
    print(f"ALL PASS {dur:.1f}s 720x1280 z water{z['water']} spills{z['spill0']} "
          f"< arif{za['arif']} pot{z['pot']} diff-z-only cat-reach0 cams4 says{len(says)}")
else:
    print("ALL PASS (scene only, video pending)")
