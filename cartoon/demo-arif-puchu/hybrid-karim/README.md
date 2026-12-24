# Hybrid proof: Karim at the tea stall, 8 s (NOT locked, proof only, audio off)

`proof-hybrid.mp4`: the cut-out rig (`../rig-karim`) acting in the locked painted set
`assets-library/backgrounds/bg-cha-dokan-new.png`, on a three.js stage (`apps/stage`).

| Shot | Time | Camera | Action |
|---|---|---|---|
| 1 wide | 0–3.0 s | slow push-in, +3 % on "আসেন" | he spots a customer, waves, "আসেন চাচা, এক কাপ চা খান!" |
| 2 medium | 3.0–5.4 s | slow drift, +4 % on "গরম" | points at his stall, "গরম গরম চা!" |
| 3 medium close | 5.4–8.0 s | slow push-in, +5 % on "বসেন" | the left hand comes up open, "বসেন, বসেন!" |

## Acting (`make_perf.py`)
Two layers on one clock:
- Acted keys: every move starts with a 2–3 frame pull the other way (anticipation), leaves fast
  and lands slow (cubic ease-out), overshoots a little and settles (`backOut`); the forearm
  follows its upper arm 2–3 frames late, the head leads the arms; blinks on the turns.
- A bus computed from the acted poses as the engine samples them: breathing (the body 0.4 %
  taller at 0.33 Hz, the head a beat later), weight (the body leans up to ~0.8° away from a raised
  arm, that shoulder lifts 3.5 px), the gamchha (a damped spring hung from his shoulder, ±1.9°:
  it lags the lean and is kicked by the left shoulder rolling under it), and the contact shadow
  (`public/motion.json`: it breathes and slides towards his lean). The rig's own idle behaviours
  (breathe, sway, random blink) are off here; this bus replaces them.

## Stage
- Background: one three.js quad, with a fragment shader that adds depth parallax. Far pixels
  move less on a pan and grow less on a push-in. The shader also adds depth of field: blur
  grows with distance from Karim's depth, more in the closer shots.
- The depth map `public/depth.png` is a coarse grey map made by `make_depth.py`, not art.
  It covers sky, ground gradient, stall, counter, benches, trees and the banana plant.
  **The locked background is not changed or split:** `public/bg.png` is a byte-identical copy.
- Character: `make_perf.py` writes `karim-perf.scene.json`; `toon video --transparent`
  renders it to `public/frames/` (1300x1000 PNG with alpha), placed with its feet on the path.
- Ground contact: a soft wide shadow and a dark tight one right under the feet, both following
  `public/motion.json`. A light warm grade (saturate 1.05, contrast 1.03), vignette.
- Camera: each shot's move is a cubic ease-in-out; beat push-ins ease out over 14–20 frames
  and stay; a slow drift (3 px, 0.4 % zoom, two sines) keeps a held shot alive.
- Every value is in `stage.json`.

Rebuild (from `cartoon/`, venv python, PYTHONUTF8=1):
```
cp assets-library/backgrounds/bg-cha-dokan-new.png demo-arif-puchu/hybrid-karim/public/bg.png
python demo-arif-puchu/hybrid-karim/make_depth.py
python demo-arif-puchu/hybrid-karim/make_perf.py
npx tsx packages/cli/src/bin.ts video demo-arif-puchu/hybrid-karim/karim-perf.scene.json -o demo-arif-puchu/hybrid-karim/public/frames/ --transparent --mute
cd apps/stage && npx remotion render src/index.ts KarimHybrid ../../demo-arif-puchu/hybrid-karim/proof-hybrid.mp4 --concurrency=4
```
Render time on this PC (Intel Iris Xe, ANGLE): character frames 18 s (93 ms/frame), stage
2 min 40 s for 192 frames (the first render after a stage code change re-bundles).

## Checks (2026-12-24)
- `toon validate karim-perf.scene.json`: PASS.
- `tools/qa/video_qa.py proof-hybrid.mp4 --duration 8 --cuts 3.0 5.4167`: PASS.
  Results: 1280x720, 24 fps, 8.00 s, still frames 1.6 %, no black/white frames, no pops,
  no dwell. The contact sheet is `proof-hybrid-qa.jpg`.
- Looked at frame by frame in the contact sheet and at full size (frames 100, 150).
- Re-rendered after the arm-joint fix (shoulder ball and armpit gussets, elbow outline,
  wrist, the wave now elbow-out with the forearm up): validate PASS, check 0/0,
  video_qa PASS (still 1.6 %). Frames 34, 86, 160 compared before/after at full size.

- P0/P1 pass (anticipation, ease, overshoot, breathing, weight, gamchha spring, contact shadow,
  camera beats; rig joints redone, see ../rig-karim/README.md): validate PASS, check 0/0,
  video_qa PASS (still 4.2 %: single frames, no hold of 0.5 s or more). Frames 22, 31, 50, 74,
  80, 84, 100, 140, 150, 165, 170 looked at full size.

## Open points
- Not in this rig, so not in this proof: the gamchha swings as one stiff piece (a 2-node cloth
  needs a bent drawing per frame or a mesh); the lungi has no pleats that lag, and the body is
  one piece from the shoulders to the feet, so no hip, knee or ankle settle.
- Needs Tanvir's look, then Gemini's score. Nothing here is locked or posted.
- The depth map is coarse: on bigger camera moves, object edges would stretch. A finer map, or
  real cut layers, would need derived art and Tanvir's lock.
- Karim stands in front of the stall. Behind the counter would need the counter cut out
  as a foreground layer, which is derived art.
