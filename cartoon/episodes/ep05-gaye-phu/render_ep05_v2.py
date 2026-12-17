#!/usr/bin/env python3
"""Ep05 v2 — গায়ে ফুঁ দিলো পুচু?! continuous-motion remake (v1 untouched).

720x1280 24fps 54s PIL compositor. Changes vs v1 (Tanvir: static 30/100):
- Idle life on BOTH chars every beat: breathing squash, weight-shift sway with
  lagged counter-rotation, bob, blink on idle poses, expression swaps.
- S5 walk/run cycle frames for entries, pacing, scrambling slide, follow steps;
  puchu-jump-s5 for hops/flight.
- Anticipation crouch -> stretch -> overshoot -> landing squash on hops, roll,
  basket landing, flight launch, mango falls/bonks.
- Ambient always: falling leaves, birds crossing, foreground grass sway,
  parallax fg leaves, wind particles, dust puffs, speed lines, motion trails.
- Camera slow push-in per beat (crop+scale on scene layer; subtitle unzoomed).
- Props shaded + animated: swinging mangoes, panning table fan w/ blur disc,
  flapping banana leaf w/ lag, hand-fan ghost blur, wobbling basket.
Voice still pending (AI Studio browser) — subtitle + SFX/BGM only, no fake TTS.
Outputs: video-only-v2.mp4, thumbnail-v2.png, contact-sheet-v2.png
"""
import math, subprocess, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent
W, H, FPS, DUR = 720, 1280, 24, 54.0
FONT = "/usr/share/fonts/truetype/noto/NotoSansBengali-Bold.ttf"
FONT_R = "/usr/share/fonts/truetype/noto/NotoSansBengali-Regular.ttf"
GROUND = 1035

def font(sz, bold=True): return ImageFont.truetype(FONT if bold else FONT_R, sz)
def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def seg(t, a, b): return clamp((t - a) / (b - a)) if b > a else 1.0
def ease_out(x): return 1 - (1 - x) ** 3
def ease_in(x): return x * x
def ease_inout(x): return x * x * (3 - 2 * x)
def back_out(x, s=1.9): return 1 + (s + 1) * (x - 1) ** 3 + s * (x - 1) ** 2
def lerp(a, b, x): return a + (b - a) * x
def bounce(x): return abs(math.sin(x * math.pi * 2.2)) * (1 - x) ** 1.5
def pulse(t, a, b):  # 0->1->0 bump inside [a,b]
    return math.sin(seg(t, a, b) * math.pi) if a <= t <= b else 0.0

# ---------------- assets ----------------
def load(p): return Image.open(ROOT / p).convert("RGBA")

def despill(img):
    """Kill magenta key fringe on S5 sprites (transparent px carry magenta RGB)."""
    a = np.asarray(img).astype(np.int16)
    r, g, b, al = a[..., 0], a[..., 1], a[..., 2], a[..., 3]
    magenta = (r > 140) & (b > 140) & (g < 130) & (r - g > 60) & (b - g > 60)
    a[..., 3] = np.where(magenta, 0, al)
    # semi-transparent edge px: pull colour toward green channel to de-fringe
    edge = (al > 0) & (al < 250) & magenta
    a[..., 0] = np.where(edge, g, r); a[..., 2] = np.where(edge, g, b)
    return Image.fromarray(a.astype(np.uint8), "RGBA")

BG_BIG = load("assets-library/backgrounds/bg-uthan-new.png").resize((2276, 1280), Image.LANCZOS)
LOGO = load("branding/logo.webp").crop((480, 110, 1620, 1080))
_m = Image.new("L", LOGO.size, 0)
ImageDraw.Draw(_m).ellipse([6, 6, LOGO.width - 6, LOGO.height - 6], fill=255)
LOGO.putalpha(_m)
BASKET = load("assets-library/props/prop-kolshi-basket.png")
EXPR = {n: load(f"assets-library/expressions/{n}.png") for n in
        ["arif-idle", "arif-laughing", "arif-shocked", "arif-confused",
         "puchu-idle", "puchu-happy", "puchu-laughing", "puchu-confused",
         "puchu-angry", "puchu-wave"]}
BLINK = {"arif": load("assets-library/expressions/arif-blink.png"),
         "puchu": load("assets-library/expressions/puchu-blink.png")}
ARIF_WALK = [despill(load(f"assets-library/characters/arif-walk-s5-{i}.png")) for i in range(1, 9)]
PUCHU_WALK = [despill(load(f"assets-library/characters/puchu-walk-s5-{i}.png")) for i in range(1, 5)]
PUCHU_RUN = [despill(load(f"assets-library/characters/puchu-run-s5-{i}.png")) for i in range(1, 5)]
PUCHU_JUMP = despill(load("assets-library/characters/puchu-jump-s5.png"))
PUCHU_SIT = despill(load("assets-library/characters/puchu-sit-s5.png"))

_cache = {}
def scaled(img, h, w=None):
    h = max(2, int(round(h / 2) * 2))
    if w is None: w = max(2, round(img.width * h / img.height))
    w = max(2, int(round(w / 2) * 2))
    key = (id(img), w, h)
    if key not in _cache:
        if len(_cache) > 900: _cache.clear()
        _cache[key] = img.resize((w, h), Image.LANCZOS)
    return _cache[key]

def ghost(img, alpha_frac):
    im = img.copy()
    im.putalpha(im.getchannel("A").point(lambda v: int(v * alpha_frac)))
    return im

def shadow(d, cx, gy, w, alpha=110):
    d.ellipse([cx - w / 2, gy - 13, cx + w / 2, gy + 13], fill=(70, 45, 20, int(alpha * .38)))
    d.ellipse([cx - w / 3, gy - 9, cx + w / 3, gy + 9], fill=(60, 38, 16, int(alpha * .42)))

def paste_char(frame, img, cx, bottom, h, rot=0.0, sx=1.0, sy=1.0, flip=False,
               blink=None, t=0.0, phase=0.0, idle=1.0, bob=0.0, alpha=1.0):
    """Bottom-center anchor + always-on idle: breathing, weight shift, lag rot."""
    br = math.sin(t * 2.8 + phase)
    sy *= 1 + 0.016 * br * idle
    sx *= 1 - 0.011 * br * idle
    sway_x = math.sin(t * 1.7 + phase) * 5.0 * idle
    lag_rot = math.sin(t * 1.7 + phase - 0.7) * 1.7 * idle   # secondary lag
    bob_y = math.sin(t * 2.6 + phase) * bob
    hh = h * sy
    ww = img.width * (h / img.height) * sx
    im = scaled(img, hh, ww)
    if flip: im = im.transpose(Image.FLIP_LEFT_RIGHT)
    if blink is not None and (t + phase) % 3.4 < 0.17:       # ~4f blink / 3.4s
        bl = scaled(blink, im.height, im.width)
        if flip: bl = bl.transpose(Image.FLIP_LEFT_RIGHT)
        im = im.copy(); im.alpha_composite(bl, (0, 0))
    r = rot + lag_rot
    if abs(r) > 0.05:
        im = im.rotate(r, resample=Image.BICUBIC, expand=True)
    if alpha < 1.0: im = ghost(im, alpha)
    frame.alpha_composite(im, (int(cx + sway_x - im.width / 2), int(bottom + bob_y - im.height)))
    return im.width

