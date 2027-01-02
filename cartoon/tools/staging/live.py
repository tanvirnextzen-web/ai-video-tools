"""The para's life over its still plates: what a rendered plate cannot do by itself.

A para plate is rendered once (apps/para) and is a still picture. The things that move in it are drawn
here, per scene, from the anchors the plate renderer measured (the set's "live" section, plate px):

- grass: the nearest tufts were taken out of the plate and come back here, swaying in the wind (a wave
  running across the yard, stronger in wind and storm) and parting where someone walks or stands on them
- water: two bands of glints sliding against each other, masked to the water the camera sees
- the weir's fall: streaks running down its face, foam at its foot
- birds crossing the sky in a loose V, flapping; butterflies round the flowers and bushes
- petals from the shimul and leaves from the trees, drifting down in the wind
- cloud shadows sliding over the ground, light shafts from the sun's side, breathing
- the reveal: the village starts grey and colour runs across it in a wave (the intro, or a shot start)

After anime-meadow (andrewtdiz/anime-meadow, MIT): its grass wind and parting, water, birds, butterflies,
petals, cloud shadows, light shafts and reveal wave, written anew as 2D layers for the CPU renderer.

Levels (staging "live", or STAGING_LIVE in the environment): rich (default), lite (fewer moving things:
a slow machine), off (the grass drawn still, nothing else). Each level costs less per frame.
"""
import base64
import io
import math
import os
import random

from .sets import ASSETS

LEVELS = ("rich", "lite", "off")
CAP = {"rich": {"sway": 48, "butterflies": 3, "flocks": 2, "crowns": 3, "strips": 16, "step": 0.2},
       "lite": {"sway": 14, "butterflies": 1, "flocks": 1, "crowns": 1, "strips": 8, "step": 0.3},
       "off": {"sway": 0, "butterflies": 0, "flocks": 0, "crowns": 0, "strips": 0, "step": 1.0}}
GREY = {"cloudy", "drizzle", "rain", "storm", "fog"}
WET = {"drizzle", "rain", "storm"}
# grass colours by light: root, tip (the plate's tufts, as the toon ramp lights them)
GRASS = {"day": ("#5a9a35", "#b4de66"), "evening": ("#5f5a2c", "#d3b058"), "grey": ("#577a4a", "#9bb286"),
         "night": ("#24363a", "#4a6c68")}
Z = {"water": -49.4, "cloud": -44.8, "mono": -44, "mono_front": 7.45, "shaft": 30, "fall_fg": 41, "fall": -49.3,
     "mono_fg": 41.5, "birds": -60}


def level_of(staging):
    lv = os.environ.get("STAGING_LIVE") or staging.get("live", "rich")
    lv = {True: "rich", False: "off"}.get(lv, lv)
    if lv not in LEVELS:
        raise ValueError(f"live {lv!r}: use one of {', '.join(LEVELS)}")
    return lv


def reveal_times(staging):
    r = staging.get("reveal", True)
    if r is False or r is None:
        return []
    if r is True:
        return [0.0]
    return sorted(float(t) for t in (r if isinstance(r, list) else [r]))


def _light(mood, weather):
    if mood == "night":
        return "night"
    if (weather or "clear") in GREY:
        return "grey"
    return "evening" if mood == "evening" else "day"


def _f(v):
    return round(v, 2)


def _png(im):
    buf = io.BytesIO()
    im.save(buf, "PNG", compress_level=3)
    return base64.b64encode(buf.getvalue()).decode("ascii")


