"""Staging checks on a scene, per frame, from each actor's own pixels.

    python staging_qa.py scene.json [--work DIR] [--margin 1] [--overlap 3] [--json report.json]

Every character is rendered alone (no set, no props, no lighting) on a key green, at half size, through
the animeStudio CLI (`video`), and keyed back to a mask. A character's side drawing (actor `<id>_side`,
for walks, falls and sits) is the same character: it is rendered with its front drawing, one mask. Then,
in every frame:

FAIL (exit 1):
  - edge crop: an actor partly in the frame touches its left, right or top edge (cut by the frame
    edge; the bottom edge is a framing cut and allowed; so is an insert shot's own subject, which the
    <id>.shots.json next to the scene names: an insert is a close-up of its hands or face)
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


def groups(scene):
    """{character: [its actor ids]}: an `<id>_side` actor goes with `<id>`."""
    out = {}
    ids = [a["id"] for a in scene["actors"]]
    for a in ids:
        base = a[:-5] if a.endswith("_side") and a[:-5] in ids else a
        out.setdefault(base, []).append(a)
    return out


def _solo(scene, actor_ids):
    if isinstance(actor_ids, str):
        actor_ids = [actor_ids]
    s = copy.deepcopy(scene)
    s["actors"] = [a for a in s["actors"] if a["id"] in actor_ids]
    mine = lambda ch: any(ch.startswith(f"actors.{i}.") for i in actor_ids)
    s["layers"], s["props"], s["background"] = [], [], "#00ff00"
    s.pop("lighting", None)
    keep = lambda ch: not (ch.startswith("actors.") and not mine(ch)) \
        and not ch.startswith("props.") and not ch.startswith("layers.") and not ch.startswith("lighting.")
    s["tracks"] = {ch: k for ch, k in s.get("tracks", {}).items() if keep(ch)}
    s["script"] = [a for a in s.get("script", []) if a.get("actor") in actor_ids     # not the set's smoke or rain
                   and a.get("action") not in ("grab", "release") and "prop" not in a]
    cam = s.get("camera", {})
    cam["blur"] = 0
    s["tracks"].pop("camera.blur", None)
    return s


def masks(scene_path, actor_id, work, actor_ids=None):
    """The character's mask in every frame, at half size, packed 8 pixels a byte (np.packbits, axis 2)."""
    scene_path = Path(scene_path).resolve()
    scene = json.loads(scene_path.read_text(encoding="utf-8"))
    solo = _solo(scene, actor_ids or [actor_id])
    # half size: enough for edges and overlaps, and four times less to draw and to hold
    w, h = scene["width"] // 2, scene["height"] // 2
    # written next to the scene so its relative character paths still resolve
    tmp = scene_path.with_name(f".staging-{actor_id}.scene.json")
    tmp.write_text(json.dumps(solo, ensure_ascii=False), encoding="utf-8")
    out = Path(work) / f"staging-{actor_id}.mp4"
    try:
        r = subprocess.run(["npx", "tsx", str(CLI), "video", str(tmp), "-o", str(out), "--mute",
                            "--width", str(w), "--height", str(h)],
                           capture_output=True, text=True, errors="replace", shell=sys.platform == "win32",
                           cwd=str(scene_path.parent))
        if r.returncode:
            raise RuntimeError(f"render of {actor_id} failed:\n{r.stdout[-2000:]}\n{r.stderr[-2000:]}")
    finally:
        tmp.unlink(missing_ok=True)
    # read a few frames at a time (never the whole video in memory: low-RAM servers)
    pr = subprocess.Popen(["ffmpeg", "-v", "error", "-i", str(out), "-vf", f"scale={w}:{h}:flags=area",
                           "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    size, packed = w * h * 3, []
    while True:
        buf = pr.stdout.read(size * 24)
        if not buf:
            break
        c = np.frombuffer(buf[: len(buf) // size * size], np.uint8).reshape(-1, h, w, 3).astype(np.int16)
        # not key green: far from (0, 255, 0) (video compression blurs the edge a little)
        d = np.abs(c[..., 0] - KEY[0]) + np.abs(c[..., 1] - KEY[1]) + np.abs(c[..., 2] - KEY[2])
        packed.append(np.packbits(d > 120, axis=2))
    pr.wait()
    return np.concatenate(packed) if packed else np.zeros((0, h, (w + 7) // 8), np.uint8)


class _Unpacked:
    """Frame i of packed masks as a bool array, unpacked on demand."""
    def __init__(self, packed, w):
        self.p, self.w = packed, w

    def __getitem__(self, i):
        return np.unpackbits(self.p[i], axis=1, count=self.w).astype(bool)


def _boxes(packed, w):
    """Each frame's mask bounds (x0, y0, x1, y1) in pixels, inclusive; x0 = -1 for an empty frame."""
    out = np.full((len(packed), 4), -1, np.int32)
    for f in range(len(packed)):
        rows = np.flatnonzero(packed[f].any(axis=1))
        if not len(rows):
            continue
        cols = np.flatnonzero(np.unpackbits(np.bitwise_or.reduce(packed[f], axis=0), count=w))
        out[f] = (cols[0], rows[0], cols[-1], rows[-1])
    return out


def _grow(m, r):
    """The mask grown by r px (a disc), without wrapping round the edges."""
    if r <= 0:
        return m
    hgt, wid = m.shape
    pad = np.pad(m, r)
    g = np.zeros_like(m)
    for dy in range(-r, r + 1):
        for dx in range(-r, r + 1):
            if dx * dx + dy * dy <= r * r:
                g |= pad[r + dy:r + dy + hgt, r + dx:r + dx + wid]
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


def inserts(scene_path, fps, n):
    """{actor: frames mask} of the insert shots in the shots file beside the scene (none if it is not there)."""
    p = Path(scene_path)
    st = p.with_name(p.name.replace(".scene.json", ".shots.json"))
    out = {}
    if not st.exists() or st == p:
        return out
    shots = json.loads(st.read_text(encoding="utf-8")).get("shots")
    if not isinstance(shots, list):
        return out
    shots = sorted(shots, key=lambda s: s["at"])
    for i, s in enumerate(shots):
        if s.get("type") != "insert":
            continue
        t1 = s.get("to", shots[i + 1]["at"] if i + 1 < len(shots) else n / fps)
        f0, f1 = int(round(s["at"] * fps)), int(round(t1 * fps))
        for a in s.get("on", []):
            m = out.setdefault(a, np.zeros(n, bool))
            m[max(f0 - 1, 0):min(f1 + 1, n)] = True          # (a frame each side: the cut's own frame)
    return out


def whips(scene_path, fps, n):
    """Frames where the camera takes the cast past the frame's edge on purpose: a whip pan (a fast swing
    across a cut) and the first half of a pan or tilt (it swings in to find its subject)."""
    p = Path(scene_path)
    st = p.with_name(p.name.replace(".scene.json", ".shots.json"))
    m = np.zeros(n, bool)
    if not st.exists() or st == p:
        return m
    for s in json.loads(st.read_text(encoding="utf-8")).get("shots") or []:
        if s.get("whip"):
            f = int(round(s["at"] * fps))
            m[max(0, f - 6):min(n, f + 6)] = True
        mv = s.get("move") or {}
        if (mv.get("pan") or mv.get("tilt")) and "to" in s:
            f0, f1 = int(round(s["at"] * fps)), int(round((s["at"] + 0.5 * (s["to"] - s["at"])) * fps))
            m[max(0, f0):min(n, f1)] = True
    return m


def check(scene_path, work, margin=1, overlap=3):
    scene = json.loads(Path(scene_path).read_text(encoding="utf-8"))
    fps = scene["fps"]
    G = groups(scene)
    ids = list(G)
    W = scene["width"] // 2
    P = {a: masks(scene_path, a, work, G[a]) for a in ids}
    n = min(len(m) for m in P.values())
    M = {a: _Unpacked(P[a], W) for a in ids}
    B = {a: _boxes(P[a][:n], W) for a in ids}      # per frame (x0, y0, x1, y1), or x0 = -1 when empty
    H = scene["height"] // 2
    fails = []
    ins = inserts(scene_path, fps, n)
    whip = whips(scene_path, fps, n)
    for a in ids:
        bx = B[a]
        on = bx[:, 0] >= 0
        edge = on & ((bx[:, 0] == 0) | (bx[:, 2] == W - 1) | (bx[:, 1] == 0)) & ~whip[:len(bx)]
        if a in ins:
            edge &= ~ins[a][:len(edge)]
        for t0, t1 in _ranges(np.flatnonzero(edge).tolist(), fps):
            fails.append(f"edge crop: {a} cut by the frame edge {t0:.2f}-{t1:.2f} s")
    r = margin + 1
    for i, a in enumerate(ids):
        for b in ids[i + 1:]:
            ba, bb = B[a], B[b]
            near = (ba[:, 0] >= 0) & (bb[:, 0] >= 0) & (ba[:, 0] <= bb[:, 2] + 2 * r) & (bb[:, 0] <= ba[:, 2] + 2 * r) \
                & (ba[:, 1] <= bb[:, 3] + 2 * r) & (bb[:, 1] <= ba[:, 3] + 2 * r)
            bad, worst = [], 0
            for f in np.flatnonzero(near).tolist():
                # only where the two boxes meet (grown by the margin): the rest cannot overlap
                x0 = max(0, max(ba[f, 0], bb[f, 0]) - 2 * r); x1 = min(W, min(ba[f, 2], bb[f, 2]) + 2 * r + 1)
                y0 = max(0, max(ba[f, 1], bb[f, 1]) - 2 * r); y1 = min(H, min(ba[f, 3], bb[f, 3]) + 2 * r + 1)
                ma, mb = M[a][f][y0:y1, x0:x1], M[b][f][y0:y1, x0:x1]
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
