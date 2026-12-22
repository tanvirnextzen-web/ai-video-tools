#!/usr/bin/env python3
"""Voice segments + SFX -> tan-dilei-ashe-voice.mp4, loudnorm -16 LUFS."""
import json, subprocess, glob
from pathlib import Path
D = Path(__file__).parent
SFX = Path.home() / "workspace/video-tools/cartoon/assets-library/sfx"
F = sorted(glob.glob(str(Path.home() / "workspace/browser_downloads/sess-871808117/*.wav")))
tl = json.loads((D / "voice-timeline-final.json").read_text())["lines"]
# thong each spoon stick, chain crash, tin spill, pile, needle, tail tag
sfx = [("ding.wav", 2.0, 0.5, 0.7), ("ding.wav", 13.4, 0.5, 0.7),
       ("ding.wav", 15.4, 0.5, 0.7), ("whoosh.wav", 30.2, 0.38, 0.6),
       ("bonk.wav", 31.15, 0.36, 0.9), ("thud.wav", 31.3, 0.59, 0.6),
       ("whoosh.wav", 37.6, 0.38, 0.6), ("crash.wav", 38.6, 1.2, 0.45),
       ("munch.wav", 39.6, 0.87, 0.7), ("ding.wav", 44.6, 0.5, 0.7),
       ("ding.wav", 45.6, 0.5, 0.7), ("boing.wav", 46.0, 1.2, 0.35),
       ("sparkle.wav", 59.2, 0.81, 0.6), ("ding.wav", 65.6, 0.5, 0.7),
       ("ding.wav", 68.6, 0.5, 0.5)]
inputs = F + [str(SFX / s[0]) for s in sfx]
cmd = ["ffmpeg", "-y", "-i", str(D / "tan-dilei-ashe-raw.mp4")]
for f in inputs: cmd += ["-i", f]
fc, labels = "", []
for i, t in enumerate(tl):
    fc += (f"[{t['file']+1}:a]atrim={t['src_start']}:{t['src_end']},asetpts=PTS-STARTPTS,"
           f"adelay={int(t['place']*1000)}|{int(t['place']*1000)}[a{i}];")
    labels.append(f"[a{i}]")
for j, (f, at, dur, vol) in enumerate(sfx):
    idx = len(F) + 1 + j
    fc += (f"[{idx}:a]atrim=0:{dur},asetpts=PTS-STARTPTS,volume={vol},"
           f"adelay={int(at*1000)}|{int(at*1000)}[s{j}];")
    labels.append(f"[s{j}]")
fc += "".join(labels) + f"amix=inputs={len(labels)}:normalize=0,apad,loudnorm=I=-16:TP=-1[aout]"
cmd += ["-filter_complex", fc, "-map", "0:v", "-map", "[aout]",
        "-c:v", "copy", "-c:a", "aac", "-t", "70", str(D / "tan-dilei-ashe-voice.mp4")]
r = subprocess.run(cmd, capture_output=True, text=True)
print(r.stderr[-400:]); print("voice", len(tl), "sfx", len(sfx), "rc", r.returncode)
