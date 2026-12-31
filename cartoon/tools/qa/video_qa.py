"""Automatic checks on a finished video (the encoded file, not the frames before encoding).

    python video_qa.py video.mp4 [--size 1280x720] [--fps 24] [--duration 8] [--cuts 2.5 5.1]
                       [--dwell 4] [--sheet contact.jpg] [--json report.json]

FAIL (exit 1):
  - wrong size / fps / duration (±0.1 s)
  - black or white frames, very dark or blown-out stretches
  - one-frame pops (a frame that differs sharply from both neighbours, away from a cut)
  - dwell: more than --dwell seconds with no visible change (no action, no camera move)
  - with audio: integrated loudness away from -14 LUFS by more than 2, or clipping peaks
WARN:
  - holds of 0.5 s or more with no visible change (fine for a beat, not for long)
Also writes a contact sheet: 12 frames evenly spaced, plus one frame after each cut.

Checks follow saymi313/cartoon-story-reel lean/check.py (MIT); the dwell rule follows
doorlessai/stickman-video-director's review guide (MIT).
"""
import argparse, json, re, subprocess, sys
from pathlib import Path
import numpy as np

SW, SH = 320, 180       # analysis size (16:9): a talking mouth in a wide shot still shows
STILL_PX = 6             # fewer pixels than this changed visibly (> STILL_DIFF) = nothing moved
STILL_DIFF = 0.06
POP = 0.10               # a frame this different (mean) from both neighbours = a pop


def run(*a, binary=False):
    return subprocess.run(a, capture_output=True, **({} if binary else {"text": True, "errors": "replace"}))


def probe(video):
    out = run("ffprobe", "-v", "error", "-show_entries",
              "stream=codec_type,width,height,r_frame_rate:format=duration", "-of", "json", video).stdout
    j = json.loads(out)
    v = next(s for s in j["streams"] if s["codec_type"] == "video")
    num, den = (int(x) for x in v["r_frame_rate"].split("/"))
    return {"width": v["width"], "height": v["height"], "fps": num / den,
            "duration": float(j["format"]["duration"]),
            "audio": any(s["codec_type"] == "audio" for s in j["streams"])}


def frames(video):
    raw = run("ffmpeg", "-v", "error", "-i", video, "-vf", f"scale={SW}:{SH}:flags=area",
              "-f", "rawvideo", "-pix_fmt", "gray", "-", binary=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, SH, SW).astype(np.float32) / 255


def check(video, size=(1280, 720), fps=24, duration=None, cuts=(), dwell=4.0, end_fade=0.0):
    fails, warns = [], []
    p = probe(video)
    if (p["width"], p["height"]) != tuple(size):
        fails.append(f"size {p['width']}x{p['height']}, expected {size[0]}x{size[1]}")
    if abs(p["fps"] - fps) > 0.01:
        fails.append(f"fps {p['fps']:.3f}, expected {fps}")
    if duration is not None and abs(p["duration"] - duration) > 0.1:
        fails.append(f"duration {p['duration']:.2f} s, expected {duration}")
    F = frames(video)
    n = len(F)
    mean = F.mean(axis=(1, 2))
    ad = np.abs(np.diff(F, axis=0))
    d = ad.mean(axis=(1, 2))
    moved = (ad > STILL_DIFF).sum(axis=(1, 2))
    cutf = [round(c * fps) for c in cuts]
    near_cut = lambda f: any(abs(f - c) <= 1 for c in cutf)
    t = lambda f: f"{f / fps:.2f}s"
    # an episode that closes on an iris / fade ends dark: black is fine in its last end_fade s
    tail = n - round(end_fade * fps) if end_fade else n
    for f in [f for f in np.where(mean < 0.04)[0] if f < tail][:3]:
        fails.append(f"frame {f} ({t(f)}) is black")
    for f in np.where(mean > 0.96)[0][:3]:
        fails.append(f"frame {f} ({t(f)}) is white")
    for f in range(1, len(d)):
        if d[f - 1] > POP and d[f] > POP and not near_cut(f) and not near_cut(f + 1):
            fails.append(f"frame {f} ({t(f)}) pops: differs from both neighbours")
    # stillness runs
    run_len, start = 0, 0
    runs = []
    for f, x in enumerate(moved):
        if x < STILL_PX:
            if run_len == 0:
                start = f
            run_len += 1
        else:
            if run_len:
                runs.append((start, run_len))
            run_len = 0
    if run_len:
        runs.append((start, run_len))
    for s, L in runs:
        secs = (L + 1) / fps
        if secs > dwell:
            fails.append(f"dwell: nothing moves for {secs:.1f} s from {t(s)} (limit {dwell} s)")
        elif secs >= 0.5:
            warns.append(f"hold: nothing moves for {secs:.1f} s from {t(s)}")
    if p["audio"]:
        e = run("ffmpeg", "-hide_banner", "-i", video, "-vn", "-af", "ebur128=peak=true", "-f", "null", "-").stderr
        loud = re.findall(r"I:\s+(-?[\d.]+) LUFS", e)
        peak = re.findall(r"Peak:\s+(-?[\d.]+) dBFS", e)
        if loud and abs(float(loud[-1]) + 14) > 2:
            fails.append(f"loudness {loud[-1]} LUFS, target -14 ±2")
        if peak and float(peak[-1]) > -1.0:
            fails.append(f"true peak {peak[-1]} dBFS, keep under -1")
    stats = {"frames": n, "still_frames_pct": round(float((moved < STILL_PX).mean() * 100), 1) if len(d) else 0,
             "mean_luma": round(float(mean.mean()), 3), **p}
    return fails, warns, stats


