"""A day's episode from one short file: `<id>.story.json` -> staging + episode -> scene (-> video, QA).

    python -m staging story ep.story.json                 # writes episodes/<id>/: staging, episode, scene
    python -m staging daily ep.story.json                 # + toon check, staging QA, video, video QA

story = {
  "id": "ep001-tan-dilei-ashe",           # folder name and seed: the same id always builds the same video
  "title": "টান দিলেই আসে",               # optional
  "place": "cha-dokan",                   # a 3D para spot (python -m staging para) or any set id
  "view": "auto",                         # para: auto (a new camera per id, default) or a named view
  "mood": "auto",                         # morning day afternoon evening night, a timeline, or auto (seeded)
  "weather": "auto",                      # clear cloudy drizzle rain storm fog windy, a timeline, or auto
  "canvas": "9:16",                       # 9:16 (Facebook, default) or 16:9 (YouTube)
  "twos": false,                          # optional: daily draws every other frame (TV cut-out look, half the CPU)
  "live": "rich",                         # optional, para: rich (default) | lite | off: how much of the para moves
  "reveal": true,                         # optional, para: the village starts grey, colour runs over it (true = at 0 s; a time; false)
  "cast": ["karim", "arif", "puchu"],     # or {"karim": "counter", ...} to choose the marks
  "props": [{"id": "magnet", "kind": "magnet", "mark": "front-center"}],      # optional, as in episode.json
  "lines": [
    "puchu: টান দিলেই আসে! [tap]",
    "karim>puchu: আরে! আমার চামচ! [shock] [point magnet @1.1]",
    "arif: পুচু, আমি ধরে রেখেছি। [wait 0.6] [catch spoon5 tug=magnet @-0.6]"
  ]
}

A line is `actor[>listener]: text [beat] [beat]...`. The line's length comes from the voice when there is one
(voice-timeline.json next to the story), else from the text. A beat is `[do args... key=value @when]`:
  tap · shock · smile happy surprised angry sad (a face) · emote <face> · point <place> · look <place>
  fly <prop> <to> [over=<place>] · catch <prop> [tug=<place>] · wait <s> (a pause before this line)
  walk <place> · run <place> (to a mark, or up to someone) · fall [side=back|front] [from=<id>] [hold=<s>]
  sit [<place to face>] · stand · peek <place> [hold=<s>] (bend down to look under / behind it)
  fx <type> [duration=<s>] (stars flowers surprise exclaim question sweat sparkle hearts anger gloom zzz lightbulb
  notes dust impact speedLines focusLines: flowers circling a fallen head is চোখে সর্ষে ফুল)
  insert hands|face (a cut in on the speaker's hands or face mid-line) · cheer [with=<id>,<id>] (fists up,
  the others with it on the same frame)
  explain [<place>] · think · chest · shrug · fist [<place>] · no · hip · finger [<place>] · plead   (gestures;
  lines without one get one picked from the text unless the story says "acting": false)
  turn [<place>] (turned to them, the 3/4 drawing, through the line; default the one the line is said to)
The doer is the speaker unless `who=<id>`. `@0.5` is 0.5 s into the line, `@end`, `@end+0.3`, `@-0.4`.
A place is a cast id, a prop id or a mark of the place.
"""
import json
import math
import random
import re
import zlib
from pathlib import Path

from .sets import ASSETS, CARTOON, LIB

STORY_KEYS = {"id", "title", "about", "place", "view", "mood", "weather", "canvas", "cast", "props", "lines",
              "duration", "seed", "twos", "acting", "ending", "live", "reveal"}
MOODS = ["morning", "day", "afternoon", "evening", "night"]
MOOD_ODDS = [3, 4, 4, 3, 1]
WEATHERS = ["clear", "cloudy", "windy", "drizzle", "rain", "fog"]
WEATHER_ODDS = [10, 3, 2, 1, 1, 1]
FACES = {"smile", "happy", "surprised", "angry", "sad", "worried", "sly"}
LINE = re.compile(r"^\s*(?P<who>[a-z]+)(?:\s*>\s*(?P<to>[a-z]+))?\s*:\s*(?P<rest>.+?)\s*$", re.S)
BEAT = re.compile(r"\[([^\]]+)\]")
KEEPS = {"cha-dokan": {"karim": "counter"}}      # who belongs where at a place (the stall-keeper behind his counter)
NEAR = 6.0                                       # m: the cast stands within this of each other (one wide shot holds them)
END_HOLD = 1.3                                   # s after the last line