def cycle(frames, t, rate):  # rate = frames/sec of cycle
    return frames[int(t * rate) % len(frames)]

# ---------------- ambient layers ----------------
def falling_leaves_ambient(d, t, n=13, wind=0.0):
    for i in range(n):
        seed = i * 137.5
        speed = 46 + (i % 5) * 13
        yy = ((seed + t * speed) % 1420) - 90
        xx = (seed * 3.1 % 760) - 20 + math.sin(t * 1.4 + i * 1.9) * 34 + wind * (yy / 1280) * 120
        fl = math.sin(t * 3.1 + i * 2.3)               # flutter: width oscillates
        rw, rh = 7 + abs(fl) * 13, 5 + (i % 3) * 2
        col = [(96, 172, 66), (76, 150, 58), (124, 188, 74), (168, 188, 70)][i % 4]
        d.ellipse([xx - rw, yy - rh, xx + rw, yy + rh], fill=col + (205,),
                  outline=(48, 104, 40, 180), width=2)
        d.line([xx - rw, yy, xx + rw, yy], fill=(52, 112, 44, 190), width=2)

def birds(d, t):
    for flock, t0 in enumerate([1.2, 12.5, 24.0, 35.5, 47.0]):
        lt = t - t0
        if 0 <= lt < 7.5:
            for i in range(3):
                x = -70 + lt * 118 - i * 62
                y = 128 + flock * 26 + i * 34 + math.sin(t * 2.2 + i * 2) * 9
                flap = math.sin(t * 11 + i * 1.7) * 13
                d.arc([x - 30, y - 16 - flap, x, y + 10], 200, 335, fill=(52, 62, 78, 235), width=5)
                d.arc([x, y - 16 - flap, x + 30, y + 10], 205, 340, fill=(52, 62, 78, 235), width=5)
                d.ellipse([x - 6, y - 5, x + 8, y + 6], fill=(52, 62, 78, 235))

def wind_particles(d, t, strength=1.0, y0=240, y1=1020):
    n = int(16 * strength)
    for i in range(n):
        speed = 190 + (i % 4) * 70
        x = ((i * 211.0 + t * speed * strength) % 860) - 70
        y = y0 + ((i * 173.0) % max(60, y1 - y0)) + math.sin(t * 3 + i) * 12
        ln = 26 + (i % 3) * 16
        d.line([x, y, x + ln, y - 3], fill=(255, 255, 255, 120), width=3)

def foreground_grass(d, t):
    for i in range(46):
        x = i * 16.5 - 6
        hgt = 34 + (i % 5) * 11
        sway = math.sin(t * 2.1 + i * 0.55) * 9
        col = [(58, 138, 52), (74, 158, 60), (46, 120, 46)][i % 3]
        d.polygon([(x - 6, 1280), (x + sway, 1280 - hgt), (x + 7, 1280)], fill=col + (235,))
    for i in range(9):  # tufts at ground line, sides
        x = 20 + i * 82
        sway = math.sin(t * 2.4 + i) * 6
        for k in (-1, 0, 1):
            d.line([x + k * 7, GROUND + 26, x + k * 11 + sway, GROUND - 8 - (i % 3) * 7],
                   fill=(66, 148, 56, 165), width=4)

_FG_LEAF = None
def parallax_fg(frame, t, cam_drift):
    global _FG_LEAF
    if _FG_LEAF is None:
        spr = Image.new("RGBA", (300, 220), (0, 0, 0, 0)); sd = ImageDraw.Draw(spr)
        for i in range(9):
            x, y = 30 + (i % 3) * 95, 26 + (i // 3) * 66
            sd.ellipse([x - 62, y - 34, x + 62, y + 34], fill=(52, 128, 48, 215))
            sd.ellipse([x - 40, y - 24, x + 30, y + 8], fill=(84, 164, 64, 200))
        _FG_LEAF = spr.filter(ImageFilter.GaussianBlur(3))
    sway = math.sin(t * 1.3) * 10 - cam_drift * 1.6
    frame.alpha_composite(_FG_LEAF, (int(-118 + sway), -64 + int(math.sin(t * 1.7) * 6)))
    frame.alpha_composite(_FG_LEAF.transpose(Image.FLIP_LEFT_RIGHT),
                          (int(W - 182 - sway), -58 + int(math.cos(t * 1.5) * 6)))

def dust(d, cx, gy, t, t0, n=6, spread=90):
    lt = t - t0
    if 0 <= lt < 0.85:
        for i in range(n):
            p = lt / 0.85
            x = cx + (i - n / 2) * spread / n * (0.4 + p) + math.sin(i * 2.4) * 12
            y = gy - 8 - p * 44 - (i % 3) * 9
            r = 13 + p * 30
            d.ellipse([x - r, y - r * .62, x + r, y + r * .62],
                      fill=(226, 204, 168, int(150 * (1 - p))))

def speed_lines(d, cx, cy, t, direction=-1, n=7):
    for i in range(n):
        yy = cy + (i - n / 2) * 44 + math.sin(t * 17 + i * 3) * 7
        ph = (t * 2.6 + i * 0.19) % 1.0
        x = cx + direction * (70 + ph * 190)
        d.line([x, yy, x - direction * (54 + ph * 60), yy], fill=(255, 255, 255, int(190 * (1 - ph))), width=6)

def burst_leaves(d, t, t0, cx, cy, n=8):
    lt = t - t0
    if 0 <= lt < 2.0:
        for i in range(n):
            p = lt / 2.0
            x = cx + (i - n / 2) * 58 + math.sin(lt * 5 + i * 1.8) * 38
            y = cy + lt * 215 - math.sin(min(1, lt * 2.2) * math.pi) * 46
            rw = 8 + abs(math.sin(lt * 6 + i)) * 12
            d.ellipse([x - rw, y - 7, x + rw, y + 7], fill=(88, 166, 64, int(240 * (1 - p * .5))),
                      outline=(44, 104, 38, 220), width=2)

def stars(d, cx, cy, r, t, n=6):
    for i in range(n):
        a = i * (2 * math.pi / n) + t * 2.6
        x, y = cx + r * math.cos(a), cy + r * .6 * math.sin(a)
        s = 1 + 0.22 * math.sin(t * 9 + i * 2)
        pts = [(x, y - 18 * s), (x + 6 * s, y - 5 * s), (x + 19 * s, y - 4 * s), (x + 8 * s, y + 4 * s),
               (x + 11 * s, y + 17 * s), (x, y + 8 * s), (x - 11 * s, y + 17 * s), (x - 8 * s, y + 4 * s),
               (x - 19 * s, y - 4 * s), (x - 6 * s, y - 5 * s)]
        d.polygon(pts, fill=(255, 206, 54, 255), outline=(180, 120, 10, 255), width=2)

# ---------------- shaded animated props ----------------
def mango_layer(r=40):
    s = int(r * 3.4)
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    cx, cy = s / 2, s / 2 + r * .18
    for k in range(6, 0, -1):  # radial shading bands, light from upper-left
        f = k / 6
        col = (int(lerp(255, 232, 1 - f)), int(lerp(196, 128, 1 - f)), int(lerp(84, 26, 1 - f)), 255)
        d.ellipse([cx - r * .84 * f - (1 - f) * r * .3, cy - r * f - (1 - f) * r * .34,
                   cx + r * .84 * f - (1 - f) * r * .3, cy + r * f - (1 - f) * r * .34], fill=col)
    d.ellipse([cx - r * .84, cy - r, cx + r * .84, cy + r], outline=(146, 84, 10, 255), width=4)
    d.ellipse([cx - r * .52, cy - r * .72, cx - r * .08, cy - r * .22], fill=(255, 228, 150, 190))
    d.line([cx, cy - r, cx + 9, cy - r - 17], fill=(90, 58, 20, 255), width=6)
    d.polygon([(cx + 7, cy - r - 15), (cx + 47, cy - r - 32), (cx + 15, cy - r + 2)],
              fill=(62, 140, 52, 255), outline=(34, 90, 30, 255))
    return im

_MANGO = {}
def mango(frame, cx, cy, r=40, rot=0.0, sx=1.0, sy=1.0):
    if r not in _MANGO: _MANGO[r] = mango_layer(r)
    im = scaled(_MANGO[r], _MANGO[r].height * sy, _MANGO[r].width * sx)
    if abs(rot) > 0.05: im = im.rotate(rot, resample=Image.BICUBIC, expand=True)
    frame.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))

