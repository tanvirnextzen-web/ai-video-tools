#!/usr/bin/env python3
"""Ep09 storyboard contact sheet: 8 panels, beats + dialogue timing.
Audio: Puchu=Zephyr 8.0s total, Arif=Puck 6.0s total (line splits in SCRIPT.md)."""
import os
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.expanduser("~/workspace/video-tools/cartoon")
A = os.path.join(ROOT, "assets-library")
OUT = os.path.join(ROOT, "episodes/ep09-bhulur-har/storyboard.jpg")
FB = "/usr/share/fonts/truetype/noto/NotoSansBengali-Bold.ttf"
FR = "/usr/share/fonts/truetype/noto/NotoSansBengali-Regular.ttf"

PW, PH, CAP = 480, 640, 190


def load(rel, h):
    im = Image.open(os.path.join(A, rel)).convert("RGBA")
    w = int(im.width * h / im.height)
    return im.resize((w, h), Image.LANCZOS)


def panel():
    bg = Image.open(os.path.join(A, "backgrounds/bg-uthan-new.png")).convert("RGB")
    # centre crop to 3:4
    w = bg.height * 3 // 4
    x = (bg.width - w) // 2
    return bg.crop((x, 0, x + w, bg.height)).resize((PW, PH), Image.LANCZOS).convert("RGBA")


