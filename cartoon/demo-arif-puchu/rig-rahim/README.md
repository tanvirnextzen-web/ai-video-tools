# Rahim Dadu front cut-out rig (NOT locked, proof only)

The locked front sheet (`assets-library/characters/rahim-dadu-front.png`, 347x704) plus the
Gemini layer candidates (`assets-library/candidates/rahim-dadu-layers/`). Built by the shared
human builder `tools/layers/human_rig.py` (the Karim method) from the config in `build_rig.py`.

## What comes from where
| Piece | Source |
|---|---|
| head (bald head, side hair, ears, glasses, face, eyes open, white brows, moustache, beard), both arms (kurta sleeve + upper arm, forearm, hand), his right fist round the cane, the cane's shaft, the rest of the body (kurta, lungi, legs, feet) | the locked sheet's own pixels, cut |
| body under the arms and the beard (sleeveless kurta, neck stub) | Gemini `01-body`. Its feet are clipped (the candidate caveat); the sheet's own are too, at the bottom edge: the root sits on the sheet's last row |
| mouths closed / slight / open / wide / o / smile | Gemini `03-face`: each drawn with its moustache and beard round it (closed registered on the sheet's mouth + beard: scale 0.37, NCC 0.93), clipped under the sheet's moustache, over the sheet's mouth painted out with the skin round it |
| eyelids half / closed | Gemini `03-face` (open eyes registered, NCC 0.58), clipped inside the glasses' rims |
| brows raised / angry / sad | Gemini `03-face` (neutral registered, NCC 0.73), clipped to the brows, own keyed rim off |
| his left hand: open / point / fist / grip / glass | Gemini `02-hands` (the two rows are the two hands; relaxed registered on the sheet's hand, scale 0.26, NCC 0.38: the pieces carry their own cuff) |
| armpit gussets, bent-elbow patches | painted here from the sheet's pixels and the Gemini body (hidden at rest); the elbow patches take the cream sleeve's colour (`light_sleeve`) |

Not used: `04-legs` (lungi, shins, sit pieces: walk / sit later), the Gemini cane and glasses
(the sheet's own are used), his right hand's Gemini variants (the fist stays on the cane).

## Rig
Bones: body (root at the feet, (175, 703)); head (pivot under the beard, (175, 195)); armU /
armL / hand each side (shoulders (80, 235) / (266, 240), elbows at y 292 / 330, wrists (38, 345)
/ (308, 432)); cane on his right hand (the fist (38, 400) to the floor).
Switch parts: `mouth` (rest = sheet, closed, slight, open, wide, o, smile), `eyes` (open, half,
closed), `brows` (rest, raised, angry, sad), `hand_R` (relaxed = his fist on the cane only),
`hand_L` (relaxed, open, point, fist, grip, glass), `elbow_R` / `elbow_L` (off, d004 … d144).
Each arm (with its sleeve) is where the sheet differs from the Gemini body, its edge smoothed;
the cane's shaft below the fist is kept out of the arm (human_rig's `overlay`) and drawn on its
own bone, over the arms.

## Files
- `build_rig.py`: the config; `python build_rig.py` slices, cuts, writes `parts/` and `rahim-rig.svg`.
- `rahim-rig.toon.json` is `toon import rahim-rig.svg`; `make_rigtest.py` adds the controls and
  behaviours and writes `rigtest.scene.json` (8 s: rest, talk with brows, the cane lifted out
  and tapped down, point, glass, fist).

Rebuild (cartoon/.venv, PYTHONUTF8=1):
`python build_rig.py && npx tsx ../../packages/cli/src/bin.ts import rahim-rig.svg --name rahimRig -o rahim-rig.toon.json && python make_rigtest.py`

## Checks (2026-12-24)
- `toon validate`: PASS. `toon check` every frame: 0 errors, 0 warnings, 0 hints.
- Rest pose against the sheet (2x, behaviours off): mean difference 2.1/255 (pixels over 40:
  0.36 %), head 4.0 (his face is all fine ink: the half-pixel resampling of every line), arms
  3.4 / 2.3, cane 2.9.
- Frames looked at: cane lift, point, glass, fist (arm edges); every mouth, lid and brow at 6x.
- Render: 44 ms/frame (7 workers). `tools/qa/video_qa.py`: PASS.

## Known limits (khunt)
- His right hand has one drawing (the fist on the cane): no gestures with that hand without
  the cane. A free-hand set needs the cane as a prop (later).
- The kurta's side line runs along the arms' inner edge on the sheet: a raised arm takes a
  broken bit of it along.
- Raised / angry brows bring Gemini's brow shading over the glasses' top rim; the "glass" hand
  is a cup grip with no glass in it.
- Head tilt: keep within ±3° (the beard's lower edge is the cut).
- Legs and lungi are part of the static body; front view only.
