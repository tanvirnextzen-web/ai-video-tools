"""Karim Chacha cut-out proof: the LOCKED front sheet cut into rig parts (no redraw).

Pieces cut from assets-library/characters/karim-chacha-front.png (382x745):
  base     everything but his right arm (viewer's left: the free one; the gamchha arm stays)
  armU     sleeve + upper arm (shoulder -> elbow)      armL  forearm + hand (elbow -> hand)
Derived patches (NOT in the sheet, need Tanvir's lock): closed eyelids, three open mouths,
the torso outline where the sleeve was cut off, the elbow cap under the forearm.
Writes karim-cut.svg (layer names for `toon import`) and the part PNGs into parts/.
"""
import base64, io, json, math, pathlib
from PIL import Image, ImageDraw, ImageFilter

D = pathlib.Path(__file__).parent
SRC = D / "../../assets-library/characters/karim-chacha-front.png"
P = D / "parts"; P.mkdir(exist_ok=True)
im = Image.open(SRC).convert("RGBA")
W, H = im.size
INK = (46, 26, 16, 255)

# --- arm mask: left of the torso seam / shirt side (measured on a 3x grid) ---
# Below the sleeve the cut runs just inside the arm: the outline the arm shares with the shirt's
# side stays on the shirt (cut into the arm, it swung out with it as a loose line).
# (Round the tip of the shirt hem at y~497: inside the forearm's cut it swung out as a tick.)
SEAM = [(104, 212), (80, 255), (86, 300), (87, 368), (76, 374), (72, 440), (69, 486), (57, 491), (57, 506), (66, 512), (66, H)]
def region():
    m = Image.new("L", (W, H), 0)
    ImageDraw.Draw(m).polygon([(0, 205), (112, 205), *SEAM, (0, H)], fill=255)
    return m
REGION = region()
arm = Image.composite(im.split()[3], Image.new("L", (W, H), 0), REGION)
# hem line of the sleeve (15,343)-(85,368) splits the sleeve from the bare arm; elbow cut at y=440
def below(p, q, y_extra=0):
    m = Image.new("L", (W, H), 0)
    ImageDraw.Draw(m).polygon([(0, p[1] + y_extra), (p[0], p[1] + y_extra), (q[0], q[1] + y_extra), (W, q[1] + y_extra), (W, H), (0, H)], fill=255)
    return m
ELBOW_Y = 440
upper_m = Image.composite(arm, Image.new("L", (W, H), 0), Image.eval(below((0, ELBOW_Y + 6), (W, ELBOW_Y + 6)), lambda v: 255 - v))
lower_m = Image.composite(arm, Image.new("L", (W, H), 0), below((0, ELBOW_Y - 6), (W, ELBOW_Y - 6)))

def cut(mask):
    out = Image.new("RGBA", (W, H), (0, 0, 0, 0)); out.paste(im, (0, 0), mask); return out

# base: the sheet minus the arm, the torso's cut edge given its outline back
# (cleared over the whole arm region, not by the arm's alpha: its soft outline left a ghost arm)
base = im.copy(); base.putalpha(Image.composite(Image.new("L", (W, H), 0), im.split()[3], REGION))
ImageDraw.Draw(base).line([(92, 232), *SEAM[1:4]], fill=INK, width=3, joint="curve")
# (The gap between the forearm and the shirt is background in the sheet; the forearm's inner
# outline crossed the cut there and stayed behind as a speck when the arm swung away.)
_gap = Image.new("L", (W, H), 0); ImageDraw.Draw(_gap).rectangle([50, 445, 67, 512], fill=255)
base.putalpha(Image.composite(Image.new("L", (W, H), 0), base.split()[3], _gap))
# elbow cap: a skin disc with an ink rim under the forearm's cut, so a bent elbow has no notch
lower = cut(lower_m)
skin = im.getpixel((40, 420))
cap = Image.new("RGBA", (W, H), (0, 0, 0, 0)); cd = ImageDraw.Draw(cap)
EX, EY, ER = 38, ELBOW_Y, 20  # inside the arm's outline at rest (the forearm narrows on its inner side)
cd.ellipse([EX - ER, EY - ER, EX + ER, EY + ER], fill=skin, outline=INK, width=3)
lower = Image.alpha_composite(cap, lower)
upper = cut(upper_m)
def inner_outline(piece):
    """The upper arm's inner edge, where it touched the shirt, given its own line (only on the arm)."""
    line = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(line).line([(85, 370), (74, 376), (70, 446)], fill=INK, width=3, joint="curve")
    near = piece.split()[3].filter(ImageFilter.MaxFilter(5))
    line.putalpha(Image.composite(line.split()[3], Image.new("L", (W, H), 0), near))
    return Image.alpha_composite(piece, line)
upper = inner_outline(upper)

