"""An episode as data -> a finished toon-scene. No episode code: the staging (set, marks, shots), the
lines (voices), the props and the beats (actions at a line or a time) are all in `<ep>.episode.json`.

    python -m staging episode ep.episode.json -o ep.scene.json

episode = {
  "staging": "ep.staging.json",          # (relative to the episode file) set, cast on marks, shots
  "mood": "afternoon",                   # optional: overrides the staging's; or a timeline (weather.py)
  "weather": "rain",                     # optional: clear cloudy drizzle rain storm fog windy, or a timeline
  "voices": "voice-timeline.json",       # optional: each line's real length and mouth cues, by its text
  "duration": 18 | {"line": "l7", "end": true, "offset": 1.4},
  "shots": [{"at": {"line": "l3", "offset": -0.4}, "type": "close", "on": ["puchu"]}],   # optional: the staging's otherwise
  "props": [{"id": "spoon1", "kind": "spoon", "mark": "counter-top", "dx": 0, "shadow": false}],
  "lines": [{"id": "l1", "actor": "puchu", "text": "...", "at": 0.6, "duration": 1.35, "to": "karim"},
            {"id": "l2", "actor": "karim", "text": "...", "after": "l1", "gap": 0.4}],
  "beats": [{"line": "l1", "offset": -0.35, "do": "tap", "who": "puchu"}, ...]
}

A time is a number (s), or {"line": id, "end": bool, "offset": s}. A place ("to", "at", "over") is a cast
id, a prop id, a set mark or [x, y].

Beats (`do`), each one shaped like an animator would key it (a wind-up 2-3 frames before the move, an
overshoot as it lands, a settle; the body squashes before it and stretches into it):
  point    who, at (place), hand ("L"/"R", default the side towards it), duration
  shock    who, duration: both hands up open beside the head, brows up, mouth open, a lean back
  catch    who, prop, hold (s), tug (place: what pulls it), hand: the prop flies into the hand, is held
           (it tugs towards `tug`), let go; it flies on to `tug` when given
  fly      prop, to (place), over (place: the arc goes over it), spin (turns), land (deg from flat), heap
  tap      who (a quad): the front paw slaps down
  emote    who, face (smile, surprised, angry, sad, happy), duration
  look     who, at (place), duration: an explicit look (otherwise looks are automatic: below)
Automatic: listeners look at the speaker, everyone follows a flying prop, a pointer looks where it
points; quads swish their tails and flick their ears on events; lips follow the voices.
"""
import json
import math
import random
import sys
from pathlib import Path

from .build import build as _build, shadow_art
from .sets import CARTOON, LIB

sys.path.insert(0, str(CARTOON / "tools/layers"))
from bn_visemes import cues as bn_cues  # noqa: E402
from rigkit import add_elbow_tracks, add_joint_tracks  # noqa: E402

E, OUT, IN = "sineInOut", [0.33, 1, 0.68, 1], [0.5, 0, 0.75, 0]
EPISODE_KEYS = {"staging", "mood", "weather", "voices", "duration", "shots", "props", "lines", "beats", "about"}
LINE_KEYS = {"id", "actor", "text", "at", "after", "gap", "duration", "to", "offscreen", "about"}
PROP_KEYS = {"id", "kind", "mark", "dx", "dy", "x", "y", "rotation", "scale", "z", "shadow", "about"}
BEAT_KEYS = {"do", "who", "prop", "at", "line", "end", "offset", "to", "over", "hand", "duration", "hold", "tug",
             "spin", "land", "heap", "face", "silent", "about"}
REST = {"rotation": 0.0, "squash": 0.0, "scaleX": 1.0}
FACES = {"smile": {"mouth": ["smile", "smile3"]}, "happy": {"mouth": ["smile", "smile3"], "brows": ["raised"]},
         "surprised": {"brows": ["raised"], "mouth": ["o", "wide", "meow"]}, "angry": {"brows": ["angry"], "mouth": ["closed"]},
         "sad": {"brows": ["sad"], "mouth": ["closed"]}}
REACH = {"shock": 2.4, "point": 1.9, "catch": 1.6}      # how much wider than at rest a gesture makes the figure
IDLE = 1.2           # s: nothing to look at for this long, the head comes back to the front
LOOK, LOOK_MAX = 2.6, 3.5     # degrees: a head turn towards someone (front-view heads: a tilt, never past 3.5)


def _sign(v):
    return 1 if v > 0 else -1 if v < 0 else 0


class Tracks:
    """Channels of keys. An action puts its keys over its window: what was there inside the window goes."""

    def __init__(self):
        self.ch = {}

    def value(self, ch, t, rest):
        keys = self.ch.get(ch)
        if not keys:
            return rest
        before = [k for k in keys if k[0] <= t + 1e-9]
        return before[-1][1] if before else keys[0][1]

    def put(self, ch, keys, rest=None):
        keys = [[round(k[0], 4)] + list(k[1:]) for k in keys]
        t0, t1 = keys[0][0], keys[-1][0]
        old = self.ch.get(ch)
        if old is None:
            old = [[0, rest if rest is not None else keys[0][1]]] if t0 > 0 else []
        kept = [k for k in old if k[0] < t0 - 1e-6 or k[0] > t1 + 1e-6]
        self.ch[ch] = sorted(kept + keys, key=lambda k: k[0])


