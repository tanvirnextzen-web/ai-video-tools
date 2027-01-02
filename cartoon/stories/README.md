# stories: one file per episode

A day's video is one short file here, `<id>.story.json`. Everything else is built from it:

```
cd cartoon/tools
python -m staging daily ../stories/<id>.story.json            # 9:16 for Facebook
python -m staging daily ../stories/<id>.story.json --canvas 16:9   # YouTube; --canvas both for the two
python -m staging daily ../stories/<id>.story.json --twos   # on twos: each picture held 2 frames, ~half the CPU
python -m staging daily ../stories/<id>.story.json --live lite   # less of the para moves: a slow machine
```

The output goes to `cartoon/episodes/<id>/` (not in git): `<id>-9x16.mp4`, a QA contact sheet
`<id>-9x16-qa.jpg`, and `report.json` with every step. The video is made only if `toon check`, the
per-frame staging QA and the video QA pass; otherwise the run stops and says why. It is muted (audio
stays off until Tanvir says). Nothing is posted.

What to write (audience, characters, formula, idiom bank) is in [SERIES-BIBLE.md](SERIES-BIBLE.md);
what has been made is in [EPISODES.md](EPISODES.md).

## The format

```json
{
 "id": "ep002-pete-ilish",
 "title": "পেটে ইলিশ",
 "place": "cha-dokan",
 "cast": ["karim", "arif", "puchu"],
 "lines": [
  "arif>karim: চাচা, এক কাপ চা দেন।",
  "karim: দিচ্ছি বাবা। [smile @end]",
  "puchu>arif: আরিফ, তোমার পেটে কি ইলিশ আছে? [surprised who=arif @end]",
  "arif>puchu: আরে না! পেটে ক্ষিধা আছে, মানে খুব খিদে পেয়েছে! [wait 0.6] [point puchu] [shock who=karim @end]"
 ]
}
```

Only `id`, `place`, `cast` and `lines` are needed. The rest:

| field | values | default |
|---|---|---|
| `place` | outside: `cha-dokan` `uthan` `pukur-par` `rastar-mor` `gramer-rasta` `masjid` `bazar` `school` `math` `khal-par` `baranda`; inside: `ghorer-bhitor` (Arif's room) `rannaghar` (the kitchen); or a set id. Inside, the weather is light and sound only (no rain falls) | |
| `view` | `auto` (a new camera for this id) or a named view (`python -m staging para`) | `auto` |
| `cast` | ids: `arif puchu ma karim rahim bhulu mini mitu rasel`; or `{"ma": "door", "arif": null}` to fix marks | marks chosen near each other |
| `mood` | `morning day afternoon evening night`, a timeline, or `auto` | `auto` (seeded by id) |
| `weather` | `clear cloudy drizzle rain storm fog windy`, a timeline, or `auto` | `auto` |
| `canvas` | `9:16` or `16:9` | `9:16` |
| `props` | `[{"id": "magnet", "kind": "magnet", "mark": "front-center"}]` (kinds in `assets-library/sets/props.json`) | none |
| `seed` | a number, for another arrangement of the same id | from `id` |
| `acting` | `false`: no automatic gestures (only the beats written) | `true` |
| `twos` | `true`: drawn on twos, about half the render time (Tanvir chooses) | `false` |
| `ending` | `"cut"`: no iris at the end (the default closes an iris on the last speaker, the cartoon sign-off) | `"iris"` |
| `live` | the para's life (grass in the wind, parting round feet; water glints; the weir's fall; birds, butterflies, shimul petals; cloud shadows; sun shafts): `rich`, `lite` (fewer of each, for a slow CPU) or `off`. `--live` on the command line wins | `rich` |
| `reveal` | the village starts pencil grey and the colour runs over it from the cast outwards: `true` (at 0 s), a time in s, or `false` | `true` |

A line is `actor: text` or `actor>listener: text`, then beats in brackets:

