# Handoff Prompt — পুচুর উল্টা বুঝ Vector Cast, Remaining Characters

You are a coding agent continuing 2D cartoon character work for Tanvir Ahmmed.
Read this whole file first. Work ONE character at a time. Do not redesign locked
designs. Do not lock or post anything — Tanvir passes each character himself.

## Project location

- Repo: `~/workspace/video-tools/` (git, GitHub tanvirnextzen-web/ai-video-tools, main)
- New vector engine + all current work: `~/workspace/video-tools/cartoon/`
  (this replaced the old illustrated pipeline on 2026-12-22, commit 9236ecf;
  old illustrated assets are deleted from disk, only in git history before 9236ecf)
- Engine: `cartoon/packages/kit/src/` — key files: `cartoon/model.ts` (proportions,
  hair, saree), `cartoon/build.ts` (parts, grip layers), `cartoon/look.ts` (palette,
  plaid, gamchha), `human.ts` (human clips), `animal.ts` (cat clips), `rig.ts`
  (idle weight-shift, walk), `proportions.ts`
- Character work: `cartoon/demo-arif-puchu/`
- InstaBox render pipeline: `cartoon/demo-arif-puchu/instabox-pipeline/instabox_render.py`
  (read its README first; batch ALL scenes in ONE call, workers=4, md5 verify;
  sync+download overhead dominates small renders)

## Method that worked (follow exactly)

1. **One character at a time.** Tanvir, 2026-12-22: "eibar ekta kore character
   suru koro. size gulo vutka hocche." Doing all at once made sizes fat/chunky.
2. **Slim-natural size**: not fat/chunky (bhutka), not skinny tube. Measure the
   old locked design proportions (head/body/leg ratios in heads) and match.
   Kids ~3.1 heads, adult woman ~3.6 heads.
3. Deliver per character in `demo-arif-puchu/vector-<name>/`:
   - `sheet.jpg` old-vs-new front/profile + expressions, zoom frame-checked
     with your own eyes (iterate 2-3 times, fix what you see)
   - `test.mp4` behaviour sequence, InstaBox render, 1280x720 24fps
   - `contact.jpg`, `README.md` with honest gaps, kit `<name>.toon.json`, `gen.ts`
   - Engine check 0 errors; validate PASS
4. Show Tanvir sheet + video. He passes or asks fix. Only then next character.
5. **Never lock, never replace old reference, never post** without his word.
6. Gemini review when he asks: dedicated chat
   https://gemini.google.com/app/473a328b7a9d75b3 "Cartoon Feedback Script
   Coding - IKri", account tanvir.nextzen@gmail.com. Strict no-miss review,
   validate feedback with your own eyes, never blindly apply. Threshold 7/10.
   Scores so far were harsh (cast v3: Arif 5, Puchu 3, Ma 5, Karim 5.5,
   Rasel 4.5, Mitu 4.5, Bhulu 3) — Tanvir's own pass matters more.

## Passed examples (copy this quality bar)

- **Puchu PASS** `demo-arif-puchu/vector-puchu-v2/` — slim-natural orange tabby,
  white chest/tail tip, green eyes, pink nose/inner ears, whiskers. Real-cat
  nature clips in `animal.ts`: proper sit (haunches down, front paws together,
  tail curl side), loaf, stretch, groom paw-lick+wipe, slowBlink, earTwitch,
  tailFlick, knead, headTilt, rub, pounce butt-wiggle. Quadruped logic always:
  four paws on ground, never raises paws like human hands, mouth-grip props,
  head-balance carry. Asset copies in `agent-handoff/assets/passed-puchu/`.
- **Arif PASS** `demo-arif-puchu/vector-arif-v3/` — 9yo, brown curly hair sitting
  on skull (hairline, sideburns, nape — not helmet cap), coral tee single yellow
  stripe, navy shorts, white socks, blue sneakers white sole. Human-kid nature:
  idle weight-shift, fidget shirt-tug, lookTurn (head first, shoulders, hips),
  walk arm-swing opposite legs, facepalm, scratch head, sit cross-leg.
  Asset copies in `agent-handoff/assets/passed-arif/`.
- **Ma candidate** `demo-arif-puchu/vector-ma-v2/` — 30s mother, bun, teal saree
  gold border, wide pallu, bindi. Gemini v1 scored 4.3 (thin pallu strap, bun
  invisible, dot eyes, plate grip float); v2 fixes those. Awaiting Tanvir pass.
  Asset copies in `agent-handoff/assets/ma-candidate/`.

## Remaining characters (locked design specs, do not redesign)

Order suggested: Karim → Rasel → Mitu → Bhulu → Dadu → Mini. One at a time.

1. **করিম চাচা (Karim Chacha)** — tea-stall owner, middle-aged, mustache,
   green checked shirt WITH button placket, red-white gamchha draped vertically
   over shoulder (NOT red bib/sweater-knot), blue plaid lungi (tight plaid
   lines, not checkerboard, not solid), stocky but natural. Nature: pour tea
   kettle grip, wipe glass with gamchha, count spoons/money, scold-laugh,
   sit on bench, call customers. Voice later: Orus.
