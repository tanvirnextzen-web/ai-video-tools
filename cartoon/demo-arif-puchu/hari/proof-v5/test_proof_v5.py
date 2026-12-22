#!/usr/bin/env python3
"""Proof v5 assertions: cat paws NEVER raised to pot; balance logic; audit."""
import json, subprocess
from pathlib import Path
D = Path(__file__).parent
s = json.loads((D / "scene-proof-v5.json").read_text())
script = s["script"]

# 1. No cat reach/grab at any time (Tanvir 16:43: logicless paw-up removed)
cat_bad = [e for e in script if e.get("actor") == "puchu"
           and e["action"] in ("reach", "grab")]
assert not cat_bad, cat_bad
# 2. No decorative talk/idle clips for anyone
assert not [e for e in script if e["action"] == "play"
            and e.get("clip") in ("talk", "idle")]
# 3. Puchu locomotion is quadruped ground clips only
puchu_walks = [e for e in script if e.get("actor") == "puchu"
               and e["action"] == "walkTo"]
assert [e.get("clip", "walk") for e in puchu_walks] == ["sneak", "walk"], puchu_walks
# 4. Balance tracks exist and counter pot tilt (opposite sign at peak wobble)
for ch in ("head", "neck", "body", "tail1", "earF", "earB"):
    assert f"actors.puchu.bones.{ch}.rotation" in s["tracks"], ch
rot = dict(s["tracks"]["props.pot.rotation"])
head = dict(s["tracks"]["actors.puchu.bones.head.rotation"])
peak_t = max((t for t in rot if t <= 12.2), key=lambda t: abs(rot[t]))
assert rot[peak_t] * head[peak_t] < 0, (peak_t, rot[peak_t], head[peak_t])
# 5. Eyes up at pot while balancing, then at Ma
looks = [(e["at"], e["target"]) for e in script
         if e["action"] == "lookAt" and e.get("actor") == "puchu"]
assert looks == [(0.0, "pot"), (12.3, "ma")], looks
# 6. Human grips only with cause: Arif rim steady, Ma two-hand lift
arif_reach = [e for e in script if e.get("actor") == "arif" and e["action"] == "reach"]
assert any(e["target"] and e["target"]["prop"] == "pot" for e in arif_reach)
assert any(e["target"] is None for e in arif_reach)  # releases
grab = [e for e in script if e["action"] == "grab" and e["actor"] == "ma"]
assert grab and len(grab[0]["fit"]) == 2
# 7. Mitu warn+duck only
mitu_clips = [e["clip"] for e in script if e.get("actor") == "mitu"
              and e["action"] == "play"]
assert mitu_clips == ["point", "dodge"], mitu_clips
# 8. Speaker cues end X, no overlap; 4 hard cuts
says = sorted([e for e in script if e["action"] == "say"], key=lambda e: e["at"])
assert all(e["cues"][-1]["value"] == "X" for e in says)
assert all(a["at"] + a["duration"] <= b["at"] + 0.01
           for a, b in zip(says, says[1:]))
cams = [e for e in script if e["action"] == "camera"]
assert len(cams) == 4 and all(e["duration"] == 0 for e in cams)

out = D / "proof-v5.mp4"
if out.exists():
    probe = subprocess.run(["ffprobe", "-v", "quiet", "-show_entries",
                            "stream=width,height,r_frame_rate:format=duration",
                            "-of", "json", str(out)], capture_output=True, text=True)
    info = json.loads(probe.stdout); st = info["streams"][0]
    assert (st["width"], st["height"]) == (720, 1280), st
    dur = float(info["format"]["duration"]); assert abs(dur - 18.0) < 0.2, dur
    print(f"ALL PASS {dur:.1f}s 720x1280 cat-reach0 balance-tracks6 "
          f"cams4 says{len(says)} peak-tilt@{peak_t}s head-counter{head[peak_t]}")
else:
    print("ALL PASS (scene only, video pending)")
