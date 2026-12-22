#!/usr/bin/env python3
"""scene-v3 from scene-v2: hard-cut staging, staggered cast, pot sockets
(head->step->Ma tilt, track-driven, never vanishes), arc drops opposite tilt,
water level drop, per-actor contact shadows, growing puddle/splash marks.
Voice timings/cues unchanged (speaker-locked)."""
import json, copy
from pathlib import Path
D = Path(__file__).parent
s = json.loads((D / "scene-v2.json").read_text())
s["camera"] = {"x": 305, "y": 855, "zoom": 2.0}
for a in s["actors"]:
    if a["id"] == "ma": a["x"] = 705

# --- drop old camera / fx splash / grab / release / old walk+gesture staging
keep_actions = {"say", "pose"}
script = [e for e in s["script"] if e["action"] in keep_actions
          or (e["action"] == "play" and (e.get("layer") == -1 or e.get("clip") == "talk"))
          or e["action"] == "impulse"]
# puchu walk path unchanged
script += [dict(e, x=505) if e.get("x") == 545 else e
           for e in s["script"] if e["action"] == "walkTo" and e["actor"] == "puchu"]
def add(*evs): script.extend(evs)
def walk(at, actor, x, dur): return {"at": at, "actor": actor, "action": "walkTo", "x": x, "duration": dur}
def play(at, actor, clip, dur): return {"at": at, "actor": actor, "action": "play", "clip": clip, "duration": dur}

# --- staggered entrances/exits (max 2-3 prominent; others hidden/offscreen)
add(play(3, "karim", "point", 2), play(45, "karim", "shrug", 2), play(57, "karim", "shrug", 1.6))
add(walk(8.4, "arif", 250, 1.2), play(12, "arif", "dribble", 1.2), walk(13.8, "arif", -220, 2.2),
    walk(35.2, "arif", 360, 1.6), play(35.4, "arif", "hold", 2.4), walk(40.8, "arif", -220, 2.6))
add(walk(14.6, "rasel", 430, 1.6), play(14.8, "rasel", "cheer", 2.4), walk(17.6, "rasel", 940, 2.0),
    walk(38.2, "rasel", 620, 1.2), play(39.6, "rasel", "scared", 1.8), walk(41.2, "rasel", 940, 2.0))
add(walk(20.6, "mitu", 570, 1.6), play(24, "mitu", "dodge", 1.8), walk(26.2, "mitu", 940, 2.0),
    walk(50.4, "mitu", 430, 1.4), play(51, "mitu", "point", 2))
add(walk(29.4, "bhulu", 300, 1.8), play(30.5, "bhulu", "bark", 2), play(33.5, "bhulu", "paw", 1.4),
    walk(34.8, "bhulu", -220, 1.8))
add(play(54, "ma", "present", 2.4), play(59.8, "ma", "carry", 9), play(69, "ma", "present", 2.6))
add({"at": 31, "actor": "puchu", "action": "pose", "control": "emotion", "value": "surprised", "duration": 0.3},
    {"at": 66.5, "actor": "puchu", "action": "pose", "control": "emotion", "value": "surprised", "duration": 0.3},
    {"at": 66.45, "actor": "puchu", "action": "fx", "type": "surprise", "anchor": "head", "duration": 0.9, "scale": 0.7})

# --- hard-cut camera (blend 0 / duration 0 everywhere)
def cam_frame(at, who, on="body", pad=140, maxz=1.3):
    return {"at": at, "action": "camera", "frame": who, "on": on,
            "padding": pad, "minZoom": 0.8, "maxZoom": maxz, "blend": 0, "lag": 0}
def cam_follow(at, who, zoom, off):
    return {"at": at, "action": "camera", "follow": who, "zoom": zoom,
            "offset": off, "axes": "xy", "blend": 0, "lag": 0.15}
def cam_manual(at, x, y, zoom):
    return {"at": at, "action": "camera",
            "x": x, "y": y, "zoom": zoom, "duration": 0}
