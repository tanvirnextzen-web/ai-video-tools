"""Pilot (17.5 s, 3 shots): Arif, Puchu, Karim at Karim's tea stall. Lines from the approved script
"টান দিলেই আসে!" (Arif's from proof v4). The fix plan's step 1: staging, shadows, parallax, camera.

    python make_pilot.py        # writes pilot.scene.json (from cartoon/.venv, PYTHONUTF8=1)

0.0-5.0   A  wide three-shot, a slow truck right + push. Puchu taps the magnet: "টান দিলেই আসে!";
             a spoon flies off Karim's counter to it; Karim: "আরে! আমার চামচ!"
5.0-9.6   B  close-up on Puchu, a slow push, the set soft (depth of field):
             "চিন্তা কইরো না। টান দিলেই আসে!"; another spoon lands
9.6-17.5  C  two-shot on Karim and Arif, a slow push: Karim counts the spoons going
             ("একটা গেল..." "দুইটা গেল..." "তিনটা!"); Arif catches the third:
             "পুচু, আমি ধরে রেখেছি।"; it tugs him and slips out of his fist

Staging: Karim behind his counter (upstage), Arif and Puchu downstage, the magnet between them;
nobody crosses anybody (tests/test_pilot.py and tools/qa/staging_qa.py check it per frame).
The line timings are placeholders until the voices are in (step 2): the mouths come from the text
(tools/layers/bn_visemes.py) over each line's slot.
"""
import json, math, pathlib, sys

D = pathlib.Path(__file__).resolve().parent
RIGS = D.parent
sys.path.insert(0, str(D.parents[1] / "tools/layers"))
from bn_visemes import cues as bn_cues  # noqa: E402
from rigkit import add_elbow_tracks, add_joint_tracks  # noqa: E402

W, H, FPS = 1280, 720, 24
# The performance is keyed on a base clock; with the voices in (voice-timeline.json, voice_pilot.py)
# the lines take their real lengths, and everything from SHIFT_AT on moves by SHIFT so the counting
# line ("দুইটা গেল...", 2.1 s spoken) ends before "তিনটা!".
VOICES = D / "voice-timeline.json"
VT = {l["text"]: l for l in json.loads(VOICES.read_text(encoding="utf-8"))["lines"]} if VOICES.exists() else {}
SHIFT_AT, SHIFT = 12.6, (0.9 if VT else 0.0)
rt = lambda t: round(t + SHIFT, 4) if t >= SHIFT_AT else t
DUR = rt(17.3 if VT else 17.5)
E, OUT, IO, IN = "sineInOut", [0.33, 1, 0.68, 1], [0.65, 0, 0.35, 1], [0.5, 0, 0.75, 0]
CUT_B, CUT_C = 5.0, 9.6

# ------------------------------------------------------------------ cast: x, feet y, figure height
ORIGIN_Y = {"arif": 694, "puchu": 590, "karim": 742}
WIDTH = {"arif": 286, "puchu": 355, "karim": 371}
CAST = {"karim": (175, 610, 300, 6), "arif": (470, 682, 215, 8), "puchu": (730, 684, 110, 8)}
SC = {n: round(h / ORIGIN_Y[n], 4) for n, (_, _, h, _) in CAST.items()}

# ------------------------------------------------------------------ lines (approved script; slots until the voices)
LINES = [  # (actor, text, at, duration)
    ("puchu", "টান দিলেই আসে!", 0.6, 1.35),
    ("karim", "আরে! আমার চামচ!", 2.6, 2.0),
    ("puchu", "চিন্তা কইরো না। টান দিলেই আসে!", 5.4, 2.6),
    ("karim", "একটা গেল...", 9.9, 1.24),
    ("karim", "দুইটা গেল...", 11.4, 1.2),
    ("karim", "তিনটা!", 12.8, 0.56),
    ("arif", "পুচু, আমি ধরে রেখেছি।", 14.0, 1.9),
]

# ------------------------------------------------------------------ set: the vector set, depths spread wider
src = json.loads((RIGS / "tv-proof-15s-newcode/scene.json").read_text(encoding="utf-8"))
DEPTH = {"sky": 0.08, "hills": 0.25, "houses": 0.5, "veranda": 0.8, "stall": 1.0, "counter-front": 1.0,
         "ground": 1.0, "fg": 1.35}
layers = [dict(l, parallax=DEPTH[l["id"]]) for l in src["layers"] if l["id"] in DEPTH]


