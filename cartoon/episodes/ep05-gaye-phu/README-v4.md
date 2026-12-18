# Ep05 v4 গায়ে ফুঁ দিলো পুচু?! — proof system scaled + Ricks-Clips lessons

- ep05-gaye-phu-v4.mp4 — 720x1280, 24fps, 54s, voice Puchu=Zephyr/Arif=Puck
  + ducked SFX/BGM, loudnorm -16. v1/v2/v3/proof fallbacks untouched.
- Build: `python3 render_ep05_v4.py && ./mix-voice-v4.sh`
- Upgrades: voice-first silence-trimmed speech bounds (subtitle exact),
  hard প/ব/ম closures >=0.10s, mouthless inpainted bases all poses (no
  black ring), speaker mouth 34% face / listener rest 28% feathered,
  listener reaction tilt/dip/weight-shift/blinks/nod, speaker amp bob +
  inhale/settle, breathing up, shear-lag secondary, eyelid blink motion,
  2.5D keyframed camera (dialogue push-in, action wide, flight pan,
  impact shake), mango source removal after drop.
- Checks: contact-v4.jpg, contact-v4-mouth.jpg, test_ep05_v4.py.
- Known limits: side-profile walk/run still no profile mouth kit (Dec 20
  Gemini sheet), tail/ear/hair baked (shear proxy), stride time-based in
  full-episode scene (proof walk was stride-locked), pupil/brow baked.
- Not posted. Approval-first.
