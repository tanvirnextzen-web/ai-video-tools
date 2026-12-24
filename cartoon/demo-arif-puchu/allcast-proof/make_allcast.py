"""All-cast proof: the nine front cut-out rigs in one 12 s scene, wide -> medium -> close-up.

    python make_allcast.py          # writes allcast.scene.json (from cartoon/.venv, PYTHONUTF8=1)
    npx tsx ../../packages/cli/src/bin.ts video allcast.scene.json -o allcast.mp4 --mute

Each actor performs its own rigtest (rig-<name>/rigtest.scene.json: every control once), shifted in
time so the beats land in the shot that shows them; the rigs' behaviours (blink, breathing, sway),
springs (ears, braids, gamchha) and baked joint tracks come along. The set is the vector set of
tv-proof-15s-newcode (not locked art), its layers at parallax depths; a contact shadow under each
actor. No audio.

0.0-4.0   wide, a slow push: Rahim, Ma, Bhulu, Mitu, Rasel talk; Mini hops; Karim starts talking
4.0-8.0   medium on Karim, Arif, Puchu, a push: Karim waves and points, Puchu lifts a paw
8.0-12.0  close-up on Arif, a push: he talks, then waves
"""
import json, pathlib, sys

D = pathlib.Path(__file__).resolve().parent
RIGS = D.parent
sys.path.insert(0, str(D.parents[1] / "tools/layers"))
from rigkit import add_elbow_tracks  # noqa: E402
W, H, FPS, DUR = 1280, 720, 24, 12.0
G = 650                                  # the feet's line

# id: (x, figure height in scene px, time offset of its rigtest)
CAST = {
    "rahim": (150, 280, 0.0), "ma": (282, 285, 0.625), "karim": (452, 300, 0.5), "arif": (610, 205, 7.0),
    "puchu": (703, 105, 1.0), "bhulu": (795, 135, 0.0), "mini": (862, 95, -1.4), "mitu": (962, 195, 0.375),
    "rasel": (1082, 215, -0.5),
}
ORIGIN_Y = {"rahim": 703, "ma": 728, "karim": 742, "arif": 694, "puchu": 590, "bhulu": 596, "mini": 658,
            "mitu": 702, "rasel": 682}
WIDTH = {"rahim": 335, "ma": 303, "karim": 371, "arif": 286, "puchu": 355, "bhulu": 407, "mini": 373,
         "mitu": 318, "rasel": 296}         # the figure's width on its sheet (px)
E = "sineInOut"
# the rigtests' point out to the side (the left arm, towards the viewer's right) would reach into the next
# actor in this line-up: a smaller gesture (both arm bones' angles scaled); the elbow patches re-baked below
POINT = {"rahim": 0.25, "ma": 0.25, "karim": 0.35}


def shift(keys, off, remap=None):
    """Keys moved by `off` s; those before 0 dropped, the last of them held from 0 (a rest pose
    for every rigtest here); `remap` changes each value."""
    out, held = [], None
    for k in keys:
        k = list(k)
        if remap:
            k[1] = remap(k[1])
        t = round(k[0] + off, 4)
        if t < 0:
            held = k[1]
            continue
        out.append([t] + k[1:])
    if held is not None and (not out or out[0][0] > 0):
        out.insert(0, [0, held])
    return out


# ------------------------------------------------------------------ set (tv-proof-15s-newcode's vector set)
src = json.loads((RIGS / "tv-proof-15s-newcode/scene.json").read_text(encoding="utf-8"))
DEPTH = {"sky": 0.15, "hills": 0.35, "houses": 0.6, "stall": 0.85, "veranda": 0.85, "ground": 1.0, "fg": 1.2}
layers = [dict(l, parallax=DEPTH[l["id"]]) for l in src["layers"] if l["id"] in DEPTH]

