"""Rig test for the Bhulu front rig: every control once, plain background, 8 s.

0.0-1.0  rest pose (must equal the sheet), breathing, tail wagging, a blink
1.0-1.4  his left ear flaps
1.5-3.8  he barks/talks (every mouth), head tilts one way then the other
4.0-6.2  his right front paw (viewer's left) lifts, waves twice, goes down (anticipation, overshoot)
6.3-7.2  right ear flap, a happy smile, a head bob
7.2-8.0  back to rest
"""
import json, math, pathlib, sys

D = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(D.parents[1] / "tools/layers"))
from rigkit import add_joint_tracks  # noqa: E402

p = D / "bhulu-rig.toon.json"
doc = json.loads(p.read_text(encoding="utf-8"))
doc["controls"] = {"mouth": {"type": "viseme", "part": "mouth",
                             "map": {"X": "rest", "A": "closed", "B": "slight", "C": "bark", "D": "wide",
                                     "E": "slight", "F": "closed", "G": "smile", "H": "tongue"}}}
doc["behaviors"] = [
    {"type": "blink", "id": "blink", "part": "eyes", "open": "open", "closed": "closed", "interval": [1.8, 2.8], "duration": 0.14},
    {"type": "breathe", "id": "breathe", "bone": "body", "amount": 0.02, "period": 2.6},
    {"type": "sway", "id": "sway", "bone": "body", "angle": 0.4, "period": 4.4},
]
# the floppy ears: a spring each, hung from the head (they lag its moves and swing back; no gravity:
# they hang at an angle on the sheet, and the rest pose is the sheet's)
doc["physics"] = [{"type": "spring", "bones": [f"ear_{s}"], "stiffness": 0.45, "damping": 0.3, "limit": 25} for s in "LR"]
# and the tail (after anime-pilot's tail spring, MIT): it trails the body and swings back. Only
# tail1: the joint patch (`tailj`) follows tail2's animated angle, which a spring on tail2 would not keep
doc["physics"].append({"type": "spring", "bones": ["tail1"], "stiffness": 0.6, "damping": 0.42, "limit": 35})
# the face's middle (between the eyes and the mouth): camera framing and the speaker-in-shot check
doc["anchors"] = {**doc.get("anchors", {}), "head": {"bone": "head", "at": [-13, -415]}}
p.write_text(json.dumps(doc, ensure_ascii=False), encoding="utf-8")

W, H, G = 1280, 720, 690
E, OUT, IO = "sineInOut", [0.33, 1, 0.68, 1], [0.65, 0, 0.35, 1]
FPS = 24

# the tail: a slow sway from the root, the tip following a quarter period late and wider
# (dense keys, one every 3 frames)
tail1, tail2 = [], []
for i in range(0, 8 * FPS + 1, 3):
    t = i / FPS
    amp = 1.0 if not (4.0 < t < 6.2) else 1.6          # a livelier swish while the paw waves
    tail1.append([round(t, 3), round(6 * amp * math.sin(2 * math.pi * t / 1.3), 2)])
    tail2.append([round(t, 3), round(16 * amp * math.sin(2 * math.pi * (t - 0.33) / 1.3), 2)])
tail1[0][1] = tail2[0][1] = 0.0

seq = ["B", "C", "D", "B", "H", "A", "C", "G", "B", "X", "C", "D", "E", "F", "C", "X"]
cues = [{"start": round(i * 0.15, 2), "end": round(i * 0.15 + 0.13, 2), "value": seq[i % len(seq)]} for i in range(int(2.2 / 0.15))]

scene = {
    "format": "toon-scene", "version": 1, "width": W, "height": H, "fps": FPS, "background": "#efe4cc",
    "layers": [{"id": "ground", "z": -10, "art": f"<rect x='-400' y='{G}' width='{W + 800}' height='200' fill='#d9c79a'/>"}],
    "duration": 8.0,
    "characters": {"bhulu": "./bhulu-rig.toon.json"},
    "camera": {"x": W // 2, "y": H // 2, "zoom": 1},
    "actors": [{"id": "bhulu", "character": "bhulu", "x": 640, "y": G, "scale": 1.0, "z": 6}],
    "props": [],
    "tracks": {
        "actors.bhulu.bones.tail1.rotation": tail1,
        "actors.bhulu.bones.tail2.rotation": tail2,
        # ear twitches: a small pull in first, a quick flick back, a settle
        "actors.bhulu.bones.ear_L.rotation": [[0, 0], [1.0, 0], [1.06, -2, E], [1.14, 12, OUT], [1.26, -3, E], [1.4, 0, E], [8, 0]],
        "actors.bhulu.bones.ear_R.rotation": [[0, 0], [6.3, 0], [6.36, 2, E], [6.44, -12, OUT], [6.56, 3, E], [6.7, 0, E], [8, 0]],
        "actors.bhulu.bones.head.rotation": [[0, 0], [1.5, 0], [1.6, 1, E], [2.0, -5, OUT], [2.9, -4, E], [3.3, 5, IO], [3.8, 4, E],
                                             [4.1, 0, E], [4.3, -3, OUT], [5.8, -3, E], [6.2, 0, E],
                                             [6.8, 0], [6.9, 2, E], [7.0, -1, E], [7.1, 0, E], [8, 0]],
        # her right paw (viewer's left): a dip first, up by foreshortening with an overshoot, two waves, down
        "actors.bhulu.bones.leg_L.scaleX": [[0, 1], [4.0, 1], [4.12, 1.03, E], [4.42, 0.76, OUT], [4.55, 0.79, E],
                                            [5.7, 0.79], [6.0, 1.0, IO], [6.08, 1.01, E], [6.2, 1.0, E], [8, 1]],
        "actors.bhulu.bones.leg_L.rotation": [[0, 0], [4.12, 0], [4.42, -4, OUT], [4.7, 4, IO], [4.95, -4, IO], [5.2, 4, IO],
                                              [5.45, -3, IO], [5.7, 0, E], [8, 0]],
        "actors.bhulu.parts.mouth.variant": [[0, "rest"], [4.3, "smile"], [5.8, "rest"], [6.75, "smile"], [7.2, "rest"]],
    },
    "script": [
        {"at": 1.5, "actor": "bhulu", "action": "say", "text": "...", "duration": 2.2, "bubble": False, "cues": cues},
    ],
}
(D / "rigtest.scene.json").write_text(json.dumps(scene, ensure_ascii=False), encoding="utf-8")
# the tail's joint drawn for each frame's bend, as the engine samples it
add_joint_tracks(D / "rigtest.scene.json", "bhulu", {"tailj": ("tail2", True)})
print("ok")
