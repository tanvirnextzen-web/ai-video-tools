# Gemini V39 request (target 100, visual only)

Upload: `pilot-deform-v39.mp4` (1280×720, 24fps, 60s, silent) +
`pilot-deform-v38.mp4` for diff. Designs are approved/locked — judge
animation only. Do not count unverified items; if you cannot verify a
detail at your sampling rate, say NOT VERIFIED instead of PASS.
Check 6+ frames/second around every drawing swap and at 38.5–42s
(fall) and 8–12.5s (run).

What changed in v39 (all new art Tanvir-locked 2026-12-17):
1. Fall 39–42s: Arif's knocked-down drawing is now the locked S3 fall
   art (both legs/shoes whole, uncropped), replacing the old code-made
   fall drawing that had the garbled leg + seam.
2. Run 8.66–12s: Arif uses the locked S5 8-frame true opposite-stride
   cycle for both walk and run (old code-made walk-1/2 removed from
   the run cycle); Puchu uses the locked S5 4-frame gallop cycle.
   Puchu run-stretch frame grounding fixed (paws no longer below frame).
3. Expressions: locked S3 sad/scared (Arif+Puchu), Arif fall, Puchu
   wave are wired in the rig (pilot beats mostly use front/happy/
   confused/fall).
4. Mouths: viseme sprites front-facing only; speaking-overlap
   validator (both mouths never flap together); listener closed.
5. Framing validator + camera crops (fc39): nobody half-cut in any
   beat, feet/shoes whole (full 1280×720 render, v38 was 960×540).
   Fall/run crops widened so Puchu is fully in frame.
6. Drawing swaps are hard cuts on the squash/stretch beat — no
   crossfade/dissolve ghost (v38 regression stays fixed).
7. Arif front arm limits ±5/6° (no shirt-hem pull).

Score with breakdown (rig, motion, expressions, props, shadows,
camera, polish) vs v38 (80). Every claim needs a timestamp; check
lips/mouth anchor, eyes/blink, eyebrows, arms/hands, legs/shoes,
hair/ears/tail lag, stone/ball grip, background, camera cuts.
