#!/usr/bin/env python3
import json, subprocess
from pathlib import Path
D = Path(__file__).parent
scene = json.loads((D / "scene-final.json").read_text())
tl = json.loads((D / "voice-timeline-final.json").read_text())["lines"]
assert scene["width"] == 1280 and scene["height"] == 720 and scene["duration"] == 70
says = [e for e in scene["script"] if e.get("action") == "say"]
assert len(says) == len(tl) == 16, (len(says), len(tl))
assert all(e["bubble"] is False and e["cues"][-1]["value"] == "X" for e in says)
# no cat reach/grab: puchu never reach action
assert not [e for e in scene["script"] if e.get("actor") == "puchu" and e.get("action") == "reach"]
assert [e for e in scene["script"] if e.get("action") == "reach"]  # arif/rasel hand grip
# shadows for all actors, z under everyone; magnet/spoons front plane
sh = [p for p in scene["props"] if p["id"].startswith("shadow_")]
assert len(sh) == 6 and all(p["z"] == -34 for p in sh)
z = {p["id"]: p["z"] for p in scene["props"]}
assert z["magnet"] == 10 and all(z[f"spoon{i}"] == 9.6 for i in range(1, 6))
# camera hard cuts
cams = [e for e in scene["script"] if e.get("action") == "camera"]
assert len(cams) >= 10 and all(e["duration"] == 0 for e in cams), len(cams)
# speech non-overlap, beat gap between line starts/visual beats
tl_s = sorted(tl, key=lambda t: t["place"])
assert all(a["place"] + a["dur"] <= b["place"] + 0.05 for a, b in zip(tl_s, tl_s[1:]))
out = D / "tan-dilei-ashe-final.mp4"
if out.exists():
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries",
                        "stream=width,height,r_frame_rate,codec_type:format=duration",
                        "-of", "json", str(out)], capture_output=True, text=True)
    d = json.loads(r.stdout)
    v = [s for s in d["streams"] if s["codec_type"] == "video"][0]
    assert (v["width"], v["height"]) == (1280, 720), v
    assert abs(float(d["format"]["duration"]) - 70) < 0.6, d["format"]
    print("final mp4", v, d["format"]["duration"])
print("ALL PASS says", len(says), "cams", len(cams), "shadows", len(sh))