def branch(d, x0, y0, t, shake=0.0):
    pts = [(x0 + shake, y0), (x0 + 150, y0 - 46 + shake), (x0 + 330, y0 - 70), (720, y0 - 60)]
    d.line(pts, fill=(82, 50, 24, 255), width=30, joint="curve")
    d.line(pts, fill=(110, 72, 38, 255), width=20, joint="curve")
    d.line([(x, y - 6) for x, y in pts], fill=(140, 96, 54, 255), width=7, joint="curve")
    greens = [(56, 126, 48), (78, 156, 60), (46, 112, 42), (98, 172, 70)]
    for i in range(30):
        lx = (i * 67) % 580 - 34; ly = -126 + ((i * 41) % 112)
        sway = math.sin(t * 1.9 + i * 1.35) * 6 + shake   # each leaf cluster sways
        r = 30 + (i % 4) * 9
        d.ellipse([x0 + lx - r + sway, y0 + ly - r * .55, x0 + lx + r + sway, y0 + ly + r * .55],
                  fill=greens[i % 4] + (240,), outline=(36, 94, 32, 210), width=2)
        d.ellipse([x0 + lx - r * .55 + sway, y0 + ly - r * .42, x0 + lx + r * .25 + sway, y0 + ly - r * .05],
                  fill=(126, 196, 92, 130))

def hand_fan(frame, cx, cy, ang, alpha=1.0):
    s = 300
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    ox, oy = s / 2, s / 2 + 40
    for k in range(4, 0, -1):
        rr = 108 * k / 4
        col = (int(lerp(246, 222, 1 - k / 4)), int(lerp(214, 178, 1 - k / 4)), int(lerp(150, 102, 1 - k / 4)), 255)
        pts = [(ox + rr * math.cos(math.radians(v)), oy - rr * math.sin(math.radians(v)))
               for v in range(0, 181, 10)]
        d.polygon(pts + [(ox, oy)], fill=col)
    pts = [(ox + 108 * math.cos(math.radians(v)), oy - 108 * math.sin(math.radians(v)))
           for v in range(0, 181, 10)]
    d.line(pts, fill=(150, 104, 44, 255), width=5)
    for v in range(12, 180, 21):
        d.line([(ox, oy), (ox + 104 * math.cos(math.radians(v)), oy - 104 * math.sin(math.radians(v)))],
               fill=(178, 134, 66, 255), width=3)
    d.line([(ox, oy), (ox, oy + 86)], fill=(120, 76, 34, 255), width=12)
    im = scaled(im, int(s * .8), int(s * .8)); ox, oy = ox * .8, oy * .8
    im = im.rotate(ang, resample=Image.BICUBIC, expand=False, center=(ox, oy))
    if alpha < 1: im = ghost(im, alpha)
    frame.alpha_composite(im, (int(cx - ox), int(cy - oy)))

def table_fan(frame, d, cx, cy, t, on=True):
    vib = math.sin(t * 46) * 1.6 if on else 0
    d.line([cx, cy + 56, cx, cy + 212], fill=(58, 68, 80, 255), width=17)
    d.line([cx - 4, cy + 60, cx - 4, cy + 208], fill=(96, 108, 124, 255), width=5)
    d.ellipse([cx - 64, cy + 198, cx + 64, cy + 228], fill=(58, 68, 80, 255))
    d.ellipse([cx - 64, cy + 196, cx + 64, cy + 216], fill=(88, 100, 116, 255))
    hx = cx + (math.sin(t * 0.95) * 20 if on else 0) + vib   # head pans side to side
    hy = cy + math.sin(t * 1.9) * 3
    if on:  # motion-blur disc + fast blades
        d.ellipse([hx - 96, hy - 96, hx + 96, hy + 96], fill=(176, 206, 228, 105))
        for i in range(3):
            a = t * 26 + i * 2.094
            bx, by = hx + 56 * math.cos(a), hy + 56 * math.sin(a)
            d.ellipse([bx - 48, by - 31, bx + 48, by + 31], fill=(168, 200, 222, 205),
                      outline=(90, 120, 150, 255), width=3)
    else:
        for i in range(3):
            a = 0.6 + i * 2.094 + math.sin(t * 1.2) * 0.05
            bx, by = hx + 56 * math.cos(a), hy + 56 * math.sin(a)
            d.ellipse([bx - 48, by - 31, bx + 48, by + 31], fill=(150, 182, 206, 235),
                      outline=(90, 120, 150, 255), width=3)
    for r in (106, 84, 60, 36):
        d.ellipse([hx - r, hy - r, hx + r, hy + r], outline=(96, 108, 124, 255), width=4)
    for v in range(0, 360, 30):
        a = math.radians(v)
        d.line([hx, hy, hx + 106 * math.cos(a), hy + 106 * math.sin(a)], fill=(120, 132, 148, 170), width=2)
    d.ellipse([hx - 23, hy - 23, hx + 23, hy + 23], fill=(214, 84, 60, 255), outline=(120, 40, 26, 255), width=3)
    d.ellipse([hx - 13, hy - 15, hx + 2, hy - 3], fill=(255, 160, 130, 220))
    return hx, hy

