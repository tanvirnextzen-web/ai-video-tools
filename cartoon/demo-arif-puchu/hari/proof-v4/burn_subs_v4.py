#!/usr/bin/env python3
"""Subtitle burn with EXACT speech windows from voice-timeline.json.
Voiced lines: place..place+dur. No-voice scene lines keep scene window (flagged)."""
import json, subprocess, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
D = Path(__file__).parent
tl = json.loads((D / "voice-timeline-proof4.json").read_text())["lines"]
scene = json.loads((D / "scene-proof-v4.json").read_text())
voiced = {(t["place"], t["speaker"]): t for t in tl}
lines = []
for e in scene["script"]:
    if e.get("action") != "say":
        continue
    t = voiced.get((e["at"], e["actor"]))
    if t:
        lines.append((t["place"], round(t["place"] + t["dur"], 3), e["text"]))
    else:
        lines.append((e["at"], e["at"] + e.get("duration", 2.2), e["text"] + ""))
lines.sort()
assert all(lines[i][1] <= lines[i + 1][0] + 0.01 for i in range(len(lines) - 1)), lines
font = ImageFont.truetype("/usr/share/fonts/truetype/noto/NotoSansBengali-Bold.ttf", 44)
for i, (a, b, t) in enumerate(lines):
    im = Image.new("RGBA", (720, 140), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    w = d.textlength(t, font=font); x = (720 - w) / 2; y = 70
    d.rounded_rectangle([x - 16, y - 6, x + w + 16, y + 58], 14, fill=(20, 16, 12, 205))
    d.text((x, y), t, font=font, fill="#fff7e0")
    im.save(D / f"subv4-{i}.png")
src, out = sys.argv[1], sys.argv[2]
cmd = ["ffmpeg", "-y", "-i", src]
for i in range(len(lines)):
    cmd += ["-i", str(D / f"subv4-{i}.png")]
fc, cur = "", "0:v"
for i, (a, b, t) in enumerate(lines):
    fc += f"[{cur}][{i+1}:v]overlay=0:1140:enable='between(t,{a},{b})'[v{i}];"; cur = f"v{i}"
cmd += ["-filter_complex", fc.rstrip(";"), "-map", f"[{cur}]", "-map", "0:a?",
        "-c:v", "libx264", "-crf", "20", "-preset", "veryfast", "-c:a", "aac", "-shortest", out]
r = subprocess.run(cmd, capture_output=True, text=True)
print(r.stderr[-500:]); print("subs", len(lines), lines)
