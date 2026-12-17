#!/usr/bin/env python3
"""Ep05 v2 checks: frame size, motion between close samples in every beat,
no magenta ghost fringe, subtitle lines intact. Plain asserts, no pytest needed."""
import numpy as np
import render_ep05_v2 as r

def diff(a, b):
    return np.abs(np.asarray(a, np.int16) - np.asarray(b, np.int16)).mean()

def main():
    assert (r.W, r.H, r.FPS, r.DUR) == (720, 1280, 24, 54.0)
    assert len(r.ARIF_WALK) == 8 and len(r.PUCHU_WALK) == 4 and len(r.PUCHU_RUN) == 4
    assert len(r.LINES) == 12
    # every 0.5s step across the whole episode must visibly move (no frozen >0.5s)
    prev, worst, worst_t = None, 1e9, None
    for i in range(0, int(r.DUR * 2)):
        fr = r.frame_at(i / 2)
        assert fr.size == (720, 1280)
        if prev is not None:
            d = diff(prev, fr)
            if d < worst: worst, worst_t = d, i / 2
            assert d > 0.35, f"near-frozen 0.5s step ending t={i/2}: mean diff {d:.3f}"
        prev = fr
    print(f"0.5s-step motion ok; smallest mean diff {worst:.3f} at t={worst_t}")
    # magenta ghost check on sampled frames (despilled S5 sprites)
    for tt in [1.5, 4.0, 9.5, 25.2, 35.8, 46.8]:
        rgb = np.asarray(r.frame_at(tt), np.int16)
        magenta = int(((rgb[..., 0] > 180) & (rgb[..., 2] > 180) & (rgb[..., 1] < 110)).sum())
        assert magenta < 400, f"t={tt} magenta ghost px {magenta}"
        print(f"t={tt} magenta px {magenta}")
    print("ALL TESTS PASS")

if __name__ == "__main__":
    main()
