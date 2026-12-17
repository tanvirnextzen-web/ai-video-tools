#!/usr/bin/env python3
"""v40 scene + smooth camera from v39 (Gemini v39 flaws, validated).

Scene edits: speaking windows get a 0.4s lead-in (mouth closed while
the beat settles; throw line only after stand-up), Puchu clap/wave
shortened to 0.9s then nod, fall get-up starts 41.15s, biscuit jar
and red ball rest in plain sight from frame 0 (no edge pop-in;
ball arcs to Puchu on the throw beat as before). Stone beat (v40
frame-check): thrown in on an arc into the catch, rolls on the ground,
fingers overlay only while held, released by a throw at 21.1 s.
Camera: fc40.txt = one zoompan over the wide render; per-beat fc39
rects joined by 0.75s ease through the union rect (contains both
beats' framing, so nobody half-cuts mid-move) instead of hard jumps.
"""
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))


def scene():
    spec = json.load(open(os.path.join(HERE, "pilot-v39.scene.json")))
    spec["name"] = "pilot-deform-v40"
    for a in spec["actors"]:
        wins = []
        for s, e in a["speaking"]:
            s2 = s + 0.4
            if s == 42.0:  # throw line after stand-up completes
                s2, e = 42.6, 44.6
            wins.append([round(s2, 2), e])
        a["speaking"] = wins
    arif, puchu = spec["actors"]
    for seg in arif["segments"]:
        if seg["motion"] == "fall":
            seg["params"]["duration"] = 2.15  # get-up 41.15 -> 42.0
    segs = []
    for seg in puchu["segments"]:
        if seg["start"] == 18.0:  # clap/wave 3s statue -> 0.9s + nod
            segs.append(dict(seg, end=18.9))
            segs.append(dict(seg, motion="nod", start=18.9))
        else:
            segs.append(seg)
    puchu["segments"] = segs
    # stone release (v40 Gemini/frame-check 21.55s): the stone fell out
    # of a still 'hold_stone' hand -> a throw whose release (0.45s in)
    # lands on attach.to, then talk. Engine validate_release_gesture.
    asegs = []
    for seg in arif["segments"]:
        if seg["motion"] == "hold_stone" and seg["start"] == 21.0:
            asegs.append(dict(seg, motion="throw", start=21.1, end=22.0,
                              params=dict(seg["params"], dir=1)))
            asegs.append(dict(seg, motion="talk", start=22.0))
        elif seg["motion"] == "hold_stone" and seg["end"] == 21.0:
            asegs.append(dict(seg, end=21.1))
        else:
            asegs.append(seg)
    arif["segments"] = asegs
    for f in puchu["face"]:  # second open-mouth laugh hold -> neutral
        if f["expr"] == "laugh" and f["start"] >= 20.0 and f["start"] < 21.0:
            f["expr"] = "neutral"
    for prop in spec["props"]:
        if prop["desc"] == "biscuit-jar":
            prop["visible"] = [0.0, 60.0]
            prop["lifecycle"] = [[0, "resting"]]
            prop["path"] = [[0, 1082, 637], [39.0, 1082, 637],
                            [39.4, 1086, 638], [39.8, 1082, 637],
                            [60.0, 1082, 637]]
            prop["spin"] = [[0, 0], [39.0, 0], [39.4, 2], [39.8, 0],
                            [60.0, 0]]
        if prop["desc"] == "red-ball":
            prop["visible"] = [0.0, 60.0]
            prop["lifecycle"] = [[0, "resting"], [42.2, "trajectory"],
                                 [45.8, "resting"]]
            prop["path"] = [[0, 700, 648], [42.2, 700, 648],
                            [42.55, 790, 575], [43.0, 895, 552],
                            [43.5, 940, 590], [43.9, 970, 646],
                            [44.4, 990, 606], [44.95, 998, 648],
                            [45.8, 1005, 648], [48.0, 1005, 648],
                            [48.5, 1005, 622], [49.0, 1005, 648],
                            [51.0, 1005, 648], [51.5, 1005, 626],
                            [52.0, 1005, 648], [60.0, 1005, 648]]
            prop["spin"] = [[0, 0], [42.2, 0], [43.5, -80],
                            [44.95, 60], [45.8, 110], [60.0, 110]]
        if prop["desc"] == "stone":
            # v40 16.0-17.5s: stone slid in on the ground without
            # turning, then crept up Arif's leg into his hand. Now it is
            # thrown in from off-screen left: rising arc to an apex,
            # falling into the catching hand (catch impact 17.45s).
            # Release = toss toward Puchu, bounce, roll to rest; the
            # engine rolls it by distance ("roll"), no flat-leg hops.
            # catch/release keys sit on the hand (~683,546); the engine
            # handoff blend absorbs what differs on another rig.
            prop["path"] = [[15.55, -95, 470], [16.45, 258, 330],
                            [17.55, 676, 532], [21.55, 678, 535],
                            [21.85, 760, 430], [22.3, 840, 648],
                            [22.55, 856, 624], [22.8, 866, 648],
                            [23.4, 880, 648], [24.4, 884, 648]]
            prop["spin"] = [[0, 0]]
            prop["roll"] = True
            prop["arc_min"] = 0
        if prop["desc"] == "stone-fingers":
            # grip overlay: only while held, never flies with the stone
            prop["grip"] = True
            prop["visible"] = [17.55, 21.55]
            prop["lifecycle"] = [[0, "hidden"], [17.55, "attached"],
                                 [21.55, "hidden"]]
            prop["path"] = [[17.55, 800, 430], [21.55, 805, 430]]
            prop["spin"] = [[0, 0]]
    json.dump(spec, open(os.path.join(HERE, "pilot-v40.scene.json"), "w"),
              ensure_ascii=False, indent=1)
    return spec


