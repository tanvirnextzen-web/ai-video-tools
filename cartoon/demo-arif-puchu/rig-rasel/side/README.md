# Rasel side cut-out rig (NOT locked, candidate)

Rasel seen from the side, facing right, so `walkTo` and `face` can flip the rig to walk left.
Built from the locked sheet `assets-library/characters/rasel-right.png (314x681)` plus the Gemini side candidates in
`assets-library/candidates/`, by the shared builder `tools/layers/side_rig.py`, with the config in
`build_rig.py`. Nothing here is used in an episode until Tanvir locks it.

```
python build_rig.py                                   # pieces, SVG, build/rest.png, build/face.png, build/report.json
npx tsx ../../../packages/cli/src/bin.ts import rasel-side-rig.svg --name raselSide -o rasel-side-rig.toon.json
python make_walktest.py                               # adds IK legs, the walk clip, blink and mouth visemes; writes walktest.scene.json
npx tsx ../../../packages/cli/src/bin.ts check walktest.scene.json
```

## What comes from where
| Piece | Source |
|---|---|
| head (cap, hair, face to the jaw) | the locked sheet's own pixels, cut |
| body | Gemini `05-side-body`, placed from the sheet's silhouette widths (scale 0.33; the edge registration was weak) |
| arms, hands (relaxed, open, fist, point, wave) | Gemini `06-side-arms`, drawn lying down and stood upright; the upper arm registered on the sheet (scale 0.33) |
| legs: thigh, shin, foot, toes | Gemini `07-side-legs` (already facing right) |
| eyes open / half / closed / wide, 6 mouths | Gemini `08-side-face`, registered on the sheet's eye and mouth |

## Walk test (`make_walktest.py`)
- Walk: 0.92 s cycle, 100 px step, the heel rolls; then he turns to the camera (the front rig), talks, turns back and walks out.
- `toon check` 0 errors; video QA passed (8.5 s, 102 ms/frame on this PC).

## Known limits (for the lock review)
- His legs are a little thinner than the sheet's, and the shoe is guessed: the sheet's shoe is cut off at the bottom.
- Faint joins at the neck and the shorts' leg.
