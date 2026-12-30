# tools/staging: an episode as data

**The daily way:** one short `cartoon/stories/<id>.story.json` and
`python -m staging daily ../stories/<id>.story.json [--twos]` (see [stories/README.md](../../stories/README.md)): it writes
the two files below, the scene, a checked muted video and a report. The rest of this page is what is underneath.

An episode is two files and no code:

- `<ep>.staging.json`: the set, who stands on which mark, the shots (or `"auto"`), the time of day
  and the weather (`mood`, `weather`: one each, or a timeline).
- `<ep>.episode.json`: the lines (the voices give their lengths), the props on their marks, and the
  beats (`tap`, `fly`, `point`, `shock`, `catch`, `emote`, `look`) tied to the lines.

`staging.build_episode` turns them into a finished toon-scene: the set's layers, the cast on their
marks at the set's scale, contact shadows, the light and weather of the sky, the set's life (smoke, drifting
clouds), camera tracks measured from where everyone stands, the performance, the mouths on the
voices, and a sound sidecar (`<ep>.sfx.json`) for the mix.

Change the set, a mark, a shot or a line's length and everything re-stages itself. Nothing is keyed
by hand and nothing names a pixel.

```
cd cartoon/tools
python -m staging sets                                   # the library: each set, its status and marks
python -m staging shots ../demo-arif-puchu/pilot-akp/pilot.staging.json    # the planned shots
python -m staging build ep.staging.json -o ep.scene.json # a base scene (rest poses), for stills
python -m staging episode ep.episode.json -o ep.scene.json # the whole scene (+ ep.sfx.json)
python -m staging para                                   # the 3D para: spots, views, marks
```

`demo-arif-puchu/pilot-akp/pilot.episode.json` is the worked example; `make_pilot.py` only calls
`build_episode`.

## Episodes: `<ep>.episode.json`

```json
{
 "staging": "ep.staging.json",
 "voices": "voice-timeline.json",
 "mood": "afternoon",
 "duration": {"line": "a1", "end": true, "offset": 1.9},
 "shots": [{"at": 0, "type": "wide", "on": ["karim", "arif", "puchu"]},
           {"at": {"line": "p2", "offset": -0.4}, "type": "close", "on": ["puchu"]}],
 "props": [{"id": "magnet", "kind": "magnet", "mark": "ground-front", "shadow": true},
           {"id": "spoon1", "kind": "spoon", "mark": "counter-top", "dx": 34}],
 "lines": [{"id": "p1", "actor": "puchu", "text": "...", "at": 0.6, "duration": 1.35},
           {"id": "k1", "actor": "karim", "text": "...", "after": "p1", "gap": 0.6, "to": "puchu"}],
 "beats": [{"do": "tap", "who": "puchu", "line": "p1", "offset": -0.05},
           {"do": "fly", "prop": "spoon1", "to": "magnet", "over": "arif", "heap": true, "line": "p1", "offset": 1.0}]
}
```

- **A time** is seconds, or `{"line": id, "end": bool, "offset": s}`. Lines, beats, shots and the
  duration can all name a line, so a voice that comes in longer moves everything after it.
