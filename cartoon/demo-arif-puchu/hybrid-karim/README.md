# Hybrid proof: Karim at the tea stall, 8 s (NOT locked, proof only, audio off)

`proof-hybrid.mp4`: the cut-out rig (`../rig-karim`) acting in the locked painted set
`assets-library/backgrounds/bg-cha-dokan-new.png`, on a three.js stage (`apps/stage`).

| Shot | Time | Camera | Action |
|---|---|---|---|
| 1 wide | 0–3.0 s | slow push-in | he spots a customer, waves, "আসেন চাচা, এক কাপ চা খান!" |
| 2 medium | 3.0–5.4 s | slow drift | points at his stall, "গরম গরম চা!" |
| 3 medium close | 5.4–8.0 s | slow push-in | the left hand comes up open, "বসেন, বসেন!" |

## Stage
- Background: one three.js quad, with a fragment shader that adds depth parallax. Far pixels
  move less on a pan and grow less on a push-in. The shader also adds depth of field: blur
  grows with distance from Karim's depth, more in the closer shots.
- The depth map `public/depth.png` is a coarse grey map made by `make_depth.py`, not art.
  It covers sky, ground gradient, stall, counter, benches, trees and the banana plant.
  **The locked background is not changed or split:** `public/bg.png` is a byte-identical copy.
- Character: `make_perf.py` writes `karim-perf.scene.json`; `toon video --transparent`
  renders it to `public/frames/` (1300x1000 PNG with alpha), placed with its feet on the path.
- Contact shadow under the feet, a light warm grade (saturate 1.05, contrast 1.03), vignette.
- Every value is in `stage.json`.

Rebuild (from `cartoon/`, venv python, PYTHONUTF8=1):
```
cp assets-library/backgrounds/bg-cha-dokan-new.png demo-arif-puchu/hybrid-karim/public/bg.png
python demo-arif-puchu/hybrid-karim/make_depth.py
python demo-arif-puchu/hybrid-karim/make_perf.py
npx tsx packages/cli/src/bin.ts video demo-arif-puchu/hybrid-karim/karim-perf.scene.json -o demo-arif-puchu/hybrid-karim/public/frames/ --transparent --mute
cd apps/stage && npx remotion render src/index.ts KarimHybrid ../../demo-arif-puchu/hybrid-karim/proof-hybrid.mp4 --concurrency=4
```
Render time on this PC (Intel Iris Xe, ANGLE): about 30 s for 192 frames.

## Checks (2026-12-24)
- `toon validate karim-perf.scene.json`: PASS.
- `tools/qa/video_qa.py proof-hybrid.mp4 --duration 8 --cuts 3.0 5.4167`: PASS.
  Results: 1280x720, 24 fps, 8.00 s, still frames 1.6 %, no black/white frames, no pops,
  no dwell. The contact sheet is `proof-hybrid-qa.jpg`.
- Looked at frame by frame in the contact sheet and at full size (frames 100, 150).
- Re-rendered after the arm-joint fix (shoulder ball and armpit gussets, elbow outline,
  wrist, the wave now elbow-out with the forearm up): validate PASS, check 0/0,
  video_qa PASS (still 1.6 %). Frames 34, 86, 160 compared before/after at full size.

## Open points
- Needs Tanvir's look, then Gemini's score. Nothing here is locked or posted.
- The depth map is coarse: on bigger camera moves, object edges would stretch. A finer map, or
  real cut layers, would need derived art and Tanvir's lock.
- Karim stands in front of the stall. Behind the counter would need the counter cut out
  as a foreground layer, which is derived art.
