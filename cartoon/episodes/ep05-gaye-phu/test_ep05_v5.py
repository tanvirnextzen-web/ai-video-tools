#!/usr/bin/env python3
"""Ep05 v5 checks: prop state table continuity, locked set, camera, motion.

Samples every 0.25s. Asserts per frame (t<51.5): exactly M1+M2+M3 mangoes,
one fan at locked (140,800), one basket, one hand fan, one leaf; no prop
teleports within a shot (speed caps), shot-cut shifts bounded; mangoes rest
on ground then M1 held in tag with M2/M3 still resting; smooth camera zoom.
"""
import math
import numpy as np
import render_ep05_v5 as r

CUTS = [3, 14, 22, 32, 44]
SPEED_CAP = {"M1": 1050, "M2": 1050, "M3": 1050, "fan": 1, "basket": 700,
             "hand_fan": 650, "leaf": 620}

def props_at(t):
    r.frame_at(t)
    return {p["prop"]: p for p in r.FRAME_PROPS if p["prop"] != "shadow"}

def main():
    prev, prev_t, worst = None, None, {}
    times = [i * 0.25 for i in range(206)]          # 0 .. 51.25
    for t in times:
        cur = props_at(t)
        assert set(cur) == {"M1", "M2", "M3", "fan", "basket", "hand_fan", "leaf"}, (t, set(cur))
        assert (cur["fan"]["x"], cur["fan"]["y"]) == (r.FAN_X, r.FAN_Y), (t, cur["fan"])
        if prev is not None:
            dt = t - prev_t
            cut = any(prev_t < c <= t for c in CUTS)
            for name, p in cur.items():
                q = prev[name]
                dist = math.hypot(p["x"] - q["x"], p["y"] - q["y"])
                if cut:
                    assert dist < 280, f"{name} cut jump {dist:.0f}px at t={t}"
                else:
                    speed = dist / dt
                    worst[name] = max(worst.get(name, 0), speed)
                    assert speed <= SPEED_CAP[name], \
                        f"{name} teleport {speed:.0f}px/s at t={t} {q}->{p}"
                assert abs(p["scale"] - q["scale"]) <= 5, (name, t, q, p)
        prev, prev_t = cur, t
    print("prop continuity ok, worst speeds px/s:",
          {k: round(v) for k, v in sorted(worst.items())})

    # mango lifecycle: hanging -> ground rest -> M1 held, M2/M3 rest in tag
    at = props_at(20.0)
    assert all(at[m]["state"] == "hanging" for m in ("M1", "M2", "M3"))
    at = props_at(42.5)
    for m in ("M1", "M2", "M3"):
        assert at[m]["state"] == "ground" and at[m]["x"] == r.MANGO_REST[m], (m, at[m])
        assert at[m]["y"] == r.GROUND - 32, (m, at[m])
    at = props_at(50.0)
    assert at["M1"]["state"] == "held"
    assert at["M2"]["state"] == at["M3"]["state"] == "ground"
    assert at["fan"]["state"] == "off" and at["basket"]["state"] == "ground"
    assert at["leaf"]["state"] == "branch" and at["hand_fan"]["state"] == "ground"
    print("mango lifecycle + locked set ok")

    # camera: no zoom snaps (max change per frame at 24fps)
    dz = max(abs(r.zoom_at((i + 1) / 24) - r.zoom_at(i / 24)) for i in range(1295))
    print("camera max zoom delta/frame", round(dz, 5))
    assert dz < 0.002

    # inherited v4 guarantees still hold
    closures = sum(1 for ln in r.v4.TL for i, (a, b, v) in enumerate(ln["visemes"])
                   if v == "A" and i + 1 < len(ln["visemes"]) and b - a >= 0.099)
    assert closures >= 12, closures
    print("hard closures >=0.10s:", closures)

    prev_fr, worst_d = None, 1e9
    for i in range(108):
        fr = r.frame_at(i / 2)
        assert fr.size == (720, 1280)
        if prev_fr is not None:
            d = np.abs(np.asarray(prev_fr, np.int16) - np.asarray(fr, np.int16)).mean()
            worst_d = min(worst_d, d)
            assert d > 0.35, f"near-frozen at t={i/2}: {d:.3f}"
        prev_fr = fr
    print("0.5s motion ok, smallest diff", round(float(worst_d), 3))
    for tt in [1.5, 9.5, 18.2, 25.2, 28.5, 35.8, 39.6, 42.5, 46.8, 50.3]:
        rgb = np.asarray(r.frame_at(tt), np.int16)
        magenta = int(((rgb[..., 0] > 180) & (rgb[..., 2] > 180) & (rgb[..., 1] < 110)).sum())
        assert magenta < 400, (tt, magenta)
        print(f"t={tt} magenta px {magenta}")
    print("ALL TESTS PASS")

if __name__ == "__main__":
    main()
