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
            "layers"}
LAYER_KEYS = {"id", "z", "parallax", "art", "image", "x", "y", "width", "height", "scale", "opacity", "about"}
MARK_KEYS = {"x", "y", "z", "shadow", "about"}
CAST_KEYS = {"rig", "height", "rigHeight", "rigWidth", "kind"}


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

    # ------------------------------------------------------------------ the layers, ready for a scene
    def layers(self):
        out = []
        for l in self.d["layers"]:
            l = {k: v for k, v in l.items() if k != "about"}
            if "image" in l:
                l = _image_layer(l)
            out.append(l)
        return out


def _image_layer(l):
    """A locked image as a layer: embedded whole (the engine only takes data: images), never resampled."""
    src = ASSETS / l.pop("image")
    if not src.exists():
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
