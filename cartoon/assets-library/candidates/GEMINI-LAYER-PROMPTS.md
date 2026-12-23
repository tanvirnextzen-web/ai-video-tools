# Gemini prompts: cut-out layers for every character

## How to use (Tanvir)
- Use the Gemini chat that made the character sheets. One character at a time, one message
  at a time. Attach the file named in **Attach** to that message.
- Save each output to `cartoon/assets-library/candidates/<name>-layers/` with the file name
  shown in **Save as**.
- Push with `git add -f` (png is in .gitignore).
- All outputs are candidates, not locked. Nothing is used in an episode before your pass.

**Order:**
1. Karim L1 only.
2. I build the Karim rig and test video; you pass it.
3. Then the other characters.

If the Karim route needs a change, we find out after 1 message, not 36.

**What changed after the Karim review** (`karim-layers/REVIEW.md`): Gemini redraws heads
and arms in its own style, which drifts from the locked look.
- Everything already visible in a locked sheet is cut from the sheet itself.
- Gemini is asked only for:
  - **L1:** the body with the head and arms removed. An **edit** of the sheet, so framing
    and scale stay the sheet's.
  - **L2:** hands in new poses.
  - **L3:** mouths, eyes, brows.
  - **L4:** legs for walk and sit.

Characters: Karim (L1 redo) → Rahim Dadu → Rasel → Arif → Mitu → Ma → Bhulu → Mini → Puchu.
Arif and Puchu already passed as vector rigs. Do them last, and only if you want them as
cut-outs too.

---

## KARIM CHACHA

### Karim L1: body edit (redo)  ·  Attach `characters/karim-chacha-front.png`  ·  Save as `karim-layers/01-body-v2.png`
```
Edit the attached image (my LOCKED character sheet). Do not redraw the character.
Remove from the figure:
- the head, cut just above the collar
- BOTH arms INCLUDING the short sleeves (the sleeves belong to the arms)
- the red check gamchha on his shoulder
Then paint what was hidden behind them, so the body is complete on its own:
- each shoulder ends in a smooth rounded shoulder line, like a sleeveless vest, in the same
  green-and-cream check shirt (no sleeve, no sleeve hole, no skin)
- the shirt sides where the arms covered them, the shirt under the gamchha
- the neck (skin) rising 40 px above the collar, ending in a rounded top
Keep EVERYTHING else identical: same canvas size, same position and size of the figure,
same lungi, sandals, check pattern, colours, line weight and shading. No new details.
Flat solid magenta #FF00FF background, no shadow, no text.
```

---

## RAHIM DADU  (old man: white beard, round glasses, white panjabi, blue check lungi, cane)

### Rahim L1: body edit  ·  Attach `characters/rahim-dadu-front.png`  ·  Save as `rahim-dadu-layers/01-body.png`
```
Edit the attached image (my LOCKED character sheet). Do not redraw the character.
Remove from the figure: the head (cut just above the collar), BOTH arms including the
sleeves, and the walking cane.
Then paint what was hidden behind them so the body is complete on its own: each shoulder
ends in a smooth rounded shoulder line of the white panjabi (no sleeve, no skin), the
panjabi and lungi where the arms and cane covered them, and the neck (skin) rising 40 px
above the collar with a rounded top.
Keep EVERYTHING else identical: same canvas size, same position and size of the figure,
same colours, line weight and shading. No new details.
Flat solid magenta #FF00FF background, no shadow, no text.
```

### Rahim L2: hands + cane  ·  Attach `characters/rahim-dadu-front.png`  ·  Save as `rahim-dadu-layers/02-hands.png`
```
Draw only the hands of the character in the attached LOCKED sheet: old man's hands, thin and
bony, same skin tone, outline thickness and simple shading as the sheet. Do NOT add extra
wrinkles or realistic detail beyond the sheet's level. Each hand cut at the wrist with a
rounded wrist cap (a short piece of white sleeve cuff on it).
Row 1 his RIGHT hand, row 2 his LEFT hand, left to right: relaxed; open palm facing viewer;
pointing index finger; fist; gripping a handle (empty gap where the handle goes);
holding a small tea glass (curled around an empty space, no glass).
Row 3: his wooden walking cane alone, straight, full length, same as in the sheet.
Every piece a separate island with 60 px of space around it. Flat solid magenta #FF00FF
background, no shadow, no text, no labels.
```

