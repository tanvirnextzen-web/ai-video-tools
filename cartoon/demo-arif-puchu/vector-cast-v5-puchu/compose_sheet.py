from PIL import Image, ImageDraw, ImageFont
import pathlib
D = pathlib.Path(__file__).parent
HOME = pathlib.Path.home()

def trim(img, bg=(255, 246, 227), tol=18):
    img = img.convert("RGB")
    px = img.load(); w, h = img.size
    xs, ys = [], []
    for y in range(0, h, 2):
        for x in range(0, w, 2):
            r, g, b = px[x, y]
            if abs(r-bg[0]) + abs(g-bg[1]) + abs(b-bg[2]) > tol:
                xs.append(x); ys.append(y)
    box = (max(0, min(xs)-6), max(0, min(ys)-6), min(w, max(xs)+6), min(h, max(ys)+6))
    return img.crop(box)

old = Image.open(HOME / "workspace/video-tools/cartoon/characters/profile/puchu/model-sheet.webp").convert("RGB")
# panel 3 (right side profile) crop, then trim panel bg (#f7f1e2-ish)
old = old.crop((1075, 420, 1545, 920))
v4 = trim(Image.open(D.parent / "vector-cast-v4/vec-puchu.png").crop((100,200,600,635)))
v5 = trim(Image.open(D / "vec-puchu-v5.png").crop((100,250,600,635)))

H = 560
cols = []
for name, im in [("old illustrated (locked)", old), ("v4 vector (bhutka)", v4), ("v5 vector (natural)", v5)]:
    s = H / im.height
    cols.append((name, im.resize((int(im.width*s), H), Image.LANCZOS)))
    print(name, im.size, "->", cols[-1][1].size)

W = sum(c[1].width for c in cols) + 160
out = Image.new("RGB", (W, H + 170), "#fff6e3")
d = ImageDraw.Draw(out)
try:
    font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 30)
    small = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 22)
except Exception:
    font = small = ImageFont.load_default()
d.text((30, 22), "Puchu only: old locked vs v4 vs v5 — same height, candidate, not locked",
       fill="#333", font=small)
x = 40
for name, im in cols:
    out.paste(im, (x, 70))
    d.line([(x, 70+H), (x+im.width, 70+H)], fill="#c9a86a", width=3)
    d.text((x, 82+H), name, fill="#222", font=font)
    x += im.width + 40
out.save(D / "sheet.jpg", quality=90)
print("sheet", out.size)
