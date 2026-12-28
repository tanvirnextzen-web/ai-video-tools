# Gemini prompts: side and back views, walking and turning (copy-paste ready)

The front-view layers are done (`GEMINI-LAYER-PROMPTS.md`, folders `*-layers/`). This file asks for what
is still missing so every character can **turn, walk, run and sit** with the 2D rigs:

- the **people** have no side or back pieces yet: body, arms, legs and a profile face
- the **animals** already have a side body, legs, head, tail and three side mouths; they need side
  eyes and more side mouths for lip-sync

## How to use (Tanvir / Gemini agent)
- Work in the Gemini chat that made the character sheets: https://gemini.google.com/app/473a328b7a9d75b3
- Send **one message at a time**, attach the file named in **Attach**, copy only the text in the box.
- **One image = one character, one view, one group of pieces** (body, or arms + hands, or legs, or face).
  Do **not** ask for a whole character sheet in one image: the pieces come out small, blurred and at
  different scales, and Gemini starts redrawing the character.
- Save each image with the exact **Save as** name under `cartoon/assets-library/candidates/`.
- Push with `git add -f` (png is in .gitignore).
- **Send it again** if any of these happens:
  - a piece is missing
  - two pieces touch
  - text is written on the image
  - the character looks different from the locked sheet
  - the background is not one flat magenta
- Everything here is a **candidate**. Nothing goes into an episode until Tanvir locks it.

## Kickoff: the whole checklist in one run
Gemini makes about one image per reply, so it cannot finish all 32 in a single answer. With this
kickoff it works through the list on its own order, and each later turn is just the word `next`.

**Message 1.** Attach this file plus `arif-left.png`, `arif-back.png`, `puchu-left.png`,
`rasel-left.png`, `mitu-left.png`, `karim-chacha-left.png`, `karim-chacha-right.png`, `ma-left.png`,
`ma-right.png` (all from `characters/`). If Gemini refuses that many files, send this file with the
Arif and Puchu images first and the rest in message 2.
```
You are making cut-out animation pieces for my LOCKED characters. The attached markdown file is the
full job: follow its "Rules", its "Checklist (32 images)" in that order, and the exact prompt text
for each item (for Rasel, Mitu, Karim, Ma and Rahim use the S1-S4 prompts with that person's swap
words; for Bhulu and Mini use the A5 prompt with their swap words). The attached PNGs are the locked
sheets: never redesign a character, only edit or cut pieces exactly in that style.

How we work, for all 32 items without stopping:
1. Make ONE image per reply, the next item of the checklist.
2. Above the image write only one line: "<number>/32 · <item id> · save as <folder>/<file name>".
   Never put any text on the image itself.
3. Below the image write only: "NEXT: <next item id>". No questions, no summaries, no offers.
4. When I write "next", make the next item. When I write "again", redo the same item and fix what
   I say. When I write "again <id>", redo that item.
5. If the next item needs a sheet I have not attached, write "ATTACH: <file name>" instead of an
   image and wait for it.
6. Before each image check it yourself: every piece is there, no two pieces touch, 60 px of empty
   space around each piece, flat magenta #FF00FF background, same scale and colours as the sheet.
   If it fails, fix it before you send it.
Start now with item 1: Arif S1.
```

**Message 2** (when Gemini writes `ATTACH:` for Rahim): attach `rahim-dadu-left.png`,
`rahim-dadu-right.png`, `bhulu-left.png`, `mini-left.png` and write `here are the rest, continue`.

**Every other turn:** `next`. If an image fails the "Send it again" list above: `again` plus what is
wrong, e.g. `again: the far arm is missing, the hand touches the forearm`.

If the chat gets long and Gemini starts drifting from the locked look (other colours, new details),
open a new message with the kickoff again, attach the sheets, and write `Continue from item <n>`.