### Rahim L3: face parts  ·  Attach `characters/rahim-dadu-front.png`  ·  Save as `rahim-dadu-layers/03-face.png`
```
Draw face parts for lip-sync and acting for the character in the attached LOCKED sheet.
Match the sheet's level of detail exactly: same simple cartoon shading and outline
thickness, NO extra wrinkles, pores or realistic detail. Sizes match his face in the sheet.
Row 1, MOUTHS (only the mouth inside his white beard, with the beard around it, no nose):
closed neutral (as in the sheet); slightly open; open with teeth and tongue; wide open
(shout/laugh); round "o"; smile.
Row 2, EYES (only the two eyes and the eyelids, NO eyebrows, NO glasses, NO forehead):
open (as in the sheet); half closed; closed.
Row 3: his round glasses alone (frame only, clear lenses shown as empty); eyebrows pairs:
neutral, raised (surprised), frowning (angry), sad.
Every piece a separate island with 60 px of space around it. Flat solid magenta #FF00FF
background, no shadow, no text, no labels.
```

### Rahim L4: legs  ·  Attach `characters/rahim-dadu-front.png`  ·  Save as `rahim-dadu-layers/04-legs.png`
```
Pieces for walking and sitting for the character in the attached LOCKED sheet, front view,
same scale, colours, check pattern, outline and shading as the sheet.
Row 1, WALK: lungi upper part (waist to just above the knees); right shin + foot with his
footwear (rounded knee cap at the top); left shin + foot; lungi lower part (knees to hem) as
a separate cloth piece that can swing.
Row 2, SIT (on a low bench, seen from the front, no bench drawn): lungi draped over his bent
knees; right shin + foot seated (shin straight down, foot flat); left shin + foot seated.
Every piece a separate island with 60 px of space around it. Joint ends drawn as rounded caps
that extend past the joint. Flat solid magenta #FF00FF background, no shadow, no text.
```

---

## RASEL  (boy: navy cap worn backwards, green tee, navy shorts, sneakers)

### Rasel L1: body edit  ·  Attach `characters/rasel-front.png`  ·  Save as `rasel-layers/01-body.png`
```
Edit the attached image (my LOCKED character sheet). Do not redraw the character.
Remove from the figure: the head with the cap (cut just above the collar) and BOTH arms
including the short sleeves.
Then paint what was hidden behind them so the body is complete on its own: each shoulder
ends in a smooth rounded shoulder line of the green tee (no sleeve, no skin), the tee sides
where the arms covered them, and the neck (skin) rising 30 px above the collar with a
rounded top.
Keep EVERYTHING else identical: same canvas size, same position and size of the figure,
same colours, line weight and shading. No new details.
Flat solid magenta #FF00FF background, no shadow, no text.
```

### Rasel L2: hands  ·  Attach `characters/rasel-front.png`  ·  Save as `rasel-layers/02-hands.png`
```
Draw only the hands of the character in the attached LOCKED sheet: a boy's small hands, same
skin tone, outline thickness and simple shading as the sheet, no realistic detail. Each hand
cut at the wrist with a rounded wrist cap.
Row 1 his RIGHT hand, row 2 his LEFT hand, left to right: relaxed; open palm facing viewer;
pointing index finger; fist; gripping a handle (empty gap where the handle goes);
thumbs up.
Every piece a separate island with 60 px of space around it. Flat solid magenta #FF00FF
background, no shadow, no text, no labels.
```

### Rasel L3: face parts  ·  Attach `characters/rasel-front.png`  ·  Save as `rasel-layers/03-face.png`
```
Draw face parts for lip-sync and acting for the character in the attached LOCKED sheet.
Match the sheet's level of detail exactly: same simple cartoon style and outline, no
realistic detail. Sizes match his face in the sheet.
Row 1, MOUTHS (mouth with the skin right around it, no nose): closed neutral (as in the
sheet); slightly open; open with teeth and tongue; wide open (shout/laugh); round "o";
cheeky grin.
Row 2, EYES (two eyes and eyelids only, NO eyebrows, NO forehead): open (as in the sheet);
half closed; closed.
Row 3, EYEBROW pairs: neutral, raised (surprised), frowning (angry), sad.
Every piece a separate island with 60 px of space around it. Flat solid magenta #FF00FF
background, no shadow, no text, no labels.
```