def banana_leaf(frame, cx, cy, rot, scale=1.0, flap=0.0):
    s = 560
    im = Image.new("RGBA", (s, int(s * .62)), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    ox, oy = s / 2, s * .31
    bend = flap * 26
    pts = [(ox - 215, oy + bend), (ox - 100, oy - 96 - bend * .4), (ox + 78, oy - 112),
           (ox + 228, oy - 30 - bend), (ox + 238, oy + 8 - bend), (ox + 88, oy + 72), (ox - 88, oy + 84)]
    d.polygon(pts, fill=(52, 148, 60, 255), outline=(28, 92, 36, 255), width=5)
    shade = [(ox - 215, oy + bend), (ox - 100, oy - 96 - bend * .4), (ox + 78, oy - 112),
             (ox + 228, oy - 30 - bend), (ox + 120, oy - 6), (ox - 60, oy + 6)]
    d.polygon(shade, fill=(82, 182, 82, 165))
    d.line([(ox - 212, oy + bend), (ox + 234, oy - 4 - bend)], fill=(32, 106, 42, 255), width=7)
    for x in range(-160, 210, 44):
        d.line([(ox + x, oy - 4), (ox + x + 28, oy - 66)], fill=(38, 122, 50, 210), width=3)
        d.line([(ox + x, oy + 2), (ox + x + 26, oy + 52)], fill=(38, 122, 50, 210), width=3)
    im = scaled(im, im.height * scale * (1 - abs(flap) * .12), im.width * scale)
    im = im.rotate(rot, resample=Image.BICUBIC, expand=True)
    frame.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))

