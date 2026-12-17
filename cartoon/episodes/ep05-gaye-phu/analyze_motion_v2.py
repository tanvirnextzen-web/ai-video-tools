#!/usr/bin/env python3
"""Frame-diff motion analysis: % frames with motion + longest near-frozen run.

Decodes at 360x640 gray via ffmpeg pipe. A frame pair counts as MOVING when
mean |diff| > 0.35 (0-255 scale) OR >0.25% of pixels change by >10.
Near-frozen = not moving. Also counts magenta-key ghost pixels (R,B high, G low)
in sampled full-res frames. Usage: analyze_motion_v2.py [file ...]
Default: ep05-gaye-phu-v2.mp4 and v1 ep05-gaye-phu.mp4 for comparison.
"""
import json, subprocess, sys
from pathlib import Path
import numpy as np

OUT = Path(__file__).resolve().parent
W2, H2 = 360, 640

def analyze(path):
    cmd = ["ffmpeg", "-v", "error", "-i", str(path), "-vf", f"scale={W2}:{H2},format=gray",
           "-f", "rawvideo", "-"]
    raw = subprocess.run(cmd, capture_output=True).stdout
    n = len(raw) // (W2 * H2)
    frames = np.frombuffer(raw[:n * W2 * H2], np.uint8).reshape(n, H2, W2).astype(np.int16)
    diffs = np.abs(np.diff(frames, axis=0))
    mean_diff = diffs.mean(axis=(1, 2))
    changed_pct = (diffs > 10).mean(axis=(1, 2)) * 100
    moving = (mean_diff > 0.35) | (changed_pct > 0.25)
    # longest near-frozen run (consecutive non-moving frame pairs)
    longest = cur = 0; longest_end = 0
    for i, m in enumerate(moving):
        cur = 0 if m else cur + 1
        if cur > longest: longest, longest_end = cur, i
    # magenta ghost pixels in 12 sampled full-res frames
    cmd2 = ["ffmpeg", "-v", "error", "-i", str(path), "-vf", "fps=12/54,format=rgb24",
            "-f", "rawvideo", "-"]
    raw2 = subprocess.run(cmd2, capture_output=True).stdout
    m = len(raw2) // (720 * 1280 * 3)
    rgb = np.frombuffer(raw2[:m * 720 * 1280 * 3], np.uint8).reshape(m, 1280, 720, 3).astype(np.int16)
    magenta = ((rgb[..., 0] > 180) & (rgb[..., 2] > 180) & (rgb[..., 1] < 110)).sum(axis=(1, 2))
    return {
        "file": path.name, "frames": int(n),
        "moving_pct": round(float(moving.mean() * 100), 2),
        "mean_abs_diff_avg": round(float(mean_diff.mean()), 3),
        "mean_abs_diff_min": round(float(mean_diff.min()), 3),
        "changed_pct_avg": round(float(changed_pct.mean()), 2),
        "changed_pct_min": round(float(changed_pct.min()), 3),
        "longest_near_frozen_frames": int(longest),
        "longest_near_frozen_sec": round(longest / 24, 3),
        "longest_near_frozen_ends_at_sec": round(longest_end / 24, 2),
        "magenta_ghost_px_max_per_sampled_frame": int(magenta.max()) if m else None,
        "magenta_ghost_px_avg": round(float(magenta.mean()), 1) if m else None,
    }

if __name__ == "__main__":
    files = [Path(a) for a in sys.argv[1:]] or [OUT / "ep05-gaye-phu-v2.mp4", OUT / "ep05-gaye-phu.mp4"]
    results = [analyze(f) for f in files]
    print(json.dumps(results, indent=2))
    (OUT / "motion-report-v2.json").write_text(json.dumps(results, indent=2))