- **A place** (`to`, `at`, `over`, `tug`) is a cast id, a prop id, a set mark or `[x, y]`.
- **A line** has `at`, or `after` (another line's id, default the one before) and `gap`. With
  `voices`, its length and mouth cues come from the voice (matched by its text); without, from
  `duration` and the text (`tools/layers/bn_visemes.py`). `to` says who it is said to (a cast id, or
  none: out front).
- **Props** come from [props.json](../../assets-library/sets/props.json) by `kind` (art, scale,
  rotation at rest, z, size, sounds), placed on a set mark (`dx`, `dy`) or at `x`, `y`.

Beats, each keyed the way an animator keys it: a wind-up 2-3 frames before the move, an overshoot
as it lands, a settle; the body squashes before and stretches into it; the forearm drags behind
the upper arm. A beat can start before the last one has finished: it goes on from the pose held.

| `do` | Fields | What it does |
|---|---|---|
| `tap` | `who` (a quad) | The front paw (leg_L) comes up and slaps down; the body rises and squashes. |
| `fly` | `prop`, `to`, `over`, `spin` (turns), `land` (degrees from flat), `heap`, `duration`, `silent` | The prop wobbles, then flies along an arc (over `over`), turns over and lands. `heap`: a shadow under the pile darkens with each landing. Sounds come from the prop's kind. |
| `point` | `who`, `at`, `hand`, `duration` | The arm is solved (IK, from the rig's skeleton) to point at the place, a little above shoulder height. The body leans that way; the head looks. |
| `shock` | `who`, `duration` | Both hands up open beside the head, the second three frames after the first, a lean back, brows up, mouth open (if the voice is not using it). |
| `catch` | `who`, `prop`, `hold`, `tug`, `hand`, `heap` | The prop flies off its place into the hand at the beat's time (onto the rig's grip anchor), is held for `hold` s, tugged towards `tug` in jerks (the body pulled after it, the other arm out for balance, an angry face), then slips out and flies on to `tug`. |
| `emote` | `who`, `face` (`smile`, `happy`, `surprised`, `angry`, `sad`), `duration` | Brows and mouth switch to the face's drawings, if the rig has them; the mouth is left to the voice while the actor talks. |
| `look` | `who`, `at`, `duration` | An explicit look, over the automatic ones. |
| `walk` / `run` | `who`, `to` (a mark, a cast id or `[x, y]`) | The front drawing hands over to the side rig (`<id>_side`: a narrow squash, an opacity swap, a spring), which walks there with its walk or run clip at the speed its stride gives (the feet keep to the ground; its scale and z follow the set's depth), then hands back. To a cast id: it stops beside them, by the side drawing's reach at its size there (their depth). Longer than `LONG` (3.4 s): two legs with a camera cut between (each `LEG` s at speed, the cut on a frame; walkTo's `rampOut` / `rampIn` 0 there, so the feet do not skate at the cut). The shadow follows. |
| `fall` | `who`, `side` (`back`, `front`), `from`, `hold` | Hands over to the side rig, faces `from` (or the nearest), falls (`hit`), lies `hold` s, gets up, hands back; a thud. The camera holds a wide on it. A fall timed while its walker is still on the way waits until it has arrived. |
| `sit` / `stand` | `who` | The side rig sits: a person on the ground with the legs out (IK); a cat or dog on its haunches; a rabbit lower. Not for a rig with a long cloth over its legs (an error). `stand` reverses it and hands back. |

**Side rigs are candidates** (`demo-arif-puchu/rig-<name>/side/`, `"side"` in `cast.json`): until
Tanvir locks them, an episode with these beats is a test. While an actor is away on its side rig,
lines and faces go to the side drawing (`say` is split at the hand-overs); a gesture beat is an error.
Staging QA treats `<id>` and `<id>_side` as one character.

Automatic, with no beat:

- **Looks:** each head turns (a front-view tilt, never past 3.5°) to what holds its attention. In
  order: what it was told to look at, a prop in the air, then whoever speaks. A speaker looks at
  whoever the line is said `to`, or out front. After 1.2 s with nothing to look at, it comes back to the
  front. Every turn has an anticipation the other way and a pass.
- **Talking:** the head accents the stressed beats of its own lines with a small tilt.
- **Animals:** tails swish all the time, harder for a second after something happens near them;
  ears flick on events and on some of the others' lines.
- **Joints:** the elbow patches and Puchu's tail joint are sampled from the bones after the build
  (`tools/layers/rigkit.py`).

## Light and life

Time of day and weather (`weather.py`), in the staging or the episode (the episode's win):

```jsonc
"mood": "evening",                                   // morning day afternoon evening night
"weather": "rain",                                   // clear cloudy drizzle rain storm fog windy
// or a timeline; "at" is a time or a line ({"line": "k2"}), "over" how long the change takes
"mood": [{"at": 0, "mood": "afternoon"}, {"at": 12, "mood": "evening", "over": 4}],
"weather": [{"at": 0, "weather": "cloudy"}, {"at": {"line": "k2"}, "weather": "rain", "over": 1}]
```

- **Mood:** a grade, an ambient (darkness) and a vignette over the set's own lighting; a set's
  `"moods"` may override them.
- **Weather:**
  - its own tint, laid over the mood (the darker of the two holds: rain at night stays night);
  - `rain` / `drizzle` / `storm`: rain particles; `windy`: leaves; `fog`: two flat fog layers, one
    behind the set's front, one light haze over all;
  - `storm`: lightning, seeded, every 3.5–6.5 s: the dark lifts and the frame goes white for two
    frames;
  - the wind speeds the set's drifting clouds up;
  - a set's `"weathers"` may override any of them.
- **Changes over time:** a change is keyed on the `lighting.*` and `layers.*.opacity` tracks, and
  rain or leaves start and stop with their stretch.
- **Set layers for some skies:** `"hide": [...]` (moods or weather the layer is not seen in) or
  `"only": [...]` (the ones it is). In `tea-stall-vector` the sun hides at night and behind cloud, a
  night sky with a moon shows only at night, and a grey sky only when it is overcast.
- **Ambience:** the episode's `<out>.sfx.json` gets `"ambience"`: `[{file, from, to, gain}]`, with
  rain over its weather, birds in the morning and crickets at night. The mix is still to loop
  them (audio is off).
- **CPU cost:** no blur, no extra passes. A light section or sky layer the scene never shows is
  left out of it. Rain is at most about 800 drops. A 2 s storm renders in 15 s on this PC, against
  13 s for a clear day.

A set's `"life"`: `particles` (smoke from a kettle or a stove, at a mark) and `drift` (a layer
moving slowly across the shot, e.g. clouds). They run for the whole scene.

## From Python

```python
sys.path.insert(0, "<cartoon>/tools")
import staging
scene, info = staging.build_episode("ep.episode.json", "ep.scene.json")
base, info = staging.build(json.load(open("ep.staging.json")), "ep.scene.json", duration=DUR, lines=SLOTS)
info["placed"]["arif"]   # x, y (feet), height, width, scale, z
info["set"].mark("counter-top")
```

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
    a two-shot with the one spoken to (`to`), the wide again for `"to": "all"`. A two-shot needs
    its pair within `FAR_TWO` (2.2) heights of each other (camera.py); further apart, each gets a
    close-up, so the frame never holds two small people with an empty yard between them;
  - no shot shorter than 1.6 s;
  - a bystander the framing cannot leave out joins the shot;
  - a walk: a wide on the walker and whoever stands by its path (not everyone: a far neighbour would make
    the walker a speck). A long walk's cut frames its last leg the same way. Someone far off who speaks
    meanwhile gets a cutaway close-up, and the shot goes back to the walk (the cutaway may take the
    walk's cut, which then hides the jump);
  - a fall: a wide on the one who falls and whoever is beside it where it lands;
  - a tall frame (9:16) holds fewer people side by side: two people far apart get a close-up each, a
    wide keeps to those near the speaker, and two walks close together are covered one at a time;
  - a jump cut is mended by going in on the walker, a close-up on the speaker, or letting the shot
    before hold on (after a few tries).

Check every staging on stills before a render (`toon render scene.json --time t -o f.png`), then
`tools/qa/staging_qa.py` on the finished scene.

## Panoramas

A set may be wider than the frame (e.g. `world: [5760, 1080]`). Pans and trucks then show different
parts of the place from shot to shot, so a location does not read as the same still picture. For
parallax, give a panorama its far and near parts as separate layers (sky, the set, a foreground strip)
at different `parallax`. Art for them is requested in
`assets-library/sets/GEMINI-PANORAMA-REQUEST.md` and needs Tanvir's lock before a set uses it.

## The 3D para

`"set"` may also be a place in the 3D Shimulpara ([apps/para](../../apps/para/README.md)):
`"para:cha-dokan"`, `"para:uthan/reverse"`, or `{"para": "uthan", "view": "auto"}` for a camera of its
own (seeded by the scene's file name, chosen so the cast on its marks fits a wide shot). Spots:
`cha-dokan`, `uthan`, `pukur-par`, `rastar-mor`, `gramer-rasta`. The set is rendered on first use
(seconds, on the CPU) and then reused. Marks are the spot's (`python -m staging para`); mood and weather
pick the plate's light. Only the part of each plate the shots see goes into the scene.
Demos: `demo-arif-puchu/staging-demo/para-*.staging.json`.
