# Pilot: Arif, Puchu, Karim (18.2 s, 3 shots)

This is the fix plan's pilot (42 → 70+). This folder covers **step 1** (staging, shadow, parallax, camera), **step 2** (voice, mouth, sound, subtitles), **step 3** (weight), **step 4** (joints) and **step 5** (cloth).

- The lines come from the approved script "টান দিলেই আসে!". Arif's line is from proof v4.
- The props (magnet, spoons) are the approved storyboard's art, unchanged.
- Voices: Tanvir's AI Studio takes in `voices/` (Puchu Zephyr, Karim Orus, Arif Puck). Karim's Orus is pending Tanvir's listen.
- Nothing is locked or posted.

## The fix plan, point by point

| Step | Point | Done | How |
|---|---|---|---|
| 1 | zero edge crop, zero hand overlap | yes | `staging_qa.py`, every frame: 0 problems |
| 1 | stronger shadow, bigger parallax, a clear slow push, no push-in on a line-up | yes | two-ellipse shadows, core ≥ 0.34; depth 0.08–1.35; each shot one slow move, a 1.02–1.08× push with a truck (`test_pilot.py` check 1) |
| 2 | real Bangla voices, RMS/phoneme sync, hold-min, blink apart, brow lift, listener reaction | yes | `voice_pilot.py`: cues on the speech intervals and the loudness, 2 frames min; Arif's brows on Karim's counts |
| 2 | voice age gate | **Tanvir** | I can measure a voice, not hear it: the listen is his |
| 2 | −14 LUFS, peak ≤ −1, BGM + SFX, one Bangla subtitle per line | yes | −14.1 LUFS, −4.4 dBTP; libass `shaping=complex` |
| 3 | 2–3 frame wind-up, ease, overshoot, breathing and hip coupled, on every rig | yes | `weight()`; arms settle past rest; breathing 1.5 % / 2 % on all 9 rigs; `test_pilot.py` check 11 |
| 4 | Ma clamped above 40° | yes | bone limits (2–3 px notch from 34°, at 3x only) |
| 4 | Mitu's ink in close-up | yes | the dotted inner-arm line is gone; a short double line remains on the dress when her arm is up |
| 4 | the wrist step | **no** | needs per-variant wrist patches or redrawn hands: an art call |
| 4 | grip: object held, fingers and thumb wrap, contact shadow | yes | grip fist over the spoon, `grip_shadow` |
| 5 | 2-node spring: gamchha | yes | Karim's gamchha cut in two on a spring chain |
| 5 | 2-node spring: pallu, lungi | **no** | no bone: they are inside the static body. New cut-out pieces need Tanvir's pass. Neither is in this pilot |
| 5 | background | **Tanvir** | `bg.png` is his decision |

```
cd cartoon/demo-arif-puchu/pilot-akp
PYTHONUTF8=1 ../../.venv/Scripts/python.exe voice_pilot.py                  # voices/ -> voice-timeline.json
PYTHONUTF8=1 ../../.venv/Scripts/python.exe make_pilot.py                   # -> pilot.scene.json
npx tsx ../../packages/cli/src/bin.ts check pilot.scene.json
PYTHONUTF8=1 ../../.venv/Scripts/python.exe test_pilot.py
PYTHONUTF8=1 ../../.venv/Scripts/python.exe ../../tools/qa/staging_qa.py pilot.scene.json --work ../../../.scratch/pilot
npx tsx ../../packages/cli/src/bin.ts video pilot.scene.json -o ../../../.scratch/pilot/pilot.mp4 --mute
PYTHONUTF8=1 ../../.venv/Scripts/python.exe ../../tools/qa/video_qa.py ../../../.scratch/pilot/pilot.mp4 \
    --size 1280x720 --fps 24 --duration 18.2 --cuts 5 9.54 --sheet ../../../.scratch/pilot/pilot-qa.jpg
PYTHONUTF8=1 ../../.venv/Scripts/python.exe mix_pilot.py                    # -> .scratch/pilot/pilot-final.mp4
PYTHONUTF8=1 ../../.venv/Scripts/python.exe ../../tools/qa/video_qa.py ../../../.scratch/pilot/pilot-final.mp4 \
    --size 1280x720 --fps 24 --duration 18.2 --cuts 5 9.54
PYTHONUTF8=1 ../../.venv/Scripts/python.exe test_pilot.py                   # again: checks the finished file too
```

## Shots

