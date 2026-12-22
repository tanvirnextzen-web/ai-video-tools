#!/usr/bin/env python3
"""Contact sheet at voiced-line midpoints (subtitle+speaker visible)."""
import json, subprocess, pathlib
from PIL import Image, ImageDraw
D = pathlib.Path(__file__).parent
tl = json.loads((D / "voice-timeline.json").read_text())["lines"]
times = [round(t["place"] + t["dur"] / 2, 2) for t in tl[:12]]
thumbs = []
for i, t in enumerate(times):
    f = D / f"cv2-{i}.png"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", str(t), "-i",
                    str(D / "hari-v2-final.mp4"), "-frames:v", "1", str(f)], check=True)
    im = Image.open(f).resize((240, 427))
    d = ImageDraw.Draw(im); d.rectangle([0, 0, 90, 26], fill=(0, 0, 0))
    d.text((6, 6), f"{t:.1f}s", fill=(255, 255, 0))
    thumbs.append(im)
sheet = Image.new("RGB", (240 * 4, 427 * 3), (20, 20, 20))
for i, im in enumerate(thumbs):
    sheet.paste(im, ((i % 4) * 240, (i // 4) * 427))
sheet.save(D / "contact-v2.jpg", quality=88)
print("contact-v2.jpg", times)