def episodes_dir():
    return CARTOON / "episodes"


def speak_time(text):
    """A line's length without a voice: from the pilot's Bangla voices, about 11 letters a second plus the pauses."""
    letters = len(re.sub(r"[\s\.,!?।…\-–—\"'“”]", "", text))
    pauses = len(re.findall(r"[,।!?]|\.\.\.|…", text.strip().rstrip("।!?.…")))
    return round(max(0.6, 0.25 + letters / 11.0 + 0.18 * pauses), 2)


def _num(v):
    try:
        f = float(v)
        return int(f) if f.is_integer() and "." not in v else f
    except ValueError:
        return v


def _when(tok):
    """@0.5 / @-0.4 / @end / @end+0.3 -> (end, offset)."""
    t = tok[1:]
    if t.startswith("end"):
        return True, float(t[3:] or 0)
    return False, float(t)


def parse_line(i, s, cast):
    m = LINE.match(s)
    if not m:
        raise ValueError(f"line {i + 1} {s!r}: write it as `actor: text [beat]` (actor: {', '.join(cast)})")
    who, to, rest = m["who"], m["to"], m["rest"]
    for a in (who, to):
        if a and a not in cast:
            raise ValueError(f"line {i + 1}: {a!r} is not in the cast ({', '.join(cast)})")
    text = BEAT.sub("", rest).strip()
    text = re.sub(r"\s{2,}", " ", text)
    if not text:
        raise ValueError(f"line {i + 1}: no words to say")
    lid = f"l{i + 1}"
    line = {"id": lid, "actor": who, "text": text}
    if to:
        line["to"] = to
    beats, gap = [], None
    for raw in BEAT.findall(rest):
        toks = raw.split()
        do, args = toks[0].lower(), toks[1:]
        kw, pos, end, off = {}, [], False, 0.0
        for t in args:
            if t.startswith("@"):
                end, off = _when(t)
            elif "=" in t:
                k, v = t.split("=", 1)
                kw[k] = _num(v)
            else:
                pos.append(t)
        if do == "wait":
            gap = float(pos[0]) if pos else 0.8
            continue
        if do in FACES:
            do, kw["face"] = "emote", do
        b = {"do": do, "line": lid}
        if do == "emote":
            b["face"] = kw.pop("face", pos[0] if pos else "smile")
            if b["face"] not in FACES:
                raise ValueError(f"line {i + 1}: face {b['face']!r}: use {', '.join(sorted(FACES))}")
        elif do in ("point", "look"):
            if not pos:
                raise ValueError(f"line {i + 1}: [{do} <place>] needs a place")
            b["at"] = pos[0]
        elif do == "fly":
            if len(pos) < 2:
                raise ValueError(f"line {i + 1}: [fly <prop> <to>]")
            b["prop"], b["to"] = pos[0], pos[1]
        elif do == "catch":
            if not pos:
                raise ValueError(f"line {i + 1}: [catch <prop>]")
            b["prop"] = pos[0]
        elif do in ("walk", "run"):
            to = kw.pop("to", pos[0] if pos else None)
            if not to:
                raise ValueError(f"line {i + 1}: [{do} <place>] needs a place (a mark or a cast id)")
            if to == who and "who" not in kw:
                raise ValueError(f"line {i + 1}: {who} cannot {do} up to itself: [{do} {to} who=<id>]")
            b["to"] = to
        elif do == "sit":
            if pos:
                b["to"] = pos[0]
        elif do == "fall":
            if kw.get("side", "back") not in ("back", "front"):
                raise ValueError(f"line {i + 1}: [fall side=back|front]")
            if kw.get("from") and kw["from"] not in cast:
                raise ValueError(f"line {i + 1}: [fall from={kw['from']}]: not in the cast")
        elif do in ("explain", "fist", "finger", "hip"):
            if pos:
                b["to"] = pos[0]
        elif do == "turn":
            to = pos[0] if pos else kw.pop("to", None) or line.get("to")
            if not to:
                raise ValueError(f"line {i + 1}: [turn <place>] needs someone to turn to (or a line said to someone)")
            b["to"] = to
        elif do == "peek":
            if not pos and "to" not in kw:
                raise ValueError(f"line {i + 1}: [peek <place>] needs a place to look under / behind")
            b["to"] = kw.pop("to", pos[0] if pos else None)
        elif do == "insert":
            part = pos[0] if pos else kw.pop("part", "face")
            if part not in ("hands", "face"):
                raise ValueError(f"line {i + 1}: [insert hands|face]")
            b["part"] = part
        elif do == "cheer":
            if kw.get("with"):
                for n in kw["with"].split(","):
                    if n not in cast:
                        raise ValueError(f"line {i + 1}: [cheer with={n}]: not in the cast")
        elif do == "cam":
            from .camera import MOVES, PRESETS
            if not pos or (pos[0] not in MOVES and pos[0] not in PRESETS):
                raise ValueError(f"line {i + 1}: [cam <move>]: {', '.join(list(MOVES) + list(PRESETS))}")
            b["move"] = pos[0]
            if len(pos) > 1:
                b["amount"] = _num(pos[1])
        elif do == "fx":
            if not pos:
                raise ValueError(f"line {i + 1}: [fx <type>] (stars, flowers, surprise, exclaim, question, sweat, sparkle, hearts, ...)")
            b["type"] = pos[0]
        elif do not in ("tap", "shock", "stand", "think", "chest", "shrug", "no", "plead"):
            raise ValueError(f"line {i + 1}: unknown beat [{do}]: tap shock point look fly catch emote walk run fall sit stand peek fx wait "
                             f"explain think chest shrug fist no hip finger plead turn insert cheer cam "
                             f"or a face ({', '.join(sorted(FACES))})")
        if do != "fly":
            b["who"] = kw.pop("who", who)
        for k, v in kw.items():
            b[k] = v
        if end:
            b["end"] = True
        if off:
            b["offset"] = off
        elif do == "turn" and not end:
            b["offset"] = -0.15            # turned just before the first word (the line is all the 3/4 drawing's)
        beats.append(b)
    return line, beats, gap