actors, tracks, script, characters = [], {}, [], {}
for n, (x, h, off) in CAST.items():
    rt = json.loads((RIGS / f"rig-{n}/rigtest.scene.json").read_text(encoding="utf-8"))
    a0 = rt["actors"][0]
    s = round(h / ORIGIN_Y[n], 4)
    characters[n] = f"../rig-{n}/{n}-rig.toon.json"
    actors.append({"id": n, "character": n, "x": x, "y": G, "scale": s, "z": 6, "seed": len(actors) * 7 + 3})
    # a contact shadow on the ground under each actor
    rx = round(WIDTH[n] * s * 0.42, 1)
    layers.append({"id": f"sh_{n}", "z": -5, "x": x, "y": G,
                   "art": f"<ellipse cx='0' cy='0' rx='{rx}' ry='{round(max(5, rx * 0.12), 1)}' fill='#3a2a14' opacity='0.22'/>"})
    k = s / a0["scale"]
    for ch, keys in rt["tracks"].items():
        if ch == f"actors.{n}.y":                       # the hop: the rigtest's offsets, at this scale
            tracks[ch] = shift(keys, off, lambda v, y0=a0["y"], k=k: round(G + (v - y0) * k, 2))
        elif ch.startswith("layers.shadow."):          # the hop's shadow
            tracks[f"layers.sh_{n}." + ch.split(".")[-1]] = shift(keys, off)
        elif ch.startswith(f"actors.{n}.bones.arm") and ch.endswith("_L.rotation") and n in POINT:
            tracks[ch] = shift(keys, off, lambda v, f=POINT[n]: round(v * f, 2))
        elif ch.startswith(f"actors.{n}."):
            tracks[ch] = shift(keys, off)
    for act in rt["script"]:
        t = round(act["at"] + off, 4)
        if t >= 0:
            script.append(dict(act, at=t))

# Puchu's rigtest ends in a still sit, but he stays in the medium and close-up shots: a look about after
# the paw, then up at Arif while Arif talks (8.0-10.3)
def splice(ch, t0, keys):
    tracks[ch] = [k for k in tracks[ch] if k[0] < t0] + keys


OUT = [0.33, 1, 0.68, 1]
splice("actors.puchu.bones.head.rotation", 5.9,
       [[5.9, -3], [6.3, -6, E], [6.8, -2, E], [7.2, 0, E], [7.8, 0], [7.9, 2, E], [8.0, -1, E], [8.1, 0, E],
        [8.25, 1, E], [8.6, -7, OUT], [9.4, -5, E], [9.6, -5], [10.1, -8, E], [10.6, -6, E], [11.2, 1, E], [12, 0, E]])

# ------------------------------------------------------------------ camera: wide -> medium -> close-up, each a slow push
ax, ah, _ = CAST["arif"]
sa = ah / ORIGIN_Y["arif"]
face_y = round(G + sa * (165 - ORIGIN_Y["arif"]), 1)        # his face's middle (sheet y 165)
tracks["camera.x"] = [[0, 640], [3.99, 628, E], [4.0, 560], [7.99, 566, E], [8.0, ax], [12, ax, E]]
tracks["camera.y"] = [[0, 400], [3.99, 410, E], [4.0, 492], [7.99, 492, E], [8.0, face_y + 6], [12, face_y, E]]
tracks["camera.zoom"] = [[0, 1.0], [3.99, 1.07, E], [4.0, 1.72], [7.99, 1.86, E], [8.0, 4.1], [12, 4.45, E]]

scene = {"format": "toon-scene", "version": 1, "width": W, "height": H, "fps": FPS, "background": "#ffe9c4",
         "duration": DUR, "layers": layers, "characters": characters,
         "camera": {"x": 640, "y": 400, "zoom": 1}, "actors": actors, "props": [], "tracks": tracks,
         "script": sorted(script, key=lambda a: a["at"])}
(D / "allcast.scene.json").write_text(json.dumps(scene, ensure_ascii=False), encoding="utf-8")
for n in POINT:                                           # the scaled arms' elbow patches
    add_elbow_tracks(D / "allcast.scene.json", n, sides="L", fps=FPS)
print("ok", len(tracks), "tracks")