### Rasel L4: legs  ·  Attach `characters/rasel-front.png`  ·  Save as `rasel-layers/04-legs.png`
```
Pieces for walking and sitting for the character in the attached LOCKED sheet, front view,
same scale, colours, outline and shading as the sheet.
Row 1, WALK: the navy shorts alone (hips); right thigh + knee (skin, from the shorts hem to
the knee); left thigh + knee; right shin + sock + sneaker; left shin + sock + sneaker.
Row 2, SIT cross-legged on the floor, seen from the front: the shorts with both legs crossed
in front, as one piece.
Every piece a separate island with 60 px of space around it. Joint ends drawn as rounded caps
that extend past the joint. Flat solid magenta #FF00FF background, no shadow, no text.
```

---

## ARIF  (9-year-old boy: brown curly hair, coral tee with a yellow stripe, navy shorts, white socks, blue sneakers)

### Arif L1: body edit  ·  Attach `characters/arif-front.png`  ·  Save as `arif-layers/01-body.png`
Same text as **Rasel L1**, with "the head with the cap" changed to "the head with the curly
hair" and "green tee" changed to "coral tee with the yellow stripe".

### Arif L2: hands  ·  Attach `characters/arif-front.png`  ·  Save as `arif-layers/02-hands.png`
Same text as **Rasel L2**.

### Arif L3: face parts  ·  Attach `characters/arif-front.png`  ·  Save as `arif-layers/03-face.png`
Same text as **Rasel L3**, with "cheeky grin" changed to "big happy smile".

### Arif L4: legs  ·  Attach `characters/arif-front.png`  ·  Save as `arif-layers/04-legs.png`
Same text as **Rasel L4**, with "sock + sneaker" changed to "white sock + blue sneaker".

---

## MITU  (little girl: two black braids with pink bows, yellow puff-sleeve dress with lace hem, sandals)

### Mitu L1: body edit  ·  Attach `characters/mitu-front.png`  ·  Save as `mitu-layers/01-body.png`
```
Edit the attached image (my LOCKED character sheet). Do not redraw the character.
Remove from the figure: the head with the hair and BOTH braids (cut just above the collar),
and BOTH arms including the puff sleeves.
Then paint what was hidden behind them so the body is complete on its own: each shoulder
ends in a smooth rounded shoulder line of the yellow dress (no sleeve, no skin), the dress
where the arms and braids covered it, and the neck (skin) rising 30 px above the collar
with a rounded top.
Keep EVERYTHING else identical: same canvas size, same position and size of the figure,
same colours, lace, line weight and shading. No new details.
Flat solid magenta #FF00FF background, no shadow, no text.
```

### Mitu L2: hands + braids  ·  Attach `characters/mitu-front.png`  ·  Save as `mitu-layers/02-hands.png`
```
Draw pieces of the character in the attached LOCKED sheet, same skin tone, colours, outline
thickness and simple shading as the sheet, no realistic detail.
Row 1 her RIGHT hand, row 2 her LEFT hand (a little girl's small hands, each cut at the wrist
with a rounded wrist cap), left to right: relaxed; open palm facing viewer; pointing index
finger; fist; holding a handle (empty gap where it goes); waving with fingers together.
Row 3: her left braid with its pink bow, and her right braid with its pink bow, each as a
separate piece with a rounded top end.
Every piece a separate island with 60 px of space around it. Flat solid magenta #FF00FF
background, no shadow, no text, no labels.
```

### Mitu L3: face parts  ·  Attach `characters/mitu-front.png`  ·  Save as `mitu-layers/03-face.png`
Same text as **Rasel L3**, with "his face" changed to "her face" and "cheeky grin" changed
to "sweet smile".