class Rig:
    def __init__(self, path):
        d = json.loads(Path(path).read_text(encoding="utf-8"))
        self.bones = {b["id"]: b for b in d["skeleton"]}
        self.switch = {p["id"]: list(p["variants"]) for p in d["parts"] if "variants" in p}
        self.anchors = d.get("anchors", {})
        self.human = "armU_R" in self.bones

    def has(self, part, variant):
        return variant in self.switch.get(part, [])

    def pick(self, part, wanted):
        return next((v for v in wanted if self.has(part, v)), None)

    def arm(self, side):
        """The arm's setup geometry (rig px): shoulder, the upper arm and the forearm + palm vectors."""
        u, l = self.bones[f"armU_{side}"], self.bones[f"armL_{side}"]
        sh, el, wr = u["from"], u["to"], l["to"]
        g = self.anchors.get(f"grip_{side}")
        palm = g["at"] if g else (wr[0] + 0.3 * (wr[0] - el[0]), wr[1] + 0.3 * (wr[1] - el[1]))
        return sh, (el[0] - sh[0], el[1] - sh[1]), (palm[0] - el[0], palm[1] - el[1])


def _ang(v):
    return math.degrees(math.atan2(v[1], v[0]))


def _rot(v, a):
    c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
    return (v[0] * c - v[1] * s, v[0] * s + v[1] * c)


def _wrap(x):
    return (x + 180) % 360 - 180


class Actor:
    def __init__(self, aid, rig, placed):
        self.id, self.rig, self.p = aid, rig, placed
        self.x, self.y, self.s = placed["x"], placed["y"], placed["scale"]

    def ch(self, what):
        return f"actors.{self.id}.{what}"

    def world(self, v):
        return (self.x + self.s * v[0], self.y + self.s * v[1])

    def head(self):
        a = self.rig.anchors.get("head")
        return self.world(a["at"]) if a else (self.x, self.y - 0.8 * self.p["height"])

    def solve(self, side, target, body=0.0):
        """armU, armL rotations that put the palm on world point `target`, the body leaning `body` (the elbow
        on the lower side: the way these arms bend)."""
        sh, U0, F0 = self.rig.arm(side)
        t = ((target[0] - self.x) / self.s, (target[1] - self.y) / self.s)
        s = _rot(sh, body)
        d = (t[0] - s[0], t[1] - s[1])
        lu, lf, dd = math.hypot(*U0), math.hypot(*F0), math.hypot(*d)
        dd = min(max(dd, abs(lu - lf) + 1e-3), lu + lf - 1e-3)
        a = math.degrees(math.acos(max(-1, min(1, (lu * lu + dd * dd - lf * lf) / (2 * lu * dd)))))
        base = _ang(d)
        best = None
        for au in (base - a, base + a):
            e = (s[0] + lu * math.cos(math.radians(au)), s[1] + lu * math.sin(math.radians(au)))
            if best is None or e[1] > best[1][1]:
                best = (au, e)
        au, e = best
        af = _ang((t[0] - e[0], t[1] - e[1]))
        ru = au - _ang(U0) - body
        rl = af - _ang(F0) - body - ru
        return round(_wrap(ru), 2), round(_wrap(rl), 2)

    def palm(self, side, ru, rl, body=0.0):
        sh, U0, F0 = self.rig.arm(side)
        s, u, f = _rot(sh, body), _rot(U0, body + ru), _rot(F0, body + ru + rl)
        return self.world((s[0] + u[0] + f[0], s[1] + u[1] + f[1]))

    def reach(self, side, direction, frac=0.92):
        """A world point at `frac` of the arm's length from the shoulder, along `direction` (dx, dy)."""
        sh, U0, F0 = self.rig.arm(side)
        L = (math.hypot(*U0) + math.hypot(*F0)) * self.s * frac
        n = math.hypot(*direction) or 1
        o = self.world(sh)
        return (o[0] + direction[0] / n * L, o[1] + direction[1] / n * L)


