# Vector cast v2 — Gemini feedback applied (validated with own eyes)

Status: candidate only. NOT locked, old reference NOT replaced.
Sheet: sheet.jpg old illustrated vs v2. Movement: test.mp4 5s 854x480 walk/talk/reaction, contact.jpg frame-checked.
Validate: 7 toon + test scene PASS (toon validate exit 0).

## Validation note
Gemini scores (Arif3 Puchu2 Ma3 Karim1.5 Rasel3 Mitu3 Bhulu2) matched own-eyes v1 flaws:
huge touching eyes, thin long bodies, Karim dot-checks + sweater bib, thin side animals.
Head ratio 0.44-0.45 not applied literally (would hide shoulders/break anchors);
head enlarged ~1.15-1.22x over cartoon proportions instead.

## Kit changes (packages/kit)
- look.ts: gamchha, lungi, bindi fields.
- model.ts: checks = plaid grid lines (not dots/checkerboard), shirt button strip,
  gamchha vertical red-white checked strip over shoulder front+back, lungi plaid skirt
  colour, saree pallu wider + pleat lines, bun bigger, curly 10+2 clump spheres,
  braids two 4-segment front braids + connector + bows, cap panel seams, bindi.
- piece.ts: gamchha/saree/lungi colour regions edged.
- face.ts: wider moustache, iris+highlight on oval eyes.
- build.ts: gamchha/gamchhaLight/lungi/bindi palette.
- animal.ts: head/earSize/tailW/legW multipliers.
- gen-cast.ts: chibi anatomy (bigger head, wider torso, thick limbs, smaller
  wider-spaced eyes, ink #2E1A10), Karim heavy 0.62 stocky, animals chunky big-head.

## Per character changed / gap
- Arif: chibi ratio, smaller spaced eyes iris+glint, curl clumps, thick limbs.
  Gap: hair still reads smooth cap at sheet size, sneakers small.
- Puchu: bigger head/ears, thicker legs/tail, whiskers, tabby bands, green eye,
  pink nose, white chest/socks. Gap: still side-profile thin vs chibi front old.
- Ma: wider pallu gold border, pleats, bigger bun, bindi, fuller figure.
  Gap: pallu still narrow diagonal, bun tall.
- Karim: plaid grid shirt + button strip, vertical gamchha, stocky belly,
  wider moustache. Gap: lungi plaid colour regions do not render (solid blue
  skirt volume covers) — lungi field present, visual plaid missing.
- Rasel: chibi, cap panels + rear brim in profile, thick limbs.
  Gap: front view cap reads forward, hair tufts hidden under cap.
- Mitu: 4-seg braids connected, blush, chibi. Gap: pink bows not visible
  (behind braid/dress), frock not flared.
- Bhulu: bigger head, floppy ears, cream muzzle/chest, red collar+gold tag,
  thicker legs/tail. Gap: side profile long vs chubby front old.

## Machine
VM only ~10:48-10:57 Dhaka. Cast gen + 3 sheet render passes (~50s+42s+42s),
validate PASS, test render workers=4 120 frames 235.7s. InstaBox/Home PC not used. No post.