## Rules (already in every prompt)
- an **edit** of the locked sheet for the body (never a redraw), new pieces only for what the sheet hides
- same scale, colours, outline thickness and simple shading as the sheet; no new details
- each piece a separate island with **60 px** of empty space around it, on flat **magenta #FF00FF**
- **joints** drawn as rounded caps that run past the joint (they hide under the next piece when it turns)
- the **far** arm and leg a little darker than the near ones
- no shadow, no text, no labels, no frame

## Is the attached format right? (the Bhulu `02-head.png` example)
Yes: one character, separate pieces, flat magenta, the locked style. Keep doing it that way. For the
new pieces:
1. **Face parts must line up.** If the bare head already has a nose, the mouth patches must cover it
   exactly. Otherwise draw the bare head without the nose.
2. **No two mouths the same.** In that image the first and last mouths look the same. Every mouth
   in a set must be a different shape (the prompts list them).
3. **Long legs in two pieces.** Upper and lower, so the knee bends: the side-leg images already do this.

## Checklist (32 images)
| # | Character | Messages | Folder | Why |
|---|---|---|---|---|
| 1 | Arif | S1 S2 S3 S4 B1 B2 | `arif-layers/` | side + back |
| 2 | Puchu | A5 | `puchu-layers/` | side eyes and mouths |
| 3 | Rasel | S1 S2 S3 S4 | `rasel-layers/` | side |
| 4 | Mitu | S1 S2 S3 S4 | `mitu-layers/` | side |
| 5 | Karim | S1 S2 S3 S4 R1 | `karim-layers/` | side; right view separately (gamchha) |
| 6 | Ma | S1 S2 S3 S4 R1 | `ma-layers/` | side; right view separately (pallu) |
| 7 | Rahim Dadu | S1 S2 S3 S4 R1 | `rahim-dadu-layers/` | side; right view separately (cane) |
| 8 | Bhulu | A5 | `bhulu-layers/` | side eyes and mouths |
| 9 | Mini | A5 | `mini-layers/` | side eyes and mouths |

Start with **Arif and Puchu** (rows 1-2). Once those two are in, the rig and the walk get built and
checked first; send the rest after that check.

