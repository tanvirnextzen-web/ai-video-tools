# Mini side cut-out rig (NOT locked, candidate)

Mini seen from the side, facing right, so `walkTo` and `face` can flip the rig to walk left.
Built from the locked sheet `assets-library/characters/mini-left.png (401x658), mirrored` plus the Gemini side candidates in
`assets-library/candidates/`, by the shared builder `tools/layers/side_quad.py`, with the config in
`build_rig.py`. Nothing here is used in an episode until Tanvir locks it.

```
python build_rig.py                                   # pieces, SVG, build/rest.png, build/face.png, build/report.json
npx tsx ../../../packages/cli/src/bin.ts import mini-side-rig.svg --name miniSide -o mini-side-rig.toon.json
python make_walktest.py                               # adds IK legs, the walk clip, blink (when it has eyes), visemes and tail sway (a hop); writes walktest.scene.json
npx tsx ../../../packages/cli/src/bin.ts check walktest.scene.json
```

## What comes from where
| Piece | Source |
|---|---|
| head (ears, face), tail | the locked sheet's own pixels, cut |
| body (with the folded front paws) | Gemini side body, resized to the sheet |
| hind legs, thigh and foot | Gemini `04-side-parts`. **Hind legs only:** Gemini's front legs are a standing rabbit's, twice the sheet's, and the body already draws the folded front paws |
| mouths closed / open / nibble | Gemini `04-side-parts`, registered |

## Walk test (`make_walktest.py`)
- Walk: a hop (0.6 s cycle, 60 px, 26 px high), both hind feet push together, nose up on the push and down on the landing.
- `toon check` 0 errors; video QA passed (8.1 s).

## Known limits (for the lock review)
- No eye pieces yet (`05-side-face` is still missing from Gemini), so she doesn't blink.
- A dark curve on her chest: the Gemini body's front-paw line.
- The folded front paws don't move.