The whole pilot is data, with no code of its own: [pilot.staging.json](pilot.staging.json) (the set,
the marks, the light) and [pilot.episode.json](pilot.episode.json) (the lines, the props, the shots
and the beats tied to the lines), built by [tools/staging](../../tools/staging/README.md).
`make_pilot.py` only calls `build_episode`; the sounds come from the beats (`pilot.sfx.json`,
which `mix_pilot.py` reads). The cameras are measured from the marks, the arms solved to what
they reach for, the looks follow whoever holds the attention. So moving someone, changing the set
or a voice coming in longer re-stages the pilot by itself.

| Time | Shot | Camera | Action |
|---|---|---|---|
| 0.0–5.0 | A: `wide` on all three | Truck right 417 → 446, push 1.48 → 1.55 | Puchu taps the magnet: "টান দিলেই আসে!". A spoon flies off Karim's counter, over Arif, to the magnet. Karim: "আরে! আমার চামচ!" (hands up, then a point at the magnet). |
| 5.0–9.6 | B: `close` on Puchu | Push 4.26 → 4.51, depth of field 2.6 px | "চিন্তা কইরো না। টান দিলেই আসে!", a paw tap. A second spoon lands and Puchu smiles. |
| 9.6–18.2 | C: `two` on Karim and Arif | Truck left 313 → 301, push 1.94 → 2.03, depth of field 1.4 px | Karim counts the spoons as they go: "একটা গেল..." "দুইটা গেল..." "তিনটা!". Arif catches the third: "পুচু, আমি ধরে রেখেছি।". It tugs him, then slips out of his fist. |

## What step 1 changed, compared with the all-cast proof

- **No line-up.**
  - Karim stands behind his counter, upstage: feet y 610, drawn behind `counter-front`.
  - Arif and Puchu stand downstage (feet y 682 / 684), with the magnet between them.
  - Each shot frames only the people it is about. A diagonal composition in C: Karim upper left, Arif lower right.
- **Zero edge crop, zero overlap**, checked on every frame by the new `tools/qa/staging_qa.py`:
  - each actor is rendered alone on a key green and keyed back to a mask;
  - it FAILS if a partly visible actor touches the frame's left, right or top edge;
  - it FAILS if two actors' pixels overlap.
  - Two problems it found, and how they were fixed:
    - Karim's hand swung past the frame's left edge while his arm came down. The upper arm now drops first, then the forearm straightens.
    - His point went over his head. The forearm now straightens first, then the upper arm rises.
- **Shadows that read.** Under Arif, Puchu, the magnet and the spoon heap, each shadow is a dark core plus a wider soft edge.
  - Core opacity 0.46, edge 0.24. The all-cast proof had one ellipse at 0.22.
  - The counter casts one on the ground.
  - The heap's shadow darkens as each spoon lands.
- **Parallax spread wider:**

  | Layer | All-cast proof | Pilot |
  |---|---|---|
  | sky | 0.15 | 0.08 |
  | hills | 0.35 | 0.25 |
  | houses | 0.6 | 0.5 |
  | veranda | 0.85 | 0.8 |
  | fg | 1.2 | 1.35 |

  - The stall and counter stay at 1: Karim stands in them.
  - Every shot trucks or pushes, so the layers slide against each other. There is no zoom on a line-up.
- **Depth of field** in the close-up and the two-shot (camera `blur`), plus a light vignette (`lighting.vignette`, 0.22).
- **The catch** (also a first IK grip test for step 4):
  - Arif's right arm is solved to the spoon in Python, so it is plain FK and the elbow patches bake from real angles.
    - The elbow is below the hand: upper arm 35°, forearm 74°, inside the range the wave already showed.
  - The spoon is a `grab` at the new `grip_R` palm anchor (`rig-arif/make_rigtest.py`), so the hand shows its grip variant around it.
  - The tug then jerks the hand towards the magnet while the body leans up to 3.4°, and the other arm swings out for balance.
  - On `release`, the spoon goes on from where the hand let go.
- **Anticipation on every big move:**
  - a dip before Karim's hands go up;
  - a paw dip before Puchu's taps;
  - an arm dip before the catch;
  - a wobble on the counter before each spoon flies.

## Checks (2026-12-24, this PC)

- `check` (every frame, 0–17.46 s): 0 errors, 0 warnings, 0 hints.
- `test_pilot.py`: ALL PASS.
  - 3 shots, each a push of 2–8 %, with a truck.
  - Lines only from the approved script.
  - The longest gap between lines (and to the end) is 1.90 s, against a 2 s limit.
  - The longest gap between beats is 1.55 s, against a 2.5 s limit.
  - Shadow cores at least 0.34. Parallax spread as above. Props unchanged. Arif grabs and releases the spoon.
- `staging_qa.py`: 420 frames, 0 problems.
- `video_qa.py`: PASS (cuts at 5 and 9.6).
- Render time on this PC: 1464 ms/frame, 615 s for 420 frames, while the staging check also ran. Depth of field costs time.