| beat | does |
|---|---|
| `[smile]` `[happy]` `[surprised]` `[angry]` `[sad]` | a face |
| `[shock]` | both hands up, brows up, a lean back |
| `[point X]` `[look X]` | X: a cast id, a prop id or a mark |
| `[tap]` | Puchu's paw slaps down |
| `[fly prop X]` `[catch prop tug=X]` | a prop flies to X; a hand catches it |
| `[wait 0.8]` | a pause before this line |
| `[walk X]` `[run X]` | walk or run to X (a mark, or a cast id: it stops beside them). Long walks are cut short by the camera |
| `[fall]` | falls over and gets up. `side=back` (default) or `front`, `from=X` (what knocked it), `hold=0.9` (s on the ground), `trip=0.4` (a back fall first teeters on its heels that long, then goes down seat first, and sits up before it stands; the people watching stay alarmed until it is up; move an `[fx flowers]` later by as much) |
| `[sit]` `[stand]` | sits on the ground (people: legs out; animals: on their haunches) and gets up. Not Karim, Ma, Mitu, Rahim |
| `[explain X]` | the open palm out towards X (default: the one spoken to), held through the line, beating on the stresses |
| `[think]` `[chest]` `[shrug]` | a fist under the chin; a hand on the chest ("আমি"); both palms out low, shoulders up |
| `[hip]` `[finger X]` `[plead]` | a hand on the hip (angry, sure); one finger raised ("শোন", "আসলে"); both hands pressed together (namaste: "দয়া", "মাফ", "প্লিজ") |
| `[turn X]` | turns to 3/4 facing X (default: the one spoken to) for the line, then back to front. Only people with a 3/4 rig (`q` in cast.json: Arif, Rasel, Mitu, Karim); gestures during a turn use the 3/4 arm |
| `[cheer with=Y,Z]` | both fists up beside the head, pumped twice, a happy face; `with` (cast ids) cheer on the same frames |
| `[insert hands]` `[insert face]` | the camera cuts in on the speaker's hands (a namaste, something held) or eyes half a second into the line, and back. A `[plead]` gets a hands insert and a `[sly]` a face insert by themselves; at most one insert in 8 s |
| `[worried]` `[sly]` | faces: brows up and sad eyes; brows raised, half-closed eyes, a smile |
| `[fist X]` `[no]` | a fist raised at X and shaken, angry brows; the head shakes |
| `[peek X]` | bends down by X to look under / behind it (the side drawing), `hold=1.4` (s), then back up |
| `[cam move]` | the camera for this line (a cut to a new shot where the line starts): `push` `pull` `truck` `pan` `tilt` `pedestal` `handheld` `orbit` `whip` `dolly`, or a preset: `hook` `chase` `shock` `change` `reveal` `tension`. `[cam push 0.2]` sets the amount. See **The camera** below |
| `[fx type]` | a cartoon effect on them: `flowers` (yellow flowers circling the head: চোখে সর্ষে ফুল), `stars`, `surprise`, `exclaim`, `question`, `sweat`, `sparkle`, `hearts`, `anger`, `gloom`, `zzz`, `lightbulb`, `notes`, `dust`, `impact`, `speedLines`, `focusLines`; `duration=2` |

People act on their own: a line with no gesture of its own gets one from its text ("আমি" first: chest; a
question: explain or shrug; "হুম / ভাবি / মনে হয়": think; "দয়া / মাফ / প্লিজ": plead; "শোন / আসলে":
finger; angry: fist or hip; a long line: explain), about a third stay still. On a line of 2 s or more, the
speaker turns to 3/4 about half the time (and the listener often turns back). The one spoken to reacts
with a face (brows up, worried, angry, sly) and, on a "!" or a sad line, up to two others react too, one
after another, never all on the same frame. A beat you write on a line always
wins. `"acting": false` in the story turns this off. While someone gestures, their close-up opens to the
waist so the hands are in. A face you write on a line (`[sad]`, `[sly]` …) holds through the line (up to
3.5 s); the listeners' own reactions are short. Palm, chest, hip, finger and namaste are drawn arms (the locked
`23-hands-talk` sheet), not bent bones, so the hands are always the model sheet's hands. Animals have no arms: their beats are faces, looks, `tap`, walks.

