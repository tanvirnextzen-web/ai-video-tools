# Hybrid plan: what we take from two outside repos

Status: in use. This is the current route (rigs, pilot, staging builder); see "Status" below
for where each phase stands. Nothing here is locked.

## Repos looked at
- **A = `saymi313/cartoon-story-reel`** (MIT): vertical story reels. three.js sets, cut-out
  puppets cut from Gemini sheets, Kokoro voice, Whisper word timing, automatic checks.
- **B = `doorlessai/stickman-video-director`** (MIT): an agent skill with 20 stickman styles.
  - Model Engine: AI video, Google Flow / Veo / Seedance.
  - Code Engine: image-model assets animated in code.
  - Strict review rules.

## Target pipeline
1. **Character:** cut-out rig built from the locked sheet's own pixels. Gemini layers
   (`assets-library/candidates/GEMINI-LAYER-PROMPTS.md`) supply only the hidden areas,
   hands, face parts and legs.
2. **Big actions** (sit, walk, pour, carry): whole poses drawn from the locked sheet as
   images. They are never bent out of the rig (B's rule). The rig adds the small motion on
   top: blink, mouth, breathing, head.
3. **Stage:** three.js through Remotion (`three` and `@remotion/three` are already in the
   root `package.json`). It carries:
   - the locked painted backgrounds split into depth layers;
   - a moving camera with parallax;
   - light tint, ground shadow, depth blur and colour grade (A).
4. **Checks:**
   - our rig checks;
   - video checks on the encoded file (A);
   - a 1× review with sound of the actual encode (B);
   - Tanvir's pass.

## What we take

### From A (saymi313/cartoon-story-reel)
| # | What | Source | Our use | Size |
|---|---|---|---|---|
| A1 | Magenta key + edge despill + blob slicing + row grouping | `lean/character.py` (`key`, `blobs`, `rows`, `save`) | `cartoon/tools/layers/slice.py`: the 37 Gemini images become named part PNGs. Then our own steps: align L1 to the locked sheet, match the skin tone | small |
| A2 | Face parts aligned by the eyebrows | `lean/character.py` faces part, `rig.json` `faces` offsets | anchors for mouths/eyes/brows on each head | small |
| A3 | Drawings on planes in three.js: puppet hierarchy, ground shadow, mask for the outline pass | `lean/src/puppet.js` (`makePuppet`, `normalProxy`), `cards.js` `groundShadow` | our cut-out puppet on the stage | medium |
| A4 | Post look: depth blur, grade, light vignette, bloom on highlights, scene-lit cards | `engine/src/main.js`, `SKILL.md` "the look" | stage finish. Ink outline is optional: our art already has ink | medium |
| A5 | Camera grammar: close / medium / wide / low / high / push-in / orbit. Every hold keeps a slow push-in; cuts land on the first word of a phrase | `SKILL.md` §4, `lean/src/shots.js` | shot presets for episodes. Cuts slower than A (dialogue, not a reel): about 2–4 s | small |
| A6 | Video checks: length, too dark / blown, black or white frames, 12+ frozen frames, one-frame pops, loudness −14 LUFS | `lean/check.py` | `cartoon/tools/qa/video_qa.py`, set to 1280×720 / 24 fps; loudness only when audio is on | small |
| A7 | Word times from the voice with faster-whisper | `engine/words.py` | later, when audio is on: Bangla lip-sync and caption timing (Whisper has Bengali) | later |

### From B (doorlessai/stickman-video-director)
| # | What | Our use | Size |
|---|---|---|---|
| B1 | **Pose-first rule**: big actions are whole drawn poses from the cast sheet, never stretched or patched in code. Animate between poses with camera, contact, occlusion, light, effects | new Gemini set **L5 action poses** per character, an edit from the locked sheet as in L1 (see below) | small (prompts) |
| B2 | **Review the actual encode** at 1× with sound: contact moments (hand–prop, foot–ground), caption crops. Missing evidence stays pending; approval is never inferred | added to our frame-check gate as a checklist in each test README | small |
| B3 | **Dwell limit**: an unchanged main picture too long is flagged; crops and micro-zooms don't count as change | rule in `video_qa.py`: no action or camera move for more than 4 s → flag (A's frozen-frame check covers the short case) | small |
| B4 | **Drift review** of every generated asset against the reference before use | formal step: side-by-side of each Gemini piece and the locked-sheet crop (like `karim-layers/REVIEW.md`) | small |
| B5 | Native 16:9 and 9:16 (laid out per ratio, not cropped) | later, only if Tanvir wants Shorts | later |
| B6 | AI video (Model Engine) | not in the main pipeline (drift breaks the lock, Bangla lip-sync is hard, it costs credits). At most a test of 1–2 hero shots, only with Tanvir's yes | optional |

