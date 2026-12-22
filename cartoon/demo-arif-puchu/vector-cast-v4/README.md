# Vector cast v4 — Gemini v3 fixes, InstaBox render

Status: candidate only. NOT locked, old reference NOT replaced, nothing posted.
Gemini v3 scores: Arif 5, Puchu 3, Ma 5, Karim 5.5, Rasel 4.5, Mitu 4.5, Bhulu 3 (threshold 7).
Sheet: sheet.jpg old illustrated vs v4 (own zoom frame-check, 2 iterations).
Movement: test.mp4 5s 1280x720 24fps, contact.jpg frame-checked.
Validate: 7 toon + test scene PASS.

## Engine changes
- animal.ts: new look fields bodyLen / tailLen / collarW; collar moved/widened,
  bigger gold tag; tabby stripes wider. gen: Puchu/Bhulu compact body (0.78/0.8),
  shorter thicker legs, bigger head, thicker tail, Puchu color3 dark tabby
  (was white bars), Bhulu collarW 1.9.
- model.ts: curly = 16 ring clumps + 2 staggered fringe rows + side clumps,
  smaller base cap; braids shorter/forward, 5 segmented ellipsoids, bigger
  2-loop bows at chest; capBack rear peak longer; gamchha further to shoulder;
  saree pallu wider with wider gold border; lungi tight plaid lines (not
  checkerboard); saree/dress skirt pleat lines.
- gen-cast.ts: shoe x1.3 (was x1.85 blob), Ma saree brighter teal.

## Per character / honest gap (own eyes)
- Arif: fringe clumps lower, shoes smaller with white sole. Gap: hair still
  reads smooth helmet at sheet size, separate curls weak; shoe front blob.
- Puchu: compact body, big head/ears, green eye, whiskers, thick tail.
  Gap: side profile only, front legs merge into body blob, tabby stripes
  barely visible, not front chibi like old.
- Ma: wider pallu, pleated flared skirt, gold hem, bun, bindi. Gap: pallu
  still mostly border line, skirt trapezoid.
- Karim: tight plaid lungi, button placket, gamchha at shoulder edge.
  Gap: gamchha partly hidden by arm, shirt checks fine but flat.
- Rasel: rear cap brim visible in profile/contact, front tufts, panels.
  Gap: front view cap still reads forward dome.
- Mitu: braids forward, pink bows bigger, pleated frock, puff sleeves.
  Gap: bows read pink bars at sides; in test contact one braid detaches/
  floats when turning, braids wavy not plaited.
- Bhulu: compact, floppy ear, red collar + gold tag now visible, thick tail.
  Gap: legs merge, eye huge white, body still profile-long vs old front.

## Machine accounting
- VM: cast gen 39.6s + 41.1s (2 iterations), sheet frames parallel 24.2s +
  14.9s, validate PASS, contact/QA. ~12:07-12:10 Asia/Dhaka.
- InstaBox: pipeline one call, workers=4, test render 120f 1280x720 in
  83.7s engine (86s wall) vs VM v3 test 241.6s = ~2.9x faster render.
  Sync+download overhead made total pipeline wall 757s (sync tar 5MB chunk
  upload ~6min, download chunk ~5min) — batch scenes per episode to amortize.
  md5 match, ffprobe 1280x720 24fps 5.00s verified.
- Home PC: not used.
