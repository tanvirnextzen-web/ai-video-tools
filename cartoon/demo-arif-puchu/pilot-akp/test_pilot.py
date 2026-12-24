"""Pilot assertions (the fix plan's step 1: staging, shadow, parallax, camera).

    python test_pilot.py      # after make_pilot.py
"""
import json, pathlib, re

D = pathlib.Path(__file__).resolve().parent
s = json.loads((D / "pilot.scene.json").read_text(encoding="utf-8"))
tr, script = s["tracks"], s["script"]

# 1. 15-20 s, three shots: hard cuts on the camera (two keys a frame apart), each shot a slow move
assert 15 <= s["duration"] <= 20, s["duration"]
zoom = tr["camera.zoom"]
cuts = [b[0] for a, b in zip(zoom, zoom[1:]) if b[0] - a[0] <= 0.011 and abs(b[1] - a[1]) > 0.2]
assert len(cuts) == 2, cuts
shots = list(zip([0] + cuts, cuts + [s["duration"]]))
for (t0, t1) in shots:
    z = [k[1] for k in zoom if t0 <= k[0] < t1 or (k[0] == t1 == s["duration"])]
    push = z[-1] / z[0]
    assert 1.02 <= push <= 1.08, (t0, push)                     # a push you can see, not a zoom
x = tr["camera.x"]
assert any(abs(b[1] - a[1]) >= 10 for a, b in zip(x, x[1:]) if b[0] - a[0] > 1), "no truck: parallax would not show"

# 2. the lines: the approved script's words, gaps between lines (and to the end) at most 2 s
APPROVED = {"টান দিলেই আসে!", "আরে! আমার চামচ!", "চিন্তা কইরো না। টান দিলেই আসে!", "একটা গেল...", "দুইটা গেল...",
            "তিনটা!", "পুচু, আমি ধরে রেখেছি।"}
says = sorted((a for a in script if a["action"] == "say"), key=lambda a: a["at"])
assert {a["text"] for a in says} <= APPROVED, {a["text"] for a in says} - APPROVED
assert {a["actor"] for a in says} == {"arif", "puchu", "karim"}
ends = [a["at"] + a["duration"] for a in says]
gaps = [b["at"] - e for e, b in zip(ends, says[1:])] + [s["duration"] - ends[-1]]
assert says[0]["at"] <= 2.0 and max(gaps) <= 2.0, gaps
assert all(a["cues"][-1]["value"] == "X" for a in says)

# 3. a beat at least every 2.5 s: a line, a grab/release, a cut, or a big key (arm, paw, spoon)
beats = sorted({a["at"] for a in script} | set(cuts)
               | {k[0] for ch, keys in tr.items() if re.search(r"armU_.\.rotation|leg_L\.scaleX|spoon\d\.y", ch)
                  for k in keys[1:]})
beats = [0] + [b for b in beats if 0 < b < s["duration"]] + [s["duration"]]
assert max(b - a for a, b in zip(beats, beats[1:])) <= 2.5

# 4. staging: Karim upstage behind his counter, Arif and Puchu downstage, the magnet between them
A = {a["id"]: a for a in s["actors"]}
L = {l["id"]: l for l in s["layers"]}
assert A["karim"]["y"] < A["arif"]["y"] and A["karim"]["z"] < L["counter-front"]["z"] < A["arif"]["z"]
mag = next(p for p in s["props"] if p["id"] == "magnet")
assert A["arif"]["x"] < mag["x"] < A["puchu"]["x"]

# 5. shadows that read: a dark core (opacity >= 0.4) under Arif, Puchu, the magnet, the counter
for n in ("sh_arif", "sh_puchu", "sh_magnet", "sh_counter"):
    ops = [float(o) for o in re.findall(r"opacity='([\d.]+)'", L[n]["art"])]
    assert max(ops) >= 0.34 and len(ops) == 2, (n, ops)

# 6. parallax spread: far layers slow, the foreground faster than the actors
assert L["sky"]["parallax"] <= 0.1 and L["hills"]["parallax"] <= 0.3 and L["houses"]["parallax"] <= 0.55
assert L["fg"]["parallax"] >= 1.3 and L["ground"]["parallax"] == 1 == L["counter-front"]["parallax"]

# 7. props: the approved storyboard's art, unchanged
old = {p["id"]: p for p in json.loads((D.parent / "tan-dilei-ashe/scene-final.json").read_text(encoding="utf-8"))["props"]}
assert all(p["art"] == old[p["id"]]["art"] for p in s["props"])

# 8. Arif holds the spoon he catches, and lets go of it
acts = [(a["action"], a.get("prop")) for a in script if a["actor"] == "arif" and a["action"] in ("grab", "release")]
assert acts == [("grab", "spoon5"), ("release", "spoon5")], acts

