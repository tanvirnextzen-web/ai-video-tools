"""A staging (data) -> the base of a toon-scene: the set's layers, the cast on their marks at the
set's scale, contact shadows, light, and the camera from the shot list. An episode script then adds
its performance (tracks, props, script) to it.

staging = {
  "set": "tea-stall-vector",                       # assets-library/sets/<id>.set.json, or a 3D para place:
                                                   # "para:cha-dokan[/view]" / {"para": spot, "view": "auto"} (para.py)
  "canvas": "16:9" | "9:16" | {"width", "height"},  # 16:9 = 1280x720, 9:16 = 720x1280
  "fps": 24, "duration": 17.3,
  "cast": [{"id": "karim", "mark": "counter"},      # or {"mark": "front-left", "dx": -20}
           {"id": "arif", "mark": {"mark": "front-left", "dx": -20}, "z": 8}],
  "shots": [{"at": 0, "type": "wide", "on": ["karim", "arif"], "move": {"push": 0.05}}, ...] | "auto",
  "lines": [{"actor": "arif", "at": 1.0, "duration": 1.5, "to": "puchu"}]   # for "auto" and the checks
  "see": ["haystack"],                   # 3D para auto camera: marks the beats point or look at, kept in view
}

An episode's walks (`walks` to build()): [{"who", "at", "to": mark | cast id | [x, y], "clip": "walk" | "run"}].
Each is resolved here (where it goes, how long it takes at the side rig's stride) into info["moves"], the
walker's side rig joins the scene hidden, and the camera frames the walk whole (camera.plan's `moves`).
"""
import json as _json
import json
import math
import os
from pathlib import Path

from . import camera, live, para
from .sets import CARTOON, embed_image, load_cast, load_set
from .weather import Sky

CANVAS = {"16:9": (1280, 720), "9:16": (720, 1280), "1:1": (1080, 1080)}
STAGING_KEYS = {"set", "canvas", "fps", "duration", "cast", "shots", "lines", "mood", "weather", "see", "about",
                "live", "reveal"}
CAST_KEYS = {"id", "mark", "z", "shadow", "seed"}


def _canvas(c):
    if isinstance(c, str):
        if c not in CANVAS:
            raise ValueError(f"canvas {c!r}: use one of {sorted(CANVAS)} or {{width, height}}")
        return CANVAS[c]
    return c["width"], c["height"]


def shadow_art(rx, ry, core=0.46, soft=0.24):
    """A contact shadow: a dark core and a wider soft penumbra (both on the ground plane)."""
    return (f"<ellipse cx='0' cy='0' rx='{rx * 1.45:.1f}' ry='{ry * 1.6:.1f}' fill='#3a2410' opacity='{soft}'/>"
            f"<ellipse cx='0' cy='0' rx='{rx:.1f}' ry='{ry:.1f}' fill='#2a1808' opacity='{core}'/>")


def place(stage_set, cast, members):
    """Each member on its mark: world x, feet y, the figure's height and width, the rig scale, z.
    Upstage (smaller y) is drawn behind downstage unless a mark or member says its z."""
    placed = {}
    ys = [stage_set.mark(m["mark"])[1] for m in members]
    lo, hi = min(ys), max(ys)
    for i, m in enumerate(members):
        extra = set(m) - CAST_KEYS
        if extra:
            raise ValueError(f"cast {m.get('id')}: unknown field(s) {sorted(extra)}")
        n = m["id"]
        if n not in cast:
            raise KeyError(f"{n} is not in cast.json; cast: {sorted(cast)}")
        c = cast[n]
        x, y, mk = stage_set.mark(m["mark"])
        h = stage_set.figure_height(c, y)
        sc = h / c["rigHeight"]
        z = m.get("z", mk.get("z", round(8 + (0 if hi == lo else 0.9 * (y - lo) / (hi - lo)), 3)))
        placed[n] = {"x": x, "y": y, "height": h, "width": c["rigWidth"] * sc, "scale": round(sc, 4), "z": z,
                     "kind": c["kind"], "shadow": m.get("shadow", mk.get("shadow", True)),
                     "seed": m.get("seed", 11 + 7 * i)}
    return placed


SWAP = 0.09            # s: the hand-over between the front and the side drawing (a squash, then the other)
_SIDE = {}


