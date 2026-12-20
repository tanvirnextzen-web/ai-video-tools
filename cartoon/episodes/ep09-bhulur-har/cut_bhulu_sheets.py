#!/usr/bin/env python3
"""Cut locked Bhulu S3 (expressions) + S2 (mouth kit) magenta sheets into assets."""
import os
import numpy as np
from PIL import Image, ImageFilter

ROOT = os.path.expanduser("~/workspace/video-tools/cartoon")
SRC = os.path.join(ROOT, "assets-library/candidates/gemini-art/bhulu")
EXPR = os.path.join(ROOT, "assets-library/expressions")
MOUTH = os.path.join(ROOT, "assets-library/mouths")


def key_magenta(img):
    a = np.asarray(img.convert("RGB")).astype(np.int32)
    r, g, b = a[:, :, 0], a[:, :, 1], a[:, :, 2]
    m = np.minimum(r, b) - g  # magenta-ness
    alpha = np.clip((90 - m) * 255 // 70, 0, 255).astype(np.uint8)
    out = np.dstack([a.astype(np.uint8), alpha])
    # despill edge pixels: pull r/b down toward g where semi-transparent
    edge = (alpha > 0) & (alpha < 255)
    for ch in (0, 2):
        out[:, :, ch] = np.where(edge, np.minimum(out[:, :, ch], (g + 45).clip(0, 255).astype(np.uint8)), out[:, :, ch])
    im = Image.fromarray(out, "RGBA")
    im.putalpha(im.split()[3].filter(ImageFilter.GaussianBlur(0.6)))
    return im


def trim(im, pad=6):
    bbox = im.split()[3].point(lambda v: 255 if v > 12 else 0).getbbox()
    if not bbox:
        return im
    x0, y0, x1, y1 = bbox
    return im.crop((max(0, x0 - pad), max(0, y0 - pad),
                    min(im.width, x1 + pad), min(im.height, y1 + pad)))


def cells(path, cols, rows):
    im = Image.open(path)
    W, H = im.size
    for r in range(rows):
        for c in range(cols):
            yield im.crop((c * W // cols, r * H // rows, (c + 1) * W // cols, (r + 1) * H // rows))


def main():
    os.makedirs(EXPR, exist_ok=True)
    os.makedirs(MOUTH, exist_ok=True)
    names = ["neutral", "happy", "angry", "shocked", "sad", "scared"]
    for name, cell in zip(names, cells(os.path.join(SRC, "bhulu-S3.jpg"), 3, 2)):
        out = trim(key_magenta(cell))
        out.save(os.path.join(EXPR, f"bhulu-s3-{name}.png"))
        print(f"bhulu-s3-{name}.png", out.size)
    # plain aliases like arif-sad.png convention
    for name in names:
        Image.open(os.path.join(EXPR, f"bhulu-s3-{name}.png")).save(
            os.path.join(EXPR, f"bhulu-{name}.png"))

    letters = list("ABCDEFGH") + ["X"]
    for letter, cell in zip(letters, cells(os.path.join(SRC, "bhulu-S2.jpg"), 3, 3)):
        keyed = key_magenta(cell)
        # full bust kept too (mouth anchor reference / fallback)
        trim(keyed).save(os.path.join(EXPR, f"bhulu-s2-{letter}.png"))
        # mouth-only patch: below nose (nose ~y330-390 in 682 cell), muzzle centre x
        cx = keyed.width // 2
        mouth = keyed.crop((cx - 118, 392, cx + 118, 500))
        # elliptical feather so muzzle patch blends over mouthless base
        mask = Image.new("L", mouth.size, 0)
        from PIL import ImageDraw
        ImageDraw.Draw(mask).ellipse((2, 2, mouth.width - 2, mouth.height - 2), fill=255)
        mask = mask.filter(ImageFilter.GaussianBlur(6))
        a = np.minimum(np.asarray(mouth.split()[3]), np.asarray(mask))
        mouth.putalpha(Image.fromarray(a))
        mouth.save(os.path.join(MOUTH, f"bhulu-s2-{letter}.png"))
        print(f"bhulu-s2-{letter}.png mouth", mouth.size)


if __name__ == "__main__":
    main()
