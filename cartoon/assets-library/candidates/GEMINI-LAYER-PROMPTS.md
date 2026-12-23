# Gemini prompts: cut-out layers for every character (copy-paste ready)

## How to use (Tanvir / Gemini agent)
- Use the Gemini chat that made the character sheets.
- Send **one message at a time**. Attach the file named in **Attach** with each one.
- Copy only the text inside the box.
- Save each image with the exact **Save as** name under `cartoon/assets-library/candidates/`.
- Push with `git add -f` (png is in .gitignore). You can push after each character or all
  at the end.
- If an image comes out bad (a piece missing, pieces touching, text written on the image,
  character redrawn), send the same message again.
- All outputs are candidates, not locked.

**Why it is done this way** (after the Karim review, `karim-layers/REVIEW.md`): Gemini
redraws heads and arms in its own style, so everything visible in a locked sheet is cut from
the sheet itself. L1 is an **edit** of the locked sheet (head and arms removed, the hidden
areas painted). L2–L4 are new pieces only: hands, face parts, legs.

## Checklist (37 images)
| # | Character | Messages | Folder |
|---|---|---|---|
| 0 | Karim (redo) | L1 | `karim-layers/` |
| 1 | Rahim Dadu | L1 L2 L3 L4 | `rahim-dadu-layers/` |
| 2 | Rasel | L1 L2 L3 L4 | `rasel-layers/` |
| 3 | Arif | L1 L2 L3 L4 | `arif-layers/` |
| 4 | Mitu | L1 L2 L3 L4 | `mitu-layers/` |
| 5 | Ma | L1 L2 L3 L4 | `ma-layers/` |
| 6 | Bhulu | A1 A2 A3 A4 | `bhulu-layers/` |
| 7 | Mini | A1 A2 A3 A4 | `mini-layers/` |
| 8 | Puchu | A1 A2 A3 A4 | `puchu-layers/` |

---

## 0. KARIM CHACHA (redo L1 only)

### Karim L1 · Attach `characters/karim-chacha-front.png` · Save as `karim-layers/01-body-v2.png`
```
Edit the attached image (my LOCKED character sheet). Do not redraw the character.
Remove from the figure:
- the head, cut just above the collar
- BOTH arms INCLUDING the short sleeves (the sleeves belong to the arms)
- the red check gamchha on his shoulder
Then paint what was hidden behind them, so the body is complete on its own:
- each shoulder ends in a smooth rounded shoulder line, like a sleeveless vest, in the same
  green-and-cream check shirt (no sleeve, no sleeve hole, no skin)
- the shirt sides where the arms covered them, and the shirt under the gamchha
- the neck (skin) rising 40 px above the collar, ending in a rounded top
Keep EVERYTHING else identical: same canvas size, same position and size of the figure,
same lungi, sandals, check pattern, colours, line weight and shading. No new details.
Flat solid magenta #FF00FF background, no shadow, no text.
```

---

## 1. RAHIM DADU

### Rahim L1 · Attach `characters/rahim-dadu-front.png` · Save as `rahim-dadu-layers/01-body.png`
```
Edit the attached image (my LOCKED character sheet). Do not redraw the character.
Remove from the figure:
- the head, cut just above the collar
- BOTH arms INCLUDING the sleeves (the sleeves belong to the arms)
- the walking cane
Then paint what was hidden behind them, so the body is complete on its own:
- each shoulder ends in a smooth rounded shoulder line of the white panjabi
  (no sleeve, no sleeve hole, no skin)
- the panjabi and the lungi where the arms and the cane covered them
- the neck (skin) rising 40 px above the collar, ending in a rounded top
Keep EVERYTHING else identical: same canvas size, same position and size of the figure,
same colours, check pattern, line weight and shading. No new details.
Flat solid magenta #FF00FF background, no shadow, no text.
```

### Rahim L2 · Attach `characters/rahim-dadu-front.png` · Save as `rahim-dadu-layers/02-hands.png`
```
Draw only the hands of the character in the attached LOCKED sheet: an old man's hands, thin
and bony, same skin tone, outline thickness and simple shading as the sheet. Do NOT add extra
wrinkles or realistic detail beyond the sheet's level. Each hand is cut at the wrist with a
rounded wrist cap that has a short piece of the white sleeve cuff on it.
Row 1 his RIGHT hand, row 2 his LEFT hand, left to right:
1. relaxed (as in the sheet)
2. open palm facing the viewer, fingers spread (waving)
3. pointing with the index finger
4. closed fist
5. gripping a handle (curled fingers with an empty gap where the handle goes)
6. holding a small tea glass (curled around an empty space, no glass drawn)
Row 3: his wooden walking cane alone, straight, full length, same as in the sheet.
Every piece is a separate island with 60 px of empty space around it.
Flat solid magenta #FF00FF background, no shadow, no text, no labels.
```

