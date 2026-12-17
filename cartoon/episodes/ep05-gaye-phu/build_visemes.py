#!/usr/bin/env python3
"""Build viseme-timeline.json for Ep05 v3.

Inputs: Whisper (small, bn) word timestamps for the two AI Studio WAVs +
known script lines + segment placement from mix-voice-final.sh.
Bangla grapheme -> S2 mouth shape (A closed, B slight/teeth, C open,
D wide, E round-open, F puckered, G teeth-narrow, H tongue, X rest).
Amplitude envelope per segment downgrades openness on quiet frames and
drives speaker head-bob in the renderer.
"""
import json, math, subprocess, sys
from pathlib import Path

OUT = Path(__file__).resolve().parent
DL = Path.home() / "workspace/browser_downloads/sess-1362096149"
PUCHU_WAV = DL / "browser-download-20261217T164429.879913560Z-3-Generated_Audio_December_17__2026_-_10_44PM.wav"
ARIF_WAV = DL / "browser-download-20261217T164914.340494279Z-4-Generated_Audio_December_17__2026_-_10_49PM.wav"
WHISPER_DIR = Path("/tmp/ep05v3")

# (speaker, script, src_start, src_end, place_at)  -- from mix-voice-final.sh
SEGMENTS = [
    ("puchu", "আর একটু ফুঁ!", 0.22, 1.16, 0.4),
    ("puchu", "আমটা আমার চাই!", 1.45, 2.52, 3.4),
    ("arif", "গাছে উঠতে পারবি?", 0.0, 1.36, 5.1),
    ("puchu", "উঠবো কেন, উড়বো!", 2.89, 4.54, 6.7),
    ("arif", "তুই তো গায়ে ফুঁ দিয়ে বেড়াস!", 1.90, 3.45, 8.6),
    ("puchu", "ফুঁ দিলেই উড়বো?", 4.94, 6.02, 11.4),
    ("arif", "বেলুন হলি নাকি?", 3.67, 4.74, 18.6),
    ("puchu", "হাওয়া উল্টা কেন?", 6.46, 7.69, 27.6),
    ("arif", "আম তো পেলাম!", 5.15, 6.03, 44.3),
    ("puchu", "আমারটা কই?", 8.06, 8.94, 46.2),
    ("arif", "গায়ে ফুঁ দে!", 6.22, 7.05, 48.0),
    ("puchu", "সোজাসুজি বুঝলে কি আর পুচু হতাম?!", 9.46, 11.80, 49.6),
]

VOWEL = {"অ": "C", "আ": "D", "ই": "G", "ঈ": "G", "উ": "F", "ঊ": "F", "ঋ": "B",
         "এ": "B", "ঐ": "B", "ও": "E", "ঔ": "E"}
SIGN = {"া": "D", "ি": "G", "ী": "G", "ু": "F", "ূ": "F", "ৃ": "B",
        "ে": "B", "ৈ": "B", "ো": "E", "ৌ": "E"}
CONS = {}
for chars, v in [("পবম", "A"), ("ফভ", "F"), ("সশষচছজঝ", "G"), ("ল", "H"),
                 ("কখগঘঙহ", "C"), ("টঠডঢণতথদধনরড়ঢ়", "B"), ("যয়", "B"), ("ংঃ", "B")]:
    for c in chars:
        CONS[c] = v
HALANT = "্"
NASAL = "ঁ"


def word_tokens(word):
    """[(viseme, weight)] for one Bangla word."""
    w = word.strip("!?,।")
    toks, i, n = [], 0, len(w)
    while i < n:
        c = w[i]
        if c in VOWEL:
            toks.append((VOWEL[c], 1.25)); i += 1
        elif c in CONS:
            cluster = [c]; i += 1
            while i + 1 < n and w[i] == HALANT and w[i + 1] in CONS:
                cluster.append(w[i + 1]); i += 2
            sign = None
            if i < n and w[i] in SIGN:
                sign = w[i]; i += 1
            if i < n and w[i] == NASAL:
                i += 1
            # consonant articulation (bilabial closure kept), then vowel
            toks.append((CONS[cluster[0]], 0.55 if sign else 0.8))
            if len(cluster) > 1 and CONS[cluster[-1]] != CONS[cluster[0]]:
                toks.append((CONS[cluster[-1]], 0.45))
            if sign:
                toks.append((SIGN[sign], 1.15))
            elif i < n:  # inherent অ, non-final
                toks.append(("C", 0.55))
        else:
            i += 1
    return toks or [("B", 1.0)]


