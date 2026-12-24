# Gemini layer candidates: review of all characters

Pulled at 730be13 (8 characters × 4 images, plus `karim-layers/01-body-v2.png`).
All of them are **candidates**: nothing is locked until Tanvir passes them.

## Alignment check (L1 body against the locked sheet)
Each L1 was downscaled to the sheet's size and compared where both show the same pixels (bottom 30 %).

| Sheet | Best shift | Mean diff (0–255) | Note |
|---|---|---|---|
| karim front | 0,0 | 3.5 | same canvas ×3.77 |
| rahim-dadu front | 0,0 | 2.1 | |
| rasel front | 0,0 | 1.8 | |
| arif front | 0,0 | 1.8 | |
| mitu front | 0,0 | 2.7 | |
| ma front | 0,0 | 2.0 | |
| bhulu front / left | 0,0 | 21.0 / 11.8 | front legs repainted, expected |
| mini front / left | 0,0 | 11.1 / 9.6 | same |
| puchu front / left | 0,0 | 26.9 / 8.4 | same |

Every L1 sits on its sheet with no shift, so the cut-out rig can use the sheet's coordinates directly.

## Verdicts

| Character | L1 / A1 body | L2 / A2 | L3 / A3 | L4 / A4 |
|---|---|---|---|---|
| Karim | **PASS** (v2: sleeves and head gone, neck clean) | (earlier review) | | |
| Rahim Dadu | PASS | PASS (cuffs, cane separate) | PASS (mouths inside the beard, glasses separate) | PASS |
| Rasel | PASS | PASS | PASS | PASS |
| Arif | PASS | PASS | PASS | PASS |
| Mitu | PASS (braids removed) | PASS (+ 2 braids) | PASS | PASS |
| Ma | **PASS (v2, 21cbd3b)**: the sleeve is gone and the shoulder outline is closed. Shift 0, diff 5.3. The canvas is 6 px taller (3060 against 3054, 0.2 %), which does not matter. v1 had the sleeve left on. | usable*: rows 1 and 2 are the same hand, not mirrored, so the left hand will be a flip in code. Hand 6 (glass) has a flat cut top edge. | PASS | PASS |
| Bhulu | PASS | PASS (tail shorter than the sheet) | PASS (neck stub is flat-topped and gets hidden under the head) | PASS |
| Mini | PASS | PASS | PASS | PASS |
| Puchu | PASS | PASS | PASS | PASS |

\* usable = we can use it as it is, with the fix done in code.

### Notes for the rig build
- Eyes and brows come on skin patches: crop them to the lids and brows when slicing, as for Karim.
- Where a part is visible in the locked sheet (Puchu, Bhulu, Mini tails in the front view; heads), **cut it from the sheet first**. The Gemini piece is only a fallback for hidden poses.
- Some backgrounds are not pure #FF00FF (soft gradient, faint ghost shapes). The key will need a tolerance plus despill.

## Redo: 1 image (done: `ma-layers/01-body-v2.png`, passed 2026-12-24)

### Ma L1 v2 · Attach `characters/ma-front.png` AND `ma-layers/01-body.png` · Save as `ma-layers/01-body-v2.png`
```
The second attached image is your last edit of my LOCKED character sheet (first image).
It is almost right, but her right arm's blouse sleeve (on the LEFT side of the picture)
is still there, and the outline on that shoulder is open.
Fix only that, starting from the second image:
- remove that blouse sleeve completely, so that shoulder ends in a smooth rounded
  shoulder line of the blouse, just like the other shoulder (no sleeve, no sleeve hole,
  no skin)
- close the dark outline all around that shoulder, same thickness as the rest
Do not change anything else: same canvas size, same position and size of the figure,
same neck, saree, pallu, gold border, folds, colours, line weight and shading.
Flat solid magenta #FF00FF background, no shadow, no text.
```
