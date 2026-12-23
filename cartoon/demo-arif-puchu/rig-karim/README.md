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
| neck skin under the jaw, elbow discs | painted here (hidden at rest) |

Gemini pieces are placed by template matching on the sheet (`tools/layers/register.py`) and
their skin is matched to the sheet's (`tools/layers/rigkit.py`). Mouth scores 0.67, eyes
0.72, hands 0.83 / 0.80 (normalised cross-correlation of line drawings).

## Rig
Bones: body, head (neck pivot), armU/armL/hand for each side.
Switch parts: `mouth` (rest, slight, open, wide, o, smile, mapped from visemes A–H, X),
`eyes` (open, half, closed: blink behaviour), `hand_R` / `hand_L` (relaxed, open, point,
fist, grip, glass). Draw order: body, his left arm, gamchha, his right arm, gamchha tip, head.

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
- Rest pose against the sheet at 1:1: mean difference 3.7/255, only along lines (resampling);
  no missing or extra pieces.
- Render: 26 ms/frame on this PC.

## Known limits
- Head tilt: keep within ±3°. Past that the gamchha's top edge shows a small line under the jaw.
- Elbow bends past ~120° show the cut-out elbow disc. Big actions (sitting, pouring) go to
  drawn pose images (HYBRID-PLAN.md, L5), not to the rig.
- The Gemini hands' wrists are a little narrower than the sheet's forearm: a slight step at
  the wrist in close shots.
- Front view only.
