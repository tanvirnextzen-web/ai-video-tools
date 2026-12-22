import json, subprocess, pathlib
D = pathlib.Path(__file__).parent

def probe(f):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                        "-show_entries", "stream=codec_type,width,height,r_frame_rate",
                        "-of", "json", str(f)], capture_output=True, text=True)
    return json.loads(r.stdout)

p = probe(D / "hari-v2-final.mp4"); dur = float(p["format"]["duration"])
v = [s for s in p["streams"] if s["codec_type"] == "video"][0]
a = [s for s in p["streams"] if s["codec_type"] == "audio"]
assert 71.5 < dur < 72.5, dur
assert (v["width"], v["height"]) == (720, 1280), v
assert a, "no audio"

tl = json.loads((D / "voice-timeline.json").read_text())["lines"]
assert len(tl) == 17, len(tl)
# line order = scene beat order, every voiced line whisper-verified words present
assert [t["place"] for t in tl] == sorted(t["place"] for t in tl)
assert all(t["whisper_words"] for t in tl), [t for t in tl if not t["whisper_words"]]
assert all(t["timing"].startswith("whisper-warp") for t in tl)
# subtitle window == speech window, no overlap with next line
for x, y in zip(tl, tl[1:]):
    assert x["place"] + x["dur"] <= y["place"] + 0.01, (x, y)
# viseme cues: start at 0, end with X rest, only speaker shapes A-H/X
for t in tl:
    cues = t["cues"]
    assert cues[0]["start"] <= 0.1 and cues[-1]["value"] == "X", t
    assert all(c["value"] in "ABCDEFGHX" for c in cues), t
    assert any(c["value"] not in "AX" for c in cues), ("mouth never opens", t)

scene = json.loads((D / "scene-v2.json").read_text())
says = [e for e in scene["script"] if e.get("action") == "say"]
assert len(says) == 21 and all(e.get("cues") for e in says)
assert (D / "contact-v2.jpg").exists()
print("ALL PASS", round(dur, 2), "s", v["width"], "x", v["height"],
      "voiced", len(tl), "say", len(says))
