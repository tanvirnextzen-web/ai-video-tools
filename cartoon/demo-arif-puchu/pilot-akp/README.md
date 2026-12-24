# Pilot: Arif, Puchu, Karim (17.5 s, 3 shots)

This is the fix plan's pilot (42 → 70+). This folder covers **step 1: staging, shadow, parallax and camera**.

- The lines come from the approved script "টান দিলেই আসে!". Arif's line is from proof v4.
- The props (magnet, spoons) are the approved storyboard's art, unchanged.
- Nothing is locked or posted. No audio yet.

```
cd cartoon/demo-arif-puchu/pilot-akp
PYTHONUTF8=1 ../../.venv/Scripts/python.exe make_pilot.py                   # -> pilot.scene.json
npx tsx ../../packages/cli/src/bin.ts check pilot.scene.json
PYTHONUTF8=1 ../../.venv/Scripts/python.exe test_pilot.py
PYTHONUTF8=1 ../../.venv/Scripts/python.exe ../../tools/qa/staging_qa.py pilot.scene.json --work ../../../.scratch/pilot
npx tsx ../../packages/cli/src/bin.ts video pilot.scene.json -o ../../../.scratch/pilot/pilot.mp4 --mute
PYTHONUTF8=1 ../../.venv/Scripts/python.exe ../../tools/qa/video_qa.py ../../../.scratch/pilot/pilot.mp4 \
    --size 1280x720 --fps 24 --duration 17.5 --cuts 5 9.6 --sheet ../../../.scratch/pilot/pilot-qa.jpg
```

## Shots

| Time | Shot | Camera | Action |
|---|---|---|---|
| 0.0–5.0 | A: wide three-shot | Truck right 410 → 440, push 1.48 → 1.56 | Puchu taps the magnet: "টান দিলেই আসে!". A spoon flies off Karim's counter, over Arif, to the magnet. Karim: "আরে! আমার চামচ!" (hands up, then a point at the magnet). |
| 5.0–9.6 | B: close-up on Puchu | Push 4.40 → 4.68, depth of field 2.6 px | "চিন্তা কইরো না। টান দিলেই আসে!", a paw tap. A second spoon lands and Puchu smiles. |
| 9.6–17.5 | C: two-shot, Karim and Arif | Truck left 312 → 300, push 1.85 → 1.94, depth of field 1.4 px | Karim counts the spoons as they go: "একটা গেল..." "দুইটা গেল..." "তিনটা!". Arif catches the third: "পুচু, আমি ধরে রেখেছি।". It tugs him, then slips out of his fist. |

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

## Not done yet (steps 2–5)

- **Step 2: voice.** The mouths now come from the text (`tools/layers/bn_visemes.py`) spread over each line's slot.
  - Once the voices are in:
    - the slots move to the audio;
    - the cues are warped onto the speech;
    - BGM and SFX are added (ding per spoon, from `assets-library/sfx`);
    - the mix goes to −14 LUFS with peaks under −1 dBFS;
    - one Bangla subtitle per line.
  - Voices needed, one wav per line:

    | File | Voice | Line |
    |---|---|---|
    | `voices/puchu_1.wav` | Puchu (Zephyr) | টান দিলেই আসে! |
    | `voices/karim_1.wav` | Karim (Orus) | আরে! আমার চামচ! |
    | `voices/puchu_2.wav` | Puchu (Zephyr) | চিন্তা কইরো না। টান দিলেই আসে! |
    | `voices/karim_2.wav` | Karim (Orus) | একটা গেল... |
    | `voices/karim_3.wav` | Karim (Orus) | দুইটা গেল... |
    | `voices/karim_4.wav` | Karim (Orus) | তিনটা! |
    | `voices/arif_1.wav` | Arif (Puck) | পুচু, আমি ধরে রেখেছি। |

  - Orus for Karim is new: it needs Tanvir's listen (the voice age gate) before it is used.
- **Step 3: weight.** The breathing is still 0.8 % in every rig.
- **Step 4: joints.**
  - Ma above 40° is not done.
  - Mitu's ink in close-up is not checked.
  - The wrist step is not done.
  - Finger wrap is the grip variant only. There is no contact shadow on the hand yet.
- **Step 5: cloth.**
  - Karim's gamchha has no spring yet. It has its own bone.
  - The background stays the vector set. `bg.png` is Tanvir's decision.
