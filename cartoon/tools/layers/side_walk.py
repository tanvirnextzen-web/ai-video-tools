"""Walk clip + test scene for a human side rig built by side_rig.py (facing right).

`finish_human(doc)` adds, in place and idempotently: IK legs (thigh+shin), the walk clip with its
stride, level feet (their own angle to the floor), mouth visemes, blink and breathe.
`human_walktest(D, name, front)` then writes walktest.scene.json: the side rig stands, walks right,
hands over to the front rig behind a quick squash, talks, turns back and walks out left.

The walk: one cycle = two steps. A planted foot slides back STEP over the stance while the body
moves, so the stride (body travel per cycle) is STEP / STANCE and walkTo's speed matches the feet.
The body bobs down at each contact, the arms swing against the legs with the forearm a little late,
the foot rolls heel -> flat -> toe.
"""
import json
import math
import pathlib

WALK = {"T": 0.92, "STEP": 100.0, "LIFT": 26.0, "STANCE": 0.56, "N": 16, "SWING": 22.0}
VISEMES = {"X": "rest", "A": "closed", "B": "slight", "C": "open", "D": "wide", "E": "o", "F": "o", "G": "smile", "H": "open"}


def _foot(u, w):
    """Near foot at cycle phase u (0 = heel strike, forward): (dx, dy, roll deg)."""
    u %= 1.0
    STEP, LIFT, STANCE = w["STEP"], w["LIFT"], w["STANCE"]
    if u < STANCE:                       # planted: slides back under the travelling body
        k = u / STANCE
        x = STEP * (0.5 - k)
        roll = 12 * (1 - k / 0.18) if k < 0.18 else (-16 * ((k - 0.8) / 0.2) if k > 0.8 else 0.0)
        return x, 0.0, roll
    k = (u - STANCE) / (1 - STANCE)      # swing: back -> forward on an arc
    s = 0.5 - 0.5 * math.cos(math.pi * k)
    x = STEP * (-0.5 + s)
    y = -LIFT * math.sin(math.pi * k) ** 1.2
    roll = -16 * (1 - k / 0.3) if k < 0.3 else 8 * math.sin(math.pi * (k - 0.3) / 0.7)
    return x, y, roll


def _bob(u, w, run):
    """The body's rise (px, up) at cycle phase u, twice a cycle: lowest at mid-stance in a run (the knee
    takes the weight), top in the flight; in a walk lowest at the contacts, top at the passing positions.
    Keyed as bones.body.y = CROUCH - rise: the engine's bone y offset points DOWN (screen y). It was keyed
    -CROUCH + rise, so the crouch that keeps the planted feet in reach lifted the body instead and the
    feet hung over the floor (a runner floated over its shadow)."""
    if run:
        return -9.0 * math.cos(4 * math.pi * (u - w["STANCE"] / 2))
    return -5.0 * math.cos(4 * math.pi * u)


def _crouch_human(doc, w, run=False):
    """How far the body must sink (px) so each planted foot stays in its leg's reach (the engine's IK
    does not stretch a leg: out of reach, the foot falls short and skates). The hip's y here is screen y
    (down), less the body's rise."""
    sk = {b["id"]: b for b in doc["skeleton"]}
    need = 0.0
    for leg, ph in (("N", 0.0), ("F", 0.5)):
        hip, knee, ankle = sk[f"thigh_{leg}"]["from"], sk[f"shin_{leg}"]["from"], sk[f"shin_{leg}"]["to"]
        reach = 0.985 * (math.dist(hip, knee) + math.dist(knee, ankle))
        for i in range(64):
            u = i / 64
            dx, dy, _ = _foot(u + ph, w)
            if dy < 0:
                continue
            hy = hip[1] - _bob(u, w, run)
            tx, ty = ankle[0] + dx, ankle[1] + dy
            if abs(tx - hip[0]) >= reach:
                continue
            need = max(need, (ty - hy) - math.sqrt(reach ** 2 - (tx - hip[0]) ** 2))
    return round(need + 1.0, 1) if need > 0 else 0.0


