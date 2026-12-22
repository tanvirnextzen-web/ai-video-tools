#!/usr/bin/env python3
"""Voice segments (voice-timeline-proof5) + CC0 SFX -> proof-v5-voice.mp4"""
import json, subprocess, glob
from pathlib import Path
D = Path(__file__).parent
SFX = Path.home() / "workspace/video-tools/cartoon/assets-library/sfx"
F = sorted(glob.glob(str(Path.home() / "workspace/browser_downloads/sess-2518359878/*.wav")))
tl = json.loads((D / "voice-timeline-proof5.json").read_text())["lines"]
sfx = [(SFX / "splash2.wav", 10.95, 0.41, 0.55),   # sidestep spill
       (SFX / "thud.wav", 12.45, 0.4, 0.5),        # Ma takes pot weight
       (SFX / "pop.wav", 16.55, 0.14, 0.9),        # drop on nose
       (SFX / "footsteps.wav", 4.1, 4.4, 0.10)]    # walk bed
inputs = F + [str(s[0]) for s in sfx]
cmd = ["ffmpeg", "-y", "-i", str(D / "proof-v5-raw.mp4")]
for f in inputs: cmd += ["-i", f]
fc, labels = "", []
for i, t in enumerate(tl):
    fc += (f"[{t['file']+1}:a]atrim={t['src_start']}:{t['src_end']},asetpts=PTS-STARTPTS,"
           f"adelay={int(t['place']*1000)}|{int(t['place']*1000)}[a{i}];")
    labels.append(f"[a{i}]")
for j, (f, at, dur, vol) in enumerate(sfx):
    idx = len(F) + 1 + j
    loop = ",aloop=loop=12:size=220500" if dur > 5 else ""
    fc += (f"[{idx}:a]atrim=0:{dur},asetpts=PTS-STARTPTS{loop},atrim=0:{dur},"
           f"volume={vol},adelay={int(at*1000)}|{int(at*1000)}[s{j}];")
    labels.append(f"[s{j}]")
fc += "".join(labels) + f"amix=inputs={len(labels)}:normalize=0,apad,loudnorm=I=-16:TP=-1[aout]"
cmd += ["-filter_complex", fc, "-map", "0:v", "-map", "[aout]",
        "-c:v", "copy", "-c:a", "aac", "-t", "18", str(D / "proof-v5-voice.mp4")]
r = subprocess.run(cmd, capture_output=True, text=True)
print(r.stderr[-400:]); print("voice", len(tl), "sfx", len(sfx))
