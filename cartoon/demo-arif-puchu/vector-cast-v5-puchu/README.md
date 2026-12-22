# Vector cast v5 — Puchu ONLY, natural size (not bhutka, not skinny)

Status: candidate only, for Tanvir pass/fail before next character.
NOT locked, old reference NOT replaced, other 6 characters untouched, nothing posted.
Tanvir 2026-12-22 12:24 Dhaka: "eibar ekta kore character suru koro. size gulo vutka hocche."

Files: sheet.jpg (old locked side profile vs v4 vs v5, same character height),
test.mp4 (5s walk -> talk -> joy reaction -> turn, 1280x720 24fps),
contact.jpg (6 frames, own zoom frame-check), gen-puchu.ts, puchu.toon.json,
sheet-puchu.scene.json, test.scene.json, make_scenes.py, compose_sheet.py.

## Locked illustrated Puchu proportions (measured visually, model-sheet.webp side panel)
- Head width ~0.79x torso length; head height incl. ears ~1.0x torso length
- Torso depth ~0.71x torso length
- Belly clearance (leg length) ~0.65x torso depth — legs are NOT stubby
- Tail thickness ~0.19x torso length, tail length ~1.25x torso length, white tip
- Ear height ~0.44x head height (incl. ears)
Natural kitten: biggish head held high, medium body, clear legs, medium tail.
v5 targets those ratios, between v2 skinny profile and v4 bhutka.

## Parameters (v2 skinny -> v4 bhutka -> v5 natural)
| param | v2 | v4 | v5 |
|---|---|---|---|
| build | chunky | chunky | normal |
| bodyLen | 1.0 (default) | 0.78 | 0.90 |
| head | 1.45 | 2.15 | 1.72 |
| legs | 0.62 | 0.42 | 0.64 |
| legW | 1.45 | 2.7 | 1.8 |
| tailW | 1.7 | 3.8 | 2.6 |
| tailLen | 1.0 (default) | 0.8 | 0.95 |
| earSize | 1.15 | 1.3 | 1.15 |
| eyes | 0.95 | 1.25 | 1.15 |
| size | 1.5 | 1.4 | 1.35 |
Kept: orange tabby #f28c28, dark tabby color3 #c96a1e (not white bars),
white chest/belly/muzzle/socks/tailTip, green eyes #1f9d55, pink nose/inner ears, whiskers.
3 iterations on VM single-frame renders (head 1.58/bodyLen 0.98 first pass read
too long/low vs locked; settled 1.72/0.90).

## Own frame-check (sheet + contact + zoom)
PASS: four paws on ground, quadruped walk/talk/turn, no human-like raised paws;
legs separated and natural length (v4 legs merged into body blob);
whiskers, green eye, pink nose + inner ears, dark tabby stripes on back,
white muzzle/chest/belly patch, tail medium (not wire, not bhutka).
Validate: puchu.toon + sheet scene + test scene PASS (exit 0).
Check: 0 errors, 1 warning (foot-slide 2.29-2.42s, 4% at walk stop).

## Honest gaps
- White chest reads mostly as belly patch in profile; chest white small vs locked.
- Tail white tip renders as a white stripe along the inner tail, not a tip cap
  (engine tailTip hose overlay; same flaw in v4).
- Tabby stripes sparse, back only; locked has stripes on legs/head/tail too.
- Ears are flat triangles, head/neck junction long and horizontal; locked head
  sits higher with cheek fur. Profile only in sheet (no front chibi view shown).
- Socks marking barely visible (paws read darker orange, not white).

## Machine accounting
- InstaBox: attempted one batched call (test + sheet scenes, 12:31 Dhaka) —
  FAILED before sync: egress denied in this background session
  (read_only_preparation), JSON decode error in pipeline, exit 1, 3.0s.
  No InstaBox render happened; do not claim one.
- VM fallback (reason above): gen ~0.8s/pass x3, validate ~1.6s, check 1.0s,
  single-frame renders ~1.8s each, test.mp4 render workers=2 in 17.4s engine
  (18.2s wall, 120f 1280x720, 145ms/frame). ffprobe: 1280x720 24fps 5.00s.
  md5 test.mp4 b56e62279cc37218b559db52922c4c50 (local file; no remote md5 to
  compare since InstaBox did not run).
- Home PC: not used. One render at a time, light VM load.
