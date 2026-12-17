#!/usr/bin/env python3
"""v42 pilot from v41 (57c70a2): stone pop, fall snap, stiff run,
tail clip at 11.667s. Audio OFF, posting paused, no new art.

MOTION SPEC (motion_skills, Tanvir: next clip must use the skills)
- Intent: 60s landscape pilot, one gag chain (run -> stone catch ->
  fall -> ball throw), playful-confident, read muted at phone size.
- Easing family: ease-out cubic-bezier(0.22,1,0.36,1) for entrances
  (240-400ms); hero moves 500-800ms with slight overshoot; exits
  faster ease-in. Synfig channels approximate with smoothstep _s /
  damped _settle overshoot (no bezier solver in the bake).
- Stagger: secondary actor follows primary by 40-70ms, max 5 in a
  group (here 2: Arif leads, Puchu +60ms on run entry/exit).
- Three layers every beat: primary (actor travel / fall / stone
  arc), secondary (shadow, tail/ear lag, squash settle, grip
  overlay), ambient (breathing, blink, background held still).
- Restraint: what stays static is listed per beat in V42-AUDIT.md;
  camera keeps fc40 (gentle union-rect ease, no new chrome).
- Applied: run entry 8.5s anticipation crouch 300ms ease-out then
  accelerate (trapezoid travel + 250ms env ramp), exit 11.7-12.0s
  decelerate into crouch/idle settle; fall 39.0s anticipation
  300ms + accelerating topple 600ms, impact 39.9s overshoot
  squash, get-up 41.5s push-up in-between, standing 42.2s (700ms);
  stone arc-in ease-out (decelerating keys) from offscreen, enters
  the camera crop over ~8 frames instead of popping at 16.5s.

FIXES vs v41 (frame-checked on pilot-deform-v41.mp4 first)
- Stone: v41 crossed the 15-18s camera-crop left edge (x=256) at
  ~390px/s high at the roofline = pop at 16.458-16.5s. v42 keys
  decelerate 547 -> 205px/s, apex lower (y=350), crop entry ~8
  frames of partial stone with its ground shadow leading.
- Fall: topple 400ms -> 600ms accelerating (q^2.2), drawing swap
  39.55 -> 39.80s on the squash beat, impact 39.9s; get-up is a
  700ms push-up in-between 41.5-42.2s (was hard cut at 41.5s).
  Throw/ball shift +0.2s to match; speaking lead-in kept.
- Run: anticipation crouch + settle segments (no front->stride
  snap at 8.667s, no stride->front snap at 12.0s), cadence warp
  +-15% and bob amplitude +-18% in deform_motions (was metronome
  lift), Puchu staggered +60ms.
- Tail clip 11.667s: Puchu's tail tip was cut by Arif's face
  (Arif z=1 in front). Puchu run travel 0.55 -> 0.61 (+18px gap),
  easing back to 0.55 during the 12-15s hop; layer order kept.
Rules kept: hard-cut drawing swaps only, mouth front-only,
arm bones authored inside +-5/6, no code-made art.
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))


def _seg(actor, motion, start):
    return next(s for s in actor["segments"]
                if s["motion"] == motion and s["start"] == start)


def scene():
    spec = json.load(open(os.path.join(HERE, "pilot-v41.scene.json")))
    spec["name"] = "pilot-deform-v42"
    arif, puchu = spec["actors"]

    # --- run entry/exit: anticipation crouch + decelerate settle ---
    point = _seg(arif, "point", 6.0)
    point["end"] = 8.5
    run_a = _seg(arif, "run", 8.66)
    run_a.update(start=8.8, end=11.7)
    crouch_a = _seg(arif, "crouch", 12.0)
    crouch_a["start"] = 11.7  # settle crouch, held into the beat
    arif["segments"].append(
        {"motion": "crouch", "start": 8.5, "end": 8.8,
         "params": {"intensity": 0.92}, "dx_from": 0.0, "dx_to": 0.0})
    arif["segments"].sort(key=lambda s: s["start"])

    sneak = _seg(puchu, "sneak", 6.0)
    sneak["end"] = 8.56  # +60ms stagger behind Arif
    run_p = _seg(puchu, "run", 8.66)
    run_p.update(start=8.86, end=11.76, dx_to=0.61)  # tail gap +18px
    hop = _seg(puchu, "hop", 12.0)
    hop["dx_from"] = 0.61  # eases back to 0.55 while hopping
    puchu["segments"] += [
        {"motion": "crouch", "start": 8.56, "end": 8.86,
         "params": {"intensity": 0.92}, "dx_from": 0.0, "dx_to": 0.0},
        {"motion": "idle", "start": 11.76, "end": 12.0,
         "params": {"intensity": 0.92}, "dx_from": 0.61, "dx_to": 0.61},
    ]
    puchu["segments"].sort(key=lambda s: s["start"])

    # --- fall: 700ms push-up get-up 41.5-42.2, throw after stand ---
    fall = _seg(arif, "fall", 39.0)
    fall["end"] = 42.2
    fall["params"]["duration"] = 2.5  # push-up starts 41.5s
    throw = _seg(arif, "throw", 42.0)
    throw["start"] = 42.2

    for prop in spec["props"]:
        if prop["desc"] == "stone":
            # ease-out arc-in from offscreen: decelerating keys,
            # lower apex, crop-edge entry spread over ~8 frames
            prop["visible"] = [14.8, 60.0]
            prop["lifecycle"] = [[0, "hidden"], [14.8, "trajectory"],
                                 [17.55, "attached"],
                                 [21.55, "trajectory"], [24.4, "resting"]]
            prop["path"] = [[14.8, -350, 520], [15.55, 60, 395],
                            [16.15, 255, 350], [16.65, 430, 385],
                            [17.05, 560, 460], [17.35, 635, 510],
                            [17.55, 676, 532], [21.55, 678, 535],
                            [21.85, 760, 430], [22.3, 840, 648],
                            [22.55, 856, 624], [22.8, 866, 648],
                            [23.4, 880, 648], [24.4, 884, 648]]
        if prop["desc"] == "red-ball":
            # +0.2s with the throw (release offset preserved)
            prop["lifecycle"] = [[0, "resting"], [42.4, "trajectory"],
                                 [46.0, "resting"]]
            prop["path"] = [[t if t < 42.2 else round(t + 0.2, 2), x, y]
                            for t, x, y in prop["path"]]
            prop["spin"] = [[t if t < 42.2 else round(t + 0.2, 2), a]
                            for t, a in prop["spin"]]
    json.dump(spec, open(os.path.join(HERE, "pilot-v42.scene.json"), "w"),
              ensure_ascii=False, indent=1)
    # camera unchanged from fc40 (anti-slop: subject fill already
    # verified, no chrome); fc42 = fc40 so the render names v42
    fc = open(os.path.join(HERE, "fc40.txt")).read()
    open(os.path.join(HERE, "fc42.txt"), "w").write(fc)
    return spec


if __name__ == "__main__":
    scene()
    print("wrote pilot-v42.scene.json + fc42.txt")
