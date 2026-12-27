"""Pilot (about 18 s, 3 shots): Arif, Puchu, Karim at Karim's tea stall. Lines from the approved script
"টান দিলেই আসে!" (Arif's from proof v4).

    python make_pilot.py        # writes pilot.scene.json and pilot.sfx.json (from cartoon/.venv, PYTHONUTF8=1)

Nothing here is the pilot's own code: it is all data, built by tools/staging.
  pilot.staging.json   the set, who stands on which mark (Karim behind his counter, Arif and Puchu
                       downstage, the magnet between them)
  pilot.episode.json   the lines (the voices give their lengths), the props, the shots and the beats
                       (tap, fly, shock, point, catch, emote) tied to the lines
The camera is measured from the marks, the arms are solved to what they reach for, the heads look at
whoever holds the attention, the tails and ears answer what happens; another set or other marks
re-stage it all by themselves.

0.0-5.0   A  wide three-shot. Puchu taps the magnet: "টান দিলেই আসে!"; a spoon flies off Karim's
             counter to it; Karim: "আরে! আমার চামচ!"
5.0-9.6   B  close-up on Puchu: "চিন্তা কইরো না। টান দিলেই আসে!"; another spoon lands
9.6-end   C  two-shot on Karim and Arif: Karim counts the spoons going; Arif catches the last:
             "পুচু, আমি ধরে রেখেছি।"; it tugs him and slips out of his fist
"""
import pathlib, sys

D = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(D.parents[1] / "tools"))
from staging import build_episode  # noqa: E402

scene, info = build_episode(D / "pilot.episode.json", D / "pilot.scene.json")
for w in info["warnings"]:
    print("staging:", w)
print(f"ok {scene['duration']} s, {len(scene['tracks'])} tracks, shots {[(s['at'], s['to']) for s in info['shots']]}")
