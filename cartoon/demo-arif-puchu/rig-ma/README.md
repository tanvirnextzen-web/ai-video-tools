# Ma front cut-out rig (NOT locked, proof only)

The locked front sheet (`assets-library/characters/ma-front.png`, 314x731) plus the Gemini layer
candidates (`assets-library/candidates/ma-layers/`, body v2 21cbd3b). Built by the shared human
builder `tools/layers/human_rig.py` (the Karim method: `cutout.build_arm`, `build_hands`, face
patches) from the config in `build_rig.py`; nothing here is Ma-only code.

## What comes from where
| Piece | Source |
|---|---|
| head (hair, bun, ears, earrings, face, eyes open, brows, the closed smile), both arms (sleeve + upper arm, forearm with the sheet's bangle, relaxed hand), the rest of the body (blouse, saree, pallu, feet) | the locked sheet's own pixels, cut |
| body under the arms and the head (no arms, no sleeves, the pallu whole behind her left arm, neck) | Gemini `01-body-v2` (shift 0) |
| mouths closed / slight / open / wide / o / smile | Gemini `03-face` (closed registered on the sheet's mouth, NCC 0.66), lined up on the upper lip, over the sheet's mouth painted out with the skin round it |
| eyelids half / closed | Gemini `03-face` (open eyes registered, NCC 0.96), clipped to each eye |
| brows raised / angry / sad | Gemini `03-face` (neutral registered, NCC 0.88), clipped to the brows |
| hands open / point / fist / plate / glass | Gemini `02-hands`; REVIEW-ALL found both rows are the same hand, so each side uses the row (its own or the other, mirrored) that matches the sheet's hand better: both sides take the mirrored row (NCC 0.43 / 0.45 against 0.43 / 0.44: the Gemini hands differ from the sheet's) |

Not used yet: `04-legs` (saree still / steps, feet, sitting: walk / sit poses later).

## Rig
Bones: body (root at the feet, (157, 728)); head (pivot at the chin, (160, 198)); armU / armL /
hand each side (shoulders (62, 262) / (266, 266), elbows at y 380, wrists (27, 442) / (283, 442)).
Switch parts: `mouth` (rest = sheet, closed, slight, open, wide, o, smile), `eyes` (open, half,
closed), `brows` (rest, raised, angry, sad), `hand_R` / `hand_L` (relaxed, open, point, fist,
plate, glass), `elbow_R` / `elbow_L` (off, d004 … d144).

Her arms touch the saree (no gap to cut along): each arm is where the sheet differs from the
Gemini body v2, which has no arms; her left sleeve, under the pallu's gold border (teal over
teal, no difference), is added as a polygon right of that border. Joints as Karim.

## Files
- `build_rig.py`: the config; `python build_rig.py` slices, cuts, writes `parts/` and `ma-rig.svg`.
- `ma-rig.toon.json` is `toon import ma-rig.svg`; `make_rigtest.py` adds the controls and
  behaviours and writes `rigtest.scene.json` (8 s: rest, talk with brows, wave, point, glass, fist).

Rebuild (cartoon/.venv, PYTHONUTF8=1):
`python build_rig.py && npx tsx ../../packages/cli/src/bin.ts import ma-rig.svg --name maRig -o ma-rig.toon.json && python make_rigtest.py`

## Checks (2026-12-24)
- `toon validate`: PASS. `toon check` every frame: 0 errors, 0 warnings, 0 hints.
- Rest pose against the sheet (2x, behaviours off): mean difference 1.4/255 (pixels over 40:
  0.06 %), head 2.4, arms 1.9 / 1.6.
- Frames looked at: every 12th; wave, point, glass; every mouth, lid and brow at 6x.
- Render: 34 ms/frame (7 workers), `tools/qa/video_qa.py`: PASS.

## Known limits (khunt)
- The Gemini hands are drawn a little differently from the sheet's (low NCC); with the sheet
  forearm's bangle a Gemini hand shows two bangles at the wrist (reads as bangles).
- Mouth `o` keeps Gemini's small cheek creases.
- A raised right arm shows a light speck at the armpit seam at 2x; head tilt: keep within ±3°.
- The pallu does not move (no cloth sim on it yet); legs are part of the static body.
- Front view only.
