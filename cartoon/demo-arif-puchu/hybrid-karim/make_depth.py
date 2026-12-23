"""Depth map for bg-cha-dokan-new.png (1920x1080): 0 = far, 1 = near. NOT art, a camera aid:
the stage shader shifts each pixel by its depth when the camera moves (2.5D parallax) and blurs
by distance from the focus (depth of field). The locked background itself is never changed.

Coarse shapes measured on the background (coordinates below are on a 1600-wide view, x1.2):
sky and far village, the ground as a gradient (far at the horizon, near at the bottom), the
stall, its counter and benches, the trees left and right, the banana plant at the front right.
The map is blurred so the parallax stretches smoothly instead of tearing at the edges.
"""
import pathlib
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

D = pathlib.Path(__file__).resolve().parent
OUT = D / "public"
OUT.mkdir(exist_ok=True)
W, H = 1920, 1080
K = 1.2                       # measured on a 1600-wide view

y = np.arange(H)[:, None].repeat(W, 1).astype(np.float32)
HORIZON, BOTTOM = 470 * K, 900 * K
ground = np.where(y < HORIZON, 0.04, 0.15 + 0.75 * np.clip((y - HORIZON) / (BOTTOM - HORIZON), 0, 1) ** 1.2)
img = Image.fromarray((ground * 255).astype(np.uint8))
d = ImageDraw.Draw(img)


def shape(pts, depth):
    d.polygon([(x * K, yy * K) for x, yy in pts], fill=int(depth * 255))


# back to front
shape([(0, 0), (560, 0), (560, 120), (170, 300), (130, 520), (0, 520)], 0.30)            # left tree
shape([(1060, 0), (1600, 0), (1600, 700), (1150, 640), (1060, 300)], 0.36)                 # bamboo, mango tree
shape([(0, 450), (160, 450), (160, 760), (0, 760)], 0.52)                                   # left fence, bushes
shape([(85, 335), (280, 150), (940, 220), (1035, 318), (965, 330), (965, 600), (960, 790), (150, 790), (150, 340)], 0.50)  # stall
shape([(215, 575), (960, 570), (960, 800), (215, 800)], 0.60)                               # counter
shape([(100, 655), (360, 660), (360, 835), (100, 835)], 0.70)                               # left bench
shape([(520, 655), (960, 655), (960, 840), (520, 845)], 0.72)                               # front bench
shape([(1360, 640), (1600, 620), (1600, 900), (1340, 900)], 0.86)                           # banana plant
img = img.filter(ImageFilter.GaussianBlur(10))
img.save(OUT / "depth.png")
print("depth.png", img.size)
