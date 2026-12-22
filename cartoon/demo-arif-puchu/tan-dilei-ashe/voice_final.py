#!/usr/bin/env python3
"""Voice-first final: Whisper small bn word timestamps verify mapping,
split each TTS file into script lines by word count, Bangla syllable
viseme warp (old Ep05 build_visemes) -> say.cues, subtitle = exact speech.
Adds say events + contact shadows to approved storyboard-yt scene."""
import json, glob, sys
from pathlib import Path
D = Path(__file__).parent
sys.path.insert(0, str(Path.home() / "workspace/video-tools/cartoon/episodes/ep05-gaye-phu"))
sys.path.insert(0, str(D.parent / "hari"))
from voice_first import cues_for, bursts, merge_to  # reuse proven pipeline

DL = sorted(glob.glob(str(Path.home() / "workspace/browser_downloads/sess-871808117/*.wav")))
WH = Path("/tmp/tan-whisper")
# file -> speaker, [(line, place)]  placements vs approved storyboard beats
EXPECTED = {
 0: ("puchu", [("টান দিলেই আসে!", 2.05), ("চিন্তা কইরো না। টান দিলেই আসে!", 10.15),
               ("সুই আসতেছে! আসতেছে!", 18.0), ("সব... আসছে...", 51.0),
               ("টান দিলেই আসে!", 66.4)]),
 1: ("arif", [("এদিকে ধরো, সুই এদিকে।", 26.9)]),
 2: ("ma", [("পুচু, আমার সুইটা হারাইছে। খুঁজে দে তো।", 6.85),
            ("পাইছি! এই তো আমার সুই!", 58.9)]),
 3: ("karim", [("আরে! আমার চামচ!", 3.55), ("একটা গেল...", 12.8), ("দুইটা গেল...", 14.1),
               ("তিনটা!", 15.35), ("আমার বিস্কুটও গেল!", 40.3),
               ("এক, দুই, তিন, চার...", 60.9), ("পাঁচ নম্বরটা কই?", 64.8)]),
 4: ("rasel", [("আমি দেখাই কেমনে করে!", 36.9)]),
}

def whisper_words(wav):
    p = WH / (Path(wav).stem + ".json")
    if not p.exists():
        return "", []
    d = json.loads(p.read_text())
    words = [(w["start"], w["end"], w["word"].strip())
             for seg in d.get("segments", []) for w in seg.get("words", [])]
    return d.get("text", "").strip(), words

def split_by_words(words, lines, wav):
    """Segment boundaries from whisper word timestamps by script word count."""
    counts = [len(l.replace("...", " ").split()) for l, _ in lines]
    if len(words) < sum(counts) * 0.6:
        return None
    # scale counts to actual whisper word count
    total, segs, idx = sum(counts), [], 0
    for i, c in enumerate(counts):
        n = max(1, round(c / total * len(words))) if i < len(counts) - 1 else len(words) - idx
        chunk = words[idx:idx + n]; idx += n
        if not chunk:
            return None
        segs.append([max(0.0, chunk[0][0] - 0.05), chunk[-1][1] + 0.08])
    return segs