def wind(d, x0, y0, t, n=5, direction=1, span=340):
    for i in range(n):
        yy = y0 + (i - n // 2) * 52 + math.sin(t * 9 + i) * 8
        ph = (t * 1.7 + i * 0.23) % 1.0
        xx = x0 + direction * ph * span
        ln = 92 * (1 - ph * .4)
        d.arc([xx - ln, yy - 16, xx + ln, yy + 16], 180 if direction > 0 else 0,
              340 if direction > 0 else 160, fill=(255, 255, 255, int(215 * (1 - ph))), width=6)

def paw_print(d, cx, cy, s=1.0, color=(96, 62, 30, 190), leaf=False):
    d.ellipse([cx - 26 * s, cy - 16 * s, cx + 26 * s, cy + 24 * s], fill=color)
    for dx, dy in [(-38, -26), (-14, -40), (12, -40), (36, -24)]:
        d.ellipse([cx + (dx - 11) * s, cy + (dy - 13) * s, cx + (dx + 11) * s, cy + (dy + 13) * s], fill=color)
    if leaf:
        d.line([cx, cy - 14 * s, cx, cy + 22 * s], fill=(70, 140, 60, 220), width=max(2, int(3 * s)))

# ---------------- dialogue / karaoke ----------------
LINES = [
    (0.4, 2.8, "পুচু", "আর একটু ফুঁ!"), (3.4, 5.0, "পুচু", "আমটা আমার চাই!"),
    (5.1, 6.6, "আরিফ", "গাছে উঠতে পারবি?"), (6.7, 8.2, "পুচু", "উঠবো কেন, উড়বো!"),
    (8.6, 11.2, "আরিফ", "তুই তো গায়ে ফুঁ দিয়ে বেড়াস!"), (11.4, 13.8, "পুচু", "ফুঁ দিলেই উড়বো?"),
    (18.6, 20.9, "আরিফ", "বেলুন হলি নাকি?"), (27.6, 29.9, "পুচু", "হাওয়া উল্টা কেন?"),
    (44.3, 46.0, "আরিফ", "আম তো পেলাম!"), (46.2, 47.8, "পুচু", "আমারটা কই?"),
    (48.0, 49.4, "আরিফ", "গায়ে ফুঁ দে!"), (49.6, 51.4, "পুচু", "সোজাসুজি বুঝলে কি আর পুচু হতাম?!"),
]
def subtitle(d, t):
    for a, b, who, text in LINES:
        if a <= t <= b:
            words = text.split(); f = font(46)
            lines, cur = [], ""
            for w_ in words:
                trial = (cur + " " + w_).strip()
                if d.textlength(trial, font=f) > 600 and cur: lines.append(cur); cur = w_
                else: cur = trial
            lines.append(cur)
            active = min(len(words) - 1, int(seg(t, a, b) * len(words)))
            lh, pad = 62, 26
            box_h = lh * len(lines) + pad
            pop = back_out(seg(t, a, a + 0.3))            # entrance overshoot
            y1 = 1218 + (1 - pop) * 46; y0 = y1 - box_h
            d.rounded_rectangle([36, y0, W - 36, y1], 34, fill=(255, 252, 244, 242),
                                outline=(110, 66, 28, 255), width=5)
            chip = (238, 122, 26) if who == "পুচু" else (16, 138, 140)
            d.rounded_rectangle([56, y0 - 30, 56 + d.textlength(who, font=font(34)) + 36, y0 + 16],
                                20, fill=chip + (255,))
            d.text((74, y0 - 26), who, font=font(34), fill=(255, 255, 255, 255))
            wi = 0
            for li, line in enumerate(lines):
                lw = [d.textlength(w_ + " ", font=f) for w_ in line.split()]
                x = (W - sum(lw)) / 2 + 8
                for w_, ww in zip(line.split(), lw):
                    col = (232, 140, 0, 255) if wi == active else (52, 34, 18, 255)
                    if wi == active:
                        d.rounded_rectangle([x - 6, y0 + 12 + li * lh, x + ww - 8, y0 + 12 + li * lh + 56],
                                            14, fill=(255, 224, 92, 255))
                    d.text((x, y0 + 14 + li * lh), w_, font=f, fill=col)
                    x += ww; wi += 1
            return

def title_card(d, t):
    if t < 3.0:
        f = font(58); txt = "গায়ে ফুঁ দিলো পুচু?!"
        tw = d.textlength(txt, font=f)
        y = 56 + (1 - ease_out(seg(t, 0, .5))) * -90 + math.sin(t * 3.2) * 3
        d.rounded_rectangle([(W - tw) / 2 - 30, y - 14, (W + tw) / 2 + 30, y + 84], 30,
                            fill=(255, 214, 64, 245), outline=(110, 66, 28, 255), width=5)
        d.text(((W - tw) / 2, y), txt, font=f, fill=(84, 40, 8, 255))

# ---------------- camera ----------------
BEATS = [(0, 3), (3, 8), (8, 14), (14, 22), (22, 32), (32, 44), (44, 51.5), (51.5, 54)]
def camera_zoom(scene, t):
    for a, b in BEATS:
        if a <= t < b:
            p = ease_inout(seg(t, a, b))
            zoom = lerp(1.0, 1.075, p)                    # slow push-in per beat
            cw, ch = W / zoom, H / zoom
            cx = W / 2 + math.sin(t * .8) * 5             # handheld drift
            cy = H * .52 + math.cos(t * .63) * 5
            box = (int(cx - cw / 2), int(cy - ch / 2), int(cx + cw / 2), int(cy + ch / 2))
            return scene.crop(box).resize((W, H), Image.BILINEAR)
    return scene

def bg_frame(camx):
    x = int(max(0, min(BG_BIG.width - W, camx)))
    return BG_BIG.crop((x, 0, x + W, H)).copy()

# ---------------- scene ----------------
def scene_at(t):
    if t < 3: cam = lerp(1240, 1170, ease_out(seg(t, 0, 3)))
    elif t < 14: cam = lerp(760, 980, ease_inout(seg(t, 3, 14)))
    elif t < 32: cam = lerp(980, 1080, ease_inout(seg(t, 14, 32)))
    else: cam = lerp(1080, 1220, ease_inout(seg(t, 32, 44)))
    drift = math.sin(t * .5) * 7
    fr = bg_frame(cam + drift); d = ImageDraw.Draw(fr, "RGBA")
    birds(d, t)
    wind_str = 2.2 if (22.6 < t < 32 or 32.4 < t < 40) else (1.4 if t < 3 or 14 < t < 22 else 0.7)
    wind_particles(d, t, wind_str)
    falling_leaves_ambient(d, t, wind=1.0 if wind_str > 1.5 else 0.25)

    if t < 3:  # HOOK: Puchu mid-air reaching, mango swinging
        branch(d, 250, 300, t, shake=math.sin(t * 6) * 3)
        swing = math.sin(t * 2.6) * 13
        mango(fr, 478 + swing, 432 + abs(math.cos(t * 2.6)) * 6, 46, rot=swing * 1.4)
        bob = math.sin(t * 5.2) * 16
        puff = 1 + .13 * math.sin(t * 7)
        for dx, dy, r in [(-95, -150, 52), (95, -160, 56), (0, -215, 60), (-110, -60, 44), (110, -60, 44)]:
            rr = r * (1 + .18 * math.sin(t * 6 + dx))
            d.ellipse([330 + dx * puff - rr, 640 + dy + bob - rr, 330 + dx * puff + rr, 640 + dy + bob + rr],
                      fill=(255, 255, 255, 58))
        shadow(d, 340, GROUND + 30, 190 + bob, 70)
        paste_char(fr, PUCHU_JUMP, 335, 668 + bob, int(300 * puff), rot=-10 + math.sin(t * 5.2 - .8) * 7,
                   sx=puff, sy=2 - puff if puff > 1 else 1 / puff, t=t, phase=1.0, idle=.6)
        wind(d, 110, 520, t, n=4, span=280)
        speed_lines(d, 300, 560, t, direction=-1, n=5)
        s = back_out(seg(t, .2, .8)); lh = int(120 * max(.01, s))
        lg = scaled(LOGO, lh)
        fr.alpha_composite(lg, (18, 150 + int(math.sin(t * 3) * 5)))

    elif t < 14:  # WANT + OBSTACLE: walk/run entries, pacing, idea hop
        branch(d, 300, 270, t)
        mango(fr, 590 + math.sin(t * 2.4) * 10, 356, 42, rot=math.sin(t * 2.4) * 12)
        mango(fr, 498 + math.sin(t * 2.9 + 1) * 8, 334, 34, rot=math.sin(t * 2.9) * 10)
        # --- Arif: walk cycle in from right (flipped), then idle/laugh/step
        if t < 5.0:
            p = ease_out(seg(t, 3.1, 5.0)); ax = lerp(840, 520, p)
            shadow(d, ax, GROUND, 205)
            paste_char(fr, cycle(ARIF_WALK, t, 9), ax, GROUND, 468, flip=True, t=t,
                       phase=.4, idle=.25, bob=3)
            dust(d, ax + 60, GROUND, t, 4.85, n=5)
        else:
            ax = 520
            if 10.6 < t < 11.4:      # steps toward Puchu
                ax = lerp(520, 492, ease_inout(seg(t, 10.6, 11.4)))
                shadow(d, ax, GROUND, 205)
                paste_char(fr, cycle(ARIF_WALK, t, 8), ax, GROUND, 468, flip=True, t=t, phase=.4, idle=.25, bob=3)
            else:
                if t >= 11.4: ax = 492
                laugh = (8.6 < t < 9.35) or (9.95 < t < 10.6)
                aimg = EXPR["arif-laughing"] if laugh else (EXPR["arif-confused"] if 5.1 < t < 6.6 else EXPR["arif-idle"])
                rock = math.sin(t * 13) * 2.6 if laugh else 0
                squash = 1 - .05 * abs(math.sin(t * 13)) if laugh else 1
                shadow(d, ax, GROUND, 210)
                paste_char(fr, aimg, ax, GROUND, 470, rot=rock, sy=squash, sx=2 - squash,
                           blink=BLINK["arif"] if aimg is EXPR["arif-idle"] else None,
                           t=t, phase=.4, bob=2 if laugh else 0)
        # --- Puchu: run in, skid, hop at 6.7, pace, idea hop 11.4
        if t < 4.4:
            p = ease_out(seg(t, 3.0, 4.4)); px = lerp(-110, 225, p)
            shadow(d, px, GROUND, 175)
            paste_char(fr, cycle(PUCHU_RUN, t, 13), px, GROUND - abs(math.sin(t * 13)) * 12, 262,
                       t=t, phase=1.2, idle=.2)
        elif t < 4.75:  # skid stop squash + dust
            q = pulse(t, 4.4, 4.75)
            shadow(d, 225, GROUND, 180)
            paste_char(fr, PUCHU_SIT, 225, GROUND, 300, sx=1 + .16 * q, sy=1 - .18 * q, t=t, phase=1.2)
            dust(d, 165, GROUND, t, 4.42, n=7)
        elif t < 8:
            px = 225
            crouch = pulse(t, 6.45, 6.75)
            air = pulse(t, 6.75, 7.55)
            land = pulse(t, 7.55, 7.95)
            shadow(d, px, GROUND, 175 - air * 45)
            if air > 0.02:
                paste_char(fr, PUCHU_JUMP, px, GROUND - air * 150, 285, rot=-8 * air,
                           sx=1 - .08 * air, sy=1 + .12 * air, t=t, phase=1.2, idle=.4)
            else:
                pimg = EXPR["puchu-happy"] if t > 6.6 else EXPR["puchu-idle"]
                paste_char(fr, pimg, px, GROUND, 300, sx=1 + .14 * crouch + .13 * land,
                           sy=1 - .16 * crouch - .15 * land,
                           blink=BLINK["puchu"] if pimg is EXPR["puchu-idle"] else None,
                           t=t, phase=1.2, bob=2)
            if land > .3: dust(d, px, GROUND, t, 7.58, n=5)
        elif t < 11.25:  # pacing walk cycle, direction flips
            ph = (t - 8) / 3.25
            px = 225 + math.sin(ph * math.pi * 2) * 58
            facing_right = math.cos(ph * math.pi * 2) > 0
            shadow(d, px, GROUND, 172)
            paste_char(fr, cycle(PUCHU_WALK, t, 10), px, GROUND, 252, flip=not facing_right,
                       t=t, phase=1.2, idle=.25, bob=2.5)
        else:  # idea: crouch -> big hop overshoot -> squash land
            crouch = pulse(t, 11.25, 11.5)
            air = pulse(t, 11.5, 12.35)
            land = pulse(t, 12.35, 12.8)
            shadow(d, 225, GROUND, 178 - air * 55)
            if air > 0.02:
                paste_char(fr, PUCHU_JUMP, 225, GROUND - air * 185, 292, rot=-12 * air + math.sin(t * 9) * 3,
                           sx=1 - .09 * air, sy=1 + .14 * air, t=t, phase=1.2, idle=.4)
                stars(d, 225, GROUND - 360, 100, t)
            else:
                pimg = EXPR["puchu-happy"] if t > 12.3 else EXPR["puchu-confused"]
                hop_bob = abs(math.sin(t * 6)) * 9 if t > 12.8 else 0
                paste_char(fr, pimg, 225, GROUND - hop_bob, 302, sx=1 + .15 * crouch + .14 * land,
                           sy=1 - .17 * crouch - .16 * land, t=t, phase=1.2)
                if t > 12.8: stars(d, 225, GROUND - 335, 92, t)
            if land > .3: dust(d, 225, GROUND, t, 12.38, n=6)

    elif t < 22:  # TRY1 hand fan -> puff ball roll
        branch(d, 320, 260, t)
        mango(fr, 600 + math.sin(t * 2.5) * 10, 346, 40, rot=math.sin(t * 2.5) * 12)
        laugh = t > 17.6 and int((t - 17.6) / 0.85) % 2 == 0
        rock = math.sin(t * 13) * 2.8 if laugh else 0
        hopb = bounce(seg(t, 17.8, 20.5)) * 36 if t > 17.8 else 0
        shadow(d, 540, GROUND, 210 - hopb * .5)
        paste_char(fr, EXPR["arif-laughing"] if laugh else (EXPR["arif-confused"] if 15.5 < t < 17.6 else EXPR["arif-idle"]),
                   540, GROUND - hopb, 470, rot=rock,
                   blink=BLINK["arif"] if t <= 15.5 else None, t=t, phase=.4, bob=2 if laugh else 0)
        if t < 16.5:  # fanning own belly, puff pulsing
            puff = 1 + .3 * ease_out(seg(t, 14.6, 16.5)) + .035 * math.sin(t * 11)
            shadow(d, 225, GROUND, 185 * puff)
            paste_char(fr, EXPR["puchu-angry"], 225 + math.sin(t * 11) * 3, GROUND, int(300 * puff),
                       sx=puff, sy=2 - puff, rot=math.sin(t * 5.5 - .7) * 3, t=t, phase=1.2, idle=.5)
            ang = -38 + math.sin(t * 13) * 36
            hand_fan(fr, 332, 832, ang - 16, alpha=.35)     # motion ghost
            hand_fan(fr, 332, 832, ang)
            wind(d, 332, 862, t, n=3, direction=-1, span=165)
        elif t < 19.6:  # roll: trail ghosts, bounce squash, dust
            p = ease_inout(seg(t, 16.5, 19.6))
            px = lerp(225, 428, p)
            lift = bounce(seg(t, 16.5, 19.6)) * 92
            py = GROUND - lift
            ground_q = clamp(1 - lift / 46)               # squash near ground contact
            shadow(d, px, GROUND, 195 - lift * .4)
            for k in (3, 2, 1):                            # motion trail
                pp = ease_inout(seg(t - k * .055, 16.5, 19.6))
                paste_char(fr, EXPR["puchu-confused"], lerp(225, 428, pp),
                           GROUND - bounce(seg(t - k * .055, 16.5, 19.6)) * 92, 332,
                           rot=-pp * 345, sx=1 + .1 * ground_q, sy=1 - .12 * ground_q,
                           t=t, phase=1.2, idle=0, alpha=.16 * (4 - k) / 3)
            paste_char(fr, EXPR["puchu-confused"], px, py, 332, rot=-p * 345,
                       sx=1 + .12 * ground_q, sy=1 - .14 * ground_q, t=t, phase=1.2, idle=.3)
            speed_lines(d, px, py - 150, t, direction=1, n=5)
            burst_leaves(d, t, 16.6, 300, 760, n=6)
            dust(d, px - 70, GROUND, t, 17.4, n=5); dust(d, px - 40, GROUND, t, 18.6, n=5)
        else:  # dizzy settle wobble
            wob = math.sin(t * 7) * 6 * max(.25, 1 - (t - 19.6) / 2.4)
            shadow(d, 428, GROUND, 185)
            paste_char(fr, EXPR["puchu-confused"] if t < 20.9 else EXPR["puchu-happy"], 428, GROUND, 308,
                       rot=wob, t=t, phase=1.2, bob=2)
            stars(d, 428, GROUND - 345, 92, t)

    elif t < 32:  # TRY2 table fan blows Puchu backward into basket
        branch(d, 330, 255, t)
        mango(fr, 605 + math.sin(t * 2.5) * 10, 342, 40, rot=math.sin(t * 2.5) * 12)
        shadow(d, 150, GROUND, 195)
        hx, hy = table_fan(fr, d, 140, 800, t, on=t > 22.6)
        # Arif watches, steps back with walk cycle, shocked
        if 25.4 < t < 26.3:
            ax = lerp(545, 592, ease_inout(seg(t, 25.4, 26.3)))
            shadow(d, ax, GROUND, 205)
            paste_char(fr, cycle(ARIF_WALK, t, 9), ax, GROUND, 462, t=t, phase=.4, idle=.25, bob=3)
        else:
            ax = 592 if t >= 26.3 else 545
            shocked = 25.5 < t < 28.2
            shadow(d, ax, GROUND, 212)
            paste_char(fr, EXPR["arif-shocked"] if shocked else EXPR["arif-idle"], ax, GROUND, 462,
                       rot=math.sin(t * 9) * 1.6 if shocked else 0,
                       blink=BLINK["arif"] if not shocked else None, t=t, phase=.4)
        if t < 26.6:  # basket wobbles waiting
            rock = math.sin(t * 6.5) * 4 * seg(t, 24.5, 26.6)
            bk = scaled(BASKET, 192)
            bk = bk.rotate(rock, resample=Image.BICUBIC, expand=True)
            fr.alpha_composite(bk, (int(492 - bk.width / 2), int(GROUND - bk.height + 8)))
            shadow(d, 492, GROUND, 180)
        if t < 23.2:  # Puchu braces, anticipation lean-in
            lean = seg(t, 22.2, 23.2)
            shadow(d, 320, GROUND, 175)
            paste_char(fr, EXPR["puchu-angry"], 320, GROUND, 300, rot=-9 * lean,
                       sx=1 + .08 * lean, sy=1 - .09 * lean, t=t, phase=1.2)
        elif t < 26.6:  # scrambling run-cycle slide backward in gusts
            p = seg(t, 23.2, 26.6) ** 1.55
            gust = math.sin(t * 4.6) * 13 * p
            px = lerp(320, 492, p) + gust
            shadow(d, px, GROUND, 175)
            paste_char(fr, cycle(PUCHU_RUN, t, 15), px, GROUND - abs(math.sin(t * 15)) * 10, 258,
                       flip=True, rot=10 + p * 14, t=t, phase=1.2, idle=.2)
            wind(d, hx + 110, 800, t, n=5, span=285)
            speed_lines(d, px + 40, 880, t, direction=1, n=5)
            dust(d, px - 80, GROUND, t, 24.6, n=5); dust(d, px - 60, GROUND, t, 25.8, n=5)
        else:  # in basket, basket flips to hat with lag
            settle = bounce(seg(t, 26.6, 28.2))
            land_q = pulse(t, 26.6, 27.1)
            shadow(d, 495, GROUND, 212)
            paste_char(fr, EXPR["puchu-confused"], 495, GROUND - 58 - settle * 28, 312,
                       rot=math.sin(t * 4.2 - .8) * 4, sx=1 + .13 * land_q, sy=1 - .15 * land_q,
                       t=t, phase=1.2, bob=2)
            hat = scaled(BASKET, 196).rotate(168 + math.sin(t * 4.2) * 6, resample=Image.BICUBIC, expand=True)
            fr.alpha_composite(hat, (int(495 - hat.width / 2), int(GROUND - 58 - settle * 28 - 352)))
            stars(d, 495, GROUND - 405, 105, t)
            wind(d, hx + 110, 800, t, n=4, span=280)
            dust(d, 495, GROUND, t, 26.62, n=7)

    elif t < 44:  # TRY3 banana-leaf sail flight, spiral, mangoes on Arif
        shake = math.sin(t * 26) * 7 if 37.8 < t < 41.5 else math.sin(t * 2) * 2
        branch(d, 250, 330, t, shake=shake)
        mango(fr, 575 + math.sin(t * 2.6) * 11 + shake, 412, 44, rot=math.sin(t * 2.6) * 13)
        # Arif tracks flight: sway + follow steps, bonk squash
        bonk = sum(pulse(t, t0 + .42, t0 + .78) for t0 in (38.9, 39.45, 40.0))
        if 34.2 < t < 35.6:
            ax = lerp(470, 522, ease_inout(seg(t, 34.2, 35.6)))
            shadow(d, ax, GROUND, 210)
            paste_char(fr, cycle(ARIF_WALK, t, 9), ax, GROUND, 472, t=t, phase=.4, idle=.25, bob=3)
        else:
            ax = 522 if 35.6 <= t < 38.6 else 470
            if 38.6 <= t: ax = 470
            shocked = t > 38.6 and int((t - 38.6) / 0.9) % 2 == 0
            shadow(d, ax, GROUND, 215)
            paste_char(fr, EXPR["arif-shocked"] if shocked else (EXPR["arif-confused"] if t > 38.6 else EXPR["arif-idle"]), ax, GROUND, 475,
                       rot=math.sin(t * 2.2 - .6) * 2.2, sx=1 + .1 * bonk, sy=1 - .12 * bonk,
                       blink=BLINK["arif"] if not shocked else None, t=t, phase=.4)
        shadow(d, 125, GROUND, 190)
        hx, hy = table_fan(fr, d, 125, 830, t, on=32.4 < t < 40)
        if t < 33.0:  # anticipation crouch under leaf sail
            crouch = seg(t, 32.2, 33.0)
            shadow(d, 300, GROUND, 185)
            banana_leaf(fr, 272, GROUND - 355 + crouch * 26, -16 + math.sin(t * 5) * 5, 1.02,
                        flap=math.sin(t * 6) * .5)
            paste_char(fr, EXPR["puchu-angry"], 300, GROUND, 300, sx=1 + .15 * crouch,
                       sy=1 - .18 * crouch, t=t, phase=1.2)
            wind(d, hx + 105, 830, t, n=4, span=230)
        elif t < 38.2:  # spiral flight, stretch, trail, leaf lag+flap
            p = seg(t, 33.0, 38.2); e = ease_inout(p)
            def flight_pos(tt):
                pp = seg(tt, 33.0, 38.2); ee = ease_inout(pp)
                return (lerp(300, 500, ee) + math.sin(pp * math.pi * 4) * 95 * (1 - pp),
                        lerp(GROUND - 300, 472, back_out(pp, 1.2)) + math.cos(pp * math.pi * 4) * 42 * (1 - pp), pp)
            px, py, _ = flight_pos(t)
            shadow(d, px, GROUND, int(190 * (1 - p * .55)), int(110 * (1 - p * .6)))
            for k in (3, 2, 1):
                gx, gy, gp = flight_pos(t - k * .06)
                paste_char(fr, PUCHU_JUMP, gx, gy, 300, rot=-14 + math.sin(gp * math.pi * 4) * 18,
                           t=t, phase=1.2, idle=0, alpha=.13 * (4 - k) / 3)
            leaf_rot = -24 + math.sin(t * 6 - 1.1) * 15      # secondary lag behind body
            banana_leaf(fr, px - 58, py - 218, leaf_rot, 1.06, flap=math.sin(t * 8.5))
            stretch = 1 + .13 * math.sin(p * math.pi)
            paste_char(fr, PUCHU_JUMP, px, py, 302, rot=-14 + math.sin(p * math.pi * 4) * 19,
                       sx=2 - stretch, sy=stretch, t=t, phase=1.2, idle=.35)
            wind(d, 240, 690, t, n=5, span=260)
            speed_lines(d, px, py - 130, t, direction=-1, n=6)
            burst_leaves(d, t, 36.8, 480, 330, n=8)
        else:  # stuck on branch, pendulum + struggle wiggle
            sway = math.sin(t * 3.2) * 8
            wiggle = math.sin(t * 15) * 5 * (0.4 + 0.6 * abs(math.sin(t * .9)))
            banana_leaf(fr, 468, 302 + sway * .4, 32 + math.sin(t * 3.2 - 1.0) * 9, .95,
                        flap=math.sin(t * 5) * .6)
            paste_char(fr, EXPR["puchu-confused"], 520 + sway * 1.6, 562 + sway, 315,
                       rot=158 + sway + wiggle, t=t, phase=1.2, idle=.5)
            burst_leaves(d, t, 38.3, 500, 360, n=8)
        for i, t0 in enumerate([38.9, 39.45, 40.0]):  # mangoes: stretch fall, squash bounce
            if t >= t0:
                fp = seg(t, t0, t0 + .42)
                my = lerp(404, GROUND - 502, fp * fp)
                mx = 470 + (i - 1) * 44
                msx = msy = 1.0
                if fp < 1: msy, msx = 1 + .22 * fp, 1 - .16 * fp
                else:
                    bp = seg(t, t0 + .42, t0 + 1.2)
                    mx += (i - 1 if i != 1 else 1) * bp * 132
                    my = (GROUND - 502) + bp * 472 - bounce(bp) * 122
                    sq = pulse(t, t0 + .42, t0 + .72)
                    msx, msy = 1 + .2 * sq, 1 - .22 * sq
                mango(fr, mx, my, 38, rot=(t - t0) * 160, sx=msx, sy=msy)
                if .42 <= t - t0 < .85: stars(d, 470, GROUND - 525, 92, t)

    elif t < 51.5:  # TAG: Arif bites mango, Puchu upside-down pendulum
        branch(d, 250, 330, t, shake=math.sin(t * 2) * 2)
        shadow(d, 300, GROUND, 222)
        chew = abs(math.sin(t * 7)) if 44.3 < t < 46 else 0
        aimg = EXPR["arif-laughing"] if 48.0 < t < 49.6 else EXPR["arif-idle"]
        paste_char(fr, aimg, 300, GROUND, 480, rot=math.sin(t * 2.1 - .6) * 2 + chew * 1.5,
                   sy=1 - .03 * chew, blink=BLINK["arif"] if aimg is EXPR["arif-idle"] else None,
                   t=t, phase=.4, bob=2)
        bite = pulse(t, 44.5, 45.3) + pulse(t, 45.7, 46.4) * .8   # mango to mouth, lag rot
        mx = lerp(392, 338, bite) + math.sin(t * 2.1 - 1.2) * 5
        my = lerp(GROUND - 238, GROUND - 402, bite)
        mango(fr, mx, my, 42, rot=-24 * bite + math.sin(t * 3 - 1) * 6)
        if bite > .75:  # bite notch sparkle
            stars(d, mx, my - 46, 40, t, n=4)
        sway = math.sin(t * 3.1) * 8
        wiggle = math.sin(t * 14) * 4 * abs(math.sin(t * .8))
        paste_char(fr, EXPR["puchu-confused"] if t < 49.6 else EXPR["puchu-happy"],
                   545 + sway * 1.7, 578 + sway, 315, rot=162 + sway + wiggle,
                   t=t, phase=1.2, idle=.5)
        paw_print(d, 120, 1095, .85, color=(110, 76, 38, 150), leaf=True)
        if t > 48.6:  # leaf flutters down onto Puchu face, then rests w/ sway
            lp = ease_inout(seg(t, 48.6, 49.5))
            ly = lerp(330, 502, lp) + (math.sin(t * 3.1) * 4 if lp >= 1 else 0)
            lx = lerp(612, 545, lp) + math.sin(lp * 10) * 26
            rw = 58 * (0.55 + 0.45 * abs(math.cos(lp * 7)))
            d.ellipse([lx - rw, ly - 30, lx + rw, ly + 30], fill=(70, 158, 62, 255),
                      outline=(38, 100, 36, 255), width=4)
            d.ellipse([lx - rw * .6, ly - 22, lx + rw * .3, ly + 2], fill=(104, 190, 88, 170))
            d.line([lx - rw * .9, ly, lx + rw * .9, ly], fill=(38, 104, 40, 255), width=4)
        if t > 49.6: stars(d, 545, 428, 102, t)

    else:  # OUTRO: logo bob, paw prints walk across, leaves
        fr = Image.new("RGBA", (W, H), (250, 243, 226, 255)); d = ImageDraw.Draw(fr, "RGBA")
        falling_leaves_ambient(d, t, n=10)
        birds(d, t + 6.0)
        s = back_out(seg(t, 51.5, 52.3))
        lh = int(610 * max(.05, s)); lg = scaled(LOGO, lh)
        lg = lg.rotate(math.sin(t * 2.2) * 2.2, resample=Image.BICUBIC, expand=True)
        fr.alpha_composite(lg, ((W - lg.width) // 2, 292 + int(math.sin(t * 2.6) * 9)))
        f = font(46); txt = "আবার দেখা হবে!"
        ty = 982 + math.sin(t * 3.4) * 5
        d.text(((W - d.textlength(txt, font=f)) / 2, ty), txt, font=f, fill=(110, 66, 28, 255))
        for i in range(6):  # paw prints appear walking L->R
            appear = seg(t, 51.7 + i * .32, 52.0 + i * .32)
            if appear > 0:
                paw_print(d, 110 + i * 102, 1135 - (i % 2) * 34, .8 * back_out(appear),
                          color=(110, 66, 28, int(200 * appear)), leaf=(i == 5))
        paw_print(d, 105, 180, .7, color=(110, 66, 28, 130), leaf=True)
        return fr

    parallax_fg(fr, t, drift)
    return fr

def frame_at(t):
    scene = camera_zoom(scene_at(t), t)
    d = ImageDraw.Draw(scene, "RGBA")
    foreground_grass(d, t)
    title_card(d, t)
    subtitle(d, t)
    return scene.convert("RGB")

def thumbnail():
    fr = frame_at(36.5)
    d = ImageDraw.Draw(fr, "RGBA")
    f = font(76); y = 44
    for ln in ["গায়ে ফুঁ", "দিলো পুচু?!"]:
        tw = d.textlength(ln, font=f)
        d.rounded_rectangle([(W - tw) / 2 - 28, y - 10, (W + tw) / 2 + 28, y + 104], 28,
                            fill=(255, 214, 64, 248), outline=(110, 66, 28, 255), width=6)
        d.text(((W - tw) / 2, y), ln, font=f, fill=(84, 40, 8, 255)); y += 122
    fr.save(OUT / "thumbnail-v2.png")

CONTACT_TIMES = [1.5, 4.0, 7.1, 9.5, 12.0, 15.6, 18.2, 21.0, 25.2, 28.5, 35.8, 39.6, 42.5, 46.8, 50.3, 52.8]
def contact_sheet():
    cols, rows, tw, th = 4, 4, 270, 480
    sheet = Image.new("RGB", (cols * tw, rows * (th + 26)), (24, 24, 24))
    d = ImageDraw.Draw(sheet)
    for i, tt in enumerate(CONTACT_TIMES):
        im = frame_at(tt).resize((tw, th), Image.LANCZOS)
        x, y = (i % cols) * tw, (i // cols) * (th + 26)
        sheet.paste(im, (x, y + 26)); d.text((x + 8, y + 5), f"t={tt}s", fill=(255, 255, 120))
    sheet.save(OUT / "contact-sheet-v2.png")

def main():
    if "--thumb" in sys.argv: thumbnail(); print("thumbnail-v2 ok"); return
    if "--contact" in sys.argv: contact_sheet(); print("contact-sheet-v2 ok"); return
    if "--still" in sys.argv:
        tt = float(sys.argv[sys.argv.index("--still") + 1])
        frame_at(tt).save(OUT / f"still-v2-{tt}.png"); print("still", tt); return
    thumbnail(); contact_sheet()
    cmd = ["ffmpeg", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
           "-r", str(FPS), "-i", "-", "-an", "-c:v", "libx264", "-pix_fmt", "yuv420p",
           "-crf", "19", "-preset", "medium", str(OUT / "video-only-v2.mp4")]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=subprocess.DEVNULL)
    for i in range(int(DUR * FPS)):
        proc.stdin.write(frame_at(i / FPS).tobytes())
        if i % 240 == 0: print(f"frame {i}", flush=True)
    proc.stdin.close(); proc.wait()
    print("video-only-v2 rc", proc.returncode)

if __name__ == "__main__":
    main()
