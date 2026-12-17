# v42 audit — motion_skills + impeccable_design + animated_short

Pilot from v41 (57c70a2), audio OFF, posting paused, no new art,
hard-cut swaps, mouth front-only, arm bones inside ±5/6.
Motion spec: make_v42.py header. Evidence: contact-v42-*.jpg,
ghost scan + bake validators (below), tests.

## Claims validated frame-by-frame on v41 first (animated_short)

- Stone pop 16.5s: TRUE. Stone crossed the 15–18s camera-crop left
  edge (x=256) at ~390px/s at roof height; 16.458s half-stone at
  edge, 16.5s fully in — reads as pop, no source. Fix: ease-out
  arc-in, decelerating keys 547→205px/s, apex y=350, crop entry
  spread over ~8 partial frames, ground shadow leading.
- Fall snap 39.5s: TRUE-ish. Topple was 400ms, get-up a hard cut
  fall→sad at 41.5s. Fix: 300ms anticipation + 600ms accelerating
  topple (q^2.2), swap 39.80s on squash beat, impact 39.9s
  overshoot squash, 700ms push-up get-up 41.5–42.2s.
- Run stiff / snap entry-exit: TRUE. Front→stride hard swap at
  8.667s, stride→front at 12.0s, metronome bob. Fix: 300ms
  anticipation crouch 8.5s (Puchu +60ms stagger), decelerate
  settle 11.7–12.0s, cadence warp ±15%, bob amplitude ±18%.
- Tail clip 11.667s: TRUE. Puchu tail tip cut by Arif's face
  (Arif z=1 in front; baked box overlap 39px). Fix: Puchu run
  travel 0.55→0.61 (+18px gap, overlap 14px), eases back on hop;
  layer order kept (tail behind Arif is correct depth).

## Anti-slop frame audit (impeccable_design, ranked)

Verified on rendered frames (contact sheets), not code.

- P0 blocking: none found. No chrome (no step numbers, tags,
  progress bars, placeholder text), no gradient/neon default,
  ground/accent colours come from the locked courtyard art.
- P1 major: subject fill — in cropped beats actors fill ~55–70%
  of frame height, ~70% width combined; wide beats (0–3, 12–15s)
  subjects ~45% height with large sky/roof area. Accepted: wide
  beats establish geography and props (ball/jar resting visible);
  tightening would half-cut actors (fc32 lesson). Empty ground in
  fall beat is where the fall lands — functional, not slop.
- P2 minor: contrast — orange shirt / ginger cat against warm
  earth ground is low-separation in wide shots; outlines + contact
  shadows carry it. Locked art, not recolourable without Tanvir
  lock. Biscuit jar at right edge is half-cropped in some beats
  (prop, not actor; framing validator covers actors only).
- P3 polish: camera zoompan resampling slightly soft on close
  beats (known since fc40); stone shadow small during arc-in.

Critique (clarity/hierarchy/consistency): one hero action per
beat, secondary reaction (Puchu startle/clap, shadows, tail lag)
never competes; motion language consistent (ease-out entrances,
overshoot only on impact/landing). Restraint: background, jar,
ball stay static except their gag beats.

## Muted pass checklist (animated_short)

Per beat, lips/eyes/hands/legs/shoes/static parts named on the
contact sheets: mouths only on front drawings, upper lip fixed,
listener closed; blinks TV 4-frame; hands whole in fall (planted,
spread — validator), grip overlay only while stone held; legs/
shoes whole in run stride + gallop, feet plant (bob ≤0.038 of
height); tail/ears lag, never frozen; jar/ball rest in plain
sight from frame 0, stone arcs in with shadow.

## Render + QC evidence

- Render InstaBox (cleaned /data/deform first: old frames/sifs/
  mp4s removed, 12G free; frames42 removed after): Synfig 1441f
  in 8m29s, final 1280x720@24, 1440f, 60.0s, 20,038,006 bytes,
  md5 7520ef4a1827c2e66479f9d4b84bfbca (md5-matched download),
  fc42 camera (= fc40), silent AAC track only.
- Ghost scan all 1440f: 0 near-frozen, min mix-ratio 0.217
  (dissolve would be ~0; same as v41), largest jumps are beat
  camera moves / drawing swaps, no double exposure.
- Bake validators: 0 errors (spawn/entry-speed/slide/handoff/
  release/framing/mouth-gating/speaking-overlap); camera-crop
  check 0 half-cut over all baked boxes.
- Contact sheets viewed: stone 15.75–23.5 (edge entry gradual,
  held with grip, throw release rolls, no floating fingers),
  run 8.25–12.0 (crouch anticipation, stride+gallop whole,
  tail clear of Arif's face, settle to front), fall 38.75–42.5
  (lean/crouch, grounded fall + shadow, push-up, sad stand),
  mouth Arif 0.5–2.25 + Puchu 18.5–20.25 (upper lip fixed under
  nose, blinks, listener closed).
- Tests: ORT_DISABLE_TELEMETRY=1 pytest tools/tests -q exit 0
  (381 passed, 4 skipped; 3 new v42 tests).

## Remaining flaws (honest)

- Arif thin/edge-on in a few S5 run frames (locked cycle art).
- Fall→sad get-up swap is still a hard cut (no in-between art
  locked); push-up squash/rot carries it, not invisible.
- Separate-arm S4 layer not implemented; gestures are drawing
  swaps + ±5/6 bone bends.
- Wide beats still sky-heavy (P1 above); zoompan softness (P3).
- v41 kept untouched as fallback; compare contact-v41-* vs
  contact-v42-* before replacing it as current best.
