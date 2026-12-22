import json, pathlib
D = pathlib.Path(__file__).parent

def base(w, h, dur):
    return {"format": "toon-scene", "version": 1, "width": w, "height": h, "fps": 24,
            "background": "#fff6e3",
            "world": {"gravity": [0, 2200], "ground": h - 80, "walls": True},
            "layers": [{"id": "ground", "z": -10,
                        "art": f"<rect x='-400' y='{h-80}' width='{w+800}' height='200' fill='#e8d8ae'/><rect x='-400' y='{h-84}' width='{w+800}' height='6' fill='#c9a86a'/>"}],
            "duration": dur, "characters": {"puchu": "./puchu.toon.json"},
            "camera": {"x": w // 2, "y": h // 2, "zoom": 1},
            "actors": [], "props": [], "tracks": {}, "script": []}

# sheet still scene (1s, profile facing right, same framing as v4 sheet-puchu)
s = base(640, 720, 1)
s["actors"] = [{"id": "puchu", "character": "puchu", "x": 320, "y": 640, "scale": 1.3, "z": 6}]
s["script"] = [{"at": 0, "actor": "puchu", "action": "face", "direction": "right"}]
(D / "sheet-puchu.scene.json").write_text(json.dumps(s))

# 5s movement test: walk -> talk (jaw cues) -> reaction -> turn + walk back. Quadruped throughout.
s = base(1280, 720, 5)
s["actors"] = [{"id": "puchu", "character": "puchu", "x": 340, "y": 640, "scale": 1.15, "z": 6}]
cues = [{"start": i * 0.22, "end": i * 0.22 + 0.18, "value": v}
        for i, v in enumerate(["D", "B", "E", "C", "D", "A", "G", "D"])]
s["script"] = [
    {"at": 0, "actor": "puchu", "action": "face", "direction": "right"},
    {"at": 0.2, "actor": "puchu", "action": "walkTo", "x": 820, "duration": 2.2},
    {"at": 2.6, "actor": "puchu", "action": "say", "text": "ম্যাও! এটা আমি?",
     "duration": 1.8, "bubble": False, "cues": cues},
    {"at": 3.4, "actor": "puchu", "action": "pose", "control": "emotion",
     "value": "joy", "duration": 0.3},
    {"at": 4.5, "actor": "puchu", "action": "face", "direction": "left"},
]
(D / "test.scene.json").write_text(json.dumps(s, ensure_ascii=False))
print("scenes ok")
