#!/usr/bin/env python3
"""Proof v4 (16s): real grip contact + cinematic framing + natural movement.
Puchu paws reach-IK locked to hari rim points; Arif hand reach to rim;
Ma two-handed carry grab, then reach-locked hands while hari tilts.
Voice: placeholder say cues (timing-ready, voice-first drop-in)."""
import json, copy, math
from pathlib import Path
D = Path(__file__).parent; H = D.parent
base = json.loads((H / "scene-v3.json").read_text())
s = {k: copy.deepcopy(base[k]) for k in
     ("format", "version", "width", "height", "fps", "background", "world", "layers")}
s["duration"] = 16
s["characters"] = {n: f"../{n}.toon.json" for n in ("puchu", "arif", "mitu", "ma")}
s["camera"] = {"x": 340, "y": 845, "zoom": 2.0}
for layer in s["layers"]:
    if layer["id"] == "shadow": layer["art"] = "<g></g>"

s["actors"] = [
    {"id": "puchu", "character": "puchu", "x": 240, "y": 1072, "scale": 1.1, "z": 9},
    {"id": "arif", "character": "arif", "x": 780, "y": 1072, "scale": 1.1, "z": 9},
    {"id": "mitu", "character": "mitu", "x": 720, "y": 1072, "scale": 1.05, "z": 6},
    {"id": "ma", "character": "ma", "x": 685, "y": 1038, "scale": 0.98, "flip": True, "z": 6},
]
pot_art = next(p for p in base["props"] if p["id"] == "pot")["art"]
pad_art = next(p for p in base["props"] if p["id"] == "pad")["art"]
water_art = next(p for p in base["props"] if p["id"] == "water")["art"]
DROP = "<g><path d='M0 -16 Q11 2 8 10 Q4 18 0 18 Q-4 18 -8 10 Q-11 2 0 -16Z' fill='#4db3e8' stroke='#1f7fb8' stroke-width='2'/></g>"
s["props"] = [
    {"id": "pot", "x": 348, "y": 861, "z": 8, "art": pot_art},
    {"id": "pad", "x": 348, "y": 912, "z": 7, "art": pad_art},
    {"id": "water", "x": 348, "y": 822, "z": 9, "art": water_art},
    {"id": "puddle", "x": 470, "y": 1118, "z": -30,
     "art": "<g><ellipse rx='120' ry='24' fill='#7ec8e3' opacity='.8'/><ellipse cx='-20' cy='-4' rx='70' ry='13' fill='#a8dcf2' opacity='.9'/></g>"},
    {"id": "lastdrop", "x": 600, "y": 800, "z": 11, "art": DROP},
    {"id": "nosemark", "x": 652, "y": 934, "z": 11,
     "art": "<g><ellipse rx='13' ry='6' fill='#7ec8e3'/><circle cx='-16' cy='4' r='3.5' fill='#7ec8e3'/><circle cx='15' cy='6' r='3' fill='#7ec8e3'/></g>"},
]
for actor, rx in (("puchu", 88), ("arif", 62), ("mitu", 55), ("ma", 62)):
    s["props"].append({"id": f"shadow_{actor}", "x": 240, "y": 1046 if actor == "ma" else 1078,
                       "z": -34, "art": f"<g><ellipse rx='{rx}' ry='12' fill='#000' opacity='.26'/></g>"})
for i in range(3):
    s["props"].append({"id": f"spill{i}", "x": 560, "y": 825, "z": 10, "art": DROP})

# ---- Puchu path: still -> walk 4.0-8.6 -> sidestep 10.4-11.3 -> still
def puchu_x(t):
    if t < 4: return 240
    if t < 8.6:  # smooth accel-cruise-decel approx (sine ease)
        f = (t - 4) / 4.6; return 240 + 190 * (f - math.sin(2 * math.pi * f) / (2 * math.pi) * 0.6 - 0.0) / 1.0 if False else 240 + 190 * (0.5 - 0.5 * math.cos(math.pi * f)) ** 0.9
    if t < 10.4: return 430
    if t < 11.3:
        f = (t - 10.4) / 0.9; return 430 + 70 * (0.5 - 0.5 * math.cos(math.pi * f))
    return 500

tracks = {}
def tr(ch, keys): tracks[ch] = [[round(t, 3), round(v, 2)] for t, v in keys]
ts = [i / 10 for i in range(161)]
# pot follows head socket with weight dip + step bob (lagged) + wobble
potx, poty, potrot = [], [], []
for t in ts:
    bob = 0
    if 4 < t < 8.6: bob = -5 * abs(math.sin(math.pi * (t - 4) / 0.46))  # step bob
    dip = 10 * math.exp(-((t - 1.5) ** 2) / 0.08) - 4 * math.exp(-((t - 2.1) ** 2) / 0.05)
    potx.append((t, puchu_x(t) + 88))
    poty.append((t, 861 + bob + dip))
    wob = 0
    if 0.7 < t < 4: wob = 7 * math.exp(-(t - 0.9) * 1.6) * math.sin((t - 0.9) * 9)
    if 4 < t < 7.6: wob = 5.5 * math.sin((t - 4) * 6.8 - 0.7)          # lag opposite steps
    if 7.6 <= t < 9: wob = 1.6 * math.sin((t - 7.6) * 6.8) * math.exp(-(t - 7.6))  # Arif steadies
    if 10.4 < t < 12: wob = 8 * math.exp(-(t - 10.6) * 2.2) * math.sin((t - 10.6) * 10)
    potrot.append((t, wob))
