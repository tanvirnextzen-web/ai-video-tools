# Puchu side cut-out rig (NOT locked, candidate)

Puchu seen from the side, facing right, so `walkTo` and `face` can flip the cat to walk left.
Built from the locked sheet `assets-library/characters/puchu-left.png` (439x519), mirrored, plus the
Gemini side candidates `assets-library/candidates/puchu-layers/` by the shared builder
`tools/layers/side_quad.py`, with the config in `build_rig.py`.

```
python build_rig.py                                   # pieces, SVG, build/rest.png, build/face.png, build/report.json
npx tsx ../../../packages/cli/src/bin.ts import puchu-side-rig.svg --name puchuSide -o puchu-side-rig.toon.json
python make_walktest.py                               # adds the walk clip, IK, blink, visemes, tail sway; writes walktest.scene.json
npx tsx ../../../packages/cli/src/bin.ts check walktest.scene.json
```

## What comes from where
| Piece | Source |
|---|---|
| head (ears, face, whiskers), tail | the locked sheet's own pixels, cut |
| body | Gemini side body, resized to the sheet and clipped to the sheet's silhouette |
| four legs, upper and lower (`fN fF bN bF`) | Gemini `04-side-parts`; the lower piece registered on the sheet's leg (near legs NCC 0.89 / 0.78, far legs 0.13 / 0.10, checked by eye), the upper hung from the knee and clipped to the silhouette; every paw moved down onto the ground |
| eyes open / half / closed / wide | Gemini `05-side-face` row 1, registered on the sheet's eye (scale 0.263, NCC 0.25, checked by eye on `build/face.png`) |
| mouths closed / meow / tongue | Gemini `04-side-parts` (`side_mouth_*`), registered (scale 0.463, NCC 0.64). The mouths in `05-side-face` row 2 are front-view muzzles and are not used |

## Rig
- **Bones:** body (hips to shoulders); head; tail; `leg_*` / `low_*` for each of the four legs.
- **IK:** `legfN`, `legfF` (bend -1), `legbN`, `legbF` (bend 1).
- **Switches:** `eyes` (open, half, closed, wide), `mouth` (rest, closed, meow, tongue).
- **Visemes:** X rest, A/F/G closed, B–E meow, H tongue.
- **Behaviours:** blink, breathe, tail sway.
- **Physics:** the tail on a spring (`side_walk.TAIL_SPRING`): it trails a start, a stop and a hop and swings back, at most about 35° (the spring's soft `limit`).

## Walk test (`make_walktest.py`)
- **Walk clip:** a 0.8 s cycle, 52 px step, stance 0.62, legs in walk order (hind near, front near, hind far, front far); the body bobs, the head and tail counter-move.
- **Stride:** = step / stance, so the paws don't slide.
- **The turn:** a quick body squash, then the flip, then a spring back. The body bone points along the cat, so `scaleX` is its length.
- **Checks:** `toon check` 0 errors; video QA passed (13.5 s, 63 ms/frame on this PC).

## Known limits (for the lock review)
- **The hind thigh arc is painted over:** the Gemini body closes its haunch and shoulder with a dark line where
  the legs join; `side_quad._hide_joins` paints it with the fur beside it (not cut away, so a swinging leg opens no
  notch). A faint lighter trace of it is left.
- **The neck and tail joins** fade over 4 px (`rigkit.soft_cut`); a faint step is left at the tail root.
- **The walk and run sink the body** a little (`CROUCH`, from the legs' reach): the legs are drawn near straight,
  so a paw half a step away is out of reach at full height and would skate.
- **At rest** the cat stands on four straight legs; the locked sheet shows a mid-step pose.
- **The far legs' registration is weak**; they are placed by the near legs' scale.
- **No ear movement** yet (the `ear` candidate is not used).
