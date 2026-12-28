"""Staging checks on a scene, per frame, from each actor's own pixels.

    python staging_qa.py scene.json [--work DIR] [--margin 1] [--overlap 3] [--json report.json]

Every actor is rendered alone (no set, no props, no lighting) on a key green, through the animeStudio
CLI (`video`), and keyed back to a mask. Then, in every frame:

FAIL (exit 1):
  - edge crop: an actor partly in the frame touches its left, right or top edge (cut by the frame
    edge; the bottom edge is a framing cut and allowed)
  - overlap: two actors' pixels overlap (a hand over a neighbour, a body in front of a body), more
    than --overlap pixels after growing each mask by --margin px
Prints each problem as a time range, per actor or pair.

The CLI must be runnable as `npx tsx <repo>/cartoon/packages/cli/src/bin.ts` (found from this file).
"""
import argparse, copy, json, subprocess, sys
from pathlib import Path
import numpy as np

CLI = Path(__file__).resolve().parents[2] / "packages/cli/src/bin.ts"
KEY = (0, 255, 0)


def _solo(scene, actor_id):
    s = copy.deepcopy(scene)
    s["actors"] = [a for a in s["actors"] if a["id"] == actor_id]
    s["layers"], s["props"], s["background"] = [], [], "#00ff00"
    s.pop("lighting", None)
    keep = lambda ch: not (ch.startswith("actors.") and not ch.startswith(f"actors.{actor_id}.")) \
        and not ch.startswith("props.") and not ch.startswith("layers.") and not ch.startswith("lighting.")
    s["tracks"] = {ch: k for ch, k in s.get("tracks", {}).items() if keep(ch)}
    s["script"] = [a for a in s.get("script", []) if a.get("actor") == actor_id      # not the set's smoke or rain
                   and a.get("action") not in ("grab", "release") and "prop" not in a]
    cam = s.get("camera", {})
    cam["blur"] = 0
    s["tracks"].pop("camera.blur", None)
    return s


def masks(scene_path, actor_id, work):
    scene_path = Path(scene_path).resolve()
    scene = json.loads(scene_path.read_text(encoding="utf-8"))
    solo = _solo(scene, actor_id)
    # written next to the scene so its relative character paths still resolve
    tmp = scene_path.with_name(f".staging-{actor_id}.scene.json")
    tmp.write_text(json.dumps(solo, ensure_ascii=False), encoding="utf-8")
    out = Path(work) / f"staging-{actor_id}.mp4"
    try:
        r = subprocess.run(["npx", "tsx", str(CLI), "video", str(tmp), "-o", str(out), "--mute"],
                           capture_output=True, text=True, errors="replace", shell=sys.platform == "win32",
                           cwd=str(scene_path.parent))
        if r.returncode:
            raise RuntimeError(f"render of {actor_id} failed:\n{r.stdout[-2000:]}\n{r.stderr[-2000:]}")
    finally:
        tmp.unlink(missing_ok=True)
    # half size: enough for edges and overlaps, and four times less memory
    w, h = scene["width"] // 2, scene["height"] // 2
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(out), "-vf", f"scale={w}:{h}:flags=area",
                          "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
    fr = np.frombuffer(raw, np.uint8).reshape(-1, h, w, 3)
    out_m = np.zeros(fr.shape[:3], bool)
    for i in range(0, len(fr), 48):
        c = fr[i:i + 48].astype(np.int16)
        # not key green: far from (0, 255, 0) (video compression blurs the edge a little)
        d = np.abs(c[..., 0] - KEY[0]) + np.abs(c[..., 1] - KEY[1]) + np.abs(c[..., 2] - KEY[2])
        out_m[i:i + 48] = d > 120
    return out_m


def _grow(m, r):
    if r <= 0:
        return m
    g = m.copy()
    for dy in range(-r, r + 1):
        for dx in range(-r, r + 1):
            if dx * dx + dy * dy <= r * r:
                g |= np.roll(np.roll(m, dy, 0), dx, 1)
    return g


def _ranges(frames, fps):
    out, start, prev = [], None, None
    for f in frames:
        if start is None:
            start = prev = f
        elif f == prev + 1:
            prev = f
        else:
            out.append((start / fps, (prev + 1) / fps)); start = prev = f
    if start is not None:
        out.append((start / fps, (prev + 1) / fps))
    return out


def check(scene_path, work, margin=1, overlap=3):
    scene = json.loads(Path(scene_path).read_text(encoding="utf-8"))
    fps = scene["fps"]
    ids = [a["id"] for a in scene["actors"]]
    M = {a: masks(scene_path, a, work) for a in ids}
    n = min(len(m) for m in M.values())
    fails = []
    for a in ids:
        bad = []
        for f in range(n):
            m = M[a][f]
            if not m.any():
                continue
            edge = m[:, 0].any() or m[:, -1].any() or m[0, :].any()
            if edge:
                bad.append(f)
        for t0, t1 in _ranges(bad, fps):
            fails.append(f"edge crop: {a} cut by the frame edge {t0:.2f}-{t1:.2f} s")
    for i, a in enumerate(ids):
        for b in ids[i + 1:]:
            bad, worst = [], 0
            for f in range(n):
                ma, mb = M[a][f], M[b][f]
                if not (ma.any() and mb.any()):
                    continue
                k = int((_grow(ma, margin) & _grow(mb, margin)).sum())
                if k > overlap:
                    bad.append(f); worst = max(worst, k)
            for t0, t1 in _ranges(bad, fps):
                fails.append(f"overlap: {a} and {b} {t0:.2f}-{t1:.2f} s (up to {worst} px)")
    return fails, n


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("scene")
    ap.add_argument("--work", default=None, help="where the mask videos go (default: next to the scene)")
    ap.add_argument("--margin", type=int, default=1)
    ap.add_argument("--overlap", type=int, default=3)
    ap.add_argument("--json")
    a = ap.parse_args(argv)
    work = Path(a.work or Path(a.scene).resolve().parent)
    work.mkdir(parents=True, exist_ok=True)
    fails, n = check(a.scene, work, a.margin, a.overlap)
    for f in fails:
        print("FAIL", f)
    print(f"{a.scene}: {n} frames, {len(fails)} problem(s)")
    print("STAGING QA PASSED" if not fails else "STAGING QA FAILED")
    if a.json:
        Path(a.json).write_text(json.dumps({"frames": n, "fails": fails}, indent=1), encoding="utf-8")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