def shadow(id_, x, y, rx, ry, core=0.46, soft=0.24):
    """A contact shadow: a dark core and a wider soft penumbra (both on the ground plane)."""
    return {"id": id_, "z": -5, "x": x, "y": y,
            "art": (f"<ellipse cx='0' cy='0' rx='{rx * 1.45:.1f}' ry='{ry * 1.6:.1f}' fill='#3a2410' opacity='{soft}'/>"
                    f"<ellipse cx='0' cy='0' rx='{rx:.1f}' ry='{ry:.1f}' fill='#2a1808' opacity='{core}'/>")}


for n in ("arif", "puchu"):
    x, g, h, _ = CAST[n]
    rx = WIDTH[n] * SC[n] * 0.4
    layers.append(shadow(f"sh_{n}", x, g + 1, rx, max(4.5, rx * 0.16)))
layers.append(shadow("sh_counter", 172, 622, 168, 7, core=0.34, soft=0.18))      # under the counter's front
layers.append(dict(shadow("sh_pile", 696, 691, 30, 4.5, core=0.4, soft=0.2), opacity=0))  # the spoons' heap

# ------------------------------------------------------------------ props (the approved storyboard's art, unchanged)
old = {p["id"]: p for p in json.loads((RIGS / "tan-dilei-ashe/scene-final.json").read_text(encoding="utf-8"))["props"]}
MAG = (694, 686)
props = [{"id": "magnet", "art": old["magnet"]["art"], "x": MAG[0], "y": MAG[1], "rotation": -62, "scale": 0.8, "z": 7.5}]
layers.append(shadow("sh_magnet", MAG[0] + 2, MAG[1] + 6, 15, 3.2, core=0.4, soft=0.2))
SPOON0 = {i: (78 + 34 * (i - 1), 446) for i in range(1, 6)}
R0 = 52            # lying on the counter (the art stands at 38°), clear of Karim's chest
for i in range(1, 6):
    props.append({"id": f"spoon{i}", "art": old[f"spoon{i}"]["art"], "x": SPOON0[i][0], "y": SPOON0[i][1],
                  "rotation": R0, "scale": 0.6, "z": 9.6})

tracks, script = {}, []


def T(ch, keys, retime=True):
    tracks[ch] = [[rt(k[0])] + list(k[1:]) for k in keys] if retime else keys


def flight(i, t0, path, off):
    """Spoon i: a wobble on the counter, then off along `path` [(t, x, y)], one turn over, landing
    lying down again (`off` degrees from flat)."""
    spin = 360 + off
    x0, y0 = SPOON0[i]
    xs, ys = [[0, x0], [t0, x0]], [[0, y0], [t0, y0]]
    rs = [[0, R0], [t0 - 0.2, R0], [t0 - 0.13, R0 - 9, E], [t0 - 0.06, R0 + 8, E], [t0, R0, E]]
    for k, (t, x, y) in enumerate(path):
        last = k == len(path) - 1
        xs.append([t, x, E if not last else IN])
        ys.append([t, y, OUT if k == 0 else IN])
        rs.append([t, round(R0 + spin * (k + 1) / len(path), 1), E])
    T(f"props.spoon{i}.x", xs)
    T(f"props.spoon{i}.y", ys)
    T(f"props.spoon{i}.rotation", rs)


# spoon 1 (shot A), spoon 2 (B), 3 and 4 (C, out of the shot to the right): an arc over Arif to the magnet
flight(1, 1.6, [(1.95, 430, 372), (2.3, 682, 690)], 16)
flight(2, 7.65, [(8.0, 430, 372), (8.35, 694, 692)], -22)
flight(3, 10.2, [(10.55, 430, 372), (10.9, 710, 690)], 8)
flight(4, 11.7, [(12.05, 430, 372), (12.4, 700, 694)], -12)
# the heap's shadow darkens as spoons land on it
T("layers.sh_pile.opacity", [[0, 0], [2.28, 0], [2.32, 0.55], [8.33, 0.55], [8.37, 0.75], [10.88, 0.75], [10.92, 0.9], [12.4, 0.9], [12.44, 1.0]])

