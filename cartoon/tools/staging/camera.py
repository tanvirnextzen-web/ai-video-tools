"""Shots from the cast's places: a shot names its type and who it is on; the camera is measured.

Camera space is the engine's: camera (x, y) is the world point at the frame's centre, and the frame
shows canvas_w / zoom by canvas_h / zoom world px.

Shot types (subjects are figure boxes: feet at the mark, the drawn height and width):
  establish  the whole set (its bounds)
  wide       the subjects head to toe with room round them
  full       the subjects head to toe, tight
  two/group  the subjects from the knees up (the bottom edge may cut the legs)
  medium     one subject (or more) from the hips up
  close      a human's head and shoulders (the cast's heads are big: the top half), down to the waist while
             they gesture (a `reach` over the shot); a quad's whole body

A shot holds still (static) unless a move is chosen for it, and every move has a reason (MOVES[...]["why"],
kept on the planned shot as "why"). A move is a dict of any of these (amounts: shares of the frame):
  push 0.12      push-in: ends on the framing, starts 12 % wider            pull 0.12  pull-out: the other way
  truck 0.12     slides sideways with the action (negative: to the left)
  pan 0.35       swings across the set onto the subjects (starts off them, a share of the frame width)
  tilt 0.3       looks down onto the subjects (starts above them; negative: from below)
  pedestal 0.12  rises with the subjects (negative: sinks), keeping them in frame
  handheld 7     shake, screen px (nerves, panic, an impact)
  orbit 0.06     circles the subject: a slide with a slight roll (a 2D arc)
  whip 1         the cut into this shot is a whip pan: a fast swing with motion blur across it
  dolly 0.22     dolly zoom: the subject holds its size while the world behind swells 22 % (a shock)
A move is planned so the subjects stay inside the frame from its first frame to its last (a pan or a
tilt only at its end: it starts off them). Presets name a move for a story's moments (PRESETS): hook
(push-in), chase (truck + handheld), shock (dolly zoom + shake), change (whip pan), reveal (pull-out),
tension (a slow push with a little shake). A story chooses one with a beat, `[cam shock]`, `[cam tilt]`.

A pan travels across the set: "panTo": the cast ids (or set marks) the shot ends on. The shot opens
on its "on" subjects, framed by its type, and pans to the panTo ones at one zoom (the wider of the
two framings). On a panorama set (a world wider than the frame, layers at several depths) it shows
the place itself, so a location never reads as the same still picture shot after shot.
"""
import math

E = "sineInOut"
TYPES = ("establish", "wide", "full", "two", "group", "medium", "close", "insert")
PARTS = ("hands", "face")      # what an insert shows: the hands (a namaste, a fist), the face (eyes, a sly look)
MOVE_KEYS = {"push", "pull", "truck", "pan", "tilt", "pedestal", "handheld", "orbit", "whip", "dolly"}
# every move and preset: what it does, and why a shot would use it (the planned shot carries the why)
MOVES = {
    "static": ({}, "static: the acting carries the moment, a still frame lets it read"),
    "push": ({"push": 0.12}, "push-in: draws us into what matters (a hook, a realisation)"),
    "pull": ({"pull": 0.12}, "pull-out: shows what the subject did not see (a reveal, a consequence)"),
    "truck": ({"truck": 0.12}, "truck: travels with the action, side by side (a walk, a chase)"),
    "pan": ({"pan": 0.35}, "pan: swings across the set to find the subject (a look, an entrance)"),
    "tilt": ({"tilt": 0.3}, "tilt: looks down onto the subject (height, something that fell)"),
    "pedestal": ({"pedestal": 0.12}, "pedestal: rises with the subject (standing up, spirits lifting)"),
    "handheld": ({"handheld": 7}, "handheld shake: nerves, panic, an impact"),
    "orbit": ({"orbit": 0.06}, "orbit: circles the subject (a big decision, a showpiece)"),
    "whip": ({"whip": 1}, "whip pan: a fast swing across the cut (a scene change, a time jump)"),
    "dolly": ({"dolly": 0.22}, "dolly zoom: the world lurches while the face holds (a shock)"),
}
PRESETS = {
    "hook": ({"push": 0.12}, "hook: a push-in pulls the viewer into the problem in the first seconds"),
    "chase": ({"truck": 0.14, "handheld": 5}, "chase: trucking alongside with a shake, the camera runs too"),
    "shock": ({"dolly": 0.22, "handheld": 3}, "shock: a dolly zoom, the world lurches while the face holds"),
    "change": ({"whip": 1}, "scene change: a whip pan carries the energy across the cut"),
    "reveal": ({"pull": 0.16}, "reveal: a pull-out shows what the subject did not see"),
    "tension": ({"push": 0.06, "handheld": 2}, "tension: a slow push and a slight tremble"),
}


def move_of(name, amount=None):
    """(move dict, why) for a move or preset name; `amount` scales a single move (or sets it)."""
    if name in PRESETS:
        m, why = PRESETS[name]
    elif name in MOVES:
        m, why = MOVES[name]
    else:
        raise ValueError(f"camera move {name!r}: use one of {', '.join(list(MOVES) + list(PRESETS))}")
    m = dict(m)
    if amount is not None and len(m) == 1:
        m[next(iter(m))] = float(amount)
    return m, why
SHOT_KEYS = {"at", "type", "on", "move", "blur", "place", "prefer", "panTo", "about", "speaker", "walk", "cut", "walker", "fall", "part",
             "insert", "why"}
