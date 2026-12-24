# Mitu front cut-out rig (NOT locked, proof only)

The locked front sheet (`assets-library/characters/mitu-front.png`, 329x705) plus the Gemini
layer candidates (`assets-library/candidates/mitu-layers/`). Built by the shared human builder
`tools/layers/human_rig.py` (the Karim method) from the config in `build_rig.py`.

## What comes from where
| Piece | Source |
|---|---|
| head (hair, ears, face, eyes open, brows, the closed smile), both braids (hair + bow), both arms (puff sleeve + upper arm, forearm, relaxed hand), the rest of the body (neck, dress, legs, sandals) | the locked sheet's own pixels, cut |
| body under the arms, braids and head (narrow sleeves, neck stub) | Gemini `01-body` |
| the sleeve under each braid | painted here from the sleeve's own colours, its seam inked (hidden at rest) |
| mouths closed / slight / open / wide / o / smile | Gemini `03-face`, over the sheet's mouth painted out with the skin round it, under the nose. Gemini's mouths are drawn too unlike hers to register (NCC 0.40): placed by measure (the closed lip line on her smile's 66 px, scale 0.284) |
| eyelids half / closed | Gemini `03-face`, placed by measure (NCC 0.35 when registered: the eyes' 101 px spacing, scale 0.256), clipped to each eye |
| brows raised / angry / sad | Gemini `03-face` (neutral registered, NCC 0.82), clipped to the brows and kept under the bangs |
| hands open / point / fist / grip / wave | Gemini `02-hands`: the two rows are the two hands (no mirror). Relaxed registered on the sheet's hands at scale 0.165 (NCC 0.42 / 0.37: Gemini's hands are narrower than hers, the scale is set by her hand's width) |
| armpit gussets, bent-elbow patches | painted here from the sheet's pixels and the Gemini body (hidden at rest) |

Not used yet: `04-legs` (shins, dress hem, sit pieces: walk / sit later); `02-hands` braid pieces
(the sheet's own braids are used).

## Rig
Bones: body (root at the feet, (165, 702)); head (pivot at the chin, (165, 270)); braid_R /
braid_L on the head (roots under the ears (86, 238) / (244, 238)); armU / armL / hand each side
(shoulders (76, 322) / (253, 322), elbows at y 410, wrists (31, 488) / (298, 488)).
Switch parts: `mouth` (rest = sheet, closed, slight, open, wide, o, smile), `eyes` (open, half,
closed), `brows` (rest, raised, angry, sad), `hand_R` / `hand_L` (relaxed, open, point, fist,
grip, wave), `elbow_R` / `elbow_L` (off, d004 … d144). Joints as Karim.

What's new in the shared builder for her (other rigs build byte-identical):
- `overlay`: pieces lying over the arms (her braids) are kept out of the arms' diff, the arm
  under them is painted with its own colours and outline (`under_add` polygons: the sleeve's
  inner seam is all under the braid), the rest painted from round it (no braid in the gusset),
  and holed in the static body.
- `inner_ink` + `smooth`: the arm's edge against the dress is smoothed, cut 2 px past its last
  skin pixel and inked (the sheet's arm and dress outlines are one line there).
- `static_min`: the keyed fringe's islands left beside the arms are dropped.
- `reg` on mouth / eyes / brows: a measured placement where registration fails.
- brows `no_hair` (bangs stay the sheet's) and `own_edge`.

Secondary: each braid is a spring (`physics` in the toon.json, written by `make_rigtest.py`):
stiffness 0.3, damping 0.25, gravity (0, 1500). The braids lag the head and body and keep
hanging when the head tilts (about half the tilt). They hang straight down at rest, so the rest
pose is the sheet's.

## Files
- `build_rig.py`: the config; `python build_rig.py` slices, cuts, writes `parts/` and `mitu-rig.svg`.
- `mitu-rig.toon.json` is `toon import mitu-rig.svg`; `make_rigtest.py` adds the controls,
  behaviours and braid springs and writes `rigtest.scene.json` (8 s: rest, talk with brows,
  wave, point, fist, grip).

Rebuild (cartoon/.venv, PYTHONUTF8=1):
`python build_rig.py && npx tsx ../../packages/cli/src/bin.ts import mitu-rig.svg --name mituRig -o mitu-rig.toon.json && python make_rigtest.py`

## Checks (2026-12-24)
- `toon validate`: PASS. `toon check` every frame: 0 errors, 0 warnings, 0 hints.
- Rest pose against the sheet (2x, behaviours off): mean difference 1.76/255 (pixels over 40:
  0.13 %), head 1.9, arms 2.3 / 2.3, braids 2.0.
- Frames looked at: wave, point, fist, grip (arm edges at 3x); every mouth, lid and brow at 6x;
  braids with and without the springs.
- Render: 37–42 ms/frame (7 workers). `tools/qa/video_qa.py`: PASS.

## Arm fix (2026-12-24)
The elbow sat 74 % of the way from shoulder to wrist (forearm 43 px), so a wave folded the
forearm back onto the upper arm and the arm read short. It is now at y 410 (53 %, forearm 78 px), the
rest pose unchanged (rest diff 1.76). The wave lifts the upper arm 50° (was 30°) with the forearm bent
92–118° (was 110–140°), so the hand rises above the shoulder.

## Known limits (khunt)
- The sleeve under a braid is painted (soft, no folds) and its seam is a drawn line with sheet-px
  steps: seen only when the arm is raised or a braid swings off it.
- Gemini's hands are narrower than hers: the wrist steps in a little at wave / point.
- At 3x the puffed sleeve under each braid shows broken ink dashes (the painted sleeve's edge); not seen at 1x.
- The arm's inner edge against the dress: the static body keeps that outline inked (human_rig `inner_ink`),
  so a close-up shows one solid line at rest (it was a dotted light line). Raised, the dress edge there
  shows a short double line.
- The wrist step at fist / point (Gemini's hands narrower than the forearm) is not fixed: see pilot-akp README.
- Angry brows bring Gemini's small creases; closed lids keep Gemini's lid crease.
- The braids are one bone each (they swing, they do not bend); head tilt: keep within ±3°.
- Legs are part of the static body (the sheet's feet are cut at the bottom edge); front view only.
