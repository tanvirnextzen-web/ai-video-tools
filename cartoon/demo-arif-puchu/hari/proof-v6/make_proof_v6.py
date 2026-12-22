#!/usr/bin/env python3
"""Proof v6: z-order fix only. Tanvir passed v5 logic; one defect: Arif
walks/passes in FRONT of the hari (pot z=8 < arif z=9) but the water disc
(z=9, tie broken by insertion order -> props after actors) drew OVER Arif's
torso, and spill drops (z=10) drew over everyone.

Depth planes (audited all beats):
  ground/shadow/puddle  -40..-30   (under everyone)
  mitu, ma               6         (behind pot plane)
  pad                    7
  pot                    8
  water                  8.5  (was 9)  just over pot rim, behind arif/puchu
  spill0..2              8.6  (was 10) same plane as pot, behind arif/puchu,
                                       still in front of mitu like the pot
  puchu, arif            9
  lastdrop, nosemark    11   intentional: drop falls to Puchu's nose,
                                       mark sits ON nose (front plane)
  fg layer              40   foreground grass, intentional
Ma beat: pot held -> engine draws it at holder z+0.001 (6.001), water
opacity 0 by then; lastdrop front is correct for nose landing.
Everything else byte-identical to v5 scene (test asserts diff = z only).
"""
import json
from pathlib import Path
D = Path(__file__).parent; V5 = D.parent / "proof-v5"
s = json.loads((V5 / "scene-proof-v5.json").read_text())
Z = {"water": 8.5, "spill0": 8.6, "spill1": 8.6, "spill2": 8.6}
for p in s["props"]:
    if p["id"] in Z:
        print(p["id"], "z", p["z"], "->", Z[p["id"]])
        p["z"] = Z[p["id"]]
(D / "scene-proof-v6.json").write_text(json.dumps(s, ensure_ascii=False))
print("scene-proof-v6.json written")
