from PIL import Image, ImageDraw, ImageFont
import pathlib
D = pathlib.Path(__file__).parent
OLD = pathlib.Path.home()/"workspace/video-tools/cartoon/characters/profile/puchu/model-sheet.webp"
old = Image.open(OLD).convert("RGB")
W,H = old.size
# old panels: front / left side / right side (fractions)
old_front = old.crop((int(W*0.02),int(H*0.16),int(W*0.255),int(H*0.91)))
old_side  = old.crop((int(W*0.51),int(H*0.16),int(W*0.755),int(H*0.91)))
def fit(im,w,h):
    im=im.copy(); im.thumbnail((w,h)); return im
def cropcat(name):
    im=Image.open(D/f"vec-{name}.png").convert("RGB")
    return im.crop((90,300,640,720)) if name in("profile","half","sit","surprised") else im.crop((180,320,520,720))
rows=[("OLD front (sitting)",old_front),("NEW front",cropcat("front")),
      ("OLD side",old_side),("NEW profile",cropcat("profile")),
      ("NEW half",cropcat("half")),("NEW sit",cropcat("sit")),
      ("NEW joy",cropcat("joy")),("NEW surprised",cropcat("surprised"))]
try:
    font=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",30)
    small=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",24)
except: font=small=ImageFont.load_default()
CW,CH=480,560
out=Image.new("RGB",(CW*4,90+CH*2),"#fff6e3"); d=ImageDraw.Draw(out)
d.text((30,25),"Puchu alone — slim-natural vector vs old illustrated (candidate, not locked)",fill="#333",font=small)
for i,(label,im) in enumerate(rows):
    x,y=(i%4)*CW,90+(i//4)*CH
    im=fit(im,CW-30,CH-70); out.paste(im,(x+(CW-im.width)//2,y+45))
    d.text((x+20,y+10),label,fill="#222",font=font)
out.save(D/"sheet.jpg",quality=90)
print(out.size)
