# AGENT.md: making a পুচুর উল্টা বুঝ video with this repo

This is the runbook for an AI agent. Read it all before the first run. The other docs it links to
go deeper; this file is the order of work and the rules.

## 1. Rules (never break these)

1. **Locked art stays locked.** Never edit, redraw, recolour or replace anything in:
   - `cartoon/assets-library/characters/` (model sheets)
   - the locked backgrounds, props and branding

   Any new or derived art (Gemini pieces, a new set, a 3D para view, a rig built from pieces) is a
   *candidate* until Tanvir locks it, and an episode may use only locked art.
2. **No posting.** Never upload or post a video anywhere. Tanvir posts.
3. **Audio stays off** until Tanvir says otherwise. Videos are made muted. Never claim that a voice
   "passes": you cannot hear it.
4. **No video without the checks.** A video is ready only when these all pass:
   - `toon check`
   - the per-frame staging QA
   - `tools/qa/video_qa.py`
   - your own look at the frames

   `python -m staging daily` runs the first three and stops on a failure; you still look at the
   frames yourself.
5. **Git:** run `git pull` before any work. Commit only when Tanvir asks; push only when he asks.
   - Never commit videos, renders or `build/` folders; the `.gitignore` files keep them out.
   - Never put a token or password in a command, a file or git config.
6. **Files:** scratch output goes to `.scratch/` in the repo, never to C: temp. Python packages go
   only into `cartoon/.venv`. Set `PYTHONUTF8=1`.

## 2. Setup (once per machine)

```bash
git pull
npm install                          # repo root: three.js, Remotion
cd cartoon && pnpm install           # the engine packages and the toon CLI
python -m venv .venv
.venv/Scripts/python.exe -m pip install -r tools/requirements.txt
```
Needs Node.js, FFmpeg and Python 3. Everything runs on a CPU; no GPU needed.

## 3. The daily video (the normal job)

1. **Write the story.** First read [cartoon/stories/SERIES-BIBLE.md](cartoon/stories/SERIES-BIBLE.md)
   (who watches, the characters, the 50 s formula, the idiom bank, what never to do, the daily
   steps) and the last 10 rows of [cartoon/stories/EPISODES.md](cartoon/stories/EPISODES.md). Then write
   one short file, `cartoon/stories/<id>.story.json`. The format is in
   [cartoon/stories/README.md](cartoon/stories/README.md).
   - Use a new id every day (`ep005-...`). A new id gets new marks, a new camera and a new sky.
   - The story is Bangla, comedy first; the idiom is taken literally (উল্টা বুঝ).
   - Keep it to 50–55 s for Facebook.
   - **Show the joke, do not only say it**: the idiom's literal picture on screen (`[fx flowers]` over a
     fallen head, a run to the place and a `[peek]` under it, a `[fx question]` on the misunderstanding).
     A `[fall]` brings the others' reactions, dust and a camera jolt by itself; the video ends on an
     iris by itself. Details: stories README, "Show the joke".
   - After the video: write `episodes/<id>/post.md` and add the row to EPISODES.md (bible section 10).
2. **Run it:**
   ```bash
   cd cartoon/tools
   PYTHONUTF8=1 ../.venv/Scripts/python.exe -m staging daily ../stories/<id>.story.json            # 9:16 (Facebook)
   PYTHONUTF8=1 ../.venv/Scripts/python.exe -m staging daily ../stories/<id>.story.json --canvas both
   ```
   Add `--twos` (or `"twos": true` in the story) to draw every other frame and show it twice, as TV
   cut-out cartoons are animated: about half the render time on a slow CPU. Only if Tanvir chose it.
3. **Read the result** in `cartoon/episodes/<id>/` (not in git):
   - `<id>-9x16.mp4`, the video
   - `<id>-9x16-qa.jpg`, the contact sheet
   - `report.json`, every step's result
4. **Look at the frames yourself.** Open the contact sheet and, for any doubtful moment, cut frames
   with `ffmpeg -ss <t> -i <video> -frames:v 1 <out>.png` into `.scratch/`. Check for:
   - cut-off heads or hands
   - characters overlapping
   - a mouth off the face
   - a pop or flicker
   - a character floating above the ground
5. **If the run stops**, `report.json` and the log say which check failed and why. Fix the story,
   not the checks. The usual fixes:
   - Too many people for a small place: choose a bigger `place`, or set the marks with `cast`
     as an object.
   - A beat aimed at someone not in the cast.
   - A line too long for the shot.

   Then run again. Never use `--fast` for a video Tanvir will see.
6. **Hand over:** tell Tanvir the video path and what you checked. Nothing more: no posting.

## 4. What exists to work with

- **Places:** 13 named places on the 3D para map, plus the image sets. The list is in
  [cartoon/stories/README.md](cartoon/stories/README.md); `python -m staging para` prints every
  view and mark.
- **Cast:** `arif puchu ma karim rahim bhulu mini mitu rasel` (front rigs in
  `cartoon/demo-arif-puchu/rig-<name>/`).
- **Beats:** faces, shock, point, look, Puchu's paw tap, props that fly and get caught, waits. The
  camera, looks, lips, tails and the sky are automatic.
- **Time and weather:** `mood` (morning … night) and `weather` (clear, cloudy, drizzle, rain, storm,
  fog, windy), fixed or as a timeline.

