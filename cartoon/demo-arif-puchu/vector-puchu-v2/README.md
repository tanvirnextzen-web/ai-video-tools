# Puchu v2 — sit fix + real-cat nature (candidate, NOT locked)

Tanvir 2026-12-22: "sit baad sob thik ache. real cat er nature adopt korar try korio"
Slim-natural size from vector-puchu kept unchanged (same gen.ts params).

## Engine change
`packages/kit/src/animal.ts` — cat-only clips in `animalActions` (species === "cat"):
- `sit` overridden: haunches down, spine slanted, front legs forward under chest
  as near-vertical columns together, hind paws beside them, tail curled round the side.
- `loaf`: belly down, forepaws tucked under chest, half-closed eyes, tail curled.
- `stretch`: cat stretch — front end down, forelegs extended flat, rump up, tail up curved.
- `groom`: sit, raise forepaw, lick it (tongue morph), wipe over face/ear, twice.
- `slowBlink`: open -> half -> closed hold -> half -> open, head dips.
- `earTwitch`: quick ear flicks, one ear then the other.
- `tailFlick`: tip-only twitch, body still.
- `knead`: loaf base, forepaws press alternately, body rocks, half eyes.
- `headTilt`: curious tilt, wide eyes, ears asymmetric.
- `rub`: cheek-first rub past a post/leg, body arcs, tail up, happy eyes.
- `pounce`: crouch, butt wiggle, tail low flicking, leap forward, land.

## Deliverables
- sheet.jpg — sit / loaf / stretch / groom peak frames, zoom-checked.
- test.mp4 — InstaBox render, behaviour sequence: walk -> headTilt -> earTwitch ->
  slowBlink -> sit + tailFlick -> groom -> loaf -> knead -> stretch -> walk to post ->
  rub -> pounce. 1280x720, 24fps.
- contact.jpg — frames across the sequence.
- Engine check: 0 errors, 5 foot-slide warnings (walk start, knead/rub transitions).

## Honest gaps (own eyes)
- Sit front legs read diagonal, not perfectly vertical columns; upper arm merges
  with same-colour torso, forearm+paw carry the read.
- Tail curls beside/behind the haunch; true wrap in front of hind paw is hidden
  by tail z-order behind the legs in profile.
- Groom paw reaches chin/cheek height, not fully over the ear; wipe reads as paw
  raised to face.
- Loaf tail curls over the back rather than wrapping the side.
- Flat vector, no illustrated shading (unchanged from v1).
- Not locked, old reference not replaced, no other character touched, no post.
