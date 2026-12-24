"""Karim's 8 s performance for the hybrid proof, rendered on a transparent canvas (the stage
puts it in the painted set). Shots are the stage's; the acting here runs straight through.

0.0-1.0   at rest, breathing; a blink
1.0-3.0   he spots a customer off to the left, lifts his right hand and waves while he calls
          "আসেন চাচা, এক কাপ চা খান!" (lip cues, audio off); elbow out, forearm up and swinging
3.0-5.4   he turns the wave into a point at his stall: "গরম গরম চা!"
5.4-8.0   both hands: the left comes up open (inviting), a smile, a nod
"""
import json, pathlib, sys

D = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(D.parents[1] / "tools/layers"))
from rigkit import bend_switch  # noqa: E402
W, H = 1300, 1000           # canvas; Karim's feet at (650, 985), room for both arms out
SC = 1.25
E = "sineInOut"


def cues(start, dur, seq):
    n = int(dur / 0.13)
    return [{"start": round(i * 0.13, 2), "end": round(i * 0.13 + 0.11, 2), "value": seq[i % len(seq)]} for i in range(n)]


scene = {
    "format": "toon-scene", "version": 1, "width": W, "height": H, "fps": 24, "background": "#00000000",
    "layers": [], "duration": 8.0,
    "characters": {"karim": "../rig-karim/karim-rig.toon.json"},
    "camera": {"x": W // 2, "y": H // 2, "zoom": 1},
    "actors": [{"id": "karim", "character": "karim", "x": W // 2, "y": 985, "scale": SC, "z": 1}],
    "props": [],
    "tracks": {
        "actors.karim.bones.head.rotation": [[0, 0], [0.8, 0], [1.1, -2.5, E], [2.9, -2, E], [3.3, 1.5, E], [5.4, 1, E],
                                             [5.9, -2, E], [6.4, 1.5, E], [6.9, -1.5, E], [7.4, 0, E], [8, 0]],
        # right arm (viewer's left): wave 1.0-3.0, then point at the stall 3.3-5.2
        # the wave: elbow out to the side, forearm up and swinging
        "actors.karim.bones.armU_R.rotation": [[0, 0], [1.0, 0], [1.45, 52, E], [2.9, 50], [3.4, 66, E], [5.0, 64], [5.5, 0, E], [8, 0]],
        "actors.karim.bones.armL_R.rotation": [[0, 0], [1.0, 0], [1.5, 112, E], [1.75, 128, E], [2.0, 100, E], [2.25, 126, E],
                                               [2.5, 102, E], [2.75, 120, E], [3.4, 20, E], [5.0, 16], [5.5, 0, E], [8, 0]],
        "actors.karim.parts.hand_R.variant": [[0, "relaxed"], [1.35, "open"], [3.25, "point"], [5.35, "relaxed"]],
        # left arm (viewer's right): comes up open, inviting, 5.4-7.6
        "actors.karim.bones.armU_L.rotation": [[0, 0], [5.4, 0], [5.9, -30, E], [7.3, -28], [7.8, 0, E], [8, 0]],
        "actors.karim.bones.armL_L.rotation": [[0, 0], [5.4, 0], [5.95, -95, E], [7.3, -90], [7.8, 0, E], [8, 0]],
        "actors.karim.parts.hand_L.variant": [[0, "relaxed"], [5.6, "open"], [7.6, "relaxed"]],
    },
    "script": [
        {"at": 1.2, "actor": "karim", "action": "say", "text": "আসেন চাচা, এক কাপ চা খান!", "duration": 1.7, "bubble": False,
         "cues": cues(1.2, 1.7, ["C", "B", "D", "B", "X", "C", "E", "B", "C", "X", "B", "D", "C"])},
        {"at": 3.5, "actor": "karim", "action": "say", "text": "গরম গরম চা!", "duration": 1.2, "bubble": False,
         "cues": cues(3.5, 1.2, ["G", "C", "B", "D", "X", "G", "C", "D", "B"])},
        {"at": 6.0, "actor": "karim", "action": "say", "text": "বসেন, বসেন!", "duration": 1.0, "bubble": False,
         "cues": cues(6.0, 1.0, ["B", "E", "C", "X", "B", "E", "C"])},
    ],
}
tr = scene["tracks"]
for side in "RL":   # the elbow's outline shows while the elbow is bent
    tr[f"actors.karim.parts.elbow_{side}.variant"] = bend_switch(tr[f"actors.karim.bones.armL_{side}.rotation"])
(D / "karim-perf.scene.json").write_text(json.dumps(scene, ensure_ascii=False), encoding="utf-8")
print("ok")
