import json, subprocess, pathlib
D = pathlib.Path(__file__).parent

def probe(f):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                        "-show_entries", "stream=codec_type,width,height,r_frame_rate",
                        "-of", "json", str(f)], capture_output=True, text=True)
    return json.loads(r.stdout)

p = probe(D / "hari-v3-final.mp4"); dur = float(p["format"]["duration"])
v = [s for s in p["streams"] if s["codec_type"] == "video"][0]
assert 71.5 < dur < 72.5, dur
assert (v["width"], v["height"]) == (720, 1280), v
assert [s for s in p["streams"] if s["codec_type"] == "audio"], "no audio"

scene = json.loads((D / "scene-v3.json").read_text())
tl = json.loads((D / "voice-timeline.json").read_text())["lines"]
says = [e for e in scene["script"] if e["action"] == "say"]
assert len(says) == 21 and all(e.get("cues") and e.get("bubble") is False for e in says)
# speaker-locked: voiced say cues byte-identical to timeline, talk only on speaker
voiced = {(t["place"], t["speaker"]): t for t in tl}
for e in says:
    t = voiced.get((e["at"], e["actor"]))
    if t: assert e["cues"] == t["cues"], e
talks = {(e["at"], e["actor"]) for e in scene["script"] if e["action"] == "play" and e.get("clip") == "talk"}
assert talks == {(e["at"], e["actor"]) for e in says}, talks
# 4 no-voice lines still flagged, not faked
assert len(tl) == 17

# hard cuts: >=18 camera keys, every one blend 0 or duration 0; CU zooms present
cams = [e for e in scene["script"] if e["action"] == "camera"]
assert len(cams) >= 18, len(cams)
assert all(e.get("blend", 0) == 0 and e.get("duration", 0) == 0 for e in cams), cams
assert any(e.get("maxZoom", 0) >= 2.4 or e.get("zoom", 0) >= 2 for e in cams)
# hook CU framing == payoff CU framing
hook = next(e for e in cams if e["at"] == 0); payoff = next(e for e in cams if e["at"] == 62.6)
assert payoff["zoom"] >= hook["zoom"] >= 2 and abs(payoff["y"] - hook["y"]) <= 20

tr = scene["tracks"]
# pot never vanishes: x/y keys span whole film, sockets head->step->Ma
assert tr["props.pot.x"][0][0] == 0 and tr["props.pot.x"][-1][0] == 72
assert [55.2, 665] in tr["props.pot.x"] and [55.2, 952] in tr["props.pot.y"]  # step socket
assert any(t == 60.2 and y == 840 for t, y in tr["props.pot.y"])              # Ma socket
assert not any(e["action"] in ("grab", "release") for e in scene["script"])
assert not any(e["action"] == "fx" and e.get("type") == "splash" for e in scene["script"])
# water level strictly drops across spills to near-zero
lvl = [v for _, v in tr["props.water.scale"]]
assert lvl[0] == 1 and lvl[-1] <= 0.05 and all(a >= b for a, b in zip(lvl, lvl[1:]))
# arc drops: 18 spill drops + 1 last drop landing on nose at 66.5
drops = [p["id"] for p in scene["props"] if p["id"].startswith("drop")]
assert len(drops) == 18, drops
assert [66.5, 657] in tr["props.lastdrop.x"] or any(abs(t-66.5) < .01 for t, _ in tr["props.lastdrop.x"])
# per-actor shadows for all 7 + pot step shadow; static band removed
shadows = [p["id"] for p in scene["props"] if p["id"].startswith("shadow_")]
assert len(shadows) == 8, shadows
assert next(l for l in scene["layers"] if l["id"] == "shadow")["art"] == "<g></g>"
# cast stagger: at any sampled second <=3 actors visible (puchu + <=2)
def vis(actor, t):
    keys = tr[f"actors.{actor}.opacity"]; val = keys[0][1]
    for kt, kv in keys:
        if kt <= t: val = kv
    return val > 0.5
actors = [a["id"] for a in scene["actors"]]
for t10 in range(0, 720):
    n = sum(vis(a, t10/10) for a in actors)
    assert n <= 3, (t10/10, n)
# beat gap <=4s (lines + physical beats)
beats = sorted([e["at"] for e in says] + [7,12.3,13,19,25,30.5,33.5,34,40,54.2,55.2,60.2,66.5])
assert beats[0] <= 4 and all(b - a <= 4.01 for a, b in zip(beats, beats[1:])), beats
assert (D / "contact-v3.jpg").exists()
print("ALL PASS", round(dur, 2), "s", v["width"], "x", v["height"],
      "cams", len(cams), "drops", len(drops), "+last", "shadows", len(shadows))
