"""The pilot's voices -> voice-timeline.json (step 2): for each line, the part of its wav that is the
line, its speech intervals, its loudness envelope and its mouth cues.

    python voice_pilot.py      # then make_pilot.py (reads voice-timeline.json), mix_pilot.py

Speech = 10 ms frames louder than -38 dBFS, gaps under 0.12 s bridged, bursts under 0.05 s dropped.
The mouth cues are the text's sounds (tools/layers/bn_visemes.py) warped onto the speech intervals
and following the loudness (soft vowels barely open, silence closes the mouth).

TRIM: takes whose wav holds more than the line (a stray sound, a breath, a long tail) are cut to the
part that is the line. These cuts come from the waveform alone: Tanvir has to listen to them.
"""
import json, pathlib, re, subprocess, sys, wave
import numpy as np

D = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(D.parents[1] / "tools/layers"))
from bn_visemes import cues as bn_cues  # noqa: E402

# line id (= its wav in voices/): (speaker, text)
LINES = {
    "puchu_1": ("puchu", "টান দিলেই আসে!"),
    "karim_1": ("karim", "আরে! আমার চামচ!"),
    "puchu_2": ("puchu", "চিন্তা কইরো না। টান দিলেই আসে!"),
    "karim_2": ("karim", "একটা গেল..."),
    "karim_3": ("karim", "দুইটা গেল..."),
    "karim_4": ("karim", "তিনটা!"),
    "arif_1": ("arif", "পুচু, আমি ধরে রেখেছি।"),
}
# (start, end) s in the wav: the part kept. Waveform-only guesses, pending Tanvir's listen.
TRIM = {
    "karim_2": (0.0, 1.05),   # a 2 s silence and a breath-like tail at 3.0 s dropped
    "karim_4": (1.28, 2.19),  # three short clicks and a murmur before the word dropped
}
FLOOR_DB, BRIDGE, MIN_BURST, HOP = -38.0, 0.12, 0.05, 0.01
LINE_LUFS = -18.0          # every line brought to one loudness before the mix (the gain is stored)


def load(path):
    with wave.open(str(path)) as w:
        sr, ch = w.getframerate(), w.getnchannels()
        x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
    return (x.reshape(-1, ch).mean(1) if ch > 1 else x), sr


def envelope(x, sr):
    hop = int(sr * HOP)
    n = len(x) // hop
    return np.sqrt((x[:n * hop].reshape(n, hop) ** 2).mean(1) + 1e-12)


def bursts(env):
    on = 20 * np.log10(env) > FLOOR_DB
    out, start = [], None
    for i, v in enumerate(on):
        if v and start is None:
            start = i
        elif not v and start is not None:
            out.append([start * HOP, i * HOP]); start = None
    if start is not None:
        out.append([start * HOP, len(on) * HOP])
    merged = []
    for a, b in out:
        if merged and a - merged[-1][1] < BRIDGE:
            merged[-1][1] = b
        else:
            merged.append([a, b])
    return [[round(a, 3), round(b, 3)] for a, b in merged if b - a >= MIN_BURST]


def loudness(path, s0, s1):
    """Integrated loudness (LUFS) of [s0, s1] s of a wav (short lines: the gated value ebur128 gives)."""
    e = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(path), "-af", f"atrim={s0}:{s1},ebur128", "-f", "null", "-"],
                       capture_output=True, text=True, errors="replace").stderr
    return float(re.findall(r"I:\s+(-?[\d.]+) LUFS", e)[-1])


def line(lid):
    speaker, text = LINES[lid]
    x, sr = load(D / "voices" / f"{lid}.wav")
    env = envelope(x, sr)
    t0, t1 = TRIM.get(lid, (0.0, len(x) / sr))
    sp = [[max(a, t0), min(b, t1)] for a, b in bursts(env) if b > t0 and a < t1]
    s0, s1 = sp[0][0], sp[-1][1]
    i0, i1 = int(s0 / HOP), int(s1 / HOP)
    e = env[i0:i1]
    e = e / max(e.max(), 1e-9)
    energy = [(round(i * HOP, 3), round(float(v), 3)) for i, v in enumerate(e)]
    intervals = [(round(a - s0, 3), round(b - s0, 3)) for a, b in sp]
    dur = round(s1 - s0, 3)
    lufs = loudness(D / "voices" / f"{lid}.wav", s0, s1)
    return {"id": lid, "speaker": speaker, "text": text, "file": f"voices/{lid}.wav", "src_start": s0, "src_end": s1,
            "dur": dur, "intervals": intervals, "trimmed": lid in TRIM, "lufs": lufs, "gain_db": round(LINE_LUFS - lufs, 2),
            "cues": bn_cues(text, dur, intervals=intervals, energy=energy)}


def main():
    tl = [line(lid) for lid in LINES]
    (D / "voice-timeline.json").write_text(json.dumps({"lines": tl}, ensure_ascii=False, indent=1), encoding="utf-8")
    for t in tl:
        print(f"{t['id']:8s} {t['src_start']:.2f}-{t['src_end']:.2f} ({t['dur']:.2f} s) {len(t['intervals'])} bursts"
              f" {t['lufs']:.1f} LUFS (gain {t['gain_db']:+.1f} dB){'  TRIMMED' if t['trimmed'] else ''}  {''.join(c['value'] for c in t['cues'])}")


if __name__ == "__main__":
    main()