def _place_info(place):
    from . import para
    if place in para.spots():
        sp = para.spots()[place]
        return True, {n: (m["at"], not m.get("h")) for n, m in sp["marks"].items()}
    from .sets import load_set
    st = load_set(place)
    return False, {n: ((m["x"] / 100, m["y"] / 100), m.get("shadow", True)) for n, m in st.marks.items()}


def choose_marks(place, cast, rng, fixed=None, near=NEAR):
    """Marks for the cast: the place's keeper on his mark, then the rest on standing marks near each other,
    a new arrangement per seed."""
    is_para, marks = _place_info(place)
    stand = {n: at for n, (at, ok) in marks.items() if ok}
    out = dict(fixed or {})
    for a, mk in KEEPS.get(place, {}).items():
        if a in cast and a not in out:
            out[a] = mk
    kept = set(KEEPS.get(place, {}).values())
    free = [n for n in stand if n not in out.values() and n not in kept]
    left = [a for a in cast if a not in out]
    if not left:
        return out
    if len(free) < len(left):
        raise ValueError(f"{place} has {len(free)} free standing marks for {len(left)} actors: give some marks")
    fixed_pts = [marks[m][0] for m in out.values() if m in marks]

    def spread(pick):
        pts = [stand[m] for m in pick] + fixed_pts
        return max((math.dist(p, q) for p in pts for q in pts), default=0)
    tries = {tuple(rng.sample(free, len(left))) for _ in range(400)}
    groups = sorted(tries, key=lambda pk: (spread(pk), pk))
    close = [g for g in groups if spread(g) <= near] or groups[:3]
    out.update(zip(left, rng.choice(close[:6])))
    return out


