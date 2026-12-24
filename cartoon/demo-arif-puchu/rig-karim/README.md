# Karim Chacha front cut-out rig v2 (NOT locked, proof only)

The locked front sheet (`assets-library/characters/karim-chacha-front.png`, 382x745) plus
the Gemini layer candidates (`assets-library/candidates/karim-layers/`, see `../../assets-library/candidates/REVIEW-ALL.md`).

## What comes from where
| Piece | Source |
|---|---|
| head (hair, ears, face, eyes, closed smile), moustache, gamchha, both arms (sleeve + upper arm, forearm, relaxed hand) | the locked sheet's own pixels, cut |
| body (torso with shoulders, neck, lungi, feet) | Gemini `01-body-v2` (an edit of the sheet: lines up at shift 0) |
| mouths slight / open / wide / o / smile | Gemini `04-face`, placed under the sheet's moustache |
| eyelids half / closed | Gemini `04-face`, cropped to the lids (the sheet's brows stay) |
| hands open / point / fist / grip / glass, both sides | Gemini `03-hands` |
| his left sleeve's inner side and seam (under the gamchha) | his right sleeve, mirrored (hidden at rest under the gamchha) |
| neck skin under the jaw, the forearm's elbow disc, the armpit gussets, the elbow outline | painted here (hidden at rest) |

Gemini pieces are placed by template matching on the sheet (`tools/layers/register.py`) and
their skin is matched to the sheet's (`tools/layers/rigkit.py`). Mouth scores 0.67, eyes
0.72, hands 0.83 / 0.80 (normalised cross-correlation of line drawings).

## Rig
Bones: body, head (neck pivot), armU/armL/hand for each side.
Switch parts: `mouth` (rest, slight, open, wide, o, smile, mapped from visemes A–H, X),
`eyes` (open, half, closed: blink behaviour), `hand_R` / `hand_L` (relaxed, open, point,
fist, grip, glass), `elbow_R` / `elbow_L` (off, on).
Draw order: armpit gussets, body, his left arm, gamchha, his right arm, gamchha tip, head.

Arm joints (sheet px; the arm pieces are cut at 2x with soft cut edges):
- Shoulder at (78, 248) / (303, 248), level with the torso's shoulder line. A ball of sleeve
  (radius 14) turns in place round it; the arm's cut runs along the sleeve's own seam line, so
  a raised sleeve keeps that line. The painted body is sleeveless, so a raised arm used to leave
  a wedge at the armpit: a thin triangle of shirt on each upper arm, drawn behind the body
  (hidden at rest), becomes the raised sleeve's underside, outlined, from the hem to the torso.
- Elbow halfway down the bare arm (y 405, at the arm's middle). The upper arm ends round over
  a skin disc on the forearm. `elbow_*` = `on` draws the round end's outline; the scenes set it
  from the bend (`rigkit.bend_switch`, on past 12°), so the rest pose stays the sheet's pixels.
- Wrist: the Gemini hands' rounded wrist stubs are cut back to full width and fade in over
  the forearm's end (the stub showed as a narrow step with a key fringe).

## Files
- `build_rig.py` slices the candidates (into `build/`), cuts and places every piece, writes
  `parts/*.png` (for review) and `karim-rig.svg`.
- `karim-rig.toon.json` is `toon import karim-rig.svg`; `make_rigtest.py` adds the controls
  and behaviours and writes `rigtest.scene.json` (8 s: rest, talk, wave, point, fist, glass).

Rebuild (cartoon/.venv, PYTHONUTF8=1):
`python build_rig.py && npx tsx ../../packages/cli/src/bin.ts import karim-rig.svg --name karimRig -o karim-rig.toon.json && python make_rigtest.py`

## Checks (2026-12-24)
- `toon validate`: PASS. `toon check` every frame: 0 errors, 0 warnings.
- `toon debug`: `invalid-number` on every frame is the known false alarm (the letters "NaN"
  inside base64 image data; 0 outside `data:` URIs, checked).
- `tools/qa/video_qa.py rigtest.mp4`: PASS (1280x720, 24 fps, 8 s, no black/white frames, pops or dwell).
- Rest pose against the sheet (rendered at 2x): mean difference 2.3/255, only along lines;
  the rig before the joint fix measured 4.1/255 the same way. No missing or extra pieces.
- Held poses (wave, point, both arms out at 30°–90°, fist, glass) looked at in close-up:
  no gaps, wedges or raw edges at the shoulders, elbows or wrists.
- Render: 25 ms/frame on this PC.

## Known limits
- Head tilt: keep within ±3°. Past that the gamchha's top edge shows a small line under the jaw.
- Elbow bends past ~130° fold the forearm onto the upper arm; keep waves to 100°–130°.
  Big actions (sitting, pouring) go to drawn pose images (HYBRID-PLAN.md, L5), not to the rig.
- Arms raised past ~100° (above the shoulder) are not covered by the gussets.
- A raised sleeve's check pattern turns with it, so the ball's edge shows a small pattern
  jump against the shirt at the shoulder.
- Front view only.
