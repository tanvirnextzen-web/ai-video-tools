"""Karim's 8 s performance for the hybrid proof, rendered on a transparent canvas (the stage
puts it in the painted set). Shots are the stage's; the acting here runs straight through.

0.0-1.0   at rest, breathing; a blink; he notices someone off to the left (head leads)
1.0-3.0   he lifts his right hand and waves while he calls "আসেন চাচা, এক কাপ চা খান!" (lip cues,
          audio off); elbow out, forearm up and swinging in arcs
3.0-5.4   a blink on the turn, the wave turns into a point at his stall: "গরম গরম চা!"
5.4-8.0   the left hand comes up open (inviting), "বসেন, বসেন!", nods, and settles

Two layers on one clock:
  acted   keyed poses: every move starts with a 2-3 frame pull the other way (anticipation),
          leaves fast and lands slow (cubic ease-out), overshoots a little and settles; the
          forearm follows its upper arm 2-3 frames late (overlap), the head leads the arms
  bus     computed from the acted poses as the engine samples them (tools/layers/sample_tracks.ts):
          breathing (the body stretches 0.4 % at 0.33 Hz, the head follows a beat later), weight
          (the body leans away from a raised arm, that shoulder lifts), the gamchha (a damped
          spring hung from his shoulder: it lags the body and swings back), and the contact
          shadow under the feet (public/motion.json, read by the stage)
"""
import json, math, pathlib, sys

D = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(D.parents[1] / "tools/layers"))
from rigkit import add_elbow_tracks, sample_tracks  # noqa: E402

W, H = 1300, 1000           # canvas; Karim's feet at (650, 985), room for both arms out
SC = 1.25
FPS, DUR = 24, 8.0
N = int(FPS * DUR)
A = "actors.karim."
# easings: out of a pose fast, into the next slow; a little past the mark and back
OUT = [0.33, 1, 0.68, 1]           # cubic ease-out
IO = [0.65, 0, 0.35, 1]            # cubic ease-in-out
BACK = "backOut"                   # ease-out with ~10 % overshoot


def cues(seq, dur):
    n = int(dur / 0.13)
    return [{"start": round(i * 0.13, 2), "end": round(i * 0.13 + 0.11, 2), "value": seq[i % len(seq)]} for i in range(n)]


def blink(t):
    """A blink: half-closed 1 frame, closed 2, half 1."""
    f = 1 / FPS
    return [[round(t, 4), "half"], [round(t + f, 4), "closed"], [round(t + 3 * f, 4), "half"], [round(t + 4 * f, 4), "open"]]