def _human_tracks(w, roll, hold, run=False):
    T, N = w["T"], w["N"]

    def keys(fn):
        out = [[round(i * T / N, 4), round(fn(i / N), 3)] for i in range(N)]
        out.append([T, out[0][1]])
        return out

    tracks = {}
    for leg, ph in (("N", 0.0), ("F", 0.5)):
        tracks[f"ik.leg{leg}.x"] = keys(lambda u, ph=ph: _foot(u + ph, w)[0])
        tracks[f"ik.leg{leg}.y"] = keys(lambda u, ph=ph: _foot(u + ph, w)[1])
        if roll:
            tracks[f"bones.foot_{leg}.rotation"] = keys(lambda u, ph=ph: -_foot(u + ph, w)[2])
    SW = w["SWING"]   # the near arm swings back while the near foot is forward (negative = forward)
    if run:           # lowest at mid-stance (the knee takes the weight), up in the flight; a forward lean
        mid = w["STANCE"] / 2
        tracks["bones.body.y"] = keys(lambda u: w.get("CROUCH", 0.0) - _bob(u, w, True))
        tracks["bones.body.rotation"] = keys(lambda u: 9.0 + 1.5 * math.cos(4 * math.pi * (u - mid)))
        tracks["bones.head.rotation"] = keys(lambda u: -6.0 - 1.0 * math.cos(4 * math.pi * (u - mid - 0.05)))
        bend = -70.0  # the forearms bent up, pumping
    else:
        tracks["bones.body.y"] = keys(lambda u: w.get("CROUCH", 0.0) - _bob(u, w, False))
        tracks["bones.body.rotation"] = keys(lambda u: 3.0 + 0.8 * math.cos(4 * math.pi * u))
        tracks["bones.head.rotation"] = keys(lambda u: -2.0 - 0.8 * math.cos(4 * math.pi * u))
        bend = -10.0
    if not hold:
        tracks["bones.armU_N.rotation"] = keys(lambda u: SW * math.cos(2 * math.pi * u))
        tracks["bones.armL_N.rotation"] = keys(lambda u: bend + 8 * math.cos(2 * math.pi * (u - 0.08)))
    tracks["bones.armU_F.rotation"] = keys(lambda u: -SW * math.cos(2 * math.pi * u))
    tracks["bones.armL_F.rotation"] = keys(lambda u: bend - 8 * math.cos(2 * math.pi * (u - 0.08)))
    return tracks


# Secondary motion (engine springs, packages/core/src/physics.ts: stiffness 0-1 is 0.5-5 Hz, quadratic;
# damping 0-1 is a damping ratio of 0.04-1). Tuned from anime-pilot's hair and coat springs (MIT):
# about 2-2.7 Hz with a damping ratio near 0.5, so a part settles in about two swings.
# `limit`: a soft cap (degrees) on the swing, as anime-pilot caps hair at 15 degrees: a sprint's stop or a
# fall eases the part towards it instead of whipping it round.
CLOTH_SPRING = {"stiffness": 0.55, "damping": 0.48, "gravity": 1000, "limit": 20}
TAIL_SPRING = {"stiffness": 0.6, "damping": 0.42, "limit": 35}


def run_params(w):
    """A run from a rig's walk: longer, higher, quicker steps with a flight (both feet off the ground)."""
    # (steps 1.35 times the walk's: a longer one is out of a short leg's reach without a deep crouch.)
    # Each foot is down 30% of a 0.55 s cycle, so the body flies 40% of it: a run reads by its flight
    # (anime-pilot's jog: 23% of 0.68 s; ours was 38% of 0.46 s, a shuffle). About the same speed.
    return dict(w, T=round(w["T"] * 0.6, 3), STEP=w["STEP"] * 1.35, LIFT=w["LIFT"] * 1.7, STANCE=0.3,
                SWING=w["SWING"] * 1.5)


