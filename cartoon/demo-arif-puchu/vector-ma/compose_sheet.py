from PIL import Image, ImageDraw, ImageFont
import pathlib
D=pathlib.Path(__file__).parent
OLD=pathlib.Path.home()/"workspace/video-tools/cartoon/characters/profile/ma/media-generation-ma-model-sheet-0-70e5db5f-96ec-4e5a-990f-6ba244bb596e.webp"
try: small=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",24)
except: small=ImageFont.load_default()
W,H=1600,1180
out=Image.new("RGB",(W,H),"#fff6e3"); d=ImageDraw.Draw(out)
d.text((40,18),"Ma slim-natural: low bun, teal saree gold pallu, bindi — not locked",fill="#333",font=small)
old=Image.open(OLD).convert("RGB")
for i,(x0,x1,label) in enumerate([(0.02,0.245,"old front"),(0.27,0.495,"old profile")]):
    c=old.crop((int(old.width*x0),int(old.height*0.13),int(old.width*x1),int(old.height*0.92)))
    c.thumbnail((330,560)); out.paste(c,(40+i*380,70)); d.text((40+i*380,640),label,fill="#888",font=small)
for i,(n,label) in enumerate([("front","new front"),("profile","new profile")]):
    v=Image.open(D/f"vec-{n}.png").convert("RGB").crop((105,10,535,700)); v.thumbnail((330,560))
    out.paste(v,(800+i*380,70)); d.text((800+i*380,640),label,fill="#888",font=small)
for i,(n,label) in enumerate([("joy","joy"),("scold","scold hands waist"),("gasp","gasp hand mouth"),("plategrip","plate grip rim")]):
    v=Image.open(D/f"vec-{n}.png").convert("RGB").crop((105,10,535,700)); v.thumbnail((290,420))
    x=40+i*390; out.paste(v,(x,690)); d.text((x,1115),label,fill="#888",font=small)
out.save(D/"sheet.jpg",quality=88)
z=Image.open(D/"vec-plategrip.png").convert("RGB").crop((60,300,420,620)); z=z.resize((720,640))
z.save(D/"zoom-plategrip.png")
print(out.size)