### What we don't take
- The characters of both repos: bean heads and stickmen. They clash with our locked look.
- A's football art: real people and club trademarks.
- A's Kokoro voice: no Bangla.
- A's 3D-built sets.
- B's paid-API defaults and sponsor routes.

## L5 action poses (new Gemini set, one per character)
Same discipline as L1: attach the locked front/side sheet, "do not redraw, same scale,
magenta". Per human:
- sit on a low bench (side view)
- walk: 4 frames (side view: contact, down, passing, up)
- carry / hold an object at the chest
- point
- hands on hips
- shocked jump
- laugh bent forward

Karim also gets: pour tea from a kettle, wipe a glass. Animals get: sit, walk 4 frames, run
2 frames, lie down, jump. The text goes into `GEMINI-LAYER-PROMPTS.md` once Tanvir agrees
(the Gemini agent can do them in the same run as the 37).

## Phases
| Phase | Work | Needs | Check |
|---|---|---|---|
| 0 | Tools: `slice.py` (A1, A2) and `video_qa.py` (A6, B3). Try `slice.py` on the 5 Karim images already in the repo | `scipy` into `cartoon/.venv` | Karim parts come out named and clean; `video_qa.py` passes on the Karim cut-out proof (since replaced by `rig-karim`) |
| 1 | **8 s hybrid proof**: Karim at the tea stall in three.js (Remotion). Background `bg-cha-dokan-new.png` split into 3–4 depth layers, plus the existing `fg-chadokan-*` foreground. Camera push-in/parallax, light, ground shadow, depth blur, 3 cuts (wide → medium → close-up), Karim waves and talks. Side-by-side with the current version | `npm install` at the repo root; the depth layers are derived art, so they need Tanvir's lock | rig checks + `video_qa.py` + my frame-check + Tanvir watches |
| 2 | Add 1–2 L5 poses (sit, pour) to the proof | the L5 images | the same checks |
| 3 | Roll out per character after the 37 images and Tanvir's pass on the proof: slice → align → rig → test video → checks → Tanvir's pass | the 37 images | per character |
| 4 | Later: Bangla voice, Whisper word timing, captions, loudness; 9:16; an optional AI-video hero shot | Tanvir says audio is on | — |

## Status (2026-12-24)
| Phase | State |
|---|---|
| 0 | **Done.** `tools/layers/slice.py` slices all 33 candidate images, named by `layouts.json`. `tools/layers/register.py` places parts on a sheet (template matching). `tools/qa/video_qa.py` checks a finished video. Tests: `tools/tests/test_slice.py`, `test_video_qa.py`, 6 pass. |
| 1 | **Done, waiting for Tanvir.** Karim rig v2 is in `demo-arif-puchu/rig-karim`. The 8 s proof is `demo-arif-puchu/hybrid-karim/proof-hybrid.mp4`, on the new stage `apps/stage` (three.js + Remotion). Two changes from the plan: (a) no split of the background into layers: a depth map drives the parallax and blur, so no derived art needs a lock; (b) the old `fg-chadokan-*` pieces are left out, because they are in the old background's style. All checks pass. |
| 2 | Waits for the L5 pose prompts (decision 3). |
| 3 | Waits for Tanvir's pass on the proof and the Ma L1 redo. The rig builder is per character for now; `rigkit.py` holds the shared parts. |
| 4 | Later. |

## Status (2026-12-28)
| Phase | State |
|---|---|
| 3 | **Rigs for all 9 characters** in `demo-arif-puchu/rig-*` (cut-out, arm IK at mix 0, head anchor, breathing). Pilot `demo-arif-puchu/pilot-akp` (Arif, Puchu, Karim, 18 s, 3 shots): fix-plan steps 1–5 done, see its README. Waits for Tanvir's Gemini re-review of a fresh render. |
| 4 | Voices for the pilot are in (Puchu Zephyr, Karim Orus, Arif Puck); Karim's Orus waits for Tanvir's listen. Audio for new work stays off until Tanvir says. |

