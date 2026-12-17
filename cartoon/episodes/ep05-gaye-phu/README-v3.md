# Ep05 v3 গায়ে ফুঁ দিলো পুচু?! (realistic lip-sync remake)

- v1/v2/final untouched fallbacks. v3: ep05-gaye-phu-v3.mp4 — 720x1280,
  24fps, 54s, voice (Puchu=Zephyr, Arif=Puck) + ducked SFX/BGM, loudnorm -16.
- Build: `python3 build_visemes.py && python3 render_ep05_v3.py && ./mix-voice-v3.sh`
  (build_visemes needs Whisper-small bn word timestamps in /tmp/ep05v3 —
  see script header; viseme-timeline.json is committed so render works alone.)
- Lip-sync: Whisper word timestamps time-warped onto known script;
  Bangla grapheme->viseme map (প/ব/ম=A closure, ফ/উ=F puckered, আ=D,
  ও=E, স/শ/ই=G teeth, ল=H tongue, pause=A, rest=X); amplitude envelope
  downgrades openness on quiet frames. S2 mouth kits composited in sprite
  space (rotate/flip/scale with pose), anchored per pose (grid-calibrated),
  baked mouth covered by skin/muzzle patch. ONLY speaker's mouth moves.
- Acting: listener reaction blink on line onset + head tilt + end-of-line
  nod + weight shift; speaker amplitude head-bob, pre-line inhale crouch,
  post-line settle; velocity lean w/ lag (secondary proxy); foot-plant
  dust on walk/run plant frames; camera push-in 1.085 + impact shake on
  landings/bonks; subtitle karaoke on Whisper word spans, held to real
  voice end. v2 ambient/parallax/props/anticipation retained.
- Checks: contact-v3.jpg, contact-v3-mouth.jpg (12 speaking closeups,
  viseme labelled), test_ep05_v3.py, motion/ghost scan on encoded file.

## Known flaws / missing assets (do not fake)
- Side-profile walk/run poses have NO profile mouth kit: during Puchu's
  run-in line (3.4-4.4s) and Arif's step (10.6-11.4s) the baked mouth
  stays still. Needed Gemini sheet: arif + puchu SIDE-PROFILE mouth kit
  A-H,X (same locked style, profile muzzle/lips), plus 3/4-view anchors
  for existing *-s2-*-34.png kits.
- No mouthless idle/wave/sit/jump poses: baked mouth is patch-covered;
  on arif-laughing the patch can read as a cheek blob on tall visemes.
  Needed: mouthless variants of arif-idle/laughing/confused/shocked and
  puchu-idle/happy/confused/angry/jump/sit in locked style.
- Tail/ear/hair are baked into sprites: secondary lag is whole-body
  velocity lean only. Needed: separate tail/ear/hair layers with pivots
  per main pose for true lag.
- Whisper-small hears Bangla as Devanagari; timings used, transcript not.
  Word-count mismatches handled by time-warp, so intra-word viseme
  timing is proportional, not phoneme-aligned.
- Not posted. Approval-first per SOP.
