# Ep05 proof shot (8s) — proof-8s.mp4

One perfect-shot proof after v3 scored Gemini 27/100 (mouth too small/
invisible, freeze, skate, state swaps). 720x1280, 24fps, 8.0s, voice +
ducked SFX/BGM, loudnorm -16 (measured -15.76 LUFS single-pass).
Build: `python3 render_proof8s.py && ./mix-proof8s.sh && python3 test_proof8s.py`
Not posted. Approval-first per SOP. No push.

## Shot design
- 0.00-1.50 Puchu stride-locked walk-in: x = x0 + 168px x cycle-phase,
  leg rate 1.6 -> 0 cyc/s decelerating with body (no skate/ease-out slide),
  plant-frame dust + contact shadow + bob synced to phase, velocity lean.
  Arif already in frame LARGE (h740), Puchu h470 idle / h352 walk.
- 1.83 Puchu "আমটা আমার চাই!" / 3.21 Arif "গাছে উঠতে পারবি?" /
  4.88 Puchu "উঠবো কেন, উড়বো!" — v3 lines 1-3, viseme timeline + voice
  WAV segments reused, time-shifted. Karaoke subtitles.
- Mouth kit 1.75x speaker / 1.35x listener-rest (scale eases over ~3f at
  line boundaries, no pop); only speaker's visemes move.
- 3-4f anticipation crouch before each line + deeper crouch 5.40-5.60
  before jump launch on "উড়বো"; follow-through settle after lines,
  landing squash 6.40, mango-bonk recoil.
- Listener: reaction blink on line onset, head tilt, end-of-line nod,
  weight shift. Speaker: amplitude head-bob.
- Parallax under camera pan + push-in (zoom 1.0->1.14): far BG 0.35,
  branch/hanging mango 0.65, characters+mango 1.0, FG leaves 1.6.
- Mango: hangs swinging, detaches 5.95, gravity arc (g=1500px/s2),
  bounce 6.89 + squash + dust, second bounce 7.46, roll/wobble settle.
- Pose swaps only on motivated action: walk->stop, jump, land->happy.
  (arif-shocked rejected: that sprite is a running body, reads as a swap.)

## Evidence
- proof-contact.jpg (16 frames), proof-mouth.jpg (12 labelled viseme
  closeups), test_proof8s.py PASS: spec exact, 192 encoded frames,
  frame-diff min 0.882 / mean 5.222 / max 13.318 (peaks = subtitle
  pop-ins, not pose swaps; no frozen pair), mouth-region diff
  Puchu 31.07 / Arif 24.95, stride-lock math, magenta ghost ok.

## Remaining flaws (honest)
- Arif teeth visemes (B/G) at 1.75x read slightly grimace-like.
- Skin/muzzle patch under the big mouth is faintly visible on close
  inspection (no mouthless poses in locked assets).
- Branch/FG-leaf layers are the v2 code-drawn elements: flatter than the
  painted BG. Characters/mouths/props are existing locked assets only.
- Tail/ear/hair still baked: secondary lag is whole-body velocity lean.
- Walk->idle swap shrinks sprite width (masked by stop squash, still a
  swap); jump pose swap is motivated but visible.
- Puchu blink eyelid asset is yellow + offset: recolored/rescaled onto
  the eyes; slight green edge remains for the 4 blink frames.
- Viseme timing inherited from v3 Whisper time-warp (proportional,
  not phoneme-aligned). Mango falls in front of Puchu's body.
