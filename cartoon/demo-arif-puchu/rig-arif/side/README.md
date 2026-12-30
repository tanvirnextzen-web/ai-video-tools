# Arif side cut-out rig (NOT locked, candidate)

Arif seen from his right side, facing right, so `walkTo` and `face` can flip him to walk left.
Built from the locked sheet `assets-library/characters/arif-right.png` (292x696) plus the Gemini
side candidates `assets-library/candidates/arif-layers/05..08` by the shared builder
`tools/layers/side_rig.py`, with the config in `build_rig.py`.

```
python build_rig.py                                   # pieces, SVG, build/rest.png, build/face.png, build/report.json
npx tsx ../../../packages/cli/src/bin.ts import arif-side-rig.svg --name arifSide -o arif-side-rig.toon.json
python make_walktest.py                               # adds the walk clip, IK, blink, visemes; writes walktest.scene.json
npx tsx ../../../packages/cli/src/bin.ts check walktest.scene.json
```

## What comes from where
| Piece | Source |
|---|---|
| head (hair, ear, face) | the locked sheet's own pixels, cut along the jaw and neck line |
| body (shirt, shorts) | Gemini `05-side-body`, registered on the sheet (scale 0.303) |
| arms: upper, forearm, hands relaxed / fist / point / wave (near), relaxed / fist (far) | Gemini `06-side-arms`, upper arm registered on the sheet's arm (scale 0.285, NCC 0.89); forearm shortened so the wrist sits where the sheet's does |
| legs: thigh, shin, foot flat / toes, near and far | Gemini `07-side-legs` (scale 0.34, feet 0.46); knee at the shorts hem, foot cut above the sock |
| eyes open / half / closed / wide | Gemini `08-side-face`, registered on the sheet's eye (scale 0.286, NCC 0.68), clipped to the eye |
| mouths closed / slight / open / wide / o / smile | Gemini `08-side-face`; registration is weak (NCC 0.16), placement checked by eye on `build/face.png` |

## Rig
- **Bones:** body (hip to neck); head; armU / armL / hand, near (`_N`) and far (`_F`); thigh / shin / foot, near and far.
- **Feet:** the foot bones keep their world angle (`inheritRotation: false`) and run level from the ankle to the toe, so foot lock plants them flat.
- **IK:** `legN`, `legF` (thigh+shin, bend 1).
- **Switches:** `mouth` (rest, closed, slight, open, wide, o, smile), `eyes` (open, half, closed, wide), `hand_N` (relaxed, fist, point, wave), `hand_F` (relaxed, fist), `foot_N` / `foot_F` (flat, toes).
- **Visemes:** X rest, A closed, B slight, C open, D wide, E/F o, G smile, H open.
- **Behaviours:** blink, breathe.

## Walk test (`make_walktest.py`)
- **Walk clip:** a 0.92 s cycle, a 100 px step (about 0.4 of the leg), 26 px lift, stance 0.56; arms swing opposite the legs, the forearm lags.
- **Stride:** = step / stance, so the walk speed matches the feet and they don't slide.
- **Turning to the camera:** the scene walks him in, hands over to the front rig (`../arif-rig.toon.json`) with a quick body squash, talks, turns back, and walks out left.
- **The squash:** the body bones point up, so `scaleY` is the width (`scaleX` would squash his height).
- **Checks:** `toon check` 0 errors; video QA passed (8.6 s, 96 ms/frame on this PC).

## Known limits (for the lock review)
- **Faint lines:** small seams where the forearm and shin were shortened. (The neck seam is gone: the head's cut now runs 4 px past its line and fades out, `rigkit.soft_cut`.)
- **The sock top** has no outline line where the foot piece is cut.
- **At rest:** the arm hangs a little shorter and the shorts are a little shorter than on the sheet.
- **The squash** narrows the torso and head only; the legs are not children of the body.
- **The far hand** has only relaxed and fist.
