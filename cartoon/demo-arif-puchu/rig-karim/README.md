# Karim Chacha front cut-out rig v2 (NOT locked, proof only)

The locked front sheet (`assets-library/characters/karim-chacha-front.png`, 382x745) plus
the Gemini layer candidates (`assets-library/candidates/karim-layers/`, see `../../assets-library/candidates/REVIEW-ALL.md`).

## What comes from where
| Piece | Source |
|---|---|
| head (hair, ears, face, eyes, closed smile), moustache, gamchha, both arms (sleeve + upper arm, forearm, relaxed hand) | the locked sheet's own pixels, cut |
| body (torso with shoulders, neck, lungi, feet) | Gemini `01-body-v2` (an edit of the sheet: lines up at shift 0) |
| mouths slight / open / wide / o / smile | Gemini `04-face`, placed under the sheet's moustache |
| eyelids half / closed | Gemini `04-face`, cropped to the lids (the sheet's brows stay) |
| hands open / point / fist / grip / glass, both sides | Gemini `03-hands` |
| his left sleeve's inner side and seam (under the gamchha) | his right sleeve, mirrored (hidden at rest under the gamchha) |
| neck skin under the jaw, the armpit gussets, the bent-elbow patches | painted here from the sheet's pixels (hidden at rest) |

Gemini pieces are placed by template matching on the sheet (`tools/layers/register.py`) and
their skin is matched to the sheet's (`tools/layers/rigkit.py`). Mouth scores 0.67, eyes
0.72, hands 0.83 / 0.80 (normalised cross-correlation of line drawings).

## Rig
Bones: body, head (neck pivot), gamchha + gamchha2 (hung from his left shoulder: the drawing cut in two at y -430, a 2-node spring, see make_rigtest.py),
armU/armL/hand for each side.
Switch parts: `mouth` (rest, slight, open, wide, o, smile, mapped from visemes A–H, X),
`eyes` (open, half, closed: blink behaviour), `hand_R` / `hand_L` (relaxed, open, point,
fist, grip, glass), `elbow_R` / `elbow_L` (off, d004 … d144: the elbow bent by that many degrees).
Draw order: armpit gussets, body, his left arm, its armhole cover, gamchha, his right arm, its
armhole cover, gamchha tip, head.

Arm joints (sheet px; the arm pieces are cut at 2x with soft cut edges):
- Shoulder at (78, 248) / (303, 248), level with the torso's shoulder line. A ball of sleeve
  (radius 14) turns in place round it; the arm's cut runs along the sleeve's own seam line, so
  a raised sleeve keeps that line. The painted body is sleeveless, so a raised arm used to leave
  a wedge at the armpit: a thin triangle of shirt on each upper arm, drawn behind the body
  (hidden at rest), becomes the raised sleeve's underside, outlined, from the hem to the torso.
  An armhole cover (the torso's side of the shoulder within 20 px of the pivot, with the seam's
  ink) is drawn on the body over the arm: a raised sleeve turns under it, so its top's outline no
  longer hooks over the torso's shoulder line, and the armhole seam stays on the shirt.
- Elbow at y 382 (57 % of the way from shoulder to wrist, 22 px under the sleeve's hem; it was
  at y 405, 65 %, and a bent arm read short). At rest the upper arm's round
  end is only the arm's inside; the forearm under it (with a round top of the sheet's pixels)
  draws the outline. Bent, `elbow_*` = `d<nnn>` draws a patch over both pieces: the upper arm
  over the forearm turned by that bend plus the whole round end as one shape, every line inside
  it painted over with the skin next to it, and one sheet-thick outline round it. So no line
  shows inside the joint (the old "C" / disc on a nearly straight arm) and the outline runs on
  round the elbow with no step or notch. One patch every 4°, 0–144°.
  The scenes set it from the forearm's angle as the engine samples it
  (`rigkit.add_elbow_tracks`, via `tools/layers/sample_tracks.ts`: easings and springs included).
- Wrist: the Gemini hands' rounded wrist stubs are cut back to full width and fade in over
  the forearm's end (the stub showed as a narrow step with a key fringe).

## Files
- `build_rig.py` slices the candidates (into `build/`), cuts and places every piece, writes
  `parts/*.png` (for review) and `karim-rig.svg`.
- `karim-rig.toon.json` is `toon import karim-rig.svg`; `make_rigtest.py` adds the controls
  and behaviours and writes `rigtest.scene.json` (8 s: rest, talk, wave, point, fist, glass).
- Head, gamchha and gamchha tip carry the sheet's soft outer edge (alpha under 50 %, which the
  masks left out: stair-stepped edges) and reach 2–3 px under the pieces drawn over them (two
  hard edges meeting left a hairline box by the neck, at rest too).

Rebuild (cartoon/.venv, PYTHONUTF8=1):
`python build_rig.py && npx tsx ../../packages/cli/src/bin.ts import karim-rig.svg --name karimRig -o karim-rig.toon.json && python make_rigtest.py`

## Checks (2026-12-24, P0 joint pass)
- `toon validate`: PASS. `toon check` every frame: 0 errors, 0 warnings.
- Rest pose against the sheet, both rendered at 2x over the same colour: mean difference
  3.7/255 (the committed rig e83d2a0 measures 6.3 the same way): arms 4.6 / 5.1 (7.6 / 8.5),
  shoulders 6.0 / 5.6 (10.3 / 12.6), neck 2.6 (6.0), gamchha 2.7 (7.5).
- Held poses at 2.6x (point 66°/20°, wave 52°/128° and 52°/100°, left arm −30°/−95°, −62°/−20°,
  −45°/−120°, small raises 15°–20° with 45°–60° bends, head ±4°), looked at in close-up: no "C"
  or disc at the elbow, no notch, no beak at the shoulder, no box by the neck.
- Render: 84 ms/frame on this PC (25 before: 72 elbow patches, 3.7 MB SVG).
- `toon debug`: `invalid-number` on every frame is the known false alarm (the letters "NaN"
  inside base64 image data; 0 outside `data:` URIs, checked).
- `tools/qa/video_qa.py rigtest.mp4`: PASS (1280x720, 24 fps, 8 s, no black/white frames, pops or dwell).

Rigtest wave (2026-12-24): upper arm 46°, forearm 96–122° (was 28° / 140–168°, past the patches'
144°); validate/check 0/0/0, video_qa PASS, 64 ms/frame; rest pose unchanged (mean 3.67, as
before the elbow move). `hybrid-karim/proof-hybrid.mp4` re-rendered with it.

## Known limits
- Head tilt: keep within ±3°. At ±4° a sliver of the gamchha's corner under the jaw shows.
- Elbow patches stop at 144°; keep waves to 100°–130°. Inside a bent elbow a faint light
  hairline can show at 2.6x (the patch's fading rim); not seen at the proof's sizes.
  Big actions (sitting, pouring) go to drawn pose images (HYBRID-PLAN.md, L5), not to the rig.
- Arms raised past ~100° (above the shoulder) are not covered by the gussets.
- A raised sleeve's check pattern turns with it; at the armhole cover's seam the pattern
  meets the shirt's at an angle (it reads as the seam).
- Front view only.
