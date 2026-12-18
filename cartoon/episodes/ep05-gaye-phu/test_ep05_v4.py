#!/usr/bin/env python3
"""Ep05 v4 checks: closures, speech bounds, mouth cap, motion, ghost."""
import numpy as np
import render_ep05_v4 as r

def main():
    assert len(r.TL) == 12
    closures = 0
    for ln in r.TL:
        assert ln["speech_start"] >= ln["start"] - 0.01
        assert ln["speech_end"] <= ln["end"] + 0.01
        for i, (a, b, v) in enumerate(ln["visemes"]):
            if v == "A" and i + 1 < len(ln["visemes"]):
                assert b - a >= 0.099, (ln["script"], a, b)
                closures += 1
    print("hard closures >=0.10s:", closures)
    assert r.MOUTH_FACE <= 0.40 and r.REST_FACE < r.MOUTH_FACE
    # mouthless bases: centre of mouth region not dark (no baked mouth/ring)
    for name in ("arif-idle", "puchu-idle", "puchu-happy"):
        img = r.v2.EXPR[name]
        _, mx, my, *_ = r.ANCHORS[name]
        a = np.asarray(img).astype(int)
        cx, cy = int(mx * img.width), int(my * img.height)
        patch = a[cy - 3:cy + 3, cx - 3:cx + 3, :3]
        print(name, "mouthless centre mean", round(float(patch.mean()), 1))
        assert patch.mean() > 90
    prev, worst = None, 1e9
    for i in range(int(r.DUR * 2)):
        fr = r.frame_at(i / 2)
        assert fr.size == (720, 1280)
        if prev is not None:
            d = np.abs(np.asarray(prev, np.int16) - np.asarray(fr, np.int16)).mean()
            worst = min(worst, d)
            assert d > 0.35, f"near-frozen at t={i/2}: {d:.3f}"
        prev = fr
    print("0.5s motion ok, smallest diff", round(float(worst), 3))
    for tt in [0.9, 5.6, 9.6, 28.4, 39.6, 46.6, 50.4]:
        rgb = np.asarray(r.frame_at(tt), np.int16)
        magenta = int(((rgb[..., 0] > 180) & (rgb[..., 2] > 180) & (rgb[..., 1] < 110)).sum())
        assert magenta < 400, (tt, magenta)
        print(f"t={tt} magenta px {magenta}")
    print("ALL TESTS PASS")

if __name__ == "__main__":
    main()
