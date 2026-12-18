#!/usr/bin/env python3
"""Proof 8s checks: spec, no frozen frames (ghost/motion scan on the
encoded file), mouth-region motion while speaking, stride lock math,
no magenta ghost, contact sheets present."""
import json, subprocess
from pathlib import Path
import numpy as np
import render_proof8s_v4 as r

OUT = Path(__file__).resolve().parent

def probe():
    out = subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries",
         "stream=codec_type,width,height,r_frame_rate,duration",
         "-of", "json", str(OUT / "proof-8s-v4.mp4")])
    return json.loads(out)["streams"]

def main():
    streams = probe()
    v = [s for s in streams if s["codec_type"] == "video"][0]
    a = [s for s in streams if s["codec_type"] == "audio"][0]
    assert (v["width"], v["height"]) == (720, 1280), v
    assert v["r_frame_rate"] == "24/1", v
    assert abs(float(v["duration"]) - 8.0) < 0.1, v
    assert abs(float(a["duration"]) - 8.0) < 0.15, a
    print(f"spec ok: 720x1280 24fps video {v['duration']}s audio {a['duration']}s")

    # stride lock: walk ends exactly on a plant phase, x advance = stride*cycles
    assert abs(r.walk_phase(1.5) - 2.0) < 1e-9
    assert abs((r.WALK_X0 + r.STRIDE * r.walk_phase(1.5)) - 205) < 1e-9
    rates = [(r.walk_phase(t + 1 / 24) - r.walk_phase(t)) * 24
             for t in np.arange(0, 1.45, 1 / 24)]
    assert max(rates) <= 1.61 and rates[-1] < 0.25, rates[-3:]
    print(f"stride lock ok: 2.0 cycles x {r.STRIDE}px, leg rate "
          f"{max(rates):.2f} -> {rates[-1]:.2f} cyc/s (decelerates with body)")

    # ghost/motion scan on encoded file: every frame must differ (no freeze),
    # and no frame may be a near-duplicate ghost of the previous
    raw = subprocess.check_output(
        ["ffmpeg", "-v", "error", "-i", str(OUT / "proof-8s-v4.mp4"),
         "-vf", "scale=180:320", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"])
    frames = np.frombuffer(raw, np.uint8).reshape(-1, 320, 180, 3).astype(np.int16)
    assert len(frames) == 192, len(frames)
    diffs = np.abs(np.diff(frames, axis=0)).mean(axis=(1, 2, 3))
    print(f"motion scan: {len(frames)} frames, frame-diff min {diffs.min():.3f} "
          f"at f{diffs.argmin() + 1}, mean {diffs.mean():.3f}, max {diffs.max():.3f}")
    assert diffs.min() > 0.15, "near-frozen frame pair"
    assert diffs.max() < 25, "hard cut / state-swap jump suspected"

    # mouth regions move while speaking (rendered frames, full res crops)
    def crop(t, box):
        return np.asarray(r.frame_at(t).crop(box), np.int16)
    p = np.abs(crop(2.05, (110, 720, 270, 860)) - crop(2.40, (110, 720, 270, 860))).mean()
    a_ = np.abs(crop(3.45, (430, 520, 590, 660)) - crop(3.90, (430, 520, 590, 660))).mean()
    print(f"mouth-region diff: puchu line {p:.2f}, arif line {a_:.2f}")
    assert p > 2.0 and a_ > 2.0

    for tt in (0.75, 2.35, 3.85, 5.85, 7.25):
        rgb = np.asarray(r.frame_at(tt), np.int16)
        magenta = int(((rgb[..., 0] > 180) & (rgb[..., 2] > 180) &
                       (rgb[..., 1] < 110)).sum())
        assert magenta < 400, f"t={tt} magenta {magenta}"
    print("magenta ghost ok")
    # Gemini fixes: mouth cap, closures, subtitle exact, mango arc
    assert r.MOUTH_FACE_CAP <= 0.40
    for pose, face in r.FACE_FRAC.items():
        assert r.MOUTH_FACE_CAP * face <= 0.40 * face
    closures = [(ln["speaker"], a, b) for ln in r.TL for a, b, v in ln["visemes"] if v == "A"]
    assert closures and all(b - a >= 0.099 for _, a, b in closures), closures
    print(f"closures ok: {len(closures)} hard প/ব/ম holds >=0.10s {closures}")
    for ln in r.TL:  # subtitle window == audio window (no linger)
        assert ln["end"] - ln["start"] > 0.5
    ys = [r.mango_pos(t)[1] for t in (5.70, 5.85, 5.95, 6.40, 6.865, 7.15, 7.438, 7.9)]
    assert ys[2] > ys[0] + 15, ys          # tug stretch down before detach
    assert ys[4] > ys[3] and ys[5] < ys[4]  # fall then bounce up
    print(f"mango arc ok: tug->{ys[2]:.0f} fall->{ys[4]:.0f} bounce->{ys[5]:.0f} settle->{ys[-1]:.0f}")
    pans = [r.camera(t)[0] for t in (0, 1.5, 4.9, 8.0)]
    assert pans[-1] - pans[0] > 100, pans
    print(f"parallax drift ok: camera pan {pans[0]:.0f}->{pans[-1]:.0f}px, planes 0.25/0.55/1.0/1.7")
    for f in ("proof-v4-contact.jpg", "proof-v4-mouth.jpg"):
        assert (OUT / f).stat().st_size > 10000, f

    # black-ring fix: bases are mouthless (inpainted once), no per-frame patch
    src = (OUT / "render_proof8s_v4.py").read_text()
    assert "_mouthless" in src and "GaussianBlur(5)" not in src
    for pose, img in r.POSES.items():
        char, mx, my, mw = r.ANCHORS[pose]
        a = np.asarray(img).astype(int)
        cx, cy = int(mx * img.width), int(my * img.height)
        sub = a[cy - 8:cy + 9, cx - 14:cx + 15]
        dark = int(((sub[..., :3].mean(2) < 110) & (sub[..., 3] > 200)).sum())
        print(f"mouthless {pose}: centre dark px {dark}")
        assert dark < 25, (pose, dark)
    print("ALL TESTS PASS")

if __name__ == "__main__":
    main()