# --- face patches ---
def column_fill(box, y_top, y_bot):
    """Skin under a feature, painted by blending each column from the row above to the row below."""
    x0, y0, x1, y1 = box
    p = Image.new("RGBA", (W, H), (0, 0, 0, 0)); px = p.load(); src = im.load()
    for x in range(x0, x1):
        a, b = src[x, y_top], src[x, y_bot]
        for y in range(y0, y1):
            t = (y - y_top) / (y_bot - y_top)
            px[x, y] = tuple(round(a[i] + (b[i] - a[i]) * t) for i in range(3)) + (255,)
    return p
def feather(patch, ellipse, blur=1.6):
    m = Image.new("L", (W, H), 0); ImageDraw.Draw(m).ellipse(ellipse, fill=255)
    m = m.filter(ImageFilter.GaussianBlur(blur))
    a = Image.composite(patch.split()[3], Image.new("L", (W, H), 0), m); patch.putalpha(a); return patch

def closed_eyes():
    out = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    for cx in (157, 222):
        box = (cx - 20, 105, cx + 20, 130)
        p = feather(column_fill(box, 105, 130), (cx - 19, 106, cx + 19, 129))
        d = ImageDraw.Draw(p)
        # the lid: a soft downward arc with the lashes' weight, the outer corner a little heavier
        pts = [(cx - 17 + i * 34 / 16, 117 + 4.2 * math.sin(math.pi * i / 16)) for i in range(17)]
        d.line(pts, fill=INK, width=3, joint="curve")
        out = Image.alpha_composite(out, p)
    return out

def mouth(h):
    """Open mouth of height h under the moustache: skin over the closed lips, a dark opening,
    teeth under the moustache, tongue at the bottom, a lower-lip line."""
    # (skin from the chin row only: right under the moustache there is no skin to blend from,
    # and blending from the moustache's dark underside left a dirty patch)
    p = feather(column_fill((160, 174, 222, 190), 189, 190), (161, 172, 221, 191), 1.2)
    d = ImageDraw.Draw(p)
    w = 21 + h * 0.6
    top, bot = 175, 175 + h
    d.chord([190 - w, top - h * 0.9, 190 + w, bot], 0, 180, fill=(74, 28, 24, 255), outline=INK, width=2)
    if h >= 8:
        d.rectangle([190 - w * 0.62, top, 190 + w * 0.62, top + 2.2], fill=(246, 240, 228, 255))
        d.chord([190 - w * 0.55, bot - h * 0.55, 190 + w * 0.55, bot + h * 0.15], 180, 360, fill=(181, 82, 74, 255))
    d.arc([190 - w * 0.75, bot - 3, 190 + w * 0.75, bot + 5], 20, 160, fill=(150, 80, 66, 255), width=2)
    return p

def save(img, name):
    bb = img.getbbox(); crop = img.crop(bb); crop.save(P / f"{name}.png")
    return name, bb
def href(name):
    return "data:image/png;base64," + base64.b64encode((P / f"{name}.png").read_bytes()).decode()

pieces = {n: save(img, n) for n, img in [("base", base), ("armU", upper), ("armL", lower), ("eyesClosed", closed_eyes()),
                                         ("mouthB", mouth(6)), ("mouthC", mouth(10)), ("mouthD", mouth(14))]}
def image(name):
    _, (x0, y0, x1, y1) = pieces[name]
    return f"<image x='{x0}' y='{y0}' width='{x1 - x0}' height='{y1 - y0}' href='{href(name)}'/>"

OX, OY = 191, 742                    # ground origin: between the sandals
SH, EL, WR = (80, 258), (EX, EY), (30, 492)
svg = f"""<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 {W} {H}'>
<circle id='origin' cx='{OX}' cy='{OY}' r='2'/>
<line id='bone:body' x1='{OX}' y1='{OY}' x2='{OX}' y2='300'/>
<line id='bone:armU@body' x1='{SH[0]}' y1='{SH[1]}' x2='{EL[0]}' y2='{EL[1]}'/>
<line id='bone:armL@armU' x1='{EL[0]}' y1='{EL[1]}' x2='{WR[0]}' y2='{WR[1]}'/>
<g id='part:base@body'>{image("base")}</g>
<g id='part:armL@armL'>{image("armL")}</g>
<g id='part:armU@armU'>{image("armU")}</g>
<g id='switch:eyes/open@body'><rect width='0' height='0'/></g>
<g id='switch:eyes/closed@body'>{image("eyesClosed")}</g>
<g id='switch:mouth/X@body'><rect width='0' height='0'/></g>
<g id='switch:mouth/B@body'>{image("mouthB")}</g>
<g id='switch:mouth/C@body'>{image("mouthC")}</g>
<g id='switch:mouth/D@body'>{image("mouthD")}</g>
</svg>"""
(D / "karim-cut.svg").write_text(svg, encoding="utf-8")
print("parts", {k: v[1] for k, v in pieces.items()})
