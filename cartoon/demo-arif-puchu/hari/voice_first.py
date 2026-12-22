#!/usr/bin/env python3
"""Voice-first merge: old cartoon pipeline (Ep05 build_visemes) -> animeStudio hari.

1. Whisper (small, bn, word timestamps) identifies each TTS file's lines.
2. Silence bursts = speech segments; merged to expected line count.
3. Bangla syllable visemes (imported from old build_visemes.word_tokens)
   warped onto whisper word intervals -> animeStudio say.cues.
4. Subtitle window = exact placed speech start/end.
Outputs: scene-v2.json, voice-timeline.json, mix_v2.py inputs (segments).
"""
import json, re, subprocess, sys, glob
from pathlib import Path

D = Path(__file__).parent
sys.path.insert(0, str(Path.home() / "workspace/video-tools/cartoon/episodes/ep05-gaye-phu"))
from build_visemes import word_tokens  # old pipeline Bangla grapheme->viseme

DL = sorted(glob.glob(str(Path.home() / "workspace/browser_downloads/sess-1919606950/*.wav")))
WH = Path("/tmp/hari-whisper")

# file index -> speaker, [(script line, scene beat)]  (requested TTS order)
EXPECTED = {
    0: ("puchu", [("ধরলাম তো!", 0.4), ("এক ফোঁটাও না!", 6.4), ("আস্তে, আস্তে!", 18.4),
                  ("ব্যালান্স ঠিক আছে!", 27.4), ("সব ঠিক আছে!", 42.4), ("পৌঁছে গেছি!", 48.4)]),
    1: ("arif", [("ইটটা সরাই!", 9.4), ("হয়ে গেছে!", 12.4), ("ধরে রেখেছি!", 36.4)]),
    2: ("rasel", [("দৌড়া, চ্যাম্প!", 15.4), ("হায়, ভিজে গেলাম!", 39.4)]),
    3: ("ma", [("বাহ, খুব সুন্দর।", 54.4), ("এক ফোঁটা বাকি।", 60.4), ("ধরলাম তো!", 69.4)]),
    4: ("karim", [("মা’র কাছে নিয়ে যা।", 3.4), ("পানি গেল কই?", 45.4), ("পানি শেষ?", 57.4)]),
}
# Ma TTS pauses inside lines (বাহ,|খুব সুন্দর) so smallest-gap merging mis-groups.
# Segments below from Whisper word timestamps: বাহ/খুব/সুন্দর 0.00-1.96,
# এক/ফোঁটা/বাকি 2.30-3.42, ধরলাম/তো 3.86-4.44, clipped to silence bursts.
SEG_OVERRIDE = {3: [[0.22, 1.90], [2.47, 3.42], [3.83, 4.61]]}
# scene say lines with NO voice file (Mitu never generated + Puchu cut-off line)
NO_VOICE = {(21.4, "mitu"), (24.4, "mitu"), (51.4, "mitu"), (63.4, "puchu")}


def bursts(wav):
    r = subprocess.run(["ffmpeg", "-i", wav, "-af", "silencedetect=noise=-35dB:d=0.18",
                        "-f", "null", "-"], capture_output=True, text=True)
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                "-of", "csv=p=0", wav], capture_output=True, text=True).stdout)
    sil, start = [], None
    for kind, t in re.findall(r"silence_(start|end): ([\d.]+)", r.stderr):
        if kind == "start":
            start = float(t)
        elif start is not None:
            sil.append((start, float(t))); start = None
    if start is not None:
        sil.append((start, dur))
    speech, cur = [], 0.0
    for a, b in sil:
        if a > cur + 0.03:
            speech.append([cur, a])
        cur = max(cur, b)
    if cur < dur - 0.03:
        speech.append([cur, dur])
    return speech


def merge_to(speech, n):
    speech = [s[:] for s in speech if s[1] - s[0] > 0.05]
    while len(speech) > n:
        gaps = [(speech[i + 1][0] - speech[i][1], i) for i in range(len(speech) - 1)]
        _, i = min(gaps)
        speech[i][1] = speech[i + 1][1]
        del speech[i + 1]
    return speech


def whisper(wav):
    p = WH / (Path(wav).stem + ".json")
    if not p.exists():
        return "", []
    d = json.loads(p.read_text())
    words = [(w["start"], w["end"], w["word"].strip())
             for seg in d.get("segments", []) for w in seg.get("words", [])]
    return d.get("text", "").strip(), words


