# apps/para: Shimulpara in 3D, rendered as staging sets

The whole village is one map, [`assets-library/para/shimulpara.para.json`](../../assets-library/para/shimulpara.para.json):
roads and lanes, the tea stall, Arif's yard, the pond and its ghat, the crossroads, the mosque, the bazaar,
the school and its playing field, the canal with its bamboo bridge (sanko), houses along the lanes, paddy all
round, trees, poles, fences and a treeline. Arif's house and the kitchen are hollow: there are cameras inside. It is built from code (three.js low-poly, toon shading and ink
outlines); there are no 3D model files.

A **spot** is a place in the map with its marks (where the cast stands, in metres) and a few named
**views** (cameras). Each view is rendered once into a set that `tools/staging` uses like any other:

- `assets-library/sets/para-<spot>-<view>.set.json`: world 3840x1080, floor and horizon measured from
  the camera, marks projected from the map. Characters keep their locked 2D rigs and stand on it.
- `assets-library/para/plates/<key>/<light>-<pass>.png` (not in git): a cylindrical panorama per light
  (`day`, `evening`, `grey`, `night`) and pass (`world`; `front`, for things the cast stands behind like
  the stall counter; `fg`, for things nearer than the cast).

The set picks its plate from the scene's mood and weather (`grey` for cloudy, rain, storm, fog), so
day/night and weather work as on every other set; the sky, sun, moon, clouds and stars stay vector.

## The painted look

Made to read like the painted backgrounds of Bangla TV cartoons (measured against the Ssoftoons
reference: dense detail, few flat areas, no outline on the background so the outlined cast stands out).
Ideas from andrewtdiz/anime-meadow (MIT), written anew here:

- tree and bush crowns (`kit.ts` `foliage`): a soft noisy core plus leaf-spray cards set round it by the
  golden angle, each card lit by the crown's normal (lit top, dark underside), cut out by an opaque leaf mask
- the treeline: the same crown, instanced round the horizon
- the ground (`groundTex`): canvas-painted patches, specks, grass blades or pebbles and cracks, tiled 7 m
- yard dressing in the map's `scatter` (tufts, stones, leaf litter) and items (`flowers`, `litter`)
- thin ink (2.2 px), haze from 24 to 420 m, and dark leaves at the frame's edges outdoors (`page.ts`)
- painted cumulus clouds (`cli.ts` `clouds`): puffs on a flat shaded base with a lit top, plus a low bank
- a warm sun and a cool teal sky light by day, so sides in shade turn cool instead of grey; a deep blue
  sky at the top fading to pale at the horizon (`page.ts` `LIGHTS.day`, `cli.ts` `SKY`)
- grass tufts of thin blades, dark at the root and bright at the tip; grit, pebbles and stones on dirt
- six tree shapes (`kit.ts` `TREE_SHAPES`: round, tall, wide, tiered, droop, lean), each crown tinted by
  its seed (`leafTint`); rocks from a displaced icosphere with moss on the faces that look up (`rock`)
- the ground mixes two more colours by world-space noise (`mixGround`: lush grass and sand; damp and
  grass-creep on dirt); far hills round the horizon (the map's `hills`); a mist band at the horizon; a bloom
- a weir on the khal (`weir`): the falling sheet and foam

What moves is drawn over the still plate by `tools/staging/live.py`, from anchors each plate records in
its set (`live`: tufts near the camera, which are left out of the plate, crowns, the weir's corners, the
sun, the horizon, and `mask.png`, where the water and the fall are): grass bending in the wind and
parting round feet (nearer tufts have more blades), glints only on the water, the fall's streaks and
foam, birds, butterflies, shimul petals, cloud shadows, sun shafts, and the reveal (grey to colour).
`--live lite` or `off` for a slow CPU. anime-meadow (MIT, © andrewtdiz) gave the ideas (wind bend and
parting, crown + leaf scatter, formula rocks with moss, noise ground, cloud shadows, light shafts,
bloom, the reveal wave); none of its code or its Clay Engine is used, the code here is written anew.

Every set records `source.code`, a hash of the map and the para code. `tools/staging/para.py` renders a
set again when it no longer matches, so a change to the look reaches cached auto views by itself.

## Places (spots)

| spot | what | views |
|---|---|---|
| `cha-dokan` | Karim's tea stall | front, side, reverse, wide |
| `uthan` | Arif's yard | front, reverse, side |
| `baranda` | the veranda of Arif's house (raised floor) | along, east |
| `ghorer-bhitor` | inside Arif's house: chouki, almirah, table and lamp | room, bed |
| `rannaghar` | inside the kitchen: chula, pots, firewood | chula, door |
| `pukur-par` | the pond and its ghat | bank, along, from-water |
| `rastar-mor` | the crossroads | east, south, west |
| `gramer-rasta` | the village road | along, across |
| `masjid` | the mosque north of the road | front, side, gate |
| `bazar` | four shops and umbrella stalls | lane, east, road |
| `school` | the primary school and its flag | front, side, corner |
| `math` | the playing field, two bamboo goals | side, end, corner |
| `khal-par` | the canal and its bamboo bridge | bank, along, across |

A spot can say `"floor": 0.35` (its people and cameras stand on a plinth or a veranda) and `"indoor": true`
(its sets say so, and a scene there keeps the weather's light and sound but no rain, leaves or fog). An
indoor orbit has a `box` (auto cameras stay inside the room), `near` (the nearest a mark may be) and a
wider `fov`. Things near the camera are drawn over the cast, but never through a wall (a depth pre-pass).

## Fresh cameras

A staging can ask for a camera nobody chose:

```
"set": "para:cha-dokan/reverse"                  named view
"set": {"para": "uthan", "view": "auto"}         a new camera around the spot, seeded by the scene's file name
"set": {"para": "uthan", "view": "auto", "seed": 3}
"set": {"para": "uthan", "from": [2, -40], "look": [0, -56], "eye": 1.3}
```

`auto` tries cameras on the spot's `orbit` until everyone the staging puts on a mark fits a wide shot,
then caches the set in `assets-library/para/cache/` (gitignored). Each episode gets its own camera; the
same episode always gets the same one.

## Commands (from `cartoon/apps/para`)

```
npx tsx src/cli.ts list                               spots and views
npx tsx src/cli.ts plates [--spot s] [--view v]       render named views (skips any whose map/code hash is unchanged)
npx tsx src/cli.ts auto --spot uthan --seed 7 [--need left,right]
npx tsx src/cli.ts view --spot uthan --from 2,-40 --look 0,-56
```

From `cartoon/tools`: `python -m staging para` lists the spots, and `python -m staging para look para:uthan/front --light night`
writes a JPG of a set with its marks to `.scratch/para/`.

## CPU

Rendering runs in Remotion's headless Chrome with SwiftShader (software WebGL), so no GPU is needed
(`--gpu` uses one if there is one). A panorama is built from 24 narrow strips so each WebGL draw stays small.

- one named view, 4 lights, at `--res 1.5` (default): about 2 min on this PC with the painted look
  (about 30 s a light; it was 14 s for all four before the leaf cards)
- this happens once per view; episodes reuse the plates
- in a scene the build crops each plate to what the camera ever sees: a 1280x720 frame took 394 ms
  (the hand-drawn vector set: about 270 ms)

## Status

All para art is new and every para set is `"status": "draft"` until Tanvir locks the look. Characters,
backgrounds and props that are locked are not changed by any of this.
