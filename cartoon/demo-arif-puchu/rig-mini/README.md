# Mini front cut-out rig (NOT locked, proof only)

The locked front sheet (`assets-library/characters/mini-front.png`, 384x664, a sitting rabbit)
plus the Gemini layer candidates (`assets-library/candidates/mini-layers/`). Built by the
shared quadruped builder `tools/layers/quad_rig.py` (the Puchu rig generalised; Bhulu uses it
too) from the config in `build_rig.py`. "L" / "R" are the picture's left / right.

## What comes from where
| Piece | Source |
|---|---|
| head (fur, brows, eyes open, nose, whiskers, the open mouth), both tall ears, both front paws, the rest of the body (bib, haunches, hind feet, the paws' shadows on the belly) | the locked sheet's own pixels, cut |
| the belly behind the front paws (shown when they lift) | Gemini `01-front-body` (front legs removed), its tone matched to the sheet's round the legs |
| mouths closed / slight / open / wide / nibble / smile | Gemini `02-head`: the open mouth registered on the sheet's muzzle (scale 0.70; the nose lines up, the whiskers don't, so the score is low), each lined up on its own nose, clipped to the mouth (ellipse at (192, 343), 48x34), colour matched on the light fur, keyed rim off |
| eyelids half / closed (happy arcs) | Gemini `02-head` at the open eyes' registered scale (0.65, NCC 0.78), clipped to each eye, colour matched |
| ear-root fill, chest under the chin | painted here from the sheet's pixels (hidden at rest) |

Not used: the Gemini head base, ears and front legs (the sheet's own are used), the cotton tail
(not seen from the front), the side body and side parts (`03-side-body`, `04-side-parts`: the
side view, later).

## Rig
Bones: body (root at the feet, (192, 658)); head (pivot over the chest, (192, 392)); ear_L / ear_R
on the head (each cut across its base, from where its outer line runs into the head's side to
where its inner line meets the head's top; they swing about it); leg_L / leg_R (the front paws,
pivots at the shoulders (96, 455) / (288, 455), their tops under a cover fading out at y 468; a
paw lifts by the leg's scaleX, foreshortening, and turns in).
Switch parts: `mouth` (rest = sheet, closed, slight, open, wide, nibble, smile), `eyes` (open, half,
closed).
The hop: the actor's y with the body bone's scaleX / scaleY (squash before take-off and on
landing, stretch up), the whole rabbit off the root at the feet.
Secondary: each ear is a spring (`physics`, written by `make_rigtest.py`: stiffness 0.5, damping
0.28, no gravity: they stand up on the sheet), so they lag the head and the hop and swing back.

What's new in the shared builder for her (Puchu and Bhulu build byte-identical with them off):
- tail optional (none seen from the front), paws optional (a paw on the belly is in the leg's
  polygon), `behind_src` optional;
- legs `l1_keep` (Gemini's body, legs removed, kept under the legs), `l1_match` (its tone matched
  to the sheet's: a smooth offset field from the pixels round the legs), `trim` (each leg cut
  inside its own outline, from its pivot, plus 3 px of fur past the line, where its soft edge
  falls on matched colours; a paw's shadow on the belly stays with the body);
- `head_under_x` (the body runs on under the head only across the chest, not beside it: whiskers
  over the background left a ghost when the head turned);
- `light_fur` (the face patches' colour matched on light pixels: skin-like rejects her fur;
  `Cut.face_patch(colour_ok=)`).

## Files
- `build_rig.py`: the config; `python build_rig.py` slices, cuts, writes `parts/` and `mini-rig.svg`.
- `mini-rig.toon.json` is `toon import mini-rig.svg`; `make_rigtest.py` adds the controls,
  behaviours and ear springs and writes `rigtest.scene.json` (8 s: rest, blink, ear twitch, talk
  with head tilts, two hops with a contact shadow shrinking and fading as she rises, a nibble with
  both paws up, ear flicks, smile).

Rebuild (cartoon/.venv, PYTHONUTF8=1):
`python build_rig.py && npx tsx ../../packages/cli/src/bin.ts import mini-rig.svg --name miniRig -o mini-rig.toon.json && python make_rigtest.py`

## Checks (2026-12-24)
- `toon validate`: PASS. `toon check` every frame: 0 errors, 0 warnings, 0 hints.
- Rest pose against the sheet (2x, behaviours off): mean difference 1.28/255 (pixels over 40:
  0.02 %), head 1.7, ears 1.9, face 1.0, legs 1.3, body 0.75.
- Frames looked at: both hops (crouch, air, landing squash), the paws up, every mouth and lid at 3x.
- Render: 53 ms/frame (7 workers). `tools/qa/video_qa.py`: PASS.

## Known limits (khunt)
- A lifted paw shows Gemini's belly behind it, a shade lighter than the sheet's shading there
  (matched, not equal); the paw's shadow stays on the belly where the paw was.
- The Gemini muzzle is a little whiter than the sheet's (a soft lighter patch round the mouth when
  it changes); the whiskers inside the mouth patch are Gemini's.
- A small nick where each front leg's outer line meets the haunch line.
- Ears swing about their bases (no bend or fold); a big ear swing kinks the outer line where it
  runs into the head.
- Head tilt: keep within ±5°; front view only (a real hop forward, the side view and the cotton
  tail need the side pieces, later).
