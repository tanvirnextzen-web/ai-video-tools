#!/usr/bin/env python3
"""Ep05 গায়ে ফুঁ দিলো পুচু?! — PIL compositor, 720x1280 24fps, 54s.
Visual + karaoke subtitle + SFX/BGM cut (voice pending: no browser/TTS in this run).
Motion: ease-out entrances, back-overshoot hero flight, 50ms-stagger leaves,
contact shadows, breathing squash, blink overlays on front poses."""
import math, subprocess, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = Path(__file__).resolve().parents[2]          # cartoon/
OUT = Path(__file__).resolve().parent
W, H, FPS, DUR = 720, 1280, 24, 54.0
FONT = "/usr/share/fonts/truetype/noto/NotoSansBengali-Bold.ttf"
FONT_R = "/usr/share/fonts/truetype/noto/NotoSansBengali-Regular.ttf"

def font(sz, bold=True): return ImageFont.truetype(FONT if bold else FONT_R, sz)
def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def seg(t, a, b): return clamp((t - a) / (b - a)) if b > a else 1.0
def ease_out(x): return 1 - (1 - x) ** 3
def ease_inout(x): return x * x * (3 - 2 * x)
def back_out(x, s=1.9): return 1 + (s + 1) * (x - 1) ** 3 + s * (x - 1) ** 2
def lerp(a, b, x): return a + (b - a) * x
def bounce(x):  # landing bounce 0..1
    return abs(math.sin(x * math.pi * 2.2)) * (1 - x) ** 1.5

# ---------- assets ----------
def load(p): return Image.open(ROOT / p).convert("RGBA")
BG_BIG = load("assets-library/backgrounds/bg-uthan-new.png").resize((2276, 1280), Image.LANCZOS)
LOGO = load("branding/logo.webp")
# crop logo oval out of cream sheet (approx bbox of artwork)
LOGO = LOGO.crop((480, 110, 1620, 1080))
_mask = Image.new("L", LOGO.size, 0); ImageDraw.Draw(_mask).ellipse([6, 6, LOGO.width - 6, LOGO.height - 6], fill=255)
LOGO.putalpha(_mask)
BASKET = load("assets-library/props/prop-kolshi-basket.png")
EXPR = {n: load(f"assets-library/expressions/{n}.png") for n in
        ["arif-idle", "arif-idle", "arif-laughing", "arif-shocked", "arif-confused",
         "puchu-idle", "puchu-happy", "puchu-laughing", "puchu-confused", "puchu-angry", "puchu-wave"]}
FRONT = {"arif": load("assets-library/characters/arif-front.png"),
         "puchu": load("assets-library/characters/puchu-front.png")}
BLINK = {"arif": load("assets-library/expressions/arif-blink.png"),
         "puchu": load("assets-library/expressions/puchu-blink.png")}
_cache = {}
def scaled(img, h):
    key = (id(img), h)
    if key not in _cache:
        w = max(1, round(img.width * h / img.height))
        _cache[key] = img.resize((w, h), Image.LANCZOS)
    return _cache[key]

def shadow(d, cx, gy, w, alpha=110):
    d.ellipse([cx - w / 2, gy - 13, cx + w / 2, gy + 13], fill=(70, 45, 20, int(alpha*.55)))
    d.ellipse([cx - w / 3, gy - 9, cx + w / 3, gy + 9], fill=(60, 38, 16, int(alpha*.6)))