def contact(video, path, n_frames, fps, cuts=(), cols=4, tw=320):
    picks = sorted(set([int(i * (n_frames - 1) / 11) for i in range(12)] + [round(c * fps) + 2 for c in cuts]))
    picks = [f for f in picks if f < n_frames]
    sel = "+".join(f"eq(n\\,{f})" for f in picks)
    rows = -(-len(picks) // cols)
    # (no drawtext: ffmpeg's fontconfig is missing on Windows and it crashes; labels via PIL)
    r = run("ffmpeg", "-y", "-v", "error", "-i", video, "-vf", f"select='{sel}',scale={tw}:-2,tile={cols}x{rows}",
            "-frames:v", "1", "-fps_mode", "passthrough", str(path))
    if r.returncode or not Path(path).exists():
        print("  warn: contact sheet failed:", r.stderr[-300:])
        return
    from PIL import Image, ImageDraw
    im = Image.open(path)
    cw, ch = im.width // cols, im.height // rows
    dr = ImageDraw.Draw(im)
    for k, f in enumerate(picks):
        x, y = (k % cols) * cw, (k // cols) * ch
        label = f"{f / fps:.2f}s f{f}"
        dr.rectangle([x + 4, y + 4, x + 8 + 7 * len(label), y + 20], fill=(0, 0, 0))
        dr.text((x + 7, y + 6), label, fill=(255, 255, 255))
    im.save(path, quality=88)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("video")
    ap.add_argument("--size", default="1280x720")
    ap.add_argument("--fps", type=float, default=24)
    ap.add_argument("--duration", type=float)
    ap.add_argument("--cuts", type=float, nargs="*", default=[])
    ap.add_argument("--dwell", type=float, default=4.0)
    ap.add_argument("--end-fade", type=float, default=0.0, help="s at the end that may go black (an iris / fade out)")
    ap.add_argument("--sheet")
    ap.add_argument("--json")
    a = ap.parse_args(argv)
    size = tuple(int(x) for x in a.size.lower().split("x"))
    fails, warns, stats = check(a.video, size, a.fps, a.duration, a.cuts, a.dwell, a.end_fade)
    sheet = a.sheet or str(Path(a.video).with_suffix("")) + "-qa.jpg"
    contact(a.video, sheet, stats["frames"], a.fps, a.cuts)
    print(f"{a.video}: {stats['width']}x{stats['height']} {stats['fps']:g}fps {stats['duration']:.2f}s "
          f"{stats['frames']} frames, still {stats['still_frames_pct']}%, audio {'yes' if stats['audio'] else 'no'}")
    for w in warns[:10]:
        print("  warn:", w)
    for f in fails[:15]:
        print("  FAIL:", f)
    print("VIDEO QA PASSED" if not fails else f"VIDEO QA FAILED ({len(fails)})")
    print("contact sheet:", sheet)
    if a.json:
        Path(a.json).write_text(json.dumps({"fails": fails, "warns": warns, "stats": stats}, indent=1), encoding="utf-8")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
