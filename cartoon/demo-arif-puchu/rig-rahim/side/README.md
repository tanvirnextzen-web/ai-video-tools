# Rahim Dadu side cut-out rig (NOT locked, candidate)

Rahim Dadu seen from the side, facing right, so `walkTo` and `face` can flip the rig to walk left.
Built from the locked sheet `assets-library/characters/rahim-dadu-left.png (287x706): the left sheet is the one facing right` plus the Gemini side candidates in
`assets-library/candidates/`, by the shared builder `tools/layers/side_rig.py`, with the config in
`build_rig.py`. Nothing here is used in an episode until Tanvir locks it.

```
python build_rig.py                                   # pieces, SVG, build/rest.png, build/face.png, build/report.json
npx tsx ../../../packages/cli/src/bin.ts import rahim-side-rig.svg --name rahimSide -o rahim-side-rig.toon.json
python make_walktest.py                               # adds IK legs, the walk clip, blink and mouth visemes (flat feet, the cane arm held still); writes walktest.scene.json
npx tsx ../../../packages/cli/src/bin.ts check walktest.scene.json
```

## What comes from where
| Piece | Source |
|---|---|
| head (crown, white hair, glasses, beard) | the locked sheet's own pixels, cut |
| body (kurta and lungi) | Gemini `05-side-body`, placed by silhouette overlap with the sheet (scale 0.412; the edge registration scored only 0.26) |
| arms, hands | Gemini `06-side-arms`, stood upright; the near arm bent forward at the elbow (`bend`, 55°) with the cane grip hand (`r3c1`) as its rest hand |
| cane | Gemini `06-side-arms` `r4c1`, on its own bone from the grip, kept upright and scaled to reach the floor (`props`) |
| legs: shin + sandal | Gemini `07-side-legs` row 2: cloth legs under the lungi |
| eyes, 6 mouths | Gemini `08-side-face` |

## Walk test (`make_walktest.py`)
- Walk: slow small steps (1.1 s cycle, 56 px), feet flat, the cane arm held still (`hold=True`); he turns to the camera, talks, turns back and walks out.
- `toon check` 0 errors; video QA passed (14 s).

## Known limits (for the lock review)
- The cane moves with his hand: it is not planted on the ground at each step.
- The cane is a little thicker than the sheet's, and his hand sits a little higher.
- The eye patches are small behind the glasses: check them on `build/face.png` before the lock.