def finish_human(doc, walk=None, visemes=None, roll=True, hold=False, mocap=()):
    """mocap: the gaits ("walk", "run") taken from motion data (mocap_clips.py) instead of the formulas here.
    roll=False keeps the feet flat (a foot under a long cloth shows no heel roll); hold=True keeps the
    near arm still (it holds something: Rahim's cane). Adds the walk and the run clips."""
    w = dict(WALK, **(walk or {}))
    r = run_params(w)
    for b in doc["skeleton"]:              # the feet keep their own angle to the floor (not the shin's), a prop stays upright
        if b["id"].startswith(("foot_", "prop_")):
            b["inheritRotation"] = False
    doc["ik"] = [{"id": "legN", "bones": ["thigh_N", "shin_N"], "bend": 1},
                 {"id": "legF", "bones": ["thigh_F", "shin_F"], "bend": 1}]
    w["CROUCH"] = _crouch_human(doc, w)
    r["CROUCH"] = _crouch_human(doc, r, run=True)
    stride = w["STEP"] / w["STANCE"]
    doc["clips"] = {"walk": {"duration": w["T"], "loop": True, "stride": stride, "tracks": _human_tracks(w, roll, hold)},
                    "run": {"duration": r["T"], "loop": True, "stride": r["STEP"] / r["STANCE"],
                            "tracks": _human_tracks(r, roll, hold, run=True)}}
    if mocap:
        from mocap_clips import add_gaits
        add_gaits(doc, mocap)
        if "walk" in mocap:                # (the walk test's pace)
            w["T"], stride = doc["clips"]["walk"]["duration"], doc["clips"]["walk"]["stride"]
    doc["controls"] = {"mouth": {"type": "viseme", "part": "mouth", "map": visemes or VISEMES}}
    # cloth on its own bone (side_rig overlays with `swing`: a gamchha, a pallu) hangs on a spring that
    # lags the walk and swings back; values after anime-pilot's coat (MIT): about 2 Hz, damping 0.5
    cloth = [b["id"] for b in doc["skeleton"] if b["id"].startswith("cloth_")]
    if cloth:
        doc["physics"] = [{"type": "spring", "bones": [c], "stiffness": CLOTH_SPRING["stiffness"], "damping": CLOTH_SPRING["damping"],
                           "inertia": 1, "gravity": [0, CLOTH_SPRING["gravity"]], "limit": CLOTH_SPRING["limit"]} for c in cloth]
    doc["behaviors"] = [
        {"type": "blink", "id": "blink", "part": "eyes", "open": "open", "closed": "closed", "interval": [1.8, 2.8], "duration": 0.14},
        {"type": "breathe", "id": "breathe", "bone": "body", "amount": 0.012, "period": 3.0},
    ]
    return w, stride


def sheet_height(png):
    """A locked sheet's drawn height (alpha rows), the front rig's height in setup px."""
    import numpy as np
    from PIL import Image
    a = np.asarray(Image.open(png).convert("RGBA"))[..., 3] > 128
    ys = np.nonzero(a.any(1))[0]
    return int(ys.max() - ys.min() + 1)


