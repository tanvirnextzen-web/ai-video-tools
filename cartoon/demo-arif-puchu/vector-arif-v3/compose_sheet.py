from PIL import Image, ImageDraw, ImageFont
import pathlib
D=pathlib.Path(__file__).parent
OLD=pathlib.Path.home()/"workspace/video-tools/cartoon/characters/profile/arif/model-sheet.webp"
try:
    font=ImageFont.truetype("/usr/share/fonts/truetype/noto/NotoSansBengali-Bold.ttf",40)
    small=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",24)
except: font=small=ImageFont.load_default()
W,H=1600,1180
out=Image.new("RGB",(W,H),"#fff6e3"); d=ImageDraw.Draw(out)
d.text((40,18),"Arif v3: grip palmBack-ball-fingersFront, iris eyes, curl highlight, sole/socks — not locked",fill="#333",font=small)
old=Image.open(OLD).convert("RGB")
front=old.crop((int(old.width*0.02),int(old.height*0.13),int(old.width*0.245),int(old.height*0.92)))
front.thumbnail((330,560)); out.paste(front,(40,70)); d.text((40,640),"old front",fill="#888",font=small)
prof=old.crop((int(old.width*0.27),int(old.height*0.13),int(old.width*0.495),int(old.height*0.92)))
prof.thumbnail((330,560)); out.paste(prof,(400,70)); d.text((400,640),"old profile",fill="#888",font=small)
for i,(n,label) in enumerate([("front","new front"),("profile","new profile")]):
    v=Image.open(D/f"vec-{n}.png").convert("RGB").crop((105,10,535,700)); v.thumbnail((330,560))
    out.paste(v,(760+i*380,70)); d.text((760+i*380,640),label,fill="#888",font=small)
for i,(n,label) in enumerate([("joy","joy"),("fidget","fidget"),("scratch","scratch head"),("ballgrip","ball grip (hand on surface)")]):
    v=Image.open(D/f"vec-{n}.png").convert("RGB").crop((105,10,535,700)); v.thumbnail((290,420))
    x=40+i*390; out.paste(v,(x,690)); d.text((x,1115),label,fill="#888",font=small)
out.save(D/"sheet.jpg",quality=88); print(out.size)