### Mitu L4: legs  ·  Attach `characters/mitu-front.png`  ·  Save as `mitu-layers/04-legs.png`
```
Pieces for walking and sitting for the character in the attached LOCKED sheet, front view,
same scale, colours, outline and shading as the sheet.
Row 1, WALK: the lower part of the yellow dress with the lace hem as a separate piece that
can swing; right leg from the knee down with her sandal (rounded knee cap at the top); left
leg the same.
Row 2, SIT on a low stool seen from the front (no stool drawn): the dress draped over her
knees; right shin + sandal seated; left shin + sandal seated.
Every piece a separate island with 60 px of space around it. Flat solid magenta #FF00FF
background, no shadow, no text.
```

---

## MA  (mother: black hair bun, teal saree with gold border, pallu over the left shoulder, bangles)

### Ma L1: body edit  ·  Attach `characters/ma-front.png`  ·  Save as `ma-layers/01-body.png`
```
Edit the attached image (my LOCKED character sheet). Do not redraw the character.
Remove from the figure: the head with the hair bun (cut just above the blouse neckline) and
BOTH arms including the blouse sleeves. KEEP the saree pallu on her shoulder.
Then paint what was hidden behind them so the body is complete on its own: each shoulder ends
in a smooth rounded shoulder line of the blouse (no sleeve, no skin), the saree where the
arms covered it, and the neck (skin) rising 30 px above the neckline with a rounded top.
Keep EVERYTHING else identical: same canvas size, same position and size of the figure,
same colours, gold border, folds, line weight and shading. No new details.
Flat solid magenta #FF00FF background, no shadow, no text.
```

### Ma L2: hands  ·  Attach `characters/ma-front.png`  ·  Save as `ma-layers/02-hands.png`
```
Draw only the hands of the character in the attached LOCKED sheet: a woman's hands with her
bangles on the wrist, same skin tone, colours, outline thickness and simple shading as the
sheet, no realistic detail. Each hand cut at the wrist with a rounded wrist cap.
Row 1 her RIGHT hand, row 2 her LEFT hand, left to right: relaxed; open palm facing viewer;
pointing index finger; fist; holding a plate edge (thumb on top, fingers under, no plate);
holding a small glass (curled around an empty space, no glass).
Every piece a separate island with 60 px of space around it. Flat solid magenta #FF00FF
background, no shadow, no text, no labels.
```

### Ma L3: face parts  ·  Attach `characters/ma-front.png`  ·  Save as `ma-layers/03-face.png`
Same text as **Rasel L3**, with "his face" changed to "her face" and "cheeky grin" changed
to "warm smile".

### Ma L4: saree for walk and sit  ·  Attach `characters/ma-front.png`  ·  Save as `ma-layers/04-legs.png`
```
Pieces for walking and sitting for the character in the attached LOCKED sheet, front view,
same scale, colours, gold border, outline and shading as the sheet.
Row 1, WALK: the saree from the knees down to the hem, 3 versions: still, swaying to her
right (left foot stepping forward, its toes peeking under the hem), swaying to her left
(right foot peeking). Then her right foot and her left foot with sandals, alone.
Row 2, SIT on a low stool seen from the front (no stool drawn): the saree draped over her
knees down to the feet, with both feet peeking at the hem, as one piece.
Every piece a separate island with 60 px of space around it. Flat solid magenta #FF00FF
background, no shadow, no text.
```

---

## Animals (Bhulu, Mini, Puchu)
Animals walk on four legs, so their rig needs the **side view** as well. Per animal there are
4 messages:
- **A1:** front body edit
- **A2:** head parts
- **A3:** side body edit
- **A4:** side legs and tail

### BHULU (brown puppy, floppy ears, cream chest, red collar with gold bell)