## Step 2: voice, mouth, sound, subtitles (2026-12-24)

- **Timing from the voices.** `voice_pilot.py` finds each wav's speech:
  - 10 ms frames over −38 dBFS;
  - gaps under 0.12 s bridged.
  - Each line then takes its real length.
  - "দুইটা গেল..." is 2.1 s spoken, so everything from 12.6 s on moves 0.9 s later. The pilot is now 18.2 s.
- **Mouth sync.** Each line's sounds (`bn_visemes.py`) are warped onto the voice's own speech intervals:
  - silences between words close the mouth;
  - each cue holds for at least 2 frames;
  - the cues follow the voice's loudness: a vowel said softly opens only slightly, and the mouth rests where the voice drops away.
- **Faces.**
  - Blinks stay on their own random clock, apart from speech.
  - Arif's brows lift each time Karim counts a spoon gone (a listener reaction), and he frowns as he holds on.
  - Listeners turn their heads to whoever is acting.
- **Levels.** Every line is brought to −18 LUFS before the mix (its gain is stored in `voice-timeline.json`). The takes range from −13.3 to −20.2 LUFS.
- **Sound** (`mix_pilot.py`):
  - SFX timed from the scene:
    - a whoosh as each spoon leaves the counter;
    - a ding as it lands;
    - a pop when Arif's fist closes;
    - a slide whistle when the spoon slips.
  - BGM: `bgm-happy-ukulele-loop`, ducked under the voices.
  - Loudness: two-pass loudnorm. Result −14.1 LUFS, true peak −4.3 dBFS.
- **Subtitles.** One per line, on screen for exactly its speech.
  - They are an `.ass` file burned in by libass with complex (HarfBuzz) shaping.
  - The engine's rasterizer (resvg) and PIL without raqm both broke the Bangla: vowel signs out of order, conjuncts unformed, letters lost.

### Karim retakes (0334289)

The first `karim_2` and `karim_4` takes held more than the line and were trimmed from the waveform alone. Tanvir replaced both. The new takes are one clean burst each, so `TRIM` is now empty and every wav is used whole.

| File | Wav | Speech | Loudness |
|---|---|---|---|
| `karim_2.wav` ("একটা গেল...") | 1.34 s | 0.01–1.13 s | −20.2 LUFS |
| `karim_4.wav` ("তিনটা!") | 0.73 s | 0.00–0.62 s | −13.4 LUFS |

Karim's pitch still varies from take to take (median 105–205 Hz). I can measure the voice but I cannot hear it: the voice age gate is Tanvir's listen.

## Checks, step 2 (2026-12-24, this PC)

- `check`: 0 / 0 / 0 (0–18.17 s).
- `test_pilot.py`: ALL PASS.
  - Every line plays its own voice at its real length, with its cues.
  - Lines never overlap.
  - Longest gap between lines 1.91 s; longest gap between beats 1.55 s.
  - 4 dings and 1 pop.
  - The final file: −14.1 LUFS, true peak −4.3 dBFS, 7 subtitles in line order.
- `video_qa.py` on `pilot-final.mp4`: PASS (audio on).
- `staging_qa.py`: 437 frames, 0 problems.
- Picture render: 1686 ms/frame, 437 frames in 737 s, on this PC.

## Step 3: weight (2026-12-25)

- **Breathing, all 9 rigs.**
  - It was 0.8 % of the body, about 2 px on a figure: it did not show.
  - Now 1.5 % for the humans and 2 % for Puchu, Bhulu and Mini, who breathe faster.
  - The breath squashes the body bone from the feet, so the shoulders, arms and head rise and fall with it: breath and hip move as one.
  - All 9 rigtests: `check` 0 / 0 / 0.
