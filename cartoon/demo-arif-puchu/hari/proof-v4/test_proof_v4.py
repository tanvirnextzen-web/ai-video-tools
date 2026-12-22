#!/usr/bin/env python3
"""Proof v4 assertions: grip locks, framing cuts, beat gaps, speaker cues."""
import json, subprocess, sys
from pathlib import Path
D = Path(__file__).parent
s = json.loads((D / "scene-proof-v4.json").read_text())
script = s["script"]
def reaches(actor, chain):
    return [e for e in script if e["action"] == "reach" and e.get("actor") == actor and e["chain"] == chain]
# grip locks: both Puchu paws on pot points, Arif hand on rim, Ma hands on pot
for chain in ("handF", "handB"):
    r = [e for e in reaches("puchu", chain) if e["target"]]
    assert r and r[0]["target"]["prop"] == "pot", chain
assert any(e["target"] and e["target"]["prop"] == "pot" for e in reaches("arif", "handB"))
grab = [e for e in script if e["action"] == "grab" and e["actor"] == "ma"]
assert grab and grab[0]["also"] == ["handB"] and len(grab[0]["fit"]) == 2
for chain in ("handF", "handB"):
    assert any(e["target"] and e["target"]["prop"] == "pot" for e in reaches("ma", chain))
# 4 hard-cut shots, cinematic zooms
cams = [e for e in script if e["action"] == "camera"]
assert len(cams) == 4 and all(e["duration"] == 0 for e in cams), cams
assert [e["zoom"] for e in cams] == [2.0, 1.35, 1.6, 1.45]
# beat gaps <= 4s
beats = sorted({round(e["at"], 2) for e in script if e["action"] in ("say", "reach", "grab", "walkTo", "play")})
gaps = [round(b - a, 2) for a, b in zip(beats, beats[1:])]
assert max(gaps) <= 4.0, gaps
# speaker cues end in X (mouth closed), one speaker at a time
says = sorted([e for e in script if e["action"] == "say"], key=lambda e: e["at"])
for e in says:
    assert e["cues"][-1]["value"] == "X", e["text"]
for a, b in zip(says, says[1:]):
    assert a["at"] + a["duration"] <= b["at"] + 0.01, (a["text"], b["text"])
# contact shadows for every actor
for a in ("puchu", "arif", "mitu", "ma"):
    assert any(p["id"] == f"shadow_{a}" for p in s["props"])
out = D / "proof-v4.mp4"
if out.exists():
    probe = subprocess.run(["ffprobe", "-v", "quiet", "-show_entries",
                            "stream=width,height,r_frame_rate:format=duration",
                            "-of", "json", str(out)], capture_output=True, text=True)
    info = json.loads(probe.stdout)
    st = info["streams"][0]
    assert (st["width"], st["height"]) == (720, 1280), st
    dur = float(info["format"]["duration"])
    assert abs(dur - 18.0) < 0.2, dur
    print(f"ALL PASS {dur:.1f}s 720x1280 grips puchu2+arif1+ma2 cams4 beats{len(beats)} says{len(says)}")
else:
    print("ALL PASS (scene only, video pending)")