### Rahim L3 · Attach `characters/rahim-dadu-front.png` · Save as `rahim-dadu-layers/03-face.png`
```
Draw face parts for lip-sync and acting for the character in the attached LOCKED sheet.
Match the sheet's level of detail exactly: same simple cartoon shading and outline
thickness, NO extra wrinkles, pores or realistic detail. Sizes match his face in the sheet.
Row 1, MOUTHS (only the mouth inside his white beard, with the beard around it, no nose):
1. closed, neutral (as in the sheet)  2. slightly open  3. open, teeth and tongue showing
4. wide open (shout / big laugh)  5. round "o"  6. smile
Row 2, EYES (only the two eyes with eyelids, NO eyebrows, NO glasses, NO forehead):
1. open (as in the sheet)  2. half closed  3. closed
Row 3: his round glasses alone (frame only, lenses empty); then eyebrow pairs:
neutral, raised (surprised), frowning (angry), sad.
Every piece is a separate island with 60 px of empty space around it.
Flat solid magenta #FF00FF background, no shadow, no text, no labels.
```

### Rahim L4 · Attach `characters/rahim-dadu-front.png` · Save as `rahim-dadu-layers/04-legs.png`
```
Draw pieces for walking and sitting for the character in the attached LOCKED sheet, front
view, same scale, colours, check pattern, outline and shading as the sheet.
Row 1, WALK:
1. lungi upper part, waist to just above the knees
2. right shin + foot with his footwear, rounded knee cap at the top
3. left shin + foot, the same
4. lungi lower part, knees to hem, as a separate cloth piece that can swing
Row 2, SIT (on a low bench, seen from the front, no bench drawn):
1. lungi draped over his bent knees
2. right shin + foot seated (shin straight down, foot flat)
3. left shin + foot seated
Joint ends are drawn as rounded caps that extend past the joint.
Every piece is a separate island with 60 px of empty space around it.
Flat solid magenta #FF00FF background, no shadow, no text, no labels.
```

---

## 2. RASEL

### Rasel L1 · Attach `characters/rasel-front.png` · Save as `rasel-layers/01-body.png`
```
Edit the attached image (my LOCKED character sheet). Do not redraw the character.
Remove from the figure:
- the head with the cap, cut just above the collar
- BOTH arms INCLUDING the short sleeves (the sleeves belong to the arms)
Then paint what was hidden behind them, so the body is complete on its own:
- each shoulder ends in a smooth rounded shoulder line of the green tee
  (no sleeve, no sleeve hole, no skin)
- the tee sides where the arms covered them
- the neck (skin) rising 30 px above the collar, ending in a rounded top
Keep EVERYTHING else identical: same canvas size, same position and size of the figure,
same shorts, socks, sneakers, colours, line weight and shading. No new details.
Flat solid magenta #FF00FF background, no shadow, no text.
```

### Rasel L2 · Attach `characters/rasel-front.png` · Save as `rasel-layers/02-hands.png`
```
Draw only the hands of the character in the attached LOCKED sheet: a boy's small hands, same
skin tone, outline thickness and simple shading as the sheet, no realistic detail. Each hand
is cut at the wrist with a rounded wrist cap.
Row 1 his RIGHT hand, row 2 his LEFT hand, left to right:
1. relaxed (as in the sheet)
2. open palm facing the viewer, fingers spread (waving)
3. pointing with the index finger
4. closed fist
5. gripping a handle (curled fingers with an empty gap where the handle goes)
6. thumbs up
Every piece is a separate island with 60 px of empty space around it.
Flat solid magenta #FF00FF background, no shadow, no text, no labels.
```

