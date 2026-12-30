# Ma side cut-out rig (NOT locked, candidate)

Ma seen from the side, facing right, so `walkTo` and `face` can flip the rig to walk left.
Built from the locked sheet `assets-library/characters/ma-left.png (231x730): the left sheet is the one facing right` plus the Gemini side candidates in
`assets-library/candidates/`, by the shared builder `tools/layers/side_rig.py`, with the config in
`build_rig.py`. Nothing here is used in an episode until Tanvir locks it.

```
python build_rig.py                                   # pieces, SVG, build/rest.png, build/face.png, build/report.json
npx tsx ../../../packages/cli/src/bin.ts import ma-side-rig.svg --name maSide -o ma-side-rig.toon.json
python make_walktest.py                               # adds IK legs, the walk clip, blink and mouth visemes (flat feet); writes walktest.scene.json
npx tsx ../../../packages/cli/src/bin.ts check walktest.scene.json
```

## What comes from where
| Piece | Source |
|---|---|
| head (hair, bun, face, earring) | the locked sheet's own pixels, cut |
| pallu down her back | the locked sheet's own pixels, behind the body (`overlays`, `under`), on bone `cloth_pallu` |
| body (blouse and saree to its hem) | Gemini `05-side-body`, registered (scale 0.40) |
| arms (with the bangles), hands | Gemini `06-side-arms`, stood upright (`rotate: "auto"`) |
| legs: shin + sandal | Gemini `07-side-legs` row 2: cloth legs under the saree |
| eyes, 6 mouths | Gemini `08-side-face` |

## Walk test (`make_walktest.py`)
- Walk: small steps (70 px), feet kept flat under the saree; she turns to the camera, talks, turns back and walks out.
- `toon check` 0 errors; video QA passed (10.5 s).

## Known limits (for the lock review)
- The pallu swings from the shoulder on a spring (it trails a start or a stop), at most about 20° (the spring's soft `limit`). The saree's hem does not move (Gemini's walking saree poses, `07` row 1, are not used yet).
- Her near arm hangs a little behind the sheet's (the sheet's arm bends forward a little).
- The "wide" eye is Gemini's white round eye: check it on `build/face.png` before the lock.
