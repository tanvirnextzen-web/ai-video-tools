# All-cast proof (12 s)

The nine front cut-out rigs in one scene: Rahim Dadu, Ma, Karim, Arif, Puchu, Bhulu, Mini, Mitu, Rasel.
It is a proof of the rigs together (scale, ground line, framing, cuts). It is not an episode. No audio.

```
cd cartoon/demo-arif-puchu/allcast-proof
PYTHONUTF8=1 ../../.venv/Scripts/python.exe make_allcast.py      # -> allcast.scene.json
npx tsx ../../packages/cli/src/bin.ts validate allcast.scene.json
npx tsx ../../packages/cli/src/bin.ts check allcast.scene.json
npx tsx ../../packages/cli/src/bin.ts video allcast.scene.json -o ../../../.scratch/rigs/allcast.mp4 --mute
PYTHONUTF8=1 ../../.venv/Scripts/python.exe ../../tools/qa/video_qa.py ../../../.scratch/rigs/allcast.mp4 \
    --size 1280x720 --fps 24 --duration 12 --cuts 4 8 --sheet ../../../.scratch/rigs/allcast-qa.jpg
```

The mp4 goes to `.scratch/` and is not in git.

## Shots

| Time | Shot | What happens |
|---|---|---|
| 0.0–4.0 | Wide, slow push (zoom 1.00 → 1.07) | Rahim, Ma, Bhulu, Mitu and Rasel talk; Mini hops; Karim starts talking |
| 4.0–8.0 | Medium on Karim, Arif and Puchu (1.72 → 1.86) | Karim waves, then points; Puchu lifts a paw, then looks about |
| 8.0–12.0 | Close-up on Arif (4.10 → 4.45) | Arif talks, then waves; Puchu looks up at him |

## How it is built

- **Performances.** Each actor plays its own rigtest (`rig-<name>/rigtest.scene.json`, which uses every control once).
  - The rigtest is shifted in time so its beats land in the shot that shows them: the `CAST` offsets in `make_allcast.py`.
  - Keys before 0 are dropped and the last of them is held.
  - Behaviours, springs and baked elbow and knee tracks come with the rig.
  - Puchu gets extra head keys after 5.9 s, so he is not still in the medium and close-up shots.
  - Ma, Mitu and Karim's offsets are 3 frames apart, so their arms do not all start on the same frame.
  - Rahim, Ma and Karim's "point out to the side" is made smaller: their left-arm angles are scaled by `POINT`.
    - Rahim and Ma are scaled by 0.25, Karim by 0.35.
    - At full size, the hand reached into the next actor in the line-up (Karim's hand behind Arif's hair).
    - The elbow patches for the scaled arms are re-baked in this scene (`rigkit.add_elbow_tracks`).
- **Scale.** Scale = figure height in scene px / the sheet's origin y. Every figure stands on one ground line (y 650).
  - Mini's hop height is rescaled to her scene scale.
  - Mini's hop shadow (`layers.shadow.*` in her rigtest) drives her contact shadow `sh_mini`.
- **Set.** The vector set of `tv-proof-15s-newcode` (not locked art), with parallax by layer:

  | Layer | Parallax |
  |---|---|
  | sky | 0.15 |
  | hills | 0.35 |
  | houses | 0.6 |
  | stall and veranda | 0.85 |
  | ground | 1.0 |
  | fg | 1.2 |

  The locked `bg.png` is not used.
- **Contact shadows.** A soft ellipse under each actor (`sh_<name>`), sized from the figure's width.

## Rig changes made for this proof (2026-12-24)

These changes are in each `rig-<name>/make_rigtest.py`; the regenerated `*-rig.toon.json` is committed.

- **`head` anchor in all 9 rigs.** It sits between the eyes and the mouth.
  - The checker's speaker-in-shot test and camera framing use this point.
  - Before this, they used the actor's feet.
- **Arm IK chains in the 6 human rigs.** `handR` is `armU_R` → `armL_R` with bend 1; `handL` is the left arm with bend −1.
  - Both have mix 0, so the pose stays plain FK and nothing on screen changes.
  - The checker now follows the hands.
  - An episode's `reach` can raise the mix. The bend signs are not yet tested on a real reach.
- **Anticipation on the arm moves.** Every big arm move in the 6 human rigtests now starts with a small move the other way:
  - before the wave: a dip of −9° in the upper arm and −12° in the forearm, at 3.50 s;
  - before the arm comes down from the wave;
  - before the point: +9° and +8° at 5.48 s;
  - before the return from the point.

## Results (2026-12-24)

- `validate`: ✓.
- `check` (every frame, 0–11.96 s): 0 errors, 0 warnings, 0 hints.
- Video: 288 frames at 538 ms/frame on this PC. `video_qa` with cuts at 4 and 8: PASS (still 0 %, no audio).
- I looked at the frames at 2 fps: no actor overlaps another, and both cuts land clean.
- All 9 rigtests `check` 0 / 0 / 0.
- The 6 human rigtest videos re-rendered: `video_qa` PASS for each.

## Not done yet

- No audio and no lip-sync to a real track. The mouths use the rigtests' made-up visemes.
- Several characters talk at once in the wide shot. This is fine for a rig proof; an episode would give the lines turns.
- Ma's arm only goes up to about 40°: past about 42° the armpit gap shows.
- Mitu's sleeve ink breaks into short dashes when viewed at 3× zoom.
- The Gemini hands still show a small step at the wrist.
