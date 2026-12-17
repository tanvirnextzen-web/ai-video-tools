# Ep05 v2 গায়ে ফুঁ দিলো পুচু?! (continuous-motion remake, voice pending)
- v1 fallback untouched: ep05-gaye-phu.mp4 (md5 20883a37e48a1abad544c862a398c5a8)
- v2: ep05-gaye-phu-v2.mp4 — 54.0s, 720x1280, 24fps, 1296 frames, h264+aac, 28.6MB
- Render LOCAL (PIL + ffmpeg, 2m39s): `python3 render_ep05_v2.py && ./mix-audio-v2.sh`
  InstaBox not used — local frame cost ~0.1s made packaging assets/fonts unnecessary.
- Motion upgrades vs v1 (Tanvir rated v1 static 30/100):
  idle breathing/weight-shift/lag-rotation/bob + blink + expression swaps on both chars
  every beat; S5 walk (Arif 8f) / walk+run (Puchu 4f+4f) cycles for entries, pacing,
  scrambling slide, follow steps; puchu-jump-s5 hops/flight; anticipation crouch ->
  stretch -> overshoot -> landing squash (hops, roll, basket, launch, mango bonks);
  ambient falling leaves, birds, fg grass sway, parallax fg leaves, wind particles,
  dust, speed lines, motion trails; camera push-in 1.00->1.075 per beat (subtitle
  unzoomed); shaded animated props (swinging mangoes, panning table fan + blur disc,
  flapping banana leaf w/ lag, hand-fan ghost, wobbling basket/hat).
- Frame-diff verification (analyze_motion_v2.py -> motion-report-v2.json):
  v2 100.0% frames moving, mean |diff| avg 6.456 (min 0.799), changed-px avg 13.12%
  (min 1.82%), longest near-frozen run 0 frames / 0.0s.
  v1 same metric: 95.52% moving, avg diff 3.586, longest near-frozen 40f = 1.667s.
- Ghost check: magenta-key px 0 in 12 sampled encoded frames (S5 sprites despilled);
  test_ep05_v2.py passes (0.5s-step motion whole episode, size, assets, ghost).
- Audio: v1 BGM/SFX mix + footsteps/spring/gasp/zip; mean -23.0dB, max -0.8dB.
  NO VOICE — AI Studio browser unavailable to this run; do not fake TTS.
  Mux Puchu=Zephyr / Arif=Puck lines onto video-only-v2.mp4, timings in LINES.
- Known flaws: drawn branch leaves still flatter than painted bg; laughing/shocked
  expression assets are action poses, used in short bursts only.
- Not posted. Approval-first per SOP.
