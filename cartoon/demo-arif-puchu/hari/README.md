# আলগা হাঁড়ির কেরামতি — 72s (not posted)
Render: InstaBox workers=4, 1728 frames 720x1280 24fps, ~15 min incl download.
Zones: left Karim stall, centre puddle, right Ma veranda. Pot grab fit point [0,58] on Puchu head anchor 0-54.2s, splash fx scale .32 at spill beats, brick dynamic impulse.
Subtitle: single PIL/raqm burn, 21 lines, no overlap, bubble off.
Voice: sess-1919606950 5 files silence-split 17 bursts placed at beats, loudnorm -16. Mapping inferred by pitch/burst count (f0 Puchu, f1 Ma, f2 Arif, f3 Rasel/Mitu, f4 Karim) — NOT transcript-verified (whisper tiny too slow on VM); 4 script lines subtitle-only. Age-match/lip-sync not listen-verified.
Gaps from contact sheet: crowd overlaps centre-right after 39s, Ma tall/thin sleeveless teal (saree pallu nai), Arif perm afro-like, flat SVG not locked illustrated look, pot release at 54.2s falls to step area (not hand-held by Ma), final drop is splash fx not single drop on nose.
Test: test_hari.py ALL PASS.

## v2 voice-first merge (2026-12-21)
Old pipeline merged: Whisper small bn word timestamps identified all 5 files
(Puchu/Arif/Rasel/Ma/Karim in download order; v1 pitch mapping was WRONG and
Puchu's first two lines were merged into one segment). Line order verified
phonetically (Whisper writes Devanagari). Bangla syllable visemes from old
ep05 build_visemes.word_tokens warped onto whisper intervals -> scene-v2
say.cues (engine cuesFromText is English/Portuguese only, Bangla gave no cues).
Subtitle window = exact speech start/end. Render InstaBox workers=4 1728f
787.8s, md5-matched download. Files: voice_first.py, voice-timeline.json,
scene-v2.json, mix_v2.py, burn_subs_v2.py, contact-v2.jpg, test_hari_v2.py
ALL PASS. Loudness -14.88 LUFS measured.
GAP: Mitu 3 lines (21.4/24.4/51.4) + Puchu আমিই তো— (63.4) have NO voice
file (never generated) — subtitle+mouth only, silence in audio. Generate
Mitu voice to close. Age-match still Tanvir listen-check.

## v3 remake (2026-12-21, unposted proof)
Gemini 4.0/10 fixes, validated against QA-V2-VALIDATION.md. 23 hard cuts
(blend/duration 0): hook CU 0-2.2s, rim CUs (follow zoom2.6), reaction face
CUs, medium tracking, Karim cutaway CUs, payoff CU 62.6s matching hook.
Engine gotcha: camera action with follow:null/frame:null compiles to "hold"
and ignores frame/manual keys — include only the relevant key.
Cast staggered enter/exit + opacity windows: max 3 visible at any 0.1s sample
(test-asserted), no 32-50s pileup, Karim un-cropped in own CUs.
Pot track-driven sockets: rag pad on Puchu head -> step (665,952) 55.2s ->
Ma tilt socket (665,840) 60.2s, tilt -28deg + damped spring back; pot visible
whole film (v2 vanished after 54.2s). Water disc scale 1->0.02 stepped down
after each spill. 18 arc drops opposite tilt with lag + splash marks, growing
puddle, single last drop 65.9-66.5s onto Puchu nose. Per-actor contact
shadows (7 + pot step shadow), static shadow band removed, brick cleared 17s.
Speaker-locked cues unchanged from v2; beat gap <=4s (Bhulu bark/paw + spill
fill 28.1-36.4 dialogue gap). SFX CC0 library (splash2/pop/thud/footsteps,
SOURCES.md rows) on physical actions; loudnorm -16 target, measured -15.31 LUFS.
Subtitle single PIL/raqm burn (burn_subs_v3.py), exact speech windows.
Render InstaBox ikri-worker workers=4: 1728f 720x1280 24fps 72.00s in 1305.4s,
md5-matched download (9648c2e2...). VM: scene/mix/burn/contact/test.
test_hari_v3.py ALL PASS. Files: scene-v3.json, make_scene_v3.py, mix_v3.py,
burn_subs_v3.py, contact-v3.jpg, hari-v3-raw/voice/final.mp4.
GAP (unchanged): Mitu 3 lines (21.4/24.4/51.4) + Puchu আমিই তো— (63.4) have
NO voice (never generated) — subtitle+mouth only, silence; not faked.
ধরলাম TTS misread flag unverified (not listen-checked). Ma hands near pot
(carry clip) but not gripping; flat SVG look unchanged. Not posted, no Gemini review.
