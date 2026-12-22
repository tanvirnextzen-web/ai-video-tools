# Arif v2 — hair sitting, human nature, ball grip (candidate, NOT locked)

Tanvir 2026-12-22: "chul bosa thik nai, human nature adopt koro, haat ball er
vitor diye jacche" (+ Gemini review — parent agent kore).

## 1. Chul bosa (hair sits on the skull)
Root cause: `curly` hair chilo ekta boro bumpy ellipsoid cap — mathar upor
bosano helmet, soja fringe edge, sideburn nai.
Fix (`packages/kit/src/cartoon/model.ts`, curly case):
- Thin shell grown off the skull itself — hair follows head curve.
- Choto alada clump skull surface-e (crown ring + tousled top).
- Fringe 7 clump uneven height — zigzag hairline, straight cut nai.
- Sideburn tapered lock kaan-er samne, mid-ear porjonto.
- Nape clump pichone niche.
Zoom frame-check: front/profile-e hairline mathay bose, sideburn dekha jay.

## 2. Human nature
- `idle` rework (`rig.ts`): weight shift foot-to-foot (hips sway +
  counter-tilt, shoulder late answer), arm hang sway lag, head glance,
  toe tap 2 bar. Breathing/blink behavior age thekei on.
- Notun `fidget` clip (`human.ts`): weight shift, arm swing, shirt tug,
  side glance, toe bounce.
- Notun `lookTurn` clip: chokh/mathaa age, shoulder pore, hips sheshe —
  body turn-er age look.
- Walk: arm swing opposite legs (age thekei chilo, test-e verify).
- Jump: anticipation crouch + squash, land squash (age thekei chilo).

## 3. Ball grip (haat ball-er vitor diye jacche)
Root cause: grab hand anchor ball CENTRE-e boshato — haat ball-er vitor.
Fix (scene): `grab.fit` point ball surface-e ([-29,30], niche-bam edge)
hand anchor-e boshe; engine holding hand (grip variant, angul bondho)
prop-er UPORE draw kore — angul ball-er gaye wrap kore, thumb niche.
Ball r42 (hand-er tulonay boro, age r28 chilo).
Zoom proof: `zoom-ballgrip.png` — angul ball surface-e, vitor diye na.

## Deliverables
- sheet.jpg — old vs new front/profile + joy/fidget/scratch/ballgrip.
- test.mp4 — 28s 1280x720 24fps InstaBox: idle -> fidget -> lookTurn ->
  walk -> say -> point -> laugh -> scratch -> walk -> ball grab surface ->
  present hold -> jump held -> release -> wave -> walk.
- zoom-ballgrip.png / zoom-front.png / zoom-profile.png — zoom proof.
- Engine check: 0 error, 0 warning, 1 hint (no-anticipation walk/wave).

## Honest gaps
- Chul ekhono flat vector mass, alada curl strand bojha jay na; top ektu
  flat, side profile-e nape blob.
- Grip hand ekta fist-grip shape — alada 4 angul ball ghire na, angul-er
  dag + thumb diye wrap bojha jay.
- Fidget shirt-tug haat hem porjonto puropuri jay na.
- Flat vector shading vs illustrated old.
- Not locked, old reference replace na, post na.

## Machine accounting
- VM: gen/scenes/stills/sheet/check ~13:34-13:37 Dhaka.
- InstaBox: test+ballgrip ek batch, test render 188.5s (672 frame,
  281ms/frame), ballgrip 14s, md5 match duitai; pipeline wall 1192s
  sync+chunk download overhead shoho. Home PC use hoyni.