**Show the joke, do not only say it.** The idiom's literal picture must be on screen: the flowers over a
fallen head (`[fx flowers]`), Puchu really running to the cot and looking under it (`[run cot]`, then
`[peek cot]`), a `[fx question]` as he misunderstands. Put the place the action goes to in the cast's
view (a mark the camera sees: the front view of the uthan has no gate, race to the `tubewell`).
A `[fall]` makes the others react by itself (hands up, brows up, a "!" stroke), with a dust puff and a
jolt of the camera. A lone speaker is shown from the waist up, on the third away from the one spoken
to; a line with a face beat (`[surprised]`, `[sad]`, `[happy]`, `[angry]`, `[shock]`) gets a close-up.

`walk`, `run`, `fall`, `sit` and `peek` use the side rigs, which are candidates: Tanvir locks them before a
video with these beats is shown to anyone. While someone walks, falls or sits they can talk, but
not make faces, point, shock, tap or catch (an `[fx]` is fine: it goes on the side drawing). The error says when they are back: move the beat to
`@end` or add a `[wait]`). A `[fall]` during the faller's own walk or run waits until it arrives.

Keep paths clear: someone who walks or runs past another person's spot overlaps them on screen,
and the staging QA stops the video. Send a runner away from the group, or to the far side of the
one it runs to. Someone who is not beside a faller speaks once the fall has landed (a `[wait 3]`): the
camera shows the fall first. A 9:16 frame holds two or three people near each other well; for four or more
spread over the set use `--canvas 16:9`.

Options in a beat: `who=karim` (the doer; the speaker otherwise), `@0.5` (seconds into the line),
`@end`, `@end+0.3`, `@-0.4`. The camera (wide, close-ups on the speaker, two-shots on who talks to whom),
looks, lips, tails and the sky are automatic. A line without a voice is timed from its text.

## The camera

Every shot holds still unless something moves it, and every shot says why in the daily output and in
`shots.json` (`why`). What moves it, in order:

| when | preset | the move | why |
|---|---|---|---|
| a `[run]` | `chase` | truck beside the runner, its way, with a shake | the camera runs too |
| a `[cam ...]` beat | the move or preset named | | you chose it |
| a `[shock]` or a `[surprised]` face | `shock` | dolly zoom: the set swells round a face that holds its size | the world lurches; at most one in 8 s (a later one, or one on a wide, is `tension`) |
| the first shot | `hook` | push-in | pulls the viewer into the problem in the first seconds |

A chase never runs over a fall or a run's last step: that shot holds still and wide, with room for the
watchers' arms. A truck or shake that would carry someone over the frame's edge is made smaller, down to none.

The other presets: `change` (a whip pan across the cut, for a scene change or "পরে"), `reveal` (a pull-out:
what the subject did not see), `tension` (a slow push and a tremble). The plain moves:

| move | does | use it for |
|---|---|---|
| `push` / `pull` | in / out | a realisation / a consequence |
| `truck` | slides sideways with the action | a walk |
| `pan` / `tilt` | swings across / down to find the subject | a look, an entrance / something on the ground |
| `pedestal` | rises with the subject | standing up, spirits lifting |
| `handheld` | a shake | nerves, panic, an impact |
| `orbit` | circles the subject (a slide and a slight roll) | a big decision |
| `whip` | a fast blurred swing into and out of the cut | a scene change, a time jump |
| `dolly` | the set swells, the cast keeps its size | a shock |

Use few: most TV cartoon shots are still, and a move means more when it is rare.

The same id always makes the same video; a new id gets new marks, a new camera and a new sky.
