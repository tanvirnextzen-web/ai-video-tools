# Bhulu front cut-out rig (NOT locked, proof only)

The locked front sheet (`assets-library/characters/bhulu-front.png`, 418x599, a sitting dog)
plus the Gemini layer candidates (`assets-library/candidates/bhulu-layers/`). Built by the
shared quadruped builder `tools/layers/quad_rig.py` (the Puchu rig generalised) from the config
in `build_rig.py`. "L" / "R" are the picture's left / right.

## What comes from where
| Piece | Source |
|---|---|
| head (fur, brows, eyes open, nose, the open mouth with tongue), both floppy ears, both front legs with their paws, the tail (two segments), the rest of the body (collar and tag, chest, haunches, hind paws) | the locked sheet's own pixels, cut |
| body under everything (front legs repainted: the candidate caveat; cut out under the sheet's legs and tail) | Gemini `01-front-body` |
| mouths closed / slight / smile / tongue / wide / bark | Gemini `02-head`: the tongue mouth registered on the sheet's muzzle, nose and whiskers (NCC 0.94), each lined up on its own nose (NCC 0.90–0.96), clipped to the mouth (ellipse at (200, 226), 64x32), keyed rim off |
| eyelids half / closed | Gemini `02-head` at the open eyes' registered scale (0.515, NCC 0.91), clipped to each eye, keyed rim off |
| ear-root fill, chest under the chin, belly behind the legs, the tail's bent-joint patches | painted here from the sheet's pixels (hidden at rest) |

Not used: the Gemini ears, legs, tail and head base (the sheet's own are used); the side body
and side parts (`03-side-body`, `04-side-parts`: the side view, later).

## Rig
Bones: body (root at the feet, (205, 596)); head (pivot over the collar, (200, 270)); ear_L /
ear_R on the head, each hung from its top ((100, 75) / (300, 75)); leg_L / leg_R (pivots under
the chest cover at y 462: the paw lifts by foreshortening, the leg's scaleX); tail1 / tail2 (base
(362, 500) behind the right haunch, joint (380, 455), tip (350, 318)).
Switch parts: `mouth` (rest = sheet, closed, slight, smile, tongue, wide, bark), `eyes` (open,
half, closed), `tailj` (the tail joint's drawn patch, both ways to ±40°).
Secondary: each ear is a spring (`physics`, written by `make_rigtest.py`: stiffness 0.45, damping
0.3, no gravity, the ears hang at an angle on the sheet): they lag the head and swing back.

What's new in the shared builder for him (Puchu builds byte-identical with them off):
- legs `poly` (his legs' outer outlines shade into the haunches' dark fur: a polygon, not the
  followed line), `paw_parts` (toes split by their lines);
- ear `pivot` (a floppy ear hangs from its top);
- tail `haunch_ellipse` (the haunch's outline measured, not followed), `grow` (the outline's thin
  wisps), `l1_clear` (no Gemini tail under the sheet's), `fringe_r` (the keyed light fringe round
  the tail); `static_min` (fringe islands);
- mouth / eyes `own_edge`.

## Files
- `build_rig.py`: the config; `python build_rig.py` slices, cuts, writes `parts/` and `bhulu-rig.svg`.
- `bhulu-rig.toon.json` is `toon import bhulu-rig.svg`; `make_rigtest.py` adds the controls,
  behaviours and ear springs and writes `rigtest.scene.json` (8 s: rest, blink, ear flaps, bark
  talk with head tilts, paw lift + two waves, smile, head bob; the tail wags all through, its
  tip a quarter period late and wider).

Rebuild (cartoon/.venv, PYTHONUTF8=1):
`python build_rig.py && npx tsx ../../packages/cli/src/bin.ts import bhulu-rig.svg --name bhuluRig -o bhulu-rig.toon.json && python make_rigtest.py`

## Checks (2026-12-24)
- `toon validate`: PASS. `toon check` every frame: 0 errors, 0 warnings, 0 hints.
- Rest pose against the sheet (2x, behaviours off): mean difference 1.32/255 (pixels over 40:
  0.14 %), head 1.5, legs 1.6, tail 2.3.
- Frames looked at: ear flaps, paw lift, tail at its widest bends; every mouth and lid at 3x.
- Render: 47–48 ms/frame (7 workers). `tools/qa/video_qa.py`: PASS.

## Known limits (khunt)
- A lifted paw leaves the floor behind it empty (as Puchu's): with a floor drawn in a scene it
  reads right; the leg's outer edge carries a little of the haunch's dark fur.
- A tail swung right opens a gap of background between it and the haunch's top.
- The tail is two segments; its joint patch is soft where the cream streaks cross it.
- Ears swing about their tops (a flap, not a fold).
- Legs scale (foreshortening), they do not bend; head tilt: keep within ±5°; front view only
  (walk, run and the side view need the side pieces, later).
