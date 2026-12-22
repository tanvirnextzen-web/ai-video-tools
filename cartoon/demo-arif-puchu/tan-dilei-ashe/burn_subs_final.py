#!/usr/bin/env python3
"""Subtitle burn once, exact speech windows, PIL/raqm Bangla shaping, 1280x720."""
import json, subprocess, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
D = Path(__file__).parent
tl = json.loads((D / "voice-timeline-final.json").read_text())["lines"]
lines = sorted((t["place"], round(t["place"] + t["dur"], 3), t["script"]) for t in tl)
assert all(lines[i][1] <= lines[i + 1][0] + 0.01 for i in range(len(lines) - 1)), lines
font = ImageFont.truetype("/usr/share/fonts/truetype/noto/NotoSansBengali-Bold.ttf", 46,
                          layout_engine=ImageFont.Layout.RAQM)
for i, (a, b, t) in enumerate(lines):
    im = Image.new("RGBA", (1280, 110), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    w = d.textlength(t, font=font); x = (1280 - w) / 2; y = 28
    d.rounded_rectangle([x - 18, y - 8, x + w + 18, y + 62], 16, fill=(20, 16, 12, 205))
    d.text((x, y), t, font=font, fill="#fff7e0")
    im.save(D / f"subf-{i}.png")
src, out = sys.argv[1], sys.argv[2]
cmd = ["ffmpeg", "-y", "-i", src]
for i in range(len(lines)):
    cmd += ["-i", str(D / f"subf-{i}.png")]
fc, cur = "", "0:v"
for i, (a, b, t) in enumerate(lines):
    fc += f"[{cur}][{i+1}:v]overlay=0:600:enable='between(t,{a},{b})'[v{i}];"; cur = f"v{i}"
cmd += ["-filter_complex", fc.rstrip(";"), "-map", f"[{cur}]", "-map", "0:a?",
        "-c:v", "libx264", "-crf", "20", "-preset", "veryfast", "-c:a", "aac",
        "-t", "70", out]
r = subprocess.run(cmd, capture_output=True, text=True)
print(r.stderr[-400:]); print("subs", len(lines), "rc", r.returncode)
