"""Rig test for the Arif front rig: every control once, plain background, 8 s.

0.0-1.0  rest pose (must equal the sheet), breathing, a blink
1.0-3.4  he talks (every mouth), brows up / sad / angry, head tilts a little
3.4-5.4  his right hand comes up, opens and waves (anticipation, overshoot, the forearm late)
5.4-7.2  his left arm points off to the side; then a thumbs-up; then a fist
7.2-8.0  back to rest
"""
import json, pathlib, sys

D = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(D.parents[1] / "tools/layers"))
from rigkit import add_elbow_tracks  # noqa: E402

p = D / "arif-rig.toon.json"
doc = json.loads(p.read_text(encoding="utf-8"))
doc["controls"] = {"mouth": {"type": "viseme", "part": "mouth",
                             "map": {"X": "rest", "A": "closed", "B": "slight", "C": "open", "D": "wide",
                                     "E": "o", "F": "o", "G": "smile", "H": "open"}}}
doc["behaviors"] = [
    {"type": "blink", "id": "blink", "part": "eyes", "open": "open", "closed": "closed", "interval": [1.8, 2.8], "duration": 0.14},
    {"type": "breathe", "id": "breathe", "bone": "body", "amount": 0.015, "period": 3.0},
    {"type": "sway", "id": "sway", "bone": "body", "angle": 0.5, "period": 4.4},
]
# the face's middle (between the eyes and the mouth): camera framing and the speaker-in-shot check
doc["anchors"] = {**doc.get("anchors", {}), "head": {"bone": "head", "at": [0, -479.5]}}
# the palms, where a held prop sits (a `grab` shows the hand's grip variant around it)
doc["anchors"].update({"grip_R": {"bone": "hand_R", "at": [-122, -172]},
                       "grip_L": {"bone": "hand_L", "at": [122, -172]}})
# the contact shadow of a held prop: a `grab` shows every switch part on the holding hand's bone in
# its `grip` variant, drawn over the prop with the hand. Two soft shadows, under the fist, on the handle
# where it goes into the fist and comes out of it (across the fist in setup space: the hand hangs, the
# handle lies across the palm); off otherwise.
# Setup space, measured on the grip drawing (fist x -152..-102, y -223..-154) and the pilot's spoon.
def soft(cx, cy, rx, ry, a):
    return (f'<ellipse cx="{cx + 150}" cy="{cy + 694}" rx="{rx}" ry="{ry}" fill="url(#gs)" fill-opacity="{a}"/>')


GS = ('<g transform="matrix(1 0 0 1 -150 -694)"><g id="switch:grip_shadow/{v}@hand_R">{body}</g></g>')
grad = ('<defs><radialGradient id="gs"><stop offset="0" stop-color="#2a1608" stop-opacity="1"/>'
        '<stop offset="0.55" stop-color="#2a1608" stop-opacity="0.6"/>'
        '<stop offset="1" stop-color="#2a1608" stop-opacity="0"/></radialGradient></defs>')
shadow = {"id": "grip_shadow", "type": "switch", "bone": "hand_R", "default": "off",
          "variants": {"off": GS.format(v="off", body='<rect width="0" height="0"/>'),
                       "grip": GS.format(v="grip", body=grad + soft(-151, -177, 6, 8, 0.55) + soft(-104, -177, 6, 8, 0.45))}}
parts = [pt for pt in doc["parts"] if pt["id"] != "grip_shadow"]
parts.insert(next(i for i, pt in enumerate(parts) if pt["id"] == "hand_R"), shadow)   # under the fist
doc["parts"] = parts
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
    "characters": {"arif": "./arif-rig.toon.json"},
    "camera": {"x": W // 2, "y": H // 2, "zoom": 1},
    "actors": [{"id": "arif", "character": "arif", "x": 640, "y": G, "scale": 0.95, "z": 6}],
    "props": [],
    "tracks": {
        "actors.arif.bones.head.rotation": [[0, 0], [1.2, 0], [1.3, 0.6, E], [1.6, -3, OUT], [2.3, 2.5, IO], [3.0, -1.5, IO],
                                            [3.5, 0, E], [3.75, 1.5, OUT], [5.3, 1.2], [5.6, -1.5, IO], [7.2, -1.2], [7.5, 0, E], [8, 0]],
        "actors.arif.parts.brows.variant": [[0, "rest"], [1.15, "raised"], [1.9, "rest"], [2.3, "sad"], [2.8, "angry"],
                                            [3.2, "rest"], [3.75, "raised"], [4.4, "rest"], [6.25, "raised"], [6.9, "rest"]],
        # his right arm (viewer's left): a small dip first, up with an overshoot, the forearm late; wave
        "actors.arif.bones.armU_R.rotation": [[0, 0], [3.4, 0], [3.5, -9, E], [3.9, 52, OUT], [4.0, 50, E], [5.2, 48], [5.34, 54, E],
                                              [5.62, 0, IO], [8, 0]],
        "actors.arif.bones.armL_R.rotation": [[0, 0], [3.45, 0], [3.55, -12, E], [4.0, 118, OUT], [4.1, 110, E],
                                              [4.3, 92, IO], [4.5, 116, IO], [4.7, 92, IO], [4.9, 114, IO], [5.15, 104, IO], [5.32, 114, E],
                                              [5.65, 0, IO], [8, 0]],
        "actors.arif.parts.hand_R.variant": [[0, "relaxed"], [3.8, "open"], [5.45, "relaxed"]],
        # his left arm (viewer's right): point out to the side, then a thumbs-up, then a fist
        "actors.arif.bones.armU_L.rotation": [[0, 0], [5.4, 0], [5.48, 9, E], [5.8, -62, OUT], [5.9, -59, E], [6.2, -58],
                                              [6.4, -24, IO], [7.0, -22], [7.14, -28, E], [7.42, 0, IO], [8, 0]],
        "actors.arif.bones.armL_L.rotation": [[0, 0], [5.45, 0], [5.52, 8, E], [5.85, -18, OUT], [6.2, -20], [6.45, -96, IO], [7.0, -92], [7.14, -100, E],
                                              [7.45, 0, IO], [8, 0]],
        "actors.arif.parts.hand_L.variant": [[0, "relaxed"], [5.55, "point"], [6.3, "thumbsup"], [6.85, "fist"], [7.25, "relaxed"]],
    },
    "script": [
        {"at": 1.0, "actor": "arif", "action": "say", "text": "...", "duration": 2.3, "bubble": False, "cues": cues},
    ],
}
(D / "rigtest.scene.json").write_text(json.dumps(scene, ensure_ascii=False), encoding="utf-8")
add_elbow_tracks(D / "rigtest.scene.json", "arif")   # the elbow drawn for each frame's bend, as the engine samples it
print("ok")