class Live:
    def __init__(self, st, sky, duration, placed, moves, seen, level="rich", reveal=(), seed=7):
        self.st, self.sky, self.dur, self.placed, self.moves = st, sky, duration, placed, moves
        self.seen, self.level, self.reveal = seen, level, list(reveal)
        self.cap = CAP[level]
        self.d = st.d.get("live") or {}
        self.rnd = random.Random(seed)
        ch = sky.changes()
        self.mood, self.weather = ch[0][2], ch[0][3] or "clear"
        self.light = _light(self.mood, self.weather)
        self.layers, self.tracks, self.script, self.counts = [], {}, [], {}
        ys = [p["y"] for p in placed.values()] + [m[k]["y"] for m in moves for k in ("from", "to")]
        self.lo, self.hi = (min(ys), max(ys)) if ys else (0, 0)
        # the reveal's schedule: strip i turns from grey to colour at start[i] (nearest the cast first)
        x0, _, x1, _ = seen
        self.N = self.cap["strips"]
        self.T = self.reveal[0] if self.reveal and level != "off" else None
        origin = sum(p["x"] for p in placed.values()) / len(placed) if placed else (x0 + x1) / 2
        order = sorted(range(max(1, self.N)), key=lambda i: abs(x0 + (i + 0.5) * (x1 - x0) / max(1, self.N) - origin))
        self.start = {i: (self.T or 0) + 0.3 + rank * 0.06 for rank, i in enumerate(order)}

    # ------------------------------------------------------------------ helpers
    def _in(self, x, y=None, pad=80):
        x0, y0, x1, y1 = self.seen
        return x0 - pad <= x <= x1 + pad and (y is None or y0 - pad <= y <= y1 + pad)

    def _times(self, step):
        n = max(1, int(math.ceil(self.dur / step)))
        return [min(self.dur, round(i * step, 3)) for i in range(n + 1)]

    def _where(self, t):
        """Each actor's feet (x, y) and height at t (a walk moves along its line)."""
        out = {}
        for n, p in self.placed.items():
            out[n] = (p["x"], p["y"], p["height"], p.get("z", 0))
        for m in sorted(self.moves, key=lambda m: m["t0"]):
            a, b = m["from"], m["to"]
            if t >= m["t1"]:
                out[m["who"]] = (b["x"], b["y"], b["height"], b.get("z", 0))
            elif t >= m["t0"]:
                k = (t - m["t0"]) / max(1e-3, m["t1"] - m["t0"])
                out[m["who"]] = (a["x"] + (b["x"] - a["x"]) * k, a["y"] + (b["y"] - a["y"]) * k,
                                 a["height"] + (b["height"] - a["height"]) * k, a.get("z", 0))
        return out

    def _z(self, y, over=0.0):
        """A thing on the ground at y, in the cast's depth order (build.py: z 8..8.9 from far to near)."""
        if y < self.lo - 2:
            return 7.95
        if y > self.hi + 2:
            return 8.95
        return round(8 + (0 if self.hi == self.lo else 0.9 * (y - self.lo) / (self.hi - self.lo)) + over, 4)

    def _strip(self, x):
        x0, _, x1, _ = self.seen
        return max(0, min(self.N - 1, int((x - x0) / max(1, x1 - x0) * self.N)))

    def _layer(self, l, x=None):
        """A live layer; during the reveal it comes in with the colour of its strip (x: where it is)."""
        self.layers.append(l)
        if self.T is not None and x is not None:
            base, t1 = l.get("opacity", 1), self.start[self._strip(x)]
            keys = [[0, 0]] if self.T <= 0 else [[0, base], [_f(max(0, self.T - 1 / 24)), base], [_f(self.T), 0]]
            self.tracks[f"layers.{l['id']}.opacity"] = keys + [[_f(t1 + 0.15), 0], [_f(t1 + 0.5), base]]
            l["opacity"] = keys[0][1]
        return l

    # ------------------------------------------------------------------ grass
    def grass(self):
        tufts = [a for a in self.d.get("tufts", []) if self._in(a["x"], a["y"])]
        if not tufts:
            return
        root, tip = GRASS[self.light]
        sway = sorted(tufts, key=lambda a: -a["s"])[: self.cap["sway"]]
        sway_ids = {id(a) for a in sway}
        times = self._times(self.cap["step"])
        where = {t: self._where(t) for t in times} if sway else {}
        for i, a in enumerate(tufts):
            r = random.Random(a["x"] * 7919 + a["y"])
            s = a["s"]
            n = max(3, min(10, round(4 + s / 30)))            # LOD: more blades near, fewer far
            dark, lit = [], []                                 # two paths a tuft (cheap): the blades, their bright tips
            for _ in range(n):
                h, w = (0.13 + r.random() * 0.17) * s, max(0.6, (0.011 + r.random() * 0.008) * s)
                bx, lean = (r.random() - 0.5) * 0.26 * s, (r.random() - 0.5) * 0.55 * h
                mx = bx + lean * 0.45 + (r.random() - 0.5) * w     # a bend partway up: a blade, not a spike
                k = 0.45 + r.random() * 0.15
                dark.append(f"M{_f(bx - w)} 0Q{_f(mx - w * 0.6)} {_f(-h * 0.5)} {_f(bx + lean)} {_f(-h)}Q{_f(mx + w * 0.6)} {_f(-h * 0.5)} {_f(bx + w)} 0Z")
                tx, ty = bx + lean * k * k, -h * k
                lit.append(f"M{_f(tx - w * 0.55)} {_f(ty)}L{_f(bx + lean)} {_f(-h)}L{_f(tx + w * 0.55)} {_f(ty)}Z")
            lid = f"live-grass-{i}"
            art = f"<path d='{''.join(dark)}' fill='{root}'/><path d='{''.join(lit)}' fill='{tip}'/>"
            self._layer({"id": lid, "z": self._z(a["y"], 0.0003), "parallax": 1, "x": a["x"], "y": a["y"], "art": art}, a["x"])
            if id(a) not in sway_ids:
                continue
            phase = a["x"] / 1100.0
            keys, last = [], None
            for t in times:
                wind = min(5.0, self.sky.wind(t)) ** 0.6
                ang = wind * (3.2 * math.sin(2 * math.pi * (t / 2.6 + phase)) + 1.3 * math.sin(2 * math.pi * (t / 1.1 + 0.37 * phase + 0.2)))
                for ax, ay, h, _ in where[t].values():        # parting: it leans away from feet on it
                    dx, R = a["x"] - ax, 0.32 * h
                    if abs(dx) < R and abs(a["y"] - ay) < 0.08 * h + 6:
                        ang += math.copysign(24 * (1 - abs(dx) / R) ** 0.7, dx if dx else 1)
                v = round(ang, 2)
                if v != last:
                    keys.append([t, v])
                last = v
            if len(keys) > 1:
                self.tracks[f"layers.{lid}.rotation"] = keys
        self.counts["grass"] = f"{len(tufts)} tufts, {len(sway)} swaying"

    # ------------------------------------------------------------------ water and the fall
    def water(self):
        """Glints on the water: short bright strokes placed only where the plate shows water (its mask),
        bigger near, in three sets that pulse and drift out of step: a shimmer with no mask or blend
        at render time (cheap on a CPU)."""
        if self.level == "off" or not (self.d.get("water") and self.d.get("mask")):
            return
        from PIL import Image
        src = ASSETS / self.d["mask"]
        if not src.exists():
            return
        W, H = self.st.d["world"]
        im = Image.open(src).convert("RGB").getchannel("R")
        k = im.width / W
        x0, y0, x1, y1 = (max(0, self.seen[0]), max(0, self.seen[1]), min(W, self.seen[2]), min(H, self.seen[3]))
        q = 4                                               # sample a quarter-size copy
        small = im.crop(tuple(int(round(v * k)) for v in (x0, y0, x1, y1))).resize(
            (max(1, int((x1 - x0) * k / q)), max(1, int((y1 - y0) * k / q))))
        px, sw, sh = small.load(), small.width, small.height
        wet = lambda x, y: 0 <= (u := int((x - x0) * k / q)) < sw and 0 <= (v := int((y - y0) * k / q)) < sh and px[u, v] > 200  # noqa: E731
        bb = small.getbbox()
        if not bb:
            return
        hz = self.d.get("horizon", 450)
        col = {"day": "#ffffff", "evening": "#ffe1b0", "grey": "#e8eef2", "night": "#a9b8ff"}[self.light]
        sets, per = (3, 26) if self.level == "rich" else (2, 14)
        r = random.Random(3)
        bx0, by0, bx1, by1 = (x0 + bb[0] * q / k, y0 + bb[1] * q / k, x0 + bb[2] * q / k, y0 + bb[3] * q / k)
        made = 0
        for j in range(sets):
            art, tries = [], 0
            while len(art) < per and tries < per * 60:
                tries += 1
                x, y = r.uniform(bx0, bx1), r.uniform(by0, by1)
                near = max(0.0, min(1.0, (y - hz) / max(1, H - hz)))
                rx = 6 + 40 * near
                if not (wet(x - rx - 8, y) and wet(x + rx + 8, y) and wet(x, y)):
                    continue
                art.append(f"<ellipse cx='{_f(x)}' cy='{_f(y)}' rx='{_f(rx)}' ry='{_f(1 + rx * 0.08)}' fill='{col}' opacity='{_f(r.uniform(0.5, 0.85))}'/>")
            if not art:
                continue
            lid = f"live-water-{j}"
            self._layer({"id": lid, "z": Z["water"] + j * 0.01, "parallax": 1, "x": 0, "y": 0, "art": "".join(art)}, (bx0 + bx1) / 2)
            ph = j / sets
            ko, kx, t = [], [], 0.0
            while t <= self.dur:
                ko.append([_f(t), _f(0.2 + 0.75 * (0.5 + 0.5 * math.sin(2 * math.pi * (t / 1.7 + ph))))])
                kx.append([_f(t), _f(7 * math.sin(2 * math.pi * (t / 2.9 + ph * 0.6)))])
                t += 0.35
            if f"layers.{lid}.opacity" not in self.tracks:      # (the reveal keeps its own fade-in)
                self.tracks[f"layers.{lid}.opacity"] = ko
            self.tracks[f"layers.{lid}.x"] = kx
            made += len(art)
        self.counts["water"] = f"{made} glints"

    def _fall_clip(self, step=8):
        """The part of the fall the camera sees (green in the plate's mask: a bank or a pole may hide some
        of it), as upright slices `step` px wide; "" without a mask. `_foot`: each slice's (x, bottom)."""
        self._foot = []
        src = ASSETS / self.d["mask"] if self.d.get("mask") else None
        if not src or not src.exists():
            return ""
        from PIL import Image
        im = Image.open(src).convert("RGB")
        k = im.width / self.st.d["world"][0]
        g = im.getchannel("G").point(lambda v: 255 if v > 120 else 0)
        bb = g.getbbox()
        out, x = "", bb[0] if bb else 0
        while bb and x < bb[2]:
            s = g.crop((x, bb[1], min(bb[2], x + round(step * k)), bb[3])).getbbox()
            if s:
                self._foot.append((x / k, (bb[1] + s[3]) / k))
                out += f"<rect x='{_f(x / k)}' y='{_f((bb[1] + s[1]) / k)}' width='{step}' height='{_f((s[3] - s[1]) / k)}'/>"
            x += round(step * k)
        return out

    def fall(self):
        poly = self.d.get("fall")
        if not poly or self.level == "off" or not any(self._in(x, y) for x, y in poly):
            return
        front = any(n == "khal-weir" or n.endswith("weir") for n in self.st.d.get("source", {}).get("fg", []))
        r = random.Random(5)
        streaks = "".join(f"<rect x='{_f(r.random() * 60)}' y='{_f(r.random() * 90)}' width='{_f(2 + r.random() * 4)}' "
                          f"height='{_f(18 + r.random() * 30)}' rx='1.5' fill='#ffffff' opacity='0.4'/>" for _ in range(10))
        pts = " ".join(f"{x},{y}" for x, y in poly)
        clip = self._fall_clip() or f"<polygon points='{pts}'/>"
        self._layer({"id": "live-fall", "z": Z["fall_fg"] if front else Z["fall"], "parallax": 1, "art": streaks,
                     "tile": {"x": 60, "y": 90}, "scroll": [0, 190], "opacity": 0.85,
                     "clip": {"art": clip}}, poly[0][0])
        (bx0, by0), (bx1, by1) = poly[3], poly[2]
        seen = [(x, b) for x, b in self._foot if b >= by0 + (by1 - by0) * (x - bx0) / ((bx1 - bx0) or 1) - 5]
        if self._foot:                                       # foam only where its foot is in view
            if not seen:
                self.counts["fall"] = "weir fall"
                return
            (bx0, by0), (bx1, by1) = seen[0], seen[-1]
        self.script.append({"at": 0, "action": "particles", "preset": "smoke", "scale": 0.16, "rate": 10,
                            "x": _f((bx0 + bx1) / 2), "y": _f((by0 + by1) / 2), "emitter": "line",
                            "width": _f(abs(bx1 - bx0)), "wind": [0, 0], "color": ["#ffffff", "#e6f4f6"],
                            "ink": "#d4e7ec", "lifetime": [0.6, 1.0], "duration": self.dur, "seed": 31,
                            "z": (Z["fall_fg"] if front else Z["fall"]) + 0.01})
        self.counts["fall"] = "weir fall"

    # ------------------------------------------------------------------ sky and air
    def birds(self):
        if self.level == "off" or self.mood == "night" or self.weather in WET | {"fog", "storm"}:
            return
        hz = self.d.get("horizon", self.st.d.get("floor", {}).get("horizon", 450))
        x0, _, x1, _ = self.seen
        for f in range(self.cap["flocks"]):
            r = random.Random(101 + f)
            t0 = r.uniform(0.6, max(1.0, self.dur * 0.35)) + f * self.dur * 0.4
            if t0 > self.dur - 4:
                continue
            left = r.random() < 0.5
            speed = r.uniform(150, 210)
            xa, xb = (x0 - 260, x1 + 260) if left else (x1 + 260, x0 - 260)
            span = abs(xb - xa) / speed
            y = hz * r.uniform(0.3, 0.6)
            n = r.randint(3, 5)
            for b in range(n):
                lid = f"live-bird-{f}-{b}"
                w = r.uniform(19, 27)
                off = (b - (n - 1) / 2)
                dx, dy = -abs(off) * 34 * (1 if left else -1), abs(off) * 18 + r.uniform(-6, 6)
                art = (f"<path d='M {_f(-w)},0 Q {_f(-w / 2)},{_f(-w * 0.55)} 0,0 Q {_f(w / 2)},{_f(-w * 0.55)} {_f(w)},0' "
                       f"fill='none' stroke='#2a2d38' stroke-width='3.2' stroke-linecap='round'/>")
                self._layer({"id": lid, "z": Z["birds"], "parallax": 1, "x": _f(xa + dx), "y": _f(y + dy), "art": art})
                ph = r.random()
                self.tracks[f"layers.{lid}.x"] = [[0, _f(xa + dx)], [_f(t0), _f(xa + dx)], [_f(min(self.dur, t0 + span)), _f(xa + dx + (xb - xa) * min(1, (self.dur - t0) / span))]]
                keys_y, keys_s = [[0, _f(y + dy)]], []
                t = t0
                while t < min(self.dur, t0 + span):
                    keys_y.append([_f(t), _f(y + dy + 10 * math.sin(2 * math.pi * (t * 0.35 + ph)))])
                    t += 0.5
                self.tracks[f"layers.{lid}.y"] = keys_y
                t, up = t0 + ph * 0.3, True
                while t < min(self.dur, t0 + span):
                    keys_s.append([_f(t), [1, 1 if up else -0.55]])
                    t += 0.13 + (0.0 if up else 0.03)
                    up = not up
                if keys_s:
                    self.tracks[f"layers.{lid}.scale"] = [[0, [1, 1]]] + keys_s
        self.counts["birds"] = f"{self.cap['flocks']} flock(s)"

    def butterflies(self):
        if self.level == "off" or self.light != "day" or self.sky.wind(0) > 2:
            return
        spots = [a for a in self.d.get("flowers", []) if self._in(a["x"], a["y"])]
        spots.sort(key=lambda a: (a.get("kind") != "flowers", -a["s"]))
        cols = [("#ffd23f", "#e8833a"), ("#ffffff", "#f2b13d"), ("#ff9ab8", "#d9542b")]
        made = 0
        for i, a in enumerate(spots[: self.cap["butterflies"]]):
            r = random.Random(41 + i)
            s = a["s"]
            w = max(5.0, 0.06 * s)
            c1, c2 = cols[i % len(cols)]
            art = (f"<ellipse cx='{_f(-w * 0.55)}' cy='{_f(-w * 0.25)}' rx='{_f(w * 0.6)}' ry='{_f(w * 0.45)}' fill='{c1}' stroke='#3a2410' stroke-width='0.8'/>"
                   f"<ellipse cx='{_f(w * 0.55)}' cy='{_f(-w * 0.25)}' rx='{_f(w * 0.6)}' ry='{_f(w * 0.45)}' fill='{c1}' stroke='#3a2410' stroke-width='0.8'/>"
                   f"<ellipse cx='{_f(-w * 0.4)}' cy='{_f(w * 0.3)}' rx='{_f(w * 0.36)}' ry='{_f(w * 0.3)}' fill='{c2}'/>"
                   f"<ellipse cx='{_f(w * 0.4)}' cy='{_f(w * 0.3)}' rx='{_f(w * 0.36)}' ry='{_f(w * 0.3)}' fill='{c2}'/>"
                   f"<rect x='{_f(-w * 0.08)}' y='{_f(-w * 0.55)}' width='{_f(w * 0.16)}' height='{_f(w * 1.1)}' rx='{_f(w * 0.08)}' fill='#3a2410'/>")
            lid = f"live-butterfly-{i}"
            cx, cy = a["x"], a["y"] - 0.5 * s
            R = 0.55 * s
            self._layer({"id": lid, "z": self._z(a["y"], 0.0004), "parallax": 1, "x": _f(cx), "y": _f(cy), "art": art}, cx)
            p1, p2 = r.random() * 6.28, r.random() * 6.28
            kx, ky = [], []
            for t in self._times(0.15):
                kx.append([t, _f(cx + R * math.sin(t * 0.9 + p1) + 0.35 * R * math.sin(t * 2.3 + p2))])
                ky.append([t, _f(cy + 0.45 * R * math.sin(t * 1.3 + p2) - 0.15 * R * abs(math.sin(t * 4.1)))])
            self.tracks[f"layers.{lid}.x"], self.tracks[f"layers.{lid}.y"] = kx, ky
            ks, t, up = [], 0.0, True
            while t <= self.dur:
                ks.append([_f(t), [1 if up else 0.22, 1]])
                t += 0.08
                up = not up
            self.tracks[f"layers.{lid}.scale"] = ks
            made += 1
        if made:
            self.counts["butterflies"] = made

    def petals(self):
        if self.level == "off":
            return
        hz = self.d.get("horizon", 450)
        crowns = [c for c in self.d.get("crowns", []) if self._in(c["x"]) and c["s"] > 14]
        crowns.sort(key=lambda c: (c.get("kind") != "shimul", -c["s"]))
        wind = min(5.0, self.sky.wind(0))
        for i, c in enumerate(crowns[: self.cap["crowns"]]):
            shimul = c.get("kind") == "shimul"
            ground = hz + c["s"] * 1.35
            if ground <= c["y"] + 20:
                continue
            self.script.append({"at": 0, "action": "particles", "preset": "leaves", "space": "world", "prewarm": True,
                                "x": c["x"], "y": c["y"], "emitter": "line", "width": _f(2.2 * c["s"]),
                                "rate": 0.55 if shimul else 0.3, "speed": [25, 55], "direction": 92, "spread": 25,
                                "size": [_f(max(10, 0.09 * c["s"]))], "inkWidth": 1.2, "lifetime": [8, 12], "wind": [_f(18 * wind), 0],
                                "palette": ["#e2432f", "#b8301f", "#f07a5a"] if shimul else ["#7dbb40", "#c9b25a", "#e2bd5e"],
                                "ground": [_f(ground - 0.1 * c["s"]), _f(ground + 0.4 * c["s"])], "onGround": "stop",
                                "z": self._z(ground, 0.0006), "duration": self.dur, "seed": 61 + i})
        if crowns:
            self.counts["petals"] = min(len(crowns), self.cap["crowns"])

    def clouds(self):
        """Cloud shadows sliding over the ground: nested flat ellipses (a soft edge without a gradient,
        blend or clip), low on the ground so they never cross the horizon."""
        if self.level == "off" or self.light not in ("day", "evening") or self.weather in GREY:
            return
        hz = self.d.get("horizon", 450)
        W, H = self.st.d["world"]
        x0, _, x1, _ = self.seen
        wind = max(0.5, min(5.0, self.sky.wind(0)))
        for k in range(2):
            r = random.Random(71 + k)
            y = hz + (H - hz) * r.uniform(0.5, 0.8)
            rx, ry = r.uniform(700, 1100), min(r.uniform(70, 120), (y - hz - 25) / 1.15)
            lid = f"live-cloudshadow-{k}"
            xa = x0 - rx - k * (x1 - x0) * 0.6 - r.uniform(0, 300)
            art = "".join(f"<ellipse cx='0' cy='0' rx='{_f(rx * f)}' ry='{_f(ry * f)}' fill='#1c3a48' opacity='0.34'/>" for f in (1.15, 0.9, 0.65))
            self._layer({"id": lid, "z": Z["cloud"], "parallax": 1, "x": _f(xa), "y": _f(y), "art": art, "opacity": 0.22}, (x0 + x1) / 2)
            self.tracks[f"layers.{lid}.x"] = [[0, _f(xa)], [self.dur, _f(xa + 40 * wind * self.dur)]]
        self.counts["cloud shadows"] = 2

    def shafts(self):
        if self.level == "off" or self.light != "day" or self.weather in GREY:
            return
        src = self.st.d.get("source", {}).get("camera") or {}
        W, H = self.st.d["world"]
        if not src.get("from"):
            return
        fr, lk = src["from"], src["look"]
        a0 = math.degrees(math.atan2(lk[0] - fr[0], -(lk[1] - fr[1])))
        rel = (140 - a0 + 180) % 360 - 180                  # the day sun's azimuth (apps/para page.ts LIGHTS.day)
        if abs(rel) > 100:
            return                                           # the sun behind the camera: no shafts toward it
        f = H / 2 / math.tan(math.radians(src.get("fov", 38)) / 2)
        sx = W / 2 + f * math.tan(math.radians(max(-80, min(80, rel))))
        sx = max(self.seen[0] - 400, min(self.seen[2] + 400, sx))
        hz = self.d.get("horizon", 450)
        r = random.Random(9)
        art = ""
        for k in range(3):                                   # each shaft: eight lengths stacked, fading from the top down
            bx = sx + (k - 1) * r.uniform(260, 420) - math.copysign(500, rel or 1) * 0.6
            tx = sx + (k - 1) * 40
            for f in (1.0, 0.9, 0.8, 0.7, 0.6, 0.5, 0.4, 0.3):
                ex, ey = tx + (bx - tx) * f, -300 + (hz + 560) * f
                art += (f"<polygon points='{_f(tx)},-300 {_f(tx + 50)},-300 {_f(ex + 180 * f)},{_f(ey)} {_f(ex - 120 * f)},{_f(ey)}' "
                        f"fill='#fff6d6' opacity='0.028'/>")
        self._layer({"id": "live-shafts", "z": Z["shaft"], "parallax": 1, "art": art, "opacity": 0.7})
        keys, t = [], 0.0
        after = max(self.start.values()) + 0.5 if self.T is not None else None
        if after is not None:                                # no sunlight through a grey world: after the colour
            keys, t = [[0, 0], [_f(after), 0]], after + 0.8
        while t <= self.dur:
            keys.append([_f(t), _f(0.55 + 0.35 * (0.5 + 0.5 * math.sin(t * 0.7)))])
            t += 1.5
        self.tracks["layers.live-shafts.opacity"] = keys
        self.counts["shafts"] = 3

    # ------------------------------------------------------------------ the reveal
    def reveal_wave(self, scene_layers):
        if self.T is None:
            return
        from PIL import Image, ImageEnhance, ImageOps
        shown = {}
        for l in scene_layers:                              # the plate each pass shows at the start
            for p in ("world", "front", "fg"):
                if l["id"].startswith(p + "-") and l.get("opacity", 1) > 0 and l.get("image"):
                    shown[p] = l
        if not shown:
            return
        W, H = self.st.d["world"]
        x0, y0, x1, y1 = (max(0, self.seen[0]), max(0, self.seen[1]), min(W, self.seen[2]), min(H, self.seen[3]))
        N, T = self.N, self.T
        zs = {"world": Z["mono"], "front": Z["mono_front"], "fg": Z["mono_fg"]}

        def fade(lid, t1):
            keys = [[0, 1 if T <= 0 else 0]]
            if T > 0:
                keys += [[_f(max(0, T - 1 / 24)), 0], [_f(T), 1]]
            self.tracks[f"layers.{lid}.opacity"] = keys + [[_f(t1), 1], [_f(t1 + 0.5), 0]]

        for p, l in shown.items():
            im = Image.open(ASSETS / l["image"]).convert("RGBA")
            k = im.width / W
            im = im.crop(tuple(int(round(v * k)) for v in (x0, y0, x1, y1)))
            # a soft pencil grey, not white: the plate's own values, a little lifted and warmed
            grey = ImageEnhance.Contrast(ImageOps.grayscale(im.convert("RGB"))).enhance(0.85)
            g = grey.point(lambda v: int(40 + v * 0.78))
            mono = Image.merge("RGBA", (g.point(lambda v: min(255, v + 6)), g, g.point(lambda v: max(0, v - 8)), im.getchannel("A")))
            sw = mono.width / N
            for i in range(N):
                a_, b_ = int(round(i * sw)), int(round((i + 1) * sw))
                piece = mono.crop((a_, 0, b_, mono.height))
                if not piece.getchannel("A").getbbox():
                    continue
                lid = f"live-reveal-{p}-{i}"
                self.layers.append({"id": lid, "z": zs[p] + i * 0.001, "parallax": 1, "x": _f(x0 + a_ / k), "y": _f(y0),
                                    "art": (f"<image x='0' y='0' width='{_f((b_ - a_) / k)}' height='{_f(piece.height / k)}' preserveAspectRatio='none' "
                                            f"href='data:image/png;base64,{_png(piece)}'/>"), "opacity": 1 if T <= 0 else 0})
                fade(lid, self.start[i])
        # the sky greys too (behind the plate: it shows only where the plate is sky), back to blue at the end
        self.layers.append({"id": "live-reveal-sky", "z": -98.2, "parallax": 1, "opacity": 1 if T <= 0 else 0,
                            "art": f"<rect x='-400' y='-400' width='{W + 800}' height='{H + 800}' fill='#cfd2d4'/>"})
        fade("live-reveal-sky", max(self.start.values()) - 0.2)
        self.counts["reveal"] = f"at {T:g} s, {N} strips"

    def build(self, scene_layers):
        self.grass()
        if self.level != "off":
            self.water()
            self.fall()
            self.birds()
            self.butterflies()
            self.petals()
            self.clouds()
            self.shafts()
        self.reveal_wave(scene_layers)
        self.layers = [l for l in self.layers if not (l.get("opacity") == 0 and f"layers.{l['id']}.opacity" not in self.tracks)]
        return self.layers, self.tracks, self.script, self.counts
