#!/usr/bin/env python3
"""Proof v5: Puchu balances hari ON HEAD. No cat paw reach/grab/hover ever.
Balance = head/neck micro-corrections counter to pot tilt + body sway +
tail counterbalance + ear reaction + eyes up (lookAt pot) + careful sneak steps.
Every movement has a story cause (audit in README). Derived from v4 scene;
voice/lip-sync/subtitle/framing kept, camera raised to cut foreground ground."""
import json, copy, math
from pathlib import Path
D = Path(__file__).parent; V4 = D.parent / "proof-v4"
s = json.loads((V4 / "scene-proof-v4.json").read_text())

# --- script: strip logicless / irrelevant movement
out = []
for e in s["script"]:
    a, actor = e["action"], e.get("actor")
    if actor == "puchu" and a in ("reach", "grab"):
        continue  # cat NEVER raises paws to pot
    if a == "play" and e.get("clip") == "talk":
        continue  # mouth cues carry speech; no decorative arm/head flailing
    if a == "play" and e.get("clip") == "idle":
        continue  # no idle sway; stillness + breathing/blink only
    e = copy.deepcopy(e)
    if actor == "puchu" and a == "walkTo" and e["at"] == 4.0:
        e["clip"] = "sneak"          # careful slow steps under load
    if actor == "puchu" and a == "walkTo" and e.get("clip") == "trot":
        e["clip"] = "walk"           # sidestep away from Mitu, no trot bounce
    if actor == "mitu" and a == "play" and e.get("clip") == "point":
        e["duration"] = 0.75         # warn, then duck (cause), no held pose
    out.append(e)
# eyes up at pot while balancing; release gaze when Ma takes it, look at Ma
out.append({"at": 0.0, "actor": "puchu", "action": "lookAt", "target": "pot"})
out.append({"at": 12.3, "actor": "puchu", "action": "lookAt", "target": "ma"})
out.append({"at": 5.3, "actor": "arif", "action": "face", "direction": "left"})  # walk in facing travel
out.append({"at": 8.8, "actor": "arif", "action": "face", "direction": "right"})  # exit facing travel
s["script"] = sorted(out, key=lambda e: e["at"])

# --- balance tracks counter to pot tilt (from v4 pot rotation keys)
rot = s["tracks"]["props.pot.rotation"]
def tilt(t):
    if t <= rot[0][0]: return rot[0][1]
    for (t0, v0), (t1, v1) in zip(rot, rot[1:]):
        if t0 <= t <= t1:
            f = 0 if t1 == t0 else (t - t0) / (t1 - t0)
            return v0 + (v1 - v0) * f
    return rot[-1][1]

ts = [i / 10 for i in range(181)]
def bal(t):
    """Counter-rotation while pot is on head (0-12.3); settle to 0 after."""
    if t > 12.3:
        return tilt(12.3) * max(0.0, 1 - (t - 12.3) / 0.7)
    return tilt(t)

# head/neck correct opposite tilt; body sways opposite; tail counterbalances
# (larger, lagged); ears react to tilt changes. Amplitudes small = micro.
s["tracks"]["actors.puchu.bones.head.rotation"] = [
    [t, round(-0.55 * bal(t), 2)] for t in ts]
s["tracks"]["actors.puchu.bones.neck.rotation"] = [
    [t, round(-0.35 * bal(t), 2)] for t in ts]
s["tracks"]["actors.puchu.bones.body.rotation"] = [
    [t, round(-0.30 * bal(t), 2)] for t in ts]
s["tracks"]["actors.puchu.bones.tail1.rotation"] = [
    [t, round(1.6 * bal(max(0.0, t - 0.18)), 2)] for t in ts]
for ear in ("earF", "earB"):
    s["tracks"][f"actors.puchu.bones.{ear}.rotation"] = [
        [t, round(-0.8 * bal(t), 2)] for t in ts]

# --- pot sits ON head: shift socket +20x/-35y (was on neck behind ears)
for prop in s["props"]:
    if prop["id"] in ("pot", "pad", "water"):
        prop["x"] += 20; prop["y"] -= 35
def shift(ch, dx, dy, tmax):
    s["tracks"][ch] = [[t, v + (dx if ch.endswith(".x") else dy)] if t <= tmax else [t, v]
                       for t, v in s["tracks"][ch]]
shift("props.pot.x", 20, 0, 12.2); shift("props.pot.y", 0, -35, 12.2)
shift("props.pad.x", 20, 0, 18);   shift("props.pad.y", 0, -35, 12.3)
shift("props.water.x", 20, 0, 12.2); shift("props.water.y", 0, -35, 18)
for i in range(3):
    shift(f"props.spill{i}.x", 20, 0, 18); shift(f"props.spill{i}.y", 0, -35, 18)
# Arif grip with FRONT hand so contact is visible; entry delayed to avoid half-crop
for e in s["script"]:
    if e.get("actor") == "arif" and e["action"] == "reach":
        e["chain"] = "handF"
        if e.get("target"): e["target"] = {"prop": "pot", "point": [-54, -16]}
    if e.get("actor") == "arif" and e["action"] == "walkTo" and e["at"] == 5.0:
        e["at"] = 5.3; e["duration"] = 1.5
s["script"] = sorted(s["script"], key=lambda e: e["at"])
s["tracks"]["actors.arif.opacity"] = [[0,0],[5.25,0],[5.3,1],[9.55,1],[9.6,0],[18,0]]
s["tracks"]["props.shadow_arif.opacity"] = s["tracks"]["actors.arif.opacity"]
s["tracks"]["props.shadow_arif.x"] = [[0,780],[5.3,780],[6.8,565],[8.8,565],[9.6,820],[18,820]]

# --- framing: proper cinematic shots, less foreground ground, no edge crops
SHOTS = {0.0: (310, 905, 1.75), 4.0: (430, 860, 1.35),
         9.0: (565, 890, 1.55), 12.0: (525, 890, 1.45)}
for e in s["script"]:
    if e["action"] == "camera" and e["at"] in SHOTS:
        e["x"], e["y"], e["zoom"] = SHOTS[e["at"]]
s["camera"] = {"x": 310, "y": 905, "zoom": 1.75}
s["tracks"]["camera.x"] = [[0,310],[3.99,310],[4.0,430],[8.6,655],[8.99,655],[9.0,565],[11.99,565],[12.0,525],[18,525]]
s["tracks"]["camera.y"] = [[0,905],[3.99,905],[4.0,860],[8.99,860],[9.0,890],[18,890]]
s["tracks"]["camera.zoom"] = [[0,1.75],[3.99,1.75],[4.0,1.35],[8.99,1.35],[9.0,1.55],[11.99,1.55],[12.0,1.45],[18,1.45]]

(D / "scene-proof-v5.json").write_text(json.dumps(s, ensure_ascii=False))
print("scene-proof-v5.json script", len(s["script"]),
      "cat reach", sum(1 for e in s["script"] if e.get("actor") == "puchu" and e["action"] in ("reach", "grab")))