# two people further apart than this (in heights) get a close-up each, not a two-shot: a TV two-shot
# keeps its pair near enough that the frame stays on their faces (wider, both come out small)
FAR_TWO = 2.2
FAR_TWO_ANIMAL = 1.3     # with an animal (small) in it: farther apart, the animal is a speck in the two-shot
DEFAULT_MOVE = {k: {} for k in ("establish", "wide", "full", "two", "group", "medium", "close", "insert")}   # static
DEFAULT_BLUR = {"establish": 0.0, "wide": 0.0, "full": 0.6, "two": 1.4, "group": 1.0, "medium": 1.8, "close": 2.6, "insert": 3.2}
MIN_SHOT = 0.4


def box(p):
    """A placed figure's box in world px: (left, top, right, bottom)."""
    return (p["x"] - p["width"] / 2, p["y"] - p["height"], p["x"] + p["width"] / 2, p["y"])


def _union(bs):
    return (min(b[0] for b in bs), min(b[1] for b in bs), max(b[2] for b in bs), max(b[3] for b in bs))


def insert_box(part, s):
    """An insert's box on one figure: its hands (chest to belly, where a namaste or a fist is held) or its
    face (brows to chin: the eyes fill the frame)."""
    if part not in PARTS:
        raise ValueError(f"unknown insert part {part!r}; parts: {PARTS}")
    x, y, h = s["x"], s["y"], s["height"]
    if s.get("kind", "human") != "human":                  # an animal: its head, or its front paws
        return ((x - 0.3 * h, y - 1.0 * h, x + 0.3 * h, y - 0.5 * h), 0.4) if part == "face" else \
               ((x - 0.34 * h, y - 0.36 * h, x + 0.34 * h, y + 0.04 * h), 0.5)
    if part == "face":
        return (x - 0.2 * h, y - 0.95 * h, x + 0.2 * h, y - 0.7 * h), 0.45
    return (x - 0.28 * h, y - 0.72 * h, x + 0.28 * h, y - 0.38 * h), 0.5


def frame_box(kind, subjects):
    """The world box the shot must show, and how much room goes above it (a share of the spare height)."""
    hs = [s["height"] for s in subjects]
    h = max(hs)
    full = _union([box(s) for s in subjects])
    if kind == "wide":
        pad = 0.16 * h
        return (full[0] - pad, full[1] - 0.22 * h, full[2] + pad, full[3] + 0.08 * h), 0.45
    if kind == "full":
        pad = 0.07 * h
        return (full[0] - pad, full[1] - 0.1 * h, full[2] + pad, full[3] + 0.04 * h), 0.4
    tops = min(s["y"] - s["height"] for s in subjects)
    if kind in ("two", "group"):
        bottom = max(s["y"] - (0.22 * s["height"] if s["kind"] == "human" else -0.04 * s["height"]) for s in subjects)
        pad = 0.08 * h
        return (full[0] - pad, tops - 0.1 * h, full[2] + pad, bottom), 0.35
    if kind == "medium":
        bottom = max(s["y"] - (0.36 * s["height"] if s["kind"] == "human" else -0.05 * s["height"]) for s in subjects)
        pad = 0.06 * h
        return (full[0] - pad, tops - 0.1 * h, full[2] + pad, bottom), 0.3
    if kind == "close":
        if all(s["kind"] == "quad" for s in subjects):       # small: the whole body, room round it
            pad = 0.1 * h
            return (full[0] - pad, tops - 0.28 * h, full[2] + pad, full[3] + 0.17 * h), 0.4
        # head and shoulders; down to the waist while someone gestures, so the hands are in (as TV singles are)
        bottom = max(s["y"] - ((0.3 if s.get("gesture") else 0.5) * s["height"] if s["kind"] == "human" else -0.06 * s["height"])
                     for s in subjects)
        pad = 0.05 * h
        return (full[0] - pad, tops - 0.12 * h, full[2] + pad, bottom), 0.3
    raise ValueError(f"unknown shot type {kind!r}; types: {TYPES}")


class Camera:
    def __init__(self, canvas, bounds):
        self.cw, self.ch = canvas
        self.bounds = bounds
        self.aspect = self.cw / self.ch

    def view(self, x, y, zoom):
        w, h = self.cw / zoom, self.ch / zoom
        return (x - w / 2, y - h / 2, x + w / 2, y + h / 2)

    def min_zoom(self):
        bx0, by0, bx1, by1 = self.bounds
        return max(self.cw / (bx1 - bx0), self.ch / (by1 - by0))

    def clamp(self, x, y, zoom):
        """Keep the frame inside the set's bounds (never show past the drawn world)."""
        zoom = max(zoom, self.min_zoom())
        w, h = self.cw / zoom, self.ch / zoom
        bx0, by0, bx1, by1 = self.bounds
        x = min(max(x, bx0 + w / 2), bx1 - w / 2)
        y = min(max(y, by0 + h / 2), by1 - h / 2)
        return x, y, zoom

    def fit(self, b, headroom, place="center"):
        """The camera that shows box b, the spare height split `headroom` above / the rest below."""
        bw, bh = b[2] - b[0], b[3] - b[1]
        vw = max(bw, bh * self.aspect)
        vh = vw / self.aspect
        cx = (b[0] + b[2]) / 2
        if place in ("left", "right") and bw < vw * 0.62:     # the subject on a third, room on the other side
            cx += (vw / 6) * (1 if place == "left" else -1)
        cy = b[1] - (vh - bh) * headroom + vh / 2
        return cx, cy, self.cw / vw