### Rasel L3 · Attach `characters/rasel-front.png` · Save as `rasel-layers/03-face.png`
```
Draw face parts for lip-sync and acting for the character in the attached LOCKED sheet.
Match the sheet's level of detail exactly: same simple cartoon style and outline thickness,
no realistic detail. Sizes match his face in the sheet.
Row 1, MOUTHS (the mouth with the skin right around it, no nose):
1. closed, neutral (as in the sheet)  2. slightly open  3. open, teeth and tongue showing
4. wide open (shout / big laugh)  5. round "o"  6. cheeky grin
Row 2, EYES (only the two eyes with eyelids, NO eyebrows, NO forehead):
1. open (as in the sheet)  2. half closed  3. closed
Row 3, EYEBROW pairs: neutral, raised (surprised), frowning (angry), sad.
Every piece is a separate island with 60 px of empty space around it.
Flat solid magenta #FF00FF background, no shadow, no text, no labels.
```

### Rasel L4 · Attach `characters/rasel-front.png` · Save as `rasel-layers/04-legs.png`
```
Draw pieces for walking and sitting for the character in the attached LOCKED sheet, front
view, same scale, colours, outline and shading as the sheet.
Row 1, WALK:
1. the navy shorts alone (hips)
2. right thigh + knee (skin, from the shorts hem to the knee)
3. left thigh + knee
4. right shin + sock + sneaker
5. left shin + sock + sneaker
Row 2, SIT: sitting cross-legged on the floor, seen from the front: the shorts with both legs
crossed in front, as one piece.
Joint ends are drawn as rounded caps that extend past the joint.
Every piece is a separate island with 60 px of empty space around it.
Flat solid magenta #FF00FF background, no shadow, no text, no labels.
```

---

## 3. ARIF

### Arif L1 · Attach `characters/arif-front.png` · Save as `arif-layers/01-body.png`
```
Edit the attached image (my LOCKED character sheet). Do not redraw the character.
Remove from the figure:
- the head with the curly hair, cut just above the collar
- BOTH arms INCLUDING the short sleeves (the sleeves belong to the arms)
Then paint what was hidden behind them, so the body is complete on its own:
- each shoulder ends in a smooth rounded shoulder line of the coral tee with the yellow
  stripe (no sleeve, no sleeve hole, no skin)
- the tee sides and the stripe where the arms covered them
- the neck (skin) rising 30 px above the collar, ending in a rounded top
Keep EVERYTHING else identical: same canvas size, same position and size of the figure,
same shorts, socks, sneakers, colours, line weight and shading. No new details.
Flat solid magenta #FF00FF background, no shadow, no text.
```

### Arif L2 · Attach `characters/arif-front.png` · Save as `arif-layers/02-hands.png`
```
Draw only the hands of the character in the attached LOCKED sheet: a 9-year-old boy's small
hands, same skin tone, outline thickness and simple shading as the sheet, no realistic
detail. Each hand is cut at the wrist with a rounded wrist cap.
Row 1 his RIGHT hand, row 2 his LEFT hand, left to right:
1. relaxed (as in the sheet)
2. open palm facing the viewer, fingers spread (waving)
3. pointing with the index finger
4. closed fist
5. gripping a handle (curled fingers with an empty gap where the handle goes)
6. thumbs up
Every piece is a separate island with 60 px of empty space around it.
Flat solid magenta #FF00FF background, no shadow, no text, no labels.
```

### Arif L3 · Attach `characters/arif-front.png` · Save as `arif-layers/03-face.png`
```
Draw face parts for lip-sync and acting for the character in the attached LOCKED sheet.
Match the sheet's level of detail exactly: same simple cartoon style and outline thickness,
no realistic detail. Sizes match his face in the sheet.
Row 1, MOUTHS (the mouth with the skin right around it, no nose):
1. closed, neutral (as in the sheet)  2. slightly open  3. open, teeth and tongue showing
4. wide open (shout / big laugh)  5. round "o"  6. big happy smile
Row 2, EYES (only the two eyes with eyelids, NO eyebrows, NO forehead):
1. open (as in the sheet)  2. half closed  3. closed
Row 3, EYEBROW pairs: neutral, raised (surprised), frowning (angry), sad.
Every piece is a separate island with 60 px of empty space around it.
Flat solid magenta #FF00FF background, no shadow, no text, no labels.
```

### Arif L4 · Attach `characters/arif-front.png` · Save as `arif-layers/04-legs.png`
```
Draw pieces for walking and sitting for the character in the attached LOCKED sheet, front
view, same scale, colours, outline and shading as the sheet.
Row 1, WALK:
1. the navy shorts alone (hips)
2. right thigh + knee (skin, from the shorts hem to the knee)
3. left thigh + knee
4. right shin + white sock + blue sneaker
5. left shin + white sock + blue sneaker
Row 2, SIT: sitting cross-legged on the floor, seen from the front: the shorts with both legs
crossed in front, as one piece.
Joint ends are drawn as rounded caps that extend past the joint.
Every piece is a separate island with 60 px of empty space around it.
Flat solid magenta #FF00FF background, no shadow, no text, no labels.
```

