# Arif vector slim-natural (candidate, NOT locked)

Tanvir 2026-12-22: Puchu pass, Arif ekla. Size bhutka na, tube-o na.

## Old measure (model sheet front panel)
Total ~3.1 heads; head ~0.32H, tee torso ~0.27H, shorts+legs+shoes ~0.36H,
head width ~ shoulder width, arms slim-medium, single yellow stripe mid-tee,
navy shorts above knee, white socks, blue sneakers white sole/toe.

## Changes vs v4 bhutka
- head x1.38 -> x1.02, torso x1.18 longer, shoulders x1.3 -> x1.14,
  waist x1.34 -> x1.10, hips x1.32 -> x1.12, heavy 0.22 -> 0.08,
  limbs thick -> normal x0.92/0.94, shoe x1.38.
- stripeWidth 0.36 = single yellow band (0.16 gave 3 bands, 0.55 half-yellow).
- Curly hair cap narrower/taller (model.ts ellipsoid 0.98/0.88 -> 0.90/0.96,
  bumpy stronger) so clumps read less like a flat helmet.
- 3 iterations frame-checked (front/profile/scratch/sitcross zoom).

## Engine clips added (`packages/kit/src/human.ts` humanClips)
- `scratchHead`: hand to side of head, rapid rubs, head tilt, other hand hip.
- `sitCross`: hips drop to floor, thighs spread, shins folded, hands to knees.
Existing clips used: walk, run, talk/say viseme cues, point, laugh, facepalm,
jump, wave, grab/release prop (ball, hand anchor), blink/breathe behaviors.

## Deliverables
- sheet.jpg — old front/profile vs new front/profile + joy/surprised/facepalm/
  scratch/sit-cross.
- test.mp4 — 24s 1280x720 24fps, InstaBox render (576 frames, engine 74.2s,
  129ms/frame, workers=4, md5 match; pipeline wall 836s sync+download overhead).
  Sequence: walk -> say viseme -> point -> surprised -> laugh -> facepalm ->
  scratchHead -> run -> grab ball -> jump -> release -> sitCross -> joy -> wave -> walk.
- contact.jpg — 12 frames across sequence.
- Engine check: 0 errors, 0 warnings. Validate PASS.

## Honest gaps (own eyes)
- Hair still reads as a dark cap at sheet size; individual curl clumps weak,
  forehead fringe low/flat vs old layered curls framing ears.
- Front shoes read as blue blobs; white sole thin, toe cap/laces not visible front.
- Socks barely visible (thin white line above shoe).
- Facepalm hand lands near mouth/chin in front view, not forehead.
- Scratch hand reaches ear/side of head, not top curls.
- Sit-cross legs mostly hidden under torso/shorts; crossed shins not clearly read,
  shoes hidden.
- Legs merge into one column front view; shorts short, thigh gap absent.
- Flat vector shading vs illustrated old; nose button round, old smaller.
- Not locked, old reference not replaced, no other character touched, no post.
