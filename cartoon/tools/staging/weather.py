"""Time of day and weather for a scene, as data.

A staging (or an episode, over it) says

    "mood": "evening"                                    # one light for the scene, or a timeline:
    "mood": [{"at": 0, "mood": "afternoon"}, {"at": 12, "mood": "evening", "over": 4}]
    "weather": "rain"                                    # the same two forms
    "weather": [{"at": 0, "weather": "cloudy"}, {"at": 8, "weather": "storm", "over": 2}]

and `sky()` turns that into the scene's lighting (with tracks where it changes), weather particles
(rain, leaves), lightning flashes (light only: cheap on a CPU), fog layers, the set's drifting clouds sped up by the wind, the
set's layers that only belong to some skies (a sun hidden by rain, a moon only at night), and the
ambience sounds for the mix.

Moods: morning, day, afternoon, evening, night (MOODS in sets.py; a set's "moods" can override).
Weather: clear, cloudy, drizzle, rain, storm, fog, windy (WEATHER below; a set's "weathers" can
override; an "indoor" set keeps the light and sound but drops rain, leaves and fog). A set layer may say "hide": [moods/weather it is not seen in] or "only": [...] for the
ones it is seen in; it fades with the change.
"""
import json
import random

WEATHER = {
    "clear": {},
    "cloudy": {"light": {"grade": {"color": "#8f9bb0", "opacity": 0.16}, "ambient": {"color": "#4a5468", "opacity": 0.14}},
               "wind": 2.5},
    "drizzle": {"light": {"grade": {"color": "#8696ad", "opacity": 0.18}, "ambient": {"color": "#3a4560", "opacity": 0.18}},
                "rain": {"rate": 110, "opacity": [0.5], "size": [2]}, "wind": 2.5, "sound": ("rain.wav", 0.3)},
    "rain": {"light": {"grade": {"color": "#7b8aa3", "opacity": 0.22}, "ambient": {"color": "#26304a", "opacity": 0.26},
                       "vignette": {"color": "#0e1626", "opacity": 0.25}},
             "rain": {}, "wind": 3, "sound": ("rain.wav", 0.55)},
    "storm": {"light": {"grade": {"color": "#5f6d88", "opacity": 0.26}, "ambient": {"color": "#151c33", "opacity": 0.4},
                        "vignette": {"color": "#05080f", "opacity": 0.35}},
              "rain": {"rate": 380, "direction": 106, "speed": [1800, 2100]}, "wind": 5, "lightning": True,
              "sound": ("rain.wav", 0.8)},
    "fog": {"light": {"grade": {"color": "#d9dee3", "opacity": 0.22}, "ambient": {"color": "#6d7480", "opacity": 0.1}},
            "fog": 0.42, "wind": 0.6},
    "windy": {"leaves": {"rate": 6, "wind": [160, 0]}, "wind": 5},
}
CHANNELS = [("grade", "color"), ("grade", "opacity"), ("ambient", "color"), ("ambient", "opacity"),
            ("vignette", "color"), ("vignette", "opacity")]
NEUTRAL = {"grade": {"color": "#ffffff", "opacity": 0.0}, "ambient": {"color": "#241a4d", "opacity": 0.0},
           "vignette": {"color": "#000000", "opacity": 0.0}}
FLASH = {("grade", "color"): "#f4f7ff", ("grade", "opacity"): 0.95, ("ambient", "opacity"): 0.04,
         ("vignette", "opacity"): 0.05}
DAY_SOUND = {"morning": ("birds-chirp.wav", 0.35), "night": ("crickets.wav", 0.35)}