---

## 4. MITU

### Mitu L1 · Attach `characters/mitu-front.png` · Save as `mitu-layers/01-body.png`
```
Edit the attached image (my LOCKED character sheet). Do not redraw the character.
Remove from the figure:
- the head with the hair AND both braids with their bows, cut just above the collar
- BOTH arms INCLUDING the puff sleeves (the sleeves belong to the arms)
Then paint what was hidden behind them, so the body is complete on its own:
- each shoulder ends in a smooth rounded shoulder line of the yellow dress
  (no sleeve, no sleeve hole, no skin)
- the dress where the arms and the braids covered it
- the neck (skin) rising 30 px above the collar, ending in a rounded top
Keep EVERYTHING else identical: same canvas size, same position and size of the figure,
same colours, lace hem, sandals, line weight and shading. No new details.
Flat solid magenta #FF00FF background, no shadow, no text.
```

### Mitu L2 · Attach `characters/mitu-front.png` · Save as `mitu-layers/02-hands.png`
```
Draw pieces of the character in the attached LOCKED sheet, same skin tone, colours, outline
thickness and simple shading as the sheet, no realistic detail.
Row 1 her RIGHT hand, row 2 her LEFT hand (a little girl's small hands, each cut at the wrist
with a rounded wrist cap), left to right:
1. relaxed (as in the sheet)
2. open palm facing the viewer, fingers spread (waving)
3. pointing with the index finger
4. closed fist
5. holding a handle (curled fingers with an empty gap where the handle goes)
6. waving with the fingers together
Row 3: her left braid with its pink bow, and her right braid with its pink bow, each as a
separate piece with a rounded top end.
Every piece is a separate island with 60 px of empty space around it.
Flat solid magenta #FF00FF background, no shadow, no text, no labels.
```

### Mitu L3 · Attach `characters/mitu-front.png` · Save as `mitu-layers/03-face.png`
```
Draw face parts for lip-sync and acting for the character in the attached LOCKED sheet.
Match the sheet's level of detail exactly: same simple cartoon style and outline thickness,
no realistic detail. Sizes match her face in the sheet.
Row 1, MOUTHS (the mouth with the skin right around it, no nose):
1. closed, neutral (as in the sheet)  2. slightly open  3. open, teeth and tongue showing
4. wide open (shout / big laugh)  5. round "o"  6. sweet smile
Row 2, EYES (only the two eyes with eyelids, NO eyebrows, NO forehead):
1. open (as in the sheet)  2. half closed  3. closed
Row 3, EYEBROW pairs: neutral, raised (surprised), frowning (angry), sad.
Every piece is a separate island with 60 px of empty space around it.
Flat solid magenta #FF00FF background, no shadow, no text, no labels.
```

### Mitu L4 · Attach `characters/mitu-front.png` · Save as `mitu-layers/04-legs.png`
```
Draw pieces for walking and sitting for the character in the attached LOCKED sheet, front
view, same scale, colours, outline and shading as the sheet.
Row 1, WALK:
1. the lower part of the yellow dress with the lace hem, as a separate piece that can swing
2. right leg from the knee down with her sandal, rounded knee cap at the top
3. left leg from the knee down with her sandal
Row 2, SIT (on a low stool, seen from the front, no stool drawn):
1. the dress draped over her knees
2. right shin + sandal seated
3. left shin + sandal seated
Joint ends are drawn as rounded caps that extend past the joint.
Every piece is a separate island with 60 px of empty space around it.
Flat solid magenta #FF00FF background, no shadow, no text, no labels.
```

---

## 5. MA

### Ma L1 · Attach `characters/ma-front.png` · Save as `ma-layers/01-body.png`
```
Edit the attached image (my LOCKED character sheet). Do not redraw the character.
Remove from the figure:
- the head with the hair bun, cut just above the blouse neckline
- BOTH arms INCLUDING the blouse sleeves (the sleeves belong to the arms)
KEEP the saree pallu on her shoulder.
Then paint what was hidden behind them, so the body is complete on its own:
- each shoulder ends in a smooth rounded shoulder line of the blouse
  (no sleeve, no sleeve hole, no skin)
- the saree where the arms covered it
- the neck (skin) rising 30 px above the neckline, ending in a rounded top
Keep EVERYTHING else identical: same canvas size, same position and size of the figure,
same colours, gold border, folds, line weight and shading. No new details.
Flat solid magenta #FF00FF background, no shadow, no text.
```