- **The body takes every action** (`weight()` in `make_pilot.py`, the body's `squash` per beat):
  - a crouch over the 2.4 frames before the move (the wind-up);
  - a stretch 0.2 s into it (the overshoot);
  - a third of that back the other way, then rest.
- **Karim** used to stand dead still while his arms moved.
  - He now crouches and stretches on all 6 bursts: "আরে!", the point, each count, both times his hands go up.
  - He leans back from the shock, and towards the magnet he points at.
- **Arif** crouches as his arm winds up for the spoon, and staggers when it slips.
- **Puchu's** body rises with the paw and squashes as it slaps the magnet.
- **Arms coming down** now pass rest and settle. Before, they stopped dead:
  - Karim's arms after each burst;
  - Arif's arms after the slip, and his balancing arm.
- **Wind-ups.**
  - Karim's point at the magnet wound up over 4 frames: now 2.
  - Arif's balancing arm had no wind-up: it has one now.
- **`test_pilot.py` check 11:**
  - Every limb move of 20° or more that starts from a hold winds up the other way in the 3 frames before it.
  - Every one ends past where it stops.
  - Each actor's body squashes before its moves.
  - The rigs breathe at 1.5 % or more.

### Checks, step 3 (this PC)

- `check`: 0 / 0 / 0. `test_pilot.py`: ALL PASS (check 11 included).
- `staging_qa.py`: 437 frames, 0 problems.
- `video_qa.py`: PASS, on `pilot.mp4` and on `pilot-final.mp4` (audio on).
- The final file: −14.1 LUFS, true peak −4.4 dBFS.
- Picture render: 1661 ms/frame, 437 frames in 730 s.

## Step 4: joints (2026-12-25)

- **The grip (Arif, in the pilot).**
  - Fingers and thumb wrap the spoon: the fist (`grip` variant) is drawn over the handle.
  - New: a contact shadow, part `grip_shadow` on `hand_R`, just under the fist.
    - A `grab` turns it on with the fist. It is off otherwise.
    - It is two soft shadows on the handle, where it goes into the fist and where it comes out.
  - Checked at 4x on four held frames (14.4, 15.0, 16.0, 16.9 s). The shadows sit on the handle and never on the background.
- **Ma above 40°.**
  - The engine now clamps her upper arms: right [−30°, 40°], left [−62°, 30°].
  - Past 42°, her right armpit opened: the background showed under the sleeve. Her left, under the pallu, is clean to −62°.
  - Her rigtest keys 42–44°: it now stops at 40°.
  - Measured on her right arm, 30–40°: a 2–3 px notch at the armpit seam from about 34°. It shows at 3x, not at 1x.
- **Mitu's ink in close-up** (rigtest at 2.5x zoom).
  - Down each arm's inner edge, a dotted light line ran between the arm's ink and the dress's.
  - The cause: the arm's soft edge sat over a hole in the static body, so what was under it showed at every pixel step.
  - The fix (`tools/layers/human_rig.py`, arms with `inner_ink`, so Mitu only): the static body keeps that line, inked, where it touches the dress.
  - At rest the line is now solid.
  - The rest pose is nearer the sheet than before: mean difference 0.60 (was 0.61), pixels over 40: 0.072 % (was 0.091 %).
  - When her arm is raised, the dress's edge there shows a short double line and a speck. Before, it showed broken dashes.
- **The wrist step: not fixed.**
  - Gemini's fist and point hands are narrower at the wrist (half width 12.75) than the sheet's forearm (15.1). Its flat end sticks out past them.
  - The sheet's relaxed hand is wider (19), and at rest the forearm's end shows.
  - Two tries, both dropped:
    - narrowing the forearm's end cut into the rest pose;
    - a skin hull under the joint drew a second outline beside the forearm's.
  - A real fix needs wrist patches per hand variant, or hands redrawn to the sheet's width. That is an art decision for Tanvir.
- **Tests:** `tools/tests/test_rig_joints.py` (Ma's caps, Arif's grip shadow). All tool tests: 24 / 24.
- **Checks:** `check` 0 / 0 / 0 on the pilot and on the Arif, Ma and Mitu rigtests. `test_pilot.py`: ALL PASS.

## Step 5: cloth (2026-12-25)

- **Karim's gamchha is a 2-node spring** (`rig-karim/make_rigtest.py`).
  - Its drawing, the sheet's pixels, is cut in two across its bone at y −430. The lower half hangs on a second bone, `gamchha2`, from the first.
  - The upper half runs 3 rows past the cut, under the lower one. At rest, without physics, the rig draws the same picture as before: 0 pixels differ by more than 30.
  - The chain is a spring: stiffness 0.5, damping 0.4 (heavy cotton), no gravity.
    - With gravity it sagged off its drawn hang at rest.
    - Without it, the rest frame differs by 4 pixels: the breath's lag.
  - In the pilot it lags Karim's lean and settles: after "আরে!", 2218 pixels differ from a stiff gamchha at 2.75 s, 868 at 3.0 s, 356 at 3.3 s. Checked at 2.5x: no gap at the joint.
- **Not done:**
  - Ma's pallu and a lungi have no bone. Both are inside the static body.
  - A spring needs them cut out as their own pieces, with the body painted behind them: new derived art for Tanvir's pass.
  - Neither Ma nor a lungi is in this pilot. Karim's lungi is behind the counter.
  - The background stays the vector set. `bg.png` is Tanvir's decision.
- **Test:** `tools/tests/test_rig_joints.py` (the 2-bone chain, its spring, the parts' order). All tool tests: 25 / 25.