def side_info(cast_entry):
    """The side rig of a cast member: its height (rig px, to its top anchor) and its clips' (duration, stride)."""
    path = CARTOON / cast_entry["side"]
    if path not in _SIDE:
        d = _json.loads(path.read_text(encoding="utf-8"))
        h = -d["anchors"]["top"]["at"][1]
        xs = [b[k][0] for b in d["skeleton"] for k in ("from", "to") if k in b] + \
             [a["at"][0] for a in d["anchors"].values()]
        _SIDE[path] = {"height": h, "front": max(xs) + 0.12 * h,   # how far it reaches ahead of its origin (rig px)
                       "clips": {k: (c["duration"], c.get("stride", 0)) for k, c in d.get("clips", {}).items()}}
    return _SIDE[path]


def q_info(cast_entry):
    """The 3/4 rig of a cast member: its height (rig px, to its top anchor)."""
    path = CARTOON / cast_entry["q"]
    if path not in _SIDE:
        d = _json.loads(path.read_text(encoding="utf-8"))
        _SIDE[path] = {"height": -d["anchors"]["top"]["at"][1]}
    return _SIDE[path]


def figure_at(stage_set, cast_entry, x, y, like):
    """A placed figure (as place() gives) moved to (x, y): its size from the set's depth there."""
    h = stage_set.figure_height(cast_entry, y)
    sc = h / cast_entry["rigHeight"]
    return dict(like, x=round(x, 2), y=round(y, 2), height=h, width=cast_entry["rigWidth"] * sc, scale=round(sc, 4))


LONG = 3.4             # s: a walk longer than this is cut short, the way TV does: it sets off, a cut, it arrives
LEG = 1.5              # s: each end of a cut-short walk (the walk at speed at the cut)


def resolve_moves(stage_set, cast, placed, walks, z_range, fps=24):
    """walks -> moves (legs), in time: each from where the walker is then to its place, timed by its side rig.
    A leg: {who, walk (its walk's number), clip, t0, w0 (the walk starts), w1 (it arrives), t1, from, to
    (placed figures), side0, side1 (the side rig's scale at each end), dur, ease, first, last}. A walk is one
    leg (t0: the hand-over starts, t1: the front drawing is back), or, when longer than LONG, two legs with
    a cut between (the camera cuts at the second leg's t0, which jumps it to the last LEG of the way)."""
    now = {n: dict(p) for n, p in placed.items()}
    busy = {}
    out = []
    lo, hi = z_range
    zf = lambda y: round(8 + (0 if hi == lo else 0.9 * (min(max(y, lo), hi) - lo) / (hi - lo)), 3)
    for k, w in enumerate(sorted(walks, key=lambda w: w["at"])):
        n = w["who"]
        if n not in placed:
            raise ValueError(f"walk at {w['at']}: {n} is not in the cast")
        c = cast[n]
        if not c.get("side"):
            raise ValueError(f"walk: {n} has no side rig in cast.json")
        if w["at"] < busy.get(n, -1):
            raise ValueError(f"walk at {w['at']}: {n} is still walking (until {busy[n]:.2f} s)")
        si = side_info(c)
        clip = w.get("clip", "walk")
        if clip not in si["clips"]:
            raise ValueError(f"walk: {n}'s side rig has no {clip!r} clip")
        a = now[n]
        to = w["to"]
        if isinstance(to, (list, tuple)):
            x1, y1 = to
        elif to in placed:                       # up to someone: beside them, on the side it comes from
            b = now[to]
            # its nose (side drawing, facing them) or its front drawing's half, whichever reaches further;
            # at its size there (beside them, at their depth), not where it sets off
            there = figure_at(stage_set, c, b["x"], b["y"] + 2, a)
            reach = max(0.5 * there["width"], si["front"] * there["height"] / si["height"])
            gap = 0.5 * b["width"] + reach + 0.3 * b["height"]       # (room to turn, fall and gesture)
            x1, y1 = b["x"] + (gap if a["x"] > b["x"] else -gap), b["y"] + 2
        else:
            x1, y1, _ = stage_set.mark(to)
        b = figure_at(stage_set, c, x1, y1, a)
        b["z"] = zf(y1)
        T, stride = si["clips"][clip]
        sc = lambda fig: round(fig["height"] / si["height"], 4)
        speed = stride * 0.5 * (sc(a) + sc(b)) / T     # world px/s: the feet keep to the ground
        dist = math.hypot(x1 - a["x"], y1 - a["y"])
        if dist < 1:
            raise ValueError(f"walk at {w['at']}: {n} is already at {to!r}")
        ramp = min(0.3, dist / speed / 3)
        dur = round(dist / speed + ramp, 3)
        t0 = round(w["at"], 4)
        w0 = round(t0 + SWAP + 0.03, 4)
        base = {"who": n, "walk": k, "clip": clip}
        if dur <= LONG:
            w1 = round(w0 + dur, 4)
            t1 = round(w1 + 0.05 + SWAP, 4)
            out.append(dict(base, t0=t0, w0=w0, w1=w1, t1=t1, **{"from": dict(a)}, to=b, side0=sc(a), side1=sc(b),
                            dur=dur, ease=None, first=True, last=True))
        else:                                    # sets off, a cut, the last of the way (each a walkTo: the feet keep to it)
            ux, uy = (x1 - a["x"]) / dist, (y1 - a["y"]) / dist
            d_leg = speed * (LEG - 0.15)         # LEG s at the walk's speed, its 0.3 s ramp at one end (none at the cut)
            tc = round(math.ceil((w0 + LEG) * fps) / fps, 4)       # the cut on a frame
            lega = figure_at(stage_set, c, a["x"] + ux * d_leg, a["y"] + uy * d_leg, a)
            legb = figure_at(stage_set, c, x1 - ux * d_leg, y1 - uy * d_leg, a)
            lega["z"], legb["z"] = zf(lega["y"]), zf(legb["y"])
            w1 = round(tc + LEG, 4)
            t1 = round(w1 + 0.05 + SWAP, 4)
            out.append(dict(base, t0=t0, w0=w0, w1=tc, t1=tc, **{"from": dict(a)}, to=lega, side0=sc(a), side1=sc(lega),
                            dur=round(tc - w0, 4), ease=None, first=True, last=False))
            out.append(dict(base, t0=tc, w0=tc, w1=w1, t1=t1, **{"from": legb}, to=b, side0=sc(legb), side1=sc(b),
                            dur=LEG, ease=None, first=False, last=True))
        now[n] = b
        busy[n] = out[-1]["t1"]
    return out


