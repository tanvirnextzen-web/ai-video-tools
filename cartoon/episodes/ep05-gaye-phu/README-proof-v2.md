# Ep05 proof v2 (8s) — proof-8s-v2.mp4

Gemini proof v1 scored 54/100; v2 fixes its 4 named flaws. 720x1280,
24fps, 8.0s, voice + ducked SFX/BGM loudnorm -16. Not posted, no push.
Build: `python3 render_proof8s_v2.py && ./mix-proof8s-v2.sh && python3 test_proof8s_v2.py`

## Fixes
1. Mouth scale cap: speaker mouth = 38% of measured face width (hard cap
   40%), listener rest 30% — was 1.75x kit (~55% of Arif face).
2. Hard প/ব/ম closures: viseme A held >=0.10s (6 closures), time stolen
   from following vowel, line timing unchanged.
3. Subtitle exact audio timing: shown only start<=t<end (no +0.18s linger),
   pop-in 0.12s, karaoke word spans unchanged.
4. Arif reaction: reaction blinks (onset + mid-line + mango tug/bonk),
   head tilt 3deg + shoulder dip + weight shift while listening,
   eye-dart proxy (head/body shift toward falling mango 6.45-7.30,
   pupils are baked in locked sprite), recoil after bounce.
5. Mango 3-key arc: stem tug/stretch 5.70-5.95 (branch shake) ->
   parabolic gravity fall -> damped bounces 6.865/7.438 + squash/dust
   -> roll settle; shadow scales/fades with height.
6. Parallax 4 planes: far BG 0.25 / branch+hanging mango 0.55 /
   characters+mango 1.0 / FG leaves ~1.7, camera pan -64->+52px drift
   + push-in 1.0->1.11. Firmer contact shadows under both characters.

## Evidence
test_proof8s_v2.py ALL PASS: spec exact, 192 frames, frame-diff
min 1.157 / mean 5.089 / max 13.549 (no freeze/cut), mouth-region diff
Puchu 26.19 / Arif 22.25, closures, mango arc, parallax drift, magenta ok.
proof-v2-contact.jpg + proof-v2-mouth.jpg frame-checked (closure A visible
t=2.05, mouth proportionate).

## Remaining flaws (honest)
- Eye-dart is head/body proxy; real pupil move needs separate eye layers
  (Gemini sheet pending, image limit resets Dec 20).
- Brow movement proxied by tilt/shoulder; no brow asset.
- Tail/ear/hair baked; secondary lag still whole-body proxy.
- Viseme timing from v3 Whisper time-warp, not phoneme-aligned.