def _targets(names, placed, marks, like):
    """Figures for a pan's end: cast ids as placed, set marks as a figure the size of `like` standing there."""
    out = []
    for n in names:
        if n in placed:
            out.append(placed[n])
        elif marks and n in marks:
            m = marks[n]
            out.append(dict(like, x=m["x"], y=m["y"]))
        else:
            raise KeyError(f"panTo {n!r} is neither in the cast nor a mark of the set")
    return out


def _frame(s, kind, on, subj, move, placed, cam, bounds, marks, place, tight=1.0):
    """One framing of a shot with its subjects on a `place` (center / left / right third): its two cameras,
    who the frame's side or top cuts among its subjects, and who else is half in it."""
    if kind == "establish":
        bx0, by0, bx1, by1 = bounds
        x, y, z = cam.clamp((bx0 + bx1) / 2, (by0 + by1) / 2, cam.min_zoom())
    else:
        b, head = insert_box(s.get("part", "face"), subj[0]) if kind == "insert" else frame_box(kind, subj)
        truck = move.get("truck", 0.0) + move.get("orbit", 0.0)
        if truck:                                      # wide enough for the whole slide
            vw0 = max(b[2] - b[0], (b[3] - b[1]) * cam.aspect)
            d = abs(truck) * vw0
            b = (b[0] - d / 2, b[1], b[2] + d / 2, b[3])
        ped = move.get("pedestal", 0.0)
        if ped:                                        # tall enough for the whole rise
            vh0 = max(b[3] - b[1], (b[2] - b[0]) / cam.aspect)
            d = abs(ped) * vh0
            b = (b[0], b[1] - d / 2, b[2], b[3] + d / 2)
        x, y, z = cam.fit(b, head, place)
        if tight > 1:                                  # closer in: keeps the face, leaves a neighbour out
            ty = b[1] + (b[3] - b[1]) * 0.3            # towards the head
            x, y, z = cam.clamp(x, y + (ty - y) * (1 - 1 / tight), z * tight)
    if s.get("panTo"):
        ends = _targets(s["panTo"], placed, marks, subj[0])
        b2, head2 = frame_box(kind if kind != "establish" else "wide", ends)
        x2, y2, z2 = cam.fit(b2, head2, place)
        z = min(z, z2)
        a, bb = cam.clamp(x, y, z), cam.clamp(x2, y2, z)
        on_end = [n for n in s["panTo"] if n in placed]
        checks = [(n, (a,)) for n in on] + [(n, (bb,)) for n in on_end]
    else:
        push, pull = move.get("push", 0.0), move.get("pull", 0.0)
        truck = move.get("truck", 0.0) + move.get("orbit", 0.0)
        pan, tilt, ped = move.get("pan", 0.0), move.get("tilt", 0.0), move.get("pedestal", 0.0)
        za, zb = (z / (1 + push), z) if push else ((z, z / (1 + pull)) if pull else (z, z))
        dx, dy = truck * cam.cw / z, ped * cam.ch / z
        px, ty = pan * cam.cw / z, tilt * cam.ch / z       # a pan / tilt starts this far off its framing
        a = cam.clamp(x - dx / 2 - px, y + dy / 2 - ty, za)
        bb = cam.clamp(x + dx / 2, y - dy / 2, zb)
        on_end = on
        if pan or tilt:                                # it finds its subjects: framed at its end
            checks = [(n, (bb,)) for n in on]
        else:
            checks = []                                # (the whole way: below)
    shake = move.get("handheld", 0.0)                  # screen px the shake may carry the frame off by
    path = [tuple(p + (q - p) * k / 8 for p, q in zip(a, bb)) for k in range(9)]   # the whole way, not its ends
    if not s.get("panTo") and not (pan or tilt):
        checks = [(n, path) for n in on]
    cut = []
    if kind == "insert":                   # an insert is a part of its figure: every edge cuts it
        checks = []
    for n, cams in checks:                 # the bottom edge may cut legs: a framing cut
        fb = box(placed[n])
        for c in cams:
            v, m = cam.view(*c), shake / c[2] - 0.5
            if fb[0] < v[0] + m or fb[2] > v[2] - m or fb[1] < v[1] + m:
                cut.append(n)
                break
    half = []
    for n, p in placed.items():            # someone else half in the frame: cut by an edge (staging_qa fails it)
        if n in on or n in on_end:
            continue
        fb = box(p)
        for c in path:
            v, m = cam.view(*c), shake / c[2]
            inside = fb[2] > v[0] - m and fb[0] < v[2] + m and fb[3] > v[1] - m and fb[1] < v[3] + m
            whole = fb[0] >= v[0] + m and fb[2] <= v[2] - m and fb[1] >= v[1] + m
            if inside and not whole:
                half.append(n)
                break
    return {"a": a, "b": bb, "cut": sorted(set(cut)), "half": half,
            "small": kind != "establish" and z < cam.min_zoom() - 1e-9}


def _eased(move, k):
    """A move with its truck and shake at `k` of their size (0: without them)."""
    out = dict(move)
    for key in ("truck", "handheld"):
        if key in out:
            out[key] = round(out[key] * k, 4)
            if not out[key]:
                del out[key]
    return out