add(cam_manual(0, 305, 855, 2.0),                       # hook CU pot+face
    cam_frame(2.2, ["karim", "puchu"], pad=150, maxz=1.25),
    cam_follow(5.6, "puchu", 2.6, [80, -210]),          # rim CU
    cam_frame(8.4, ["arif", "puchu"]),
    cam_frame(11.4, ["arif"], on="face", pad=45, maxz=3.2),   # reaction CU
    cam_follow(13.8, "puchu", 1.35, [40, -80]),         # medium tracking
    cam_frame(17.4, ["puchu"], on="face", pad=45, maxz=3.2),  # reaction CU
    cam_frame(20.4, ["mitu", "puchu"]),
    cam_follow(23.4, "puchu", 2.6, [80, -210]),         # rim CU
    cam_frame(26.2, ["puchu"], pad=170, maxz=1.35),
    cam_frame(29.4, ["bhulu", "puchu"]),
    cam_follow(33.2, "puchu", 2.6, [80, -210]),         # rim CU
    cam_frame(35.2, ["arif", "puchu"]),
    cam_frame(38.2, ["rasel"], on="face", pad=45, maxz=3.2),  # reaction CU
    cam_follow(41.2, "puchu", 1.4, [30, -70]),
    cam_frame(44.6, ["karim"], on="face", pad=45, maxz=3.2),  # cutaway CU
    cam_follow(47.2, "puchu", 1.4, [30, -70]),
    cam_frame(50.4, ["mitu", "puchu"], pad=150, maxz=1.25),
    cam_manual(53.0, 600, 810, 1.15),                    # handoff
    cam_frame(56.3, ["karim"], on="face", pad=45, maxz=3.2),
    cam_manual(58.8, 630, 770, 1.55),
    cam_manual(62.6, 620, 840, 2.6),                    # payoff CU = hook framing
    cam_manual(68.8, 630, 770, 1.55))
s["script"] = sorted(script, key=lambda e: e["at"])

# --- props: pot (track-driven), rag pad, water disc, drops, puddle, marks, shadows
pot = next(p for p in s["props"] if p["id"] == "pot")
pot.update({"x": 283, "y": 861, "z": 8})
# remove baked water ellipse from pot art; separate water prop shows level
pot["art"] = pot["art"].replace("<ellipse cy='-40' rx='40' ry='13' fill='#7ec8e3' stroke='#7c3a0e' stroke-width='5'/>",
                                "<ellipse cy='-40' rx='40' ry='13' fill='#5a2d08' stroke='#7c3a0e' stroke-width='5'/>")
props = [pot, next(p for p in s["props"] if p["id"] == "brick")]
props.append({"id": "pad", "x": 283, "y": 912, "z": 7,
  "art": "<g><ellipse rx='46' ry='13' fill='#d93a2b' stroke='#8f1f14' stroke-width='4'/><path d='M-40 2 Q0 12 40 2' stroke='#f2b8a0' stroke-width='4' fill='none'/></g>"})
props.append({"id": "water", "x": 283, "y": 822, "z": 9,
  "art": "<g><ellipse rx='36' ry='10' fill='#7ec8e3'/><ellipse cx='-10' cy='-2' rx='14' ry='4' fill='#c9ecfa'/></g>"})
props.append({"id": "puddle", "x": 380, "y": 1118, "z": -30,
  "art": "<g><ellipse rx='120' ry='24' fill='#7ec8e3' opacity='.8'/><ellipse cx='-20' cy='-4' rx='70' ry='13' fill='#a8dcf2' opacity='.9'/></g>"})
DROP = "<g><path d='M0 -16 Q11 2 8 10 Q4 18 0 18 Q-4 18 -8 10 Q-11 2 0 -16Z' fill='#4db3e8' stroke='#1f7fb8' stroke-width='2'/></g>"
SPILLS = [(7, 8), (13, -8), (19, 8), (25, -8), (34, 9), (40, -9)]  # (t, tilt peak deg)
PUCHU_X = [(0,175),(6,175),(9,235),(15,270),(21,320),(27,365),(33,405),(39,445),(45,485),(51,505),(72,505)]
def puchu_x(t):
    for (t0,x0),(t1,x1) in zip(PUCHU_X, PUCHU_X[1:]):
        if t0 <= t <= t1: return x0 + (x1-x0)*(t-t0)/max(t1-t0, .001)
    return 505
tracks = {}
def tr(ch, keys): tracks[ch] = [[round(t,3), round(v,2)] for t, v in keys]