acted = {
    # right arm (viewer's left): a pull down and in, then up and out into the wave, an overshoot
    # that settles; the upper arm rides the wave a little; a pull before the point, the point lands
    # past its mark and settles; down with a small dip past rest
    "bones.armU_R.rotation": [[0, 0], [0.80, 0], [0.93, -5, IO], [1.30, 57, OUT], [1.50, 52, IO],
                              [1.90, 55, IO], [2.40, 50, IO], [2.85, 53, IO], [3.05, 47, IO], [3.35, 70, BACK],
                              [3.60, 66, IO], [4.40, 64, IO], [5.00, 65, IO], [5.15, 68, IO], [5.65, -2.5, IO], [5.90, 0, IO]],
    # the forearm 2-3 frames behind: straightens a touch first, folds up with the lift, swings in
    # arcs (eased both ways), folds back before the point and snaps out past it
    "bones.armL_R.rotation": [[0, 0], [0.86, 0], [1.00, -6, IO], [1.42, 121, OUT], [1.58, 113, IO],
                              [1.82, 126, IO], [2.07, 102, IO], [2.32, 124, IO], [2.57, 101, IO], [2.82, 118, IO],
                              [3.08, 128, IO], [3.34, 13, BACK], [3.58, 20, IO], [4.60, 17, IO], [5.20, 24, IO],
                              [5.75, 0, IO], [6.00, 2, IO], [6.20, 0, IO]],
    "parts.hand_R.variant": [[0, "relaxed"], [1.20, "open"], [3.22, "point"], [5.45, "relaxed"]],
    # left arm (viewer's right): a pull the other way, up open and inviting with a settle, a small
    # bob on each "বসেন", down at the end
    "bones.armU_L.rotation": [[0, 0], [5.28, 0], [5.42, 4, IO], [5.85, -34, OUT], [6.05, -30, IO],
                              [6.45, -27, IO], [6.85, -31, IO], [7.25, -28, IO], [7.45, -32, IO], [7.95, 0.5, IO], [8.0, 0]],
    "bones.armL_L.rotation": [[0, 0], [5.34, 0], [5.48, 6, IO], [5.94, -101, OUT], [6.14, -92, IO],
                              [6.52, -88, IO], [6.92, -96, IO], [7.30, -89, IO], [7.52, -95, IO], [8.0, 0, IO]],
    "parts.hand_L.variant": [[0, "relaxed"], [5.62, "open"], [7.72, "relaxed"]],
    # head: leads every action; a dip before the look, nods on the stressed words (kept within
    # +-3 degrees: past that the gamchha corner under his jaw shows)
    "bones.head.rotation": [[0, 0], [0.62, 0], [0.74, 1.0, IO], [1.02, -2.8, OUT], [1.30, -2.3, IO],
                            [1.70, -1.4, IO], [2.10, -2.6, IO], [2.50, -1.6, IO], [2.90, -2.2, IO],
                            [3.12, -3.0, IO], [3.45, 2.4, BACK], [3.80, 1.8, IO], [4.20, 2.6, IO], [4.60, 1.4, IO],
                            [5.00, 2.0, IO], [5.30, 2.3, IO], [5.50, 0.6, IO], [5.90, -2.4, OUT],
                            [6.25, -0.8, IO], [6.55, -2.5, IO], [6.85, -0.6, IO], [7.15, -2.2, IO], [7.55, -0.4, IO], [8.0, 0, IO]],
    "parts.eyes.variant": [[0, "open"], *blink(0.55), *blink(3.08), *blink(4.85), *blink(7.02)],
}

