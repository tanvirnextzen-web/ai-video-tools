# Ep05 v6 গায়ে ফুঁ দিলো পুচু?! — LAST fix (Gemini v5 52/100, five flaws only)

- ep05-gaye-phu-v6.mp4 — 720x1280, 24fps, 54s, voice Puchu=Zephyr/Arif=Puck
  + ducked SFX/BGM, loudnorm -16. v1-v5/proof fallbacks untouched.
- Build: `python3 render_ep05_v6.py && ./mix-voice-v6.sh`
- Checks: contact-v6.jpg, contact-v6-mouth.jpg, prop-state-v6.json,
  test_ep05_v6.py (ALL TESTS PASS).

## Fixes
1. **Basket/pitcher background layer, no head-stack** — basket+kolshi
   ground-locked (492,GROUND) in every shot, drawn in `locked_set` BEFORE
   actors (`FRAME_ORDER` recorder; test asserts basket before first actor
   at every 0.25s sample, basket speed 0). Flip-to-hat stacking on Puchu's
   head (26.6-32) removed: blown backward, Puchu lands BESIDE the basket
   (x382, grounded, dizzy settle), basket wobbles behind him only
   (pre-impact rock + decaying impact wobble). Never on head/back.
2. **Mango ID chain clean** — ONE hanging base table all shots incl. hook
   (M1 560,360 r44 / M2 478,336 r34 / M3 648,388 r30; sway only, no count
   or position drift across cuts). Falls staggered 38.75/39.5/40.25
   (0.75s apart, sway builds before each detach, fall starts at the exact
   hanging spot incl. sway/shake offset — no single burst). End: M1 held/
   bitten (r44), M2+M3 ground rest in frame.
3. **Shadow y-height scale/fade** — `height_shadow()`: anchored at actor/
   prop X, width+alpha shrink/fade with height above ground
   (ground w190/a112 → +380px w61/a36). Applied to hook airborne Puchu,
   hops/leap, roll bounce, leaf flight, branch/tag pendulum, leaf and
   mangoes. Grounded actors keep full shadow.
4. **Leaf anticipation** — 32.0-32.35 leaf bends/tugs in wind (rot -38→-52,
   flap up, x/y tug, still plant state) while Puchu crouches 32.05-32.55
   with wind-tug shake/lean; leaf then springs up 32.3-33.0 into the
   unchanged flight. Contact t=32.3s shows bent leaf + crouch.
5. **Outro settle** — tag pendulum/wiggle decay 51.35-51.9, 0.45s dissolve
   51.5-51.95 into end card (subtitle fades with it, no snap/pop;
   per-frame diff max 18.1), logo pops after dissolve with decaying
   2-3 frame settle bounce, paw badge moved clear of jaw/subtitle
   (tag: top-left sky; outro: top-right corner).

## Test evidence (test_ep05_v6.py)
- prop continuity + basket bg-layer ok; worst speeds px/s: M1 627, M2 602,
  M3 634, basket 0, fan 0, hand_fan 578, leaf 582
- mango unified hang base + staggered fall + 2 ground/1 held ok
- height_shadow ground w190/a112 → +380px w61/a36
- leaf anticipation bend → lift ok; outro dissolve max diff 18.07
- camera max zoom delta/frame 0.0015; hard closures 14; motion ok;
  magenta 0 (t=1.5: 4px); ALL TESTS PASS

Known limits unchanged: locked set visually busy in dialogue shots;
side-profile mouth kit + tail/ear layers wait on Dec 20 Gemini sheets.
Not posted. Approval-first.
