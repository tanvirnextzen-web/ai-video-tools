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
"""
import json
import os
from pathlib import Path

from . import camera, para
from .sets import CARTOON, embed_image, load_cast, load_set
from .weather import Sky

CANVAS = {"16:9": (1280, 720), "9:16": (720, 1280), "1:1": (1080, 1080)}
STAGING_KEYS = {"set", "canvas", "fps", "duration", "cast", "shots", "lines", "mood", "weather", "see", "about"}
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


def build(staging, out_path, duration=None, lines=None, strict=True, reach=()):
    """Returns (scene, info). `out_path` is where the scene will be written (character paths are made
    relative to it). `duration` / `lines` override the staging's (an episode's voices decide them)."""
    extra = set(staging) - STAGING_KEYS
    if extra:
        raise ValueError(f"staging: unknown field(s) {sorted(extra)} (allowed: {sorted(STAGING_KEYS)})")
    need = [m["mark"] if isinstance(m["mark"], str) else m["mark"]["mark"] for m in staging["cast"]]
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

    layers = st.layers(embed=False)
    for n, p in placed.items():
        if p["shadow"]:
            rx = p["width"] * 0.4
            layers.append({"id": f"sh_{n}", "z": -5, "x": p["x"], "y": p["y"] + 1,
                           "art": shadow_art(rx, max(4.5 * p["height"] / 215, rx * 0.16))})

    shots = staging.get("shots", "auto")
    plan = lambda sh, strict_: camera.plan(sh, placed, (cw, ch), st.bounds, dur, strict=strict_, marks=st.marks,
                                           fps=fps, reach=reach)
    snap = lambda sh: [dict(x, at=round(round(x["at"] * fps) / fps, 4)) for x in sh]   # cuts on frames
    if isinstance(shots, list):
        shots = snap(shots)
    if shots == "auto":
        shots = snap(camera.auto_shots(lines, placed, dur))
        # someone the framing cannot leave out (standing behind, half in the frame) joins the shot instead
        for _ in range(8):
            planned, _, warns = plan(shots, False)
            fix = False
            for k, sh in enumerate(shots):
                half = [w.split(": ", 1)[1].split(" is half")[0] for w in warns
                        if w.startswith(f"shot {k} at ") and "is half in the frame" in w]
                if half:
                    on = sorted(set(sh["on"]) | set(half), key=lambda n: placed[n]["x"])
                    sh.update(type="two" if len(on) == 2 else "group", on=on, move=dict(camera.DEFAULT_MOVE["two"]))
                    fix = True
            # two shots that came out alike (a jump cut): one shot on all of them instead
            for w in warns:
                if "a jump cut" in w and not fix:
                    t = float(w.split("cut at ", 1)[1].split(":", 1)[0])
                    k = min(range(len(shots)), key=lambda k: abs(shots[k]["at"] - t))
                    sp = shots[k].get("speaker")
                    if sp and shots[k]["type"] != "close" and [sp] != shots[k - 1]["on"]:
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
    planned, cam_tracks, warns = plan(shots, strict)
    warns += speaker_checks(lines, planned, placed, (cw, ch))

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
    scene["layers"] = [embed_image(l, crop=seen) for l in scene["layers"]]
    kept = {l["id"] for l in scene["layers"]}
    scene["tracks"] = {k: v for k, v in scene["tracks"].items()   # and their tracks (a drift on an unseen sky)
                       if not k.startswith("layers.") or k.split(".")[1] in kept}
    info = {"set": st, "placed": placed, "shots": planned, "warnings": warns, "ambience": sky.sounds(dur)}
    return scene, info


def _rel(path, start):
    """A path relative to the scene's folder (the engine resolves characters from there); absolute when
    they are on different drives."""
    try:
        return Path(os.path.relpath(path, start)).as_posix()
    except ValueError:
        return Path(path).resolve().as_posix()


def speaker_checks(lines, planned, placed, canvas):
    """Every line is spoken in a shot that shows its speaker's face (a voice from off the frame is a choice
    a staging must say, with "offscreen": true on the line)."""
    cam = camera.Camera(canvas, None)
    out = []
    for ln in lines:
        if ln.get("offscreen"):
            continue
        mid = ln["at"] + ln.get("duration", 0) / 2
        shot = next((s for s in planned if s["at"] <= mid < s["to"]), planned[-1])
        p = placed.get(ln["actor"])
        if p is None:
            out.append(f"line at {ln['at']}: {ln['actor']} is not in the cast")
            continue
        v = cam.view(*shot["a"])
        face = (p["x"], p["y"] - 0.8 * p["height"])
        if not (v[0] <= face[0] <= v[2] and v[1] <= face[1] <= v[3]):
            out.append(f"line at {ln['at']}: {ln['actor']} speaks out of the shot ({shot['type']} on {shot['on']})")
    return out