def from_story(story_path, out_dir=None, attempt=0):
    """story.json -> (staging, episode) dicts and the folder they belong in. `attempt` > 0 picks another
    group of marks (when no camera of the place can hold the first one); the sky stays the same."""
    story_path = Path(story_path)
    s = json.loads(story_path.read_text(encoding="utf-8"))
    extra = set(s) - STORY_KEYS
    if extra:
        raise ValueError(f"story: unknown field(s) {sorted(extra)} (allowed: {sorted(STORY_KEYS)})")
    for k in ("id", "place", "cast", "lines"):
        if not s.get(k):
            raise ValueError(f"story: {k!r} is required")
    sid = s["id"]
    if not re.fullmatch(r"[a-z0-9][a-z0-9\-]*", sid):
        raise ValueError(f"story id {sid!r}: lower-case letters, digits and - only (it names a folder)")
    rng = random.Random(s.get("seed", zlib.crc32(sid.encode())))
    known = [k for k in json.loads((LIB / "cast.json").read_text(encoding="utf-8")) if k != "about"]
    cast = list(s["cast"]) if isinstance(s["cast"], list) else list(s["cast"])
    for a in cast:
        if a not in known:
            raise ValueError(f"story: cast {a!r} is not a character ({', '.join(known)})")
    fixed = s["cast"] if isinstance(s["cast"], dict) else {}
    fixed = {a: m for a, m in fixed.items() if m}
    place = s["place"]
    from . import para
    is_para = place in para.spots()
    vertical = s.get("canvas", "9:16") == "9:16"
    marks = choose_marks(place, cast, rng, fixed, near=3.6 if vertical else NEAR)
    if attempt:
        alt = random.Random(f"{sid}-marks-{attempt}")       # its own seed: the sky draws below stay as they were
        marks = choose_marks(place, cast, alt, fixed, near=3.6 if vertical else NEAR)
    for a, m in marks.items():
        if m not in _place_info(place)[1]:
            raise ValueError(f"story: mark {m!r} for {a} is not at {place}")

    mood = s.get("mood", "auto")
    if mood == "auto":
        mood = rng.choices(MOODS, MOOD_ODDS)[0]
    weather = s.get("weather", "auto")
    if weather == "auto":
        weather = rng.choices(WEATHERS, WEATHER_ODDS)[0]
        if mood == "night" and weather in ("drizzle", "rain", "fog"):
            weather = "clear"

    lines, beats = [], []
    for i, raw in enumerate(s["lines"]):
        if isinstance(raw, dict):            # a full episode line (and its beats) is fine too
            ln = {k: v for k, v in raw.items() if k != "beats"}
            ln.setdefault("id", f"l{i + 1}")
            bts, gap = [dict(b, line=b.get("line", ln["id"])) for b in raw.get("beats", [])], ln.pop("gap", None)
        else:
            ln, bts, gap = parse_line(i, raw, cast)
        if i == 0:
            ln["at"] = 0.7
        else:
            ln["gap"] = gap if gap is not None else round(rng.uniform(0.3, 0.5), 2)
        ln.setdefault("duration", speak_time(ln["text"]))
        lines.append(ln)
        beats += bts

    out_dir = Path(out_dir or episodes_dir() / sid)
    if is_para:
        view = s.get("view", "auto")
        set_spec = {"para": place, "view": "auto"} if view == "auto" else f"para:{place}/{view}"
    else:
        set_spec = place
    ids = set(cast) | {p["id"] for p in s.get("props", [])}
    see = sorted({b[k] for b in beats for k in ("at", "to", "over", "tug") if isinstance(b.get(k), str) and b[k] not in ids})
    staging = {"about": f"Built from {story_path.name} by tools/staging/story.py: edit the story, not this.",
               "set": set_spec, "canvas": s.get("canvas", "9:16"), "fps": 24,
               "cast": [{"id": a, "mark": marks[a]} for a in cast], "shots": "auto",
               "mood": mood, "weather": weather}
    if see and is_para:
        staging["see"] = see
    for k in ("live", "reveal"):                 # the para's life (staging/live.py): rich|lite|off; reveal at 0 s
        if k in s:
            staging[k] = s[k]
    episode = {"about": s.get("title", sid), "staging": f"{sid}.staging.json",
               "duration": s.get("duration", {"line": lines[-1]["id"], "end": True, "offset": END_HOLD}),
               "props": s.get("props", []), "lines": lines, "beats": beats}
    if s.get("acting") is False:
        episode["acting"] = False
    if s.get("ending") is not None:
        episode["ending"] = s["ending"]
    if (story_path.parent / "voice-timeline.json").exists():
        episode["voices"] = str((story_path.parent / "voice-timeline.json").resolve())
    return staging, episode, out_dir


def write_story(story_path, out_dir=None, attempt=0):
    """Writes <out>/<id>.staging.json and <id>.episode.json; returns the episode path."""
    staging, episode, out_dir = from_story(story_path, out_dir, attempt)
    out_dir.mkdir(parents=True, exist_ok=True)
    sid = Path(episode["staging"]).name[: -len(".staging.json")]
    (out_dir / f"{sid}.staging.json").write_text(json.dumps(staging, ensure_ascii=False, indent=1), encoding="utf-8")
    ep = out_dir / f"{sid}.episode.json"
    ep.write_text(json.dumps(episode, ensure_ascii=False, indent=1), encoding="utf-8")
    return ep