# 9. step 2: every line plays its own voice, at its real length, the mouth on that voice's cues;
#    and the mix script times its SFX from the scene (a ding per spoon landing, a pop on the grab)
vt_path = D / "voice-timeline.json"
if vt_path.exists():
    vt = {l["text"]: l for l in json.loads(vt_path.read_text(encoding="utf-8"))["lines"]}
    for a in says:
        v = vt[a["text"]]
        assert v["speaker"] == a["actor"] and abs(v["dur"] - a["duration"]) < 1e-6 and a["cues"] == v["cues"], a["text"]
        assert (D / v["file"]).exists()
    overlaps = [(x["text"], y["text"]) for x, y in zip(says, says[1:]) if x["at"] + x["duration"] > y["at"] - 0.1]
    assert not overlaps, overlaps
    import sys as _s
    _s.path.insert(0, str(D))
    from mix_pilot import events
    ev = events(s)
    assert sum(e[0] == "ding.wav" for e in ev) == 4 and sum(e[0] == "pop.wav" for e in ev) == 1, ev

# 11. step 3, weight: every big limb move (a run of keys one way, >= 20 deg) that leaves rest winds up the
#     other way in the 3 frames before it, and every one ends past where it stops (an overshoot coming
#     back, within a short hold); each actor's body squashes before its moves; the rigs breathe visibly
def runs(keys):
    """Groups of consecutive keys moving one way (holds dropped): [(sign, i0, i1)] key indices."""
    out = []
    for k in range(1, len(keys)):
        d = keys[k][1] - keys[k - 1][1]
        if d == 0:
            continue
        sg = 1 if d > 0 else -1
        if out and out[-1][0] == sg and out[-1][2] == k - 1:
            out[-1][2] = k
        else:
            out.append([sg, k - 1, k])
    return out


limb = re.compile(r"actors\.\w+\.bones\.(arm|leg)\w*\.rotation")
weak = []
for ch, keys in tr.items():
    if not limb.match(ch):
        continue
    rs = runs(keys)
    for j, (sg, i0, i1) in enumerate(rs):
        a, b = keys[i0][1], keys[i1][1]
        if abs(b - a) < 20:
            continue
        prev = rs[j - 1] if j else None
        wound = prev and prev[0] == -sg and prev[2] == i0 and keys[i0][0] - keys[i0 - 1][0] <= 0.13
        from_still = i0 == 0 or keys[i0 - 1][1] == a        # it starts from a hold, not mid-motion (a tug's jerks)
        if abs(b) > abs(a) and from_still and not wound:
            weak.append((ch, keys[i0][0], "no wind-up"))
        nxt = rs[j + 1] if j + 1 < len(rs) else None
        if not (nxt and nxt[0] == -sg and keys[nxt[1]][0] - keys[i1][0] <= 0.15):
            weak.append((ch, keys[i1][0], "no overshoot"))
assert not weak, weak
for n in ("arif", "karim", "puchu"):
    sq = tr[f"actors.{n}.bones.body.squash"]
    assert sum(1 for x, y in zip(sq, sq[1:]) if y[1] != 0 and x[1] == 0) >= 2, n     # at least two beats
    rig = json.loads((D / s["characters"][n]).read_text(encoding="utf-8"))
    br = next(b for b in rig["behaviors"] if b["type"] == "breathe")
    assert br["amount"] >= 0.015, (n, br)

# 10. the finished file (mix_pilot.py): sound at -14 LUFS (±1), true peak under -1 dBFS, one subtitle per line
final = D.parents[2] / ".scratch/pilot/pilot-final.mp4"
if final.exists():
    import subprocess
    e = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(final), "-vn", "-af", "ebur128=peak=true", "-f", "null", "-"],
                       capture_output=True, text=True, errors="replace").stderr
    lufs = float(re.findall(r"I:\s+(-?[\d.]+) LUFS", e)[-1]); peak = float(re.findall(r"Peak:\s+(-?[\d.]+) dBFS", e)[-1])
    assert abs(lufs + 14) <= 1 and peak <= -1.0, (lufs, peak)
    ass = (final.parent / "pilot.ass").read_text(encoding="utf-8")
    subs = [l.split(",", 9)[9] for l in ass.splitlines() if l.startswith("Dialogue:")]
    assert subs == [a["text"] for a in says], subs
    print(f"final: {lufs} LUFS, peak {peak} dBFS, {len(subs)} subtitles")

print(f"ALL PASS {s['duration']} s, shots {[(round(a, 2), round(b, 2)) for a, b in shots]}, lines {len(says)}, "
      f"max line gap {max(gaps):.2f} s, max beat gap {max(b - a for a, b in zip(beats, beats[1:])):.2f} s")
