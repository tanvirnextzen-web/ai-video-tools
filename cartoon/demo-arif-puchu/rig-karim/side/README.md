# Karim side cut-out rig (NOT locked, candidate)

Karim seen from the side, facing right, so `walkTo` and `face` can flip the rig to walk left.
Built from the locked sheet `assets-library/characters/karim-chacha-right.png (278x739)` plus the Gemini side candidates in
`assets-library/candidates/`, by the shared builder `tools/layers/side_rig.py`, with the config in
`build_rig.py`. Nothing here is used in an episode until Tanvir locks it.

```
python build_rig.py                                   # pieces, SVG, build/rest.png, build/face.png, build/report.json
npx tsx ../../../packages/cli/src/bin.ts import karim-side-rig.svg --name karimSide -o karim-side-rig.toon.json
python make_walktest.py                               # adds IK legs, the walk clip, blink and mouth visemes (flat feet); writes walktest.scene.json
npx tsx ../../../packages/cli/src/bin.ts check walktest.scene.json
```

## What comes from where
| Piece | Source |
|---|---|
| head (hair, face, moustache) | the locked sheet's own pixels, cut |
| gamchha (back drape and front end) | the locked sheet's own pixels: its red checks cut out of the sheet (`overlays`), as two pieces on bones `cloth_gamchha_back` and `cloth_gamchha_front` |
| body (shirt and lungi) | Gemini `11-right-body`, registered (scale 0.42) |
| arms, hands | Gemini `12-right-arms`, stood upright (`rotate: "auto"`) |
| legs: shin + sandal | Gemini `07-side-legs` row 2, mirrored: cloth legs under the lungi |
| eyes, 6 mouths | Gemini `14-right-face` |

## Walk test (`make_walktest.py`)
- Walk: small steps (70 px), feet kept flat under the lungi; he turns to the camera, talks, turns back and walks out.
- `toon check` 0 errors; video QA passed (10.5 s).

## Known limits (for the lock review)
- The gamchha swings as two stiff pieces on springs (from the shoulder and from the neck): it lags a start or a stop and settles in about two swings. It does not bend along its length, and it swings at most about 20° (the spring's soft `limit`), so a run or a fall does not throw it round. The body placement is pinned in `build_rig.py` (the 6 GB search's result).
- The lungi doesn't swing as he walks.
- The sheet's feet are cut off at the bottom, so the sandals are Gemini's at a measured scale.