def union_figure(a, b):
    """One figure box holding both (a walk's two ends)."""
    l = min(a["x"] - a["width"] / 2, b["x"] - b["width"] / 2)
    r = max(a["x"] + a["width"] / 2, b["x"] + b["width"] / 2)
    top = min(a["y"] - a["height"], b["y"] - b["height"])
    y = max(a["y"], b["y"])
    return dict(a, x=(l + r) / 2, width=r - l, y=y, height=y - top)


def placed_at(placed, moves, t0, t1=None):
    """The cast as it stands over [t0, t1] (t1 = t0: at a moment): where each walker has got to, a walk under
    way in the window as one box over both its ends."""
    t1 = t0 if t1 is None else t1
    out = dict(placed)
    for m in sorted(moves, key=lambda m: m["t0"]):
        n = m["who"]
        if m["t1"] <= t0:
            out[n] = m["to"]
        elif m["t0"] < t1 or (t0 == t1 and m["t0"] <= t0):
            out[n] = union_figure(m["from"], m["to"])
    return out


def plan(shots, placed, canvas, bounds, duration, strict=True, marks=None, fps=None, reach=(), moves=()):
    """shots: [{at, type, on, move?, blur?, place?}] in time order; placed: {id: figure}.
    fps: cuts land on a frame (no frame caught halfway through the camera's jump). reach: [(actor, t0, t1,
    widen)]: while an actor gestures (arms out) the shots over that time frame them `widen` times as wide.
    moves: the walks (build.resolve_moves): a shot frames each walker where it is then, a walk in the shot
    whole (both ends).
    Returns (planned shots with their two cameras a, b; tracks; warnings). Raises on errors."""
    cam = Camera(canvas, bounds)
    errors, warns, out = [], [], []
    shots = sorted(shots, key=lambda s: s["at"])
    if fps:
        shots = [dict(s, at=round(round(s["at"] * fps) / fps, 4)) for s in shots]
    placed_all = placed
    for i, s in enumerate(shots):
        extra = set(s) - SHOT_KEYS
        if extra:
            errors.append(f"shot {i}: unknown field(s) {sorted(extra)}")
            continue
        t0 = s["at"]
        t1 = shots[i + 1]["at"] if i + 1 < len(shots) else duration
        kind = s["type"]
        if kind not in TYPES:
            errors.append(f"shot {i} at {t0}: unknown type {kind!r} (types: {TYPES})")
            continue
        if t1 - t0 < MIN_SHOT:
            errors.append(f"shot {i} at {t0}: {t1 - t0:.2f} s is shorter than {MIN_SHOT} s (reads as a blink)")
        placed = placed_at(placed_all, moves, t0, t1)
        for n, r0, r1, wide in reach:
            if n in placed and r0 < t1 and r1 > t0:
                placed[n] = dict(placed[n], width=max(placed[n]["width"], placed_all[n]["width"] * wide), gesture=True)
        on = s.get("on") or list(placed)
        missing = [n for n in on if n not in placed]
        if missing:
            errors.append(f"shot {i} at {t0}: {missing} are not in the cast")
            continue
        move = dict(DEFAULT_MOVE[kind] if "move" not in s else (s["move"] or {})) if not isinstance(s.get("move"), str) else None
        if move is None:                               # a named move or preset: "move": "shock"
            try:
                move, why_ = move_of(s["move"])
            except ValueError as e:
                errors.append(f"shot {i}: {e}")
                continue
            s = dict(s, why=s.get("why") or why_)
        if set(move) - MOVE_KEYS:
            errors.append(f"shot {i}: unknown move(s) {sorted(set(move) - MOVE_KEYS)}")
            continue
        subj = [placed[n] for n in on]
        places = [s["place"]] if "place" in s else (s.get("prefer") or ["center", "left", "right"])
        tights = (1.0, 1.3, 1.6) if kind in ("close", "medium") and "place" not in s else (1.0,)
        # a truck or a shake that would carry someone over the frame's edge is made smaller, down to none
        slides = [move]
        if move.get("truck") or move.get("handheld"):
            slides += [_eased(move, k) for k in (0.6, 0.3, 0.0)]
        r = bad = None
        try:
            for mv in slides:
                tried = []
                for tight, pl in ((t, p) for t in tights for p in places):
                    tried.append(_frame(s, kind, on, subj, mv, placed, cam, bounds, marks, pl, tight))
                    if not tried[-1]["cut"] and not tried[-1]["half"]:
                        r = tried[-1]
                        break
                bad = tried[0]
                if r:
                    break
        except KeyError as e:
            errors.append(f"shot {i} at {t0}: {e.args[0]}")
            continue
        r = r or bad                                   # none is clean: the calmest one, with its warnings
        if mv is not move:
            s = dict(s, why=(s.get("why") or "a chosen move") + (" (made smaller: everyone stays in the frame)" if mv
                                                                 else " (held still: a move would cut someone)"))
            move = mv
        a, bb = r["a"], r["b"]
        if r["small"]:
            warns.append(f"shot {i} at {t0} ({kind} on {on}): the set is too small for this framing; "
                         f"the frame is held inside the bounds and may cut someone")
        errors += [f"shot {i} at {t0} ({kind}): {n} is cut by the frame's side or top" for n in r["cut"]]
        warns += [f"shot {i} at {t0} ({kind} on {on}): {n} is half in the frame (cut by an edge)" for n in r["half"]]
        rnd = lambda c: [round(c[0], 2), round(c[1], 2), round(c[2], 4)]    # zoom to 1e-4: under 0.1 px at the edge
        why = s.get("why") or "a chosen move"
        if not move and "held still" not in why:       # (the mending may have taken the move away)
            why = MOVES["static"][1]
        out.append({"at": t0, "to": t1, "type": kind, "on": on, "a": rnd(a), "b": rnd(bb),
                    "blur": s.get("blur", DEFAULT_BLUR[kind]), "move": move, "why": why,
                    **({"part": s.get("part", "face")} if kind == "insert" else {})})
    # a cut must change the picture: same subjects and nearly the same framing is a jump cut
    for p, q in zip(out, out[1:]):
        if q["move"].get("whip"):
            continue
        zr = max(p["b"][2], q["a"][2]) / min(p["b"][2], q["a"][2])
        vw = cam.cw / p["b"][2]
        moved = math.hypot(p["b"][0] - q["a"][0], p["b"][1] - q["a"][1]) / vw
        if zr < 1.3 and moved < 0.2:
            errors.append(f"cut at {q['at']}: a jump cut ({p['type']} {p['on']} -> {q['type']} {q['on']}, "
                          f"zoom x{zr:.2f}, moved {moved:.0%} of the frame): change the shot size or the subjects")
    if errors and strict:
        raise ValueError("staging: " + "; ".join(errors))
    return out, tracks(out, duration, cam.cw), warns + errors