### Ma L2 · Attach `characters/ma-front.png` · Save as `ma-layers/02-hands.png`
```
Draw only the hands of the character in the attached LOCKED sheet: a woman's hands with her
bangles on the wrist, same skin tone, colours, outline thickness and simple shading as the
sheet, no realistic detail. Each hand is cut at the wrist with a rounded wrist cap.
Row 1 her RIGHT hand, row 2 her LEFT hand, left to right:
1. relaxed (as in the sheet)
2. open palm facing the viewer, fingers spread (waving)
3. pointing with the index finger
4. closed fist
5. holding a plate edge (thumb on top, fingers under, no plate drawn)
6. holding a small glass (curled around an empty space, no glass drawn)
Every piece is a separate island with 60 px of empty space around it.
Flat solid magenta #FF00FF background, no shadow, no text, no labels.
```

### Ma L3 · Attach `characters/ma-front.png` · Save as `ma-layers/03-face.png`
```
Draw face parts for lip-sync and acting for the character in the attached LOCKED sheet.
Match the sheet's level of detail exactly: same simple cartoon style and outline thickness,
no realistic detail. Sizes match her face in the sheet.
Row 1, MOUTHS (the mouth with the skin right around it, no nose):
1. closed, neutral (as in the sheet)  2. slightly open  3. open, teeth and tongue showing
4. wide open (shout / big laugh)  5. round "o"  6. warm smile
Row 2, EYES (only the two eyes with eyelids, NO eyebrows, NO forehead):
1. open (as in the sheet)  2. half closed  3. closed
Row 3, EYEBROW pairs: neutral, raised (surprised), frowning (angry), sad.
Every piece is a separate island with 60 px of empty space around it.
Flat solid magenta #FF00FF background, no shadow, no text, no labels.
```

### Ma L4 · Attach `characters/ma-front.png` · Save as `ma-layers/04-legs.png`
```
Draw pieces for walking and sitting for the character in the attached LOCKED sheet, front
view, same scale, colours, gold border, outline and shading as the sheet.
Row 1, WALK:
1. the saree from the knees down to the hem, still
2. the same, swaying to her right, her left foot stepping forward with its toes peeking
   under the hem
3. the same, swaying to her left, her right foot peeking
4. her right foot with its sandal, alone
5. her left foot with its sandal, alone
Row 2, SIT (on a low stool, seen from the front, no stool drawn): the saree draped over her
knees down to the feet, both feet peeking at the hem, as one piece.
Every piece is a separate island with 60 px of empty space around it.
Flat solid magenta #FF00FF background, no shadow, no text, no labels.
```

---

## 6. BHULU

### Bhulu A1 · Attach `characters/bhulu-front.png` · Save as `bhulu-layers/01-front-body.png`
```
Edit the attached image (my LOCKED character sheet). Do not redraw the character.
Remove from the figure:
- the head with the ears, cut just above the red collar (KEEP the collar and the bell on
  the body)
- the tail
- both front legs
Then paint what was hidden behind them, so the body is complete on its own:
- the chest fur and the body where the front legs and the tail covered them
- rounded fur where each front leg joined the body
- the neck fur rising 30 px above the collar, ending in a rounded top
Keep EVERYTHING else identical: same canvas size, same position and size, same colours,
fur, line weight and shading. No new details.
Flat solid magenta #FF00FF background, no shadow, no text.
```

### Bhulu A2 · Attach `characters/bhulu-front.png` · Save as `bhulu-layers/02-head.png`
```
Draw pieces of the character from the attached LOCKED sheet, front view, same scale, colours,
outline and simple shading as the sheet, no realistic detail.
Row 1:
1. the head WITHOUT ears, eyes and mouth (smooth fur where they go, nose kept), the neck
   extending 30 px below as a rounded cap
2. left ear alone  3. right ear alone  4. the tail alone
Row 2, MOUTHS (the muzzle area only, nose kept):
1. closed  2. slightly open  3. open bark  4. wide open  5. happy open mouth with tongue out
6. smile
Row 3, EYES (the pair, no brows): 1. open (as in the sheet)  2. half closed
3. closed happy arcs
Row 4: front left leg + paw, and front right leg + paw (sitting pose, rounded top caps).
Every piece is a separate island with 60 px of empty space around it.
Flat solid magenta #FF00FF background, no shadow, no text, no labels.
```

