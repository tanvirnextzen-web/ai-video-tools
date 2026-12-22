# Proof v6 — z-order fix (18s, unposted)

Tanvir passed v5 logic (cat paws down, hari balanced on head). One defect:
Arif jawar somoy hari pichone, kintu pani samne overlap korchilo.

## Root cause
Pot z=8 < Arif z=9 (hari correctly behind Arif), kintu water disc z=9 —
tie insertion order-e props actors-er pore draw hoy, tai water ellipse
Arif-er torso-r upore uthe jeto (7.4/8.0/8.8s frame-e clear). Spill drops
z=10 chilo, sobar samne.

## Fix (scene diff = shudhu 4 ta z value, test assert kore)
- water 9 -> 8.5 (pot rim-er upore, Arif/Puchu-r pichone)
- spill0/1/2 10 -> 8.6 (pot plane-ei, Arif/Puchu-r pichone, Mitu-r samne
  — pot nijeo Mitu-r samne, tai consistent)

## All-beat layer audit
ground/shadow/puddle -40..-30 (sobar niche) < mitu/ma 6 < pad 7 < pot 8
< water 8.5 < spills 8.6 < puchu/arif 9 < lastdrop/nosemark 11 (ichcha
kore: fonta Puchu-r nake pore, mark nakei thake) < fg 40 (foreground ghas).
Ma beat-e held pot engine holder z+0.001-e draw kore, water tokhon off.

## Verify
- InstaBox render workers=4, 432 frame, 157.7s, md5 match download
  (21f16eed...). Scene md5-o match (5ea30c68...).
- test_proof_v6.py ALL PASS (diff-z-only, layer order, cat-reach0).
- Contact sheet nije dekhechi: 7.4/8.0/8.8s-e pani Arif-er gaye nai,
  hari+pani duitai Arif-er pichone, haat grip visible. 11.1s drops pot
  plane-e, Mitu-r mukhe na. Voice/subtitle/framing v5-er tai.
