# Puchu alone — slim-natural vector (candidate, NOT locked)

Tanvir 2026-12-22: one character at a time, sizes were "bhutka" (fat/chunky).
Puchu first, slim-natural.

## Old measured proportions (model-sheet.webp, side panel)
Orange-pixel bbox 413x495 px. Visual ratios vs total height H:
head height ~0.38H, body chest-rump ~0.46H, leg ~0.34H,
tail curve ~0.60H, tail thickness ~0.09H. Front sitting: head width
~0.6 of body width, big green eyes, white chest/muzzle/paws, pink
nose/inner ears, tapered tabby stripes, white tail tip.

## Params (gen.ts) vs v4 chunky
- build chunky -> normal; head 2.15 -> 1.58; legs 0.42 -> 0.76;
  legW 2.7 -> 1.55; bodyLen 0.78 -> 1.0; tailW 3.8 -> 2.35;
  tailLen 0.8 -> 0.82; earSize 1.3 -> 1.02; eyes 1.25 -> 1.08;
  muzzle 0.55 -> 0.74; coat #f28c28 -> #f29a3e, stripes #d97732.
- Markings: chest, belly, tailTip, socks, stripes, muzzle; whiskers;
  green iris #3f9e4d, pink nose/earInner.
- Iterations: v1 head1.52/legs0.88 front stilts; v2 head1.68/legs0.76
  front head too wide; v3 head1.58/muzzle0.74 final candidate.

## Deliverables
- sheet.jpg old vs new front/profile/half/sit/joy/surprised zoom
- test.mp4 (InstaBox) 8s walk -> surprised -> talk viseme cues ->
  jump -> sit + tail wag + joy. Blink/breathe behaviors on.
- Engine check: 0 errors, 2 foot-slide warnings at sit/wag end.

## Honest gaps (own eyes)
- Front view head wide/triangular, body narrow behind it — engine
  front design, not old sitting chibi. Profile/half/sit read natural.
- Profile body slimmer/shallower than old, tail thinner, white tail
  tip weak, socks read brown-orange not white paws.
- Flat vector, no illustrated shading; pupil large black.
- Not locked, old reference not replaced, no other character touched.

## Machine accounting
- VM 12:29-12:32 Dhaka: measure, gen 3 iterations, stills, sheet, check.
- InstaBox: test render 192f 1280x720 workers=4 engine 5.2s (27ms/frame),
  pipeline wall 460s (sync+chunk download overhead), md5 match.
- Home PC: not used.
