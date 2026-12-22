# Vector cast v3 — Gemini v2 re-review fixes (validated with own eyes)

Status: candidate only. NOT locked, old reference NOT replaced.
Gemini v2 scores: Arif 4.5, Puchu 2.5, Ma 4.5, Karim 4, Rasel 4, Mitu 4, Bhulu 2.5 — not production usable.
Sheet: sheet.jpg old illustrated vs v3. Movement: test.mp4 5s 854x480 walk/talk/reaction, contact.jpg frame-checked.
Validate: 7 toon + test scene PASS (toon validate exit 0).

## Kit changes (packages/kit)
- model.ts: curly front fringe clump row lower on forehead; braids forward/longer with
  2-loop pink bows (root cause found: below-brow hair z-cap was cutting front braids —
  exempted at |x|>0.7u); capBack longer rear peak + front hair tufts; gamchha shifted to
  shoulder; shirt button placket; saree pallu band with gold edges; skirt flare taper;
  lungi checker plaid; bun rounder.
- piece.ts: front-hair field keeps forward-hanging hair (braids) below the chin;
  skirt cast box widened for flare.
- build.ts: skirt cloth overlay part added (flare/pleats/plaid/saree border colour
  regions were generated but never drawn); puffSleeves support.
- look.ts: puffSleeves field.
- animal.ts: collar band 2.4x wider, tag bigger.
- gen-cast.ts: kids head x1.38-1.4, shorter legs/torso, wider torso/hips, thick limbs,
  shoe x1.85 (white sole + socks visible); Puchu head 2.1/legs 0.45/legW 2.4/tailW 3.0;
  Bhulu head 2.0/legs 0.6/legW 2.3/tailW 2.4/earSize 1.3.

## Per character changed / honest gap
- Arif: bigger chibi head, fringe curl clumps, chunky blue sneakers white sole, socks.
  Gap: hair still smooth cap mass at sheet size, separate curls weak; legs short/stubby.
- Puchu: big head, thick legs/paws/tail, whiskers, tabby, green eye, pink nose, white
  chest/socks. Gap: side profile only in sheet, body still long vs chibi front old;
  chest patch small.
- Ma: gold-edged diagonal pallu reads clearly, flared saree skirt + gold hem, bun, bindi.
  Gap: skirt trapezoid-flat, pleats not visible, bun tall cone.
- Karim: plaid lungi now visible (checker), button placket, gamchha on shoulder, stocky.
  Gap: lungi checkerboard not fine plaid lines, skirt trapezoid, gamchha still centre-ish.
- Rasel: front hair tufts under cap, cap panels, chunky sneakers. Gap: rear brim not
  visible from front (profile only), cap still reads forward in front view.
- Mitu: braids now visible forward with pink bows, puff sleeves, flared frock, blush.
  Gap: braids read wavy long hair more than segmented plaits, frock trapezoid, bows small.
- Bhulu: chunky legs/paws, thick tail, floppy ear, cream muzzle/chest, gold tag visible.
  Gap: red collar mostly hidden behind ear/head in profile, body long, eye huge white.

## Machine
VM only ~11:21-11:34 Asia/Dhaka. Cast gen ~37s per pass (several fix passes),
sheet frames parallel ~20-54s per pass, validate PASS, test render workers=4
120 frames 241.6s. InstaBox/Home PC not used. No post, no lock.