def paste_char(frame, img, cx, bottom, h, rot=0.0, squash=1.0, flip=False, blink=None, t=0.0):
    """bottom-center anchor; breathing squash; blink overlay for front poses."""
    breathe = 1 + 0.012 * math.sin(t * 2.4 + cx * 0.01)
    im = scaled(img, int(h * breathe * squash))
    if flip: im = im.transpose(Image.FLIP_LEFT_RIGHT)
    if blink is not None and (t % 3.7) < 0.16:      # ~4 frames every 3.7s
        bl = scaled(blink, im.height)
        if flip: bl = bl.transpose(Image.FLIP_LEFT_RIGHT)
        im = im.copy(); im.alpha_composite(bl, ((im.width - bl.width) // 2, 0))
    if rot:
        im = im.rotate(rot, resample=Image.BICUBIC, expand=True)
    frame.alpha_composite(im, (int(cx - im.width / 2), int(bottom - im.height)))
    return im.width

# ---------- drawn props (no library asset exists for these; flat outlined style) ----------
def mango(d, cx, cy, r=34, rot=0):
    d.ellipse([cx - r * .82, cy - r, cx + r * .82, cy + r], fill=(245, 166, 35, 255), outline=(146, 84, 10, 255), width=4)
    d.ellipse([cx - r * .55, cy - r * .75, cx - r * .05, cy - r * .15], fill=(255, 205, 92, 200))
    d.line([cx, cy - r, cx + 8, cy - r - 16], fill=(90, 58, 20, 255), width=6)
    d.polygon([(cx + 6, cy - r - 14), (cx + 44, cy - r - 30), (cx + 14, cy - r + 2)], fill=(62, 140, 52, 255), outline=(34, 90, 30, 255))

def branch(d, x0, y0, shake=0.0):
    pts = [(x0 + shake, y0), (x0 + 150, y0 - 46 + shake), (x0 + 330, y0 - 70), (720, y0 - 60)]
    d.line(pts, fill=(96, 60, 30, 255), width=26, joint="curve")
    d.line(pts, fill=(122, 80, 42, 255), width=18, joint="curve")
    greens=[(64,138,54),(84,164,66),(52,122,48),(104,180,78)]
    for i in range(26):
        lx=(i*67)%560-30; ly=-118+((i*41)%105); sway=math.sin(i*1.7)*4+shake; r=30+(i%4)*9
        d.ellipse([x0+lx-r+sway,y0+ly-r*.55,x0+lx+r+sway,y0+ly+r*.55],fill=greens[i%4]+(238,),outline=(40,100,36,200),width=2)

def hand_fan(d, cx, cy, ang):
    # palm-leaf fan: semicircle + ribs + handle, rotated by drawing in local coords
    a = math.radians(ang); ca, sa = math.cos(a), math.sin(a)
    def P(x, y): return (cx + x * ca - y * sa, cy + x * sa + y * ca)
    pts = [P(95 * math.cos(math.radians(v)), -95 * math.sin(math.radians(v))) for v in range(0, 181, 15)]
    d.polygon(pts + [P(0, 0)], fill=(232, 196, 120, 255), outline=(150, 104, 44, 255), width=4)
    for v in range(15, 180, 24):
        d.line([P(0, 0), P(92 * math.cos(math.radians(v)), -92 * math.sin(math.radians(v)))], fill=(180, 138, 70, 255), width=3)
    d.line([P(0, 0), P(0, 78)], fill=(120, 76, 34, 255), width=11)

def table_fan(frame, d, cx, cy, t, on=True):
    d.line([cx, cy + 60, cx, cy + 210], fill=(70, 80, 92, 255), width=16)
    d.ellipse([cx - 62, cy + 198, cx + 62, cy + 226], fill=(70, 80, 92, 255))
    if on:
        for i in range(3):
            a = t * 22 + i * 2.094
            bx, by = cx + 58 * math.cos(a), cy + 58 * math.sin(a)
            d.ellipse([bx - 46, by - 30, bx + 46, by + 30], fill=(168, 200, 222, 190), outline=(90, 120, 150, 255), width=3)
    for r in (104, 82, 58, 34):
        d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=(96, 108, 124, 255), width=4)
    for v in range(0, 360, 30):
        a = math.radians(v); d.line([cx, cy, cx + 104 * math.cos(a), cy + 104 * math.sin(a)], fill=(120, 132, 148, 160), width=2)
    d.ellipse([cx - 22, cy - 22, cx + 22, cy + 22], fill=(214, 84, 60, 255), outline=(120, 40, 26, 255), width=3)

def banana_leaf(d, cx, cy, rot, scale=1.0):
    a = math.radians(rot); ca, sa = math.cos(a), math.sin(a)
    def P(x, y): return (cx + (x * ca - y * sa) * scale, cy + (x * sa + y * ca) * scale)
    pts = [P(-190, 0), P(-90, -88), P(70, -104), P(205, -28), P(215, 6), P(80, 66), P(-80, 78)]
    d.polygon(pts, fill=(58, 158, 66, 255), outline=(30, 96, 38, 255), width=5)
    d.line([P(-190, 0), P(212, -6)], fill=(34, 110, 44, 255), width=7)
    for x in range(-140, 190, 46):
        d.line([P(x, -4), P(x + 26, -62)], fill=(40, 126, 52, 200), width=3)
        d.line([P(x, 2), P(x + 24, 48)], fill=(40, 126, 52, 200), width=3)

def wind(d, x0, y0, t, n=5, direction=1, span=340):
    for i in range(n):
        yy = y0 + (i - n // 2) * 52 + math.sin(t * 9 + i) * 8
        ph = ((t * 1.6 + i * 0.23) % 1.0)
        xx = x0 + direction * ph * span
        ln = 90 * (1 - ph * .4)
        d.arc([xx - ln, yy - 16, xx + ln, yy + 16], 180 if direction > 0 else 0, 340 if direction > 0 else 160,
              fill=(255, 255, 255, int(210 * (1 - ph))), width=6)

def falling_leaves(d, t, t0, cx, cy, n=7):
    for i in range(n):  # 50ms stagger
        lt = t - t0 - i * 0.05
        if 0 <= lt < 2.2:
            x = cx + (i - n // 2) * 62 + math.sin(lt * 5 + i) * 34
            y = cy + lt * 230
            d.ellipse([x - 17, y - 8, x + 17, y + 8], fill=(84, 164, 66, 235), outline=(44, 104, 38, 255), width=2)

def paw_print(d, cx, cy, s=1.0, color=(96, 62, 30, 190), leaf=False):
    d.ellipse([cx - 26 * s, cy - 16 * s, cx + 26 * s, cy + 24 * s], fill=color)
    for dx, dy in [(-38, -26), (-14, -40), (12, -40), (36, -24)]:
        d.ellipse([cx + (dx - 11) * s, cy + (dy - 13) * s, cx + (dx + 11) * s, cy + (dy + 13) * s], fill=color)
    if leaf:  # mango-leaf veins over the pad = hidden paw
        d.line([cx, cy - 14 * s, cx, cy + 22 * s], fill=(70, 140, 60, 220), width=max(2, int(3 * s)))

def stars(d, cx, cy, r, t):
    for i in range(6):
        a = i * 1.047 + t * 2
        x, y = cx + r * math.cos(a), cy + r * .6 * math.sin(a)
        d.polygon([(x, y - 18), (x + 6, y - 5), (x + 19, y - 4), (x + 8, y + 4), (x + 11, y + 17),
                   (x, y + 8), (x - 11, y + 17), (x - 8, y + 4), (x - 19, y - 4), (x - 6, y - 5)],
                  fill=(255, 206, 54, 255), outline=(180, 120, 10, 255), width=2)

# ---------- dialogue / karaoke ----------
LINES = [  # start, end, speaker, text
    (0.4, 2.8, "পুচু", "আর একটু ফুঁ!"),
    (3.4, 5.0, "পুচু", "আমটা আমার চাই!"),
    (5.1, 6.6, "আরিফ", "গাছে উঠতে পারবি?"),
    (6.7, 8.2, "পুচু", "উঠবো কেন, উড়বো!"),
    (8.6, 11.2, "আরিফ", "তুই তো গায়ে ফুঁ দিয়ে বেড়াস!"),
    (11.4, 13.8, "পুচু", "ফুঁ দিলেই উড়বো?"),
    (18.6, 20.9, "আরিফ", "বেলুন হলি নাকি?"),
    (27.6, 29.9, "পুচু", "হাওয়া উল্টা কেন?"),
    (44.3, 46.0, "আরিফ", "আম তো পেলাম!"),
    (46.2, 47.8, "পুচু", "আমারটা কই?"),
    (48.0, 49.4, "আরিফ", "গায়ে ফুঁ দে!"),
    (49.6, 51.4, "পুচু", "সোজাসুজি বুঝলে কি আর পুচু হতাম?!"),
]
def subtitle(d, t):
    for a, b, who, text in LINES:
        if a <= t <= b:
            words = text.split()
            # wrap to <=2 lines by width
            f = font(46)
            lines, cur = [], ""
            for w_ in words:
                trial = (cur + " " + w_).strip()
                if d.textlength(trial, font=f) > 600 and cur:
                    lines.append(cur); cur = w_
                else: cur = trial
            lines.append(cur)
            prog = seg(t, a, b)
            active = min(len(words) - 1, int(prog * len(words)))
            lh, pad = 62, 26
            box_h = lh * len(lines) + pad
            y1 = 1218; y0 = y1 - box_h
            pop = back_out(seg(t, a, a + 0.28))
            d.rounded_rectangle([36, y0, W - 36, y1], 34, fill=(255, 252, 244, 242), outline=(110, 66, 28, 255), width=5)
            chip = (238, 122, 26) if who == "পুচু" else (16, 138, 140)
            d.rounded_rectangle([56, y0 - 30, 56 + d.textlength(who, font=font(34)) + 36, y0 + 16], 20, fill=chip + (255,))
            d.text((74, y0 - 26), who, font=font(34), fill=(255, 255, 255, 255))
            wi = 0
            for li, line in enumerate(lines):
                lw = [d.textlength(w_ + " ", font=f) for w_ in line.split()]
                x = (W - sum(lw)) / 2 + 8
                for w_, ww in zip(line.split(), lw):
                    col = (232, 140, 0, 255) if wi == active else (52, 34, 18, 255)
                    if wi == active:
                        d.rounded_rectangle([x - 6, y0 + 12 + li * lh, x + ww - 8, y0 + 12 + li * lh + 56], 14, fill=(255, 224, 92, 255))
                    d.text((x, y0 + 14 + li * lh), w_, font=f, fill=col)
                    x += ww; wi += 1
            return

def title_card(d, t):
    if t < 3.0:
        f = font(58); txt = "গায়ে ফুঁ দিলো পুচু?!"
        tw = d.textlength(txt, font=f)
        y = 56 + (1 - ease_out(seg(t, 0, .5))) * -90
        d.rounded_rectangle([(W - tw) / 2 - 30, y - 14, (W + tw) / 2 + 30, y + 84], 30,
                            fill=(255, 214, 64, 245), outline=(110, 66, 28, 255), width=5)
        d.text(((W - tw) / 2, y), txt, font=f, fill=(84, 40, 8, 255))

GROUND = 1035
def bg_frame(t, camx):
    x = int(max(0, min(BG_BIG.width - W, camx)))
    return BG_BIG.crop((x, 0, x + W, H)).copy()

def frame_at(t):
    # camera: wide uthan early, tree side later, slow drift (ambient)
    if t < 3: cam = lerp(1240, 1180, ease_out(seg(t, 0, 3)))
    elif t < 14: cam = lerp(760, 980, ease_inout(seg(t, 3, 14)))
    elif t < 32: cam = lerp(980, 1080, ease_inout(seg(t, 14, 32)))
    else: cam = lerp(1080, 1220, ease_inout(seg(t, 32, 44)))
    cam += math.sin(t * .5) * 6
    fr = bg_frame(t, cam); d = ImageDraw.Draw(fr, "RGBA")
    # ambient leaves sway top-right
    for i in range(5):
        lx = 560 + i * 36 + math.sin(t * 1.3 + i * 1.4) * 10
        d.ellipse([lx - 26, 26 + (i % 2) * 30, lx + 26, 62 + (i % 2) * 30], fill=(76, 156, 62, 150))

    if t < 3:  # HOOK: Puchu mid-air, puffed, mango inches away
        branch(d, 250, 300, shake=math.sin(t * 6) * 3)
        mango(d, 478, 428, 46)
        bob = math.sin(t * 5) * 14
        puff = 1 + .16 * math.sin(t * 7)
        for dx, dy, r in [(-95, -150, 52), (95, -160, 56), (0, -215, 60), (-110, -60, 44), (110, -60, 44)]:
            d.ellipse([330 + dx * puff - r, 640 + dy + bob - r, 330 + dx * puff + r, 640 + dy + bob + r], fill=(255, 255, 255, 62))
        shadow(d, 340, GROUND + 30, 190, 70)
        paste_char(fr, EXPR["puchu-angry"], 345, 660 + bob, int(330 * puff), rot=-14 + math.sin(t * 5) * 5, t=t)
        wind(d, 120, 520, t, n=4, span=260)
        title_card(d, t)
        # intro logo bug pop
        s = back_out(seg(t, .2, .8)); lh = int(120 * max(.01, s))
        lg = scaled(LOGO, lh); fr.alpha_composite(lg, (18, 150))
    elif t < 14:  # WANT + OBSTACLE
        branch(d, 300, 270)
        mango(d, 590, 352, 42); mango(d, 500, 330, 34)
        # Arif enters right -> center-right, Puchu travels left -> center
        ax = lerp(820, 520, ease_out(seg(t, 3.2, 5.2)))
        px = lerp(-90, 225, ease_out(seg(t, 3.0, 4.6)))
        hop = abs(math.sin(seg(t, 3.0, 4.6) * math.pi * 3)) * 26 if t < 4.6 else 0
        shadow(d, ax, GROUND, 210); shadow(d, px, GROUND, 170)
        aimg = EXPR["arif-idle"] if t < 8.4 else EXPR["arif-laughing"]
        if 8.4 <= t: aimg = EXPR["arif-idle"]
        paste_char(fr, aimg, ax, GROUND, 470, t=t)
        pimg = EXPR["puchu-idle"] if t < 6.6 else EXPR["puchu-happy"]
        if t >= 11.4:  # idea: eyes light, hop with overshoot
            hop = back_out(seg(t, 11.4, 12.1)) * 60 - seg(t, 12.1, 13.0) * 60
            pimg = EXPR["puchu-happy"]
            stars(d, px, GROUND - 330, 95, t)
        paste_char(fr, pimg, px, GROUND - max(0, hop), 300, rot=math.sin(t * 3) * 2, t=t)
    elif t < 22:  # TRY1 hand fan -> puff ball roll
        branch(d, 320, 260); mango(d, 600, 342, 40)
        shadow(d, 540, GROUND, 210)
        paste_char(fr, EXPR["arif-laughing"] if t > 17.6 else EXPR["arif-idle"], 540, GROUND - (bounce(seg(t, 17.8, 20.5)) * 34 if t > 17.8 else 0), 470, t=t)
        if t < 16.5:  # fanning own belly
            shadow(d, 225, GROUND, 180)
            puff = 1 + .3 * ease_out(seg(t, 14.6, 16.5))
            paste_char(fr, EXPR["puchu-angry"], 225, GROUND, int(300 * puff), squash=2 - puff, t=t)
            hand_fan(d, 330, 830, -38 + math.sin(t * 13) * 34)
            wind(d, 330, 860, t, n=3, direction=-1, span=150)
        else:  # rolls across, travel + rotation, squash on bounce
            p = ease_inout(seg(t, 16.5, 19.6))
            px = lerp(225, 430, p); py = GROUND - bounce(seg(t, 16.5, 19.6)) * 90
            shadow(d, px, GROUND, 190)
            paste_char(fr, EXPR["puchu-confused"], px, py, 330, rot=-p * 340, squash=.92, t=t)
            falling_leaves(d, t, 16.6, 300, 760, n=5)
    elif t < 32:  # TRY2 table fan blows Puchu backward into basket
        branch(d, 330, 255); mango(d, 605, 338, 40)
        shadow(d, 150, GROUND, 190)
        table_fan(fr, d, 140, 800, t, on=t > 22.6)
        shadow(d, 520, GROUND, 230)  # Arif watches right, steps back
        paste_char(fr, EXPR["arif-shocked"] if 25.5 < t < 28 else EXPR["arif-idle"], 585, GROUND, 460, t=t)
        # basket waiting center-right
        if t < 26.6:
            bk = scaled(BASKET, 190); fr.alpha_composite(bk, (400, GROUND - 175))
        if t < 26.6:
            p = ease_in(seg(t, 23.2, 26.6)) if False else seg(t, 23.2, 26.6) ** 1.6
            px = lerp(320, 495, p)
            shadow(d, px, GROUND, 170)
            paste_char(fr, EXPR["puchu-angry"], px, GROUND - math.sin(p * math.pi) * 40, 300, rot=p * 26, t=t)
            wind(d, 255, 800, t, n=6, span=330)
        else:  # in basket, basket flips to hat
            settle = bounce(seg(t, 26.6, 28.2))
            shadow(d, 495, GROUND, 210)
            paste_char(fr, EXPR["puchu-confused"], 495, GROUND - 60 - settle * 26, 310, rot=math.sin(t * 4) * 3, t=t)
            hat = scaled(BASKET, 215).rotate(168 + math.sin(t * 4) * 5, resample=Image.BICUBIC, expand=True)
            fr.alpha_composite(hat, (int(495 - hat.width / 2), int(GROUND - 60 - settle * 26 - 330)))
            stars(d, 495, GROUND - 400, 105, t)
            wind(d, 255, 800, t, n=4, span=260)
    elif t < 44:  # TRY3 banana-leaf sail flight, spiral, mangoes on Arif
        shake = math.sin(t * 26) * 7 if 37.8 < t < 41.5 else math.sin(t * 2) * 2
        branch(d, 250, 330, shake=shake)
        mango(d, 575, 408, 44)
        shadow(d, 470, GROUND, 215)
        paste_char(fr, EXPR["arif-shocked"] if t > 38.6 else EXPR["arif-idle"], 470,
                   GROUND + (bounce(seg(t, 39.0, 40.2)) * 16 if t > 39 else 0), 475, t=t)
        table_fan(fr, d, 125, 830, t, on=32.4 < t < 40)
        if t < 38.2:  # spiral flight with overshoot
            p = seg(t, 33.0, 38.2); e = ease_inout(p)
            px = lerp(300, 500, e) + math.sin(p * math.pi * 4) * 95 * (1 - p)
            py = lerp(GROUND - 300, 470, back_out(p, 1.2)) + math.cos(p * math.pi * 4) * 42 * (1 - p)
            shadow(d, px, GROUND, int(190 * (1 - p * .55)), int(110 * (1 - p * .6)))
            banana_leaf(d, px - 30, py - 190, -24 + math.sin(t * 6) * 13, 1.05)
            paste_char(fr, EXPR["puchu-laughing"], px, py, 320, rot=-18 + math.sin(p * math.pi * 4) * 20, t=t)
            wind(d, 240, 690, t, n=5, span=250)
            falling_leaves(d, t, 36.8, 480, 330, n=7)
        else:  # stuck on branch, upside-ish
            sway = math.sin(t * 3.2) * 7
            banana_leaf(d, 470, 300, 32 + sway, .95)
            paste_char(fr, EXPR["puchu-confused"], 520, 560 + sway, 315, rot=158 + sway, t=t)
            falling_leaves(d, t, 38.3, 500, 360, n=7)
        # 3 mangoes fall staggered onto Arif head
        for i, t0 in enumerate([38.9, 39.45, 40.0]):
            if t >= t0:
                fp = seg(t, t0, t0 + .42)
                my = lerp(400, GROUND - 500, fp * fp)
                mx = 470 + (i - 1) * 44
                if fp >= 1:  # bounce off to ground beside him
                    bp = seg(t, t0 + .42, t0 + 1.15)
                    mx += (i - 1 if i != 1 else 1) * bp * 130
                    my = (GROUND - 500) + bp * 470 - bounce(bp) * 120
                mango(d, mx, my, 38)
                if .42 <= t - t0 < .8: stars(d, 470, GROUND - 520, 90, t)
    elif t < 51.5:  # TAG
        branch(d, 250, 330, shake=math.sin(t * 2) * 2)
        shadow(d, 300, GROUND, 220)
        paste_char(fr, EXPR["arif-idle"], 300, GROUND, 480, t=t)
        mango(d, 415, GROUND - 255, 42)  # mango in hand
        d.ellipse([428, GROUND - 378, 468, GROUND - 338], fill=(255, 240, 200, 0))
        sway = math.sin(t * 3) * 6
        paste_char(fr, EXPR["puchu-confused"] if t < 49.6 else EXPR["puchu-happy"], 545, 575 + sway, 315, rot=162 + sway, t=t)
        # hidden paw: mango-leaf paw print on ground (from 44s)
        paw_print(d, 120, 1095, .85, color=(110, 76, 38, 150), leaf=True)
        if t > 48.6:  # leaf falls on Puchu face
            lp = ease_inout(seg(t, 48.6, 49.5))
            ly = lerp(330, 500, lp); lx = lerp(610, 545, lp) + math.sin(lp * 9) * 22
            d.ellipse([lx - 58, ly - 30, lx + 58, ly + 30], fill=(70, 158, 62, 255), outline=(38, 100, 36, 255), width=4)
            d.line([lx - 52, ly, lx + 52, ly], fill=(38, 104, 40, 255), width=4)
        if t > 49.6: stars(d, 545, 430, 100, t)
    else:  # OUTRO logo + paw
        fr = Image.new("RGBA", (W, H), (250, 243, 226, 255)); d = ImageDraw.Draw(fr, "RGBA")
        s = back_out(seg(t, 51.5, 52.3))
        lh = int(620 * max(.05, s)); lg = scaled(LOGO, lh)
        fr.alpha_composite(lg, ((W - lg.width) // 2, 300))
        f = font(44); txt = "আবার দেখা হবে!"
        d.text(((W - d.textlength(txt, font=f)) / 2, 985), txt, font=f, fill=(110, 66, 28, 255))
        paw_print(d, 600, 1120, 1.0, color=(110, 66, 28, 200))
        paw_print(d, 105, 180, .7, color=(110, 66, 28, 130), leaf=True)
        return fr.convert("RGB")
    d = ImageDraw.Draw(fr, "RGBA")
    subtitle(d, t)
    return fr.convert("RGB")

def ease_in(x): return x * x

def thumbnail():
    fr = frame_at(36.5)  # mid-flight climax
    d = ImageDraw.Draw(fr, "RGBA")
    f = font(76); lines = ["গায়ে ফুঁ", "দিলো পুচু?!"]
    y = 44
    for ln in lines:
        tw = d.textlength(ln, font=f)
        d.rounded_rectangle([(W - tw) / 2 - 28, y - 10, (W + tw) / 2 + 28, y + 104], 28,
                            fill=(255, 214, 64, 248), outline=(110, 66, 28, 255), width=6)
        d.text(((W - tw) / 2, y), ln, font=f, fill=(84, 40, 8, 255)); y += 122
    fr.save(OUT / "thumbnail.png")

def main():
    if "--thumb" in sys.argv:
        thumbnail(); print("thumbnail ok"); return
    if "--still" in sys.argv:
        tt = float(sys.argv[sys.argv.index("--still") + 1])
        frame_at(tt).save(OUT / f"still-{tt}.png"); print("still", tt); return
    thumbnail()
    cmd = ["ffmpeg", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
           "-r", str(FPS), "-i", "-", "-an", "-c:v", "libx264", "-pix_fmt", "yuv420p",
           "-crf", "19", "-preset", "medium", str(OUT / "video-only.mp4")]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=subprocess.DEVNULL)
    for i in range(int(DUR * FPS)):
        proc.stdin.write(frame_at(i / FPS).tobytes())
        if i % 240 == 0: print(f"frame {i}", flush=True)
    proc.stdin.close(); proc.wait()
    print("video-only rc", proc.returncode)

if __name__ == "__main__":
    main()