def put(base, im, cx, ground, flip=False):
    if flip:
        im = im.transpose(Image.FLIP_LEFT_RIGHT)
    d = ImageDraw.Draw(base, "RGBA")
    sw = int(im.width * 0.8)
    d.ellipse((cx - sw // 2, ground - 14, cx + sw // 2, ground + 10), fill=(60, 40, 20, 70))
    base.alpha_composite(im, (cx - im.width // 2, ground - im.height))


def bone(base, cx, cy, s=1.0, angle=0):
    im = Image.new("RGBA", (120, 56), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((22, 20, 98, 36), 8, fill=(250, 244, 225, 255), outline=(90, 60, 30, 255), width=3)
    for ex in (22, 98):
        for ey in (16, 40):
            d.ellipse((ex - 15, ey - 15, ex + 15, ey + 15), fill=(250, 244, 225, 255), outline=(90, 60, 30, 255), width=3)
    im = im.resize((int(120 * s), int(56 * s)), Image.LANCZOS).rotate(angle, expand=True, resample=Image.BICUBIC)
    base.alpha_composite(im, (cx - im.width // 2, cy - im.height // 2))


def dirt(base, cx, cy, n=14):
    d = ImageDraw.Draw(base, "RGBA")
    import random
    random.seed(cx + cy)
    for _ in range(n):
        x, y = cx + random.randint(-70, 70), cy + random.randint(-46, 10)
        r = random.randint(3, 8)
        d.ellipse((x - r, y - r, x + r, y + r), fill=(110, 76, 42, 230))


# (time, title, dialogue lines, builder)
def b1(p):
    put(p, load("expressions/bhulu-s3-neutral.png", 250), 150, 560)
    bone(p, 250, 585, 0.8); dirt(p, 250, 600, 10)
    put(p, load("characters/puchu-sit-s5.png", 210), 380, 560)

def b2(p):
    put(p, load("characters/puchu-run-s5-1.png", 200), 170, 560)
    dirt(p, 250, 540, 20)
    put(p, load("expressions/arif-s3-shocked.png", 330), 370, 570)
    dirt(p, 370, 330, 8)

def b3(p):
    put(p, load("characters/puchu-sit-s5.png", 230), 170, 560)
    bone(p, 255, 430, 1.0, 25)
    put(p, load("expressions/bhulu-s3-shocked.png", 250), 385, 560)

def b4(p):
    put(p, load("characters/puchu-run-s5-1.png", 210), 305, 540)
    bone(p, 380, 450, 0.85, -20)
    put(p, load("expressions/bhulu-s3-angry.png", 260), 130, 560)

def b5(p):
    put(p, load("props/prop-hay-basket.png", 240), 190, 575)
    put(p, load("characters/puchu-sit-s5.png", 150), 190, 430)
    put(p, load("expressions/arif-s3-confused.png", 320), 390, 570)

def b6(p):
    put(p, load("props/prop-hay-basket.png", 230), 150, 575)
    put(p, load("expressions/bhulu-s3-angry.png", 240), 150, 430)
    put(p, load("expressions/arif-s3-shocked.png", 330), 370, 570)
    bone(p, 370, 255, 0.9, 15)

def b7(p):
    put(p, load("characters/arif-front.png", 360), 240, 575)
    put(p, load("characters/puchu-sit-s5.png", 200), 105, 560)
    put(p, load("expressions/bhulu-s3-sad.png", 230), 390, 560)
    bone(p, 240, 470, 0.8)

def b8(p):
    put(p, load("characters/puchu-sit-s5.png", 250), 160, 560)
    bone(p, 160, 500, 0.7)
    put(p, load("expressions/bhulu-s3-happy.png", 250), 360, 560)
    d = ImageDraw.Draw(p)
    d.rounded_rectangle((40, 60, 440, 150), 24, fill=(255, 193, 7), outline=(90, 50, 10), width=4)
    f = ImageFont.truetype(FB, 34)
    d.text((240, 105), "তুমি হলে কাকে দিতে?", font=f, fill=(60, 30, 0), anchor="mm")


PANELS = [
    ("0.0–6.0", "১. হুক: ভুলু হাড় পোঁতে, পুচু দেখে", "পুচু 3.8–5.3: “হাড়টা কোথায় গেল?!”", b1),
    ("6.0–13.0", "২. পুচু খোঁড়ে, মাটি আরিফের মুখে", "পুচু 6.5–7.7: “খুঁড়ে বের করি!”\nআরিফ 10.5–11.7: “পুচু, মুখে মাটি!”", b2),
    ("13.0–20.0", "৩. হাড় বেরোলো! ভুলু অবাক", "পুচু 14.0–14.8: “পেয়ে গেছি!”\nআরিফ 17.0–18.2: “ওটা ভুলুর হাড়!”", b3),
    ("20.0–27.0", "৪. ধাওয়া: ভুলু রেগে পেছনে", "পুচু 21.0–22.3: “ভুলু, ধরতে পারবি?”", b4),
    ("27.0–34.0", "৫. পুচু ঝুড়িতে লুকায়", "আরিফ 29.0–30.1: “ঝুড়িতে লুকালি?”", b5),
    ("34.0–41.0", "৬. ঝুড়ি উল্টে হাড় আরিফের মাথায়", "আরিফ 38.5–39.4: “মাথায় হাড়!”", b6),
    ("41.0–47.0", "৭. আরিফ ভাগ করে দেয়", "পুচু 42.0–43.0: “ভাগ করে খাই?”\nআরিফ 44.5–46.1: “দুজনে ভাগ করে নে!”", b7),
    ("47.0–52.0", "৮. শেষ লাইন + কমেন্ট প্রশ্ন", "পুচু 47.3–49.5: “সোজাসুজি বুঝলে কি\nআর পুচু হতাম?!”", b8),
]


def main():
    sheet = Image.new("RGB", (PW * 4, (PH + CAP) * 2), (250, 244, 225))
    ft = ImageFont.truetype(FB, 27)
    fd = ImageFont.truetype(FR, 24)
    ftime = ImageFont.truetype(FB, 24)
    for i, (tm, title, dlg, build) in enumerate(PANELS):
        p = panel()
        build(p)
        x, y = (i % 4) * PW, (i // 4) * (PH + CAP)
        sheet.paste(p.convert("RGB"), (x, y))
        d = ImageDraw.Draw(sheet)
        d.rectangle((x, y + PH, x + PW, y + PH + CAP), fill=(255, 251, 240), outline=(180, 150, 110), width=2)
        d.rounded_rectangle((x + 12, y + 12, x + 150, y + 52), 12, fill=(40, 40, 40))
        d.text((x + 81, y + 32), tm, font=ftime, fill=(255, 255, 255), anchor="mm")
        d.text((x + 16, y + PH + 14), title, font=ft, fill=(70, 40, 10))
        d.multiline_text((x + 16, y + PH + 58), dlg, font=fd, fill=(40, 40, 40), spacing=6)
    sheet.save(OUT, quality=90)
    print(OUT, sheet.size)


if __name__ == "__main__":
    main()