def envelope(wav):
    """RMS per 25ms, mono 16k float."""
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(wav), "-ac", "1",
                          "-ar", "16000", "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    import struct
    x = struct.unpack(f"<{len(raw)//4}f", raw)
    hop = 400
    return [math.sqrt(sum(v * v for v in x[i:i + hop]) / max(1, len(x[i:i + hop])))
            for i in range(0, len(x), hop)]


def whisper_words(wav):
    p = WHISPER_DIR / (wav.stem + ".json")
    if not p.exists():
        return [], "missing"
    d = json.loads(p.read_text())
    words = []
    for seg in d.get("segments", []):
        for w in seg.get("words", []):
            words.append((w["start"], w["end"], w["word"].strip()))
    return words, d.get("text", "").strip()


def main():
    env = {"puchu": envelope(PUCHU_WAV), "arif": envelope(ARIF_WAV)}
    wh = {}
    for spk, wav in [("puchu", PUCHU_WAV), ("arif", ARIF_WAV)]:
        wh[spk] = whisper_words(wav)
        print(spk, "whisper:", wh[spk][1][:120], "| words:", len(wh[spk][0]))

    lines = []
    for spk, script, s0, s1, place in SEGMENTS:
        script_words = [w.strip("!?,।") for w in script.split()]
        # whisper words whose midpoint falls in this silence-split segment
        ww = [w for w in wh[spk][0] if s0 - 0.30 <= (w[0] + w[1]) / 2 <= s1 + 0.30]
        intervals = [(max(s0, a), min(s1, b)) for a, b, _ in ww if min(s1, b) > max(s0, a)]
        if not intervals:
            intervals = [(s0, s1)]
            timing_src = "segment-proportional (no whisper words)"
        else:
            timing_src = f"whisper-warp ({len(ww)} whisper words -> {len(script_words)} script)"
        # time-warp: cumulative script token weight -> whisper speech intervals
        # (gaps between whisper words = pauses, mouth closes there)
        weights = [sum(wt for _, wt in word_tokens(w)) for w in script_words]
        total_w = sum(weights)
        total_t = sum(b - a for a, b in intervals)

        def warp(frac):
            target = frac * total_t
            for a, b in intervals:
                if target <= b - a:
                    return place + (a + target) - s0
                target -= b - a
            return place + (intervals[-1][1]) - s0

        spans, cum = [], 0.0
        for wt in weights:
            spans.append((warp(cum / total_w), warp((cum + wt) / total_w)))
            cum += wt
        # amplitude per 25ms over the placed segment, normalized
        e = env[spk][int(s0 / 0.025):int(s1 / 0.025)]
        peak = max(e) if e else 1.0
        amp = [round(min(1.0, v / peak), 3) for v in e]

        def amp_at(t_ep):
            k = int((t_ep - place) / 0.025)
            return amp[k] if 0 <= k < len(amp) else 0.0

        events = []  # [t_start, t_end, viseme], warped per token
        cum = 0.0
        for word in script_words:
            for vis, wt in word_tokens(word):
                events.append([round(warp(cum / total_w), 3),
                               round(warp((cum + wt) / total_w), 3), vis])
                cum += wt
        # quiet-frame openness downgrade (keep F puckered: ফুঁ/উ identity)
        for ev in events:
            a = amp_at((ev[0] + ev[1]) / 2)
            if a < 0.10 and ev[2] in "CDE":
                ev[2] = "B"
            elif a < 0.22 and ev[2] == "D":
                ev[2] = "C"
        # merge repeats + drop ultra-short (except bilabial A closures)
        merged = []
        for ev in events:
            if merged and merged[-1][2] == ev[2] and ev[0] - merged[-1][1] < 0.09:
                merged[-1][1] = ev[1]
            elif ev[1] - ev[0] < 0.045 and ev[2] != "A" and merged:
                merged[-1][1] = ev[1]
            else:
                merged.append(ev)
        lines.append({
            "speaker": spk, "script": script, "start": place,
            "end": round(place + (s1 - s0), 3), "timing": timing_src,
            "words": [{"w": w, "a": round(a, 3), "b": round(b, 3)}
                      for w, (a, b) in zip(script_words, spans)],
            "visemes": merged, "amp": amp, "amp_hop": 0.025,
        })
        print(f"{place:5.1f} {spk:5s} {script}  [{timing_src}] visemes={len(merged)} "
              + "".join(v for _, _, v in merged))
    out = {"lines": lines}
    (OUT / "viseme-timeline.json").write_text(json.dumps(out, ensure_ascii=False, indent=1))
    print("wrote viseme-timeline.json")


if __name__ == "__main__":
    main()
