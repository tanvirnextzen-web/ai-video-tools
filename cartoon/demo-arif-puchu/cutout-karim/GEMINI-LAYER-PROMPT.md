# Gemini prompt: Karim Chacha layered front sheet (cut-out rig parts)

## How to use (Tanvir)
- Use the Gemini chat that made the Karim sheets.
- Send the 5 messages below one at a time. Attach
  `cartoon/assets-library/characters/karim-chacha-front.png` to every message.
- If one image comes out bad, ask for that message again. Don't mix two messages into one.
- Save the outputs to `cartoon/assets-library/candidates/karim-layers/` as
  `01-body.png`, `02-arms.png`, `03-hands.png`, `04-face.png`, `05-legs.png`.
- These are candidates, not locked. After you pass them, I will:
  - key out the magenta,
  - line each piece up with the locked sheet,
  - set the pivots,
  - build the rig.

Why layers: in the cut-out proof one flat sheet left a gap at the shoulder when the arm moved. It also had no open palm, no walk or sit, and the eyelids and mouths were mine, not the artist's.

---

## Message 1 — rules + body

```
Attached is the LOCKED front model sheet of my character "Karim Chacha" (Bangladeshi tea-stall
owner, 50s: green-and-cream gingham half-sleeve shirt, red-and-white check gamchha over his left
shoulder, blue check lungi, brown sandals, black hair with grey sides, thick black moustache).

I am making a 2D cut-out (puppet) rig for TV-style animation. Split this exact character into
separate body parts, like a paper puppet / Moho / After Effects rig.

STRICT RULES (apply to every image I ask for in this chat):
1. Do NOT redesign. Same character, same proportions, same line weight, same colours, same check
   pattern size, same painted shading style as the attached sheet. Copy it, no creativity.
2. Same scale as the attached sheet: the parts must fit back together into exactly this figure.
3. Background: one flat solid magenta #FF00FF, no gradient, no texture, no floor, no shadow.
   No magenta or pink anywhere on the character.
4. Every part is a separate island with at least 60 px of empty magenta around it. Parts must not
   touch or overlap each other on the page.
5. Joints overlap: where a part joins another (shoulder, elbow, wrist, neck, hip, knee), draw the
   end of the part as a full rounded cap that extends past the joint, so it can rotate without a
   gap. Do not cut it flat at the joint.
6. Paint the hidden areas: anything covered by another part in the sheet (shirt under the arms,
   neck under the head, the body under the gamchha) must be fully drawn and coloured, as if the
   covering part were removed.
7. No text, no labels, no arrows, no guide lines, no frame. Front view only, same light direction.
8. Output as large and sharp as possible.

THIS IMAGE — the body set, laid out left to right:
A. TORSO: shirt from collar to hem with NO arms and NO head. Paint the shirt fully at both
   shoulders and down both sides where the arms covered it (sleeve holes closed by the shirt).
   Show the neck stub (skin) above the collar. No gamchha on it: paint the shirt under it.
B. LUNGI + FEET: the lungi from waist to hem with both sandaled feet below, standing pose. Top
   edge tucks under the shirt hem (draw 30 px extra lungi above the waist so it overlaps).
C. GAMCHHA: the red check gamchha alone, exactly as it hangs over his left shoulder and chest.
D. HEAD + NECK: the head with hair, ears, eyebrows, eyes OPEN, moustache, but NO mouth (smooth
   skin under the moustache where the mouth was). The neck extends down 40 px below the chin
   as a rounded cap so it tucks into the collar.
```

## Message 2 — arms

```
Same rules as before (no redesign, same scale, flat magenta #FF00FF, separate islands, rounded
overlapping joint caps, no text). Attached is the locked sheet again.

THIS IMAGE — both arms, each split into 2 pieces, hands NOT included:
Row 1, his RIGHT arm (viewer's left):
  1. UPPER ARM: the short sleeve plus the bare upper arm down to the elbow. The top is a full
     rounded shoulder cap of shirt fabric (it will sit over the torso), the bottom a rounded
     elbow cap.
  2. FOREARM: elbow to wrist, rounded caps at both ends, skin only, no hand.
Row 2, his LEFT arm (viewer's right), same 2 pieces. The gamchha is NOT on this arm.
Each piece drawn straight, hanging down, exactly like the arms in the sheet.
```

## Message 3 — hands

```
Same rules as before. Attached is the locked sheet again.

THIS IMAGE — Karim's hands only, cut at the wrist with a rounded wrist cap, same skin tone,
same line weight, same size as in the sheet. Two rows: row 1 his RIGHT hand, row 2 his LEFT
hand. In each row, left to right:
  1. relaxed (as in the sheet)
  2. open palm facing the viewer, fingers spread (waving)
  3. pointing with the index finger
  4. closed fist
  5. gripping a handle (curled fingers with an empty gap where the handle goes: for a kettle)
  6. holding a small tea glass (curled around an empty space, no glass drawn)
```

## Message 4 — face: mouths and eyes

```
Same rules as before. Attached is the locked sheet again.

THIS IMAGE — face parts for lip-sync and blinking, painted in the same style as his face
(NOT flat icon mouths). All sizes match the face in the sheet.
Row 1, MOUTHS, each one a separate piece showing only the mouth and the skin right around
it (lips, chin skin), sitting under his thick moustache. The moustache itself is NOT included:
  1. closed, neutral (as in the sheet)
  2. slightly open, teeth just showing (for M/B/P release, "e")
  3. open, teeth and tongue showing ("a")
  4. wide open, jaw dropped (shout / big laugh)
  5. round "o" shape
  6. smile with teeth together ("ee")
Row 2, EYES, the pair of eyes with eyebrows and the skin around them, as one piece each:
  1. open (as in the sheet)
  2. half closed (upper lids halfway down)
  3. closed (lids shut, curved lash line, same skin tone)
```

## Message 5 — legs for walk and sit

```
Same rules as before. Attached is the locked sheet again.

THIS IMAGE — pieces for walking and sitting, front view:
Row 1, WALK: the lungi split for walking.
  1. LUNGI UPPER: waist to just above the knees, straight hanging cloth.
  2. RIGHT SHIN + FOOT: bare shin from the knee down with a brown sandal, rounded knee cap.
  3. LEFT SHIN + FOOT: the same for the left leg.
  4. LUNGI HEM: the lower part of the lungi from the knees to the hem, as a separate
     cloth piece that can swing.
Row 2, SIT (sitting on a low wooden bench, seen from the front):
  1. LUNGI SEATED: the lungi draped over his bent knees, thighs coming toward the viewer, cloth
     hanging between the knees. No bench drawn.
  2. RIGHT SHIN + FOOT seated: shin straight down from the knee, foot flat.
  3. LEFT SHIN + FOOT seated: the same.
```

---

## Later (only after the front set passes)
Send the same 5 messages for `karim-chacha-left.png` and `karim-chacha-right.png` (side
views: one arm and one leg each), and Message 1 for `karim-chacha-back.png`.
