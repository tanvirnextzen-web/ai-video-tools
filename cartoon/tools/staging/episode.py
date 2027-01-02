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
  walk     who, to (a mark, a cast id: up beside them, or [x, y]): the front drawing squashes and hands over
           to the side rig, which turns the way it goes and walks there at its stride (its size follows the
           depth), then hands back to the front drawing on the new place. Later beats act from there.
  run      the same, at a run
  fall     who, side ("back" / "front"), from (a cast id: falls away from them), hold (s down): the side rig
           falls, lies, gets up, and hands back to the front drawing
  sit      who, to (a cast id or a mark to face; default the nearest one): the side rig sits down (a person: on
           the ground, legs out in front; an animal: back on its haunches) and stays down,
           talking as the side drawing, until its `stand`. Not for a long cloth (lungi, saree) yet
  stand    who: up again, and back to the front drawing
  explain  who, to (place), duration: the open palm out towards them at chest height, held through the line,
           the forearm beating on the stressed syllables (the talking gesture of TV cut-out cartoons)
  think    who, duration: a fist under the chin, brows up, the head tilted
  chest    who, duration: an open hand on the chest ("আমি", "আমার")
  hip      who, hand, duration: a hand on the hip (cross, sure of it)
  finger   who, to (place), hand, duration: a raised finger ("শোনো", "আসলে": a point made)
  plead    who, duration: both hands folded (namaste: "দয়া করে", "মাফ করো"), worried brows
  turn     who, to (place), line / at, duration: the front drawing hands over to the 3/4 rig turned towards
           `to` (the shot / reverse of a talk), which says its lines, blinks and shows its faces, and back
  (explain, chest, hip, finger and plead use the character's drawn talking arms, 23-hands-talk, where its
  rig has them: whole drawn arms swapped in for the bones' arm, beating on the stressed syllables)
  shrug    who, duration: both open hands out low, shoulders up, brows up, head tilted
  fist     who, to (place), duration: a fist raised towards them, shaken; angry brows
  no       who, duration: the head shakes (three quick tilts)
  cheer    who, with ("rasel,mitu"), duration: both fists up over the head, pumped twice, a happy face; those
           `with` it cheer on the same frames (the synchronized cheer of the reference)
  insert   who, part (hands / face): the camera cuts in on the speaker's hands (a namaste) or face (the eyes)
           half a second into the line, and back. A plead gets a hands insert and a sly face a face insert
           by themselves (at most one insert in 8 s)
  peek     who, to (place), hold (s): bends down by it to look under / behind it (the side drawing), and back up
  fx       who, type (stars, flowers, surprise, exclaim, question, sweat, sparkle, hearts, anger, gloom, zzz,
           lightbulb, notes, dust, impact, speedLines, focusLines), duration, scale: a cartoon effect on them (on the
           side drawing while it is down or walking: flowers circling a fallen head)
A fall also has the others react (hands up, brows up, a "!" stroke), a dust puff and a jolt of the camera.
The episode ends on an iris closing on the last one to speak, a cartoon's sign-off ("ending": "cut" for none).
Automatic acting (`"acting": false` in the episode turns it off): a person's line with no gesture of its own
gets one picked from its text (seeded by the line, so a build is the same each time): "আমি / আমার" first ->
chest, a question -> explain or shrug, "হুম / ভাবি / মনে হয়" -> think, a long line -> explain; about a third of the lines stay
still, and the same gesture never twice running (a second explain is held higher); "দয়া / মাফ / প্লিজ" -> plead,
"শোনো / আসলে / দেখো" -> finger, an angry line -> fist or hip. A longer line said to someone with a 3/4 rig turns
them to each other (turn) about half the time. The one spoken to reacts at the line's end (brows up on "!" or
"?", worried on a sad line, angry back at a fist), and the others in the scene after them, a beat apart
each (never all at once, never frozen). Explicit beats on a line always win.
Automatic: listeners look at the speaker, everyone follows a flying prop, a pointer looks where it
points; quads swish their tails and flick their ears on events; lips follow the voices.
"""
import json
import math
import random
import sys
from pathlib import Path

from .build import build as _build, load_cast, shadow_art
from .sets import CARTOON, LIB

sys.path.insert(0, str(CARTOON / "tools/layers"))
from bn_visemes import cues as bn_cues  # noqa: E402
from mocap_clips import teeter  # noqa: E402
from rigkit import add_elbow_tracks, add_joint_tracks  # noqa: E402

E, OUT, IN = "sineInOut", [0.33, 1, 0.68, 1], [0.5, 0, 0.75, 0]
EPISODE_KEYS = {"staging", "mood", "weather", "voices", "duration", "shots", "props", "lines", "beats", "about", "acting",
                "ending"}
LINE_KEYS = {"id", "actor", "text", "at", "after", "gap", "duration", "to", "offscreen", "about"}
PROP_KEYS = {"id", "kind", "mark", "dx", "dy", "x", "y", "rotation", "scale", "z", "shadow", "about"}
BEAT_KEYS = {"do", "who", "prop", "at", "line", "end", "offset", "to", "over", "hand", "duration", "hold", "tug",
             "spin", "land", "heap", "face", "silent", "side", "from", "about", "type", "scale", "part", "with",
             "move", "amount", "trip"}
SWAP = 0.09          # s: the hand-over between the front and the side drawing
FALL = {"hit": 0.45, "down": 1.2, "up": 1.2}   # s: the fall to the ground, lying (default), getting up
STEP_BACK = 0.157      # of its height: how far a fall on the back (distance 0) slides the feet forward
STEP_END = 0.03        # s: standing still before it goes over (the engine carries its speed into the fall)
PEEK = {"down": 0.35, "hold": 1.4, "up": 0.35}  # s: bending down to look under / behind something, held, back up
FX = ("surprise", "exclaim", "question", "sweat", "sparkle", "dust", "hearts", "zzz", "anger", "impact", "gloom",
      "notes", "stars", "flowers", "lightbulb", "speedLines", "focusLines")   # the fx a story's [fx] beat may call
SIT = 0.5            # s: down into the sit (and up out of it)
REST = {"rotation": 0.0, "squash": 0.0, "scaleX": 1.0}
FACES = {"smile": {"mouth": ["smile", "smile3"]}, "happy": {"mouth": ["smile", "smile3"], "brows": ["raised"]},
         "surprised": {"brows": ["raised"], "mouth": ["o", "wide", "meow"]}, "angry": {"brows": ["angry"], "mouth": ["closed"]},
         "sad": {"brows": ["sad"], "mouth": ["closed"]},
         "alarmed": {"brows": ["sad"], "mouth": ["o", "slight"]},      # (the drawn closed mouths smile)
         "think": {"brows": ["raised"], "eyes": ["half"]}, "surprised_brows": {"brows": ["raised"]},
         "angry_brows": {"brows": ["angry"]}, "worried": {"brows": ["sad"], "eyes": ["worried"]},
         "sly": {"brows": ["raised"], "eyes": ["half"], "mouth": ["smile", "smile3"]}}
REACH = {"shock": 2.4, "point": 1.9, "catch": 1.6, "explain": 1.7, "shrug": 1.8, "fist": 1.6, "think": 1.2, "chest": 1.1,
         "hip": 1.3, "finger": 1.5, "plead": 1.1, "cheer": 2.3}      # how much wider than at rest a gesture makes the figure
IDLE = 1.2           # s: nothing to look at for this long, the head comes back to the front
LOOK, LOOK_MAX = 2.6, 3.5
GESTURES = ("explain", "think", "chest", "shrug", "fist", "no", "hip", "finger", "plead", "cheer", "insert")
ARMS = {"point", "shock", "catch", "explain", "think", "chest", "shrug", "fist", "hip", "finger", "plead", "cheer"}   # beats that take an arm
# the rig's own arm pieces a drawn talking arm stands in for (per side), and the one both sides share
TALK_HIDE = ("armU", "armL", "gusset", "hand", "elbow", "shoulder", "cover")
TALK_SHARED = ("armpit",)
PLEAD = ("দয়া", "মাফ", "প্লিজ", "অনুরোধ", "দোহাই", "বাঁচাও")
FINGER = ("শোন", "শুন", "দেখ", "আসলে", "মনে রাখ")
WAITS = ("fall", "peek", "sit")                         # side-rig beats that wait for their walker to arrive
AWAY = {"walk", "run", "fall", "sit", "stand", "peek"}     # degrees: a head turn towards someone (front-view heads: a tilt, never past 3.5)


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
        self.parts = {p["id"] for p in d["parts"]}
        self.anchors = d.get("anchors", {})
        self.human = "armU_R" in self.bones
        vm = ((d.get("controls") or {}).get("mouth") or {}).get("map") or {}
        self.viseme = {}                         # mouth variant -> a viseme letter that shows it
        for letter, v in vm.items():
            self.viseme.setdefault(v, letter)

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
        self.home = placed
        self.moves = []                  # its walks (build.resolve_moves), in time
        self.away = []                   # (t0, t1): its front drawing is hidden (walking, down)
        self.turned = []                 # (t0, t1): its 3/4 drawing shows (a turn)

    def placed_at(self, t):
        """Where it stands at t (a walk under way: on the line between, at the walk's pace)."""
        p = self.home
        for m in self.moves:
            if t >= m["w1"]:
                p = m["to"]
            elif t > m["w0"]:
                f = (t - m["w0"]) / (m["w1"] - m["w0"])
                a, b = m["from"], m["to"]
                return dict(a, x=a["x"] + f * (b["x"] - a["x"]), y=a["y"] + f * (b["y"] - a["y"]),
                            height=a["height"] + f * (b["height"] - a["height"]), scale=a["scale"] + f * (b["scale"] - a["scale"]))
            else:
                break
        return p

    def goto(self, t):
        """Its place at t becomes the one its beats act from."""
        self.p = self.placed_at(t)
        self.x, self.y, self.s = self.p["x"], self.p["y"], self.p["scale"]

    def x_at(self, t):
        return self.placed_at(t)["x"]

    def busy(self, t0, t1):
        return next(((a, b) for a, b in self.away if a < t1 and b > t0), None)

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
        self.tilts = []                          # (actor, t0, t1, deg): a held head tilt over the looks
        self.noes = []                           # (actor, t0, t1): a head shake: the looks leave it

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
        late = b.get("_late", 0.0)              # (a fall put off until its walker has arrived)
        if "at" in b and not isinstance(b["at"], (str, list)):
            return self.t(b["at"]) + late
        if "line" in b:
            return self.t({"line": b["line"], "end": b.get("end", False), "offset": b.get("offset", 0)}) + late
        raise ValueError(f"beat {b}: give it a time (at: s) or a line")

    def place(self, spec, t=0.0):
        if isinstance(spec, (list, tuple)):
            return tuple(spec)
        if spec in self.actors:
            a = self.actors[spec]
            keep = (a.p, a.x, a.y, a.s)
            a.goto(t)
            h = a.head()
            a.p, a.x, a.y, a.s = keep
            return h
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
        if self.ep.get("acting", True):
            self.ep = dict(self.ep, beats=self.ep.get("beats", []) + self.auto_acting())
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
        big = {b.get("line") for b in self.ep.get("beats", []) if not b.get("_auto") and
               (b.get("do") == "shock" or (b.get("do") == "emote" and b.get("face") in ("surprised", "sad", "angry", "happy")))}
        cams = {}                                # line -> the camera move a beat chose (a shock line: a dolly zoom)
        for b in self.ep.get("beats", []):
            if b.get("do") == "cam":
                cams[b.get("line")] = {"move": b["move"], **({"amount": b["amount"]} if "amount" in b else {})}
        for b in self.ep.get("beats", []):
            if b.get("_auto"):
                continue
            if b.get("do") == "shock" or (b.get("do") == "emote" and b.get("face") == "surprised"):
                cams.setdefault(b.get("line"), {"move": "shock", "auto": True})
        inserts = {}                             # line -> what its insert shows: a beat's own, or a plead's hands
        for b in self.ep.get("beats", []):
            ln = b.get("line")
            if b.get("do") == "insert":
                inserts[ln] = b.get("part", "face")
            elif b.get("do") == "plead":               # (people only: a plead needs hands)
                inserts.setdefault(ln, "hands")
            elif b.get("do") == "emote" and b.get("face") == "sly":
                inserts.setdefault(ln, "face")
        slots = [{"actor": l["actor"], "at": l["at"], "duration": l["duration"], "to": l.get("to"),
                  "offscreen": l.get("offscreen", False), "big": l["id"] in big,
                  **({"insert": inserts[l["id"]]} if l["id"] in inserts else {}),
                  **({"cam": cams[l["id"]]} if l["id"] in cams else {})} for l in lines]
        for _ in range(3):                       # a fall / peek / sit while its walker is still on the way waits for it
            base, info, walks = self._staged(dur, slots)
            late = False
            for b in self.ep.get("beats", []):
                if b.get("do") not in WAITS:
                    continue
                t = self.beat_time(b)
                starts = {m["walk"]: m["t0"] for m in info["moves"] if m["who"] == b["who"] and m["first"]}
                ends = [m["t1"] for m in info["moves"] if m["who"] == b["who"] and m["last"] and starts.get(m["walk"], 1e9) < t + 1e-6]
                if ends and max(ends) + 0.1 > t:
                    b["_late"] = round(b.get("_late", 0.0) + max(ends) + 0.1 - t, 4)
                    late = True
            if not late:
                break
        for f in self.ep.get("beats", []):          # what is keyed to a put-off fall (flowers over the head) waits with it
            if f.get("do") in WAITS and f.get("_late"):
                for b in self.ep.get("beats", []):
                    if b is not f and b.get("who") == f["who"] and b.get("line") == f.get("line") and b.get("do") not in WAITS:
                        b["_late"] = f["_late"]
        self.base, self.info, self.set = base, info, info["set"]
        return self._rest_of_build(base, info, lines, dur)

    def _staged(self, dur, slots):
        """The staging built for the beats as they are timed now: (scene base, info, walks)."""
        reach = []                               # arms out: the shots over it frame the gesture whole
        walks, falls, fall_spans, qs = [], set(), [], set()
        for b in self.ep.get("beats", []):
            if b.get("do") == "turn":
                qs.add(b["who"])
            if b.get("do") == "cheer":           # all who cheer, arms swung out and up, until they are home
                t0 = self.beat_time(b)
                span = self._span(b, t0, 1.1) if hasattr(self, "by_line") else b.get("duration", 1.1)
                for n in [b["who"]] + [m for m in (b.get("with") or "").split(",") if m]:
                    reach.append((n, t0 - 0.2, t0 + span + 0.7, REACH["cheer"]))
            elif b.get("do") in REACH:
                t0 = self.beat_time(b)
                reach.append((b["who"], t0 - 0.2, t0 + b.get("duration", 1.2) + 0.3, REACH[b["do"]]))
            if b.get("do") in ("walk", "run"):
                if "to" not in b:
                    raise ValueError(f"{b['do']}: give it a place to go (to)")
                walks.append({"who": b["who"], "at": self.beat_time(b), "to": b["to"], "clip": b["do"]})
            if b.get("do") in ("sit", "peek"):
                falls.add(b["who"])               # (its side rig in the scene)
                if b["do"] == "peek":             # bent over, the side drawing is long: the shot holds it whole
                    t0 = self.beat_time(b)
                    reach.append((b["who"], t0 - 0.1, t0 + self.peek_length(b) + 0.2, 2.4))
            if b.get("do") == "fall":
                t0 = self.beat_time(b)
                falls.add(b["who"])               # lying, the body is about as long as it stood tall
                fall_spans.append((b["who"], t0, t0 + self.fall_length(b)))
                t0 += b.get("trip", 0.0)
                reach.append((b["who"], t0 - b.get("trip", 0.0), t0 + FALL["hit"] + b.get("hold", FALL["down"]) + FALL["up"] + 0.4, 2.6))
                for c in self.staging["cast"]:    # all who see it throw their arms out (do_fall)
                    if c["id"] != b["who"] and load_cast()[c["id"]].get("kind", "human") == "human":
                        reach.append((c["id"], t0, t0 + SWAP + 0.03 + 0.21 + 0.95 + 0.6, REACH["shock"]))
        base, info = _build(self.staging, self.out, duration=dur, lines=slots, reach=reach, walks=walks, sides=falls, falls=fall_spans,
                            qs=qs)
        return base, info, walks

    def _rest_of_build(self, base, info, lines, dur):
        """The beats, lines and life on the staged scene; writes it. Returns (scene, info)."""
        cast = {a["id"]: a for a in base["actors"] if a["id"] in info["placed"]}
        self.actors = {n: Actor(n, Rig((self.out.resolve().parent / base["characters"][n])), info["placed"][n])
                       for n in cast}
        self.sides = {a["id"][: -len("_side")]: Rig(self.out.resolve().parent / base["characters"][a["id"]])
                      for a in base["actors"] if a["id"].endswith("_side")}
        for m in info["moves"]:
            self.actors[m["who"]].moves.append(m)
            if m["first"]:
                last = next(l for l in info["moves"] if l["who"] == m["who"] and l["walk"] == m["walk"] and l["last"])
                self.actors[m["who"]].away.append((m["t0"] + SWAP, last["t1"]))
        self.qs = {a["id"][: -len("_q")]: Rig(self.out.resolve().parent / base["characters"][a["id"]])
                   for a in base["actors"] if a["id"].endswith("_q")}
        self.side_x = {n: next((m["from"]["x"] for m in info["moves"] if m["who"] == n), self.actors[n].x)
                       for n in self.sides}      # where each side rig stands (the walks move it)
        self.layers = base["layers"]
        self.make_props()
        beats = sorted(self.ep.get("beats", []), key=self.beat_time)
        self.sits = {}                           # who -> [(sit beat, its t, the stand's t or None)]
        for b in beats:                          # the time each is away from its front drawing is known first
            if b.get("do") == "fall":
                t = self.beat_time(b)
                self.actors[b["who"]].away.append((t + SWAP, t + self.fall_length(b)))
            if b.get("do") == "peek":
                t = self.beat_time(b)
                self.actors[b["who"]].away.append((t + SWAP, t + self.peek_length(b)))
            if b.get("do") == "sit":
                self.sits.setdefault(b["who"], []).append([b, self.beat_time(b), None])
            if b.get("do") == "stand":
                open_ = [x for x in self.sits.get(b["who"], []) if x[2] is None]
                if not open_:
                    raise ValueError(f"stand at {self.beat_time(b):.2f} s: {b['who']} is not sitting")
                open_[-1][2] = self.beat_time(b)
        for b in beats:                          # the 3/4 drawing's windows (its lines and faces go to it)
            if b.get("do") == "turn" and b["who"] in self.qs:
                t = self.beat_time(b)
                self.actors[b["who"]].turned.append((t + SWAP, t + self._span(b, t, 2.0) + SWAP))
        for n, sits in self.sits.items():
            for _, t, up in sits:
                self.actors[n].away.append((t + SWAP, (up + SIT + 0.05 + SWAP) if up is not None else self.duration + 1))
        for b in beats:
            if b.get("_auto") and b["who"] not in self.actors:
                continue
            if b.get("_auto") and not self.actors[b["who"]].rig.human and b["do"] != "emote":
                continue
            extra = {k for k in set(b) - BEAT_KEYS if not k.startswith("_")}
            if extra:
                raise ValueError(f"beat {b.get('do')} at {b.get('at', b.get('line'))}: unknown field(s) {sorted(extra)}")
            fn = getattr(self, "do_" + b["do"], None)
            if fn is None:
                raise ValueError(f"unknown beat {b['do']!r}: point, shock, catch, fly, tap, emote, look, walk, run, fall, sit, stand, peek, fx, "
                                 f"{', '.join(GESTURES)}")
            t = self.beat_time(b)
            for a in self.actors.values():
                a.goto(t)
            who = b.get("who")
            if who in self.actors and b["do"] not in ("walk", "run", "fall", "look", "sit", "stand", "peek", "fx", "insert"):
                busy = self.actors[who].busy(t - 0.15, t + b.get("duration", 1.0))
                if busy and b.get("_auto"):
                    continue                     # an automatic gesture gives way
                if busy:
                    raise ValueError(f"{b['do']} at {t:.2f} s: {who} is walking or down then ({busy[0]:.2f}-{busy[1]:.2f} s): "
                                     f"put the beat after it")
                if b["do"] in ARMS and self.turned_at(self.actors[who], t + 0.1):
                    self.q_gesture(b, t)         # turned to talk: the 3/4 drawing's near arm
                    continue
            fn(b, t)
        for a in self.actors.values():
            a.goto(0.0)
        for ln in lines:
            for at, d, who, cues in self.say_parts(ln):
                self.script.append({"at": at, "actor": who, "action": "say", "text": ln["text"],
                                    "duration": d, "bubble": False, "cues": cues})
        self.auto_looks()
        self.heads_over_looks()
        self.ending()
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
        self.out.with_suffix("").with_suffix(".shots.json").write_text(json.dumps(
            {"about": "the camera's shots as planned (staging QA reads the inserts from it)",
             "shots": [dict({k: s_[k] for k in ("at", "to", "type", "on", "part", "move", "why") if k in s_},
                            **({"whip": True} if s_.get("whip") else {})) for s_ in info.get("shots", [])]},
            ensure_ascii=False), encoding="utf-8")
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
        vid = self.view_id(a.id, t0 + 0.01)
        rig = self.qs[a.id] if vid.endswith("_q") else a.rig   # (turned: the 3/4 drawing's face)
        if vid.endswith("_side"):
            return
        for part, wanted in FACES[face].items():
            v = rig.pick(part, wanted)
            if not v:
                continue
            if part == "mouth" and any(l["actor"] == a.id and l["at"] < t1 and l["at"] + l["duration"] > t0 for l in self.lines):
                continue                              # the voice owns the mouth
            if part == "mouth" and v in rig.viseme and self.in_shot(a.id, t0, t1):
                # the mouth is the lip-sync control's (it holds its last cue, the rest, after a line): a mouth
                # shape off a line goes in as a silent cue held over the face, else it never shows
                d = round(t1 - t0, 3)
                self.script.append({"at": round(t0, 4), "actor": vid, "action": "say", "text": "…", "duration": d,
                                    "bubble": False, "cues": [{"start": 0.0, "end": d, "value": rig.viseme[v]}]})
                continue
            rest = "rest" if rig.has(part, "rest") else ("open" if part == "eyes" else rig.switch[part][0])
            self.tr.put(f"actors.{vid}.parts.{part}.variant", [[t0, v], [t1, rest]], rest=rest)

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

    def view_id(self, n, t):
        """The drawing of n that shows at t: n, n_side (walking, down) or n_q (turned to talk)."""
        a = self.actors.get(n)
        if a is None:
            return n
        if any(w0 <= t < w1 for w0, w1 in a.away):
            return f"{n}_side"
        if any(w0 <= t < w1 for w0, w1 in a.turned):
            return f"{n}_q"
        return n

    def turned_at(self, a, t):
        return any(w0 <= t < w1 for w0, w1 in a.turned)

    def say_parts(self, ln):
        """A line said by the drawing that shows: the front one, the side one while it walks or is down, the
        3/4 one while turned (a line across a hand-over is two says, the mouth cues split at it)."""
        t0, t1 = ln["at"], ln["at"] + ln["duration"]
        a = self.actors.get(ln["actor"])
        if a is None:
            return [(t0, ln["duration"], ln["actor"], ln["cues"])]
        cuts = sorted({x for w in a.away + a.turned for x in w if t0 < x < t1})
        out = []
        for u0, u1 in zip([t0] + cuts, cuts + [t1]):
            who = self.view_id(ln["actor"], (u0 + u1) / 2)
            if not cuts:
                return [(t0, ln["duration"], who, ln["cues"])]
            cues = [dict(c, start=round(max(c["start"], u0 - t0) - (u0 - t0), 4), end=round(min(c["end"], u1 - t0) - (u0 - t0), 4))
                    for c in ln["cues"] if c["end"] > u0 - t0 and c["start"] < u1 - t0]
            if u1 - u0 > 0.02 and cues:
                out.append((round(u0, 4), round(u1 - u0, 4), who, cues))
        return out

    # ------------------------------------------------------------------ the side rig: walk, run, fall
    def width_channel(self, rig):
        """The body bone's channel that is the figure's width on screen (scaleY of an upright bone)."""
        bb = rig.bones["body"]
        if "from" in bb and "to" in bb:
            dx, dy = bb["to"][0] - bb["from"][0], bb["to"][1] - bb["from"][1]
            return "scaleX" if abs(dx) > abs(dy) else "scaleY"
        return "scaleY"

    def hand_over(self, out_ch, out_rig, in_ch, in_rig, t):
        """`out` squashes narrow (2 frames) and goes; `in` comes on the next frame, narrow, and springs out."""
        o = f"{out_ch}.bones.body.{self.width_channel(out_rig)}"
        i = f"{in_ch}.bones.body.{self.width_channel(in_rig)}"
        self.tr.put(o, [[t - 0.01, 1], [t + SWAP - 0.01, 0.82, E], [t + SWAP + 0.01, 1]], rest=1)
        self.tr.put(i, [[t + SWAP - 0.01, 1], [t + SWAP, 0.82], [t + SWAP + 0.12, 1, "backOut"]], rest=1)
        self.tr.put(f"{out_ch}.opacity", [[t + SWAP - 0.01, 1, "hold"], [t + SWAP, 0]], rest=1)
        self.tr.put(f"{in_ch}.opacity", [[t + SWAP - 0.01, 0, "hold"], [t + SWAP, 1]], rest=0)

    def face_side(self, n, t, x_to):
        """The side rig turned towards x_to (it is drawn facing right)."""
        if abs(x_to - self.side_x[n]) > 1:
            self.script.append({"at": round(t, 4), "actor": f"{n}_side", "action": "face",
                                "direction": "left" if x_to < self.side_x[n] else "right"})

    def do_walk(self, b, t):
        n = b["who"]
        a, srig = self.actors[n], self.sides[n]
        first = next(m for m in a.moves if m["first"] and abs(m["t0"] - round(t, 4)) < 1e-3)
        legs = [m for m in a.moves if m["walk"] == first["walk"]]
        F, S = f"actors.{n}", f"actors.{n}_side"
        for m in legs:
            fr, to = m["from"], m["to"]
            # the side rig's size where it is (only its walks move it); a cut-short walk jumps at the cut, in the
            # frame it is out of sight (the leg before ends just before it)
            j = 0.0 if m["first"] else -0.004
            e = 0.0 if m["last"] else -0.005
            self.tr.put(f"{S}.z", [[m["t0"] + j, fr["z"]]], rest=fr["z"])
            self.tr.put(f"{S}.scale", [[m["w0"] + j, m["side0"]], [m["w1"] + e, m["side1"]]], rest=m["side0"])
            if m["first"]:
                self.face_side(n, m["t0"], to["x"])
                self.hand_over(F, a.rig, S, srig, m["t0"])
            else:                                # the cut: it jumps on to the last of the way, out of sight for
                # the cut's first frame (the feet do not skate the jump); a hair after the leg before ends, or
                # that leg's last key (at the same time) is where the next walkTo would set off from
                for k in ("x", "y"):
                    self.script.append({"at": round(m["t0"] + 0.002, 4), "actor": f"{n}_side", "action": "set", "channel": k,
                                        "value": round(fr[k], 2), "duration": 0})
                self.tr.put(f"{S}.opacity", [[m["t0"] - 0.01, 1, "hold"], [m["t0"] - 0.004, 0, "hold"], [m["t0"] + 0.03, 1]], rest=1)
            self.shadow_leg(n, m)
            j0 = 0.0 if m["first"] else 0.002
            walk = {"at": round(m["w0"] + j0, 4), "actor": f"{n}_side", "action": "walkTo", "x": round(to["x"], 2),
                    "y": round(to["y"], 2), "clip": m["clip"], "duration": round(m["dur"] - j0, 4)}
            if m["ease"]:
                walk["ease"] = m["ease"]
            if not m["first"]:
                walk["rampIn"] = 0               # picked up after the cut, at speed
            if not m["last"]:
                walk["rampOut"] = 0              # cut away from while still going
            self.script.append(walk)
            if m["last"]:
                # there: the front drawing moves to the new place while hidden, and takes over again
                start = legs[0]["from"]
                tb = m["t1"] - SWAP
                for k in ("x", "y", "scale", "z"):
                    self.tr.put(f"{F}.{k}", [[tb, round(start[k], 4), "hold"], [tb + 0.005, round(to[k], 4)]],
                                rest=round(start[k], 4))
                self.hand_over(S, srig, F, a.rig, tb)
                self.side_x[n] = to["x"]
                self.events.append((m["w1"], to["x"]))
                if m["clip"] == "run":
                    self.weight(a, m["t1"] + 0.02, 0.03, -0.03)      # it stops short

    do_run = do_walk

    def shadow_leg(self, n, m):
        """The contact shadow goes with the feet: walkTo's pace (a ramp up, at speed, a ramp down), its size
        with the depth; at a cut it jumps with the walker."""
        L = f"layers.sh_{n}"
        if not any(l["id"] == f"sh_{n}" for l in self.layers):
            return
        home = self.actors[n].home
        fr, to = m["from"], m["to"]
        dist = math.hypot(to["x"] - fr["x"], to["y"] - fr["y"])
        dur = m["w1"] - m["w0"]
        ramp = min(0.3, dur / 3)
        r0 = ramp if m["first"] else 0.0         # walkTo's ramps: none at a cut
        r1 = ramp if m["last"] else 0.0
        v = dist / (dur - (r0 + r1) / 2)
        k0, k1 = v * r0 / 2 / dist, v * r1 / 2 / dist
        j = 0.0 if m["first"] else -0.004
        e = 0.0 if m["last"] else -0.005
        for ch, a, b in (("x", fr["x"], to["x"]), ("y", fr["y"] + 1, to["y"] + 1),
                         ("scale", fr["height"] / home["height"], to["height"] / home["height"])):
            keys = [[m["w0"] + j, round(a, 3)]]
            if r0:
                keys.append([m["w0"] + r0, round(a + k0 * (b - a), 3), "sineIn"])
            if r1:
                keys.append([m["w1"] - r1, round(b - k1 * (b - a), 3), "linear"])    # (else the engine curves it: a
                # key right after the cut's jump sent the shadow far ahead of the runner)
            keys.append([m["w1"] + e, round(b, 3), "sineOut" if r1 else "linear"])
            rest = {"x": home["x"], "y": home["y"] + 1, "scale": 1.0}[ch]
            self.tr.put(f"{L}.{ch}", keys, rest=round(rest, 3))

    def fall_length(self, b):
        return SWAP + 0.03 + b.get("trip", 0.0) + FALL["hit"] + b.get("hold", FALL["down"]) + FALL["up"] + 0.05 + SWAP

    def do_fall(self, b, t):
        n = b["who"]
        if n not in self.sides:
            raise ValueError(f"fall: {n} has no side rig")
        a, srig = self.actors[n], self.sides[n]
        F, S = f"actors.{n}", f"actors.{n}_side"
        side = b.get("side", "back")
        if side not in ("back", "front"):
            raise ValueError("fall: side is back or front")
        # away from `from`, else from the nearest one
        others = [o for o in self.actors.values() if o.id != n]
        frm = self.actors[b["from"]] if b.get("from") in self.actors else (min(others, key=lambda o: abs(o.x - a.x)) if others else None)
        look = frm.x if frm else a.x + 1
        x = a.x
        sc = round(a.p["height"] / (-srig.anchors["top"]["at"][1]), 4)
        self.tr.put(f"{S}.z", [[t, a.p["z"]]], rest=a.p["z"])
        self.tr.put(f"{S}.scale", [[t, sc]], rest=sc)
        self.side_x[n] = x - 1                    # (so that face_side turns it either way)
        # on its back it goes backwards: it faces the one it falls away from; on its front, away from them
        self.face_side(n, t, look if side == "back" else 2 * x - look)
        self.side_x[n] = x
        self.hand_over(F, a.rig, S, srig, t)
        t_tip = round(t + SWAP + 0.03, 4)
        t_hit = round(t_tip + b.get("trip", 0.0), 4)
        hold = b.get("hold", FALL["down"])
        self.script.append({"at": t_hit, "actor": f"{n}_side", "action": "fall", "side": side, "distance": 0,
                            "duration": FALL["hit"]})
        t_up = round(t_hit + FALL["hit"] + hold, 4)
        self.script.append({"at": t_up, "actor": f"{n}_side", "action": "getUp", "duration": FALL["up"]})
        tb = round(t_up + FALL["up"] + 0.05, 4)
        self.hand_over(S, srig, F, a.rig, tb)
        self.sfx.append(["thud.wav", round(t_hit + FALL["hit"], 4), 0.5, 0.7])
        self.events.append((t_hit + FALL["hit"], x))
        land = round(t_hit + FALL["hit"], 4)
        tips = t_hit > t_tip and side == "back"
        self.flail(n, t_hit, land, t_up, t_tip if tips else None)
        fwd = 1 if (look if side == "back" else 2 * x - look) >= x else -1        # the way it faces
        H = a.p["height"]
        if tips:
            # the engine's fall slides the feet forward by STEP_BACK of its height; the teeter steps back by as
            # much first, so that it gets up where the front drawing (and the camera) has it
            self.script.append({"at": t_tip, "actor": f"{n}_side", "action": "set", "channel": "x", "ease": "linear",
                                "value": round(x - fwd * STEP_BACK * H, 2), "duration": round(t_hit - t_tip - STEP_END, 4)})
        if side == "back":
            self.rise(n, t_up)
        if any(l["id"] == f"sh_{n}" for l in self.layers):       # the shadow lies under the whole body, then the feet
            L, up = f"layers.sh_{n}", t_up + FALL["up"]
            mid = x - (fwd if side == "back" else -fwd) * 0.42 * H
            sh = a.p["height"] / a.home["height"]
            for ch, v0, v1 in (("x", x, mid), ("scale", sh, 1.5 * sh)):
                self.tr.put(f"{L}.{ch}", [[t_hit + 0.1, round(v0, 3), "linear"], [land, round(v1, 3), "linear"], [t_up + 0.3 * FALL["up"], round(v1, 3), "linear"],
                                          [up - 0.3 * FALL["up"], round(v0, 3), E]], rest=round(a.home["x"] if ch == "x" else 1.0, 3))
        # the floor's answer: a dust puff where it lands, the camera jolted
        self.script.append({"at": land, "action": "fx", "type": "dust", "actor": f"{n}_side", "anchor": "origin",
                            "scale": self.fx_scale(n, side=True, k=0.0036)})
        self.script.append({"at": round(land - 0.02, 4), "action": "shake", "duration": 0.32, "amount": 7, "frequency": 16})
        # everyone else sees it: hands up and brows up (a person), a jump (an animal), a "!" stroke
        for o in self.actors.values():
            if o.id == n or o.busy(t_hit - 0.1, land + 1.1):
                continue
            rt = round(t_hit + 0.15 + 0.06 * (abs(o.x - x) > 0.5 * a.p["height"]), 4)
            self.do_shock({"who": o.id, "duration": 0.95}, rt)
            if o.rig.human:                       # and worries until the fallen one is up (no smile over them)
                self.face(o, round(rt + 0.96, 4), round(t_up + 0.8 * FALL["up"], 4), "alarmed")
            self.script.append({"at": rt, "action": "fx", "type": "surprise", "actor": o.id,
                                "scale": self.fx_scale(o.id, k=0.0038)})

    def rise(self, n, t_up):
        """Getting up off its back: it sits up first (folded at the hips, a hand pushing behind), rolls over its bent
        knees and straightens, where the engine alone turns the body up stiff as a board."""
        B, S, U = self.sides[n].bones, f"actors.{n}_side", FALL["up"]
        if "armU_N" not in B or "thigh_N" not in B:
            return
        leg = math.dist(B["thigh_N"]["from"], B["thigh_N"]["to"]) + math.dist(B["shin_N"]["from"], B["shin_N"]["to"])
        k = lambda *v: [[round(t_up + u * U, 4), x] + ([E] if i else []) for i, (u, x) in enumerate(v)]
        self.tr.put(f"{S}.bones.body.rotation", k((0, 0), (0.32, 48), (0.5, 46), (0.72, 22), (0.97, 0)), rest=0)
        self.tr.put(f"{S}.bones.body.y", k((0.25, 0), (0.5, round(0.42 * leg, 1)), (0.66, round(0.42 * leg, 1)), (0.97, 0)), rest=0)
        self.tr.put(f"{S}.bones.head.rotation", k((0, 0), (0.3, 10), (0.6, -14), (0.97, 0)), rest=0)
        self.tr.put(f"{S}.bones.armU_N.rotation", k((0.17, 0), (0.34, 38), (0.5, 30), (0.68, -35), (0.97, 0)), rest=0)
        self.tr.put(f"{S}.bones.armU_F.rotation", k((0.17, 0), (0.45, -50), (0.68, -30), (0.97, 0)), rest=0)

    def flail(self, n, t_hit, land, t_up, t_tip=None):
        """A fall's limbs on the side drawing (the engine lays the body down whole): the arms fly out in front
        and the feet kick up as it goes over, the feet slap down on the bounce, the arms stick up at the sky as
        it lies (a cartoon's knocked-flat pose; an arm folded back would lie over the face); all home before it
        gets up. Keyed in the rig's own angles (an arm: 0 hanging, -90 straight out in front).
        t_tip: a fall with a `trip`: from then to t_hit it teeters on its heels, toes up and arms wheeling to save
        itself (curves from motion data: assets-library/motion), and it goes down folded at the hips, seat first,
        the back and head slapping down after: a person's fall, not a plank's."""
        r = self.sides[n]
        S = f"actors.{n}_side"
        if "armU_N" not in r.bones or "thigh_N" not in r.bones:
            return
        B = r.bones
        leg = math.dist(B["thigh_N"]["from"], B["thigh_N"]["to"]) + math.dist(B["shin_N"]["from"], B["shin_N"]["to"])
        home = round(t_up - 0.12, 4)
        m1, m2 = round(t_hit + 0.12, 4), round(land + 0.1, 4)
        tip = teeter() if t_tip is not None else None
        for side, lag in (("N", 0.0), ("F", 0.05)):
            up = -95 if side == "N" else -72
            u0 = l0 = None
            if tip:
                n_ = len(tip["trunk"]) - 1
                k_ = lambda v: [[round(t_tip + (t_hit - t_tip) * i / n_, 4), round(x, 1)] for i, x in enumerate(v)]
                u0, l0 = k_(tip["arm" + side]), k_(tip["fore" + side])
                u0[0][1] = l0[0][1] = 0
            self.tr.put(f"{S}.bones.armU_{side}.rotation",
                        (u0 or [[t_hit, 0]]) + [[m1 + lag, -70, OUT], [land + lag, up - 12, E], [m2 + lag, up + 10, OUT],
                         [land + 0.35, up - 4, E], [home, up], [t_up + 0.2, 0, E]], rest=0)
            self.tr.put(f"{S}.bones.armL_{side}.rotation",
                        (l0 or [[t_hit, 0]]) + [[m1 + lag + 0.04, -20, OUT], [land + lag, 6, E], [m2 + lag + 0.04, -14, OUT],
                         [land + 0.4, -6, E], [home, -8], [t_up + 0.2, 0, E]], rest=0)
        if tip:
            lean = [[round(t_tip + (t_hit - t_tip) * i / (len(tip["trunk"]) - 1), 4), round(x, 1)] for i, x in enumerate(tip["trunk"])]
            self.tr.put(f"{S}.bones.body.rotation", lean + [[t_hit + 0.16, 20, E], [land - 0.04, 34, E], [land + 0.1, 0, OUT]], rest=0)
            self.tr.put(f"{S}.bones.head.rotation", [[t_tip, 0], [t_hit, 8, E], [t_hit + 0.2, 16, E], [land, 20], [land + 0.14, -4, OUT],
                                                     [land + 0.3, 0, E]], rest=0)
            for side in "NF":                            # back on the heels: the toes come up
                if f"foot_{side}" in B:
                    self.tr.put(f"{S}.bones.foot_{side}.rotation", [[t_tip, 0], [t_hit, -22, E], [t_hit + 0.15, -40, E], [land + 0.1, -40],
                                                                   [land + 0.3, 0, E]], rest=0)
            # a step back, one foot after the other (each stays put while the other goes)
            d, mid = STEP_BACK * -r.anchors["top"]["at"][1], round((t_tip + t_hit - STEP_END) / 2, 4)
            q, end = (mid - t_tip) / 2, round(t_hit - STEP_END, 4)
            self.tr.put(f"{S}.ik.legN.x", [[t_tip, 0], [mid, round(-d / 2, 1), "linear"], [end, 0, "linear"]], rest=0)
            self.tr.put(f"{S}.ik.legF.x", [[t_tip, 0], [mid, round(d / 2, 1), "linear"], [end, 0, "linear"]], rest=0)
            self.tr.put(f"{S}.ik.legN.y", [[t_tip, 0], [t_tip + q, round(-0.16 * leg, 1), OUT], [mid, 0, IN]], rest=0)
            self.tr.put(f"{S}.ik.legF.y", [[mid, 0], [mid + q, round(-0.16 * leg, 1), OUT], [end, 0, IN]], rest=0)
        for side, k in (("N", 1.0), ("F", 0.75)):        # the feet up off the floor as it goes, down on the bounce
            self.tr.put(f"{S}.ik.leg{side}.x", [[t_hit, 0], [land, round(0.35 * k * leg, 2), E], [m2 + 0.06, round(0.18 * leg, 2), OUT],
                                                 [home, round(0.12 * leg, 2)], [t_up + 0.15, 0, E]], rest=0)
            self.tr.put(f"{S}.ik.leg{side}.y", [[t_hit, 0], [land - 0.05, round(-0.55 * k * leg, 2), OUT], [m2 + 0.04, round(-0.08 * leg, 2), IN],
                                                 [land + 0.3, round(-0.14 * leg, 2), E], [home, 0], [t_up + 0.15, 0]], rest=0)
        if r.has("eyes", "closed"):                     # knocked silly: eyes shut, then half open
            self.tr.put(f"{S}.parts.eyes.variant", [[land, "closed"], [land + 0.7, "half" if r.has("eyes", "half") else "open"],
                                                     [t_up, "open"]], rest="open")

    def in_shot(self, n, t0, t1):
        """Whether n is one of the subjects of every shot over t0-t1 (a face off the frame is not drawn in)."""
        shots = self.info.get("shots") or []
        for i, sh in enumerate(shots):
            nxt = shots[i + 1]["at"] if i + 1 < len(shots) else 1e9
            if sh["at"] < t1 and nxt > t0 and n not in (sh.get("on") or []):
                return False
        return bool(shots)

    def fx_scale(self, n, side=False, k=0.0045):
        """An fx's scale on actor n: fx are drawn in rig px and scale with the actor, ours are big rigs shown
        small, so the scale is set from the figure's height on screen (k: its share of the height)."""
        a = self.actors[n]
        s = a.s
        if side and n in self.sides:
            s = a.p["height"] / (-self.sides[n].anchors["top"]["at"][1])
        return round(k * a.p["height"] / max(s, 1e-3), 2)

    def do_fx(self, b, t):
        n = b["who"]
        kind = b.get("type")
        if kind not in FX:
            raise ValueError(f"fx: type {kind!r}: use one of {', '.join(FX)}")
        a = self.actors.get(n)
        if a is None:
            raise ValueError(f"fx: {n} is not in the cast")
        dur = b.get("duration")
        actor = f"{n}_side" if (a.busy(t, t + (dur or 1.0)) and n in self.sides) else n
        act = {"at": round(t, 4), "action": "fx", "type": kind}
        if kind not in ("speedLines", "focusLines"):
            act["actor"] = actor
            act["scale"] = b.get("scale", self.fx_scale(n, side=actor != n))
        if dur:
            act["duration"] = dur
        self.script.append(act)

    def peek_length(self, b):
        return SWAP + 0.03 + PEEK["down"] + b.get("hold", PEEK["hold"]) + PEEK["up"] + 0.05 + SWAP

    def do_peek(self, b, t):
        """Bends down by `to` to look under / behind it, on the side drawing: a person bends at the waist, an
        animal drops its chest and head low (the tail goes up), held, then back up to the front drawing."""
        n = b["who"]
        if n not in self.sides:
            raise ValueError(f"peek: {n} has no side rig")
        a, srig = self.actors[n], self.sides[n]
        F, S = f"actors.{n}", f"actors.{n}_side"
        tx = self.place(b["to"], t)[0] if b.get("to") else a.x + 1
        sc = round(a.p["height"] / (-srig.anchors["top"]["at"][1]), 4)
        self.tr.put(f"{S}.z", [[t, a.p["z"]]], rest=a.p["z"])
        self.tr.put(f"{S}.scale", [[t, sc]], rest=sc)
        self.side_x[n] = a.x - 1 if tx > a.x else a.x + 1
        self.face_side(n, t, tx)
        self.side_x[n] = a.x
        self.hand_over(F, a.rig, S, srig, t)
        B = srig.bones
        if "thigh_N" in B:                               # a person: bent at the waist, the head down further
            pose = {"bones.body.rotation": 38, "bones.head.rotation": 14, "bones.armU_N.rotation": -30,
                    "bones.armU_F.rotation": -22, "bones.body.y": 6}
        else:                                            # an animal: chest and head down, rear and tail up
            L = math.dist(B["body"]["from"], B["body"]["to"])
            pose = {"bones.body.rotation": 16, "bones.head.rotation": 22, "bones.body.y": round(0.06 * L, 2)}
            if "tail" in B:
                pose["bones.tail.rotation"] = -18
        t0 = t + SWAP + 0.03
        hold = b.get("hold", PEEK["hold"])
        t1 = t0 + PEEK["down"] + hold
        for ch, v in pose.items():
            self.tr.put(f"{S}.{ch}", [[t0, 0], [t0 + PEEK["down"], round(v * 1.08, 2), OUT], [t0 + PEEK["down"] + 0.15, round(v, 2), E],
                                      [t1, round(v, 2)], [t1 + PEEK["up"] * 0.75, round(-0.06 * v, 2), OUT], [t1 + PEEK["up"], 0, E]], rest=0)
        self.hand_over(S, srig, F, a.rig, t1 + PEEK["up"] + 0.05)
        self.events.append((t0 + PEEK["down"], a.x))

    def ending(self):
        """A cartoon's sign-off: the iris closes on the last one to speak over the episode's last 0.85 s. It
        would shut a frame after the end, so the last frame holds a small circle on the face, never black
        (video QA fails black frames)."""
        if self.ep.get("ending", "iris") != "iris" or not self.lines:
            return
        last = max(self.lines, key=lambda l: l["at"])["actor"]
        if last not in self.actors:
            return
        t = round(max(self.duration - 0.85 + 0.06, 0), 4)
        a = self.actors[last]
        target = f"{last}_side" if (a.busy(t, self.duration) and last in self.sides) else last
        self.script.append({"at": t, "action": "transition", "type": "iris", "mode": "out", "duration": 0.85,
                            "target": target})

    def sit_pose(self, n):
        """The side rig's squat: {channel: value} (rig px / degrees), from its legs' lengths."""
        r = self.sides[n]
        B = r.bones
        ln = lambda k: math.dist(B[k]["from"], B[k]["to"])
        if "thigh_N" in B:                       # a person: hips down, knees up, a lean, forearms on the knees
            thigh = next((p for p in self.side_parts(n) if p["id"] == "thigh_N"), None)
            if thigh is not None and len(thigh.get("art", "")) < 500:
                raise ValueError(f"sit: {n}'s side rig wears a long cloth over its legs (no sitting yet)")
            # on the ground, legs out in front (পা ছড়িয়ে বসা: it reads from the side, these legs are short): the hips
            # down to a thigh's thickness off the floor, the ankles out at that height, the toes up
            hip, ankle = B["thigh_N"]["from"], B["shin_N"]["to"]
            leg = ln("thigh_N") + ln("shin_N")
            seat = 0.33 * leg
            d = (-seat) - hip[1]
            out = {"bones.body.y": round(d, 2), "bones.body.rotation": -4, "bones.head.rotation": 3,
                   "bones.armU_N.rotation": -18, "bones.armL_N.rotation": -28,
                   "bones.armU_F.rotation": -12, "bones.armL_F.rotation": -32}
            for k, reach in (("N", 0.97), ("F", 0.93)):
                out[f"ik.leg{k}.x"] = round(reach * leg, 2)
                out[f"ik.leg{k}.y"] = round((-seat) - ankle[1], 2)
                out[f"bones.foot_{k}.rotation"] = -75
            return out
        hind = [k for k in ("leg_bN", "leg_bF") if k in B]
        if not hind:
            raise ValueError(f"sit: {n}'s side rig has no hind legs")
        L = ln(hind[0]) + ln("low_" + hind[0][4:])
        (bx0, by0), (bx1, by1) = B["body"]["from"], B["body"]["to"]
        body = math.dist((bx0, by0), (bx1, by1))
        if abs(by1 - by0) > abs(bx1 - bx0):      # an upright body (a rabbit): it crouches lower on its haunches
            out = {"bones.body.y": round(0.22 * L, 2)}
            for k in hind:
                out[f"ik.leg{k[4:]}.x"] = round(0.1 * L, 2)
            return out
        # a cat or a dog sits: the rear down on its haunches (pivot at the hips, so the shoulders stay over the
        # front paws), the chest up, the head level, the hind paws drawn in under it
        d = min(0.55 * L, 0.8 * body)
        tilt = -math.degrees(math.asin(d / max(body, 1)))
        out = {"bones.body.y": round(d, 2), "bones.body.rotation": round(tilt, 2),
               "bones.head.rotation": round(-0.75 * tilt, 2)}
        for k in hind:
            out[f"ik.leg{k[4:]}.x"] = round(0.2 * L, 2)
        if "tail" in B:
            out["bones.tail.rotation"] = round(0.5 * tilt, 2)       # the tail down along the ground
        return out

    def side_parts(self, n):
        if not hasattr(self, "_side_parts"):
            self._side_parts = {}
        if n not in self._side_parts:
            path = self.out.resolve().parent / self.base["characters"][f"{n}_side"]
            self._side_parts[n] = json.loads(path.read_text(encoding="utf-8"))["parts"]
        return self._side_parts[n]

    def do_sit(self, b, t):
        n = b["who"]
        if n not in self.sides:
            raise ValueError(f"sit: {n} has no side rig")
        a, srig = self.actors[n], self.sides[n]
        F, S = f"actors.{n}", f"actors.{n}_side"
        pose = self.sit_pose(n)
        others = [o for o in self.actors.values() if o.id != n]
        if b.get("to"):
            look = self.place(b["to"], t)[0]
        else:
            look = min(others, key=lambda o: abs(o.x - a.x)).x if others else a.x + 1
        sc = round(a.p["height"] / (-srig.anchors["top"]["at"][1]), 4)
        self.tr.put(f"{S}.z", [[t, a.p["z"]]], rest=a.p["z"])
        self.tr.put(f"{S}.scale", [[t, sc]], rest=sc)
        self.side_x[n] = a.x - 1
        self.face_side(n, t, look)
        self.side_x[n] = a.x
        self.hand_over(F, a.rig, S, srig, t)
        t0 = t + SWAP + 0.03
        for ch, v in pose.items():               # down: a little dip past it, then the squat settles
            self.tr.put(f"{S}.{ch}", [[t0, 0], [t0 + SIT * 0.8, round(v * 1.08, 2), OUT], [t0 + SIT, round(v, 2), E]], rest=0)
        self.events.append((t0 + SIT, a.x))

    def do_stand(self, b, t):
        n = b["who"]
        a, srig = self.actors[n], self.sides[n]
        F, S = f"actors.{n}", f"actors.{n}_side"
        pose = self.sit_pose(n)
        for ch, v in pose.items():               # up: the body first, a little past standing, then rest
            self.tr.put(f"{S}.{ch}", [[t, round(v, 2)], [t + SIT * 0.75, round(-0.06 * v, 2), OUT], [t + SIT, 0, E]], rest=0)
        self.hand_over(S, srig, F, a.rig, t + SIT + 0.05)

    def do_emote(self, b, t):
        a = self.actors[b["who"]]
        if b["face"] not in FACES:
            raise ValueError(f"emote: face {b['face']!r}: use one of {sorted(FACES)}")
        # a face written on a line holds through it (up to 3.5 s: the reference's faces stay while they talk);
        # the automatic reactions keep their own short beat
        dur = b["duration"] if "duration" in b else 1.0 if b.get("_auto") else min(self._span(b, t, 1.0), 3.5)
        self.face(a, t, t + dur, b["face"])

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


    # ------------------------------------------------------------------ acting: gestures and reactions
    def _body_pt(self, a, part):
        """A world point on the body: the chin or the chest (from the head and body bones)."""
        hb, bb = a.rig.bones["head"], a.rig.bones["body"]
        if part == "chin":
            n, top = hb["from"], hb["to"]
            return a.world((n[0] + 0.14 * (top[0] - n[0]), n[1] + 0.14 * (top[1] - n[1])))
        n, base = bb["to"], bb["from"]
        return a.world((n[0] + 0.2 * (base[0] - n[0]), n[1] + 0.2 * (base[1] - n[1])))

    def _span(self, b, t, default):
        if "duration" in b:
            return b["duration"]
        ln = self.by_line.get(b.get("line")) if not b.get("end") else None
        return max(0.8, ln["at"] + ln["duration"] - t - 0.1) if ln else default

    def _toward(self, a, b, t):
        """The x it gestures towards: `to`, else the one its line is said to, else the nearest other actor."""
        to = b.get("to")
        if to is None and b.get("line"):
            to = self.by_line[b["line"]].get("to")
        if to is not None:
            return self.place(to, t)[0]
        others = [o for o in self.actors.values() if o is not a]
        return min(others, key=lambda o: abs(o.x - a.x)).x if others else a.x + 1

    def _human(self, a, what):
        if not a.rig.human:
            raise ValueError(f"{what}: {a.id} has no arms")

    def _beat_arm(self, a, ch, t0, t1, target, amp, every=0.55):
        """Small beats of a held bone on the stressed syllables of the actor's lines in [t0, t1]."""
        times = []
        for ln in self.lines:
            if ln["actor"] != a.id:
                continue
            for c in ln["cues"]:
                tc = ln["at"] + c["start"]
                if t0 < tc < t1 and c["value"] in ("C", "D", "E") and (not times or tc - times[-1] >= every):
                    times.append(tc)
        if not times:
            return
        keys = [[t0, target]]
        for k, tc in enumerate(times):
            sg = 1 if k % 2 == 0 else -0.7
            keys += [[tc - 0.06, target], [tc + 0.06, round(target + sg * amp, 2), OUT], [tc + 0.24, target, E]]
        keys.append([max(t1, keys[-1][0] + 0.01), target])
        self.tr.put(ch, keys)

    def do_explain(self, b, t):
        a = self.actors[b["who"]]
        self._human(a, "explain")
        tx = self._toward(a, b, t)
        side = b.get("hand") or self.side_towards(a, tx)
        dur = self._span(b, t, 1.4)
        out_ = 1 if tx > a.x else -1
        # forward and a little down, the palm offered; or the forearm raised, the palm at shoulder height
        if not b.get("_high") and self.talk(a, side, "palm", t, t + dur):
            self.weight(a, t - 0.05, -0.01, 0.01)       # the drawn palm-up arm, offered towards them
            self.lean(a, t, t + dur, 0.8 * out_)
            return
        goal = a.reach(side, (out_ * 0.9, -0.05), frac=0.78) if b.get("_high") else a.reach(side, (out_ * 1.0, 0.55), frac=0.8)
        ru, rl = a.solve(side, goal)
        self.arm(a, side, t - 0.12, t + 0.2, t + dur, ru, rl, hand="open")
        self._beat_arm(a, a.ch(f"bones.armL_{side}.rotation"), t + 0.45, t + dur - 0.15, rl, 5.0)
        self.weight(a, t - 0.05, -0.01, 0.01)
        self.lean(a, t, t + dur, 0.8 * out_)

    def do_think(self, b, t):
        a = self.actors[b["who"]]
        self._human(a, "think")
        dur = self._span(b, t, 1.6)
        side = b.get("hand") or "R"
        cx, cy = self._body_pt(a, "chin")
        goal = (cx + (-1 if side == "R" else 1) * 0.02 * a.p["height"], cy + 0.035 * a.p["height"])
        ru, rl = a.solve(side, goal)
        self.arm(a, side, t - 0.12, t + 0.28, t + dur, ru, rl, hand="fist", over=0.05)
        self.face(a, t + 0.1, t + dur, "think")
        self.lean(a, t, t + dur, -0.6 if side == "R" else 0.6)

    def do_chest(self, b, t):
        a = self.actors[b["who"]]
        self._human(a, "chest")
        dur = self._span(b, t, 1.0)
        tx = self._toward(a, b, t)
        side = b.get("hand") or ("R" if tx > a.x else "L")         # the far hand: it crosses to the chest
        if self.talk(a, side, "chest", t, t + dur):
            self.weight(a, t - 0.04, -0.012, 0.012)
            self.lean(a, t, t + dur, -0.5 * _sign(tx - a.x))
            return
        cx, cy = self._body_pt(a, "chest")
        goal = (cx + (1 if side == "R" else -1) * 0.015 * a.p["height"], cy)
        ru, rl = a.solve(side, goal)
        self.arm(a, side, t - 0.1, t + 0.22, t + dur, ru, rl, hand="open", over=0.05)
        self.weight(a, t - 0.04, -0.012, 0.012)
        self.lean(a, t, t + dur, -0.5 * _sign(tx - a.x))

    # ---- the drawn talking arms (23-hands-talk)
    def talk(self, a, side, pose, t0, t1):
        """A drawn talking arm (`pose`) in for the bones' arm on `side` over [t0, t1]: False if the rig has none.
        The arm that is there winds up (3 frames) and the drawing pops in; held, it beats on the stressed
        syllables from the shoulder; out, the bones' arm is back at rest. namaste: both arms."""
        part = f"talk_{side if pose != 'namaste' else 'R'}"
        if not a.rig.has(part, pose) or t1 - t0 < 0.5:
            return False
        sides = "RL" if pose == "namaste" else side
        hide = [f"{h}_{sd}" for sd in sides for h in TALK_HIDE if f"{h}_{sd}" in a.rig.parts]
        hide += [h for h in TALK_SHARED if h in a.rig.parts]
        for h in hide:
            self.tr.put(a.ch(f"parts.{h}.opacity"), [[t0 - 0.01, 1, "hold"], [t0, 0, "hold"], [t1 - 0.01, 0, "hold"], [t1, 1]], rest=1)
        self.tr.put(a.ch(f"parts.{part}.variant"), [[t0, pose], [t1, "none"]], rest="none")
        for sd in sides:
            up = -1 if sd == "R" else 1                  # the arm's way out, in degrees (the rig's L is on the right)
            u, l = a.ch(f"bones.armU_{sd}.rotation"), a.ch(f"bones.armL_{sd}.rotation")
            s0 = self.tr.value(u, t0 - 0.13, 0.0)
            self.tr.put(u, [[t0 - 0.13, s0], [t0 - 0.02, round(s0 + 7 * up, 2), E], [t0, 0.0], [t1, 0.0]], rest=0)
            self.tr.put(l, [[t0 - 0.13, self.tr.value(l, t0 - 0.13, 0.0)], [t0, 0.0], [t1, 0.0]], rest=0)
            if a.rig.has(f"hand_{sd}", "relaxed"):
                self.tr.put(a.ch(f"parts.hand_{sd}.variant"), [[t0, "relaxed"], [t1, "relaxed"]], rest="relaxed")
            self.arm_free[u] = (t1, t1)
            self.arm_free[l] = (t1, t1)
        self._beat_arm(a, a.ch(f"bones.armU_{sides[0]}.rotation"), t0 + 0.3, t1 - 0.15, 0.0, 2.5)
        return True

    def do_hip(self, b, t):
        a = self.actors[b["who"]]
        self._human(a, "hip")
        dur = self._span(b, t, 1.4)
        tx = self._toward(a, b, t)
        side = b.get("hand") or ("R" if tx > a.x else "L")         # the far hand: the near one stays free
        if not self.talk(a, side, "hip", t, t + dur):
            out_ = -1 if side == "R" else 1
            ru, rl = a.solve(side, a.reach(side, (out_ * 0.7, 1.0), frac=0.55))
            self.arm(a, side, t - 0.12, t + 0.2, t + dur, ru, rl, hand="fist")
        self.weight(a, t - 0.04, -0.015, 0.015)
        self.lean(a, t, t + dur, -0.9 * _sign(tx - a.x))            # back on the heels
        self.tilt(a, t, t + dur, 1.8 * _sign(tx - a.x))

    def do_finger(self, b, t):
        a = self.actors[b["who"]]
        self._human(a, "finger")
        dur = self._span(b, t, 1.2)
        tx = self._toward(a, b, t)
        side = b.get("hand") or self.side_towards(a, tx)
        if not self.talk(a, side, "finger", t, t + dur):
            out_ = 1 if tx > a.x else -1
            ru, rl = a.solve(side, a.reach(side, (out_ * 0.45, -0.7), frac=0.75))
            self.arm(a, side, t - 0.12, t + 0.18, t + dur, ru, rl, hand="point")
        self.face(a, t + 0.05, t + dur, "surprised_brows")
        self.weight(a, t - 0.04, -0.012, 0.012)
        self.lean(a, t, t + dur, 0.6 * _sign(tx - a.x))

    def do_plead(self, b, t):
        a = self.actors[b["who"]]
        self._human(a, "plead")
        dur = self._span(b, t, 1.4)
        if not self.talk(a, "R", "namaste", t, t + dur):
            cx, cy = self._body_pt(a, "chest")
            for k, side in enumerate(("R", "L")):
                ru, rl = a.solve(side, (cx, cy + 0.02 * a.p["height"]))
                self.arm(a, side, t - 0.1 + 0.05 * k, t + 0.2 + 0.05 * k, t + dur, ru, rl, hand="open", over=0.05)
        self.face(a, t + 0.05, t + dur, "worried")
        self.weight(a, t - 0.03, 0.02, -0.02)                       # a small bow into it
        self.tilt(a, t, t + dur, -2.2)

    def do_insert(self, b, t):
        pass                                     # the camera's: the line's slot carries it (build)

    def do_cam(self, b, t):
        pass                                     # the camera's: a move for the line's shot (build: camera.apply_moves)

    def do_cheer(self, b, t):
        """Both fists up over the head, pumped twice; `with` (ids, comma separated) cheer on the same frames."""
        dur = self._span(b, t, 1.1)
        who = [b["who"]] + [n for n in (b.get("with") or "").split(",") if n and n != b["who"]]
        for n in who:
            a = self.actors.get(n)
            if a is None:
                raise ValueError(f"cheer: {n} is not in the scene")
            if not a.rig.human:
                self.weight(a, t - 0.02, 0.03, -0.05)           # an animal hops in its place
                self.face(a, t, t + dur, "happy")
                continue
            if n != b["who"] and a.busy(t - 0.15, t + dur):
                continue
            hx, hy = a.head()
            for side in ("R", "L"):
                out_ = -1 if side == "R" else 1
                goal = (hx + out_ * 0.26 * a.p["height"], hy - 0.08 * a.p["height"])    # up beside the head (a close-up keeps it)
                ru, rl = a.solve(side, goal)
                self.arm(a, side, t - 0.1, t + 0.16, t + dur, ru, rl, hand="fist", over=0.05)
                ch = a.ch(f"bones.armL_{side}.rotation")
                keys = [[t + 0.3, rl]]
                for k in range(2):                              # pumped twice, both arms together
                    t0 = t + 0.3 + 0.26 * k
                    keys += [[t0 + 0.1, round(rl - out_ * 9, 2), OUT], [t0 + 0.22, rl, E]]
                keys.append([max(t + dur, keys[-1][0] + 0.05), rl])
                self.tr.put(ch, keys)
            self.weight(a, t - 0.02, -0.035, 0.03)              # up on the toes with it
            self.face(a, t, t + dur, "happy")

    # ---- the 3/4 drawing: turned to the one spoken to
    def do_turn(self, b, t):
        n = b["who"]
        a = self.actors[n]
        if n not in self.qs:
            if b.get("_auto"):
                return
            raise ValueError(f"turn: {n} has no 3/4 rig (cast.json q)")
        dur = self._span(b, t, 2.0)
        tx = self._toward(a, b, t)
        F, Q = f"actors.{n}", f"actors.{n}_q"
        sc = round(a.p["height"] / self._q_height(n), 4)
        for k, v in (("x", a.x), ("y", a.y), ("scale", sc), ("z", a.p["z"])):
            self.script.append({"at": round(t - 0.02, 4), "actor": f"{n}_q", "action": "set", "channel": k,
                                "value": round(v, 4), "duration": 0})
        self.script.append({"at": round(t - 0.015, 4), "actor": f"{n}_q", "action": "face",
                            "direction": "left" if tx < a.x else "right"})
        self.hand_over(F, a.rig, Q, self.qs[n], t)
        self.hand_over(Q, self.qs[n], F, a.rig, t + dur)

    def _q_height(self, n):
        path = self.out.resolve().parent / self.base["characters"][f"{n}_q"]
        d = json.loads(path.read_text(encoding="utf-8"))
        return -d["anchors"]["top"]["at"][1]

    def q_gesture(self, b, t):
        """An arm beat while turned: the 3/4 drawing's near arm (the open palm offered, or a point / raised
        finger), beating on the stressed syllables; the faces go as they would on the front drawing."""
        n = b["who"]
        a = self.actors[n]
        rig = self.qs[n]
        dur = self._span(b, t, 1.2)
        Q = f"actors.{n}_q"
        pointy = b["do"] in ("point", "finger")
        ru, rl, hand = (-70.0, -8.0, "point") if pointy else (-38.0, -62.0, "open")
        u, l = f"{Q}.bones.armU_N.rotation", f"{Q}.bones.armL_N.rotation"
        self.tr.put(u, [[t - 0.12, 0.0], [t - 0.04, 5.0, E], [t + 0.2, round(ru * 1.08, 2), OUT], [t + 0.32, ru, E],
                        [t + dur, ru], [t + dur + 0.3, 2.0, E], [t + dur + 0.44, 0.0, E]], rest=0)
        self.tr.put(l, [[t - 0.08, 0.0], [t + 0.24, round(rl * 1.08, 2), OUT], [t + 0.36, rl, E], [t + dur + 0.04, rl],
                        [t + dur + 0.38, 0.0, E]], rest=0)
        if rig.has("hand_N", hand):
            self.tr.put(f"{Q}.parts.hand_N.variant", [[t + 0.06, hand], [t + dur + 0.2, "relaxed"]], rest="relaxed")
        self._beat_arm(a, l, t + 0.45, t + dur - 0.15, rl, 5.0)
        face = {"fist": "angry_brows", "plead": "worried", "shrug": "surprised_brows", "think": "think",
                "finger": "surprised_brows", "hip": "angry_brows"}.get(b["do"])
        if face:
            self.face(a, t + 0.05, t + dur, face)

    def do_shrug(self, b, t):
        a = self.actors[b["who"]]
        self._human(a, "shrug")
        dur = self._span(b, t, 1.1)
        for k, side in enumerate(("R", "L")):
            out_ = -1 if side == "R" else 1
            goal = a.reach(side, (out_ * 0.9, 1.0), frac=0.82)    # palms out low beside the hips
            ru, rl = a.solve(side, goal)
            lag = 0.06 * k
            self.arm(a, side, t - 0.1 + lag, t + 0.2 + lag, t + dur, ru, rl, hand="open")
        self.weight(a, t - 0.02, 0.02, -0.025)                      # the shoulders come up
        self.face(a, t + 0.05, t + dur, "surprised_brows")
        self.tilt(a, t, t + dur, 2.6)

    def do_fist(self, b, t):
        a = self.actors[b["who"]]
        self._human(a, "fist")
        tx = self._toward(a, b, t)
        side = b.get("hand") or self.side_towards(a, tx)
        dur = self._span(b, t, 1.2)
        out_ = 1 if tx > a.x else -1
        goal = a.reach(side, (out_ * 0.55, -0.35), frac=0.72)     # raised in front of the shoulder
        ru, rl = a.solve(side, goal)
        self.arm(a, side, t - 0.12, t + 0.18, t + dur, ru, rl, hand="fist")
        ch = a.ch(f"bones.armL_{side}.rotation")
        keys = [[t + 0.32, rl]]
        for k in range(3):                                          # shaken three times
            t0 = t + 0.32 + 0.2 * k
            keys += [[t0 + 0.07, round(rl - 8, 2), OUT], [t0 + 0.17, round(rl + 3, 2), E]]
        keys.append([max(t + dur, keys[-1][0] + 0.05), rl])
        self.tr.put(ch, keys)
        self.face(a, t, t + dur, "angry")
        self.lean(a, t, t + dur, 1.2 * out_)

    def do_no(self, b, t):
        self.noes.append((b["who"], t))          # put over the looks once they are made (heads_over_looks)

    def tilt(self, a, t0, t1, deg):
        self.tilts.append((a.id, t0, t1, deg))

    def heads_over_looks(self):
        """The held tilts (think, shrug) and the head shakes, over the head turns the looks made."""
        for who, t0, t1, deg in self.tilts:
            ch = self.actors[who].ch("bones.head.rotation")
            b0, b1 = self.tr.value(ch, t0, 0.0), self.tr.value(ch, t1 + 0.35, 0.0)
            self.tr.put(ch, [[t0 - 0.05, b0], [t0 + 0.22, round(b0 + deg, 2), OUT], [t1, round(b0 + 0.85 * deg, 2)],
                             [t1 + 0.35, b1, E]], rest=0)
        for who, t in self.noes:
            ch = self.actors[who].ch("bones.head.rotation")
            base = self.tr.value(ch, t, 0.0)
            keys = [[t - 0.05, base]]
            for k, d in enumerate((3.2, -3.2, 2.6, -2.0)):
                keys.append([t + 0.1 + 0.12 * k, round(base + d, 2), E])
            keys.append([t + 0.65, self.tr.value(ch, t + 0.65, 0.0), E])
            self.tr.put(ch, keys, rest=0)

    def react(self, who, t, face):
        """A listener's reaction at t: brows (and a face) for a beat."""
        a = self.actors.get(who)
        if a is None or a.busy(t - 0.1, t + 0.8):
            return
        self.face(a, t, t + 0.75, face)

    def auto_acting(self):
        """Gestures for the lines that have none of their own, picked from the text (see the docstring)."""
        beats = self.ep.get("beats", [])
        own = {(b.get("who"), b.get("line")) for b in beats if b.get("do") in ARMS | AWAY}
        away = {}                                    # who -> line indexes after a walk/sit until the next stand
        for b in beats:
            if b.get("do") in AWAY and b.get("line") in self.by_line:
                away.setdefault(b["who"], []).append((self.by_line[b["line"]]["at"], b["do"]))
        out, last, turned = [], {}, {}
        falls = [self.beat_time(b) for b in beats if b.get("do") == "fall"]
        for ln in self.lines:
            who, text = ln["actor"], ln["text"]
            if (who, ln["id"]) in own or ln.get("offscreen") or ln["duration"] < 0.9:
                continue
            if any(f0 - 0.3 < ln["at"] + ln["duration"] and ln["at"] < f0 + 2.6 for f0 in falls):
                continue                             # someone falls: the others react instead (do_fall)
            gone = [(t, d) for t, d in away.get(who, []) if t <= ln["at"] + ln["duration"]]
            if gone and (gone[-1][1] == "sit" or ln["at"] - gone[-1][0] < (6.0 if gone[-1][1] == "fall" else 4.0)):
                continue                             # walking, down or sitting then: the staging decides
            rnd = random.Random(f"{self.out.stem}:{ln['id']}")
            words = text.replace("!", " ").replace("?", " ").replace(",", " ").split()
            pick = None
            angry = "!" in text and any(b.get("do") == "emote" and b.get("face") == "angry" and b.get("line") == ln["id"] for b in beats)
            if any(k in text for k in PLEAD):
                pick = "plead"
            elif any(w.startswith(("আমি", "আমার", "আমাকে")) for w in words[:2]):
                pick = "chest"
            elif any(w.startswith(FINGER) for w in words[:2]) or "একটা কথা" in text:
                pick = "finger"
            elif text.rstrip().endswith("?"):
                pick = "shrug" if rnd.random() < 0.35 else "explain"
            elif angry:
                pick = "fist" if rnd.random() < 0.55 else "hip"
            elif any(k in text for k in ("হুম", "ভাব", "মনে হয়", "কী করি", "কি করি")):
                pick = "think"
            elif ln["duration"] >= 1.7:
                pick = "explain"
            high = False
            if pick and last.get(who, (None,))[0] == pick:
                if pick == "explain":                # the hand the other height this time (the far hand would
                    high = not last[who][1]          # cross the body and read as a hand on the belly)
                else:
                    pick = None                      # never the same gesture twice running
            if pick and pick not in ("plead", "finger") and rnd.random() < 0.3:
                pick = None                          # a third of the lines stay still
            last[who] = (pick, high)
            if pick:
                b = {"do": pick, "who": who, "line": ln["id"], "offset": 0.15, "_auto": True}
                if high:
                    b["_high"] = True
                out.append(b)
            to = ln.get("to")
            # a longer line said to someone: the two turn to each other (their 3/4 drawings), now and then
            cast = self._cast()
            if (to and to != who and ln["duration"] >= 2.0 and cast.get(who, {}).get("q") and not gone
                    and rnd.random() < 0.5 and turned.get(who, -9) < ln["at"] - 1.0):
                out.append({"do": "turn", "who": who, "to": to, "line": ln["id"], "offset": -0.1, "_auto": True})
                turned[who] = ln["at"] + ln["duration"]
                if cast.get(to, {}).get("q") and not away.get(to) and rnd.random() < 0.6 and turned.get(to, -9) < ln["at"] - 1.0:
                    out.append({"do": "turn", "who": to, "to": who, "line": ln["id"], "offset": 0.05, "_auto": True})
                    turned[to] = ln["at"] + ln["duration"]
            # the one spoken to reacts as it lands; the others after them, a beat apart each (never all at once)
            sad = any(k in text for k in ("হায়", "কষ্ট", "দুঃখ", "কাঁদ", "আহা")) or pick == "plead"
            face = ("angry_brows" if pick in ("fist", "hip") else "worried" if sad else
                    "surprised_brows" if "!" in text or text.rstrip().endswith("?") else "sly" if rnd.random() < 0.25 else None)
            if face and to and to != who and (pick in ("fist", "hip") or rnd.random() < 0.85):
                out.append({"do": "emote", "who": to, "line": ln["id"], "end": True, "offset": -0.2,
                            "face": face, "duration": 0.8, "_auto": True})
            if face and ("!" in text or sad):
                others = [n for n in self._cast_in_scene() if n not in (who, to)]
                rnd.shuffle(others)
                for k, n in enumerate(others[:2]):
                    if rnd.random() < 0.6:
                        out.append({"do": "emote", "who": n, "line": ln["id"], "end": True,
                                    "offset": round(-0.05 + 0.18 * (k + 1) + 0.06 * rnd.random(), 3),
                                    "face": "worried" if sad else "surprised_brows", "duration": 0.7, "_auto": True})
        return out

    def _cast(self):
        if not hasattr(self, "_cast_json"):
            self._cast_json = json.loads((LIB / "cast.json").read_text(encoding="utf-8"))
        return self._cast_json

    def _cast_in_scene(self):
        """Who is in the staging's cast (its placed figures), in order."""
        cast = self.staging.get("cast") or {}
        return list(cast) if isinstance(cast, dict) else [c if isinstance(c, str) else c.get("id") for c in cast]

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
                    dx = 0.0 if place is None else self.place(place, t)[0] - a.x_at(t)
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
