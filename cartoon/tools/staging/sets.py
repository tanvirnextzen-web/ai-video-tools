"""Sets and the cast, as data: `assets-library/sets/<id>.set.json` and `assets-library/sets/cast.json`.

A set is a place: its layers (vector art, or a locked background image embedded whole), its world
size and camera bounds, its floor (where feet stand and how people shrink upstage), its named marks,
its light and its focus depth. Nothing in a set is per episode.
"""
import base64
import json
import mimetypes
import warnings
from pathlib import Path

CARTOON = Path(__file__).resolve().parents[2]
ASSETS = CARTOON / "assets-library"
LIB = ASSETS / "sets"

SET_KEYS = {"id", "name", "about", "status", "world", "bounds", "background", "floor", "lighting", "focus", "marks",
            "layers", "life", "live", "moods", "weathers", "indoor", "source"}
LIFE_KEYS = {"particles", "drift", "mark", "x", "y", "about"}
# Light moods, laid over a set's own lighting (a set's "moods" may override any of them). The engine's
# lighting fields only: grade (a full-frame colour), ambient (darkness the point lights cut), vignette.
MOODS = {
    "morning": {"grade": {"color": "#ffe6c0", "opacity": 0.1, "blend": "soft-light"}},
    "day": {"grade": {"color": "#fff4dc", "opacity": 0.05, "blend": "soft-light"}},
    "afternoon": {"grade": {"color": "#ffc77a", "opacity": 0.12, "blend": "soft-light"}},
    "evening": {"grade": {"color": "#ff9055", "opacity": 0.2, "blend": "soft-light"},
                "ambient": {"color": "#3b2a5c", "opacity": 0.2}, "vignette": {"color": "#2a1830", "opacity": 0.3}},
    "night": {"grade": {"color": "#5d6dc4", "opacity": 0.18, "blend": "soft-light"},
              "ambient": {"color": "#1c1f55", "opacity": 0.4}, "vignette": {"color": "#000000", "opacity": 0.32}},
}
LAYER_KEYS = {"id", "z", "parallax", "art", "image", "x", "y", "width", "height", "scale", "opacity", "hide", "only",
              "about"}
MARK_KEYS = {"x", "y", "z", "shadow", "about"}
CAST_KEYS = {"rig", "height", "rigHeight", "rigWidth", "kind", "side", "q"}


def _strict(d, keys, what):
    extra = set(d) - keys
    if extra:
        raise ValueError(f"{what}: unknown field(s) {sorted(extra)} (allowed: {sorted(keys)})")


def load_cast(path=None):
    path = Path(path or LIB / "cast.json")
    cast = {k: v for k, v in json.loads(path.read_text(encoding="utf-8")).items() if k != "about"}
    for n, c in cast.items():
        _strict(c, CAST_KEYS, f"cast {n}")
        if c["kind"] not in ("human", "quad"):
            raise ValueError(f"cast {n}: kind must be human or quad, not {c['kind']!r}")
    return cast


class Set:
    def __init__(self, d, path=None):
        _strict(d, SET_KEYS, f"set {d.get('id')}")
        self.d, self.path = d, path
        self.id = d["id"]
        self.world = tuple(d["world"])
        self.bounds = tuple(d.get("bounds") or (0, 0, *self.world))
        self.floor = d["floor"]
        self.marks = d["marks"]
        for m, v in self.marks.items():
            _strict(v, MARK_KEYS, f"set {self.id} mark {m}")
        for l in d["layers"]:
            _strict(l, LAYER_KEYS, f"set {self.id} layer {l.get('id')}")
            if ("art" in l) == ("image" in l):
                raise ValueError(f"set {self.id} layer {l['id']}: give exactly one of art / image")
        for k, l in enumerate(d.get("life", [])):
            _strict(l, LIFE_KEYS, f"set {self.id} life {k}")
            if ("particles" in l) == ("drift" in l):
                raise ValueError(f"set {self.id} life {k}: give exactly one of particles / drift")
        if d.get("status", "ready") != "ready":
            warnings.warn(f"set {self.id} is {d['status']}: {d.get('about', '')}", stacklevel=2)

    # ------------------------------------------------------------------ the floor
    def depth_scale(self, y):
        """How much a figure standing at feet `y` is scaled by perspective: 1 on the floor's reference
        line, smaller upstage (towards the horizon), larger downstage. A floor without a horizon is flat."""
        hz = self.floor.get("horizon")
        if hz is None:
            return 1.0
        ref = self.floor["y"]
        if y <= hz:
            raise ValueError(f"set {self.id}: feet at y {y} are on or above the horizon {hz}")
        return (y - hz) / (ref - hz)

    def figure_height(self, cast_entry, y):
        """The figure's height in world px when its feet are at `y`."""
        return cast_entry["height"] * self.floor.get("unit", 1.0) * self.depth_scale(y)

    def mark(self, spec):
        """A mark name, or {"mark": name, "dx": .., "dy": ..}: (x, y, the mark's dict)."""
        if isinstance(spec, str):
            spec = {"mark": spec}
        name = spec["mark"]
        if name not in self.marks:
            raise KeyError(f"set {self.id} has no mark {name!r}; marks: {sorted(self.marks)}")
        m = self.marks[name]
        return m["x"] + spec.get("dx", 0), m["y"] + spec.get("dy", 0), m

    def lighting(self, mood=None):
        """The set's lighting with a mood laid over it (None: the set's own)."""
        light = json.loads(json.dumps(self.d.get("lighting", {})))
        if mood:
            moods = dict(MOODS, **self.d.get("moods", {}))
            if mood not in moods:
                raise ValueError(f"mood {mood!r}: use one of {sorted(moods)}")
            for k, v in moods[mood].items():
                light[k] = dict(light.get(k, {}), **v)
        return light

    def life(self, duration, sky=None):
        """The set's own life for a scene of `duration`: (script actions, layer tracks). Particles (smoke from a
        kettle, a chimney) run the whole scene; a drifting layer (clouds) slides `drift.dx` px across it,
        faster in the wind of the scene's weather (`sky`, a weather.Sky)."""
        script, tracks = [], {}
        layers = {l["id"]: l for l in self.d["layers"]}
        for l in self.d.get("life", []):
            if "particles" in l:
                x, y = (self.marks[l["mark"]]["x"], self.marks[l["mark"]]["y"]) if "mark" in l else (l["x"], l["y"])
                script.append(dict({"at": 0, "action": "particles", "x": x, "y": y, "duration": duration}, **l["particles"]))
            else:
                d = l["drift"]
                if d["layer"] not in layers:
                    raise KeyError(f"set {self.id}: life drifts an unknown layer {d['layer']!r}")
                x0 = layers[d["layer"]].get("x", 0)
                if sky is not None:
                    tracks[f"layers.{d['layer']}.x"] = sky.drift(x0, d["dx"], d.get("over", duration), duration)
                else:
                    tracks[f"layers.{d['layer']}.x"] = [[0, x0], [duration, round(x0 + d["dx"] * duration / d.get("over", duration), 2)]]
        return script, tracks

    # ------------------------------------------------------------------ the layers, ready for a scene
    def layers(self, embed=True):
        """The set's layers for a scene. embed=False leaves image layers as {"image": path, ...} so a caller can
        drop the ones a scene never shows before paying for them (embed_image)."""
        out = []
        for l in self.d["layers"]:
            l = {k: v for k, v in l.items() if k not in ("about", "hide", "only")}
            if "image" in l and embed:
                l = _image_layer(l)
            out.append(l)
        return out