CHASE_MIN = 0.5        # s of running a shot must show to be a chase (not the last step before a fall)
WHIP = 0.18            # s each side of a whip pan's cut


def tracks(planned, duration, cw=1920):
    """Camera tracks: each shot eases from a to b, a hard cut (keys 0.01 s apart) between shots. An orbit
    rolls the frame a little, handheld shakes it, and a whip pan swings out of one shot and into the
    next; the shots it really joins are marked `whip` (daily.py has the export smear the picture there)."""
    tr = {"camera.x": [], "camera.y": [], "camera.zoom": [], "camera.blur": []}
    whips = [i for i, s in enumerate(planned) if i > 0 and s["move"].get("whip")
             and s["to"] - s["at"] >= 2.5 * WHIP and planned[i - 1]["to"] - planned[i - 1]["at"] >= 2.5 * WHIP]
    for i, s in enumerate(planned):
        t1 = s["to"] - 0.01 if i + 1 < len(planned) else duration
        t0 = s["at"]
        out_whip, in_whip = (i + 1) in whips, i in whips
        te = round(t1 - WHIP, 4) if out_whip else round(t1, 4)       # the shot's own move ends before its whip out
        ts = round(t0 + WHIP, 4) if in_whip else t0
        for k, ch in enumerate(("camera.x", "camera.y", "camera.zoom")):
            if in_whip and ch == "camera.x":
                d = 1 if s["a"][0] >= planned[i - 1]["b"][0] else -1
                tr[ch] += [[t0, round(s["a"][0] - d * 0.9 * cw / s["a"][2], 2)], [ts, s["a"][0], "sineOut"]]
            else:
                tr[ch] += [[t0, s["a"][k]]] + ([[ts, s["a"][k]]] if in_whip else [])
            tr[ch] += [[te, s["b"][k], E]]
            if out_whip and ch == "camera.x":
                n = planned[i + 1]
                d = 1 if n["a"][0] >= s["b"][0] else -1
                tr[ch] += [[round(t1, 4), round(s["b"][0] + d * 0.9 * cw / s["b"][2], 2), "sineIn"]]
            elif out_whip:
                tr[ch] += [[round(t1, 4), s["b"][k]]]
        tr["camera.blur"] += [[t0, s["blur"]], [round(t1, 4), s["blur"]]]
    for i in whips:
        planned[i]["whip"] = True
    for ch, key, f in (("camera.rotation", "orbit", lambda m, k: (k - 0.5) * 2 * 30 * m), ("camera.handheld", "handheld", lambda m, k: m)):
        if not any(s["move"].get(key) for s in planned):
            continue
        keys = []
        for i, s in enumerate(planned):
            m = s["move"].get(key, 0)
            t1 = s["to"] - 0.01 if i + 1 < len(planned) else duration
            keys += [[s["at"], round(f(m, 0), 3)], [round(t1, 4), round(f(m, 1), 3), E if key == "orbit" else "linear"]]
        tr[ch] = keys
    return tr