2. **রাসেল (Rasel)** — 10yo boy, mischievous, BACKWARDS blue cap (rear brim
   behind ear clearly visible in profile, panel seams, dark hair tufts at front
   cutout — not forward dome/bowl), green shirt, navy shorts, sneakers.
   Nature: teasing grin, sneak tiptoe, point-laugh, run, ball grab, shrug.
   Voice later: Fenrir.
3. **মিতু (Mitu)** — 7yo girl, two braids FORWARD over shoulders, segmented
   plaits ending in real 2-loop pink bows (not pink dots/bars), yellow frock
   flared with pleats + puff sleeves, pink sandals, blush. Nature: skip walk,
   braid swing lag, clap, twirl frock flare, surprised hands cheeks.
   Voice later: Leda candidate.
4. **ভুলু (Bhulu)** — brown village dog, floppy ears, cream chest/muzzle/paws,
   wide red collar + gold tag visible, natural dog proportions (not skinny
   profile, not bhutka). Real-dog nature: tail wag whole rear, ear flop lag,
   sniff ground, dig, shake water off, sit scratch ear with hind paw, pant
   tongue, chase, mouth-grip bone. Dog sounds only, no speech.
5. **রহিম দাদু (Rahim Dadu)** — elderly, white beard, round glasses, white
   panjabi, blue checked lungi, walking stick grip (hand ON stick top,
   fingers wrap). Nature: slow walk stick tap, beard stroke thinking,
   glasses adjust, sit slow knees, wise point, laugh belly. Voice not locked.
6. **মিনি (Mini)** — chubby white rabbit, light red eyes, light pink inner
   ears. OCCASIONAL surprise guest only, not every episode. Nature: hop with
   ear lag, nose twitch, sit groom ears, thump hind foot. Voice not locked.

Old locked cast doc copy: `agent-handoff/assets/old-cast/CAST-LOCKED.md`.
Last all-cast sheet (v4, sizes bhutka — reference only, do not copy sizes):
`agent-handoff/assets/old-cast/vector-cast-v4-sheet.jpg`.

## Hard rules learned the hard way

- **Grip**: hand must be ON prop surface, fingers wrap, thumb opposing.
  Layer order palmBack → prop (full outline, no white halo/mask) → fingersFront
  + thumbFront, contact shadow. Hand through ball / floating wrist = fail.
  Zoom proof frame required for every grip.
- **Hair sits on skull**: hairline follows head curve, sideburns, nape.
  Helmet/mushroom cap = fail. Cap/braid/bun signature must read in profile.
- **Eyes**: big iris + highlight + blush; staring dot pupils = fail.
- **Movement logic**: every movement has a story cause, no irrelevant/
  decorative motion. Humans grab with hand contact; animals mouth-grip/push.
  Prop in mouth = no talking. Listener reacts (blink/tilt/nod), never statue.
  Dead-hold 0: breathing + blink always on.
- **Framing**: cinematic cartoon shots — wide establishing → medium → CU
  punchline, listener reaction mandatory, hard cuts, never dissolve drawings.
- Flat vector, no illustrated shading — known ceiling, don't fake it.

## Episode rules (when cast done, only on Tanvir's order)

- Series পুচুর উল্টা বুঝ, শিমুলপাড়া village, Puchu literally misunderstands
  idioms, Arif teaches. Comedy first, everything Bangladeshi Bangla inside
  video (dialogue, subtitles, titles). No A/B vote endings. Hidden paw-print
  every episode. Mini occasional only.
- **Duration: good story hole max 15 min** (Tanvir 2026-12-22). Quality over
  length; do not pad.
- TV 3-act mandatory: Setup (place+characters+want+obstacle) → Problem →
  3 escalating tries → Payoff + tag. Cold hook first 2-3s, setup context
  immediately after. Dialogue lean (5-8 words/line, spoken Bangla not book
  language), visual gags carry comedy, rule of three escalating.
- **TV checker mandatory every delivery**: beat gap ≤2.5s, dialogue gap ≤2s,
  BGM bed no silent gaps, loudness -14 LUFS true peak ≤-1 dB, logic gate
  (prop/movement/framing checklist). FAIL = render block. Show checker report,
  never claim PASS from memory. (Old checker was in deleted illustrated tree;
  rebuild in new tree if missing, same rules.)
- Production order: script approval → character+expressions → audio →
  storyboard approval → final. Voice age-match gate: Puchu 4-5yo child
  (Zephyr, passed), Arif 9yo Puck, Ma 30s Sulafat, Karim Orus, Rasel Fenrir.
  Voice-first timing: Whisper word timings drive viseme + subtitle exact speech,
  exactly one subtitle, Bangla shaping via PIL/raqm or Remotion, never ffmpeg
  drawtext.
- Render on InstaBox batch (full potential), VM for QA/mix/checker parallel.
  Report machine accounting: VM/InstaBox start-end-duration.
- Posting approval-first always; Facebook AI label ON for new AI posts;
  FB + YouTube surfaces. Daily posting is PAUSED — never auto-post.

## First task for you

Start with **Karim Chacha alone**, slim-natural, sheet + behaviour test video
(InstaBox), honest gaps in README. Show Tanvir, wait for pass before Rasel.