# ------------------------------------------------------------------ Arif's catch: the right arm solved to the spoon (FK, so the elbow
# patches bake from real angles), then held; the spoon sits in the grip while held
AX, AY, _, _ = CAST["arif"]
S_A = SC["arif"]
SH_R = (-84, -354)
U0 = (-21, 82)               # upper arm, shoulder -> elbow (setup)
F0 = (-15 - 1.35, 68 + 27)   # forearm + palm (the grip anchor): elbow -> palm


def _ang(v):
    return math.degrees(math.atan2(v[1], v[0]))


def _rot(v, a):
    c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
    return (v[0] * c - v[1] * s, v[0] * s + v[1] * c)


def solve_r(tx, ty, body=0.0):
    """armU_R, armL_R rotations putting Arif's right palm on scene point (tx, ty), the body leaning `body`."""
    t = ((tx - AX) / S_A, (ty - AY) / S_A)
    s = _rot(SH_R, body)
    d = (t[0] - s[0], t[1] - s[1])
    lu, lf, dd = math.hypot(*U0), math.hypot(*F0), math.hypot(*d)
    dd = min(dd, lu + lf - 1e-3)
    a = math.degrees(math.acos((lu * lu + dd * dd - lf * lf) / (2 * lu * dd)))
    base = _ang(d)
    au = base - a                                     # the elbow below the hand (the wave's way of bending)
    e = (s[0] + lu * math.cos(math.radians(au)), s[1] + lu * math.sin(math.radians(au)))
    af = _ang((t[0] - e[0], t[1] - e[1]))
    ru = au - _ang(U0) - body
    rl = af - _ang(F0) - body - ru
    wrap = lambda x: (x + 180) % 360 - 180
    return round(wrap(ru), 2), round(wrap(rl), 2)


def palm_r(ru, rl, body=0.0):
    s = _rot(SH_R, body)
    u = _rot(U0, body + ru)
    f = _rot(F0, body + ru + rl)
    return (round(AX + S_A * (s[0] + u[0] + f[0]), 1), round(AY + S_A * (s[1] + u[1] + f[1]), 1))


CATCH = (398, 575)
GRAB_T, REL_T = 13.4, 16.2
ru_c, rl_c = solve_r(*CATCH)
# the tug: the magnet pulls the spoon (to the viewer's right); the hand jerks that way, the body leans
TUG = [(13.62, 404, 577, 1.5), (13.8, 399, 575, 0.8), (14.05, 406, 578, 2.0), (14.3, 401, 576, 1.2), (14.6, 408, 579, 2.4),
       (14.9, 402, 576, 1.6), (15.2, 409, 580, 2.8), (15.5, 404, 577, 2.0), (15.8, 410, 580, 3.0), (16.05, 412, 581, 3.4)]
armU, armL, body = ([[0, 0], [12.9, 0], [12.97, -9, E]], [[0, 0], [12.92, 0], [13.0, -14, E]], [[0, 0], [13.45, 0]])
armU.append([13.22, ru_c + 4, OUT]); armL.append([13.24, rl_c - 6, OUT])        # out a little past it
armU.append([GRAB_T, ru_c, E]); armL.append([GRAB_T, rl_c, E])
for t, x, y, lean in TUG:
    u, l = solve_r(x, y, lean)
    armU.append([t, u, E]); armL.append([t, l, E]); body.append([t, lean, E])
u_rel, l_rel = armU[-1][1], armL[-1][1]
REL_AT = palm_r(u_rel, l_rel, TUG[-1][3])
# let go: the arm flies after the spoon then swings back; the body overshoots back and settles
armU += [[16.32, u_rel - 14, OUT], [16.62, 8, E], [16.95, -3, E], [17.25, 0, E]]
armL += [[16.32, l_rel + 18, OUT], [16.62, 16, E], [16.95, -5, E], [17.25, 0, E]]   # past rest, back
body += [[16.3, 4.2, OUT], [16.55, -2.2, E], [16.85, 0.8, E], [17.15, 0, E]]
T("actors.arif.bones.armU_R.rotation", armU)
T("actors.arif.bones.armL_R.rotation", armL)
T("actors.arif.bones.body.rotation", body)
# the other arm swings out for balance while he is pulled
T("actors.arif.bones.armU_L.rotation", [[0, 0], [13.45, 0], [13.6, 3, E], [13.95, -14, OUT], [15.0, -10, E], [15.9, -16, E],
                                        [16.3, -6, E], [16.6, -12, E], [17.0, 0, E]])