# pot sockets: head (x=puchu+108,y861) -> step (620,952) -> Ma tilt (625,855)
pot_x = [(t, x+108) for t, x in PUCHU_X if t <= 51] + [(54.2,613),(55.2,665),(58.8,665),(60.2,665),(72,668)]
pot_y = [(0,861),(54.2,861),(55.2,952),(58.8,952),(60.2,840),(72,840)]
tr("props.pot.x", pot_x); tr("props.pot.y", pot_y)
rot = [(0,0)]
for t, peak in SPILLS:
    rot += [(t-0.3,0),(t,peak),(t+0.35,-peak*.55),(t+0.7,peak*.3),(t+1.05,-peak*.12),(t+1.4,0)]
rot += [(54.2,0),(55.2,-4),(56,2),(57,0),(59.8,0),(60.8,-14),(62,-22),(64,-26),(66.2,-28),
        (67,-18),(68,-6),(69,3),(70.5,0),(72,0)]  # Ma tilt + damped spring back
tr("props.pot.rotation", sorted(rot))
tr("props.pad.x", pot_x)
tr("props.pad.y", [(0,912),(54.2,912),(55.2,1003),(58.8,1003),(60.2,891),(72,891)])
tr("props.water.x", pot_x)
tr("props.water.y", [(0,822),(54.2,822),(55.2,913),(58.8,913),(60.2,801),(72,801)])
tr("props.water.rotation", sorted(rot))
lvl = [(0,1),(7.6,.84),(13.6,.68),(19.6,.54),(25.6,.42),(34.6,.30),(40.6,.16),(54,.12),(63,.07),(66.8,.02),(72,.02)]
# step the level down right after each spill (hold, then drop)
stepped = [(0,1)]
for (t,v),(t2,v2) in zip(lvl, lvl[1:]): stepped += [(t2-0.25, v), (t2, v2)]
tr("props.water.scale", stepped)
tr("props.puddle.scale", [(0,.35)] + [x for t,_ in SPILLS for x in [(t+.6, .35+.16*(SPILLS.index((t,_))+1))]] + [(72,1.35)])
tr("props.brick.opacity", [(0,1),(16.8,1),(17,0),(72,0)])  # brick cleared at cut

# arc drops opposite tilt, lagged; splash marks where they land
for si, (t, peak) in enumerate(SPILLS):
    direction = -1 if peak > 0 else 1
    px = puchu_x(t) + 108
    for di in range(3):
        did = f"drop{si}_{di}"
        props.append({"id": did, "x": px, "y": 825, "z": 10, "art": DROP})
        t0 = t + 0.15 + di*0.13; dur = 0.55
        sx, sy = px + direction*30, 825
        ex, ey = px + direction*(95 + di*38), 1062
        kx, ky, ko = [], [], [(0,0),(t0-0.01,0),(t0,1),(t0+dur,1),(t0+dur+0.02,0),(72,0)]
        for k in range(6):
            f = k/5
            kx.append((t0+dur*f, sx + (ex-sx)*f))
            ky.append((t0+dur*f, sy + (ey-sy)*f*f - 70*4*f*(1-f)))
        tr(f"props.{did}.x", [(0,sx)]+kx+[(72,ex)])
        tr(f"props.{did}.y", [(0,sy)]+ky+[(72,ey)])
        tr(f"props.{did}.opacity", ko)
        mid = f"mark{si}_{di}"
        props.append({"id": mid, "x": ex, "y": 1070, "z": -29,
          "art": "<g><ellipse rx='26' ry='7' fill='#7ec8e3' opacity='.75'/><circle cx='-30' cy='-4' r='4' fill='#7ec8e3'/><circle cx='30' cy='-5' r='5' fill='#7ec8e3'/></g>"})
        tr(f"props.{mid}.opacity", [(0,0),(t0+dur,0),(t0+dur+0.05,1),(72,1)])
# final single drop: Ma tilt rim -> Puchu nose (697,924), lands 66.5
props.append({"id": "lastdrop", "x": 632, "y": 797, "z": 11,
  "art": DROP.replace("rx", "rx")})
