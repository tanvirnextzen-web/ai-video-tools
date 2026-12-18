#!/usr/bin/env python3
"""Ep05 v6 checks: Gemini v5 52/100 five-flaw fix + inherited v5 guarantees.

1. Basket background layer: ground-locked (492,GROUND) state=ground at every
   sample, drawn BEFORE first actor (FRAME_ORDER), never hat/head-stack.
2. Mango ID chain: one MANGO_HANG base all shots, radii constant, falls
   staggered 38.75/39.5/40.25, end M1 held + M2/M3 ground.
3. height_shadow scale+fade by height (unit) + airborne shadow present.
4. Leaf anticipation: bent/tugged plant state at 32.3, lifted by 33.0.
5. Outro dissolve: per-frame diff 51.42-52.0 gradual (no snap).
Plus v5: prop continuity 0.25s, locked fan, camera, closures, motion.
"""
import math
import numpy as np
from PIL import Image, ImageDraw
import render_ep05_v6 as r

CUTS = [3, 14, 22, 32, 44]
SPEED_CAP = {"M1": 1050, "M2": 1050, "M3": 1050, "fan": 1, "basket": 1,
             "hand_fan": 650, "leaf": 700}

def props_at(t):
    r.frame_at(t)
    return {p["prop"]: p for p in r.FRAME_PROPS if p["prop"] != "shadow"}

def main():
    prev, prev_t, worst = None, None, {}
    for t in [i * 0.25 for i in range(206)]:          # 0 .. 51.25
        cur = props_at(t)
        assert set(cur) == {"M1", "M2", "M3", "fan", "basket", "hand_fan", "leaf"}, (t, set(cur))
        assert (cur["fan"]["x"], cur["fan"]["y"]) == (r.FAN_X, r.FAN_Y), (t, cur["fan"])
        # 1. basket ground-locked background, drawn before any actor
        b = cur["basket"]
        assert (b["x"], b["y"], b["state"]) == (r.BASKET_X, r.GROUND, "ground"), (t, b)
        assert "basket" in r.FRAME_ORDER and "actor" in r.FRAME_ORDER, (t, r.FRAME_ORDER)
        assert r.FRAME_ORDER.index("basket") < r.FRAME_ORDER.index("actor"), (t, r.FRAME_ORDER)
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
    print("prop continuity + basket bg-layer ok, worst speeds px/s:",
          {k: round(v) for k, v in sorted(worst.items())})

    # 2. mango ID chain: same base/radii in hook, want, try1, try2, try3
    for t in (1.5, 9.5, 18.0, 25.0, 35.0):
        at = props_at(t)
        for mid, (hx, hy, rad) in r.MANGO_HANG.items():
            m = at[mid]
            assert m["state"] == "hanging" and m["scale"] == rad, (t, m)
            assert abs(m["x"] - hx) <= 22 and abs(m["y"] - hy) <= 6, (t, m, hx, hy)
    print("mango unified hang base ok:", r.MANGO_HANG)
    # staggered falls: each detaches while the next still hangs
    at = props_at(39.0)
    assert at["M1"]["state"] == "falling" and at["M2"]["state"] == at["M3"]["state"] == "hanging", at
    at = props_at(39.75)
    assert at["M2"]["state"] == "falling" and at["M3"]["state"] == "hanging", at
    at = props_at(40.5)
    assert at["M3"]["state"] == "falling", at
    print("mango staggered fall ok:", r.MANGO_FALL_T)
    at = props_at(42.5)
    for m in ("M1", "M2", "M3"):
        assert at[m]["state"] == "ground" and at[m]["x"] == r.MANGO_REST[m], (m, at[m])
        assert at[m]["y"] == r.GROUND - 32, (m, at[m])
    at = props_at(50.0)
    assert at["M1"]["state"] == "held" and at["M1"]["scale"] == 44
    assert at["M2"]["state"] == at["M3"]["state"] == "ground"
    assert at["fan"]["state"] == "off" and at["basket"]["state"] == "ground"
    assert at["leaf"]["state"] == "branch" and at["hand_fan"]["state"] == "ground"
    print("mango lifecycle (2 ground + 1 held) + locked set ok")

    # 3. shadow scale+fade by height (unit) + anchored X
    fr = Image.new("RGBA", (720, 1280)); d = ImageDraw.Draw(fr, "RGBA")
    w0, a0 = r.height_shadow(d, 300, r.GROUND, 190, 112)
    w1, a1 = r.height_shadow(d, 300, r.GROUND - 190, 190, 112)
    w2, a2 = r.height_shadow(d, 300, r.GROUND - 380, 190, 112)
    assert w0 > w1 > w2 and a0 > a1 > a2, ((w0, a0), (w1, a1), (w2, a2))
    assert w2 < 0.5 * w0 and a2 < 0.55 * a0
    print(f"height_shadow ok: ground w{w0:.0f}/a{a0} -> +380px w{w2:.0f}/a{a2}")

    # 4. leaf anticipation: bent/tugged, still plant at 32.3; lifted by 33.0
    leaf = props_at(32.3)["leaf"]
    assert leaf["state"] == "plant" and leaf["x"] > 590, leaf
    assert leaf["rot"] < -44, leaf            # bent well past plant -38
    leaf = props_at(33.0)["leaf"]
    assert leaf["x"] <= 285, leaf             # lift completed into flight join
    print("leaf anticipation bend -> lift ok")

    # 5. outro dissolve: gradual per-frame change, no snap 51.42..52.0
    prev_fr, diffs = None, []
    for i in range(int(51.42 * 24), int(52.0 * 24) + 1):
        fr = np.asarray(r.frame_at(i / 24), np.int16)
        if prev_fr is not None:
            diffs.append(float(np.abs(fr - prev_fr).mean()))
        prev_fr = fr
    print("outro dissolve per-frame diffs max", round(max(diffs), 2),
          "mean", round(sum(diffs) / len(diffs), 2))
    assert max(diffs) < 20, diffs

    # camera: no zoom snaps
    dz = max(abs(r.zoom_at((i + 1) / 24) - r.zoom_at(i / 24)) for i in range(1295))
    print("camera max zoom delta/frame", round(dz, 5))
    assert dz < 0.002

    closures = sum(1 for ln in r.v4.TL for i, (a, b, v) in enumerate(ln["visemes"])
                   if v == "A" and i + 1 < len(ln["visemes"]) and b - a >= 0.099)
    assert closures >= 12, closures
    print("hard closures >=0.10s:", closures)

    prev_fr, worst_d = None, 1e9
    for i in range(108):
        fr = r.frame_at(i / 2)
        assert fr.size == (720, 1280)
        if prev_fr is not None:
            dd = np.abs(np.asarray(prev_fr, np.int16) - np.asarray(fr, np.int16)).mean()
            worst_d = min(worst_d, dd)
            assert dd > 0.35, f"near-frozen at t={i/2}: {dd:.3f}"
        prev_fr = fr
    print("0.5s motion ok, smallest diff", round(float(worst_d), 3))
    for tt in [1.5, 9.5, 18.2, 25.2, 28.5, 32.3, 35.8, 39.6, 42.5, 46.8, 50.3, 51.7]:
        rgb = np.asarray(r.frame_at(tt), np.int16)
        magenta = int(((rgb[..., 0] > 180) & (rgb[..., 2] > 180) & (rgb[..., 1] < 110)).sum())
        assert magenta < 400, (tt, magenta)
        print(f"t={tt} magenta px {magenta}")
    print("ALL TESTS PASS")

if __name__ == "__main__":
    main()