### Bhulu A3 · Attach `characters/bhulu-left.png` · Save as `bhulu-layers/03-side-body.png`
```
Edit the attached image (my LOCKED character sheet, side view). Do not redraw the character.
Remove from the figure: the head with the ear, the tail, and all four legs. KEEP the collar.
Then paint what was hidden behind them, so the body is complete on its own:
- the body fur where the legs joined, rounded at each hip and shoulder
- the neck rising 30 px forward, ending in a rounded end
Keep EVERYTHING else identical: same canvas size, same position and size, same colours,
fur, line weight and shading. No new details.
Flat solid magenta #FF00FF background, no shadow, no text.
```

### Bhulu A4 · Attach `characters/bhulu-left.png` · Save as `bhulu-layers/04-side-parts.png`
```
Draw pieces of the character from the attached LOCKED side-view sheet, same scale, colours,
outline and shading as the sheet, no realistic detail.
Row 1, LEGS, each split at the knee/hock into 2 pieces with rounded caps at both ends:
front near leg (upper; lower + paw), front far leg (upper; lower + paw, slightly darker),
back near leg (thigh; lower + paw), back far leg (thigh; lower + paw, slightly darker).
Row 2: the head in side view with the ear, the neck as a rounded cap; the ear alone;
the tail in 3 segments (base, middle, tip), each with rounded overlapping ends.
Row 3, MOUTHS for the side head: closed; open bark; tongue out.
Every piece is a separate island with 60 px of empty space around it.
Flat solid magenta #FF00FF background, no shadow, no text, no labels.
```

---

## 7. MINI

### Mini A1 · Attach `characters/mini-front.png` · Save as `mini-layers/01-front-body.png`
```
Edit the attached image (my LOCKED character sheet). Do not redraw the character.
Remove from the figure:
- the head with the long ears, cut at the neck
- the cotton tail
- both front paws/legs
Then paint what was hidden behind them, so the body is complete on its own:
- the white chest fur and the body where the front legs and the tail covered them
- rounded fur where each front leg joined the body
- the neck fur rising 30 px up, ending in a rounded top
Keep EVERYTHING else identical: same canvas size, same position and size, same colours,
fur, line weight and shading. No new details.
Flat solid magenta #FF00FF background, no shadow, no text.
```

### Mini A2 · Attach `characters/mini-front.png` · Save as `mini-layers/02-head.png`
```
Draw pieces of the character from the attached LOCKED sheet, front view, same scale, colours,
outline and simple shading as the sheet, no realistic detail.
Row 1:
1. the head WITHOUT ears, eyes and mouth (smooth fur where they go, nose and whiskers kept),
   the neck extending 30 px below as a rounded cap
2. left ear alone (with its pink inside)  3. right ear alone  4. the cotton tail alone
Row 2, MOUTHS (the muzzle area only, nose kept):
1. closed  2. small open  3. open  4. wide open  5. nibbling (front teeth showing)  6. smile
Row 3, EYES (the pair, no brows): 1. open (as in the sheet)  2. half closed
3. closed happy arcs
Row 4: front left paw/leg, and front right paw/leg (sitting pose, rounded top caps).
Every piece is a separate island with 60 px of empty space around it.
Flat solid magenta #FF00FF background, no shadow, no text, no labels.
```

### Mini A3 · Attach `characters/mini-left.png` · Save as `mini-layers/03-side-body.png`
```
Edit the attached image (my LOCKED character sheet, side view). Do not redraw the character.
Remove from the figure: the head with the ears, the cotton tail, and all four legs.
Then paint what was hidden behind them, so the body is complete on its own:
- the body fur where the legs joined, rounded at each hip and shoulder
- the neck rising 30 px forward, ending in a rounded end
Keep EVERYTHING else identical: same canvas size, same position and size, same colours,
fur, line weight and shading. No new details.
Flat solid magenta #FF00FF background, no shadow, no text.
```