def apply_moves(shots, lines, moves=(), dolly_gap=8.0):
    """The story's camera on auto shots (which hold still): a line's `cam` (a move or preset, from a
    `[cam ...]` beat) goes on the shot that shows its start; where nothing is chosen, the presets choose:
    the opening shot is the hook (a push-in), a run is a chase (trucking with the runner, a shake), a
    shock line (a `[shock]` or a surprised face) a dolly zoom, at most one every `dolly_gap` s (more
    wears it out: a later one is a tension push instead)."""
    shots = sorted(shots, key=lambda s: s["at"])
    if not shots:
        return shots
    for ln in sorted(lines, key=lambda l: l["at"]):   # a chosen move starts with its line: a cut there
        if not ln.get("cam") or ln["cam"].get("auto") or not ln.get("actor"):
            continue
        k = max((k for k, s in enumerate(shots) if s["at"] <= ln["at"] + 0.1), default=0)
        s = shots[k]
        nxt = shots[k + 1]["at"] if k + 1 < len(shots) else 1e9
        if ln["at"] - s["at"] < 1.0 or nxt - ln["at"] < 1.0 or s.get("walker") or s["type"] == "insert":
            continue
        if s["type"] in ("establish", "wide", "full", "two", "group") or s["on"] != [ln["actor"]]:
            kind = "medium"
        else:
            kind = "close" if s["type"] == "medium" else "medium"
        shots.insert(k + 1, {"at": round(ln["at"], 4), "type": kind, "on": [ln["actor"]]})
    chosen = set()

    def covering(t):
        return max((k for k, s in enumerate(shots) if s["at"] <= t + 1e-6), default=0)

    def put(k, name, amount=None, sign=1):
        m, why = move_of(name, amount)
        if "truck" in m:
            m["truck"] = abs(m["truck"]) * sign
        shots[k]["move"], shots[k]["why"] = m, why
        chosen.add(k)

    for k, s in enumerate(shots):                # a run: the chase
        w = s.get("walker")
        if s.get("fall"):                        # the fall is the joke: the camera holds still and wide on it
            continue
        end = shots[k + 1]["at"] if k + 1 < len(shots) else 1e9
        m = next((m for m in moves if m["who"] == w and m.get("clip") == "run" and m["t0"] - 0.6 <= s["at"]
                  and min(m["t1"], end) - max(m["t0"], s["at"]) >= CHASE_MIN), None) if w else None
        if m:
            put(k, "chase", sign=1 if m["to"]["x"] >= m["from"]["x"] else -1)
    last_dolly = -1e9
    for ln in sorted(lines, key=lambda l: l["at"]):
        cam = ln.get("cam")
        if not cam:
            continue
        k = covering(ln["at"] + 0.1)
        if k in chosen and cam.get("auto"):
            continue
        name = cam["move"]
        m, _ = move_of(name)
        if m.get("dolly"):
            if shots[k]["type"] in ("establish", "wide") or shots[k].get("walker") or ln["at"] - last_dolly < dolly_gap:
                if cam.get("auto"):
                    name = "tension"                # a shock on a wide or too soon after the last: a slow push
                elif ln["at"] - last_dolly < dolly_gap:
                    name = "tension"
            if name != "tension":
                last_dolly = ln["at"]
        put(k, name, cam.get("amount"))
    if 0 not in chosen and not shots[0].get("walker"):
        put(0, "hook")
    return shots


def cutaways(shots, lines, duration, min_len=1.6):
    """A line spoken off a walk's shot (the speaker far from the walker): a cutaway to the speaker,
    then back to the walk, as TV does it, not a frame so wide that everyone is a speck."""
    for ln in sorted(lines, key=lambda l: l["at"]):
        mid = ln["at"] + ln["duration"] / 2
        k = max((i for i, x in enumerate(shots) if x["at"] <= mid), default=None)
        if k is None or not (shots[k].get("walk") or shots[k].get("walker")) or ln["actor"] in shots[k]["on"] or shots[k]["type"] == "close":
            continue
        start = max(round(ln["at"] - 0.15, 3), shots[k]["at"])
        if start - shots[k]["at"] < min_len:
            if shots[k].get("fall"):         # a fall is the gag: seen first, the cutaway after
                start = round(shots[k]["at"] + min_len, 3)
                if start > ln["at"] + ln["duration"] - 0.6:
                    continue
            else:
                start = shots[k]["at"]       # the cutaway takes the walk shot's cut (and hides the walker's jump)
        end = round(max(ln["at"] + ln["duration"] + 0.1, start + min_len), 3)
        nxt = shots[k + 1]["at"] if k + 1 < len(shots) else duration
        if nxt - start < min_len:
            if start == shots[k]["at"] and k + 1 < len(shots) and shots[k + 1]["on"] == [ln["actor"]]:
                shots[k + 1]["at"] = start   # the speaker's own shot comes next: it starts at this cut
                if shots[k].get("cut"):
                    shots[k + 1]["cut"] = True
                del shots[k]
            continue
        cut = {"at": start, "type": "close", "on": [ln["actor"]], "speaker": ln["actor"], "walk": True,
               "move": dict(DEFAULT_MOVE["close"])}
        if start == shots[k]["at"] and shots[k].get("cut"):
            cut["cut"] = True
        back = dict(shots[k], at=end) if nxt - end >= min_len else None
        if back:
            back.pop("cut", None)
        if start == shots[k]["at"]:
            shots[k:k + 1] = [cut] + ([back] if back else [])
        else:
            shots[k + 1:k + 1] = [cut] + ([back] if back else [])
    return shots