T("actors.arif.bones.armL_L.rotation", [[0, 0], [13.5, 0], [13.58, 3, E], [14.0, -18, OUT], [15.9, -22, E], [16.4, -8, E], [17.0, 3, E], [17.2, 0, E]])
T("actors.arif.parts.hand_L.variant", [[0, "relaxed"], [13.9, "open"], [16.9, "relaxed"]])
T("actors.arif.parts.hand_R.variant", [[0, "relaxed"], [13.05, "open"], [16.7, "relaxed"]])
# spoon 5: off the counter into his hand, then (let go) on to the magnet out of the shot
x5, y5 = SPOON0[5]
T("props.spoon5.x", [[0, x5], [13.0, x5], [13.22, 300, E], [GRAB_T, CATCH[0], IN], [REL_T, REL_AT[0]], [16.6, 714, IN]])
T("props.spoon5.y", [[0, y5], [13.0, y5], [13.22, 452, OUT], [GRAB_T, CATCH[1], IN], [REL_T, REL_AT[1]], [16.6, 690, IN]])
T("props.spoon5.rotation", [[0, R0], [12.8, R0], [12.87, R0 - 9, E], [12.94, R0 + 8, E], [13.0, R0, E], [GRAB_T, 150, E], [REL_T, 150],
                            [16.6, 400, IN]])
script += [{"at": rt(GRAB_T), "actor": "arif", "action": "grab", "prop": "spoon5", "anchor": "grip_R"},
           {"at": rt(REL_T), "actor": "arif", "action": "release", "prop": "spoon5"}]

# Arif's face and head: looks at whoever acts, follows the spoons
T("actors.arif.bones.head.rotation", [[0, 0], [0.55, 0], [0.62, -0.6, E], [0.95, 3, OUT], [1.5, 3], [1.58, 3.5, E], [1.75, -2.5, OUT],
                                      [2.05, 3.2, E], [2.4, 3], [2.55, -3, OUT], [4.3, -2.6, E], [4.45, 2.5, E], [5.0, 2.5],
                                      [9.7, 2.5], [9.85, -3, OUT], [10.3, -2.5], [10.6, 2, E], [11.0, -2.6, E], [11.7, -2.6], [12.1, 2, E],
                                      [12.5, -2.5, E], [13.0, -2.5], [13.15, -4, OUT], [13.5, -1.5, E], [14.0, -1.5], [14.3, 1.5, E],
                                      [14.9, -1, E], [15.4, 1.8, E], [15.9, -1.2, E], [16.3, 3.5, OUT], [16.8, 2, E], [17.2, -2.5, E]])
T("actors.arif.parts.brows.variant", [[0, "rest"], [1.55, "raised"], [2.9, "rest"], [4.1, "raised"], [4.6, "rest"],
                                      # listening to Karim count: a lift on each spoon gone
                                      [9.95, "raised"], [10.7, "rest"], [11.5, "raised"], [12.3, "rest"],
                                      [12.85, "raised"], [13.45, "angry"], [16.25, "raised"], [17.1, "rest"]])
T("actors.arif.parts.mouth.variant", [[0, "rest"], [1.9, "o"], [2.4, "rest"], [4.2, "smile"], [4.9, "rest"],
                                      [13.3, "closed"], [13.95, "rest"], [16.3, "o"], [17.0, "rest"]])

# ------------------------------------------------------------------ Karim behind his counter
T("actors.karim.bones.head.rotation", [[0, 0], [1.45, 0], [1.55, -1.5, E], [1.75, 2.5, OUT], [2.2, 4, E], [2.5, 3.5],
                                       [2.6, 2.6, E], [3.0, -1.5, OUT], [3.6, 1.5, E], [4.3, 3.5, E], [4.9, 2], [9.7, 2],
                                       [9.85, -2, E], [10.25, 3, OUT], [10.9, 2, E], [11.4, -1.5, E], [11.8, 3.2, OUT], [12.5, 1.5, E],
                                       [12.75, -1.5, E], [12.9, 2, OUT], [13.3, 4, E], [14.2, 3.5], [15.0, 2.5, E], [15.9, 3.5, E],
                                       [16.3, 1, E], [16.45, 4.5, OUT], [17.2, 3, E]])
