# Rasel front cut-out rig (NOT locked, proof only)

The locked front sheet (`assets-library/characters/rasel-front.png`, 308x685) plus the Gemini
layer candidates (`assets-library/candidates/rasel-layers/`, REVIEW-ALL: all PASS). Built by the
shared human builder `tools/layers/human_rig.py` (the Karim method) from the config in
`build_rig.py`.

## What comes from where
| Piece | Source |
|---|---|
| head (cap, hair, ears, face, eyes open, brows, the closed smile), both arms (sleeve + upper arm, forearm, relaxed hand), the rest of the body (neck, shirt, shorts, legs, socks, shoes) | the locked sheet's own pixels, cut |
| body under the arms and the head (sleeveless, neck stub) | Gemini `01-body` (shift 0, diff 1.8). Its feet are clipped (the candidate caveat): not seen, the sheet's own feet are drawn over it |
| mouths closed / slight / open / wide / o / smile | Gemini `03-face` (closed registered on the sheet's mouth: scale 0.33, NCC 0.94), lined up on the upper lip, over the sheet's mouth painted out with the skin round it, under the nose |
| eyelids half / closed | Gemini `03-face` (open eyes registered, NCC 0.91), clipped to each eye |
| brows raised / angry / sad | Gemini `03-face` (neutral registered, NCC 0.89), clipped to the brows (rest = the sheet's own, which are a little cross: his look) |
| hands open / point / fist / grip / thumbs-up | Gemini `02-hands` (relaxed registered on the sheet's hands: NCC 0.54 / 0.54). Both rows are the same (right) hand: his left hand is the right row mirrored (as drawn, the left thumbs-up pointed down) |
| armpit gussets, bent-elbow patches | painted here from the sheet's pixels and the Gemini body (hidden at rest) |

Not used yet: `04-legs` (thighs, shins, shorts, sit_crossed: walk / sit later).

## Rig
Bones: body (root at the feet, (154, 682)); head (pivot at the chin, (155, 258)); armU / armL /
hand each side (shoulders (62, 322) / (246, 322), elbows at y 402, wrists (36, 472) / (272, 472)).
Switch parts: `mouth` (rest = sheet, closed, slight, open, wide, o, smile), `eyes` (open, half,
closed), `brows` (rest, raised, angry, sad), `hand_R` / `hand_L` (relaxed, open, point, fist,
grip, thumbsup), `elbow_R` / `elbow_L` (off, d004 … d144). Each arm (with its sleeve) is where
the sheet differs from the Gemini body. Joints as Karim.

## Files
- `build_rig.py`: the config; `python build_rig.py` slices, cuts, writes `parts/` and `rasel-rig.svg`.
- `rasel-rig.toon.json` is `toon import rasel-rig.svg`; `make_rigtest.py` adds the controls and
  behaviours and writes `rigtest.scene.json` (8 s: rest, talk with brows, wave, point,
  thumbs-up, fist).

Rebuild (cartoon/.venv, PYTHONUTF8=1):
`python build_rig.py && npx tsx ../../packages/cli/src/bin.ts import rasel-rig.svg --name raselRig -o rasel-rig.toon.json && python make_rigtest.py`

## Checks (2026-12-24)
- `toon validate`: PASS. `toon check` every frame: 0 errors, 0 warnings, 0 hints.
- Rest pose against the sheet (2x, behaviours off): mean difference 1.7/255 (pixels over 40:
  0.15 %), head 2.1, arms 1.8 / 1.8.
- Frames looked at: wave, point, thumbs-up, fist; every mouth, lid and brow at 6x.
- Render: 34–50 ms/frame (7 workers). `tools/qa/video_qa.py`: PASS.

## Arm fix (2026-12-24)
The elbow sat 65 % of the way from shoulder to wrist (forearm 52 px), so a wave folded the
forearm back onto the upper arm and the arm read short. It is now at y 402 (53 %, forearm 70 px), the
rest pose unchanged (rest diff 1.65). The wave lifts the upper arm 50° (was 30°) with the forearm bent
92–118° (was 110–140°), so the hand rises above the shoulder.
An armpit fill (`armpit`: 24, human_rig) paints the shirt just under each shoulder behind the arm
(a raised arm showed a background notch there).

## Known limits (khunt)
- The sheet's smile has dimple creases beside the mouth; they stay for every mouth (read as cheeks).
- Closed lids keep Gemini's lid crease; head tilt: keep within ±3°.
- Legs are part of the static body; front view only.