def build(staging, out_path, duration=None, lines=None, strict=True, reach=(), walks=(), sides=(), falls=(), qs=()):
    """Returns (scene, info). `out_path` is where the scene will be written (character paths are made
    relative to it). `duration` / `lines` override the staging's (an episode's voices decide them).
    walks: see above; sides: cast members whose side rig the scene needs besides the walkers; falls:
    [(who, t0, t1)], each held in one full shot."""
    extra = set(staging) - STAGING_KEYS
    if extra:
        raise ValueError(f"staging: unknown field(s) {sorted(extra)} (allowed: {sorted(STAGING_KEYS)})")
    need = [m["mark"] if isinstance(m["mark"], str) else m["mark"]["mark"] for m in staging["cast"]]
    ids = {m["id"] for m in staging["cast"]}
    need += [w["to"] for w in walks if isinstance(w["to"], str) and w["to"] not in ids and w["to"] not in need]
    cw, ch = _canvas(staging.get("canvas", "16:9"))
    span = 1350 if cw >= ch else int(1080 * cw / ch * 0.6)    # a vertical frame holds a tighter group
    spec = staging["set"]
    spot = spec.get("para") if isinstance(spec, dict) else None
    if spot and cw < ch and para.spots().get(spot, {}).get("indoor"):
        span = int(1080 * cw / ch * 0.85)                    # a room: the camera cannot step back, the group may fill more of the frame
    st = load_set(para.resolve(staging["set"], seed_from=Path(out_path).stem, need=need, span=span, also=staging.get("see", [])))
    cast = load_cast()
    fps = staging.get("fps", 24)
    dur = duration if duration is not None else staging["duration"]
    lines = lines if lines is not None else staging.get("lines", [])
    placed = place(st, cast, staging["cast"])
    ys = [p["y"] for p in placed.values()]
    moves = resolve_moves(st, cast, placed, walks, (min(ys), max(ys)), fps=staging.get("fps", 24)) if walks else []

    layers = st.layers(embed=False)
    for n, p in placed.items():
        if p["shadow"]:
            rx = p["width"] * 0.4
            layers.append({"id": f"sh_{n}", "z": -5, "x": p["x"], "y": p["y"] + 1,
                           "art": shadow_art(rx, max(4.5 * p["height"] / 215, rx * 0.16))})

    shots = staging.get("shots", "auto")
    plan = lambda sh, strict_: camera.plan(sh, placed, (cw, ch), st.bounds, dur, strict=strict_, marks=st.marks,
                                           fps=fps, reach=reach, moves=moves)
    snap = lambda sh: [dict(x, at=round(round(x["at"] * fps) / fps, 4)) for x in sh]   # cuts on frames
    if isinstance(shots, list):
        shots = snap(shots)
    if shots == "auto":
        shots = snap(camera.auto_shots(lines, placed, dur, moves=moves, holds=falls, aspect=cw / ch))
        shots = camera.apply_moves(shots, lines, moves)          # static, unless a beat or a preset moves it
        # someone the framing cannot leave out (standing behind, half in the frame) joins the shot instead
        tried = {}
        for _ in range(12):
            planned, _, warns = plan(shots, False)
            fix = False
            for k, sh in enumerate(shots):
                half = [w.split(": ", 1)[1].split(" is half")[0] for w in warns
                        if w.startswith(f"shot {k} at ") and "is half in the frame" in w]
                if half and sh["type"] == "insert":     # an insert with someone at its edge: it goes
                    del shots[k]
                    fix = True
                    break
                if half:
                    on = sorted(set(sh["on"]) | set(half), key=lambda n: placed[n]["x"])
                    if sh.get("walker"):         # a walk's shot: a wide on them all, room for the walk
                        sh.update(type="wide", on=on, move=dict(camera.DEFAULT_MOVE["wide"]))
                    else:
                        sh.update(type="two" if len(on) == 2 else "group", on=on, move=dict(camera.DEFAULT_MOVE["two"]))
                    fix = True
            # two shots that came out alike (a jump cut): one shot on all of them instead
            for w in warns:
                if "a jump cut" in w and not fix:
                    t = float(w.split("cut at ", 1)[1].split(":", 1)[0])
                    k = min(range(len(shots)), key=lambda k: abs(shots[k]["at"] - t))
                    sp = shots[k].get("speaker")
                    tried[t] = tried.get(t, 0) + 1
                    if tried[t] > 2 and not shots[k].get("cut") and k > 0:
                        del shots[k]                 # going round in circles: the shot before holds on
                    elif tried[t] > 2 and k - 1 > 0 and not shots[k - 1].get("cut"):
                        shots[k]["at"] = shots[k - 1]["at"]
                        del shots[k - 1]
                    elif shots[k].get("cut") or shots[k - 1].get("cut"):
                        # a cut that hides a walker's jump must stay: the walk's shot goes in close on the
                        # walker (another size, other subjects), or the shot before it goes
                        c = k if shots[k].get("cut") else k - 1
                        w_ = shots[c].get("walker")
                        if w_ and isinstance(w_, str) and shots[c]["on"] != [w_]:
                            shots[c].update(type="full", on=[w_], move=dict(camera.DEFAULT_MOVE["full"]))
                        elif c == k and k - 1 > 0 and not shots[k - 1].get("cut"):
                            shots[k]["at"] = shots[k - 1]["at"]
                            del shots[k - 1]
                        elif c == k - 1 and not shots[k].get("cut"):
                            del shots[k]
                        else:
                            shots[k].update(type="close", on=[shots[k]["on"][0]], move=dict(camera.DEFAULT_MOVE["close"]))
                    elif shots[k].get("walker") and shots[k].get("walker") == shots[k - 1].get("walker"):
                        del shots[k]                 # one walker's two shots alike (its walk, its fall there): one
                    elif shots[k].get("walker") or shots[k - 1].get("walker"):
                        # a walk's own shot (it sets off, a fall, the wide that follows it) framed like the shot
                        # next to it: it goes in on the walker alone; else the other one changes
                        c = k if shots[k].get("walker") else k - 1
                        o = k - 1 if c == k else k
                        w_ = shots[c]["walker"]
                        if isinstance(w_, str) and shots[c]["on"] != [w_]:
                            shots[c].update(type="full", on=[w_], move=dict(camera.DEFAULT_MOVE["full"]))
                        elif o > 0 and shots[o].get("speaker") and shots[o]["type"] != "close" and not shots[o].get("walker"):
                            shots[o].update(type="close", on=[shots[o]["speaker"]], move=dict(camera.DEFAULT_MOVE["close"]))
                        elif not shots[o].get("walker") and o > 0:
                            del shots[o]
                        else:
                            del shots[k]
                    elif tried[t] > 2:           # going round in circles (two people side by side): no cut
                        del shots[k]
                    elif sp and shots[k]["type"] != "close" and [sp] != shots[k - 1]["on"]:
                        # a close-up of the one who speaks tells the cut apart
                        shots[k].update(type="close", on=[sp], move=dict(camera.DEFAULT_MOVE["close"]))
                    elif set(shots[k]["on"]) == set(shots[k - 1]["on"]):
                        del shots[k]                     # the same framing twice: one shot
                    else:
                        on = sorted(set(shots[k - 1]["on"]) | set(shots[k]["on"]), key=lambda n: placed[n]["x"])
                        shots[k - 1].update(type="two" if len(on) == 2 else "group", on=on)
                        del shots[k]
                    fix = True
            if not fix:
                break
        shots = snap(camera.cutaways(shots, lines, dur))   # (again: the mending may have changed the walks' shots)
        # what is left is settled for sure: a jump cut loses one of its two shots (never a walk's cut,
        # which hides a jump; never the opening), a subject the frame still cuts gets a wider shot
        for _ in range(len(shots) + 2):
            planned, _, warns = plan(shots, False)
            bad = [w for w in warns if "a jump cut" in w or "is cut by the frame" in w or "is half in the frame" in w]
            if not bad:
                break
            w = bad[0]
            if "a jump cut" in w:
                t = float(w.split("cut at ", 1)[1].split(":", 1)[0])
                k = min(range(len(shots)), key=lambda k: abs(shots[k]["at"] - t))
                if not shots[k].get("cut"):
                    del shots[k]
                elif k - 1 > 0 and not shots[k - 1].get("cut"):
                    shots[k]["at"] = shots[k - 1]["at"]
                    del shots[k - 1]
                else:
                    shots[k].update(type="close", on=[shots[k]["on"][0]], move=dict(camera.DEFAULT_MOVE["close"]))
            elif "is half in the frame" in w:     # someone at the edge: in the shot, or (tried) the shot goes
                k = int(w.split("shot ", 1)[1].split(" ", 1)[0])
                n = w.split(": ", 1)[1].split(" is half")[0]
                if shots[k]["type"] == "insert":
                    del shots[k]
                elif n not in shots[k]["on"]:
                    on = sorted(set(shots[k]["on"]) | {n}, key=lambda m: placed[m]["x"])
                    ty = "wide" if shots[k].get("walker") or shots[k]["type"] == "wide" else ("two" if len(on) == 2 else "group")
                    shots[k].update(type=ty, on=on, move=dict(camera.DEFAULT_MOVE[ty]))
                elif k > 0 and not shots[k].get("cut"):
                    del shots[k]
                else:
                    break
            else:
                k = int(w.split("shot ", 1)[1].split(" ", 1)[0])
                wider = {"close": "medium", "medium": "two", "two": "group", "group": "wide", "full": "wide"}
                if shots[k]["type"] in wider:
                    shots[k].update(type=wider[shots[k]["type"]], move=dict(camera.DEFAULT_MOVE[wider[shots[k]["type"]]]))
                elif k > 0 and not shots[k].get("cut"):
                    del shots[k]
                else:
                    break
    planned, cam_tracks, warns = plan(shots, strict)
    warns += speaker_checks(lines, planned, placed, (cw, ch), moves)

    out_dir = Path(out_path).resolve().parent
    characters = {n: _rel(CARTOON / cast[n]["rig"], out_dir) for n in placed}
    first = planned[0]["a"]
    focus = st.d.get("focus", {"depth": 1, "range": 0.6})
    scene = {"format": "toon-scene", "version": 1, "width": cw, "height": ch, "fps": fps,
             "background": st.d.get("background", "#000000"), "duration": dur, "layers": layers,
             "characters": characters,
             "camera": {"x": first[0], "y": first[1], "zoom": first[2], "focus": focus["depth"],
                        "focusRange": focus["range"]},
             "actors": [{"id": n, "character": n, "x": p["x"], "y": p["y"], "scale": p["scale"], "z": p["z"],
                         "seed": p["seed"]} for n, p in placed.items()],
             "props": [], "tracks": dict(cam_tracks), "script": []}
    # the side rigs that walk (or fall): hidden until their hand-over, where the walk starts
    for n in sorted({m["who"] for m in moves} | set(sides)):
        sid = f"{n}_side"
        scene["characters"][sid] = _rel(CARTOON / cast[n]["side"], out_dir)
        first = next((m for m in moves if m["who"] == n), None)
        p = first["from"] if first else placed[n]
        sc = first["side0"] if first else round(p["height"] / side_info(cast[n])["height"], 4)
        scene["actors"].append({"id": sid, "character": sid, "x": p["x"], "y": p["y"], "scale": sc, "z": p["z"],
                                "seed": p["seed"] + 1, "opacity": 0})
    # the 3/4 rigs that turn to talk: hidden until their hand-over (a `turn`)
    for n in sorted(q for q in set(qs) if q in placed and cast[q].get("q")):
        qid = f"{n}_q"
        scene["characters"][qid] = _rel(CARTOON / cast[n]["q"], out_dir)
        p = placed[n]
        scene["actors"].append({"id": qid, "character": qid, "x": p["x"], "y": p["y"],
                                "scale": round(p["height"] / q_info(cast[n])["height"], 4), "z": p["z"],
                                "seed": p["seed"] + 2, "opacity": 0})
    sky = Sky(st, staging.get("mood"), staging.get("weather"))
    light, light_tracks = sky.lighting(dur)
    for sec in ("grade", "ambient", "vignette"):      # a section never seen costs a pass on every frame: left out
        if not light.get(sec, {}).get("opacity") and not any(k.startswith(f"lighting.{sec}.") for k in light_tracks):
            light.pop(sec, None)
    if light:
        scene["lighting"] = light
    scene["tracks"].update(light_tracks)
    life_script, life_tracks = st.life(dur, sky)
    scene["script"] += life_script + sky.particles(dur)
    scene["tracks"].update(life_tracks)
    fog, fog_tracks = sky.fog_layers(dur)
    scene["layers"] = sorted(scene["layers"] + fog, key=lambda l: l.get("z", 0))
    scene["tracks"].update(fog_tracks)
    scene["tracks"].update(sky.layer_tracks_for(st, scene["layers"], dur))
    scene["layers"] = [l for l in scene["layers"]       # a sky layer this scene never shows is left out
                       if l.get("opacity", 1) > 0 or f"layers.{l['id']}.opacity" in scene["tracks"]]
    # images last: only the ones it shows, a rendered plate cut to what the camera ever sees (+ a margin)
    cam = camera.Camera((cw, ch), st.bounds)
    rects = [cam.view(*s_[k]) for s_ in planned for k in ("a", "b")]
    mx, my = 60, 40
    seen = (min(r[0] for r in rects) - mx, min(r[1] for r in rects) - my, max(r[2] for r in rects) + mx, max(r[3] for r in rects) + my)
    live_counts = {}
    if st.d.get("live") is not None:             # a para plate: its grass, water, birds... move (live.py)
        lv = live.Live(st, sky, dur, placed, moves, seen, live.level_of(staging), live.reveal_times(staging))
        l_layers, l_tracks, l_script, live_counts = lv.build(scene["layers"])
        scene["layers"] = sorted(scene["layers"] + l_layers, key=lambda l: l.get("z", 0))
        scene["tracks"].update(l_tracks)
        scene["script"] += l_script
        live_counts["level"] = lv.level
    scene["layers"] = [embed_image(l, crop=seen) for l in scene["layers"]]
    kept = {l["id"] for l in scene["layers"]}
    scene["tracks"] = {k: v for k, v in scene["tracks"].items()   # and their tracks (a drift on an unseen sky)
                       if not k.startswith("layers.") or k.split(".")[1] in kept}
    dolly_zoom(scene, planned, placed, moves)
    info = {"set": st, "placed": placed, "shots": planned, "warnings": warns, "ambience": sky.sounds(dur), "moves": moves,
            "live": live_counts}
    return scene, info