# "আরে!": a dip, both hands up open by the head (left three frames after right), then the left points at the magnet
T("actors.karim.bones.armU_R.rotation", [[0, 0], [2.42, 0], [2.5, -7, E], [2.72, 30, OUT], [2.85, 27, E], [3.55, 26], [3.72, 3, E], [3.95, 0, E],
                                         [12.66, 0], [12.74, -7, E], [12.95, 32, OUT], [13.1, 29, E], [13.8, 27], [13.97, 3, E], [14.25, 0, E],
                                         [16.28, 0], [16.34, -6, E], [16.52, 30, OUT], [16.65, 27, E], [17.1, 24]])
T("actors.karim.bones.armL_R.rotation", [[0, 0], [2.45, 0], [2.53, -10, E], [2.78, 122, OUT], [2.9, 116, E], [3.55, 112], [3.72, 96, E], [3.95, 0, E],
                                         [12.68, 0], [12.76, -10, E], [13.0, 124, OUT], [13.15, 118, E], [13.8, 112], [13.97, 96, E], [14.25, 0, E],
                                         [16.3, 0], [16.36, -9, E], [16.56, 120, OUT], [16.7, 114, E], [17.1, 110]])
T("actors.karim.bones.armU_L.rotation", [[0, 0], [2.55, 0], [2.63, 7, E], [2.85, -30, OUT], [2.98, -27, E], [3.58, -26],
                                         [3.66, -21, E], [3.88, -58, OUT], [3.98, -55, E], [4.5, -54], [4.62, -58, E], [4.95, 0, E],
                                         [9.95, 0], [10.0, 5, E], [10.2, -28, OUT], [10.3, -26, E], [11.25, -25], [11.4, -22, E],
                                         [11.55, -30, OUT], [12.5, -28], [12.7, 2, E],
                                         [12.79, 0], [12.87, 7, E], [13.08, -32, OUT], [13.22, -29, E], [13.9, -27], [14.3, 0, E],
                                         [16.33, 0], [16.4, 6, E], [16.6, -30, OUT], [16.73, -27, E], [17.1, -25]])
T("actors.karim.bones.armL_L.rotation", [[0, 0], [2.58, 0], [2.66, 10, E], [2.92, -122, OUT], [3.05, -116, E], [3.5, -112],
                                         [3.68, -34, E], [3.88, -14, OUT], [3.98, -17, E], [4.5, -18], [4.95, 0, E],
                                         [9.97, 0], [10.03, 8, E], [10.24, -112, OUT], [10.34, -106, E], [11.25, -104], [11.4, -96, E],
                                         [11.58, -112, OUT], [12.5, -106], [12.7, 4, E],
                                         [12.81, 0], [12.89, 10, E], [13.12, -124, OUT], [13.26, -118, E], [13.9, -112], [14.3, 0, E],
                                         [16.35, 0], [16.42, 9, E], [16.63, -120, OUT], [16.76, -114, E], [17.1, -110]])
T("actors.karim.parts.hand_R.variant", [[0, "relaxed"], [2.7, "open"], [3.9, "relaxed"], [12.93, "open"], [14.2, "relaxed"],
                                        [16.5, "open"]])
T("actors.karim.parts.hand_L.variant", [[0, "relaxed"], [2.83, "open"], [3.75, "point"], [4.85, "relaxed"], [10.15, "point"],
                                        [11.5, "open"], [12.65, "relaxed"], [13.05, "open"], [14.25, "relaxed"], [16.58, "open"]])
T("actors.karim.parts.mouth.variant", [[0, "rest"], [1.75, "o"], [2.45, "rest"], [13.4, "o"], [13.95, "rest"], [16.35, "wide"],
                                       [17.0, "o"]])

# ------------------------------------------------------------------ Puchu: taps the magnet, talks, looks, smiles
def tap(t0):
    """The right front paw (viewer's left): a dip, up (foreshortened), a slap down on the magnet, a settle."""
    return ([[t0, 1], [t0 + 0.1, 1.03, E], [t0 + 0.3, 0.77, OUT], [t0 + 0.42, 0.79, E], [t0 + 0.52, 1.03, IN], [t0 + 0.6, 1.0, E]],
            [[t0 + 0.08, 0], [t0 + 0.3, -5, OUT], [t0 + 0.5, 2, IN], [t0 + 0.6, 0, E]])