def timeline(spec, key, t):
    """"x" or [{"at", key, "over"}] -> [(at, value, over)], times resolved by `t` (numbers or line refs)."""
    if spec is None:
        return []
    if isinstance(spec, str):
        return [(0.0, spec, 0.0)]
    out = []
    for k in spec:
        extra = set(k) - {"at", key, "over", "about"}
        if extra:
            raise ValueError(f"{key} timeline: unknown field(s) {sorted(extra)}")
        out.append((float(t(k.get("at", 0))), k[key], float(k.get("over", 0))))
    out.sort(key=lambda e: e[0])
    if out and out[0][0] > 0:
        out.insert(0, (0.0, out[0][1], 0.0))
    return out


def _hex(c):
    c = c.lstrip("#")
    return [int(c[i:i + 2], 16) for i in (0, 2, 4)]


def _mix(a, b, f):
    return "#" + "".join(f"{round(x + (y - x) * f):02x}" for x, y in zip(_hex(a), _hex(b)))


def _lerp(a, b, f):
    return _mix(a, b, f) if isinstance(a, str) else round(a + (b - a) * f, 4)


class Sky:
    def __init__(self, st, mood, weather, t=lambda v: v):
        from .sets import MOODS
        self.st = st
        self.moods = dict(MOODS, **st.d.get("moods", {}))
        self.weathers = dict(WEATHER, **st.d.get("weathers", {}))
        if st.d.get("indoor"):         # under a roof: the light and the sound of the weather, no rain, leaves or fog
            self.weathers = {k: {x: y for x, y in v.items() if x not in ("rain", "leaves", "fog")}
                             for k, v in self.weathers.items()}
        self.mood_tl = timeline(mood, "mood", t)
        self.weather_tl = timeline(weather, "weather", t)
        for _, m, _ in self.mood_tl:
            if m not in self.moods:
                raise ValueError(f"mood {m!r}: use one of {sorted(self.moods)}")
        for _, w, _ in self.weather_tl:
            if w not in self.weathers:
                raise ValueError(f"weather {w!r}: use one of {sorted(self.weathers)}")

    # ------------------------------------------------------------------ what holds at a moment
    def state(self, mood, weather):
        """The light (all six channels, plus the set's other sections) for one mood + weather."""
        light = json.loads(json.dumps(self.st.d.get("lighting", {})))
        for sec, d in NEUTRAL.items():
            light[sec] = dict(d, **light.get(sec, {}))
        if mood:
            for k, v in self.moods[mood].items():
                light[k] = dict(light.get(k, {}), **v)
        w = self.weathers.get(weather or "clear", {})
        for sec, v in w.get("light", {}).items():
            cur = light.setdefault(sec, {})
            if sec == "grade":
                # a weather tint over the day's tint: mostly the weather's colour, the stronger of the two
                cur["color"] = _mix(cur.get("color", v["color"]), v["color"], 0.65)
                cur["opacity"] = max(cur.get("opacity", 0), v["opacity"])
            elif v["opacity"] >= cur.get("opacity", 0):
                # darkness: the darker of the two holds (rain at night stays night)
                cur.update(v)
        return light

    def changes(self):
        """[(at, over, mood, weather)]: every moment the sky starts changing, and what it changes to."""
        times = sorted({0.0} | {a for a, _, _ in self.mood_tl} | {a for a, _, _ in self.weather_tl})
        out = []
        for a in times:
            m = next((v for at, v, _ in reversed(self.mood_tl) if at <= a), None)
            w = next((v for at, v, _ in reversed(self.weather_tl) if at <= a), None)
            over = max([o for at, _, o in self.mood_tl + self.weather_tl if at == a] or [0])
            out.append((a, over if a > 0 else 0, m, w))
        return out

    def static(self):
        ch = self.changes()
        return len({(m, w) for _, _, m, w in ch}) <= 1

    # ------------------------------------------------------------------ the scene's parts
    def lighting(self, duration, seed=7):
        """(lighting, tracks): the light at 0, and lighting.* tracks where it changes or lightning flashes."""
        ch = self.changes()
        first = self.state(ch[0][2], ch[0][3])
        tracks = {}
        if not self.static():
            for sec, prop in CHANNELS:
                keys, cur = [], first[sec][prop]
                for a, over, m, w in ch[1:]:
                    new = self.state(m, w)[sec][prop]
                    if new != cur:
                        keys += [[round(a, 4), cur], [round(min(a + over, duration), 4) if over else round(a + 1 / 24, 4), new]]
                        cur = new
                if keys:
                    tracks[f"lighting.{sec}.{prop}"] = [[0, first[sec][prop]]] + keys
        flashes = self.lightning_times(duration, seed)
        if flashes:                      # the dark lifts and the frame goes white for two frames
            for (sec, prop), peak in FLASH.items():
                ch_name = f"lighting.{sec}.{prop}"
                base = tracks.get(ch_name, [[0, first[sec][prop]]])
                tracks[ch_name] = _with_flashes(base, flashes, peak)
        return first, tracks

    def windows(self, what, duration):
        """[(t0, t1, weather)] for the stretches whose weather has `what`."""
        ch = self.changes()
        out = []
        for k, (a, _, _, w) in enumerate(ch):
            end = ch[k + 1][0] if k + 1 < len(ch) else duration
            spec = self.weathers.get(w or "clear", {})
            if what in spec and spec[what] is not False and end > a:
                if out and out[-1][1] == a and out[-1][2] == w:
                    out[-1] = (out[-1][0], end, w)
                else:
                    out.append((a, end, w))
        return out

    def lightning_times(self, duration, seed):
        rnd, out = random.Random(seed), []
        for t0, t1, _ in self.windows("lightning", duration):
            t = t0 + rnd.uniform(1.2, 2.5)
            while t < t1 - 0.4:
                out.append(round(t, 3))
                t += rnd.uniform(3.5, 6.5)
        return out

    def particles(self, duration):
        """Script actions: rain and leaves for each stretch of weather that has them (screen space)."""
        script = []
        for what, preset in (("rain", "rain"), ("leaves", "leaves")):
            for t0, t1, w in self.windows(what, duration):
                a = {"at": round(t0, 4), "action": "particles", "preset": preset, "duration": round(t1 - t0, 4),
                     "seed": 11 + len(script)}
                a.update(self.weathers[w][what])
                script.append(a)
        return script

    def fog_layers(self, duration):
        """Two fog layers (far: over the backdrop, behind a set's z -45 front; near: a light haze over all),
        faded with the weather. Flat rects, no blur: cheap on a CPU."""
        wins = [(t0, t1, self.weathers[w]["fog"]) for t0, t1, w in self.windows("fog", duration)]
        if not wins:
            return [], {}
        x0, y0, x1, y1 = self.st.bounds
        pad = 600
        rect = (f"<rect x='{x0 - pad}' y='{y0 - pad}' width='{x1 - x0 + 2 * pad}' height='{y1 - y0 + 2 * pad}' "
                f"fill='#eef1f4'/>")
        layers = [{"id": "fog-far", "z": -50, "parallax": 0.6, "art": rect, "opacity": 0},
                  {"id": "fog-near", "z": 60, "parallax": 1.1, "art": rect, "opacity": 0}]
        tracks = {}
        for lid, share in (("fog-far", 1.0), ("fog-near", 0.3)):
            keys = [[0, 0]]
            for t0, t1, dens in wins:
                fade = 1.5 if t0 > 0 else 0
                keys += [[round(t0, 4), 0], [round(t0 + fade, 4), round(dens * share, 3)],
                         [round(t1 - (1.5 if t1 < duration else 0), 4), round(dens * share, 3)], [round(t1, 4), 0 if t1 < duration else round(dens * share, 3)]]
            tracks[f"layers.{lid}.opacity"] = _clean(keys)
        return layers, tracks

    def wind(self, at):
        ch = [c for c in self.changes() if c[0] <= at]
        return self.weathers.get((ch[-1][3] if ch else None) or "clear", {}).get("wind", 1)

    def drift(self, layer_x0, dx, over, duration):
        """A drifting layer's x keys: its own speed times the wind of each stretch of weather."""
        speed = dx / over
        keys, x = [[0, layer_x0]], layer_x0
        ch = self.changes()
        for k, (a, _, _, _) in enumerate(ch):
            end = ch[k + 1][0] if k + 1 < len(ch) else duration
            x += speed * self.wind(a) * (end - a)
            keys.append([round(end, 4), round(x, 2)])
        return _clean(keys)

    def layer_tracks(self, layers, duration):
        """Opacity tracks for set layers that belong only to some skies ("hide" / "only")."""
        tracks = {}
        for l in layers:
            hide, only = l.get("hide"), l.get("only")
            if not hide and not only:
                continue
            def seen(m, w):
                tags = {m, w or "clear"}
                return (not hide or not (tags & set(hide))) and (not only or bool(tags & set(only)))
            base = l.get("opacity", 1)
            ch = self.changes()
            cur = base if seen(ch[0][2], ch[0][3]) else 0
            keys = [[0, cur]]
            for a, over, m, w in ch[1:]:
                new = base if seen(m, w) else 0
                if new != cur:
                    keys += [[round(a, 4), cur], [round(a + max(over, 0.5), 4), new]]
                    cur = new
            l["opacity"] = keys[0][1]
            if len(keys) > 1:
                tracks[f"layers.{l['id']}.opacity"] = keys
        return tracks

    def layer_tracks_for(self, st, scene_layers, duration):
        """layer_tracks on the set's own layers (they carry hide/only), applied to the scene's copies."""
        raw = [dict(l) for l in st.d["layers"] if l.get("hide") or l.get("only")]
        tracks = self.layer_tracks(raw, duration)
        start = {l["id"]: l["opacity"] for l in raw}
        for l in scene_layers:
            if l["id"] in start:
                l["opacity"] = start[l["id"]]
        return tracks

    def sounds(self, duration):
        """Ambience for the mix: [{file, from, to, gain}] (rain over its weather, birds in the morning,
        crickets at night)."""
        out = []
        ch = self.changes()
        for k, (a, _, m, w) in enumerate(ch):
            end = ch[k + 1][0] if k + 1 < len(ch) else duration
            for snd in (self.weathers.get(w or "clear", {}).get("sound"), DAY_SOUND.get(m)):
                if snd and end > a:
                    if out and out[-1]["file"] == snd[0] and out[-1]["to"] == a:
                        out[-1]["to"] = round(end, 4)
                    else:
                        out.append({"file": snd[0], "from": round(a, 4), "to": round(end, 4), "gain": snd[1]})
        return out


def _clean(keys):
    out = []
    for k in keys:
        if out and abs(out[-1][0] - k[0]) < 1e-6:
            out[-1] = k
        elif not out or k[0] > out[-1][0]:
            out.append(k)
    return out


def _value(keys, t):
    if t <= keys[0][0]:
        return keys[0][1]
    for (a, va), (b, vb) in zip(keys, keys[1:]):
        if a <= t <= b:
            return _lerp(va, vb, (t - a) / (b - a) if b > a else 1)
    return keys[-1][1]


def _with_flashes(keys, flashes, peak):
    """Lightning: two quick flashes (2 frames, then a weaker one) at each time, over the base keys."""
    out = [list(k) for k in keys]
    for t in flashes:
        before = _value(out, t - 0.01)
        weak = _lerp(before, peak, 0.6) if isinstance(peak, str) else round(before + (peak - before) * 0.6, 4)
        after = _value(out, t + 0.3)
        pts = [[t - 0.01, before], [t, peak], [t + 0.08, before], [t + 0.16, weak], [t + 0.26, after]]
        out = [k for k in out if not (t - 0.01 <= k[0] <= t + 0.26)] + [[round(a, 4), v] for a, v in pts]
        out.sort(key=lambda k: k[0])
    return out
