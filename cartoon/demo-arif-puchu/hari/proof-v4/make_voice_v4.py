#!/usr/bin/env python3
"""Voice-first integration proof v4: fresh TTS sess-2518359878, Whisper small
bn word timestamps verified line identity/order phonetically (Devanagari):
Puchu ধরলাম তো/আস্তে আস্তে পড়ে যাবে, Arif পুচু আমি ধরে রেখেছি/তুমি আস্তে হাঁটো,
Mitu (Leda candidate) ডান দিকে মাথা নিচু, Ma বাহ খুব সুন্দর/এক ফোঁটা বাকি/ধরলাম তো.
Segments = silence bursts; cues = old build_visemes warp (voice_first.cues_for).
Proof extended 16->18s so Ma payoff line fits after drop."""
import json, sys, glob
from pathlib import Path
D = Path(__file__).parent; H = D.parent
sys.path.insert(0, str(H))
from voice_first import cues_for
FILES = sorted(glob.glob(str(Path.home() / "workspace/browser_downloads/sess-2518359878/*.wav")))
WH = Path("/tmp/proof4-whisper")
# (file, speaker, script, src_start, src_end, place)
LINES = [
    (0, "puchu", "ধরলাম তো!", 0.0, 1.444, 1.1),
    (0, "puchu", "আস্তে, আস্তে... পড়ে যাবে!", 1.765, 4.05, 4.7),
    (1, "arif", "পুচু, আমি ধরে রেখেছি।", 0.0, 1.887, 7.1),
    (1, "arif", "তুমি আস্তে হাঁটো।", 2.68, 3.63, 9.05),
    (2, "mitu", "ডান দিকে! মাথা নিচু!", 0.167, 1.47, 10.05),
    (3, "ma", "বাহ, খুব সুন্দর।", 0.0, 1.457, 12.4),
    (3, "ma", "এক ফোঁটা বাকি।", 2.007, 4.044, 13.95),
    (3, "ma", "ধরলাম তো!", 4.661, 5.503, 16.6),
]
timeline = []
for fi, spk, script, s0, s1, place in LINES:
    d = json.loads((WH / (Path(FILES[fi]).stem + ".json")).read_text())
    ww = [(w["start"], w["end"], w["word"].strip())
          for seg in d["segments"] for w in seg.get("words", [])
          if s0 - 0.3 <= (w["start"] + w["end"]) / 2 <= s1 + 0.3]
    cues, src = cues_for(script, s0, s1, place, ww)
    timeline.append({"speaker": spk, "script": script, "file": fi,
                     "src_start": s0, "src_end": s1, "place": place,
                     "dur": round(s1 - s0, 3), "whisper_words": [w[2] for w in ww],
                     "timing": src, "cues": cues})
    print(place, spk, script, ww, "".join(c["value"] for c in cues))
(D / "voice-timeline-proof4.json").write_text(json.dumps(
    {"lines": timeline, "mitu_voice": "Leda candidate, lock pending Tanvir listen"},
    ensure_ascii=False, indent=1))

s = json.loads((D / "scene-proof-v4.json").read_text())
s["duration"] = 18
# drop payoff shift to 16.0-16.55, tilt before Ma final line
tr = s["tracks"]
tr["props.pot.rotation"] = [k for k in tr["props.pot.rotation"] if k[0] <= 12.2] + \
    [[14.0, 0], [15.4, -10], [16.1, -24], [16.6, -28], [17.3, -8], [18, 0]]
for ch, t0 in (("props.lastdrop.x", None), ("props.lastdrop.y", None)):
    tr[ch] = [[0, tr[ch][0][1]]] + [[round(k[0] + 1.1, 3), k[1]] for k in tr[ch][1:-1]] + [[18, tr[ch][-1][1]]]
tr["props.lastdrop.opacity"] = [[0, 0], [15.99, 0], [16.0, 1], [16.55, 1], [16.6, 0], [18, 0]]
tr["props.nosemark.opacity"] = [[0, 0], [16.55, 0], [16.62, 1], [18, 1]]
script = [e for e in s["script"] if e["action"] != "say"
          and not (e["action"] == "play" and e.get("clip") == "talk")]
for e in script:
    if e["action"] == "fx": e["at"] = 16.55
    if e["action"] == "pose" and e["at"] > 15: e["at"] = 16.55
    if e["action"] == "play" and e.get("actor") == "ma": e["duration"] = 6.0
for t in timeline:
    script.append({"at": t["place"], "actor": t["speaker"], "action": "say",
                   "text": t["script"], "duration": t["dur"], "bubble": False,
                   "cues": t["cues"]})
    script.append({"at": t["place"], "actor": t["speaker"], "action": "play",
                   "clip": "talk", "duration": round(min(t["dur"], 2.2), 3), "layer": 1})
s["script"] = sorted(script, key=lambda e: e["at"])
(D / "scene-proof-v4.json").write_text(json.dumps(s, ensure_ascii=False))
print("scene updated dur18 says", len(timeline))
