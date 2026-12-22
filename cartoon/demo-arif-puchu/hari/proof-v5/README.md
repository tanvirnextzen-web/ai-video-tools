# Proof v5 — hari mathay balance, thaba matite (18s, unposted)

Tanvir 2026-12-21 16:43: v4-e biral-er haat upore logicless chilo; Puchu
hari mathay balance kore, thaba upore uthbe na. Proper formatting, kono
irrelevant movement na, bishesh kore biral-er. v4 untouched fallback.

## Ki bodlalo
- Puchu reach/grab puropuri bad (test assert cat-reach 0). Char thaba-i
  matite / quadruped walk cycle-e. Hari rag pad shoho mathar upore
  (socket +20x/-35y, age ghare bosha chilo).
- Balance logic: head/neck micro-correction pot tilt-er ulta dike,
  body sway counter, tail counterbalance (lag shoho), ear reaction,
  chokh upore pot-er dike (lookAt pot), careful sneak steps.
- Decorative talk/idle clip sobar bad — mukh cue-i kotha bole, haat
  nore na. Trot bad, sidestep normal walk.
- Arif front hand diye rim-er ba dik dhore (contact visible), chere dey.
  Entry-te face-left (age ulta hete asto, engine check dhorechilo).
- Framing: camera upore, shot onujayi x/zoom — tail/Mitu crop nai,
  foreground ground kom.

## Movement audit (prottek movement-er cause)
| Character | Beat | Movement | Cause |
|---|---|---|---|
| Puchu | 0-4s | still, head/neck/tail counter, eyes up | hari mathay balance |
| Puchu | 4-8.6s | sneak steps, body sway | bojha niye sabdhane hata |
| Puchu | 10.4-11.3s | sidestep walk | Mitu-r warning-e sore jawa |
| Puchu | 12.3-18s | still, look at Ma, surprised 16.55 | Ma hari niyeche, fonta nake |
| Arif | 5.3-6.8s | walk in facing left | Puchu-ke sahajjo korte asha |
| Arif | 7.0-8.8s | front hand rim grip, release | hari steady kora |
| Arif | 8.8-9.6s | walk out facing right | kaj sesh, chole jawa |
| Mitu | 9.0-9.8s | walk in | warning dite asha |
| Mitu | 9.8-10.55s | point | dik dekhano |
| Mitu | 10.6-12s | dodge/duck | pot-er niche theke sora |
| Ma | 12.3-18s | two-hand grab, carry, tilt | hari neya + fonta fela |
Breathing/blink subtle behavior ache; er baire idle movement nai.

## Voice/subtitle
v4 voice-first timeline-i (8 line, Whisper timing, syllable viseme,
subtitle exact speech window, ekbar). Loudness -14.90 LUFS measured.
Mitu Leda candidate lock Tanvir listen pending.

## Machine hisab (16:43 Dhaka order theke)
- VM: scene edit, test, upload/download, mix/subtitle/contact (~14 min wall total)
- InstaBox: validate + sheet preview + render workers=4, 432 frame,
  16:52:38 theke ~16:55:20 Dhaka (~2m45s), md5 e671de9f... match download
  (parallel chunk download 1m23s)
- Home PC: use hoy nai

## Test/check
test_proof_v5.py ALL PASS (18.0s 720x1280 cat-reach0 balance-tracks6
cams4 says8). Engine check: 0 error, 1 warning (sneak surute 0.09s
foot-slide), 1 hint (12s por Puchu still — cause: Ma-ke dekhche).
Contact sheet nije dekhechi: 8 frame-ei thaba matite, hari mathay.

## Honest gap
- Balance micro-movement chhoto, boro screen-e subtle lagte pare.
- Ma-r far hand pot-er pichone; flat SVG look ager motoi.
- Voice age/flow + Mitu Leda Tanvir listen pending.
- Foreground ground ekhono kichuta ache (subtitle jayga shoho).
