"""The 3D para (apps/para) as staging sets.

A staging's "set" may name a place in Shimulpara instead of a set file:

    "set": "para:cha-dokan"                      # the spot's first named view
    "set": "para:cha-dokan/reverse"              # a named view
    "set": {"para": "uthan", "view": "auto"}     # a fresh camera around the spot (seeded by the scene's file name)
    "set": {"para": "uthan", "view": "auto", "seed": 17}
    "set": {"para": "uthan", "from": [2, -40], "look": [0, -56], "eye": 1.3}   # any camera

Named views are rendered once into assets-library/sets/para-<spot>-<view>.set.json (`tsx apps/para/src/cli.ts
plates`); auto and custom cameras are rendered on first use into assets-library/para/cache/ (a few seconds on
the CPU) and reused after. The plates are PNG (not in git): a missing plate is re-rendered, never copied.
"""
import json
import subprocess
import zlib
from pathlib import Path

from .sets import ASSETS, CARTOON, LIB

PARA = ASSETS / "para"
MAP = PARA / "shimulpara.para.json"
CLI = CARTOON / "apps" / "para" / "src" / "cli.ts"
AUTO_V = 3              # apps/para/src/cli.ts AUTO_V: how auto cameras are chosen (part of the cache name)
SKY = {"day": ("#7cc4ec", "#e2f3fb"), "evening": ("#6f73b4", "#ffb98a"), "grey": ("#97a3b0", "#cfd6dd"),
       "night": ("#121838", "#2f3d72")}


def spots():
    return json.loads(MAP.read_text(encoding="utf-8"))["spots"]


def _run(args):
    """Run the para CLI; returns the set path it printed (SET <path>) or None."""
    npx = "npx.cmd" if __import__("os").name == "nt" else "npx"
    r = subprocess.run([npx, "tsx", str(CLI), *args], cwd=CARTOON, capture_output=True, text=True, encoding="utf-8")
    if r.returncode != 0:
        raise RuntimeError(f"para render failed ({' '.join(args)}):\n{r.stderr[-2000:]}")
    for line in r.stdout.splitlines():
        if line.startswith("SET "):
            return Path(line[4:].strip())
    return None


def code_hash():
    """apps/para/src/cli.ts codeHash: the map and the para code, so a change to the look re-renders old sets."""
    import hashlib
    src = Path(__file__).resolve().parents[2] / "apps" / "para" / "src"
    read = lambda f: open(f, encoding="utf-8", newline="").read()
    text = read(PARA / "shimulpara.para.json") + ",".join(read(src / f) for f in ("kit.ts", "places.ts", "world.ts", "page.ts", "cli.ts"))
    return hashlib.sha1(text.encode("utf-8")).hexdigest()[:12]


def _plates_ok(path):
    st = json.loads(Path(path).read_text(encoding="utf-8"))
    if st.get("source", {}).get("code") != code_hash():
        return False
    return all((ASSETS / l["image"]).exists() for l in st["layers"] if "image" in l)


def is_para(spec):
    return (isinstance(spec, str) and spec.startswith("para:")) or (isinstance(spec, dict) and "para" in spec)


def resolve(spec, seed_from="scene", need=(), span=1350, also=()):
    """A staging "set" value -> the path of a set file (rendering it first if needed). Anything that is
    not a para spec is returned unchanged (a set id or path for sets.load_set). `need`: the marks the cast
    stands on (an auto camera is chosen so all of them fit one wide shot); `span`: how far apart (plate px)
    they may stand for that (narrower for a vertical frame); `also`: marks the beats point or look at (in view)."""
    if not is_para(spec):
        return spec
    if isinstance(spec, str):
        spot, _, view = spec[len("para:"):].partition("/")
        spec = {"para": spot, "view": view or None}
    spot = spec["para"]
    all_spots = spots()
    if spot not in all_spots:
        raise KeyError(f"para has no spot {spot!r}; spots: {sorted(all_spots)}")
    view = spec.get("view")
    if "from" in spec:
        args = ["view", "--spot", spot, "--from", ",".join(map(str, spec["from"])), "--look", ",".join(map(str, spec["look"]))]
        for k in ("eye", "fov", "horizon"):
            if k in spec:
                args += [f"--{k}", str(spec[k])]
        return _run(args)
    if view == "auto":
        seed = spec.get("seed", zlib.crc32(f"{seed_from}/{spot}".encode()) % 100000)
        need = sorted(set(need))
        tag = f"-{zlib.crc32(','.join(need).encode()):08x}" if need else ""
        tag += f"-s{span}" if span != 1350 else ""
        also = sorted(set(also) - set(need))
        tag += f"-a{zlib.crc32(','.join(also).encode()):08x}" if also else ""
        path = PARA / "cache" / f"para-{spot}-auto{AUTO_V}-{seed}{tag}.set.json"
        if path.exists() and _plates_ok(path):
            return path
        return _run(["auto", "--spot", spot, "--seed", str(seed)] + (["--need", ",".join(need)] if need else [])
                    + (["--span", str(span)] if span != 1350 else []) + (["--also", ",".join(also)] if also else []))
    views = all_spots[spot]["views"]
    view = view or next(iter(views))
    if view not in views:
        raise KeyError(f"para spot {spot} has no view {view!r}; views: {sorted(views)} or auto")
    path = LIB / f"para-{spot}-{view}.set.json"
    if not path.exists() or not _plates_ok(path):
        _run(["plates", "--spot", spot, "--view", view])
    return path


def look(set_path, light="day", out=None, scale=0.4):
    """A quick look at a para set: its sky, plate layers for one light, and the marks (pink: stand, blue: props)."""
    from PIL import Image, ImageDraw
    st = json.loads(Path(set_path).read_text(encoding="utf-8"))
    W, H = st["world"]
    hz = st["floor"]["horizon"]
    top, low = [tuple(int(c[i:i + 2], 16) for i in (1, 3, 5)) for c in SKY[light]]
    im = Image.new("RGB", (W, H), low)
    d = ImageDraw.Draw(im)
    for y in range(int(hz)):
        t = y / hz
        d.line([(0, y), (W, y)], fill=tuple(int(a + (b - a) * t) for a, b in zip(top, low)))
    for l in st["layers"]:
        if "image" in l and l["id"].endswith("-" + light):
            p = Image.open(ASSETS / l["image"]).convert("RGBA")
            if p.size != (W, H):
                p = p.resize((W, H))
            im.paste(p, (0, 0), p)
    for n, m in st["marks"].items():
        c = (255, 43, 214) if m.get("shadow", True) else (0, 170, 255)
        d.ellipse([m["x"] - 10, m["y"] - 10, m["x"] + 10, m["y"] + 10], fill=c, outline=(0, 0, 0))
        d.text((m["x"] + 14, m["y"] - 24), n, fill=(0, 0, 0))
    im = im.resize((int(W * scale), int(H * scale)), Image.LANCZOS)
    out = Path(out or CARTOON.parent / ".scratch" / "para" / f"{st['id']}-{light}.jpg")
    out.parent.mkdir(parents=True, exist_ok=True)
    im.save(out, quality=88)
    return out