tr("props.lastdrop.scale", [(0,1.25),(72,1.25)])
kx, ky = [], []
for k in range(7):
    f = k/6
    kx.append((65.9+0.6*f, 632 + (657-632)*f))
    ky.append((65.9+0.6*f, 797 + (920-797)*f*f - 26*4*f*(1-f)))
tr("props.lastdrop.x", [(0,632)]+kx+[(72,657)])
tr("props.lastdrop.y", [(0,797)]+ky+[(72,920)])
tr("props.lastdrop.opacity", [(0,0),(65.89,0),(65.9,1),(66.5,1),(66.55,0),(72,0)])
props.append({"id": "nosemark", "x": 657, "y": 930, "z": 11,
  "art": "<g><ellipse rx='13' ry='6' fill='#7ec8e3'/><circle cx='-16' cy='4' r='3.5' fill='#7ec8e3'/><circle cx='15' cy='6' r='3' fill='#7ec8e3'/></g>"})
tr("props.nosemark.opacity", [(0,0),(66.5,0),(66.56,1),(72,1)])

# per-actor contact shadows + actor visibility windows
VIS = {  # actor: [(on,off)...]
 "karim": [(2.2,5.6),(44.6,47.2),(56.3,58.8)],
 "arif": [(8.4,16.0),(35.2,43.4)],
 "rasel": [(14.6,19.6),(38.2,43.2)],
 "mitu": [(20.6,28.2),(50.4,53.0)],
 "bhulu": [(29.4,36.6)],
 "ma": [(53.0,72)],
 "puchu": [(0,72)],
}
SHADOW_X = {
 "karim": [(0,95),(72,95)], "ma": [(0,705),(72,705)],
 "arif": [(0,-260),(8.4,-260),(9.6,250),(13.8,250),(16,-220),(35.2,-220),(36.8,360),(40.8,360),(43.4,-220),(72,-220)],
 "rasel": [(0,980),(14.6,980),(16.2,430),(17.6,430),(19.6,940),(38.2,940),(39.4,620),(41.2,620),(43.2,940),(72,940)],
 "mitu": [(0,990),(20.6,990),(22.2,570),(26.2,570),(28.2,940),(50.4,940),(51.8,430),(53,430),(72,430)],
 "bhulu": [(0,-280),(29.4,-280),(31.2,300),(34.8,300),(36.6,-220),(72,-220)],
 "puchu": PUCHU_X,
}
for actor, wins in VIS.items():
    keys = [(0, 1 if wins[0][0] == 0 else 0)]
    for on, off in wins:
        if on > 0: keys += [(on-0.02, 0), (on, 1)]
        if off < 72: keys += [(off-0.02, 1), (off, 0)]
    keys.append((72, keys[-1][1]))
    tr(f"actors.{actor}.opacity", keys)
    sid = f"shadow_{actor}"
    rx = 88 if actor in ("puchu", "bhulu") else 62
    props.append({"id": sid, "x": SHADOW_X[actor][0][1], "y": 1046 if actor == "ma" else 1078, "z": -34,
      "art": f"<g><ellipse rx='{rx}' ry='12' fill='#000' opacity='.26'/></g>"})
    tr(f"props.{sid}.x", SHADOW_X[actor])
    tr(f"props.{sid}.opacity", keys)
props.append({"id": "shadow_pot", "x": 665, "y": 1018, "z": -33,
  "art": "<g><ellipse rx='52' ry='10' fill='#000' opacity='.3'/></g>"})
tr("props.shadow_pot.opacity", [(0,0),(54.2,0),(55.2,1),(58.8,1),(59.5,0),(72,0)])
s["props"] = props
s["tracks"] = tracks
# kill the one static shadow band
for layer in s["layers"]:
    if layer["id"] == "shadow": layer["art"] = "<g></g>"
    if layer["id"] == "ground":
        layer["art"] = layer["art"].replace(
            "<ellipse cx='360' cy='1115' rx='150' ry='30' fill='#7ec8e3' opacity='.85'/>", "").replace(
            "<ellipse cx='360' cy='1108' rx='105' ry='19' fill='#a8dcf2'/>", "")
(D / "scene-v3.json").write_text(json.dumps(s, ensure_ascii=False))
print("scene-v3.json props", len(props), "tracks", len(tracks), "script", len(s["script"]))
