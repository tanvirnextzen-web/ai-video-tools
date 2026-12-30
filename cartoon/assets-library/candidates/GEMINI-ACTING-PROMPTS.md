# Gemini prompts: three-quarter views, talking hands and side-glance eyes (copy-paste ready)

The front, side and back pieces are done (`GEMINI-LAYER-PROMPTS.md`, `GEMINI-SIDE-BACK-PROMPTS.md`).
The engine now acts with what those pieces allow: gestures (explain, think, chest, shrug, fist, no),
listener reactions and waist-up close-ups. Measured against the TV reference (Ssoftoons, 10 min, see
`.scratch/ref/`), the rest of the gap is **drawings**, not code:

- **Three-quarter (3/4) views.** In the reference almost every dialogue single is a 3/4 body turned
  towards the listener (shot / reverse shot). Ours are all front views, so two people talking look at
  the camera. This is the biggest difference.
- **Talking hands.** The reference's most common gesture is a flat open palm turned up, offered to the
  listener; then a hand on the chin, a hand on the chest, folded hands (নমস্কার), a raised finger.
  Our hand set (relaxed, open, point, fist, grip, thumbsup) has no palm-up and no two-hand poses.
- **Eyes that look sideways.** Listeners in the reference glance at the speaker with their eyes, not
  only their head. Our eyes are open / half / closed, always looking straight out.

## How to use (Tanvir / Gemini agent)
Same as the side-back file:
- Work in the Gemini chat that made the character sheets: https://gemini.google.com/app/473a328b7a9d75b3
- One image per reply, one character, one group of pieces. Never a whole sheet in one image.
- Save each image with the exact **Save as** name under `cartoon/assets-library/candidates/`, and
  push with `git add -f` (png is in .gitignore).
- Send it again when a piece is missing, two pieces touch, there is text, the background is not one
  flat magenta, or the character looks different from the locked sheet.
- Everything is a **candidate**. Nothing goes into an episode until Tanvir locks it. After the lock the
  3/4 rigs are built the way the side rigs were (`tools/layers/side_rig.py` style): that code is
  not written yet.

## Rules (in every prompt)
- an **edit** of the locked sheet, never a redesign: same face, hair, clothes, colours, outline
  thickness and simple shading; no new details
- each piece a separate island with **60 px** of empty space around it, on flat **magenta #FF00FF**
- joints drawn as rounded caps that run past the joint
- the far arm and leg a little darker than the near ones
- no shadow, no text, no labels, no frame
- the same scale as the locked sheet (the head the same height in pixels)

## Kickoff
**Message 1.** Attach this file and `arif-front.png`, `arif-left.png`, `rasel-front.png`,
`mitu-front.png`, `karim-chacha-front.png`, `ma-front.png`, `rahim-dadu-front.png`, `puchu-front.png`
(from `characters/`; send the rest when Gemini writes `ATTACH:`).
```
You are making cut-out animation pieces for my LOCKED characters. The attached markdown file is the
whole job: follow its "Rules" and its "Checklist" in order, with the exact prompt text for each item
(for every person use the Q1-Q5 prompts with that person's swap words). The attached PNGs are the
locked sheets: never redesign a character, only edit or cut pieces exactly in that style.

For all items, without stopping:
1. ONE image per reply, the next item of the checklist.
2. Above the image one line only: "<number>/<total> · <item id> · save as <folder>/<file name>".
   Never any text on the image.
3. Below the image only: "NEXT: <next item id>". No questions, no summaries, no offers.
4. "next": the next item. "again": redo it and fix what I say. "again <id>": redo that item.
5. If an item needs a sheet I have not attached, write "ATTACH: <file name>" and wait.
6. Check each image yourself before sending: every piece there, none touching, 60 px around each,
   flat magenta #FF00FF, same scale and colours as the sheet.
Start with item 1: Arif Q1.
```
Every other turn: `next`, or `again: <what is wrong>`.