def dolly_zoom(scene, planned, placed, moves):
    """A dolly zoom (a shot's move "dolly": the share the world swells by): the camera holds the subject
    while every set layer scales up about the subject's chest, easing in, and snaps back at the cut. The
    cast and their shadows keep their size (a para plate is one depth: the engine's camera.dolly works
    by parallax, which a plate does not have). Layers that already move (clouds, birds) are left alone."""
    shots = [s for s in planned if s["move"].get("dolly")]
    if not shots:
        return
    moving = {k.split(".")[1] for k in scene["tracks"] if k.startswith("layers.") and k.split(".")[2] in ("x", "y", "scale")}
    dur = scene["duration"]
    for l in scene["layers"]:
        if l["id"].startswith("sh_") or l["id"] in moving or isinstance(l.get("scale", 1), list):
            continue
        x0, y0, s0 = l.get("x", 0), l.get("y", 0), l.get("scale", 1)
        kx, ky, ks = [[0, x0]], [[0, y0]], [[0, s0]]
        for s in shots:
            on = camera.placed_at(placed, moves, s["at"])
            subj = [on[n] for n in s["on"] if n in on] or list(on.values())
            px = sum(p["x"] for p in subj) / len(subj)
            py = sum(p["y"] - 0.55 * p["height"] for p in subj) / len(subj)
            S = 1 + s["move"]["dolly"]
            t0, t1 = s["at"], min(dur, s["to"] - 0.01)
            kx += [[t0, x0], [round(t1, 4), round(px + S * (x0 - px), 2), "sineIn"]]
            ky += [[t0, y0], [round(t1, 4), round(py + S * (y0 - py), 2), "sineIn"]]
            ks += [[t0, s0], [round(t1, 4), round(s0 * S, 4), "sineIn"]]
            if t1 < dur - 0.02:
                kx.append([round(t1 + 0.01, 4), x0]); ky.append([round(t1 + 0.01, 4), y0]); ks.append([round(t1 + 0.01, 4), s0])
        scene["tracks"][f"layers.{l['id']}.x"], scene["tracks"][f"layers.{l['id']}.y"] = kx, ky
        scene["tracks"][f"layers.{l['id']}.scale"] = ks