ts1, tr1 = tap(0.25)
ts2, tr2 = tap(6.95)
T("actors.puchu.bones.leg_L.scaleX", [[0, 1]] + ts1 + ts2)
T("actors.puchu.bones.leg_L.rotation", [[0, 0]] + tr1 + tr2)
T("actors.puchu.bones.head.rotation", [[0, 0], [0.6, 0], [0.7, 1, E], [1.0, -3, OUT], [1.5, 2, E], [1.95, 0, E], [2.35, 3, OUT],
                                       [2.5, -1, E], [2.62, -4, E], [3.3, -5, E], [4.4, -4.5], [4.6, 2, OUT], [5.0, 1.5],
                                       [5.4, 1.5], [5.5, -3, OUT], [6.1, -2, E], [6.55, 4, OUT], [6.9, 3, E], [7.3, -2, IO],
                                       [7.9, 2, E], [8.4, -1, E], [8.6, 4, OUT], [9.2, 2.5, E], [9.6, 3],
                                       [12.0, 3], [12.5, -3, E], [14.5, -3], [15.0, 1, E], [17.5, 1]])
T("actors.puchu.bones.ear_L.rotation", [[0, 0], [0.95, 0], [1.0, 2, E], [1.08, -10, OUT], [1.2, 2, E], [1.32, 0, E],
                                        [2.62, 0], [2.7, -6, E], [3.9, -5], [4.2, 0, E],
                                        [6.5, 0], [6.55, 2, E], [6.63, -11, OUT], [6.75, 2, E], [6.88, 0, E],
                                        [8.45, 0], [8.5, -2, E], [8.58, 9, OUT], [8.7, -1, E], [8.82, 0, E]])
T("actors.puchu.bones.ear_R.rotation", [[0, 0], [2.32, 0], [2.37, -2, E], [2.45, 10, OUT], [2.57, -2, E], [2.7, 0, E],
                                        [7.45, 0], [7.5, -2, E], [7.58, 10, OUT], [7.7, -2, E], [7.82, 0, E]])
T("actors.puchu.parts.mouth.variant", [[0, "rest"], [2.35, "smile3"], [3.2, "rest"], [4.55, "smile3"], [5.3, "rest"],
                                       [8.45, "smile3"], [9.6, "smile3"], [12.5, "rest"]])
tail1, tail2 = [], []
for i in range(0, int(DUR * FPS) + 1, 3):
    t = i / FPS
    amp = 1.7 if (2.3 < t < 3.6 or 8.4 < t < 9.6) else 1.0          # a swish when a spoon lands
    tail1.append([round(t, 3), round(6 * amp * math.sin(2 * math.pi * t / 2.6), 2)])
    tail2.append([round(t, 3), round(16 * amp * math.sin(2 * math.pi * (t - 0.65) / 2.6), 2)])
tail1[0][1] = tail2[0][1] = 0.0
T("actors.puchu.bones.tail1.rotation", tail1, retime=False)
T("actors.puchu.bones.tail2.rotation", tail2, retime=False)

# ------------------------------------------------------------------ weight (step 3)
# Every action goes through the body, not just the arm: the body squash (along the body bone, from
# the feet: shoulders, head and arms ride on it, so the breath and the hip move as one) is keyed per
# beat as a wind-up 2-3 frames before the move, an overshoot as it goes, a settle.
WINDUP = 0.1   # 2.4 frames


def weight(beats):
    """beats: (t, wind, go) = the move starts at t; the body squashes to `wind` over the WINDUP before
    it, reaches `go` 0.2 s after, passes back a third the other way and settles."""
    keys = [[0, 0]]
    for t, wind, go in beats:
        keys += [[round(t - WINDUP, 3), 0], [t, wind, E], [round(t + 0.2, 3), go, OUT],
                 [round(t + 0.38, 3), round(-go / 3, 4), E], [round(t + 0.56, 3), 0, E]]
    return keys


def settle(keys, at, over, after=0.15):
    """The key at `at` (an arm coming back to rest) overshoots to `over`, then settles at rest."""
    i = next(i for i, k in enumerate(keys) if k[0] == at)
    keys[i:i + 1] = [[at, over, E], [round(at + after, 3), keys[i][1], E]]
    return keys


# Karim: a crouch before each burst (arms up, pointing, counting), a stretch as it goes
T("actors.karim.bones.body.squash", weight([(2.5, -0.03, 0.025), (3.66, -0.012, 0.012), (10.0, -0.02, 0.018),
                                            (11.4, -0.012, 0.012), (12.74, -0.03, 0.025), (16.34, -0.03, 0.025)]))