def auto_shots(lines, placed, duration, opening=2.5, min_len=1.6, hold=4.5, moves=(), holds=(), aspect=16 / 9):
    """A shot list from the lines, the way a sitcom covers a scene: a wide on everyone first; then a cut
    just before a line when its speaker is not the shot's subject (a close-up on a lone speaker, a two-shot
    of the speaker and the one spoken to); never a shot shorter than `min_len`; back to the wide when a
    line is spoken to everyone; a wide or group shot is held at most `hold` s once a line wants a closer
    shot. lines: [{actor, at, duration, to?}] in time. moves: the walks; a wide holds each walk whole, from
    just before the hand-over to just after the walker is back in front. holds: [(who, t0, t1)]: a fall, held
    in one wide shot on the one who falls and whoever stands by (lying, the body is on the floor line).
    aspect: the frame's width / height. A tall frame holds fewer people side by side: those far apart get
    a close-up each instead of a two-shot, and a wide keeps to the ones near the speaker.
    A lone speaker's shot is a medium (hips up: the hands and the acting in it, as the reference's
    dialogue is waist-up); a close-up only on a line marked `big` (a shock, a sad or happy punch line) or for
    an animal; the speaker sits on the third away from the one spoken to (room to look into), and the
    same speaker is never framed the same way three times running (the third is the other size, or a
    two-shot with the listener)."""
    everyone = list(placed)
    placed_all = placed
    tall = aspect < 1
    near_k = 0.55 if tall else 1.0              # how far apart (in heights) a frame still holds people well
    hmax = max(p["height"] for p in placed.values())

    def gathered(pl, who=None):
        """Everyone, or (when they have spread wider than the frame holds well) the speaker and those near."""
        xs = [q["x"] for q in pl.values()]
        if max(xs) - min(xs) <= (5.0 * near_k) * hmax or who not in pl:
            return list(pl)
        return sorted([n for n, q in pl.items() if abs(q["x"] - pl[who]["x"]) <= 2.2 * near_k * hmax], key=lambda n: pl[n]["x"])
    walks = {}
    for m in sorted(moves, key=lambda m: m["t0"]):
        walks.setdefault((m["who"], m["walk"]), []).append(m)
    windows = []                             # (start, end, [cut times], walker)
    leg_at = {}                              # (walker, a leg's start) -> the leg
    for (who_, _), legs in sorted(walks.items(), key=lambda kv: kv[1][0]["t0"]):
        windows.append((round(max(legs[0]["t0"] - 0.15, 0.0), 3), legs[-1]["t1"] + 0.25, [l["t0"] for l in legs[1:]], who_))
        for l in legs:
            leg_at[(who_, l["t0"])] = l
        leg_at[(who_, None)] = {"t0": legs[0]["t0"], "t1": legs[-1]["t1"], "from": legs[0]["from"], "to": legs[-1]["to"]}

    def by_path(who_, leg):
        """The walker(s) and whoever stands by the path (the shot that follows it): not everyone, or a far
        neighbour makes the frame so wide the walker is a speck. who_: one walker, or a tuple of walkers
        whose walks overlap (leg: None, their legs then)."""
        if isinstance(who_, tuple):
            out = set()
            for w_ in who_:
                out |= set(by_path(w_, leg_at[(w_, None)]))
            pa = placed_at(placed_all, moves, min(leg_at[(w_, None)]["t0"] for w_ in who_))
            return sorted(out, key=lambda n: pa[n]["x"])
        pa = placed_at(placed_all, moves, leg["t0"], leg["t1"])
        h = placed_all[who_]["height"]
        x0 = min(leg["from"]["x"], leg["to"]["x"]) - 1.2 * near_k * h
        x1 = max(leg["from"]["x"], leg["to"]["x"]) + 1.2 * near_k * h
        talk = {ln["actor"] for ln in lines if ln["at"] < leg["t1"] + 0.25 and ln["at"] + ln["duration"] > leg["t0"] - 0.15}
        # one who speaks meanwhile joins if near enough; a far one gets a cutaway instead (below)
        near = lambda q, k: x0 - k * near_k * h <= q["x"] <= x1 + k * near_k * h
        return sorted([n for n, q in pa.items() if n == who_ or near(q, 0) or (n in talk and near(q, 1.3))],
                      key=lambda n: pa[n]["x"])
    merged = []
    for w in windows:
        # (two walks close together share one wide; not in a tall frame, which cannot hold both well)
        if not tall and merged and w[0] <= merged[-1][1] + min_len and not w[2] and not merged[-1][2]:
            prev = merged[-1][3] if isinstance(merged[-1][3], tuple) else (merged[-1][3],)
            merged[-1] = (merged[-1][0], max(merged[-1][1], w[1]), [], tuple(dict.fromkeys(prev + (w[3],))))
        else:
            merged.append(w)
    for who_, h0, h1 in sorted(holds, key=lambda h: h[1]):
        merged.append((round(max(h0 - 0.15, 0.0), 3), h1 + 0.2, None, who_))
    merged.sort(key=lambda w: w[0])
    in_walk = lambda t: any(a - min_len < t < b for a, b, _, _ in merged)
    shots = [{"at": 0.0, "type": "wide", "on": everyone}]
    seen = {}                                # speaker -> the framings of its own shots so far

    def far_pair(a, b, pl):
        """Too far apart for one two-shot (each then gets its own shot)."""
        animal = any(pl[n].get("kind", "human") != "human" for n in (a, b))
        k = FAR_TWO_ANIMAL if animal else FAR_TWO
        return abs(pl[a]["x"] - pl[b]["x"]) > (k * near_k) * max(pl[a]["height"], pl[b]["height"])

    def single(who, to, big, pl):
        """A lone speaker's shot: its size, the third it sits on, never the same three times running."""
        human = pl[who].get("kind", "human") == "human"
        kind = "close" if (big or not human) else "medium"
        pref = None
        if to and to in pl and to != who:
            pref = ["left", "center", "right"] if pl[to]["x"] > pl[who]["x"] else ["right", "center", "left"]
        last2 = seen.get(who, [])[-2:]
        if len(last2) == 2 and last2[0] == last2[1] == (kind, (pref or ["center"])[0]):
            if to and to in pl and to != who and not far_pair(who, to, pl):
                return {"type": "two", "on": sorted({who, to}, key=lambda n: pl[n]["x"])}
            if human:
                kind = "close" if kind == "medium" else "medium"
            else:
                pref = ["left", "right"] if (pref or ["center"])[0] != "left" else ["right", "left"]
        want = {"type": kind, "on": [who]}
        if pref:
            want["prefer"] = pref
        return want
    for ln in sorted(lines, key=lambda l: l["at"]):
        who, to = ln["actor"], ln.get("to")
        placed = placed_at(placed_all, moves, ln["at"], ln["at"] + ln["duration"])
        cur = shots[-1]
        if in_walk(ln["at"] - 0.15):
            continue
        done = [a for a, b, _, _ in merged if cur["at"] < a and b <= ln["at"]]
        if done:                             # a walk's wide came in since: the line cuts from that
            cur = {"at": done[-1], "type": "wide", "on": gathered(placed, who)}
        broad = cur["type"] in ("wide", "group", "establish", "full")
        opening_crowd = len(shots) == 1 and len(set(cur["on"]) - {who, to}) > 0     # the opening wide holds others too
        if who in cur["on"] and (cur["type"] in ("close", "medium") or (to and to in cur["on"])) and not opening_crowd:
            if not broad or ln["at"] - cur["at"] < hold or to == "all" or ln["duration"] < min_len:
                continue
        far = to and to in placed and far_pair(who, to, placed)
        if to == "all":
            want = {"type": "wide", "on": gathered(placed, who)}
        elif to and to in placed and not far and not any(min(placed[who]["x"], placed[to]["x"]) < p["x"] < max(placed[who]["x"], placed[to]["x"])
                                                         for n, p in placed.items() if n not in (who, to)):
            want = {"type": "two", "on": sorted({who, to}, key=lambda n: placed[n]["x"])}
        else:                                  # alone, or someone between them: shot / reverse shot
            want = single(who, to, ln.get("big"), placed)
        if want["type"] == cur["type"] and want["on"] == cur["on"]:
            continue
        at = round(max(ln["at"] - 0.15, 0.0), 3)
        if len(shots) == 1 and at < opening <= ln["at"] + ln["duration"] - min_len:
            at = opening                     # a line under the opening wide gets its own shot once the place is seen
        if at < (opening if len(shots) == 1 else cur["at"] + min_len) or duration - at < min_len:
            continue
        shots.append(dict(want, at=at, speaker=who))
        if len(want["on"]) == 1:
            seen.setdefault(who, []).append((want["type"], want.get("prefer", ["center"])[0]))
    last_in = -1e9
    for ln in sorted(lines, key=lambda l: l["at"]):   # inserts: a cut in on the hands or the face mid-line, and back
        part = ln.get("insert")
        if not part:
            continue
        end = ln["at"] + ln["duration"]
        k = max((i for i, x in enumerate(shots) if x["at"] <= ln["at"] + 0.5), default=None)
        if k is None:
            continue
        cur = shots[k]
        t_in = round(max(ln["at"] + 0.5, cur["at"] + min_len), 3)
        t_out = round(t_in + min_len, 3)
        nxt = shots[k + 1]["at"] if k + 1 < len(shots) else duration
        if (t_out > end + 0.3 or nxt - t_in < min_len or duration - t_in < min_len or in_walk(t_in)
                or t_in - last_in < 8.0):
            continue                          # (no more than one insert in 8 s: it is a spice, not the meal)
        last_in = t_in
        add = [{"at": t_in, "type": "insert", "on": [ln["actor"]], "part": part, "speaker": ln["actor"], "insert": True}]
        if nxt - t_out >= min_len:
            add.append(dict(cur, at=t_out))
        shots[k + 1:k + 1] = add
    for a, b, cuts, who_ in merged:          # the walks' wides, the line shots inside them out
        shots = [s for s in shots if not (a - min_len < s["at"] < b) or s["at"] == 0.0 or s.get("walk")]
        if cuts is None:                     # a fall: the one who falls, full figure, with whoever is beside
            pa = placed_at(placed_all, moves, b)     # where they are by then (a walk that ends in it, arrived)
            me = pa[who_]
            by = sorted([n for n, q in pa.items() if abs(q["x"] - me["x"]) < 1.6 * near_k * me["height"]], key=lambda n: pa[n]["x"])
            shots.append({"at": a if a >= min_len else 0.0, "type": "wide", "on": by, "walk": True, "walker": who_, "fall": True})
            if a < min_len:
                shots = [x for x in shots if not (x["at"] == 0.0 and not x.get("walk"))]
        elif cuts:                           # cut short: it sets off (on it alone), the cut, it arrives among the rest
            if a >= min_len:
                shots.append({"at": a, "type": "full", "on": [who_], "walk": True, "walker": who_})
            else:
                shots = [s for s in shots if s["at"] != 0.0] + [{"at": 0.0, "type": "full", "on": [who_], "walk": True, "walker": who_}]
            shots += [{"at": c, "type": "wide", "on": by_path(who_, leg_at[(who_, c)]), "walk": True, "cut": True, "walker": who_}
                      for c in cuts]
        elif a >= min_len:                    # (sooner, the opening wide holds it)
            shots.append({"at": a, "type": "wide", "on": by_path(who_, leg_at.get((who_, None))), "walker": who_})
        shots.sort(key=lambda s: s["at"])
    shots = cutaways(shots, lines, duration, min_len)
    for s in shots:                          # static: the story's beats and presets move the camera (build.py)
        s["move"] = dict(DEFAULT_MOVE[s["type"]])
    return shots