def _rel(path, start):
    """A path relative to the scene's folder (the engine resolves characters from there); absolute when
    they are on different drives."""
    try:
        return Path(os.path.relpath(path, start)).as_posix()
    except ValueError:
        return Path(path).resolve().as_posix()


def speaker_checks(lines, planned, placed, canvas, moves=()):
    """Every line is spoken in a shot that shows its speaker's face (a voice from off the frame is a choice
    a staging must say, with "offscreen": true on the line)."""
    cam = camera.Camera(canvas, None)
    out = []
    for ln in lines:
        if ln.get("offscreen"):
            continue
        mid = ln["at"] + ln.get("duration", 0) / 2
        shot = next((s for s in planned if s["at"] <= mid < s["to"]), planned[-1])
        if any(m["who"] == ln["actor"] and m["t0"] <= mid <= m["t1"] for m in moves):
            continue                             # said walking: the walk's shot holds the whole walk
        if shot["type"] == "insert" and ln["actor"] in shot["on"]:
            continue                             # an insert on the speaker's own hands: the line goes on over it
        p = camera.placed_at(placed, moves, mid).get(ln["actor"])
        if p is None:
            out.append(f"line at {ln['at']}: {ln['actor']} is not in the cast")
            continue
        mv = shot.get("move") or {}
        v = cam.view(*(shot["b"] if mv.get("pan") or mv.get("tilt") else shot["a"]))   # a pan finds its speaker
        face = (p["x"], p["y"] - 0.8 * p["height"])
        if not (v[0] <= face[0] <= v[2] and v[1] <= face[1] <= v[3]):
            out.append(f"line at {ln['at']}: {ln['actor']} speaks out of the shot ({shot['type']} on {shot['on']})")
    return out
