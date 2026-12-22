from PIL import Image, ImageDraw, ImageFont
import pathlib
D=pathlib.Path(__file__).parent
REF=D.parent.parent/"assets-library/characters"   # old locked Karim art (gitignored PNGs on this PC)
def font(sz):
    for f in ["C:/Windows/Fonts/segoeui.ttf","/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"]:
        try: return ImageFont.truetype(f,sz)
        except OSError: pass
    return ImageFont.load_default()
small=font(22)
W,H=1640,1560
out=Image.new("RGB",(W,H),"#fff6e3"); d=ImageDraw.Draw(out)
d.text((30,14),"Karim Chacha v1 (vector): gingham shirt + placket, gamchha over shoulder, lungi plaid, moustache — NOT locked",fill="#333",font=small)
def put(img,x,y,w,h,label):
    img=img.copy(); img.thumbnail((w,h)); out.paste(img,(x+(w-img.width)//2,y)); d.text((x,y+h+4),label,fill="#777",font=small)
def ref(name):
    im=Image.open(REF/name).convert("RGBA"); im=im.crop(im.getbbox()); bg=Image.new("RGB",im.size,"white"); bg.paste(im,(0,0),im); return bg
def vec(n,box=(70,10,570,690)): return Image.open(D/f"vec-{n}.png").convert("RGB").crop(box)
put(ref("karim-chacha-front.png"),30,60,290,450,"old front (locked)")
put(ref("karim-chacha-left.png"),340,60,250,450,"old side (locked)")
put(vec("front"),620,60,320,450,"new front (happy)")
put(vec("profile"),960,60,320,450,"new 3/4 right")
put(vec("profileL"),1300,60,320,450,"new 3/4 left (gamchha side)")
row=[("pour","pour tea (kettle grip, spout tips)"),("wipe","wipe glass on gamchha"),("count","count money (smug)"),("laugh","belly laugh (joy)")]
for i,(n,l) in enumerate(row): put(vec(n),30+i*400,560,380,420,l)
row=[("call","call customers"),("scold","scold (annoyed)"),("sit","sit on bench"),("kettlegrip","grip zoom: fist on kettle handle")]
for i,(n,l) in enumerate(row):
    box=(0,0,640,720) if n=="kettlegrip" else (70,10,570,690)
    put(vec(n,box),30+i*400,1050,380,420,l)
out.save(D/"sheet.jpg",quality=88); print(out.size)
