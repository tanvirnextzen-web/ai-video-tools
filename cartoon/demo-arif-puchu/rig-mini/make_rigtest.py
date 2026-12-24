"""Rig test for the Mini front rig: every control once, plain background, 8 s.

0.0-1.0  rest pose (must equal the sheet), breathing, a blink
1.0-1.5  her left ear twitches
1.5-3.6  she talks (every mouth), head tilts one way then the other
3.7-5.6  two hops (squash before, stretch up, ears lag on their springs, squash on landing, settle),
         the contact shadow shrinking and fading as she rises
5.7-6.9  she nibbles: both paws up to the mouth (foreshortening + a turn in), nibble/closed mouths
6.9-7.4  both ears flick, a happy smile
7.4-8.0  back to rest
"""
import json, pathlib, sys

D = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(D.parents[1] / "tools/layers"))

p = D / "mini-rig.toon.json"
doc = json.loads(p.read_text(encoding="utf-8"))
doc["controls"] = {"mouth": {"type": "viseme", "part": "mouth",
                             "map": {"X": "rest", "A": "closed", "B": "slight", "C": "open", "D": "wide",
                                     "E": "slight", "F": "closed", "G": "smile", "H": "nibble"}}}
doc["behaviors"] = [
    {"type": "blink", "id": "blink", "part": "eyes", "open": "open", "closed": "closed", "interval": [1.8, 2.8], "duration": 0.14},
    {"type": "breathe", "id": "breathe", "bone": "body", "amount": 0.008, "period": 2.4},
    {"type": "sway", "id": "sway", "bone": "body", "angle": 0.4, "period": 4.2},
]
# the tall ears: a spring each on the head (they lag its moves and the hop's and swing back; no
# gravity: they stand up on the sheet, and the rest pose is the sheet's)
doc["physics"] = [{"type": "spring", "bones": [f"ear_{s}"], "stiffness": 0.5, "damping": 0.28} for s in "LR"]
# the face's middle (between the eyes and the mouth): camera framing and the speaker-in-shot check
doc["anchors"] = {**doc.get("anchors", {}), "head": {"bone": "head", "at": [-0.5, -350.5]}}
p.write_text(json.dumps(doc, ensure_ascii=False), encoding="utf-8")

W, H, G = 1280, 720, 690
E, OUT, IO, IN = "sineInOut", [0.33, 1, 0.68, 1], [0.65, 0, 0.35, 1], [0.32, 0, 0.67, 0]
LIFT = [0.3, 0.45, 0.55, 1]        # a take-off: quick, but out of the crouch's dip, not from nothing
FPS = 24

seq = ["B", "C", "D", "B", "H", "A", "C", "G", "B", "X", "C", "D", "E", "F", "C", "X"]
cues = [{"start": round(i * 0.15, 2), "end": round(i * 0.15 + 0.13, 2), "value": seq[i % len(seq)]} for i in range(int(2.0 / 0.15))]


def hop(t0, up, air):
    """One hop from t0: (y keys, body scaleX keys (along the body, up), scaleY keys (across)).
    A crouch (squash) first, a stretch at take-off, round at the top, a squash on landing, an overshoot, settled."""
    t1, t2, t3 = t0 + 0.14, t0 + 0.14 + air / 2, t0 + 0.14 + air
    y = [[t0, 0], [t1, 3, E], [t2, -up, LIFT], [t3, 0, IN], [t3 + 0.12, 0]]     # a dip in the crouch, then up
    sx = [[t0, 1], [t1, 0.88, E], [t1 + 0.08, 1.1, OUT], [t2, 1.0, E], [t3 - 0.04, 1.06, IN], [t3 + 0.06, 0.86, OUT],
          [t3 + 0.18, 1.03, E], [t3 + 0.28, 1.0, E]]
    sy = [[t0, 1], [t1, 1.07, E], [t1 + 0.08, 0.95, OUT], [t2, 1.0, E], [t3 - 0.04, 0.97, IN], [t3 + 0.06, 1.09, OUT],
          [t3 + 0.18, 0.99, E], [t3 + 0.28, 1.0, E]]
    return y, sx, sy


y1, sx1, sy1 = hop(3.7, 80, 0.5)
y2, sx2, sy2 = hop(4.85, 45, 0.38)
hop_y = [[0, 0]] + y1 + y2 + [[8, 0]]
body_sx = [[0, 1]] + sx1 + sx2 + [[8, 1]]
body_sy = [[0, 1]] + sy1 + sy2 + [[8, 1]]
# the shadow: smaller and fainter the higher she is (same keys as the hop)
sh_scale = [[k[0], round(1 - 0.35 * (-k[1]) / 80, 3)] + k[2:] for k in hop_y]
sh_op = [[k[0], round(1 - 0.5 * (-k[1]) / 80, 3)] + k[2:] for k in hop_y]
# the paws: tucked a little in the air
paw = [[0, 0], [3.84, 0], [3.95, -6, OUT], [4.3, -6], [4.42, 0, E], [4.98, 0], [5.06, -5, OUT], [5.3, -5], [5.4, 0, E]]

