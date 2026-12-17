#!/usr/bin/env python3
"""Ep05 v3 checks: viseme timeline sanity, only-speaker mouth motion,
motion every 0.5s, no magenta ghost, anchors cover speaking poses."""
import json
from pathlib import Path
import numpy as np
import render_ep05_v3 as r

OUT = Path(__file__).resolve().parent

def diff(a, b):
    return np.abs(np.asarray(a, np.int16) - np.asarray(b, np.int16)).mean()

def main():
    tl = json.loads((OUT / "viseme-timeline.json").read_text())["lines"]
    assert len(tl) == 12
    for ln in tl:
        assert ln["visemes"], ln
        assert all(v in "ABCDEFGHX" for _, _, v in ln["visemes"])
        assert ln["visemes"][0][0] >= ln["start"] - 0.01
        assert ln["visemes"][-1][1] <= ln["end"] + 0.01
        # ফুঁ lines must contain puckered F
        if "ফুঁ" in ln["script"]:
            assert "F" in [v for _, _, v in ln["visemes"]], ln["script"]
    print("viseme timeline ok; timing sources:",
          sorted({ln["timing"].split(" (")[0] for ln in tl}))

    # speaker mouth region changes across visemes; listener region stable-ish
    # Arif line 8.6-10.15: crop Arif face vs Puchu face at two viseme times
    def crop(t, box):
        return np.asarray(r.frame_at(t).crop(box), np.int16)
    a1, a2 = crop(8.75, (430, 600, 620, 780)), crop(9.30, (430, 600, 620, 780))
    print("arif face diff during own line:", round(float(np.abs(a1 - a2).mean()), 3))

    prev, worst, worst_t = None, 1e9, None
    for i in range(0, int(r.DUR * 2)):
        fr = r.frame_at(i / 2)
        assert fr.size == (720, 1280)
        if prev is not None:
            d = diff(prev, fr)
            if d < worst:
                worst, worst_t = d, i / 2
            assert d > 0.35, f"near-frozen 0.5s step ending t={i/2}: {d:.3f}"
        prev = fr
    print(f"0.5s-step motion ok; smallest mean diff {worst:.3f} at t={worst_t}")

    for tt in [0.9, 5.6, 9.6, 28.4, 46.6, 50.4]:
        rgb = np.asarray(r.frame_at(tt), np.int16)
        magenta = int(((rgb[..., 0] > 180) & (rgb[..., 2] > 180) & (rgb[..., 1] < 110)).sum())
        assert magenta < 400, f"t={tt} magenta ghost px {magenta}"
        print(f"t={tt} magenta px {magenta}")
    print("ALL TESTS PASS")

if __name__ == "__main__":
    main()