class Episode:
    def __init__(self, ep, ep_path, out_path):
        extra = set(ep) - EPISODE_KEYS
        if extra:
            raise ValueError(f"episode: unknown field(s) {sorted(extra)}")
        self.ep, self.dir = ep, Path(ep_path).resolve().parent
        self.out = Path(out_path).resolve()
        self.staging = json.loads((self.dir / ep["staging"]).read_text(encoding="utf-8"))
        for k in ("mood", "weather"):
            if ep.get(k):
                self.staging[k] = ep[k]
        self.voices = {}
        if ep.get("voices") and (self.dir / ep["voices"]).exists():
            vt = json.loads((self.dir / ep["voices"]).read_text(encoding="utf-8"))
            self.voices = {l["text"]: l for l in vt["lines"]}
        self.tr = Tracks()
        self.script, self.sfx = [], []
        self.props, self.where = {}, {}          # prop id -> scene prop; prop id -> [(t, x, y)] (where it is from t)
        self.flights = []                        # (t0, t1, prop id): everyone watches it
        self.looks = []                          # (actor, t0, t1, place)
        self.events = []                         # (t, x): something happens there (tails swish, ears flick)
        self.heaps = {}                          # place -> spoons landed on its heap
        self.arm_free = {}                       # arm channel -> (its hold's end, when it is home)

    # ------------------------------------------------------------------ times and places
    def lines_timed(self):
        out, by = [], {}
        for ln in self.ep["lines"]:
            extra = set(ln) - LINE_KEYS
            if extra:
                raise ValueError(f"line {ln.get('id')}: unknown field(s) {sorted(extra)}")
            v = self.voices.get(ln["text"])
            dur = v["dur"] if v else ln["duration"]
            if v and v["speaker"] != ln["actor"]:
                raise ValueError(f"line {ln['id']}: the voice is {v['speaker']}'s, not {ln['actor']}'s")
            if "at" in ln:
                at = ln["at"]
            else:
                prev = by[ln["after"]] if "after" in ln else out[-1]
                at = prev["at"] + prev["duration"] + ln.get("gap", 0.35)
            row = dict(ln, at=round(at, 4), duration=dur, cues=v["cues"] if v else bn_cues(ln["text"], dur))
            out.append(row)
            by[ln["id"]] = row
        self.lines = out
        self.by_line = by
        return out

    def t(self, spec, default=None):
        if spec is None:
            return default
        if isinstance(spec, (int, float)):
            return float(spec)
        ln = self.by_line[spec["line"]]
        return round(ln["at"] + (ln["duration"] if spec.get("end") else 0) + spec.get("offset", 0), 4)

    def beat_time(self, b):
        if "at" in b and not isinstance(b["at"], (str, list)):
            return self.t(b["at"])
        if "line" in b:
            return self.t({"line": b["line"], "end": b.get("end", False), "offset": b.get("offset", 0)})
        raise ValueError(f"beat {b}: give it a time (at: s) or a line")

    def place(self, spec, t=0.0):
        if isinstance(spec, (list, tuple)):
            return tuple(spec)
        if spec in self.actors:
            return self.actors[spec].head()
        if spec in self.where:
            return self.prop_at(spec, t)
        x, y, _ = self.set.mark(spec)
        return (x, y)

    def prop_at(self, pid, t):
        """Where the prop is at t: at rest where it last landed; in flight, on the line between (for looks)."""
        for t0, t1, p in self.flights:
            if p == pid and t0 < t < t1:
                a = [w for w in self.where[pid] if w[0] <= t0 + 1e-9][-1]
                b = next(w for w in self.where[pid] if abs(w[0] - t1) < 1e-6)
                f = (t - t0) / (t1 - t0)
                return a[1] + f * (b[1] - a[1]), a[2] + f * (b[2] - a[2])
        pts = [w for w in self.where[pid] if w[0] <= t + 1e-9] or self.where[pid][:1]
        return pts[-1][1], pts[-1][2]

    # ------------------------------------------------------------------ building
    def build(self):
        lines = self.lines_timed()
        d = self.ep.get("duration", self.staging.get("duration"))
        dur = self.t(d) if isinstance(d, dict) else float(d)
        self.duration = dur
        if "shots" in self.ep:
            self.staging["shots"] = self.ep["shots"]
        shots = self.staging.get("shots", "auto")
        if isinstance(shots, list):          # shot times may name a line
            self.staging["shots"] = [dict(s, at=self.t(s["at"])) for s in shots]
        for k in ("mood", "weather"):            # a sky timeline's times may name a line too
            if isinstance(self.staging.get(k), list):
                self.staging[k] = [dict(c, at=self.t(c.get("at", 0))) for c in self.staging[k]]
        slots = [{"actor": l["actor"], "at": l["at"], "duration": l["duration"], "to": l.get("to"),
                  "offscreen": l.get("offscreen", False)} for l in lines]
        reach = []                               # arms out: the shots over it frame the gesture whole
        for b in self.ep.get("beats", []):
            if b.get("do") in REACH:
                t0 = self.beat_time(b)
                reach.append((b["who"], t0 - 0.2, t0 + b.get("duration", 1.2) + 0.3, REACH[b["do"]]))
        base, info = _build(self.staging, self.out, duration=dur, lines=slots, reach=reach)
        self.base, self.info, self.set = base, info, info["set"]
        cast = {a["id"]: a for a in base["actors"]}
        self.actors = {n: Actor(n, Rig((self.out.resolve().parent / base["characters"][n])), info["placed"][n])
                       for n in cast}
        self.layers = base["layers"]
        self.make_props()
        for ln in lines:
            self.script.append({"at": ln["at"], "actor": ln["actor"], "action": "say", "text": ln["text"],
                                "duration": ln["duration"], "bubble": False, "cues": ln["cues"]})
        beats = sorted(self.ep.get("beats", []), key=self.beat_time)
        for b in beats:
            extra = set(b) - BEAT_KEYS
            if extra:
                raise ValueError(f"beat {b.get('do')} at {b.get('at', b.get('line'))}: unknown field(s) {sorted(extra)}")
            fn = getattr(self, "do_" + b["do"], None)
            if fn is None:
                raise ValueError(f"unknown beat {b['do']!r}: point, shock, catch, fly, tap, emote, look")
            fn(b, self.beat_time(b))
        self.auto_looks()
        for a in self.actors.values():
            if not a.rig.human:
                self.animal_life(a)
        scene = dict(base, props=list(self.props.values()))
        scene["tracks"] = dict(base["tracks"], **self.tr.ch)
        scene["script"] = sorted(base["script"] + self.script, key=lambda a: a["at"])
        self.out.write_text(json.dumps(scene, ensure_ascii=False), encoding="utf-8")
        fps = scene["fps"]
        for a in self.actors.values():          # the joints follow the bones: sampled from the written scene
            if a.rig.human and "elbow_R" in a.rig.switch:
                add_elbow_tracks(self.out, a.id, fps=fps)
            elif "tailj" in a.rig.switch:
                add_joint_tracks(self.out, a.id, {"tailj": ("tail2", True)}, fps=fps)
        sfx = sorted(self.sfx, key=lambda e: e[1])
        self.out.with_suffix("").with_suffix(".sfx.json").write_text(
            json.dumps({"about": "sound events from the beats: [file, at, length, gain]; ambience: loops from the sky",
                        "events": sfx, "ambience": info.get("ambience", [])}, ensure_ascii=False),
            encoding="utf-8")
        return json.loads(self.out.read_text(encoding="utf-8")), info

    def prop_sfx(self, pid):
        kind = next(p for p in self.ep["props"] if p["id"] == pid)["kind"]
        return self.lib[kind].get("sfx", {})

    def make_props(self):
        lib = self.lib = {k: v for k, v in json.loads((LIB / "props.json").read_text(encoding="utf-8")).items() if k != "about"}
        for p in self.ep.get("props", []):
            extra = set(p) - PROP_KEYS
            if extra:
                raise ValueError(f"prop {p.get('id')}: unknown field(s) {sorted(extra)}")
            k = lib[p["kind"]]
            if "mark" in p:
                x, y, _ = self.set.mark({"mark": p["mark"], "dx": p.get("dx", 0), "dy": p.get("dy", 0)})
            else:
                x, y = p["x"], p["y"]
            prop = {"id": p["id"], "art": k["art"], "x": x, "y": y, "rotation": p.get("rotation", k.get("rotation", 0)),
                    "scale": p.get("scale", k.get("scale", 1)), "z": p.get("z", k.get("z", 9))}
            self.props[p["id"]] = prop
            self.where[p["id"]] = [(0.0, x, y)]
            if p.get("shadow"):
                r = k.get("radius", 16) * prop["scale"] * 1.05
                self.layers.append({"id": f"sh_{p['id']}", "z": -5, "x": x + 2, "y": y + 6,
                                    "art": shadow_art(r, max(3.2, r * 0.21), 0.4, 0.2)})

    # ------------------------------------------------------------------ weight: the body goes first
    def weight(self, a, t, wind=-0.025, go=0.02):
        ch = a.ch("bones.body.squash")
        self.tr.put(ch, [[t - 0.1, 0], [t, wind, E], [t + 0.2, go, OUT], [t + 0.38, -go / 3, E], [t + 0.56, 0, E]], rest=0)

    def lean(self, a, t0, t1, deg):
        ch = a.ch("bones.body.rotation")
        self.tr.put(ch, [[t0 - 0.1, 0], [t0, -0.3 * deg, E], [t0 + 0.25, deg, OUT], [t1, deg * 0.85],
                         [t1 + 0.3, -0.25 * deg, E], [t1 + 0.55, 0, E]], rest=0)

    def arm(self, a, side, t0, t_on, t_off, ru, rl, hand=None, over=0.1, back=0.35):
        """An arm from where it is to (ru, rl) by t_on (a wind-up the other way first, past it, back), held to
        t_off, home by t_off + back (past rest, then rest). The forearm drags behind the upper arm, both
        ways (it leaves a little after it and comes home after it, its bend kept while the elbow drops:
        the hand stays near the body on the way down instead of sweeping out at arm's length)."""
        for bone, target in (("armU", ru), ("armL", rl)):
            drag_on, drag_back = (0.04, 0.12) if bone == "armL" else (0.0, 0.0)
            ch = a.ch(f"bones.{bone}_{side}.rotation")
            prev = self.arm_free.get(ch)
            if prev and t0 < prev[1]:            # still on its way home: go straight on from the pose it held
                self.tr.ch[ch] = [k for k in self.tr.ch[ch] if not (prev[0] + 1e-6 < k[0] <= prev[1] + 1e-6)]
            self.arm_free[ch] = (t_off, t_off + (back + 0.14 + drag_back if back is not None else 0))
            s = self.tr.value(ch, t0, 0.0)
            d = target - s
            sg = _sign(d)
            wind = min(0.12 * abs(d), 8)
            ov = min(over * abs(d), 6)
            settle = min(0.08 * abs(target), 5)
            on = t_on + drag_on
            keys = [[t0, s], [t0 + 0.07 + drag_on, round(s - sg * wind, 2), E], [on, round(target + sg * ov, 2), OUT],
                    [on + 0.12, target, E], [max(t_off, on + 0.13) + drag_back, target]]
            if back is not None:
                tb = max(t_off, on + 0.13) + drag_back
                keys += [[tb + back, round(-_sign(target) * settle, 2), E], [tb + back + 0.14, 0, E]]
            self.tr.put(ch, keys, rest=0)
        if hand and a.rig.has(f"hand_{side}", hand):
            self.tr.put(a.ch(f"parts.hand_{side}.variant"),
                        [[t_on - 0.12, hand]] + ([[t_off + back * 0.6, "relaxed"]] if back is not None else []), rest="relaxed")

    def face(self, a, t0, t1, face):
        for part, wanted in FACES[face].items():
            v = a.rig.pick(part, wanted)
            if not v:
                continue
            if part == "mouth" and any(l["actor"] == a.id and l["at"] < t1 and l["at"] + l["duration"] > t0 for l in self.lines):
                continue                              # the voice owns the mouth
            rest = "rest"
            self.tr.put(a.ch(f"parts.{part}.variant"), [[t0, v], [t1, rest]], rest=rest)

    def side_towards(self, a, x):
        return "L" if x > a.x else "R"                # the rig's L arm is on the viewer's right

    # ------------------------------------------------------------------ beats
    def do_point(self, b, t):
        a = self.actors[b["who"]]
        if not a.rig.human:
            raise ValueError(f"point: {a.id} has no arms")
        tx, ty = self.place(b["at"], t)
        side = b.get("hand") or self.side_towards(a, tx)
        dur = b.get("duration", 1.2)
        sh = a.world(a.rig.arm(side)[0])
        dx = tx - sh[0]                       # pointed at shoulder height, a little up: it reads over a counter
        goal = a.reach(side, (dx, max(-0.3 * abs(dx), min(ty - sh[1], 0.0)) - 0.12 * abs(dx)))
        ru, rl = a.solve(side, goal)
        self.arm(a, side, t - 0.12, t + 0.18, t + dur, ru, rl, hand="point")
        self.weight(a, t - 0.05, -0.012, 0.012)
        self.lean(a, t, t + dur, 1.2 * _sign(tx - a.x))
        self.looks.append((a.id, t - 0.1, t + dur, b["at"]))

    def do_shock(self, b, t):
        a = self.actors[b["who"]]
        dur = b.get("duration", 1.1)
        if a.rig.human:
            for k, side in enumerate(("R", "L")):
                out_ = -1 if side == "R" else 1
                hx, hy = a.head()
                goal = (hx + out_ * 0.3 * a.p["height"], hy)       # open hands out beside the head
                ru, rl = a.solve(side, goal)
                lag = 0.12 * k                      # the second hand three frames after the first
                self.arm(a, side, t - 0.1 + lag, t + 0.2 + lag, t + dur, ru, rl, hand="open")
            self.lean(a, t, t + dur, -1.3)
            self.weight(a, t - 0.02, -0.03, 0.025)
        else:
            self.weight(a, t - 0.02, 0.02, -0.03)
        self.face(a, t, t + dur, "surprised")
        self.events.append((t, a.x))

    def do_tap(self, b, t):
        a = self.actors[b["who"]]
        if "leg_L" not in a.rig.bones:
            raise ValueError(f"tap: {a.id} has no front paw (leg_L)")
        t0 = t - 0.25
        self.tr.put(a.ch("bones.leg_L.scaleX"), [[t0, 1], [t0 + 0.1, 1.03, E], [t0 + 0.3, 0.77, OUT], [t0 + 0.42, 0.79, E],
                                                 [t0 + 0.52, 1.03, IN], [t0 + 0.6, 1.0, E]], rest=1)
        self.tr.put(a.ch("bones.leg_L.rotation"), [[t0 + 0.08, 0], [t0 + 0.3, -5, OUT], [t0 + 0.5, 2, IN], [t0 + 0.6, 0, E]], rest=0)
        self.weight(a, t0 + 0.13, 0.02, -0.04)
        self.events.append((t, a.x))

    def do_emote(self, b, t):
        a = self.actors[b["who"]]
        if b["face"] not in FACES:
            raise ValueError(f"emote: face {b['face']!r}: use one of {sorted(FACES)}")
        self.face(a, t, t + b.get("duration", 1.0), b["face"])

    def do_look(self, b, t):
        self.looks.append((b["who"], t, t + b.get("duration", 1.0), b["at"]))

    def do_fly(self, b, t, start=None, end_at=None):
        """A prop's flight from where it is: a wobble, off along an arc (over `over`), a turn over, landing."""
        pid = b["prop"]
        p = self.props[pid]
        x0, y0 = start or self.prop_at(pid, t)
        tx, ty = end_at or self.place(b["to"], t)
        rnd = random.Random(f"{pid}{t}")
        if b.get("heap") and not end_at:
            tx, ty = tx + rnd.uniform(-14, 16), ty + rnd.uniform(2, 8)
        dist = math.hypot(tx - x0, ty - y0)
        T = b.get("duration") or round(min(max(0.55 * (dist / 600) ** 0.5, 0.45), 1.1), 3)
        if b.get("over"):
            ox, oy = self.place(b["over"], t)
            apex = (ox, min(oy, y0, ty) - 0.12 * dist)
        else:
            apex = ((x0 + tx) / 2, min(y0, ty) - max(60, 0.3 * dist))
        ta, t1 = t + T / 2, t + T
        R0 = p["rotation"]
        spin = 360 * b.get("spin", 1) + b.get("land", 0)
        r_now = self.tr.value(f"props.{pid}.rotation", t, R0)
        self.tr.put(f"props.{pid}.x", [[t, x0], [ta, round(apex[0], 1), E], [t1, round(tx, 1), IN]], rest=x0)
        self.tr.put(f"props.{pid}.y", [[t, y0], [ta, round(apex[1], 1), OUT], [t1, round(ty, 1), IN]], rest=y0)
        rot = [[t, r_now], [ta, round(r_now + spin / 2, 1), E], [t1, round(r_now + spin, 1), E]]
        if start is None:                     # off a resting place: a wobble first
            rot = [[t - 0.2, r_now], [t - 0.13, r_now - 9, E], [t - 0.06, r_now + 8, E]] + rot
        self.tr.put(f"props.{pid}.rotation", rot, rest=R0)
        self.where[pid].append((t1, tx, ty))
        self.flights.append((t, t1, pid))
        snd = self.prop_sfx(pid)
        if snd.get("fly") and not b.get("silent"):
            self.sfx.append([snd["fly"], round(t + 0.02, 4), 0.38, 0.32])
        if snd.get("land") and not b.get("silent"):
            self.sfx.append([snd["land"], round(t1, 4), 0.75, 0.55])
        if b.get("heap"):                     # a heap's shadow: there from the first, darker with each
            sid = f"sh_heap_{b['to']}"
            if sid not in self.heaps:
                hx, hy = self.place(b["to"], 0)
                self.layers.append({"id": sid, "z": -5, "x": hx + 2, "y": hy + 5, "opacity": 0,
                                    "art": shadow_art(30, 4.5, 0.4, 0.2)})
            n = self.heaps[sid] = self.heaps.get(sid, 0) + 1
            ch = f"layers.{sid}.opacity"
            op = round(min(1.0, 0.55 + 0.15 * (n - 1)), 2)
            self.tr.put(ch, [[t1 - 0.02, self.tr.value(ch, t1, 0)], [t1 + 0.02, op]], rest=0)
        self.events.append((t1, tx))
        return t1

    def do_catch(self, b, t):
        """The prop flies off its place into the hand at `t`, is held for `hold` s (tugged towards `tug`), let go."""
        a = self.actors[b["who"]]
        pid = b["prop"]
        hold = b.get("hold", 2.0)
        tug = b.get("tug")
        tug_xy = self.place(tug, t) if tug else None
        side = b.get("hand") or ("R" if f"grip_R" in a.rig.anchors else "L")
        if f"grip_{side}" not in a.rig.anchors:
            raise ValueError(f"catch: {a.id} has no grip_{side} anchor")
        sh = a.world(a.rig.arm(side)[0])
        out_ = -1 if side == "R" else 1
        catch = a.reach(side, (out_, 0.08), 0.82)          # the hand out to the side at the shoulder, not quite straight
        ru, rl = a.solve(side, catch)
        t_rel = t + hold
        # the prop: off its place, an arc, into the hand at t
        x0, y0 = self.prop_at(pid, t)
        mid = ((x0 + catch[0]) / 2, min(y0, catch[1]) - 0.15 * abs(catch[0] - x0))
        R0 = self.tr.value(f"props.{pid}.rotation", t, self.props[pid]["rotation"])
        t_off = t - 0.4
        self.tr.put(f"props.{pid}.x", [[t_off, x0], [t - 0.18, round(mid[0], 1), E], [t, round(catch[0], 1), IN]], rest=x0)
        self.tr.put(f"props.{pid}.y", [[t_off, y0], [t - 0.18, round(mid[1], 1), OUT], [t, round(catch[1], 1), IN]], rest=y0)
        self.tr.put(f"props.{pid}.rotation", [[t_off - 0.2, R0], [t_off - 0.13, R0 - 9, E], [t_off - 0.06, R0 + 8, E],
                                              [t_off, R0, E], [t, R0 + 98, E]], rest=R0)
        self.flights.append((t_off, t, pid))
        self.where[pid].append((t, catch[0], catch[1]))
        snd = self.prop_sfx(pid)
        if snd.get("fly"):
            self.sfx.append([snd["fly"], round(t_off + 0.02, 4), 0.38, 0.32])
        # the arm: up a beat early, out past the catch, onto it; the grab
        self.arm(a, side, t - 0.5, t - 0.18, t, ru, rl, hand="open", back=None)
        self.script.append({"at": round(t, 4), "actor": a.id, "action": "grab", "prop": pid, "anchor": f"grip_{side}"})
        self.sfx.append(["pop.wav", round(t, 4), 0.14, 0.7])
        if a.rig.has(f"hand_{side}", "grip"):
            self.tr.put(a.ch(f"parts.hand_{side}.variant"), [[t, "grip"]], rest="relaxed")
        if a.rig.has("grip_shadow", "grip"):
            self.tr.put(a.ch("parts.grip_shadow.variant"), [[t, "grip"], [t_rel, "off"]], rest="off")
        # the hold: tugged towards `tug` in jerks, the body pulled after it, the other arm out for balance
        U, L, B = a.ch(f"bones.armU_{side}.rotation"), a.ch(f"bones.armL_{side}.rotation"), a.ch("bones.body.rotation")
        uk, lk, bk = [], [], [[t, 0]]
        n = max(2, int(hold / 0.28))
        pull = _sign(tug_xy[0] - a.x) if tug_xy else 0
        lean = 0.0
        for k in range(1, n + 1):
            tk = t + 0.22 + (hold - 0.3) * k / n
            lean = round(pull * (1.0 + 2.4 * k / n) * (1 if k % 2 else 0.6), 2)
            jx = catch[0] + pull * (4 + 6 * k / n) * (1 if k % 2 else 0.4)
            u, l = a.solve(side, (jx, catch[1] + 2 + 3 * k / n), lean)
            uk.append([tk, u, E]); lk.append([tk, l, E]); bk.append([tk, lean, E])
        if pull:
            self.tr.put(U, [[t, ru]] + uk, rest=0)
            self.tr.put(L, [[t, rl]] + lk, rest=0)
            other = "L" if side == "R" else "R"
            o = -1 if other == "R" else 1
            self.tr.put(a.ch(f"bones.armU_{other}.rotation"), [[t + 0.05, 0], [t + 0.2, o * 3, E], [t + 0.55, -o * 14, OUT],
                                                              [t_rel - 0.3, -o * 16, E], [t_rel + 0.1, -o * 6, E],
                                                              [t_rel + 0.4, -o * 12, E], [t_rel + 0.8, 0, E]], rest=0)
            self.tr.put(a.ch(f"bones.armL_{other}.rotation"), [[t + 0.1, 0], [t + 0.18, o * 3, E], [t + 0.6, -o * 18, OUT],
                                                              [t_rel - 0.3, -o * 22, E], [t_rel + 0.2, -o * 8, E],
                                                              [t_rel + 0.6, o * 3, E], [t_rel + 0.8, 0, E]], rest=0)
            if a.rig.has(f"hand_{other}", "open"):
                self.tr.put(a.ch(f"parts.hand_{other}.variant"), [[t + 0.5, "open"], [t_rel + 0.7, "relaxed"]], rest="relaxed")
            self.face(a, t + 0.05, t_rel - 0.05, "angry")
        # let go: the prop leaves from the palm; the arm flies after it and swings back past rest
        u_rel = uk[-1][1] if uk else ru
        l_rel = lk[-1][1] if lk else rl
        px, py = a.palm(side, u_rel, l_rel, lean)
        self.tr.put(f"props.{pid}.x", [[t_rel, round(px, 1)]], rest=px)
        self.tr.put(f"props.{pid}.y", [[t_rel, round(py, 1)]], rest=py)
        self.tr.put(f"props.{pid}.rotation", [[t_rel, R0 + 98]], rest=R0)
        self.script.append({"at": round(t_rel, 4), "actor": a.id, "action": "release", "prop": pid})
        self.sfx.append(["slide-whistle.wav", round(t_rel, 4), 0.64, 0.4])
        self.where[pid].append((t_rel, px, py))
        sg = _sign(u_rel) or 1
        self.tr.put(U, [[t_rel, u_rel], [t_rel + 0.12, u_rel - sg * 14, OUT], [t_rel + 0.42, -sg * 8, E],
                        [t_rel + 0.75, sg * 3, E], [t_rel + 1.05, 0, E]], rest=0)
        sl = _sign(l_rel) or 1
        self.tr.put(L, [[t_rel, l_rel], [t_rel + 0.12, l_rel + sl * 18, OUT], [t_rel + 0.42, -sl * 16, E],
                        [t_rel + 0.75, sl * 5, E], [t_rel + 1.05, 0, E]], rest=0)
        if a.rig.has(f"hand_{side}", "relaxed"):
            self.tr.put(a.ch(f"parts.hand_{side}.variant"), [[t_rel + 0.5, "relaxed"]], rest="relaxed")
        self.tr.put(B, bk + [[t_rel + 0.1, -pull * 1.2 + lean, OUT], [t_rel + 0.35, -pull * 2.2, E],
                             [t_rel + 0.65, pull * 0.8, E], [t_rel + 0.95, 0, E]], rest=0)
        self.weight(a, t - 0.47, -0.025, 0.02)
        self.weight(a, t_rel, -0.02, 0.02)
        self.looks.append((a.id, t - 0.6, t_rel + 0.6, pid))
        if tug:
            # on to what pulls it (the slide whistle is its sound: no landing ding)
            self.do_fly({"prop": pid, "to": tug, "heap": b.get("heap", True), "silent": True, "spin": 0.7},
                        t_rel + 0.02, start=(px, py))

    # ------------------------------------------------------------------ automatic: looks, animals' life
    def auto_looks(self):
        """Each head turns (a tilt, the front-view heads) to what holds its attention: the prop in the air,
        a speaker, what it points at; with an anticipation the other way, a pass and a settle."""
        for a in self.actors.values():
            want = []                                   # (t0, t1, place, priority)
            for ln in self.lines:
                if ln["actor"] != a.id:
                    want.append((ln["at"] - 0.1, ln["at"] + ln["duration"], ln["actor"], 1))
                elif ln.get("to") and ln["to"] in self.actors:
                    want.append((ln["at"] - 0.15, ln["at"] + ln["duration"], ln["to"], 1))
                else:                                   # said out front: to the audience
                    want.append((ln["at"] - 0.15, ln["at"] + ln["duration"], None, 1))
            for t0, t1, pid in self.flights:
                want.append((t0, t1 + 0.3, pid, 2))
            for who, t0, t1, place in self.looks:
                if who == a.id:
                    want.append((t0, t1, place, 3))
            fps = 24
            val, ready, keys = 0.0, 0.0, [[0, 0.0]]
            for i in range(int(self.duration * fps) + 1):
                t = i / fps
                cur = [w for w in want if w[0] <= t < w[1]]
                if not cur:                             # nothing holds it: after a while, back to the front
                    if any(w[1] <= t < w[1] + IDLE for w in want) or t < IDLE:
                        continue
                    v = 0.0
                else:
                    place = max(cur, key=lambda w: (w[3], w[0]))[2]
                    dx = 0.0 if place is None else self.place(place, t)[0] - a.x
                    v = 0.0 if abs(dx) < 12 else LOOK * _sign(dx)
                if abs(v - val) < 0.5 or t < ready:
                    continue
                d = v - val
                clamp = lambda x: round(max(-LOOK_MAX, min(LOOK_MAX, x)), 2)
                t0 = max(t - 0.07, keys[-1][0] + 0.01)
                keys += [[round(t0, 3), clamp(val - 0.15 * d), E], [round(t + 0.18, 3), clamp(v + 0.2 * d), OUT],
                         [round(t + 0.42, 3), v, E]]
                val, ready = v, t + 0.45
            ch = a.ch("bones.head.rotation")
            self.tr.put(ch, keys, rest=0)
            # talking, the head accents the stressed beats: a small tilt off where it looks, and back
            k = 0
            for ln in (l for l in self.lines if l["actor"] == a.id):
                last = -9.0
                for c in ln["cues"]:
                    tc = round(ln["at"] + c["start"], 3)
                    if c["value"] not in ("C", "D") or tc - last < 0.5 or tc + 0.35 > ln["at"] + ln["duration"] + 0.2:
                        continue
                    if any(tc - 0.12 <= kk[0] <= tc + 0.4 for kk in self.tr.ch[ch]):
                        continue                        # a look is turning the head here: leave it
                    base = self.tr.value(ch, tc, 0.0)
                    tilt = max(-LOOK_MAX, min(LOOK_MAX, base + (1.1 if k % 2 == 0 else -0.9)))
                    self.tr.put(ch, [[tc - 0.05, base], [tc + 0.1, round(tilt, 2), OUT], [tc + 0.32, base, E]], rest=0)
                    last, k = tc, k + 1

    def animal_life(self, a):
        """A quad's tail swishes (harder after an event near it), its ears flick on events."""
        if "tail1" in a.rig.bones:
            t1k, t2k = [], []
            for i in range(0, int(self.duration * 24) + 1, 3):
                t = i / 24
                amp = 1.7 if any(0 < t - et < 1.2 for et, ex in self.events) else 1.0
                t1k.append([round(t, 3), round(6 * amp * math.sin(2 * math.pi * t / 2.6), 2)])
                t2k.append([round(t, 3), round(16 * amp * math.sin(2 * math.pi * (t - 0.65) / 2.6), 2)])
            t1k[0][1] = t2k[0][1] = 0.0
            self.tr.put(a.ch("bones.tail1.rotation"), t1k, rest=0)
            self.tr.put(a.ch("bones.tail2.rotation"), t2k, rest=0)
        for ear, sg in (("ear_L", -1), ("ear_R", 1)):
            if ear not in a.rig.bones:
                continue
            keys = [[0, 0]]
            last = -9.0
            rnd = random.Random(f"{a.id}{ear}")
            times = sorted({round(et + rnd.uniform(0.02, 0.12), 3) for et, _ in self.events}
                           | {round(ln["at"] + 0.3, 3) for ln in self.lines if ln["actor"] != a.id and rnd.random() < 0.5})
            for t in times:
                if t - last < 0.8 or t + 0.4 > self.duration:
                    continue
                keys += [[t - 0.05, 0], [t, -sg * 2, E], [t + 0.08, sg * 10, OUT], [t + 0.2, -sg * 2, E], [t + 0.32, 0, E]]
                last = t
            self.tr.put(a.ch(f"bones.{ear}.rotation"), keys, rest=0)


def build_episode(ep_path, out_path):
    ep = json.loads(Path(ep_path).read_text(encoding="utf-8"))
    return Episode(ep, ep_path, out_path).build()