- **Whole-body moves:** `[walk X]`, `[run X]` (X: a mark or a cast id), `[fall]`, `[sit]`, `[stand]`.
  They swap to the character's side rig (`rig-<name>/side`) and back. **The side rigs are
  candidates, not locked:** a video with these beats is a test for Tanvir until he locks them.

- **Dialogue acting:** `[turn X]` swaps a person to their 3/4 rig (`rig-<name>/q`, built by
  `tools/layers/q_rig.py` from the locked `20-24` acting sheets: Arif, Rasel, Mitu, Karim) for the
  line. `[hip]`, `[finger X]`, `[plead]`, `[chest]` and `[explain]` show drawn arms from the locked
  `23-hands-talk` sheet. Both also happen by themselves from the line's text (see
  `cartoon/stories/README.md`). Ma, Rahim and Puchu have no 3/4 rig yet: their acting sheets did not
  match the locked model sheets, so they were not built.

Limits (write around them):
- **A long walk is cut short** (TV style: it sets off, a cut, it arrives). Over about 3.4 s of walking
  the camera cuts, so a walk across the set still takes only about 3 s on screen.
- **Karim, Ma, Mitu and Rahim cannot `[sit]`** (a lungi or saree over the legs): the run stops with
  an error. They can walk, run and fall.
- **Nobody may act while walking, falling or sitting:** a `[point]`, `[shock]`, `[tap]`, `[catch]`
  or a face (`[smile]`, `[sad]` …) by someone who is away on their side rig is an error that names
  the time they are back: move the beat to `@end` or add a `[wait]`. Their lines are fine.
- **A `[fall]` during its walker's own walk or run waits** until it has arrived (automatic).
- **A tall frame (9:16) holds fewer people:** with four or more spread over the set the camera
  covers them in close-ups and small groups; keep a 9:16 scene to two or three people near each
  other, or make it `--canvas 16:9`.
- **A `[stand]` needs a `[sit]` before it.** A sit with no stand lasts to the end.

## 5. When new art is needed

Art comes from Tanvir's Gemini chat (the link is in
`cartoon/assets-library/candidates/GEMINI-SIDE-BACK-PROMPTS.md`). The prompt files in
`cartoon/assets-library/candidates/` say exactly what to send, which locked sheet to attach and
what to save each image as.

1. **Gemini makes the pieces.** One image per reply, pieces apart on flat magenta `#FF00FF`. Save
   them in `cartoon/assets-library/candidates/<name>-layers/`.
2. **Check every piece against the locked sheet:**
   - same colours, same scale
   - nothing added that the sheet does not have

   Drop or redo the rest.
3. **Build the rig** (front: `tools/layers/human_rig.py` / `quad_rig.py`; side:
   `tools/layers/side_rig.py` / `side_quad.py`; 3/4: `tools/layers/q_rig.py`, with `finish.py`
   instead of `make_rigtest.py` after the import), from the rig folder:
   ```bash
   python build_rig.py
   npx tsx <cartoon>/packages/cli/src/bin.ts import <name>-rig.svg --name <name> -o <name>-rig.toon.json
   python make_rigtest.py        # or make_walktest.py for a side rig
   npx tsx <cartoon>/packages/cli/src/bin.ts check rigtest.scene.json
   ```
   Each rig folder's README lists where every piece came from and its known limits.
4. **Make a review sheet** (the locked sheet beside the rig) and a short test video, run the
   checks, and ask Tanvir to lock it. Until he does, no episode uses it.

## 6. Where things are

| Path | What |
|---|---|
| `cartoon/stories/` | the daily story files and their format |
| `cartoon/tools/staging/` | story → staging → scene → video (`python -m staging ...`); [README](cartoon/tools/staging/README.md) |
| `cartoon/tools/layers/` | rig builders (slice Gemini images, register on the sheet, write the rig SVG) |
| `cartoon/tools/qa/` | `video_qa.py`, `staging_qa.py` |
| `cartoon/tools/tests/` | `PYTHONUTF8=1 ../.venv/Scripts/python.exe -m pytest tests -q -p no:cacheprovider` from `cartoon/tools`: run after any code change |
| `cartoon/demo-arif-puchu/rig-<name>/` | each character's front rig; `side/` holds its side rig |
| `cartoon/demo-arif-puchu/pilot-akp/` | the pilot; `python test_pilot.py` must print ALL PASS after an engine change |
| `cartoon/apps/para/` | the 3D para (three.js on CPU); [README](cartoon/apps/para/README.md) |
| `cartoon/assets-library/` | locked characters and backgrounds, sets, props, sfx, Gemini candidates |
| `cartoon/packages/`, `cartoon/apps/`, `cartoon/examples/` | the animeStudio engine and its own tests; leave them alone unless an engine fix is the job |
| `cartoon/docs/HYBRID-PLAN.md` | the plan and the current status |
| `cartoon/episodes/`, `.scratch/` | generated output, not in git |

## 7. After any code change

```bash
cd cartoon/tools && PYTHONUTF8=1 ../.venv/Scripts/python.exe -m pytest tests -q -p no:cacheprovider
cd ../demo-arif-puchu/pilot-akp && PYTHONUTF8=1 ../../.venv/Scripts/python.exe test_pilot.py
```
Both must pass before you say the change is done. An engine fix applies to every episode, so
re-run one existing story too.
