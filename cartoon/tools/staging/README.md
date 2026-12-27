# tools/staging: sets, marks and shots as data

A scene's place, who stands where and what the camera does are data, not code. An episode writes a
`*.staging.json`; `staging.build` turns it into the base of a toon-scene: the set's layers, the cast
on their marks at the set's scale, contact shadows, light, and camera tracks measured from where
everyone stands. The episode's script then adds the performance (tracks, props, `script`).

Change the set, a mark or a shot and the scene re-frames itself. Nothing is keyed by hand.

```
cd cartoon/tools
python -m staging sets                                   # the library: each set, its status and marks
python -m staging shots ../demo-arif-puchu/pilot-akp/pilot.staging.json    # the planned shots
python -m staging build ep.staging.json -o ep.scene.json # a base scene (rest poses), for stills
```

From Python (an episode script):

```python
sys.path.insert(0, "<cartoon>/tools")
import staging
base, info = staging.build(json.load(open("ep.staging.json")), "ep.scene.json", duration=DUR, lines=SLOTS)
info["placed"]["arif"]   # x, y (feet), height, width, scale, z: where the performance starts from
info["set"].mark("counter-top")   # a prop's place on the set
```

`demo-arif-puchu/pilot-akp/make_pilot.py` is the worked example: its scene matches the hand-made
one (places, props, script), with the camera now measured.

## Sets: `assets-library/sets/<id>.set.json`

| Field | |
|---|---|
| `world` | the set's size in world px; `bounds` the part the camera may show (default all of it) |
| `layers` | `{id, z, parallax, art}` (vector) or `{id, z, parallax, image, width, height}` (a PNG under `assets-library/`, embedded whole, never split or resampled) |
| `floor` | `y` the reference feet line, `horizon` (null: a flat floor), `unit` the cast's size on this set |
| `marks` | named places `{x, y, z?, shadow?}`: feet positions (and prop places) |
| `lighting`, `focus`, `background` | the scene's light, depth-of-field focus depth, fallback colour |
| `status` | `ready`, or `draft` (a warning on every build) |

Scale follows the floor: a figure is `cast.height × floor.unit × (y − horizon) / (floor.y − horizon)`
tall, so someone upstage is smaller and drawn behind (z from y unless a mark says).

| Set | Status | Art |
|---|---|---|
| `tea-stall-vector` | ready | vector layers (not locked art); the counter front is a layer, so Karim can stand behind it |
| `cha-dokan`, `uthan`, `gramer-rasta`, `rannaghar` | draft | the locked backgrounds as one image each: everyone stands in front of all of it. Floor and marks measured by eye on a 100 px grid: tune them on stills first |

Unknown fields anywhere (set, layer, mark, staging, shot, move) are errors.

## The cast: `assets-library/sets/cast.json`

Per character: `rig` (the toon.json), `height` (set units), `rigHeight` / `rigWidth` (the drawn
figure on its rig, rig px) and `kind` (`human` or `quad`).

## Shots

`{"at": s, "type": ..., "on": [cast ids], "move": {...}, "blur": px, "place": "left"|"right"|"center", "panTo": [...]}`

| Type | Frames |
|---|---|
| `establish` | the whole set (its bounds) |
| `wide` | the subjects head to toe with room |
| `full` | head to toe, tight |
| `two`, `group` | from the knees up |
| `medium` | from the hips up |
| `close` | a human's head and shoulders; a quad's whole body |

- **Moves.** Every shot moves a little (the defaults per type, or `move`): `push` / `pull` (a share
  of the zoom), `truck` (a share of the frame width, negative to the left). A move is planned so
  the subjects stay in the frame from its first frame to its last.
- **Pans.** `panTo` (cast ids or set marks): the shot opens on `on` and travels to them at one zoom.
- **Cuts** are hard cuts (keys 0.01 s apart).
- **Errors:** a shot under 0.4 s, a jump cut (same subjects, nearly the same framing), a subject cut
  by the frame's side or top, an unknown cast id or mark.
- **Warnings:** someone else half in the frame (staging_qa would fail it), a line spoken out of the
  shot (mark a deliberate voice off with `"offscreen": true` on the line), a draft set.
- **Placement.** Without a `place`, the planner tries the centre, then the left and the right third,
  to keep a bystander whole or out.
- **`"shots": "auto"`** covers the `lines` the way a sitcom does:
  - a wide on everyone first;
  - a cut just before a line whose speaker is not the shot's subject: a close-up on a lone speaker,
    a two-shot with the one spoken to (`to`), the wide again for `"to": "all"`;
  - no shot shorter than 1.6 s;
  - a bystander the framing cannot leave out joins the shot.

Check every staging on stills before a render (`toon render scene.json --time t -o f.png`), then
`tools/qa/staging_qa.py` on the finished scene.

## Panoramas

A set may be wider than the frame (e.g. `world: [5760, 1080]`). Pans and trucks then show different
parts of the place from shot to shot, so a location does not read as the same still picture. For
parallax, give a panorama its far and near parts as separate layers (sky, the set, a foreground strip)
at different `parallax`. Art for them is requested in
`assets-library/sets/GEMINI-PANORAMA-REQUEST.md` and needs Tanvir's lock before a set uses it.