scene = {
    "format": "toon-scene", "version": 1, "width": W, "height": H, "fps": FPS, "background": "#00000000",
    "layers": [], "duration": DUR,
    "characters": {"karim": "../rig-karim/karim-rig.toon.json"},
    "camera": {"x": W // 2, "y": H // 2, "zoom": 1},
    "actors": [{"id": "karim", "character": "karim", "x": W // 2, "y": 985, "scale": SC, "z": 1}],
    "props": [],
    "tracks": {A + k: v for k, v in acted.items()},
    "script": [
        {"at": 1.2, "actor": "karim", "action": "say", "text": "আসেন চাচা, এক কাপ চা খান!", "duration": 1.7, "bubble": False,
         "cues": cues(["C", "B", "D", "B", "X", "C", "E", "B", "C", "X", "B", "D", "C"], 1.7)},
        {"at": 3.5, "actor": "karim", "action": "say", "text": "গরম গরম চা!", "duration": 1.2, "bubble": False,
         "cues": cues(["G", "C", "B", "D", "X", "G", "C", "D", "B"], 1.2)},
        {"at": 6.0, "actor": "karim", "action": "say", "text": "বসেন, বসেন!", "duration": 1.0, "bubble": False,
         "cues": cues(["B", "E", "C", "X", "B", "E", "C"], 1.0)},
    ],
}
out = D / "karim-perf.scene.json"
out.write_text(json.dumps(scene, ensure_ascii=False), encoding="utf-8")

# ---------------------------------------------------------------- the bus (one clock)
names = [A + "bones.armU_R.rotation", A + "bones.armU_L.rotation", A + "bones.head.rotation"]
v = sample_tracks(out, names)
uR, uL, hd = (v[n] for n in names)
t = [i / FPS for i in range(N + 1)]
BREATH = 3.0                                     # s per breath
br = [math.sin(2 * math.pi * x / BREATH) for x in t]
lift_R = [max(0.0, min(1.0, a / 90)) for a in uR]          # how far each arm is raised, 0..1
lift_L = [max(0.0, min(1.0, -a / 90)) for a in uL]
# the body: a breath (scaleX runs along the body bone, i.e. up; scaleY across it, a little wider),
# and a lean away from the raised arm (his right arm up: the top goes to screen right, clockwise)
body_sx = [1 + 0.004 * b for b in br]
body_sy = [1 + 0.002 * b for b in br]
lean = [0.9 * r - 0.9 * l for r, l in zip(lift_R, lift_L)]
# shoulders lift with their arm (+x on an arm bone is along its parent, the body bone: up)
sh_R = [3.5 * r for r in lift_R]
sh_L = [3.5 * l for l in lift_L]
# the head follows the breath a beat late
head = [h + 0.5 * math.sin(2 * math.pi * x / BREATH - 0.8) for h, x in zip(hd, t)]

# the gamchha: a damped spring (1.1 Hz, damping 0.3) pulling its angle towards the body's; its
# hang point is pushed about by the lean (the body pivots at the feet), so it lags, then swings back
P = (262 - 191, 205 - 742)                       # hang point from the feet, rig units (y down)
GL = 215.0                                       # its length
KICK = 0.35                                      # px/s^2 at the hang point per deg/s^2 of the left upper arm
w0, zeta = 2 * math.pi * 1.1, 0.3
th, om = 0.0, 0.0
px = []
for i in range(N + 1):
    ph = math.radians(lean[i])
    px.append(P[0] * body_sy[i] * math.cos(ph) - P[1] * body_sx[i] * math.sin(ph))
gam = []
SUB = 8
for i in range(N + 1):
    ax = (px[i + 1] - 2 * px[i] + px[i - 1]) * FPS * FPS if 0 < i < N else 0.0
    # the left shoulder rolls under the gamchha as that arm comes up or down: a push at its top
    # (deg/s^2 of the upper arm, scaled to px/s^2 at the hang point)
    ax += KICK * ((uL[i + 1] - 2 * uL[i] + uL[i - 1]) * FPS * FPS if 0 < i < N else 0.0)
    body_th = -math.radians(lean[i])            # the cloth's angle if it just followed the body
    for _ in range(SUB):
        dt = 1 / (FPS * SUB)
        acc = -w0 * w0 * (th - body_th) - 2 * zeta * w0 * om - ax / GL
        om += acc * dt
        th += om * dt
    # bone rotation (clockwise +: the bottom goes to screen left), relative to the body
    gam.append(max(-4.0, min(4.0, math.degrees(body_th - th))))
gam_lift = [-2.0 * l for l in lift_L]            # rides up with the left shoulder (+x is down this bone)

tr = scene["tracks"]
for b in ("breathe", "sway", "blink"):          # the rig's own idle behaviours: this bus and the keyed blinks replace them
    tr[A + f"behaviors.{b}.mix"] = [[0, 0]]


def dense(vals, nd=3):
    """Every other frame (the engine's spline runs smoothly through them)."""
    return [[round(i / FPS, 4), round(x, nd)] for i, x in enumerate(vals) if i % 2 == 0 or i == N]


tr[A + "bones.body.scaleX"] = dense(body_sx, 5)
tr[A + "bones.body.scaleY"] = dense(body_sy, 5)
tr[A + "bones.body.rotation"] = dense(lean)
tr[A + "bones.armU_R.x"] = dense(sh_R, 2)
tr[A + "bones.armU_L.x"] = dense(sh_L, 2)
tr[A + "bones.head.rotation"] = dense(head)
tr[A + "bones.gamchha.rotation"] = dense(gam)
tr[A + "bones.gamchha.x"] = dense(gam_lift, 2)
out.write_text(json.dumps(scene, ensure_ascii=False), encoding="utf-8")
add_elbow_tracks(out, "karim")                   # the elbow drawn for each frame's bend

# the contact shadow, for the stage: it breathes with him and slides a little towards his lean
# (canvas px of this scene; the stage scales them)
shadow = [{"dx": round(SC * 300 * math.sin(math.radians(lean[i])), 2),
           "sx": round(1 + 0.012 * br[i] + 0.6 * abs(math.radians(lean[i])), 4),
           "op": round(1 - 0.05 * br[i], 4)} for i in range(N + 1)]
(D / "public/motion.json").write_text(json.dumps({"shadow": shadow}), encoding="utf-8")
print("ok", "gamchha", round(min(gam), 2), round(max(gam), 2), "lean", round(min(lean), 2), round(max(lean), 2))