def cues_for(script, s0, s1, place, ww):
    """Old build_visemes warp: script token weights -> whisper speech intervals."""
    script_words = [w.strip("!?,।") for w in script.split()]
    intervals = [(max(s0, a), min(s1, b)) for a, b, _ in ww if min(s1, b) > max(s0, a)]
    src = f"whisper-warp({len(ww)}w)"
    if not intervals:
        intervals, src = [(s0, s1)], "segment-proportional(no-whisper-words)"
    weights = [sum(wt for _, wt in word_tokens(w)) for w in script_words]
    total_w, total_t = sum(weights), sum(b - a for a, b in intervals)

    def warp(frac):
        target = frac * total_t
        for a, b in intervals:
            if target <= b - a:
                return (a + target) - s0
            target -= b - a
        return intervals[-1][1] - s0

    events, cum = [], 0.0
    for word in script_words:
        for vis, wt in word_tokens(word):
            events.append([round(warp(cum / total_w), 3), round(warp((cum + wt) / total_w), 3), vis])
            cum += wt
    merged = []
    for ev in events:
        if merged and merged[-1][2] == ev[2] and ev[0] - merged[-1][1] < 0.09:
            merged[-1][1] = ev[1]
        elif ev[1] - ev[0] < 0.045 and ev[2] != "A" and merged:
            merged[-1][1] = ev[1]
        else:
            merged.append(ev)
    cues = [{"start": a, "end": max(b, a + 0.04), "value": v} for a, b, v in merged]
    cues.append({"start": cues[-1]["end"], "end": round(cues[-1]["end"] + 0.1, 3), "value": "X"})
    return cues, src


def main():
    timeline = []
    for fi, wav in enumerate(DL):
        spk, lines = EXPECTED[fi]
        text, words = whisper(wav)
        segs = SEG_OVERRIDE.get(fi) or merge_to(bursts(wav), len(lines))
        print(f"file{fi} {spk}: whisper={text!r} words={len(words)} segs={[(round(a,2),round(b,2)) for a,b in segs]}")
        assert len(segs) == len(lines), (fi, segs, lines)
        for (script, beat), (s0, s1) in zip(lines, segs):
            ww = [w for w in words if s0 - 0.3 <= (w[0] + w[1]) / 2 <= s1 + 0.3]
            cues, src = cues_for(script, s0, s1, beat, ww)
            timeline.append({"speaker": spk, "script": script, "file": fi,
                             "src_start": round(s0, 3), "src_end": round(s1, 3),
                             "place": beat, "dur": round(s1 - s0, 3),
                             "whisper_words": [w[2] for w in ww], "timing": src, "cues": cues})
            print(f"  {beat:5.1f} {spk:6s} {script} src={s0:.2f}-{s1:.2f} [{src}] "
                  f"ww={[w[2] for w in ww]} vis={''.join(c['value'] for c in cues)}")
    timeline.sort(key=lambda x: x["place"])
    (D / "voice-timeline.json").write_text(json.dumps(
        {"lines": timeline, "no_voice_scene_lines": sorted(NO_VOICE)},
        ensure_ascii=False, indent=1))

    # scene-v2: say.cues + exact duration; talk clip trimmed to speech
    scene = json.loads((D / "scene.json").read_text())
    by_beat = {(t["place"], t["speaker"]): t for t in timeline}
    for e in scene["script"]:
        key = (e.get("at"), e.get("actor"))
        if e.get("action") == "say" and key in by_beat:
            t = by_beat[key]
            e["cues"] = t["cues"]
            e["duration"] = t["dur"]
        elif e.get("action") == "play" and e.get("clip") == "talk" and key in by_beat:
            e["duration"] = round(min(by_beat[key]["dur"], 2.0), 3)
        elif e.get("action") == "say" and key in NO_VOICE:
            # mouth from text timing only; flagged, no audio exists
            cues, _ = cues_for(e["text"], 0, e.get("duration", 2.2), e["at"], [])
            e["cues"] = cues
    (D / "scene-v2.json").write_text(json.dumps(scene, ensure_ascii=False, indent=1))
    print("wrote voice-timeline.json + scene-v2.json, lines", len(timeline))


if __name__ == "__main__":
    main()
