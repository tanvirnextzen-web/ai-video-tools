# টান দিলেই আসে! — character sheet + storyboard (2026-12-21)

Script approved by Tanvir. Production order: character+ongovongi → storyboard → (audio → final, NOT done yet).

- `character-expression-sheet.jpg` (1400×4340) — Puchu/Arif/Ma/Karim/Rasel/Bhulu, 4 expressions each, props row (magnet, spoons 1–5, biscuit tin, chain, needle). Bangla labels PIL/raqm.
- `storyboard.jpg` (1420×3860) — 12 panels, 9:16, timing+dialogue under each. Magnet rule + spoon count visible; Puchu quadruped paws down, magnet mouth-grip; Arif/Rasel hand grip (reach IK); z-order: tin/biscuits front plane, magnet/spoons above actors, needle small.
- `scene-storyboard.json` — 70s scene the panels were rendered from (engine CLI single-frame renders).
- Frozen (cleanup 2026-12-28): the old flat cast these were built on (`hari/`) is gone, so the
  generators (`make_sheets.py`, `compose.py`, `make_storyboard_yt.py`, `voice_final.py`) were
  removed; they are in git history. The scenes here stay as the approved script's reference
  (`pilot-akp/test_pilot.py` checks the pilot's props against `scene-final.json`).

Known gaps (honest):
- Flat animeStudio SVG cast, not locked illustrated design. Arif hair = perm/afro-like, Ma sleeveless teal (no saree pallu), Karim expressions differ only slightly (angry≈surprised), Bhulu realistic dog not chibi.
- Panel 7: Arif dizzy-staggering, not fully seated (down clip does not hold); Bhulu partly behind Arif's legs; chain reads near neck but links float slightly.
- Panel 1: Karim half-cropped at left edge (hook CU on Puchu+spoon, intentional-ish).
- Spoon 5 on tail (panel 12) reads as diagonal spoon at tail tip, not clearly hanging.
- No voice, no final video, nothing posted — awaiting Tanvir approval of sheet+storyboard.

## YouTube 16:9 storyboard (2026-12-21, Tanvir: "YouTube format e koro")
- `storyboard-yt.jpg` (1960×1940) — 12 panels, each 1280×720 framing, timing+dialogue under each. Wide set: Karim tea stall LEFT, courtyard CENTRE, Ma veranda RIGHT; hook/tag CU, wide establishing/payoff, medium tracking.
- `scene-storyboard-yt.json` — 70s 1280×720 scene panels rendered from; `make_storyboard_yt.py` regenerates (`python3 make_storyboard_yt.py [yt-NN...] compose`). Frames in `frames-yt/`.
- Rules held: Puchu quadruped paws down, magnet mouth-grip; Arif/Rasel hand grip (reach IK); spoon count 4+1 → 2+3 → pile → 4 back + 5th on tail; counter-front depth plane, tin/biscuits front, magnet/spoons above actors.
- Gaps: flat SVG cast (Arif perm hair, Ma sleeveless teal no pallu); panel 7 Arif dizzy-stagger not seated; panel 8 Puchu/Bhulu/tin cluster tight, tin occludes Puchu front legs; chain links large at Bhulu neck; needle small (enlarged, still subtle in panel 11); panel 10 Karim sliver at left edge (CU intentional).
- No final video, no voice in this task, nothing posted.

## FINAL video (2026-12-22, storyboard approved by Tanvir)
- `tan-dilei-ashe-final.mp4` — 1280×720, 24fps, 70.00s, 3.8MB, -16.84 LUFS. NOT posted/uploaded.
- Voice-first: Whisper word timestamps verified file→speaker mapping phonetically (Puchu/Arif small model; Ma/Karim/Rasel tiny after small stalled on Ma file — script garbled, timing/phonetics clear). 16 lines, Bangla syllable viseme warp (Ep05 build_visemes), speaker mouth only, subtitle once exact speech PIL/raqm. Puchu 4-5yo Zephyr (Tanvir heart PASS).
- SFX: ding thong per spoon stick (2.0/13.4/15.4/44.6/45.6/65.6), whoosh+bonk+thud chain crash, crash+munch biscuit spill, boing pile, sparkle needle.
- Contact shadows added (6 actors, z-34), reach releases Arif 31.2/Rasel 42.2, Ma exit delayed so onscreen while speaking.
- Engine check: 2 error (foot-slide tag walk 64.9-65.9), 15 warning, 17 hint (dead-holds). test_final.py ALL PASS.
- Render InstaBox workers=4: 1680 frames in 763.4s, md5 d4bda942c9ad21a12925dc7bc2e26483 match download. VM: whisper/mix/subtitle/contact/QA. Home PC not used.
- Gaps: Arif line fast (1.58s), Rasel Fenrir lower pitch may sound older than 10, flat SVG cast (Arif perm hair, Ma sleeveless teal no pallu), Arif dizzy-stagger not seated, chain links large at Bhulu neck, needle subtle, Karim counting-back TTS garbled in whisper (একটা গেলো তিন চার heard), dialogue order tweaked for durations (Karim reaction after hook, Ma speaks 6.85s).
- Regenerate (old route, frozen): render scene-final.json → `python3 mix_final.py && python3 burn_subs_final.py tan-dilei-ashe-voice.mp4 tan-dilei-ashe-final.mp4`
