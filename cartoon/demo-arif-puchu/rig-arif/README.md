# Arif front cut-out rig (NOT locked, proof only)

The locked front sheet (`assets-library/characters/arif-front.png`, 297x697) plus the Gemini
layer candidates (`assets-library/candidates/arif-layers/`, REVIEW-ALL: all PASS). Built by the
shared human builder `tools/layers/human_rig.py` from the config in `build_rig.py`: the arm,
elbow, armpit gusset, armhole cover and hand attachment are the Karim rig's (`cutout.build_arm`,
`build_hands`), with Arif's measurements.

## What comes from where
| Piece | Source |
|---|---|
| head (hair, ears, face, eyes open, brows, the open smile), both arms (sleeve + upper arm, forearm, relaxed hand), the rest of the body (neck, shirt, shorts, legs, shoes) | the locked sheet's own pixels, cut |
| body under the arms and the head (sleeveless, neck stub) | Gemini `01-body` (shift 0, diff 1.8) |
| mouths closed / slight / open / wide / o / smile | Gemini `03-face`, scale from the smile registered on the sheet's smile (0.26, NCC 0.95), lined up on the upper lip, clipped to the mouth (under the nose, inside the jaw line), over the sheet's mouth painted out with the skin round it (so a small mouth never shows the open smile's corners) |
| eyelids half / closed | Gemini `03-face`, at the open eyes' registered scale (NCC 0.95), clipped to each eye |
| brows raised / angry / sad | Gemini `03-face`, at the neutral brows' registered scale (NCC 0.83), clipped to the brows (rest = the sheet's) |
| hands open / point / fist / grip / thumbs-up, both sides | Gemini `02-hands` (relaxed registered on the sheet's hand: NCC 0.82 / 0.80; skin matched) |
| armpit gussets, bent-elbow patches | painted here from the sheet's pixels and the Gemini body (hidden at rest) |

Not used yet: `04-legs` (thighs, shins, shorts, sit_crossed: for a walk / sit rig or poses).

## Rig
Bones: body (root at the feet, (150, 694)); head (pivot at the chin, (150, 286));
armU / armL / hand each side (shoulder (66, 340) / (233, 340), elbow at y 422 in the arm's
middle, wrist (30, 490) / (270, 490)).
Switch parts: `mouth` (rest = sheet, closed, slight, open, wide, o, smile; visemes X rest,
A closed, B slight, C open, D wide, E/F o, G smile, H open), `eyes` (open, half, closed: blink
behaviour), `brows` (rest, raised, angry, sad), `hand_R` / `hand_L` (relaxed, open, point,
fist, grip, thumbsup), `elbow_R` / `elbow_L` (off, d004 … d144, set from the sampled forearm
angle by `rigkit.add_elbow_tracks`), `grip_shadow` on `hand_R` (off, grip: a `grab` at `grip_R`
turns it on with the fist; two soft shadows on the held handle where it enters and leaves the fist,
just under the fist; written by `make_rigtest.py`).
Draw order: gussets, Gemini body, the sheet's body, his left arm and cover, his right arm and
cover, head, mouth, eyelids, brows.

The arm cut runs along the torso-side edge of the sleeve's inner seam line, then down the gap
between the bare arm and the shirt (measured row by row; the left is not an exact mirror).
Joints as Karim: shoulder ball (radius 14) under an armhole cover, the elbow drawn bent per 4°
bucket (one shape, one sheet-thick outline, no line inside), the Gemini hand's wrist trimmed
and faded over the forearm's end.

## Files
- `build_rig.py`: the config; `python build_rig.py` slices the candidates (into `build/`), cuts
  and places every piece, writes `parts/*.png` (review) and `arif-rig.svg`.
- `arif-rig.toon.json` is `toon import arif-rig.svg`; `make_rigtest.py` adds controls and
  behaviours and writes `rigtest.scene.json` (8 s: rest, talk with brows, wave, point, thumbs-up,
  fist; anticipation dips, ease-out with overshoot, the forearm a few frames late).

Rebuild (cartoon/.venv, PYTHONUTF8=1):
`python build_rig.py && npx tsx ../../packages/cli/src/bin.ts import arif-rig.svg --name arifRig -o arif-rig.toon.json && python make_rigtest.py`

## Checks (2026-12-24)
- `toon validate` rig and scene: PASS. `toon check` every frame: 0 errors, 0 warnings, 0 hints.
- Rest pose against the sheet (2x, behaviours off): mean difference 1.7/255 (pixels over 40:
  0.05 %), head 2.0, arms 2.6 / 2.4, neck 2.1.
- Frames looked at: every 12th; wave, point and thumbs-up at 2.6x and 4.5x (elbow, shoulder);
  every mouth, lid and brow at 6x.
- Render: 32–46 ms/frame (7 workers; 32 after the arm fix), SVG 2.7 MB.
- `tools/qa/video_qa.py rigtest.mp4`: PASS.

## Arm fix (2026-12-24)
The elbow sat 73 % of the way from shoulder to wrist (forearm 40 px), so a wave folded the
forearm back onto the upper arm and the arm read short. It is now at y 422 (55 %, forearm 68 px), the
rest pose unchanged (rest diff 1.71). The wave lifts the upper arm 50° (was 30°) with the forearm bent
92–118° (was 110–140°), so the hand rises above the shoulder.

## Known limits (khunt)
- At 4.5x a faint light line shows along a raised sleeve's hem (the gusset's edge) and the
  forearm's top edge is a little rough near the wrist; not seen at 1x–2.6x.
- Head tilt: keep within ±3° (the neck under the jaw is the Gemini stub).
- Legs are part of the static body (no walk); walking / sitting go to the side rig or L5 poses.
- The upper arm raised past ~55° shows a seam where the sleeve's top meets the shoulder. Arms raised past ~100° are not covered by the gussets. Elbow patches stop at 144°.
- Front view only.