def embed_image(l, crop=None):
    """An image layer made scene-ready (no-op for any other layer). `crop` (world x0, y0, x1, y1): the part a
    scene's camera ever sees. A rendered para plate is cut to it (the same pixels, fewer of them: the CPU
    renderer decodes every image on every frame); locked art is always embedded whole."""
    if "image" not in l:
        return l
    if crop and Path(l["image"]).parts[:1] == ("para",) and l.get("parallax", 1.0) == 1.0:
        return _crop_layer(dict(l), crop)
    return _image_layer(dict(l))


def _crop_layer(l, crop):
    import io
    from PIL import Image
    src = ASSETS / l.pop("image")
    if not src.exists():
        raise FileNotFoundError(f"{src} is missing: render it with `npx tsx apps/para/src/cli.ts plates` (plates are not in git)")
    x, y, w, h = l.get("x", 0), l.get("y", 0), l.pop("width"), l.pop("height")
    x0, y0, x1, y1 = max(crop[0], x), max(crop[1], y), min(crop[2], x + w), min(crop[3], y + h)
    im = Image.open(src)
    k = im.width / w
    box = (int(round((x0 - x) * k)), int(round((y0 - y) * k)), int(round((x1 - x) * k)), int(round((y1 - y) * k)))
    if box[0] <= 0 and box[1] <= 0 and box[2] >= im.width and box[3] >= im.height:
        return _image_layer(dict(l, image=str(src.relative_to(ASSETS)), width=w, height=h))
    x0, y0, x1, y1 = x + box[0] / k, y + box[1] / k, x + box[2] / k, y + box[3] / k
    buf = io.BytesIO()
    im.crop(box).save(buf, "PNG", compress_level=3)
    data = base64.b64encode(buf.getvalue()).decode("ascii")
    l["x"], l["y"] = round(x0, 3), round(y0, 3)
    l["art"] = (f"<image x='0' y='0' width='{x1 - x0:.3f}' height='{y1 - y0:.3f}' preserveAspectRatio='none' "
                f"href='data:image/png;base64,{data}'/>")
    return l


def _image_layer(l):
    """A locked image as a layer: embedded whole (the engine only takes data: images), never resampled."""
    src = ASSETS / l.pop("image")
    if not src.exists():
        if "para" in src.parts:
            raise FileNotFoundError(f"{src} is missing: render it with `npx tsx apps/para/src/cli.ts plates` (plates are not in git)")
        raise FileNotFoundError(f"{src} is missing: PNG art is not in git; copy assets-library/ from the VM")
    mime = mimetypes.guess_type(src.name)[0] or "image/png"
    data = base64.b64encode(src.read_bytes()).decode("ascii")
    w, h = l.pop("width"), l.pop("height")
    l["art"] = (f"<image x='0' y='0' width='{w}' height='{h}' preserveAspectRatio='none' "
                f"href='data:{mime};base64,{data}'/>")
    return l


def load_set(name_or_path):
    p = Path(name_or_path)
    if not p.suffix:
        p = LIB / f"{name_or_path}.set.json"
    return Set(json.loads(p.read_text(encoding="utf-8")), p)


def list_sets():
    return sorted(p.name[:-len(".set.json")] for p in LIB.glob("*.set.json"))
