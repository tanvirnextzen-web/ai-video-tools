#!/usr/bin/env python3
"""Voice-first mux: exact segments from voice-timeline.json onto hari-v2-raw."""
import json, subprocess, glob
from pathlib import Path
D = Path(__file__).parent
F = sorted(glob.glob(str(Path.home() / "workspace/browser_downloads/sess-1919606950/*.wav")))
tl = json.loads((D / "voice-timeline.json").read_text())["lines"]
cmd = ["ffmpeg", "-y", "-i", str(D / "hari-v2-raw.mp4")]
for f in F:
    cmd += ["-i", f]
fc, labels = "", []
for i, t in enumerate(tl):
    fc += (f"[{t['file']+1}:a]atrim={t['src_start']}:{t['src_end']},asetpts=PTS-STARTPTS,"
           f"adelay={int(t['place']*1000)}|{int(t['place']*1000)}[a{i}];")
    labels.append(f"[a{i}]")
fc += "".join(labels) + f"amix=inputs={len(tl)}:normalize=0,apad,loudnorm=I=-16:TP=-1[aout]"
cmd += ["-filter_complex", fc, "-map", "0:v", "-map", "[aout]",
        "-c:v", "copy", "-c:a", "aac", "-t", "72", str(D / "hari-v2-voice.mp4")]
r = subprocess.run(cmd, capture_output=True, text=True)
print(r.stderr[-500:]); print("segments", len(tl))