# after Ma release-keep (14.0) pot track tilts for payoff
potx = [k for k in potx if k[0] <= 12.2] + [(14.0, 588), (16, 588)]
poty = [k for k in poty if k[0] <= 12.2] + [(14.0, 861), (16, 861)]
potrot = [k for k in potrot if k[0] <= 12.2] + [(14.0, 0), (14.7, -24), (15.3, -28), (15.8, -10), (16, 0)]
tr("props.pot.x", potx); tr("props.pot.y", poty); tr("props.pot.rotation", potrot)
tr("props.pad.x", [(t, puchu_x(t) + 88) for t in ts])
tr("props.pad.y", [(t, 912 + (6 * math.exp(-((t - 1.5) ** 2) / 0.08))) for t in ts if t <= 12.3] + [(12.7, 1010), (13.0, 1058), (13.25, 1046), (13.5, 1058), (16, 1058)])
tr("props.pad.scale", [(0, 1), (1.3, 1), (1.55, 0.9), (2.2, 1), (16, 1)])
tr("props.water.x", [(t, puchu_x(t) + 88) for t in ts if t <= 12.2] + [(12.3, 588), (16, 588)])
tr("props.water.y", [(t, 822) for t in ts])
tr("props.water.scale", [(0, 0.85), (11.2, 0.85), (11.6, 0.55), (16, 0.55)])
tr("props.water.opacity", [(0, 1), (12.2, 1), (12.35, 0), (16, 0)])
tr("props.puddle.scale", [(0, 0.5), (11.3, 0.5), (12, 0.85), (16, 0.85)])
# spill drops at sidestep, arc opposite tilt
for i in range(3):
    t0, dur = 10.85 + i * 0.13, 0.55
    sx, sy, ex, ey = 575, 825, 660 + i * 36, 1062
    kx = [(t0 + dur * k / 5, sx + (ex - sx) * k / 5) for k in range(6)]
    ky = [(t0 + dur * k / 5, sy + (ey - sy) * (k / 5) ** 2 - 70 * 4 * (k / 5) * (1 - k / 5)) for k in range(6)]
    tr(f"props.spill{i}.x", [(0, sx)] + kx + [(16, ex)])
    tr(f"props.spill{i}.y", [(0, sy)] + ky + [(16, ey)])
    tr(f"props.spill{i}.opacity", [(0, 0), (t0 - 0.01, 0), (t0, 1), (t0 + dur, 1), (t0 + dur + 0.02, 0), (16, 0)])
# last drop rim -> Puchu nose (652,924)
kx = [(14.9 + 0.55 * k / 6, 600 + 52 * k / 6) for k in range(7)]
ky = [(14.9 + 0.55 * k / 6, 805 + 119 * (k / 6) ** 2 - 20 * 4 * (k / 6) * (1 - k / 6)) for k in range(7)]
tr("props.lastdrop.x", [(0, 600)] + kx + [(16, 652)])
tr("props.lastdrop.y", [(0, 805)] + ky + [(16, 924)])
tr("props.lastdrop.scale", [(0, 1.25), (16, 1.25)])
tr("props.lastdrop.opacity", [(0, 0), (14.89, 0), (14.9, 1), (15.45, 1), (15.5, 0), (16, 0)])
tr("props.nosemark.opacity", [(0, 0), (15.45, 0), (15.52, 1), (16, 1)])
# shadows + visibility
SH = {"puchu": [(t, puchu_x(t)) for t in ts],
      "arif": [(0, 780), (5, 780), (6.8, 565), (8.8, 565), (9.6, 820), (16, 820)],
      "mitu": [(0, 720), (9, 720), (9.8, 640), (16, 640)],
      "ma": [(0, 685), (16, 685)]}
VIS = {"puchu": [(0, 1), (16, 1)], "arif": [(0, 0), (4.95, 0), (5, 1), (9.55, 1), (9.6, 0), (16, 0)],
       "mitu": [(0, 0), (8.95, 0), (9, 1), (12, 1), (12.05, 0), (16, 0)],
       "ma": [(0, 0), (11.95, 0), (12, 1), (16, 1)]}
for a in SH:
    tr(f"props.shadow_{a}.x", SH[a]); tr(f"props.shadow_{a}.opacity", VIS[a])
    tr(f"actors.{a}.opacity", VIS[a])
s["tracks"] = tracks

# ---- script
def say(at, actor, text):
    src = next(e for e in base["script"] if e["action"] == "say" and e["actor"] == actor and e["text"] == text)
    return {"at": at, "actor": actor, "action": "say", "text": text,
            "duration": src["duration"], "bubble": False, "cues": copy.deepcopy(src["cues"])}