**Bhulu A1  ·  Attach `characters/bhulu-front.png`  ·  Save as `bhulu-layers/01-front-body.png`**
```
Edit the attached image (my LOCKED character sheet). Do not redraw the character.
Remove from the figure: the head with the ears (cut just above the collar; KEEP the red collar
and bell on the body), the tail, and both front legs.
Then paint what was hidden behind them so the body is complete on its own: the chest fur and
body where the front legs and tail covered them, the neck fur rising 30 px above the collar
with a rounded top, and rounded fur where each front leg joined the body.
Keep EVERYTHING else identical: same canvas size, same position and size, same colours,
fur, line weight and shading. No new details.
Flat solid magenta #FF00FF background, no shadow, no text.
```
**Bhulu A2  ·  Attach `characters/bhulu-front.png`  ·  Save as `bhulu-layers/02-head.png`**
```
Draw pieces of the character's head from the attached LOCKED sheet, front view, same scale,
colours, outline and simple shading, no realistic detail.
Row 1: the head WITHOUT ears, eyes and mouth (smooth fur where they go, nose kept), neck
extending 30 px below as a rounded cap; left ear alone; right ear alone; the tail alone.
Row 2, MOUTHS (muzzle area only, nose kept): closed; slightly open; open bark; wide open;
happy open mouth with tongue out; smile.
Row 3, EYES (the pair, no brows): open (as in the sheet); half closed; closed happy arcs.
Row 4: the front left leg + paw; the front right leg + paw (sitting pose, rounded top caps).
Every piece a separate island with 60 px of space around it. Flat solid magenta #FF00FF
background, no shadow, no text, no labels.
```
**Bhulu A3  ·  Attach `characters/bhulu-left.png`  ·  Save as `bhulu-layers/03-side-body.png`**
```
Edit the attached image (my LOCKED character sheet, side view). Do not redraw the character.
Remove from the figure: the head with the ear, the tail, and all four legs.
Then paint what was hidden behind them so the body is complete on its own: the body fur where
the legs joined (rounded at each hip and shoulder), and the neck rising 30 px forward with a
rounded end. Keep the collar.
Keep EVERYTHING else identical: same canvas size, same position and size, same colours,
fur, line weight and shading. No new details.
Flat solid magenta #FF00FF background, no shadow, no text.
```
**Bhulu A4  ·  Attach `characters/bhulu-left.png`  ·  Save as `bhulu-layers/04-side-parts.png`**
```
Draw pieces of the character from the attached LOCKED side-view sheet, same scale, colours,
outline and shading, no realistic detail.
Row 1, LEGS, each split at the knee/hock into 2 pieces with rounded caps at both ends:
front near leg (upper, lower+paw); front far leg (upper, lower+paw, slightly darker);
back near leg (thigh, lower+paw); back far leg (thigh, lower+paw, slightly darker).
Row 2: the head side view with the ear, neck as a rounded cap; the ear alone; the tail in
3 segments (base, middle, tip), each with rounded overlapping ends.
Row 3, MOUTHS for the side head: closed; open bark; tongue out.
Every piece a separate island with 60 px of space around it. Flat solid magenta #FF00FF
background, no shadow, no text, no labels.
```

### MINI (white rabbit, long pink-lined ears, red eyes, cotton tail)
Same 4 messages as Bhulu, with these changes:
- **Files:** attach `characters/mini-front.png` (A1, A2) and `characters/mini-left.png`
  (A3, A4). Save as `mini-layers/01…04`.
- **A1:** remove "(KEEP the red collar and bell on the body)" and the word "collar"; use
  "cut at the neck".
- **A2:** "the head WITHOUT ears" stays. In MOUTHS, write "closed; small open; open; wide
  open; nibbling (front teeth showing); smile", without bark or tongue.
- **A4:** write "back legs: big hind foot" for the back legs and "the round cotton tail as
  one piece" for the tail. In MOUTHS, write "closed; open; nibbling".

### PUCHU (orange tabby cat, green eyes, white chest)
Same 4 messages as Bhulu, with these changes:
- **Files:** attach `characters/puchu-front.png` (A1, A2) and `characters/puchu-left.png`
  (A3, A4). Save as `puchu-layers/01…04`.
- **A1:** remove the collar sentence; use "cut at the neck".
- **A2:** "the head WITHOUT ears" stays. In MOUTHS, write "closed; small open; open meow;
  wide open; cat smile ':3'; tongue out (licking)". Eyes are "open; half closed (slow
  blink); closed".
- **A4:** the tail is long, so write "the tail in 4 segments". In MOUTHS, write "closed;
  meow; tongue out".

---

## Later
- After the front sets pass, the same L1–L4 go to the left, right and back sheets. For
  the side views, one arm and one leg are hidden; ask for them in L1 as separate pieces.
- Pivots, alignment and the rig are my side. You only send prompts, save the images and push.
