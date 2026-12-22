# Hari v2 — QA validation of Gemini feedback claims (2026-12-21)

Method: frames extracted from `hari-v2-final.mp4` (72.0s) at 1/5/10/20/35/45/55/65/70s
(+ camera/pot probes 2.9–3.6, 50.9–51.6, 53, 54.5, 58, 65.9–66.6s) to `/tmp/hari-qa/`,
`contact-v2.jpg` viewed, `scene-v2.json` + `voice-timeline.json` parsed. No files edited.
Note: exact Gemini wording was not supplied; verdicts map to the checks requested.

## Claim-by-claim

1. **"Single zoom / no cuts" — PARTIAL (mostly false as stated).**
   Not one static zoom: 11 camera keys (0, 3, 9, 15, 24, 33, 42, 51, 60, 66, 69.5s),
   zoom 0.92–1.45, x 300→580. But also no hard cuts: each key is a 0.5s move
   (frames 2.9→3.2→3.6s show a fast zoom-out, not a cut), and every shot is the
   same wide master reframed — no close-up, insert, or reverse angle in 72s.
   Real defect for v3: whip-fast 0.5s reframes every ~6–9s, then locked-off;
   no shot variety. Fix = longer eased moves + true cutaways, not "add a zoom".

2. **Character pileup 32–50s — TRUE, and it never clears.**
   Walk targets converge: at 35s Arif 300 / Bhulu 330 / Puchu ~418 / Rasel 470 /
   Mitu 500 (5 actors in 200px); at 45–50s Bhulu 330 / Arif 390 / Mitu 500 /
   Rasel 520 / Puchu 485→535. Frames 35s and 45s: dog body covers Arif/Mitu legs,
   Rasel's face half-hidden behind Mitu, heads stacked centre-right. No actor
   walks away after 45s, so the same pileup fills 55/65/70s frames. Karim (x95)
   is cropped at left edge from ~33s on; Ma (x645) stands apart on the step.
   v3: stagger depths/x, exit or spread the crowd after ~40s.

3. **Hari (pot) position / handoff ~48–66s — TRUE defect, worse than "weak handoff".**
   Pot is head-grabbed by Puchu 0→54.2s (`grab` fit [0,58], single `release` at
   54.2s; no Ma grab anywhere in script). Puchu ends x545, Ma x645 — never in
   hand-off range. Frame 53s: pot on Puchu's head; 54.5s, 55s, 58s, 65s, 70s:
   **pot is gone from frame entirely** (dropped behind crowd/ground), while Ma
   plays `present` (54s, 69s) and `hold` (60s) empty-handed and says
   "বাহ, খুব সুন্দর" / "এক ফোঁটা বাকি" about a pot that isn't visible.
   The final splash fx at 66.5s fires on Puchu's head with no pot above it.
   v3 must add a real transfer (Ma grab) or a visible set-down; this is the
   single biggest story-readability break.

4. **"No shadows" — PARTIAL.**
   A shadow layer exists, but it is one static ellipse (cx360, rx300, opacity .2,
   z −35) that never moves or follows anyone. In frames it reads as a faint
   ground band under the centre; Ma on the step, Karim at left, and the pot get
   no grounding shadow, and characters look pasted/floating at edges (5s, 55s).
   v3: per-actor contact shadows, not "add a shadow layer" (already there).

5. **Subtitle duplicated/doubled — FALSE.**
   All 21 `say` events have `bubble:false`; `burn_subs_v2.py` overlays exactly
   one PNG per line with an asserted non-overlap check, window = exact speech
   start/end for voiced lines. Every sampled frame (1, 35, 45, 55, 65, 70s)
   shows a single subtitle pill. Do not spend v3 effort here.

6. **say.cues speaker-locked — TRUE for voiced lines; 4 silent exceptions.**
   17/17 voiced lines: scene `say` actor = voice-timeline speaker, cue arrays
   byte-identical to the timeline, `talk` clip on the same actor for the same
   duration. Exceptions (known gap): Mitu 21.4/24.4/51.4s and Puchu 63.4s have
   cues + talk + subtitle but **no voice audio** — mouth moves in silence
   (65s frame shows Puchu subtitle "আমিই তো—" with no audio behind it).
   Also: dialogue sits on a rigid 3s grid with an 8.3s silent gap 28.1→36.4s.

## Other confirmed defects visible in frames (for v3 targeting)
- Ma: tall/thin, sleeveless teal, no saree pallu (all frames); Arif afro-like perm.
- Flat SVG look, identical sun/clouds in every shot; splash fx reused 7× same scale.
- Brick (impulse 12.3s) ends up parked centre-frame under the crowd (55–70s).

## Priority for v3
1. Pot handoff/visibility after 54.2s. 2. De-pile crowd 32s→end + un-crop Karim.
3. Camera: eased moves + real shot variety. 4. Per-actor shadows.
5. Generate 4 missing voice lines. Subtitles and cue-locking need no fix.