nib = []
for i in range(10):
    t = 5.95 + i * 0.09
    nib += [[round(t, 2), "nibble"], [round(t + 0.045, 3), "closed"]]

scene = {
    "format": "toon-scene", "version": 1, "width": W, "height": H, "fps": FPS, "background": "#efe4cc",
    "layers": [{"id": "ground", "z": -10, "art": f"<rect x='-400' y='{G}' width='{W + 800}' height='200' fill='#d9c79a'/>"},
               {"id": "shadow", "z": -5, "x": 640, "y": G, "art": "<ellipse cx='0' cy='0' rx='130' ry='14' fill='#000' opacity='0.18'/>"}],
    "duration": 8.0,
    "characters": {"mini": "./mini-rig.toon.json"},
    "camera": {"x": W // 2, "y": H // 2, "zoom": 1},
    "actors": [{"id": "mini", "character": "mini", "x": 640, "y": G - 4, "scale": 0.85, "z": 6}],
    "props": [],
    "tracks": {
        "actors.mini.y": [[k[0], G - 4 + k[1]] + k[2:] for k in hop_y],
        "actors.mini.bones.body.scaleX": body_sx,
        "actors.mini.bones.body.scaleY": body_sy,
        "layers.shadow.scale": sh_scale,
        "layers.shadow.opacity": sh_op,
        # ear twitches: a small pull in first, a quick flick back, a settle
        "actors.mini.bones.ear_L.rotation": [[0, 0], [1.0, 0], [1.06, 2, E], [1.14, -10, OUT], [1.28, 3, E], [1.45, 0, E],
                                             [6.9, 0], [6.96, 2, E], [7.04, -8, OUT], [7.18, 2, E], [7.32, 0, E], [8, 0]],
        "actors.mini.bones.ear_R.rotation": [[0, 0], [6.92, 0], [6.98, -2, E], [7.06, 8, OUT], [7.2, -2, E], [7.34, 0, E], [8, 0]],
        "actors.mini.bones.head.rotation": [[0, 0], [1.5, 0], [1.6, 1, E], [2.0, -5, OUT], [2.8, -4, E], [3.1, 5, IO], [3.5, 4, E],
                                            [3.7, 0, E], [5.7, 0], [5.9, 3, E], [6.85, 3], [7.0, 0, E],
                                            [7.1, -1.5, E], [7.25, 0, E], [8, 0]],
        # both paws up to the mouth: a dip first, up by foreshortening and a turn in, held while she nibbles, down
        "actors.mini.bones.leg_L.scaleX": [[0, 1], [5.7, 1], [5.78, 1.03, E], [5.95, 0.8, OUT], [6.8, 0.8], [7.0, 1.0, IO],
                                           [7.06, 1.01, E], [7.15, 1.0, E], [8, 1]],
        "actors.mini.bones.leg_R.scaleX": [[0, 1], [5.72, 1], [5.8, 1.03, E], [5.97, 0.8, OUT], [6.82, 0.8], [7.02, 1.0, IO],
                                           [7.08, 1.01, E], [7.17, 1.0, E], [8, 1]],
        "actors.mini.bones.leg_L.rotation": paw + [[5.7, 0], [5.95, -14, OUT], [6.4, -12, E], [6.8, -14, E], [7.0, 0, IO], [8, 0]],
        "actors.mini.bones.leg_R.rotation": [[k[0], -k[1]] + k[2:] for k in paw] + [[5.72, 0], [5.97, 14, OUT], [6.42, 12, E],
                                                                                    [6.82, 14, E], [7.02, 0, IO], [8, 0]],
        "actors.mini.parts.mouth.variant": [[0, "rest"], [3.7, "rest"], [3.86, "closed"], [4.3, "open"], [4.6, "smile"],
                                            [5.5, "rest"], [5.9, "closed"]] + nib + [[6.85, "rest"], [7.0, "smile"], [7.4, "rest"]],
    },
    "script": [
        {"at": 1.5, "actor": "mini", "action": "say", "text": "...", "duration": 2.0, "bubble": False, "cues": cues},
    ],
}
(D / "rigtest.scene.json").write_text(json.dumps(scene, ensure_ascii=False), encoding="utf-8")
print("ok")