def human_walktest(D, name, front, front_sheet=None, walk=None, visemes=None, roll=True, SC=0.62, X=(385, 630, 330), hold=False, mocap=()):
    """D: the side rig's folder (holds <name>-side-rig.toon.json); front: the front rig's toon.json,
    relative to D; front_sheet: its locked sheet, whose drawn height sizes the side rig to match.
    Writes walktest.scene.json and returns its timing."""
    D = pathlib.Path(D)
    p = D / f"{name}-side-rig.toon.json"
    doc = json.loads(p.read_text(encoding="utf-8"))
    w, STRIDE = finish_human(doc, walk, visemes, roll, hold, mocap)
    p.write_text(json.dumps(doc, ensure_ascii=False), encoding="utf-8")
    T = w["T"]

    W, H, G = 1280, 720, 660
    fr = json.loads((D / front).read_text(encoding="utf-8"))
    if front_sheet:
        h_front = sheet_height(front_sheet)
    else:
        h_front = -fr["anchors"]["top"]["at"][1] if "top" in fr.get("anchors", {}) else 690
    h_side = -doc["anchors"]["top"]["at"][1]
    sc_side = round(SC * h_front / h_side, 4)
    X0, X1, X2 = X
    SPEED = round(STRIDE * sc_side / T, 1)
    TURN1 = round(0.8 + (X1 - X0) / SPEED + 0.1, 2)   # just after the walk arrives
    SAY = TURN1 + 0.25
    TURN2 = round(SAY + 1.75, 2)
    BACK = TURN2 + 0.25
    END = round(BACK + (X1 - X2) / SPEED + 0.8, 2)
    seq = ["B", "C", "D", "B", "E", "C", "G", "B", "X", "C", "D", "E", "B", "A", "C", "X"]
    cues = [{"start": round(i * 0.15, 2), "end": round(i * 0.15 + 0.13, 2), "value": seq[i % len(seq)]} for i in range(int(1.5 / 0.15))]
    E = "sineInOut"
    sid, fid = f"{name}Side", name
    scene = {
        "format": "toon-scene", "version": 1, "width": W, "height": H, "fps": 24, "background": "#efe4cc",
        "layers": [{"id": "ground", "z": -10, "art": f"<rect x='-400' y='{G}' width='{W + 800}' height='200' fill='#d9c79a'/>"}],
        "duration": END,
        "characters": {sid: f"./{name}-side-rig.toon.json", fid: front},
        "camera": {"x": W // 2, "y": H // 2, "zoom": 1},
        "actors": [
            {"id": "side", "character": sid, "x": X0, "y": G, "scale": sc_side, "z": 6},
            {"id": "front", "character": fid, "x": X1, "y": G, "scale": SC, "z": 6, "opacity": 0},
        ],
        "props": [],
        "tracks": {
            # the hand-over (body bones point up, so scaleY is the width): a quick squash on the outgoing drawing, the other in on the next frame
            "actors.side.opacity": [[0, 1], [TURN1 + 0.08, 1, "hold"], [TURN1 + 0.09, 0], [TURN2 + 0.08, 0, "hold"], [TURN2 + 0.09, 1]],
            "actors.front.opacity": [[0, 0], [TURN1 + 0.08, 0, "hold"], [TURN1 + 0.09, 1], [TURN2 + 0.08, 1, "hold"], [TURN2 + 0.09, 0]],
            "actors.side.bones.body.scaleY": [[0, 1], [TURN1, 1], [TURN1 + 0.08, 0.82, E], [TURN2 + 0.09, 0.82], [TURN2 + 0.2, 1, "backOut"]],
            "actors.front.bones.body.scaleY": [[0, 0.82], [TURN1 + 0.09, 0.82], [TURN1 + 0.2, 1, "backOut"], [TURN2, 1], [TURN2 + 0.08, 0.82, E]],
            "actors.front.bones.head.rotation": [[0, 0], [SAY, 0], [SAY + 0.2, -2.5, E], [SAY + 1.0, 2, E], [SAY + 1.6, 0, E]],
        },
        "script": [
            {"at": 0.8, "actor": "side", "action": "walkTo", "x": X1, "clip": "walk", "speed": SPEED},
            {"at": SAY, "actor": "front", "action": "say", "text": "...", "duration": 1.5, "bubble": False, "cues": cues},
            {"at": TURN2, "actor": "side", "action": "face", "direction": "left"},
            {"at": BACK, "actor": "side", "action": "walkTo", "x": X2, "clip": "walk", "speed": SPEED},
        ],
    }
    (D / "walktest.scene.json").write_text(json.dumps(scene, ensure_ascii=False), encoding="utf-8")
    return {"scale_side": sc_side, "speed": SPEED, "turns": (TURN1, TURN2), "duration": END, "h_front": h_front, "h_side": h_side}


# --- quadrupeds (side_quad.py rigs: body, head, tail, leg_<id>/low_<id> for fN fF bN bF)
QUAD = {"T": 0.8, "STANCE": 0.62, "STEP": 52.0, "LIFT": {"f": 22.0, "b": 18.0}, "N": 16,
        "PHASE": {"bN": 0.0, "fN": 0.25, "bF": 0.5, "fF": 0.75}}   # lateral sequence (Muybridge)
CAT_VISEMES = {"X": "rest", "A": "closed", "B": "meow", "C": "meow", "D": "meow", "E": "meow", "F": "closed", "G": "closed", "H": "tongue"}


def _paw(u, lift, w):
    u %= 1.0
    if u < w["STANCE"]:
        return w["STEP"] * (0.5 - u / w["STANCE"]), 0.0
    k = (u - w["STANCE"]) / (1 - w["STANCE"])
    s = 0.5 - 0.5 * math.cos(math.pi * k)
    return w["STEP"] * (-0.5 + s), -lift * math.sin(math.pi * k)


def _quad_tracks(w, tail_sway, run=False):
    T, N = w["T"], w["N"]

    def keys(fn):
        out = [[round(i * T / N, 4), round(fn(i / N), 3)] for i in range(N)]
        out.append([T, out[0][1]])
        return out

    tracks = {}
    for leg, ph in w["PHASE"].items():
        lift = w["LIFT"][leg[0]]
        tracks[f"ik.leg{leg}.x"] = keys(lambda u, ph=ph, lift=lift: _paw(u + ph, lift, w)[0])
        tracks[f"ik.leg{leg}.y"] = keys(lambda u, ph=ph, lift=lift: _paw(u + ph, lift, w)[1])
    if w.get("HOP"):      # a hop (rabbit): one arc a cycle, nose up on the push, down on the landing
        H = w["HOP"]
        tracks["bones.body.y"] = keys(lambda u: -H * math.sin(math.pi * u) ** 1.5)
        tracks["bones.body.rotation"] = keys(lambda u: -5.0 * math.sin(2 * math.pi * u))
        tracks["bones.head.rotation"] = keys(lambda u: 3.0 * math.sin(2 * math.pi * (u - 0.1)))
    elif run:             # a gallop: the back reaches and gathers once a cycle, the body rises in the flight
        tracks["bones.body.y"] = keys(lambda u: w.get("CROUCH", 0.0) + 6.0 * math.cos(2 * math.pi * u))
        tracks["bones.body.rotation"] = keys(lambda u: 5.0 * math.sin(2 * math.pi * u))
        tracks["bones.head.rotation"] = keys(lambda u: -3.5 * math.sin(2 * math.pi * (u - 0.1)))
    else:                 # hips and shoulders as two bouncing balls a quarter cycle apart: the spine rocks
        tracks["bones.body.y"] = keys(lambda u: w.get("CROUCH", 0.0) + 2.5 * math.cos(4 * math.pi * u))
        tracks["bones.body.rotation"] = keys(lambda u: 1.6 * math.sin(4 * math.pi * u))
        tracks["bones.head.rotation"] = keys(lambda u: -1.8 * math.sin(4 * math.pi * (u - 0.08)))
    if run:               # the tail streams out behind
        tracks["bones.tail.rotation"] = keys(lambda u: -8.0 + 0.5 * tail_sway * math.sin(2 * math.pi * (u - 0.15)))
    else:
        tracks["bones.tail.rotation"] = keys(lambda u: tail_sway * math.sin(2 * math.pi * (u - 0.15)))
    return tracks


def quad_run_params(w):
    """A gallop from a quad's walk (a hop: higher, longer hops)."""
    if w.get("HOP"):
        return dict(w, T=round(w["T"] * 0.7, 3), STEP=w["STEP"] * 1.5, HOP=w["HOP"] * 1.5,
                    LIFT={k: v * 1.4 for k, v in w["LIFT"].items()})
    ph = {"bN": 0.0, "bF": 0.08, "fN": 0.5, "fF": 0.58}
    # (the steps only a little longer than the walk's: a short hind leg cannot reach further; the speed is the
    # quicker beat)
    return dict(w, T=round(w["T"] * 0.55, 3), STEP=w["STEP"] * 1.2, STANCE=0.45,
                LIFT={k: v * 1.4 for k, v in w["LIFT"].items()}, PHASE={k: ph[k] for k in w["PHASE"]})


def _crouch(doc, w, run=False):
    """How far the body must sink (px, down) through a cycle so every planted paw stays in its leg's
    reach: a leg drawn near straight at rest cannot reach a paw half a step ahead or behind, and its IK
    then lets the paw skate. Checked over the clip's own body bob and pitch (either way round)."""
    sk = {b["id"]: b for b in doc["skeleton"]}
    piv = sk["body"]["from"]
    bob, pitch = (6.0, 5.0) if run else (2.5, 1.6)
    freq = 1 if run else 2
    need = 0.0
    for leg, ph in w["PHASE"].items():
        if f"leg_{leg}" not in sk:
            continue
        hip, knee, sole = sk[f"leg_{leg}"]["from"], sk[f"low_{leg}"]["from"], sk[f"low_{leg}"]["to"]
        reach = 0.985 * (math.dist(hip, knee) + math.dist(knee, sole))
        for i in range(64):
            u = i / 64
            px, py = _paw(u + ph, w["LIFT"][leg[0]], w)
            if py < 0:                       # in the air: no reach needed
                continue
            by = -bob * math.cos(2 * math.pi * freq * u)     # the rise (up): the clip keys body.y = CROUCH + bob*cos (down)
            a = math.radians(pitch * math.sin(2 * math.pi * freq * u))
            dx, dy = hip[0] - piv[0], hip[1] - piv[1]
            for sg in (1, -1):
                hx = piv[0] + dx * math.cos(sg * a) - dy * math.sin(sg * a)
                hy = piv[1] + dx * math.sin(sg * a) + dy * math.cos(sg * a) - by
                tx, ty = sole[0] + px, sole[1] + py
                ddx = tx - hx
                if abs(ddx) >= reach:
                    continue
                need = max(need, (ty - hy) - math.sqrt(reach ** 2 - ddx ** 2))
    return round(max(0.0, need) + 1.0, 1) if need > 0 else 0.0


def finish_quad(doc, walk=None, visemes=None, tail_sway=6.0):
    w = dict(QUAD, **(walk or {}))
    r = quad_run_params(w)
    # (CROUCH is keyed as +bones.body.y: the engine's bone y offset points down, so the body sinks by it)
    if not w.get("HOP"):                     # (a hop's paws leave the ground together: no stance to keep)
        w["CROUCH"] = _crouch(doc, w)
        r["CROUCH"] = _crouch(doc, r, run=True)
    stride = w["STEP"] / w["STANCE"]
    doc["ik"] = [{"id": f"leg{leg}", "bones": [f"leg_{leg}", f"low_{leg}"], "bend": (-1 if leg[0] == "f" else 1)} for leg in w["PHASE"]]
    doc["clips"] = {"walk": {"duration": w["T"], "loop": True, "stride": stride, "tracks": _quad_tracks(w, tail_sway)},
                    "run": {"duration": r["T"], "loop": True, "stride": r["STEP"] / r["STANCE"],
                            "tracks": _quad_tracks(r, tail_sway, run=True)}}
    doc["controls"] = {"mouth": {"type": "viseme", "part": "mouth", "map": visemes or CAT_VISEMES}}
    # the tail on a spring: it trails the body's moves (a start, a stop, a hop) and swings back
    if any(b["id"] == "tail" for b in doc["skeleton"]):
        doc["physics"] = [{"type": "spring", "bones": ["tail"], **TAIL_SPRING}]
    parts = {p["id"] for p in doc["parts"]}
    beh = []
    if "eyes" in parts:      # a rig without eye pieces cannot blink
        beh.append({"type": "blink", "id": "blink", "part": "eyes", "open": "open", "closed": "closed", "interval": [1.6, 2.6], "duration": 0.14})
    beh += [{"type": "breathe", "id": "breathe", "bone": "body", "amount": 0.012, "period": 2.4},
            {"type": "sway", "id": "tail", "bone": "tail", "angle": 4, "period": 2.2}]
    doc["behaviors"] = beh
    return w, stride


def quad_walktest(D, name, walk=None, visemes=None, tail_sway=6.0, SC=0.75, X=(330, 760), say_value="C"):
    """Stand, walk right, stop, call (meow/bark), turn round (squash, flip, spring) and walk back."""
    D = pathlib.Path(D)
    p = D / f"{name}-side-rig.toon.json"
    doc = json.loads(p.read_text(encoding="utf-8"))
    w, STRIDE = finish_quad(doc, walk, visemes, tail_sway)
    p.write_text(json.dumps(doc, ensure_ascii=False), encoding="utf-8")
    T = w["T"]
    W, H, G = 1280, 720, 640
    speed = round(STRIDE * SC / T, 1)
    X0, X1 = X
    cues = [{"start": 0.0, "end": 0.12, "value": "A"}, {"start": 0.12, "end": 0.55, "value": say_value}, {"start": 0.55, "end": 0.7, "value": "A"}]
    t1 = 0.6 + (X1 - X0) / speed
    TF = round(t1 + 1.1, 2)   # the turn: squash narrow, flip, spring back (the body bone runs along the animal, so scaleX is its length)
    sid = f"{name}Side"
    scene = {
        "format": "toon-scene", "version": 1, "width": W, "height": H, "fps": 24, "background": "#efe4cc",
        "layers": [{"id": "ground", "z": -10, "art": f"<rect x='-400' y='{G}' width='{W + 800}' height='200' fill='#d9c79a'/>"}],
        "duration": round(t1 + 1.4 + (X1 - X0) / speed + 0.6, 2),
        "characters": {sid: f"./{name}-side-rig.toon.json"},
        "camera": {"x": W // 2, "y": H // 2, "zoom": 1},
        "actors": [{"id": name, "character": sid, "x": X0, "y": G, "scale": SC, "z": 6}],
        "props": [],
        "tracks": {f"actors.{name}.bones.body.scaleX": [[0, 1], [TF - 0.1, 1], [TF, 0.78, "sineIn"], [TF + 0.14, 1, "backOut"]]},
        "script": [
            {"at": 0.6, "actor": name, "action": "walkTo", "x": X1, "clip": "walk", "speed": speed},
            {"at": round(t1 + 0.2, 2), "actor": name, "action": "say", "text": "...", "duration": 0.7, "bubble": False, "cues": cues},
            {"at": TF, "actor": name, "action": "face", "direction": "left"},
            {"at": round(t1 + 1.4, 2), "actor": name, "action": "walkTo", "x": X0, "clip": "walk", "speed": speed},
        ],
    }
    (D / "walktest.scene.json").write_text(json.dumps(scene, ensure_ascii=False), encoding="utf-8")
    return {"speed": speed, "duration": scene["duration"]}