def cam(at, x, y, z): return {"at": at, "action": "camera", "x": x, "y": y, "zoom": z, "duration": 0}
def play(at, actor, clip, dur, **kw): return {"at": at, "actor": actor, "action": "play", "clip": clip, "duration": dur, **kw}
def reach(at, actor, chain, target, dur=0.55):
    return {"at": at, "actor": actor, "action": "reach", "chain": chain, "target": target, "duration": dur}
RIM_L, RIM_R = {"prop": "pot", "point": [-48, -12]}, {"prop": "pot", "point": [56, 30]}
script = [
    cam(0, 340, 845, 2.0),                       # S1 MS-CU thirds, eyes upper-third
    play(0, "puchu", "idle", 4, layer=-1),
    {"at": 0.3, "actor": "puchu", "action": "pose", "control": "emotion", "value": "surprised", "duration": 0.3},
    reach(0.7, "puchu", "handF", RIM_R),          # paw locks on rim
    reach(0.85, "puchu", "handB", RIM_L),         # second paw locks
    say(1.5, "puchu", "ধরলাম তো!"),
    play(1.5, "puchu", "talk", 1.0, layer=1),
    cam(4.0, 470, 795, 1.35),                     # S2 tracking MS, lead room right
    {"at": 4.0, "actor": "puchu", "action": "walkTo", "x": 430, "duration": 4.6},
    say(5.4, "puchu", "আস্তে, আস্তে!"),
    {"at": 5.0, "actor": "arif", "action": "walkTo", "x": 565, "duration": 1.8},
    play(6.9, "arif", "idle", 2.2, layer=-1),
    reach(7.0, "arif", "handB", {"prop": "pot", "point": [42, -24]}, 0.6),      # Arif hand grips rim, steadies
    say(7.8, "arif", "ধরে রেখেছি!"),
    play(7.8, "arif", "talk", 0.8, layer=1),
    reach(8.8, "arif", "handB", None, 0.4),
    {"at": 8.8, "actor": "arif", "action": "walkTo", "x": 820, "duration": 0.8},
    cam(9.0, 520, 825, 1.6),                      # S3 Mitu warning MS
    {"at": 9.0, "actor": "mitu", "action": "walkTo", "x": 640, "duration": 0.8},
    play(9.8, "mitu", "point", 1.0),
    say(9.9, "mitu", "ডান দিকে!") if any(e["action"] == "say" and e["text"] == "ডান দিকে!" for e in base["script"]) else play(9.9, "mitu", "talk", 0.8, layer=1),
    play(10.6, "mitu", "dodge", 1.4),
    {"at": 10.25, "actor": "puchu", "action": "pose", "control": "emotion", "value": "surprised", "duration": 0.25},
    {"at": 10.4, "actor": "puchu", "action": "walkTo", "x": 500, "duration": 0.9, "clip": "trot"},
    cam(12.0, 540, 825, 1.45),                     # S4 payoff CU Ma+Puchu
    play(12.0, "ma", "carry", 4.0, layer=1),
    {"at": 12.3, "actor": "ma", "action": "grab", "prop": "pot", "anchor": "hand",
     "also": ["handB"], "fit": [{"point": [-45, 5], "anchor": "hand"}, {"point": [45, 5], "anchor": "handB"}]},
    reach(12.35, "puchu", "handF", None, 0.45),   # paws let go as Ma takes weight
    reach(12.45, "puchu", "handB", None, 0.45),
    {"at": 14.0, "actor": "ma", "action": "release", "prop": "pot", "keep": True},
    reach(14.0, "ma", "handF", {"prop": "pot", "point": [-45, 5]}, 0.3),
    reach(14.0, "ma", "handB", {"prop": "pot", "point": [45, 5]}, 0.3),
    {"at": 15.45, "actor": "puchu", "action": "pose", "control": "emotion", "value": "surprised", "duration": 0.25},
    {"at": 15.45, "actor": "puchu", "action": "fx", "type": "surprise", "anchor": "head", "duration": 0.5, "scale": 0.7},
    say(15.0, "ma", "ধরলাম তো!"),
]
# camera track for S2 tracking (lead room: centre ahead of Puchu)
tracks["camera.x"] = [[0, 340], [3.99, 340], [4.0, 470], [8.6, 640], [8.99, 640], [9.0, 520], [11.99, 520], [12.0, 540], [16, 540]]
tracks["camera.y"] = [[0, 845], [3.99, 845], [4.0, 795], [8.99, 795], [9.0, 825], [11.99, 825], [12.0, 825], [16, 825]]
tracks["camera.zoom"] = [[0, 2.0], [3.99, 2.0], [4.0, 1.35], [8.99, 1.35], [9.0, 1.6], [11.99, 1.6], [12.0, 1.45], [16, 1.45]]
s["script"] = sorted(script, key=lambda e: e["at"])
(D / "scene-proof-v4.json").write_text(json.dumps(s, ensure_ascii=False))
print("scene-proof-v4.json script", len(s["script"]), "props", len(s["props"]))
