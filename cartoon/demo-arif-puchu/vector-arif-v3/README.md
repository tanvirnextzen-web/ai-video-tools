# Arif v3 — grip rebuild, iris eyes, curl highlight, sole/socks (NOT locked)

Gemini v2 4.8/10, grip regressed 3.0 (zoom fail, white halo), dot eyes, helmet hair.

## Grip rebuild (palmBack -> ball -> fingersFront)
- Engine: hand `grip` variant split into two parts in `packages/kit/src/cartoon/build.ts`:
  `palmBack{side}` on wrist/forearm bone (stays UNDER held prop — only hand-bone parts
  lift over it) + `fingersFront{side}` on hand bone (over prop), both `visibleWhen` grip.
- `packages/kit/src/rig.ts`: fingersFront = curved finger arc wrapping ball front +
  opposing thumb low + curved finger lines; palmBack = palm behind ball.
- Ball art: full dark outline, NO white seam/mask/halo; dark inner seam + contact
  shadow ellipse under fingers. Ball centre fitted to `palm` anchor; stance pose
  (present foreshortened the hand). Forearm visibly enters palm behind ball.
- Hand anatomy x1.35 so fingers span the ball. Zoom-validated own eyes (3 iterations:
  spike fingers -> tiny fingers -> arc wrap).

## Eyes / nose / blush
- Eye scale 0.72->0.92, pupil ratio up; iris 1.9x pupil + big highlight + small glint
  (`face.ts`). Soft U-stroke nose front, nostril dots only in profile. Blush opacity up.

## Hair
- Lower front hairline, interior highlight on crown clump tops (subtle, hairLight mix
  0.38->0.13 after grey-patch iteration). Still flat mass at sheet size — honest gap.

## Sneakers
- Shoe scale 1.86->~1.19 (no blob), sole thicker (3.8), socks longer/wider — white
  sole + socks visible front and profile.

## Deliverables
- sheet.jpg old vs v3, test.mp4 28s 1280x720 24fps InstaBox, zoom-ballgrip.png,
  zoom-front.png, contact.jpg, frame-grip-video.png (21s frame from test.mp4).
- Debug: 2 info findings (jump prop pop), no errors.

## Machine accounting
- VM: gen/stills/sheet/zoom/debug ~14:12-14:18 Dhaka.
- InstaBox: test+ballgrip one batch; test render 206.5s (672f), ballgrip 15s (72f),
  md5 match both; pipeline wall 1247s sync+chunk download overhead. Home PC not used.

## Honest gaps
- Hair still helmet-like flat mass; highlight reads as small patch on top.
- Nose button circle still visible front with U inside.
- Fingers one arc pad, not 4 separate fingers; thumb small.
- Not locked, old reference not replaced, not posted.
