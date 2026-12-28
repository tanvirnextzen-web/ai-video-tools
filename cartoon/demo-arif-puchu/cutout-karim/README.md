# Karim Chacha — cut-out proof from the LOCKED front sheet (NOT locked, proof only)

Question (Tanvir 2026-12-22): can Karim have the sheet's own smooth, painted look?
Route B: no redraw — `assets-library/characters/karim-chacha-front.png` (382x745) is cut
into rig pieces and imported with `toon import` (layered SVG, embedded PNGs).

## Files
- `proof.mp4` 4 s, 1280x720 24fps: breathing + sway, a blink, he raises his free arm
  and waves three times while he calls "আসেন চাচা, এক কাপ চা খান!" (lip cues, audio off),
  lowers the arm. `contact.jpg` 12 frames.
- `build_cutout.py` cuts the sheet → `parts/*.png` + `karim-cut.svg` (bone/part/switch layers).
- `karim-cut.toon.json` (`toon import karim-cut.svg`). `proof.scene.json` was written by
  `make_proof.py`, removed in the 2026-12-28 cleanup with the vector cast it used (git history).
  Superseded by `rig-karim`.

Rebuild: `python build_cutout.py && npx tsx ../../packages/cli/src/bin.ts import karim-cut.svg --name karimCut -o karim-cut.toon.json`
(PYTHONUTF8=1, cartoon/.venv python).

## What is the sheet and what is derived
- From the sheet, untouched pixels: the whole body, face, hair, gamchha, lungi, the arm
  (sleeve + upper arm, forearm + hand cut at the elbow).
- Derived (made here, need Tanvir's lock before any real use):
  - closed eyelids: the skin around each eye blended over it plus a lid line;
  - three open mouths (B/C/D) under the moustache: dark opening, teeth, tongue, lower lip;
  - the torso's outline along the sleeve cut and the upper arm's inner outline;
  - the elbow cap (skin disc with a rim under the forearm).

## Checks
- `toon validate` both files: PASS. `toon check` every frame: 0 errors, 0 warnings.
- `toon debug`: one error, `invalid-number` (NaN/Infinity) on every frame. It is a false
  alarm: the letters "NaN" appear inside the base64 text of the embedded `base.png`; the
  frame's numbers have none (checked on an SVG frame with the image data stripped).
  The checker should skip `data:` URIs (engine gap).
- Render: 96 frames in 7.3 s (76 ms/frame) on this PC: ~8x faster than the vector Karim
  (500–700 ms/frame).
- Own frame check: the rest pose is pixel-identical to the sheet; no ghost arm,
  no loose lines after three fixes (soft-edge ghost, the shirt's side outline and the hem
  tip had travelled with the arm).

## Honest gaps (what one flat sheet cannot give)
- Shoulder: the sleeve is cut from the shirt, so a raised arm opens a sharp wedge at the
  shoulder seam. A real cut-out needs a drawn shoulder/sleeve piece that overlaps the torso.
- Forearm's inner edge mid-swing has no crisp line (it shared that line with the shirt).
- The hand is the sheet's relaxed hand; waving shows it edge-on, not an open palm.
  An open-palm hand (and pointing, holding a kettle/glass) must be drawn.
- One view only. Turning means separate front/left/right/back rigs swapped on a cut;
  no smooth 3D turn as in the vector engine. The back and side sheets exist but each
  would need the same cutting, and the side sheet's far arm is hidden.
- The mouths/eyelids are mine (derived), not the sheet artist's; jaw does not drop.
- Only one arm and no legs/head as separate parts: no walk, no sit, no head turn yet.
  Each needs layers: head (+neck), both arms in 3 pieces, legs under the lungi,
  hidden areas painted (the shirt under the arm, the neck under the head).
- 382x745 source: fine for wide/medium at 720p (drawn ~0.8x), soft in close-ups.
- Not locked, the sheet not changed or replaced, not posted.

## Verdict for the route
The look and feel is exactly the sheet, and renders are 8x faster. To animate a full
episode, the sheet artist (Gemini, same chat as the sheets) has to deliver a layered version
of each view, with the hidden areas painted and the extra hands and mouths.
`build_cutout.py`'s cuts show which layers that set needs.
