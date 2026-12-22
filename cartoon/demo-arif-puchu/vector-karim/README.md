# Karim Chacha v1 — slim-natural vector (NOT locked)

Old locked sheet measured (`assets-library/characters/karim-chacha-front.png`, 745px):
~3.3 heads, head ~0.30H, shirt hem ~0.69H (untucked over the lungi), lungi hem
mid-shin, sandals; shoulders ~1.75 head widths, soft belly (not barrel).
v4 was bhutka: heavy 0.62, limbs thick, chibi x1.24. v1: heavy 0.36, head x0.95,
torso x1.22, shoulders x1.4, waist x1.12, hips x1.1, mouth lowered so the smile
shows under the moustache.

## Engine changes (opt-in look fields, Arif/Puchu/Ma unchanged)
- `pattern: "gingham"` (model.ts): three-tone Bangladeshi check — dark where bands
  cross, mid one way, light none, no outlines. Shirt placket keeps the print, one
  dark overlap seam, light buttons. `noPocket`, `checkLight`.
- Gamchha rebuilt: a cloth band hanging down the chest and the back, bridged over
  the near (wearer's left) shoulder, red-white gingham mostly red. Old one was a box
  beside the body (pushed both arms out, slab in profile).
- Lungi: a tube (not an A-line skirt), hem at mid-shin, gingham plaid without the
  tile outlines; untucked shirt hangs over its top; the leg cloth under it is cut
  flat at the hem (no blue blob at the ankles).
- Hair `sidePartShort`: high hairline over a bare forehead, swept top with a
  wave, short sides, sideburns, tapered nape, ears out (not a helmet cap).
- `browThick` (bold brows), `moustacheY` (moustache above a lower mouth).
- Clips (human.ts): `pourTea` (kettle held, long pour, wrist tips the spout,
  glass low in the far hand), `wipeGlass` (glass rubbed on the gamchha),
  `countMoney` (six thumb flicks, nod each), `bellyLaugh`, `callOut` (hand cupped
  at the mouth, other arm beckoning), `sitBench`. Scold reuses Ma's `scold`.
- `pourTea` pose (v1 frame-check fix): arm held forward at the chest, wrist tips
  the spout down INTO the glass; the arm drops away from the chin before the wrist
  rights the kettle (first cut swung the kettle across the face). Held kettle art
  has no ground shadow (it floated in mid-air).
- `sitBench` (fix): the leg IK (feet pinned where he stood) folded the knees up to
  the chest and hid the shins. The clip now lets the foot IK go (`ik.footF/B.mix`
  → 0) as the hips drop: thighs level on a low tea-stall bench, shins down,
  sandals on the ground, hands on the knees. The sit turns to profile (3/4
  foreshortened the thighs into a blob).
- Stall sign `করিমের চা` is HarfBuzz-shaped outlines (`bn_text.py`, Nirmala UI
  Bold, fonttools + uharfbuzz in cartoon/.venv): the renderer's own `<text>`
  mis-shaped the ে vowel sign (drew করিস্ম).
- Held prop turns with the hand: kettle/glass art is pre-turned for the pour pose
  (`turned()` in make_scenes.py) so they hang upright without a broken wrist.
- Windows render fixes: `scripts/build.ts` runs tsc via node on win32;
  `packages/cli/src/video.ts` starts render workers from `render-worker-boot.mjs`
  (registers tsx first) — worker threads did not get the tsx loader.

## Deliverables
- Medium shots (pour, wipe, count) are actor scale 1.15 + a camera push-in; the
  first cut used scale 1.45 and cut the head off at the top of the frame.
- `sheet.jpg` old vs new (front, 3/4 both sides) + 8 behaviour poses + grip zoom.
- `test.mp4` 6 hard-cut shots, 1280x720 24fps: call customers + Bangla line →
  pour into the glass → wipe glass on gamchha → count money → scold + belly laugh → walk
  and sit on the bench. `contact.jpg` frame strip.
- `karim.toon.json`, `gen.ts`, `make_scenes.py`, `compose_sheet.py`, `render_test.sh`.

## Machine accounting
- This PC (Windows, 8 threads) only: Tanvir "ekhon only amar pc use kore".
  InstaBox/VM not reachable from here.
- Full 6-shot render (716 frames, `--workers 6 --mute`): 479 s wall first cut,
  second full run 422 s summed over the shots (482–709 ms/frame across runs).
  Single-shot re-renders 47–91 s.

## Checks (final files)
- `toon validate` karim.toon.json + all 17 scenes: PASS.
- `toon check` every frame, all 6 test shots: 0 errors. 1call/2pour/3wipe/4count/
  5scoldlaugh 0 warnings. 6sit: 2 `foot-slide` warnings (2.88–3.08 s, feet move
  7–10% of his height as the IK lets go and the feet come forward to the seated
  spot — a small shuffle while sitting down; see gaps).
- `toon debug` all 6 shots: no findings.
- Own frame-check (contact.jpg + zooms): head in frame, kettle fist on the bail,
  spout into the glass, glass in the far hand, seated feet on the ground, sign text.
- vitest full suite on this PC: 1145 pass, 53 fail. Most are timeouts (whole suite
  in parallel on 8 threads) and gitignored fixtures missing here (lipsync `l2.wav`,
  a visual golden PNG). The 7 files with real assertion failures (carry, held-sides,
  perf-determinism, anatomy extent, director golden, cast-looks, scenes-files) were
  re-run with and without the Karim kit changes (kit files stashed): the same 16
  failures both ways, so none comes from these changes.

## Honest gaps
- Sleeves are plain green (the check print is on the torso only).
- Side/3-4 views: the belly barely shows; torso reads flat from the side.
- Seated: the lungi's plaid drape is hidden; the lap cloth is plain blue and
  rounded (solid leg cloth has one palette colour, no print — the engine's solids
  take a flat fill only). The swap is a 2-frame cut on the motion at 3.0 s.
- Sitting down: the feet shuffle forward 0.2 s as the IK releases (check warns).
- Pour: no tea stream (the spout sits at the glass rim, so it reads as pouring
  straight in, not the high "long pour").
- Engine `<text>` Bangla shaping is wrong (ে); this shot uses outlines, but a
  speech bubble or subtitle with Bangla text would show the bug.
- Count/wipe end on `idle`, whose look-around turns his head away for a beat.
- Gamchha has no fringe; it does not leave the shoulder (wipe rubs the glass on it
  where it hangs).
- Hands are fists/one-pad fingers (Arif v3 gap), kettle grip palm shows as a
  small block above the fingers.
- Hair is one flat mass with a soft wave, no strand lines; no grey at the temples.
- Not locked, old reference not replaced, not posted.
