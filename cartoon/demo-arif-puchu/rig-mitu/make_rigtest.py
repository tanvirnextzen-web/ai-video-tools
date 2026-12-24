"""Rig test for the Mitu front rig: every control once, plain background, 8 s.

0.0-1.0  rest pose (must equal the sheet), breathing, a blink
1.0-3.4  she talks (every mouth), brows up / sad / angry, head tilts a little
3.4-5.4  her right hand comes up, waves (anticipation, overshoot, the forearm late)
5.4-7.2  her left arm points off to the side; then a fist (grip); her braids swing on springs
7.2-8.0  back to rest
"""
import json, pathlib, sys

D = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(D.parents[1] / "tools/layers"))
from rigkit import add_elbow_tracks  # noqa: E402

p = D / "mitu-rig.toon.json"
doc = json.loads(p.read_text(encoding="utf-8"))
doc["controls"] = {"mouth": {"type": "viseme", "part": "mouth",
                             "map": {"X": "rest", "A": "closed", "B": "slight", "C": "open", "D": "wide",
                                     "E": "o", "F": "o", "G": "smile", "H": "open"}}}
doc["behaviors"] = [
    {"type": "blink", "id": "blink", "part": "eyes", "open": "open", "closed": "closed", "interval": [1.8, 2.8], "duration": 0.14},
    {"type": "breathe", "id": "breathe", "bone": "body", "amount": 0.015, "period": 3.0},
    {"type": "sway", "id": "sway", "bone": "body", "angle": 0.5, "period": 4.4},
]
# the braids: a spring each, hung from the head: they lag its moves and swing back, and gravity keeps
# them hanging (a head tilt turns them about half as much); hung straight down, the rest is the sheet's
doc["physics"] = [{"type": "spring", "bones": [f"braid_{s}"], "stiffness": 0.3, "damping": 0.25, "inertia": 1,
                   "gravity": [0, 1500]} for s in "RL"]
# the face's middle (between the eyes and the mouth): camera framing and the speaker-in-shot check
doc["anchors"] = {**doc.get("anchors", {}), "head": {"bone": "head", "at": [0, -498]}}
# the arms as IK chains, FK by default (mix 0): a `reach` raises the mix; the checker follows the hands
doc["ik"] = [{"id": "handR", "bones": ["armU_R", "armL_R"], "bend": 1, "mix": 0},
             {"id": "handL", "bones": ["armU_L", "armL_L"], "bend": -1, "mix": 0}]
p.write_text(json.dumps(doc, ensure_ascii=False), encoding="utf-8")

W, H, G = 1280, 720, 700
E, OUT, IO, BACK = "sineInOut", [0.33, 1, 0.68, 1], [0.65, 0, 0.35, 1], "backOut"
seq = ["B", "C", "D", "B", "E", "C", "G", "B", "X", "C", "D", "E", "B", "A", "C", "X"]
cues = [{"start": round(i * 0.15, 2), "end": round(i * 0.15 + 0.13, 2), "value": seq[i % len(seq)]} for i in range(int(2.3 / 0.15))]

scene = {
    "format": "toon-scene", "version": 1, "width": W, "height": H, "fps": 24, "background": "#efe4cc",
    "layers": [{"id": "ground", "z": -10, "art": f"<rect x='-400' y='{G}' width='{W + 800}' height='200' fill='#d9c79a'/>"}],
    "duration": 8.0,
    "characters": {"mitu": "./mitu-rig.toon.json"},
    "camera": {"x": W // 2, "y": H // 2, "zoom": 1},
    "actors": [{"id": "mitu", "character": "mitu", "x": 640, "y": G, "scale": 0.95, "z": 6}],
    "props": [],
    "tracks": {
        "actors.mitu.bones.head.rotation": [[0, 0], [1.2, 0], [1.3, 0.6, E], [1.6, -3, OUT], [2.3, 2.5, IO], [3.0, -1.5, IO],
                                            [3.5, 0, E], [3.75, 1.5, OUT], [5.3, 1.2], [5.6, -1.5, IO], [7.2, -1.2], [7.5, 0, E], [8, 0]],
        "actors.mitu.parts.brows.variant": [[0, "rest"], [1.15, "raised"], [1.9, "rest"], [2.3, "sad"], [2.8, "angry"],
                                            [3.2, "rest"], [3.75, "raised"], [4.4, "rest"], [6.25, "raised"], [6.9, "rest"]],
        # her right arm (viewer's left): a small dip first, up with an overshoot, the forearm late; wave
        "actors.mitu.bones.armU_R.rotation": [[0, 0], [3.4, 0], [3.5, -9, E], [3.9, 52, OUT], [4.0, 50, E], [5.2, 48], [5.34, 54, E],
                                              [5.62, 0, IO], [8, 0]],
        "actors.mitu.bones.armL_R.rotation": [[0, 0], [3.45, 0], [3.55, -12, E], [4.0, 118, OUT], [4.1, 110, E],
                                              [4.3, 92, IO], [4.5, 116, IO], [4.7, 92, IO], [4.9, 114, IO], [5.15, 104, IO], [5.32, 114, E],
                                              [5.65, 0, IO], [8, 0]],
        "actors.mitu.parts.hand_R.variant": [[0, "relaxed"], [3.8, "wave"], [5.45, "relaxed"]],
        # her left arm (viewer's right): point out to the side, then a thumbs-up, then a fist
        "actors.mitu.bones.armU_L.rotation": [[0, 0], [5.4, 0], [5.48, 9, E], [5.8, -62, OUT], [5.9, -59, E], [6.2, -58],
                                              [6.4, -24, IO], [7.0, -22], [7.14, -28, E], [7.42, 0, IO], [8, 0]],
        "actors.mitu.bones.armL_L.rotation": [[0, 0], [5.45, 0], [5.52, 8, E], [5.85, -18, OUT], [6.2, -20], [6.45, -96, IO], [7.0, -92], [7.14, -100, E],
                                              [7.45, 0, IO], [8, 0]],
        "actors.mitu.parts.hand_L.variant": [[0, "relaxed"], [5.55, "point"], [6.3, "fist"], [6.85, "grip"], [7.25, "relaxed"]],
    },
    "script": [
        {"at": 1.0, "actor": "mitu", "action": "say", "text": "...", "duration": 2.3, "bubble": False, "cues": cues},
    ],
}
(D / "rigtest.scene.json").write_text(json.dumps(scene, ensure_ascii=False), encoding="utf-8")
add_elbow_tracks(D / "rigtest.scene.json", "mitu")   # the elbow drawn for each frame's bend, as the engine samples it
print("ok")