## Checklist (33 images)
| # | item | save as |
|---|---|---|
| 1-5 | Arif Q1-Q5 | `arif-layers/20-q-body.png`, `21-q-arms.png`, `22-q-face.png`, `23-hands-talk.png`, `24-eyes-look.png` |
| 6-10 | Rasel Q1-Q5 | `rasel-layers/20-...` to `24-...` (same names) |
| 11-15 | Mitu Q1-Q5 | `mitu-layers/20-...` to `24-...` |
| 16-20 | Karim Q1-Q5 | `karim-layers/20-...` to `24-...` |
| 21-25 | Ma Q1-Q5 | `ma-layers/20-...` to `24-...` |
| 26-30 | Rahim Q1-Q5 | `rahim-dadu-layers/20-...` to `24-...` |
| 31-33 | Puchu P1-P3 | `puchu-layers/20-q-sit.png`, `21-q-face.png`, `22-eyes-look.png` |

Swap words (replace `<NAME>` and `<CLOTHES>`):
- Arif: `Arif`, `orange striped T-shirt, shorts, sandals`
- Rasel: `Rasel`, `green T-shirt, blue cap worn backwards, shorts, sneakers`
- Mitu: `Mitu`, `frock, one long plait`
- Karim: `Karim chacha`, `green check shirt, lungi, red gamchha on the shoulder`
- Ma: `Ma`, `green saree with the pallu over the shoulder`
- Rahim: `Rahim dadu`, `white panjabi, lungi, glasses, walking stick`
(Copy each character's look from the attached sheet, not from these words.)

### Q1: the 3/4 body
```
Edit the attached locked sheet of <NAME> into a THREE-QUARTER view: the body and head turned about
45 degrees towards the viewer's right, standing, arms hanging relaxed. Same <CLOTHES>, same face,
same proportions and scale. Cut it into separate pieces on flat magenta #FF00FF, 60 px apart:
1) the torso with the neck and clothes, without arms and head; 2) the head without eyes, brows and
mouth (keep the nose, ears and hair); 3) the legs (or the lungi / saree from the waist down) with
the feet. If the clothes are not the same on both sides (a gamchha, a pallu), also draw the same three
pieces turned towards the viewer's left, in a second row.
```

### Q2: the 3/4 arms and hands
```
For the same 3/4 view of <NAME> (turned towards the viewer's right), draw the arms as separate pieces
on flat magenta #FF00FF, 60 px apart: near and far upper arm, near and far forearm (rounded caps at
the elbow), and these hands for each side: relaxed, open palm UP offered forward, pointing, fist.
The far arm a little darker. Same sleeve, skin colour and outline as the sheet.
```

### Q3: the 3/4 face
```
For the same 3/4 head of <NAME>, draw the face pieces on flat magenta #FF00FF, 60 px apart, each the
exact size to sit on the 3/4 head: eyes open, half, closed, looking left, looking right; brows rest,
raised, angry, sad; mouths closed, slightly open, open, wide open, round "o", smile (six different
shapes). Same style as the locked front face.
```

### Q4: talking hands for the FRONT view
```
For the locked FRONT view of <NAME>, draw new hand and forearm pieces on flat magenta #FF00FF, 60 px
apart, the same size as the sheet's hands: for each side, an open palm turned UP and offered
forward (the hand you explain with); a hand flat on the chest; a hand on the hip; a raised index
finger ("wait"). And one piece of both hands pressed together in front of the chest (নমস্কার). Same
skin colour, sleeve ends and outline as the sheet.
```

### Q5: side-glance eyes for the FRONT face
```
For the locked FRONT face of <NAME>, draw extra eye pieces on flat magenta #FF00FF, 60 px apart, the
exact size and place of the sheet's eyes: both eyes looking to the viewer's left; both looking to the
viewer's right; both looking up; worried (half closed, looking down); one wet eye with a tear. Only the
pupils and lids change: the same eye shape and colours.
```

### Puchu P1-P3
- **P1:** `Edit Puchu's locked front sheet into a THREE-QUARTER sitting view turned about 45 degrees
  towards the viewer's right. Pieces on flat magenta #FF00FF, 60 px apart: body with the front legs,
  head without eyes and mouth, tail in two pieces. Same colours, stripes and scale.`
- **P2:** `For that 3/4 head: eyes open, half, closed, looking left, looking right; mouths closed,
  "3" mouth, open, wide, meow (five different shapes). Same style as the front face.`
- **P3:** `For Puchu's locked FRONT face: eyes looking left, looking right, looking up, and squinting
  happy. The exact size and place of the sheet's eyes.`
