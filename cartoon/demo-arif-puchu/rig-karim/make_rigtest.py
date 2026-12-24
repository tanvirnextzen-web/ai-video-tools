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
from rigkit import add_elbow_tracks  # noqa: E402
p = D / "karim-rig.toon.json"
doc = json.loads(p.read_text(encoding="utf-8"))
doc["controls"] = {"mouth": {"type": "viseme", "part": "mouth",
                             "map": {"X": "rest", "A": "rest", "B": "slight", "C": "open", "D": "wide",
                                     "E": "o", "F": "o", "G": "smile", "H": "open"}}}
doc["behaviors"] = [
    {"type": "blink", "id": "blink", "part": "eyes", "open": "open", "closed": "closed", "interval": [1.8, 2.8], "duration": 0.14},
    {"type": "breathe", "id": "breathe", "bone": "body", "amount": 0.015, "period": 3.2},
    {"type": "sway", "id": "sway", "bone": "body", "angle": 0.5, "period": 4.4},
]
# the face's middle (between the eyes and the mouth): camera framing and the speaker-in-shot check
doc["anchors"] = {**doc.get("anchors", {}), "head": {"bone": "head", "at": [-1.5, -596]}}
# the arms as IK chains, FK by default (mix 0): a `reach` raises the mix; the checker follows the hands
doc["ik"] = [{"id": "handR", "bones": ["armU_R", "armL_R"], "bend": 1, "mix": 0},
             {"id": "handL", "bones": ["armU_L", "armL_L"], "bend": -1, "mix": 0}]


# the gamchha as a 2-node spring: its drawing (the sheet's pixels) cut in two across its bone at
# GAM_CUT, the lower half on a second bone hung from the first, the chain on a spring. The upper half
# runs OVERLAP rows past the cut under the lower one, so the rest pose is the drawing unchanged and a
# bend opens no gap. Idempotent: a doc already split is left as it is.
GAM_CUT, OVERLAP = -430, 3


def split_gamchha(doc):
    if any(b["id"] == "gamchha2" for b in doc["skeleton"]):
        return
    import base64, io, re
    import numpy as np
    from PIL import Image
    g = next(b for b in doc["skeleton"] if b["id"] == "gamchha")
    (x0, y0), (x1, y1) = g["from"], g["to"]
    mid = [round(x0 + (x1 - x0) * (GAM_CUT - y0) / (y1 - y0), 2), GAM_CUT]
    g["to"] = mid
    doc["skeleton"].insert(doc["skeleton"].index(g) + 1, {"id": "gamchha2", "parent": "gamchha", "from": mid, "to": [x1, y1]})
    part = next(pt for pt in doc["parts"] if pt["id"] == "gamchha")
    art = part["art"]
    tx, ty = (float(v) for v in re.search(r"matrix\(1 0 0 1 ([-\d.]+) ([-\d.]+)\)", art).groups())
    im = re.search(r'<image x="([-\d.]+)" y="([-\d.]+)" width="([\d.]+)" height="([\d.]+)"([^>]*)href="data:image/png;base64,([^"]+)"', art)
    iy, ih = float(im.group(2)), float(im.group(4))
    arr = np.asarray(Image.open(io.BytesIO(base64.b64decode(im.group(6)))).convert("RGBA"))
    row = int(round((GAM_CUT - ty - iy) / ih * arr.shape[0]))        # the cut, in image rows
    ov = int(round(OVERLAP / ih * arr.shape[0]))

    def piece(a, ident):
        buf = io.BytesIO()
        Image.fromarray(a).save(buf, "PNG")
        s = art[:im.start(6)] + base64.b64encode(buf.getvalue()).decode() + art[im.end(6):]
        return s.replace("part:gamchha@gamchha", ident)

    up, lo = arr.copy(), arr.copy()
    up[row + ov:, :, 3] = 0
    lo[:row, :, 3] = 0
    part["art"] = piece(up, "part:gamchha@gamchha")
    i = doc["parts"].index(part)
    doc["parts"].insert(i + 1, {**{k: v for k, v in part.items() if k not in ("id", "bone", "art")},
                                "id": "gamchha2", "bone": "gamchha2", "art": piece(lo, "part:gamchha2@gamchha2")})


split_gamchha(doc)
# cloth on a spring: the gamchha lags the body's moves and swings back (heavy cotton: damped)
doc["physics"] = [{"type": "spring", "bones": ["gamchha", "gamchha2"], "stiffness": 0.5, "damping": 0.4,
                   "inertia": 1}]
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
        "actors.karim.bones.armU_R.rotation": [[0, 0], [3.4, 0], [3.5, -9, E], [3.9, 46, E], [5.2, 44], [5.34, 50, E], [5.62, 0, E], [8, 0]],
        "actors.karim.bones.armL_R.rotation": [[0, 0], [3.45, 0], [3.55, -12, E], [3.95, 118, E], [4.2, 96, E], [4.45, 122, E], [4.7, 96, E],
                                               [4.95, 120, E], [5.2, 108, E], [5.32, 114, E], [5.62, 0, E], [8, 0]],
        "actors.karim.parts.hand_R.variant": [[0, "relaxed"], [3.8, "open"], [5.45, "relaxed"]],
        # his left arm (viewer's right): point out to the side
        "actors.karim.bones.armU_L.rotation": [[0, 0], [5.4, 0], [5.48, 9, E], [5.8, -62, E], [7.0, -60], [7.14, -66, E], [7.42, 0, E], [8, 0]],
        "actors.karim.bones.armL_L.rotation": [[0, 0], [5.4, 0], [5.52, 8, E], [5.8, -18, E], [7.0, -20], [7.14, -26, E], [7.42, 0, E], [8, 0]],
        "actors.karim.parts.hand_L.variant": [[0, "relaxed"], [5.55, "point"], [6.3, "fist"], [6.7, "glass"], [7.25, "relaxed"]],
    },
    "script": [
        {"at": 1.0, "actor": "karim", "action": "say", "text": "...", "duration": 2.3, "bubble": False, "cues": cues},
    ],
}
(D / "rigtest.scene.json").write_text(json.dumps(scene, ensure_ascii=False), encoding="utf-8")
add_elbow_tracks(D / "rigtest.scene.json", "karim")   # the elbow drawn for each frame's bend, as the engine samples it
print("ok")
