from PIL import Image, ImageDraw, ImageFont
import pathlib
D=pathlib.Path(__file__).parent
OLD=pathlib.Path.home()/"workspace/video-tools/cartoon/characters/profile"
rows=[("arif","arif","আরিফ","curly hair, coral+yellow stripe"),
("puchu","puchu","পুচু","orange tabby, green eye"),
("ma","ma","মা","bun, teal saree+pallu gold border"),
("karim","karim-chacha","করিম চাচা","checks, red gamchha, lungi"),
("rasel","rasel","রাসেল","backwards blue cap, green tee"),
("mitu","mitu","মিতু","braids pink ribbon, yellow frock"),
("bhulu","bhulu","ভুলু","brown dog, red collar")]
F="/usr/share/fonts/truetype/noto/NotoSansBengali-Bold.ttf"
try: font=ImageFont.truetype(F,44); small=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",24)
except: font=ImageFont.load_default(); small=font
W,H=1500,7*380+90
out=Image.new("RGB",(W,H),"#fff6e3"); d=ImageDraw.Draw(out)
d.text((40,20),"Old illustrated  vs  Vector v2 (Gemini feedback applied) — candidate, not locked",fill="#333",font=small)
for i,(c,slug,name,note) in enumerate(rows):
    y=90+i*380
    old=Image.open(OLD/slug/"model-sheet.webp").convert("RGB")
    # front panel crop
    old=old.crop((int(old.width*0.02),int(old.height*0.13),int(old.width*0.245),int(old.height*0.92)))
    old.thumbnail((330,350)); out.paste(old,(300,y+10))
    vec=Image.open(D/f"vec-{c}.png").convert("RGB")
    vec=vec.crop((60,10,580,700)) if c in ('puchu','bhulu') else vec.crop((150,10,490,700)); vec.thumbnail((330,350)); out.paste(vec,(700,y+10))
    d.text((40,y+120),name,fill="#222",font=font)
    d.text((40,y+180),note,fill="#666",font=small)
    d.text((330,y+355),"old",fill="#888",font=small); d.text((730,y+355),"v2 vector",fill="#888",font=small)
    d.line([(0,y+378),(W,y+378)],fill="#ddd")
out.save(D/"sheet.jpg",quality=88)
print(out.size)
