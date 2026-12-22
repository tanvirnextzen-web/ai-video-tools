"""Cut-out proof scene: the imported sheet rig + face controls, 4 s at the stall.
Blink (behaviour), breathing, a wave of the free arm while he calls a customer (lip cues)."""
import json, pathlib, sys
D = pathlib.Path(__file__).parent
sys.path.insert(0, str(D / "../vector-karim"))
from bn_text import bn_text  # HarfBuzz-shaped Bangla outlines (the renderer mis-shapes ে)

# --- the character: controls and behaviours on the imported rig ---
p = D / "karim-cut.toon.json"
doc = json.loads(p.read_text(encoding="utf-8"))
doc["controls"] = {"mouth": {"type": "viseme", "part": "mouth"}}
doc["behaviors"] = [
    {"type": "blink", "id": "blink", "part": "eyes", "open": "open", "closed": "closed", "interval": [1.6, 2.6], "duration": 0.13},
    {"type": "breathe", "id": "breathe", "bone": "body", "amount": 0.008, "period": 3.2},
    {"type": "sway", "id": "sway", "bone": "body", "angle": 0.6, "period": 4.2},
]
p.write_text(json.dumps(doc, ensure_ascii=False), encoding="utf-8")

W, H, G = 1280, 720, 640
INK = "#2E1A10"
def stall(x):
    return {"id": "stall", "z": -5, "art": (
        f"<rect x='{x-150}' y='{G-150}' width='300' height='16' rx='3' fill='#a8703f' stroke='{INK}' stroke-width='3'/>"
        f"<rect x='{x-138}' y='{G-134}' width='16' height='134' fill='#8a5a30' stroke='{INK}' stroke-width='3'/><rect x='{x+122}' y='{G-134}' width='16' height='134' fill='#8a5a30' stroke='{INK}' stroke-width='3'/>"
        f"<rect x='{x-140}' y='{G-118}' width='280' height='70' fill='#c58a52' stroke='{INK}' stroke-width='3'/>"
        + bn_text("করিমের চা", x, G - 75, 30, "#fff6e3"))}
ground = {"id": "ground", "z": -10, "art": f"<rect x='-400' y='{G}' width='{W+800}' height='200' fill='#e8d8ae'/><rect x='-400' y='{G-4}' width='{W+800}' height='6' fill='#c9a86a'/>"}

def cues(start, dur):
    seq = ["C", "B", "D", "B", "X", "C", "D", "B", "C", "X", "B", "D", "C", "B"]
    n = int(dur / 0.13)
    return [{"start": round(i * 0.13, 2), "end": round(i * 0.13 + 0.11, 2), "value": seq[i % len(seq)]} for i in range(n)]

E = "sineInOut"
scene = {
    "format": "toon-scene", "version": 1, "width": W, "height": H, "fps": 24, "background": "#fff6e3",
    "layers": [ground, stall(930)], "duration": 4.0,
    "characters": {"karim": "./karim-cut.toon.json"},
    "camera": {"x": W // 2, "y": H // 2, "zoom": 1},
    "actors": [{"id": "karim", "character": "karim", "x": 520, "y": G, "scale": 0.8, "z": 6}],
    "props": [],
    # A customer walks by off-screen right: he lifts his free arm, waves three times while he calls, lowers it.
    "tracks": {
        "actors.karim.bones.armU.rotation": [[0, 0], [0.45, 0], [0.6, -5, E], [1.0, 44, E], [2.3, 40], [2.8, 0, E], [4.0, 0]],
        "actors.karim.bones.armL.rotation": [[0, 0], [0.6, 0], [1.05, 104, E], [1.25, 126, E], [1.45, 98, E], [1.65, 126, E],
                                             [1.85, 98, E], [2.05, 124, E], [2.3, 110, E], [2.8, 0, E], [4.0, 0]],
    },
    "script": [
        {"at": 1.1, "actor": "karim", "action": "say", "text": "আসেন চাচা, এক কাপ চা খান!", "duration": 2.0, "bubble": False, "cues": cues(1.1, 2.0)},
    ],
}
(D / "proof.scene.json").write_text(json.dumps(scene, ensure_ascii=False), encoding="utf-8")
print("ok")
