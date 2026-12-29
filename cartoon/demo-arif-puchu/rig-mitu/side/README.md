# Mitu side cut-out rig (NOT locked, candidate)

Mitu seen from the side, facing right, so `walkTo` and `face` can flip the rig to walk left.
Built from the locked sheet `assets-library/characters/mitu-right.png (265x701)` plus the Gemini side candidates in
`assets-library/candidates/`, by the shared builder `tools/layers/side_rig.py`, with the config in
`build_rig.py`. Nothing here is used in an episode until Tanvir locks it.

```
python build_rig.py                                   # pieces, SVG, build/rest.png, build/face.png, build/report.json
npx tsx ../../../packages/cli/src/bin.ts import mitu-side-rig.svg --name mituSide -o mitu-side-rig.toon.json
python make_walktest.py                               # adds IK legs, the walk clip, blink and mouth visemes (flat feet); writes walktest.scene.json
npx tsx ../../../packages/cli/src/bin.ts check walktest.scene.json
```

## What comes from where
| Piece | Source |
|---|---|
| head (hair, face, the braid and its bow) | the locked sheet's own pixels, cut |
| body (the frock to its hem) | Gemini `05-side-body`, registered (scale 0.285) |
| arms, hands | Gemini `06-side-arms`, stood upright along their own long axis (`rotate: "auto"`) |
| legs: shin + sandal | Gemini `07-side-legs` row 2: **cloth legs**, each piece cut at the ankle into a shin and a foot; the thigh is a bone with nothing drawn, under the frock |
| eyes, 6 mouths | Gemini `08-side-face` |

## Walk test (`make_walktest.py`)
- Walk: small steps (70 px), feet kept flat under the frock; she turns to the camera, talks, turns back and walks out.
- `toon check` 0 errors; video QA passed (10.5 s).

## Known limits (for the lock review)
- The frock is one piece: it doesn't swing as she walks (Gemini's three walking skirts, `07` row 1, are not used yet).
- The braid moves with the head only (the braid pieces in `08` row 1 are not used yet).
- The hand at rest is Gemini's loose fist; the sheet's hand is a little more open.
