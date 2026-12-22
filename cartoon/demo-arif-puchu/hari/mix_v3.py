#!/usr/bin/env python3
"""Voice (exact voice-timeline segments) + CC0 library SFX on physical actions.
SFX: splash2.wav (Robo9418 CC0) spills, pop.wav (AlaskaRobotics CC0) last drop,
thud.wav (OOF9? DullThud CC0) brick/set-down, footsteps.wav (TILE_SFX CC0) low bed
under Puchu walk. Source rows: video-tools/cartoon/assets-library/sfx/SOURCES.md.
No fake voice for Mitu x3 + Puchu 63.4 (never generated) — silence kept."""
import json, subprocess, glob
from pathlib import Path
D = Path(__file__).parent
SFX = Path.home() / "workspace/video-tools/cartoon/assets-library/sfx"
F = sorted(glob.glob(str(Path.home() / "workspace/browser_downloads/sess-1919606950/*.wav")))
tl = json.loads((D / "voice-timeline.json").read_text())["lines"]
# (file, at, dur, volume)
sfx = [(SFX/"splash2.wav", t+0.15, 0.41, 0.55) for t in (7,13,19,25,34,40)]
sfx += [(SFX/"thud.wav", 12.35, 0.4, 0.7),          # brick lands
        (SFX/"thud.wav", 55.2, 0.4, 0.5),           # pot set on step
        (SFX/"pop.wav", 66.5, 0.14, 0.9),           # last drop on nose
        (SFX/"footsteps.wav", 6.0, 45.0, 0.10)]     # walk bed, ducked low
inputs = F + [str(s[0]) for s in sfx]
cmd = ["ffmpeg", "-y", "-i", str(D / "hari-v3-raw.mp4")]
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
        "-c:v", "copy", "-c:a", "aac", "-t", "72", str(D / "hari-v3-voice.mp4")]
r = subprocess.run(cmd, capture_output=True, text=True)
print(r.stderr[-400:]); print("voice", len(tl), "sfx", len(sfx))