**Episodes are data** (`tools/staging`, [README](../tools/staging/README.md)):
- `<ep>.staging.json`: the set (`assets-library/sets/`), who stands on which mark, the shots,
  the time of day and the weather (rain, storm with lightning, fog, wind; it may change over the
  scene). Camera framing is measured from the cast, never typed in.
- `<ep>.episode.json`: lines (timed from the voices), props (`assets-library/sets/props.json`)
  and acting beats tied to the lines (point, shock, tap, emote, look, fly, catch). Hand targets
  come from the rig's bones by IK; looks, talk accents and animal tail and ears are automatic.
- `python -m staging episode ep.episode.json -o ep.scene.json`. The pilot is built this way.

**3D para** ([apps/para](../apps/para/README.md)): the whole of Shimulpara as one low-poly toon map
(tea stall, yard, veranda, pond, crossroads, village road, mosque, bazaar, school, playing field, canal with a
bamboo bridge, fields, and inside Arif's house and the kitchen). 13 spots, 36 named views, each rendered on
the CPU into a staging set in 4 lights; indoor spots keep the weather's light and sound, no rain; `{"para": spot, "view": "auto"}` gives every episode a new
camera. The 2D rigs stand in it. Draft: waits for Tanvir's lock of the look.

**Daily video** ([stories/README.md](../stories/README.md)): the agent writes one short
`stories/<id>.story.json` (place, cast, lines with beats in brackets) and runs
`python -m staging daily`: marks, camera, sky, shots, beats, lips, then toon check, per-frame staging
QA, a muted video and video QA. It stops at the first failure. A new id means new marks, camera and sky.

**Still needs art (Tanvir's lock):**
- Walking from one mark to another: the front rigs have no leg bones (legs are painted in the
  body). Side rigs, built from the locked side sheets plus Gemini side pieces, are the way:
  - All 9 have one (`demo-arif-puchu/rig-<name>/side`): the people by `tools/layers/side_rig.py`,
    the animals by `tools/layers/side_quad.py`, the walk clips and tests by `side_walk.py`. They
    walk with foot lock, blink, talk and turn, and hand over to the front rig. Candidates, waiting
    for the lock (each README lists its known limits).
  - Mitu, Karim, Ma and Rahim have **cloth legs** (shin+foot pieces under the frock, lungi or saree;
    the thigh a bone with nothing drawn). Karim's gamchha and Ma's pallu are the locked sheet's
    own pixels (`overlays`); Rahim's near arm is bent at rest round the cane (`bend`, `props`).
  - Mini hops on her hind legs only. Bhulu and Mini have no eyes yet (`05-side-face` still
    missing from Gemini).
  - The cloth (frock, lungi, saree, pallu, gamchha) doesn't swing yet; Gemini's walking-cloth
    poses are in the candidates, unused.
  - In stories since 2026-12-29: `[walk X]` `[run X]` `[fall]` `[sit]` `[stand]` (tools/staging
    build.py `resolve_moves`, episode.py; run clips in `side_walk.py`). A walk over 3.4 s is cut
    short by a camera cut; a walk to someone stops by the side drawing's reach. Cloth rigs can't sit.
    Walks go straight from mark to mark (no path round houses on the para map yet).
- Panoramas for the sets (`assets-library/sets/GEMINI-PANORAMA-REQUEST.md`).
- Wrist step, Ma's pallu and the lungi as moving pieces (pilot README, steps 4–5).

## Credit
Copied or adapted code keeps its MIT notice in `cartoon/THIRD_PARTY.md`:
- A: "Copyright (c) 2026 saymi313". Its `cardtoon.js` / `dressing.js` are from the
  cartoon-3d-short skill, also MIT.
- B: "doorlessai".

## Decisions for Tanvir
1. Go with this direction: three.js stage + cut-out + pose images?
2. Background for the proof: `bg-cha-dokan-new.png`, with its split into depth layers?
3. Add L5 action poses to the Gemini prompts now?
4. 9:16 (Shorts) needed now, or later?
