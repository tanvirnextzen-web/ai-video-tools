# Bhulu side cut-out rig (NOT locked, candidate)

Bhulu seen from the side, facing right, so `walkTo` and `face` can flip the rig to walk left.
Built from the locked sheet `assets-library/characters/bhulu-left.png (435x508), mirrored` plus the Gemini side candidates in
`assets-library/candidates/`, by the shared builder `tools/layers/side_quad.py`, with the config in
`build_rig.py`. Nothing here is used in an episode until Tanvir locks it.

```
python build_rig.py                                   # pieces, SVG, build/rest.png, build/face.png, build/report.json
npx tsx ../../../packages/cli/src/bin.ts import bhulu-side-rig.svg --name bhuluSide -o bhulu-side-rig.toon.json
python make_walktest.py                               # adds IK legs, the walk clip, blink (when it has eyes), visemes and tail sway; writes walktest.scene.json
npx tsx ../../../packages/cli/src/bin.ts check walktest.scene.json
```

## What comes from where
| Piece | Source |
|---|---|
| head, tail | the locked sheet's own pixels, cut |
| body | Gemini side body, resized to the sheet |
| four legs, upper and lower | Gemini `04-side-parts`, scale set from the leg and paw size (0.235-0.25) |
| mouths closed / bark / tongue | Gemini `04-side-parts`, registered on the sheet's mouth |

## Walk test (`make_walktest.py`)
- Walk: a 0.72 s trot, 60 px step, the tail wags (10°); a bark on the "talk" beat.
- `toon check` 0 errors; video QA passed (11.2 s, 51 ms/frame on this PC).

## Known limits (for the lock review)
- No eye pieces yet (`05-side-face` is still missing from Gemini), so he doesn't blink.
- The legs are a little thinner and shorter than the sheet's; the bark mouth is small.