def rects():
    fc = open(os.path.join(HERE, "fc39.txt")).read()
    return [(int(w), int(h), int(x), int(y)) for w, h, x, y in
            re.findall(r"crop=(\d+):(\d+):(\d+):(\d+)", fc)]


def _union(a, b):
    x0, y0 = min(a[2], b[2]), min(a[3], b[3])
    x1 = max(a[2] + a[0], b[2] + b[0])
    y1 = max(a[3] + a[1], b[3] + b[1])
    w = min(1280, x1 - x0)
    h = w * 9 // 16
    if h < y1 - y0:
        h = min(720, y1 - y0)
        w = h * 16 // 9
    x = max(0, min(1280 - w, x0 - (w - (x1 - x0)) // 2))
    y = max(0, min(720 - h, y0 - (h - (y1 - y0)) // 2))
    return (w, h, x, y)


def rect_at(t, rs):
    """Camera rect (w,h,x,y) at time t: beat rect, easing through
    the union rect across each 3s boundary (0.75s each side)."""
    i = min(int(t // 3), len(rs) - 1)
    cur = rs[i]
    # ease in from union(prev,cur) over first 0.75s of beat
    if i and t - i * 3 < 0.75:
        u = _union(rs[i - 1], cur)
        q = (t - i * 3) / 0.75
        q = q * q * (3 - 2 * q)
        return tuple(u[k] + (cur[k] - u[k]) * q for k in range(4))
    # ease out to union(cur,next) over last 0.75s of beat
    if i < len(rs) - 1 and (i + 1) * 3 - t < 0.75:
        u = _union(cur, rs[i + 1])
        q = 1 - ((i + 1) * 3 - t) / 0.75
        q = q * q * (3 - 2 * q)
        return tuple(cur[k] + (u[k] - cur[k]) * q for k in range(4))
    return tuple(float(v) for v in cur)


def camera():
    rs = rects()
    # per-beat zoompan (local frame count; one 1440-frame nested
    # expression exceeds ffmpeg's parser), concat = continuous move
    parts = []
    for beat in range(20):
        keys = []
        for lf in range(0, 73, 6):
            w, h, x, y = rect_at(beat * 3 + lf / 24, rs)
            keys.append((lf, 1280.0 / w, x, y))

        def expr(idx, keys=keys):
            e = f"{keys[-1][idx]:.4f}"
            for (f0, *a), (f1, *b) in reversed(list(zip(keys, keys[1:]))):
                va, vb = a[idx - 1], b[idx - 1]
                seg = f"{va:.4f}" if abs(va - vb) < 1e-9 else (
                    f"({va:.4f}+({vb - va:.4f})*(on-{f0})/{f1 - f0})")
                e = f"if(lt(on,{f1}),{seg},{e})"
            return e

        parts.append(
            f"[0:v]trim={beat * 3}:{(beat + 1) * 3},setpts=PTS-STARTPTS,"
            f"zoompan=z='{expr(1)}':x='{expr(2)}':y='{expr(3)}'"
            f":d=1:s=1280x720:fps=24[v{beat}]")
    filt = ";".join(parts) + ";" + "".join(
        f"[v{i}]" for i in range(20)) + "concat=n=20:v=1:a=0[out]"
    open(os.path.join(HERE, "fc40.txt"), "w").write(filt)
    return filt


if __name__ == "__main__":
    scene()
    camera()
    print("wrote pilot-v40.scene.json + fc40.txt")