Right views: Arif, Rasel, Mitu and the animals are mirror images of their left views on the locked
sheets, so only the left is drawn and the code flips it. Karim, Ma and Rahim are not mirrors (the
gamchha, the saree's pallu and the cane change sides), so each gets an R1 for the right view.
Back views: Arif first (B1, B2); the others after his back view passes.

---

## The four people's messages (S1–S4)

Each **S** message below is written for Arif. For another person, attach their `-left.png` and swap the
**bracketed** words using that person's lines in the section after Arif.

### Arif S1 · Attach `characters/arif-left.png` · Save as `arif-layers/05-side-body.png`
```
Edit the attached image (my LOCKED character sheet, LEFT side view). Do not redraw the character.
Remove from the figure:
- the head, cut just above the collar
- BOTH arms including the [short sleeves] (the sleeves belong to the arms)
- BOTH legs below the [hem of the navy shorts]
Then paint what was hidden behind them, so the body is complete on its own:
- the [orange shirt with the yellow band] where the arms covered it; the shoulder ends in a smooth
  rounded line (no sleeve, no sleeve hole, no skin)
- the [shorts] hem closed and rounded at each leg opening
- the neck (skin) rising 40 px above the collar, ending in a rounded top
Keep EVERYTHING else identical: same canvas size, same position and size of the figure, same
colours, line weight and shading. No new details.
Flat solid magenta #FF00FF background, no shadow, no text.
```

### Arif S2 · Attach `characters/arif-left.png` · Save as `arif-layers/06-side-arms.png`
```
Draw the arms of the character in the attached LOCKED side-view sheet, same scale, colours, outline
and shading as the sheet. Each arm is 3 separate pieces with rounded caps at both joint ends:
upper arm with the [short orange sleeve]; forearm; hand.
Row 1: the NEAR arm (the one toward the viewer): upper arm, forearm, and hands: open relaxed,
fist, pointing finger, open palm raised (waving).
Row 2: the FAR arm, slightly darker: upper arm, forearm, open relaxed hand, fist.
Every piece is a separate island with 60 px of empty space around it.
Flat solid magenta #FF00FF background, no shadow, no text, no labels.
```

### Arif S3 · Attach `characters/arif-left.png` · Save as `arif-layers/07-side-legs.png`
```
Draw pieces for WALKING and RUNNING for the character in the attached LOCKED side-view sheet,
same scale, colours, outline and shading as the sheet. Rounded caps at both joint ends.
Row 1, the NEAR leg: thigh (from the [shorts] hem to the knee); shin; foot with the
[white sock and blue sneaker] flat on the ground; the same foot on its toes (heel lifted).
Row 2, the FAR leg, slightly darker: thigh; shin; foot flat; foot on its toes.
Row 3, SIT: sitting on a bench seen from the side, the [shorts] and both bent legs as one piece.
Every piece is a separate island with 60 px of empty space around it.
Flat solid magenta #FF00FF background, no shadow, no text, no labels.
```

### Arif S4 · Attach `characters/arif-left.png` · Save as `arif-layers/08-side-face.png`
```
Draw face pieces for the PROFILE (left side) head of the character in the attached LOCKED sheet,
same scale, colours, outline and shading as the sheet.
Row 1: the head in profile with the [curly dark hair] and the ear, the face blank (no eye, no brow,
no mouth), neck as a rounded cap.
Row 2, EYE patches (skin-coloured backing that covers the eye area exactly): open; half closed;
closed (a curved line); wide open in surprise.
Row 3, BROW pieces: neutral; raised; angry (down at the front); sad (up at the front).
Row 4, MOUTH patches in profile (skin backing covering the mouth area, all the same size):
closed; slightly open; open; wide open (shout); round "O"; big smile with teeth. Six different shapes.
Every piece is a separate island with 60 px of empty space around it.
Flat solid magenta #FF00FF background, no shadow, no text, no labels.
```

### Arif B1 · Attach `characters/arif-back.png` · Save as `arif-layers/09-back-body.png`
```
Edit the attached image (my LOCKED character sheet, BACK view). Do not redraw the character.
Remove the head (cut just above the collar), both arms including the short sleeves, and both legs
below the shorts hem. Paint what was hidden: the shirt's back and sides with rounded shoulders, the
shorts hem closed at each leg, the neck rising 40 px, rounded on top.
Keep EVERYTHING else identical: canvas, position, size, colours, line weight, shading.
Flat solid magenta #FF00FF background, no shadow, no text.
```

### Arif B2 · Attach `characters/arif-back.png` · Save as `arif-layers/10-back-parts.png`
```
Draw pieces of the character in the attached LOCKED back-view sheet, same scale, colours, outline
and shading as the sheet, rounded caps at the joints.
Row 1: the back of the head (curly dark hair, both ears), neck as a rounded cap.
Row 2: right arm (upper arm with sleeve, forearm, hand from behind); left arm, the same.
Row 3: right leg (thigh, shin, heel of the sneaker); left leg, the same.
Every piece is a separate island with 60 px of empty space around it.
Flat solid magenta #FF00FF background, no shadow, no text, no labels.
```

### The words to swap for the other people
Send S1–S4 with that person's `-left.png`, and replace the bracketed words:

- **Rasel** (`rasel-layers/`, files 05–08): sleeves = *short green sleeves*; legs below = *the hem of
  the navy shorts*; shirt = *green T-shirt*; foot = *white sock and blue sneaker*; hair = *navy cap
  worn backwards over brown curly hair (the cap is part of the head)*.
- **Mitu** (`mitu-layers/`, files 05–08): sleeves = *yellow puff sleeves*; legs below = *the hem of
  the yellow dress*, and in S1 keep the dress whole; shirt = *yellow dress*; foot = *red sandal*;
  hair = *black hair with two braids and pink bows*. In S4 also draw **each braid as its own piece**
  (they swing when she walks).
- **Karim** (`karim-layers/`, files 06–09, his 05 is taken): sleeves = *short check sleeves*; S1:
  remove the head, both arms, and the **red check gamchha** (paint the shirt under it), **keep the
  lungi**; S3 changes, see below; hair = *short black hair and moustache*. In S2 also draw the
  **gamchha** as 2 pieces: the part over the shoulder and the hanging end.
- **Ma** (`ma-layers/`, files 05–08): sleeves = *short blouse sleeves*; S1: remove the head and both
  arms, keep the saree, and **draw the pallu (the end over the shoulder) as a separate piece** in S2;
  S3 changes, see below; hair = *black hair in a bun*.
- **Rahim Dadu** (`rahim-dadu-layers/`, files 05–08): sleeves = *long white panjabi sleeves*; S1:
  remove the head, both arms and the **cane**, keep the lungi; S2: the near hand also **holding the
  cane** (cane as its own piece too); S3 changes, see below; hair = *white hair, white beard,
  round glasses*.

**S3 for the lungi and the saree** (Karim, Rahim, Ma): their legs are inside the cloth, so swap Row 1
and Row 2 of S3 for:
```
Row 1, WALK, the lower body as 3 separate poses of the [lungi / saree] seen from the side, each with
the feet showing below the hem: near foot forward; feet together; far foot forward. The cloth swings
with the step.
Row 2: each foot alone with its [sandal], flat, and on its toes.
```

### Karim R1, Ma R1, Rahim R1 · Attach their `-right.png` · Save as `<folder>/11-right-body.png`
```
Edit the attached image (my LOCKED character sheet, RIGHT side view). Do not redraw the character.
[the same removals and painting as that character's S1].
Keep EVERYTHING else identical: same canvas size, position and size, colours, line weight, shading.
Flat solid magenta #FF00FF background, no shadow, no text.
```
(Their right-view arms, legs and face come next, after R1 is checked.)

---

## The animals (A5)

### Puchu A5 · Attach `characters/puchu-left.png` · Save as `puchu-layers/05-side-face.png`
```
Draw face pieces for the side-view head of the character in the attached LOCKED sheet (the same
head as my earlier side-parts image), same scale, colours, outline and shading.
Row 1, EYE patches with fur-coloured backing that covers the eye area exactly: open (green eye);
half closed; closed (a curved line); wide open in surprise.
Row 2, MOUTH patches in side view (white muzzle backing, all the same size, the pink nose kept in
the same place): closed; slightly open; open (meow); wide open; round "O"; happy smile. Six
different shapes.
Row 3: the near ear twitched back; the near ear pricked forward.
Every piece is a separate island with 60 px of empty space around it.
Flat solid magenta #FF00FF background, no shadow, no text, no labels.
```

- **Bhulu A5** (`bhulu-layers/05-side-face.png`): attach `bhulu-left.png`, *brown eye*; mouths with a
  *tan muzzle and black nose*, *open (bark)*; in Row 3 the *floppy ear swung back; swung forward*.
- **Mini A5** (`mini-layers/05-side-face.png`): attach `mini-left.png`, *red eye*; mouths with *white
  fur and a pink nose, buck teeth showing when open*; in Row 3 the *long ear upright; folded back*.

---

## After they are pushed (coding agent)
1. Key out the magenta; check that each image has every piece, at the locked sheet's scale.
2. Line the S1/B1 body up on the locked side or back sheet.
3. Build the side rig (and the back rig) with pivots; the right view is the left mirrored, except for
   Karim, Ma and Rahim.
4. Make a test of each character: turn, walk across, walk away, run, sit, talk in profile.
5. Frame-check it, write a README of the gaps, and wait for Tanvir's lock.
