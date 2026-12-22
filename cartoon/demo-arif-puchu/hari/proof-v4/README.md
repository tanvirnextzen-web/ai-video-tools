# Proof v4 — grip/framing/movement/voice (18s, unposted)
Tanvir 2026-12-21 15:53 updates: natural movement + real grab, voice flow +
lip-sync, cinematic framing. Short proof only; scale full episode only if
Tanvir passes this proof. v3 untouched fallback.

Engine finding: animeStudio HAS grab/fit/carry/reach IK — v3 used none of it
(track-driven pot, carry clip only), hence hovering hands. Proof uses:
- Puchu both front paws reach-IK locked to pot body points [-48,-12]/[56,30]
  (arm length measured; rim-top points out of reach), pot weight dip + spring
  settle, rag pad compresses then falls when Ma takes pot.
- Arif handB reach to rim point [42,-24]; pot wobble amplitude drops after grip.
- Ma two-handed carry grab fit [-45,5]/[45,5] also handB, then release-keep +
  reach-locked hands while pot tilts, single drop to Puchu nose 16.0-16.55.
- 4 hard-cut cinematic shots: MS-CU z2.0, tracking MS z1.35 lead room,
  Mitu MS z1.6, payoff MS z1.45; heads/hands/grips in frame, subtitle once.
- Walk stride-matched walkTo, step bob, wobble lag, sidestep anticipation,
  contact shadows, spill arc drops.
Voice: fresh TTS sess-2518359878 (Puchu Zephyr, Arif Puck, Mitu Leda
candidate lock pending Tanvir listen, Ma Sulafat). Whisper small bn word
timestamps verified line identity/order phonetically; silence-burst segments;
Bangla syllable viseme cues warped to whisper intervals (old build_visemes);
subtitle exact speech windows; speaker-only mouth, X-rest silence.
Proof extended 16->18s so Ma payoff line fits after drop.
Render: InstaBox workers=4 432f 190.0s md5 431fde4c... matched download.
Test test_proof_v4.py ALL PASS. Loudness -14.90 LUFS measured.
Gaps: near paw less clear than far paw; Arif grip partly behind pot; Ma far
hand behind pot; voice age/flow + Mitu Leda pending Tanvir listen; flat SVG
look unchanged; bottom foreground ground still roomy.