def main():
    timeline = []
    for fi, wav in enumerate(DL):
        spk, lines = EXPECTED[fi]
        text, words = whisper_words(wav)
        # manual boundaries from whisper word timestamps (tiny model garbles
        # Bangla script but word timing/phonetics verified line order)
        OVERRIDE = {0: [[0, 1.34], [1.44, 4.02], [4.22, 5.9], [6.04, 7.6], [7.94, 9.02]],
                    2: [[0, 3.12], [4.0, 5.18]],
                    3: [[0, 3.12], [3.84, 5.08], [5.38, 6.58], [7.14, 7.7],
                        [8.8, 10.72], [11.2, 14.92], [15.88, 16.76]],
                    4: [[0, 2.26]]}
        segs = OVERRIDE.get(fi) or split_by_words(words, lines, wav)
        method = "whisper-override" if fi in OVERRIDE else "whisper-words"
        if segs is None:
            segs = merge_to(bursts(wav), len(lines)); method = "silence-merge"
        print(f"file{fi} {spk}: whisper={text!r} words={len(words)} via={method} "
              f"segs={[(round(a,2),round(b,2)) for a,b in segs]}")
        assert len(segs) == len(lines), (fi, segs, lines)
        for (script, beat), (s0, s1) in zip(lines, segs):
            ww = [w for w in words if s0 - 0.3 <= (w[0] + w[1]) / 2 <= s1 + 0.3]
            cues, src = cues_for(script, s0, s1, beat, ww)
            timeline.append({"speaker": spk, "script": script, "file": fi,
                             "src_start": round(s0, 3), "src_end": round(s1, 3),
                             "place": beat, "dur": round(s1 - s0, 3),
                             "whisper_words": [w[2] for w in ww], "timing": src, "cues": cues})
            print(f"  {beat:5.1f} {spk:6s} {script} src={s0:.2f}-{s1:.2f} dur={s1-s0:.2f} [{src}]")
    timeline.sort(key=lambda x: x["place"])
    for a, b in zip(timeline, timeline[1:]):
        assert a["place"] + a["dur"] <= b["place"] + 0.05, (a, b)
    (D / "voice-timeline-final.json").write_text(json.dumps(
        {"lines": timeline}, ensure_ascii=False, indent=1))

    scene = json.loads((D / "scene-storyboard-yt.json").read_text())
    scene["characters"] = {k: v.replace("../../hari/", "../hari/")
                           for k, v in scene["characters"].items()}
    # contact shadows following actor x (initial + walkTo linear)
    pos = {a["id"]: [(0, a["x"])] for a in scene["actors"]}
    cur = {a["id"]: a["x"] for a in scene["actors"]}
    for e in sorted(scene["script"], key=lambda e: e["at"]):
        if e.get("action") == "walkTo":
            pos[e["actor"]].append((e["at"], cur[e["actor"]]))
            cur[e["actor"]] = e["x"]
            pos[e["actor"]].append((e["at"] + e.get("duration", 1), e["x"]))
    for a in scene["actors"]:
        pts = pos[a["id"]] + [(70, cur[a["id"]])]
        rx = 88 if a["id"] in ("puchu", "bhulu") else 60
        scene["props"].append({"id": f"shadow_{a['id']}", "x": a["x"], "y": 626, "z": -34,
            "art": f"<g><ellipse rx='{rx}' ry='11' fill='#000' opacity='.24'/></g>"})
        scene["tracks"][f"props.shadow_{a['id']}.x"] = [[t, v] for t, v in pts]
    # say events (speaker mouth only via cues; bubble off, subtitle burned later)
    for t in timeline:
        scene["script"].append({"at": t["place"], "actor": t["speaker"], "action": "say",
                                "text": t["script"], "duration": t["dur"],
                                "bubble": False, "cues": t["cues"]})
    for e in scene["script"]:
        if e.get("actor") == "ma" and e.get("action") == "walkTo" and e["at"] == 6:
            e["at"] = 10.1
        if e.get("action") == "reach" and e.get("actor") == "arif":
            e["at"] = 26.2
        if e.get("action") == "reach" and e.get("actor") == "rasel":
            e["at"] = 36.8
        if e.get("actor") == "puchu" and e.get("action") == "walkTo" and e["at"] == 64:
            e["duration"] = 1.6
    # release grips when magnet leaves hand; listener reactions (cause: watching)
    scene["script"] += [
        {"at": 31.2, "actor": "arif", "action": "reach", "chain": "handF", "target": None, "duration": 0.4},
        {"at": 42.2, "actor": "rasel", "action": "reach", "chain": "handF", "target": None, "duration": 0.4},
        {"at": 30.0, "actor": "puchu", "action": "pose", "control": "emotion", "value": "curious", "duration": 0.2},
        {"at": 34.0, "actor": "puchu", "action": "pose", "control": "emotion", "value": "surprised", "duration": 0.2},
        {"at": 39.0, "actor": "puchu", "action": "pose", "control": "emotion", "value": "curious", "duration": 0.2},
        {"at": 46.0, "actor": "karim", "action": "pose", "control": "emotion", "value": "surprised", "duration": 0.2},
        {"at": 52.0, "actor": "karim", "action": "pose", "control": "emotion", "value": "angry", "duration": 0.2},
        {"at": 55.0, "actor": "puchu", "action": "pose", "control": "emotion", "value": "determined", "duration": 0.2},
    ]
    scene["script"].sort(key=lambda e: e["at"])
    (D / "scene-final.json").write_text(json.dumps(scene, ensure_ascii=False))
    print("wrote voice-timeline-final.json + scene-final.json, lines", len(timeline))

if __name__ == "__main__":
    main()
