# Karim layer candidates: review (coding agent, 2026-12-23)

Candidates from the Gemini chat, made with `characters/karim-chacha-front.png` attached.
Not locked.

| File | Verdict | Why |
|---|---|---|
| 01-body: torso | **REDO** | The short sleeves are still on the torso. The arm pieces carry the sleeves, so a raised arm would show two sleeves. The torso needs closed, vest-like shoulders. |
| 01-body: head | **don't use** | Redrawn: forehead wrinkles, bigger nose, blush, more realistic eyes. It drifts from the locked face. The head is fully visible in the sheet, so the rig uses the locked sheet's own head. |
| 01-body: lungi, gamchha | usable | Spare pieces. The rig uses the sheet's own lungi when standing; the gamchha piece goes on top. |
| 02-arms | **don't use, no redo** | Plain tubes with no shape, shading or detail. The arms are visible in the sheet, so the rig cuts them from the sheet (as in the proof). The new torso fixes the shoulder gap. |
| 03-hands | **PASS (candidate)** | Clean, consistent, both sides, all 6 poses. A bit more detailed than the sheet's hands; at render size (hand ~35 px) that detail goes. The skin tone gets matched to the sheet. |
| 04-face: mouths | usable | Good shapes for lip-sync. The style is more detailed than the sheet; the mouth renders ~30 px wide, so it reads fine. They go under the moustache, which is cut from the sheet head. |
| 04-face: eyes | usable, crop | Only the lids get used. The patches include eyebrows and a wrinkled forehead that the sheet face doesn't have, so they get cropped to the eye area and colour-matched. |
| 05-legs | usable | Walk and sit pieces are clean. Seated lungi is OK for a front view. |

**Redo needed: one message only**: "Karim: L1" in `../GEMINI-LAYER-PROMPTS.md`. It is an
edit of the locked sheet (remove head, arms with sleeves, gamchha; paint what was behind),
not a redraw, so the framing and scale stay the sheet's.
