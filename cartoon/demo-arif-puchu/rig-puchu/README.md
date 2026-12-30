# Puchu front cut-out rig (NOT locked, proof only)

The locked front sheet (`assets-library/characters/puchu-front.png`, 367x590, a sitting cat)
plus the Gemini layer candidates (`assets-library/candidates/puchu-layers/`). Built by the
shared quadruped builder `tools/layers/quad_rig.py` (this rig's code generalised, Bhulu uses it
too) from the config in `build_rig.py`, with the shared tools (`tools/layers/cutout.py`: soft cuts
at 2x, `fringe`/`underlap`, drawn joint patches, Gemini face patches).

## What comes from where
| Piece | Source |
|---|---|
| head (face, eyes open, the open smile), both ears, both front legs with paws, the two tail segments, the rest of the body (chest, haunches, hind paws, baked cast shadow) | the locked sheet's own pixels, cut |
| mouths closed / slight / meow / wide / smile3 / tongue | Gemini `02-head`, registered on the sheet's nose, muzzle and whiskers (scale 0.53, NCC 0.91–0.97), clipped to the mouth (ellipse at (150, 258), 47x29) |
| eyelids half / closed | Gemini `02-head` at the open eyes' registered scale (0.52, NCC 0.90), clipped to each eye |
| body under everything | Gemini `01-front-body` (shift 0), only inside the sheet's silhouette and not at the legs (it has its own repainted legs) |
| fur behind a lifted paw, under the chin, behind each ear's root; the tail's joint patches | painted here from the sheet's pixels (hidden at rest) |

Not used (kept for later views): `head_base`, `ear_L/R`, `tail`, `fleg_L/R` (the sheet's own
are used), `03-side-body`, `04-side-parts` (a side rig).

## Rig
Bones: body (root at the paws' line, (183, 590)); head (pivot at the chin, (150, 285));
ear_L / ear_R on the head (pivots at their bases); leg_L / leg_R (pivots at (104, 452) /
(199, 452), down to the paws); tail1 (root under the right haunch, (276, 508)) and tail2
(from the joint at (314, 426) to the tip).
Switch parts: `mouth` (rest = the sheet's open smile, closed, slight, meow, wide, smile3,
tongue; visemes X rest, A closed, B slight, C meow, D wide, E slight, F closed, G smile3,
H meow), `eyes` (open, half, closed: blink behaviour), `tailj` (off, p004 … p040, m004 … m040:
the tail's joint drawn bent by that many degrees either way, set from tail2's sampled angle by
`rigkit.add_joint_tracks`).
Physics: springs on tail1 (the whole tail trails the body and swings back; not on tail2, whose
joint patch follows its animated angle only) and on each ear (a flick after a head move).
Draw order: tail2, tail1, tail joint, Gemini body, chin fill, the sheet body, fill behind the
legs, legs with their chest covers, ear-root fill, ears, head, mouth, eyelids.

How the joints work:
- Head: the cut runs under the cheeks' outline at the sides and, across the chin (cream fur
  into cream chest, no line), just under the chin's crease. The body runs on 6 px under the
  head, so the head's soft lower edge blends at rest; under the whole lower head is the chest's
  own fur, painted (tilts of ±5° tested).
- Ears: cut along each base (from where the inner edge meets the head's top to where the pink
  ends on the head's side). An ear runs on 5 px under the head; the head's fur is painted under
  each ear's lower part, so a twitched ear does not open a gap at its root.
- Front legs: each leg from its outer outline (followed row by row, so the hind paw's outline
  beside it is not taken) to its inner outline beside the cream strip; each paw cut at its own
  outline (connected-region from the paw's middle). A paw lifts by foreshortening: the leg
  scales along its bone (scaleX 0.76–0.79) about its pivot, which sits under a chest cover
  (the sheet over the leg's top, fading out over 3 px at y 452), so the outlines run on into
  the chest with no step; a small rotation (±4°) is the wave. Behind the leg: fur painted from
  the belly and haunch round it, down to the paws' line (the floor below).
- Tail: right of the haunch's outline (followed row by row), behind the body; its root runs on
  10 px under the haunch. Two segments with a drawn joint as the Karim elbow (one shape, one
  sheet-thick outline, no line inside), both directions, 4° buckets to ±40°.

## Files
- `build_rig.py`: the config; it slices the candidates (into `build/`), cuts and places every
  piece, writes `parts/*.png` (for review) and `puchu-rig.svg`. (Moved onto `quad_rig.py` the
  output was byte-identical; then the mouths and lids got `own_edge` 2, the patch's keyed rim
  off, which took a dotted pink arc off under the mouths and lids, and the lids' clip grew to
  42x37 so a closed lid covers the eye's green corners.)
- `puchu-rig.toon.json` is `toon import puchu-rig.svg`; `make_rigtest.py` adds the controls and
  behaviours and writes `rigtest.scene.json` (8 s: rest, blink, ear twitches, meow talk with
  head tilts, paw lift + two waves, smile, head bob; the tail sways all through, its tip a
  quarter period late and wider).

Rebuild (cartoon/.venv, PYTHONUTF8=1):
`python build_rig.py && npx tsx ../../packages/cli/src/bin.ts import puchu-rig.svg --name puchuRig -o puchu-rig.toon.json && python make_rigtest.py`

## Checks (2026-12-24)
- `toon validate` rig and scene: PASS. `toon check` every frame: 0 errors, 0 warnings, 0 hints.
- Rest pose against the sheet, both rendered at 2x over the same colour (behaviours off): mean
  difference 1.86/255 (pixels over 40: 0.04 %), head 2.4; the difference image shows only
  resampled line edges, no seam.
- Frames looked at (every 12th, and the ear twitches, the head tilts at −5° / +5°, the paw at
  its highest, the tail at its widest bends).
- Render: 43–64 ms/frame (7 workers, 192 frames in 8–12 s, varies with load; 48 on the rebuild), SVG 2.5 MB.
- `tools/qa/video_qa.py rigtest.mp4`: PASS (1280x720, 24 fps, 8 s, still 0 %).

## Known limits (khunt)
- Ear twitch: keep within ±10°. At the root a small notch of painted fur (no outline) shows for
  the few frames of the flick.
- Paw lift is foreshortening (the paw squashes a little, to 0.76 of its height); a paw raised
  high (a swipe, a big wave) or walking needs a drawn pose or the side rig.
- Head tilt tested to ±5°; past that the chin's fill (painted, no line) shows more.
- Tail: one sway joint (two segments); a full curl or a tail held straight up needs a pose.
- No brow control (the brows are the head's; the lids keep them). Listener reactions are ear
  twitches, head tilts and the tail.
- The sheet's baked cast shadow stays where it is (under the right side); the stage's contact
  shadow goes under it.
- Front view only; no sit/loaf/stretch/groom/pounce here (side rig + L5 poses, next).