# and leans with them: back from the shock, then towards the magnet he points at
T("actors.karim.bones.body.rotation", [[0, 0], [2.4, 0], [2.5, 0.4, E], [2.75, -1.3, OUT], [3.55, -1.1], [3.75, 1.4, OUT], [4.6, 1.2],
                                       [5.0, 0, E], [9.9, 0], [10.0, -0.3, E], [10.22, 1.2, OUT], [12.5, 1.0], [12.64, 0.4, E],
                                       [12.97, -1.4, OUT], [13.9, -1.1], [14.3, 0.3, E], [14.45, 0, E],
                                       [16.24, 0], [16.34, 0.4, E], [16.56, -1.3, OUT], [17.1, -1.1]])
# Karim's arms coming down overshoot rest and settle (they used to stop dead)
for ch, pts in {"armU_R": [(3.95, -2), (14.25, -2)], "armL_R": [(3.95, -6), (14.25, -6)],
                "armU_L": [(4.95, 3), (14.3, 3)], "armL_L": [(4.95, 2), (14.3, 6)]}.items():
    keys = tracks[f"actors.karim.bones.{ch}.rotation"]
    for at, over in pts:
        settle(keys, rt(at), over)
# Arif: a crouch as his arm winds up for the spoon, a stretch into the reach; a stagger when it slips
T("actors.arif.bones.body.squash", weight([(12.97, -0.025, 0.02), (16.3, -0.02, 0.02)]))
# Puchu: the body rises with the paw and squashes as it slaps the magnet
T("actors.puchu.bones.body.squash", weight([(0.38, 0.02, -0.04), (7.08, 0.02, -0.04)]))   # paw up 0.35, slap 0.55

# ------------------------------------------------------------------ the lines
for actor, text, at, dur in LINES:
    v = VT.get(text)
    if v:   # the voice's own length and mouth (cues warped onto its speech, following its loudness)
        assert v["speaker"] == actor, (text, v["speaker"])
        dur, cues = v["dur"], v["cues"]
    else:
        cues = bn_cues(text, dur)
    script.append({"at": rt(at), "actor": actor, "action": "say", "text": text, "duration": dur, "bubble": False,
                   "cues": cues})

# ------------------------------------------------------------------ camera: three shots, each a slow move (no zoom on a line-up)
H1 = CUT_B - 0.01
H2 = CUT_C - 0.01
T("camera.x", [[0, 410], [H1, 440, E], [CUT_B, 748], [H2, 752, E], [CUT_C, 312], [DUR, 300, E]], retime=False)
T("camera.y", [[0, 500], [H1, 496, E], [CUT_B, 624], [H2, 622, E], [CUT_C, 470], [DUR, 466, E]], retime=False)
T("camera.zoom", [[0, 1.48], [H1, 1.56, E], [CUT_B, 4.4], [H2, 4.68, E], [CUT_C, 1.85], [DUR, 1.94, E]], retime=False)
# depth of field: the set soft behind the close-up, a little in the two-shot
T("camera.blur", [[0, 0], [H1, 0], [CUT_B, 2.6], [H2, 2.6], [CUT_C, 1.4], [DUR, 1.4]], retime=False)

actors = [{"id": n, "character": n, "x": x, "y": g, "scale": SC[n], "z": z, "seed": 11 + 7 * i}
          for i, (n, (x, g, h, z)) in enumerate(CAST.items())]
scene = {"format": "toon-scene", "version": 1, "width": W, "height": H, "fps": FPS, "background": "#ffe9c4",
         "duration": DUR, "layers": layers, "characters": {n: f"../rig-{n}/{n}-rig.toon.json" for n in CAST},
         "camera": {"x": 410, "y": 500, "zoom": 1.48, "focus": 1, "focusRange": 0.6},
         "lighting": {"vignette": {"color": "#3a2410", "opacity": 0.22}},
         "actors": actors, "props": props, "tracks": tracks, "script": sorted(script, key=lambda a: a["at"])}
out = D / "pilot.scene.json"
out.write_text(json.dumps(scene, ensure_ascii=False), encoding="utf-8")
add_elbow_tracks(out, "arif", fps=FPS)
add_elbow_tracks(out, "karim", fps=FPS)
add_joint_tracks(out, "puchu", {"tailj": ("tail2", True)}, fps=FPS)
print("ok", len(tracks), "tracks; catch", CATCH, (ru_c, rl_c), "release at", REL_AT)
