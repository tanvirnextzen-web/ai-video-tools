# Ep05 v5 গায়ে ফুঁ দিলো পুচু?! — prop state table fix

- ep05-gaye-phu-v5.mp4 — 720x1280, 24fps, 54s, voice Puchu=Zephyr/Arif=Puck
  + ducked SFX/BGM, loudnorm -16. v1-v4/proof fallbacks untouched.
- Build: `python3 render_ep05_v5.py && ./mix-voice-v5.sh`
- Fix target: Gemini v4 44/100 — prop state failing (mango duplicate/
  teleport/float), fan/basket clutter spawn/shift, missing impact closure,
  shadow/camera inconsistency.
- Prop state table (render_ep05_v5.py PROP_STATE_TABLE, sampled evidence
  prop-state-v5.json, recorder FRAME_PROPS every frame):
  - Mangoes: exactly 3 (M1/M2/M3) hanging all shots; fall 38.9/39.45/40.0
    from own hanging spots, bonk, bounce/roll to ground rest
    (x300/560/648, rotation settles, no ground spin); Arif walks over
    42.4-44 and picks M1 up; tag M1 held/bitten, M2+M3 rest in frame.
  - Table fan locked set piece (140,800) same scale every shot,
    off -> on 22.6-40 -> off. Basket+kolshi locked (492,GROUND),
    wobble -> animated flip to hat 26.6-27.05 -> ground 32+.
  - Hand fan ground rest -> pickup 14-14.6 -> held -> drop 16.5-16.95
    -> ground rest. Banana leaf plant -> wind lift 32-33 -> sail ->
    branch stuck through tag.
- Impact closure beats: ring+dust+stars resolve at skid/hop/idea/roll/
  basket/leaf-stick/bonks/pickup/end card.
- Shadows anchored at each character/prop X, width/alpha by height.
- Camera smooth zoom keys, no beat snaps (max delta 0.0015/frame).
- Checks: contact-v5.jpg, contact-v5-mouth.jpg, test_ep05_v5.py
  (0.25s prop continuity: count, locked fan, speed caps, lifecycle).
- Known limits: locked set is visually busy in dialogue shots; side-profile
  mouth kit + tail/ear layers still wait on Dec 20 Gemini sheets.
- Not posted. Approval-first.
