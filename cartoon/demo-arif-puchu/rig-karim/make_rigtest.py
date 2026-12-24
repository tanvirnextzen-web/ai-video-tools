"""Rig test for the Karim front rig v2: every control once, plain background, 8 s.

0.0-1.0  rest pose (must equal the sheet), breathing, a blink
1.0-3.4  he talks (every mouth), head tilts a little
3.4-5.4  his right hand comes up, opens and waves
5.4-7.2  his left arm points off to the side, hand -> point; then a fist; then the glass grip
7.2-8.0  back to rest
"""
import json, pathlib, sys

D = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(D.parents[1] / "tools/layers"))
from rigkit import bend_switch  # noqa: E402
p = D / "karim-rig.toon.json"
doc = json.loads(p.read_text(encoding="utf-8"))
doc["controls"] = {"mouth": {"type": "viseme", "part": "mouth",
                             "map": {"X": "rest", "A": "rest", "B": "slight", "C": "open", "D": "wide",
                                     "E": "o", "F": "o", "G": "smile", "H": "open"}}}
doc["behaviors"] = [
    {"type": "blink", "id": "blink", "part": "eyes", "open": "open", "closed": "closed", "interval": [1.8, 2.8], "duration": 0.14},
    {"type": "breathe", "id": "breathe", "bone": "body", "amount": 0.008, "period": 3.2},
    {"type": "sway", "id": "sway", "bone": "body", "angle": 0.5, "period": 4.4},
]
p.write_text(json.dumps(doc, ensure_ascii=False), encoding="utf-8")

W, H, G = 1280, 720, 690
E = "sineInOut"
seq = ["B", "C", "D", "B", "E", "C", "G", "B", "X", "C", "D", "E", "B", "G", "C", "X"]
cues = [{"start": round(i * 0.15, 2), "end": round(i * 0.15 + 0.13, 2), "value": seq[i % len(seq)]} for i in range(int(2.3 / 0.15))]

scene = {
    "format": "toon-scene", "version": 1, "width": W, "height": H, "fps": 24, "background": "#efe4cc",
    "layers": [{"id": "ground", "z": -10, "art": f"<rect x='-400' y='{G}' width='{W + 800}' height='200' fill='#d9c79a'/>"}],
    "duration": 8.0,
    "characters": {"karim": "./karim-rig.toon.json"},
    "camera": {"x": W // 2, "y": H // 2, "zoom": 1},
    "actors": [{"id": "karim", "character": "karim", "x": 640, "y": G, "scale": 0.88, "z": 6}],
    "props": [],
    "tracks": {
        "actors.karim.bones.head.rotation": [[0, 0], [1.2, 0], [1.6, -3, E], [2.3, 2.5, E], [3.0, -1.5, E], [3.5, 0, E], [8, 0]],
        # his right arm (viewer's left): up, bend, wave
        "actors.karim.bones.armU_R.rotation": [[0, 0], [3.4, 0], [3.9, 28, E], [5.2, 26], [5.6, 0, E], [8, 0]],
        "actors.karim.bones.armL_R.rotation": [[0, 0], [3.4, 0], [3.95, 150, E], [4.2, 168, E], [4.45, 140, E], [4.7, 168, E],
                                               [4.95, 142, E], [5.2, 155, E], [5.6, 0, E], [8, 0]],
        "actors.karim.parts.hand_R.variant": [[0, "relaxed"], [3.8, "open"], [5.45, "relaxed"]],
        # his left arm (viewer's right): point out to the side
        "actors.karim.bones.armU_L.rotation": [[0, 0], [5.4, 0], [5.8, -62, E], [7.0, -60], [7.4, 0, E], [8, 0]],
        "actors.karim.bones.armL_L.rotation": [[0, 0], [5.4, 0], [5.8, -18, E], [7.0, -20], [7.4, 0, E], [8, 0]],
        "actors.karim.parts.hand_L.variant": [[0, "relaxed"], [5.55, "point"], [6.3, "fist"], [6.7, "glass"], [7.25, "relaxed"]],
    },
    "script": [
        {"at": 1.0, "actor": "karim", "action": "say", "text": "...", "duration": 2.3, "bubble": False, "cues": cues},
    ],
}
tr = scene["tracks"]
for side in "RL":   # the elbow's outline shows while the elbow is bent
    tr[f"actors.karim.parts.elbow_{side}.variant"] = bend_switch(tr[f"actors.karim.bones.armL_{side}.rotation"])
(D / "rigtest.scene.json").write_text(json.dumps(scene, ensure_ascii=False), encoding="utf-8")
print("ok")