### Mini A4 · Attach `characters/mini-left.png` · Save as `mini-layers/04-side-parts.png`
```
Draw pieces of the character from the attached LOCKED side-view sheet, same scale, colours,
outline and shading as the sheet, no realistic detail.
Row 1, LEGS, each in 2 pieces with rounded caps at both ends:
front near leg (upper; lower + paw), front far leg (upper; lower + paw, slightly darker),
back near leg (big thigh; big hind foot), back far leg (big thigh; big hind foot, slightly
darker).
Row 2: the head in side view with both ears, the neck as a rounded cap; the near ear alone;
the round cotton tail as one piece.
Row 3, MOUTHS for the side head: closed; open; nibbling.
Every piece is a separate island with 60 px of empty space around it.
Flat solid magenta #FF00FF background, no shadow, no text, no labels.
```

---

## 8. PUCHU

### Puchu A1 · Attach `characters/puchu-front.png` · Save as `puchu-layers/01-front-body.png`
```
Edit the attached image (my LOCKED character sheet). Do not redraw the character.
Remove from the figure:
- the head with the ears, cut at the neck
- the tail
- both front legs
Then paint what was hidden behind them, so the body is complete on its own:
- the white chest fur and the orange striped body where the front legs and the tail
  covered them
- rounded fur where each front leg joined the body
- the neck fur rising 30 px up, ending in a rounded top
Keep EVERYTHING else identical: same canvas size, same position and size, same colours,
stripes, line weight and shading. No new details.
Flat solid magenta #FF00FF background, no shadow, no text.
```

### Puchu A2 · Attach `characters/puchu-front.png` · Save as `puchu-layers/02-head.png`
```
Draw pieces of the character from the attached LOCKED sheet, front view, same scale, colours,
stripes, outline and simple shading as the sheet, no realistic detail.
Row 1:
1. the head WITHOUT ears, eyes and mouth (smooth fur where they go, pink nose and whiskers
   kept), the neck extending 30 px below as a rounded cap
2. left ear alone (with its pink inside)  3. right ear alone  4. the tail alone
Row 2, MOUTHS (the muzzle area only, nose kept):
1. closed  2. small open  3. open meow  4. wide open  5. cat smile ":3"
6. tongue out (licking)
Row 3, EYES (the pair of green eyes, no brows): 1. open (as in the sheet)
2. half closed (slow blink)  3. closed
Row 4: front left leg + paw, and front right leg + paw (sitting pose, rounded top caps).
Every piece is a separate island with 60 px of empty space around it.
Flat solid magenta #FF00FF background, no shadow, no text, no labels.
```

### Puchu A3 · Attach `characters/puchu-left.png` · Save as `puchu-layers/03-side-body.png`
```
Edit the attached image (my LOCKED character sheet, side view). Do not redraw the character.
Remove from the figure: the head with the ears, the tail, and all four legs.
Then paint what was hidden behind them, so the body is complete on its own:
- the body fur and stripes where the legs joined, rounded at each hip and shoulder
- the neck rising 30 px forward, ending in a rounded end
Keep EVERYTHING else identical: same canvas size, same position and size, same colours,
stripes, line weight and shading. No new details.
Flat solid magenta #FF00FF background, no shadow, no text.
```

### Puchu A4 · Attach `characters/puchu-left.png` · Save as `puchu-layers/04-side-parts.png`
```
Draw pieces of the character from the attached LOCKED side-view sheet, same scale, colours,
stripes, outline and shading as the sheet, no realistic detail.
Row 1, LEGS, each split at the knee/hock into 2 pieces with rounded caps at both ends:
front near leg (upper; lower + white paw), front far leg (upper; lower + paw, slightly
darker), back near leg (thigh; lower + paw), back far leg (thigh; lower + paw, slightly
darker).
Row 2: the head in side view with the ears, the neck as a rounded cap; the near ear alone;
the long tail in 4 segments (base, two middle, white tip), each with rounded overlapping
ends.
Row 3, MOUTHS for the side head: closed; meow; tongue out.
Every piece is a separate island with 60 px of empty space around it.
Flat solid magenta #FF00FF background, no shadow, no text, no labels.
```

---

## After all 37 are pushed (coding agent)
Per character:
1. Key out the magenta.
2. Align L1 to the locked sheet. Its painted hidden areas go behind the sheet's own pieces.
3. Cut the head and arms from the locked sheet, set the pivots and build the rig.
4. Make a test video: blink, talk, arm wave, walk, sit.
5. Frame-check it.
6. Write a README with the gaps, then wait for Tanvir's pass.

Side and back views come later.
