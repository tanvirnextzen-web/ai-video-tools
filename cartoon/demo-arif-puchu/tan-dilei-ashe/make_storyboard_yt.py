#!/usr/bin/env python3
"""16:9 YouTube storyboard for টান দিলেই আসে! — wide set: stall left,
courtyard centre, veranda right. No voice, no final video."""
import json, os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageDraw, ImageFont
import make_sheets as ms

ROOT, OUT = ms.ROOT, ms.OUT
FR = os.path.join(OUT, "frames-yt"); os.makedirs(FR, exist_ok=True)
W, H, G = 1280, 720, 620

layers = [
 {"id":"sky","z":-100,"art":"<rect x='-400' y='-300' width='2080' height='1100' fill='#ffe9c4'/>"
   "<circle cx='1140' cy='92' r='46' fill='#ffd94d'/><g fill='#fff'><ellipse cx='430' cy='88' rx='92' ry='27'/>"
   "<ellipse cx='760' cy='140' rx='72' ry='22'/><ellipse cx='180' cy='150' rx='64' ry='20'/></g>"},
 {"id":"hills","z":-80,"art":"<path d='M-400 560 Q100 380 520 520 T1500 500 L1500 800 L-400 800 Z' fill='#8ccb6a'/>"},
 {"id":"houses","z":-60,"art":
   "<g transform='translate(500,392)'><rect width='190' height='228' fill='#f6d7a8'/><path d='M-16 0 L95 -72 L206 0 Z' fill='#9aa3a8'/>"
   "<rect x='72' y='104' width='48' height='124' fill='#6b4226'/><rect x='18' y='42' width='40' height='46' fill='#dff3ff'/></g>"
   "<g transform='translate(838,470)'><rect x='-11' width='22' height='150' fill='#8a5a3b'/>"
   "<circle cx='0' cy='-42' r='74' fill='#4e9b47'/><circle cx='-58' cy='6' r='48' fill='#5cab52'/><circle cx='58' cy='6' r='48' fill='#43913f'/></g>"},
 {"id":"stall","z":-45,"art":
   "<rect x='6' y='300' width='15' height='320' fill='#6b4226'/><rect x='318' y='300' width='15' height='320' fill='#6b4226'/>"
   "<path d='M-24 306 L170 216 L364 306 L330 306 L170 246 L10 306 Z' fill='#d94f3d'/>"
   "<rect x='26' y='468' width='292' height='152' fill='#a9743f'/><rect x='14' y='450' width='316' height='28' rx='8' fill='#7c4f27'/>"
   "<rect x='40' y='356' width='120' height='14' fill='#7c4f27'/><g fill='#fff'><rect x='52' y='330' width='24' height='26' rx='4'/>"
   "<rect x='88' y='330' width='24' height='26' rx='4'/><rect x='124' y='330' width='24' height='26' rx='4'/></g>"
   "<circle cx='282' cy='408' r='30' fill='#5b7d8a'/><rect x='270' y='366' width='24' height='16' fill='#46626d'/>"},
 {"id":"veranda","z":-44,"art":
   "<rect x='982' y='300' width='330' height='320' fill='#f9e3c0'/><path d='M958 306 L1147 214 L1336 306 Z' fill='#b45a1b'/>"
   "<rect x='1102' y='418' width='84' height='202' fill='#6b4226'/><rect x='1014' y='372' width='58' height='68' fill='#dff3ff'/>"
   "<rect x='962' y='584' width='300' height='36' fill='#d9b380'/><rect x='990' y='330' width='14' height='254' fill='#8a5a3b'/>"},
 {"id":"ground","z":-40,"art":"<rect x='-400' y='620' width='2080' height='300' fill='#c99a5b'/>"
   "<ellipse cx='640' cy='662' rx='430' ry='34' fill='#d8ae72'/>"
   "<g fill='#6db84f'><ellipse cx='150' cy='682' rx='110' ry='16'/><ellipse cx='1130' cy='688' rx='120' ry='17'/></g>"},
 # counter front occludes Karim's lower body = behind-counter depth
 {"id":"counter-front","z":7,"art":"<rect x='26' y='478' width='292' height='142' fill='#a9743f'/>"
   "<rect x='14' y='450' width='316' height='28' rx='8' fill='#7c4f27'/>"
   "<g stroke='#8a5a2b' stroke-width='5'><path d='M90 492 L90 606'/><path d='M170 492 L170 606'/><path d='M250 492 L250 606'/></g>"},
 {"id":"fg","z":40,"art":"<g><circle cx='36' cy='692' r='17' fill='#f5a623'/><circle cx='76' cy='704' r='13' fill='#e2584a'/>"
   "<circle cx='1244' cy='692' r='17' fill='#f5a623'/><circle cx='1204' cy='704' r='13' fill='#e2584a'/></g>"},
]

actors = [
 {"id":"karim","character":"karim","x":275,"y":G,"scale":0.82,"z":6},
 {"id":"puchu","character":"puchu","x":470,"y":G,"scale":0.95,"z":9},
 {"id":"ma","character":"ma","x":1420,"y":G,"scale":0.82,"flip":True,"z":6},
 {"id":"arif","character":"arif","x":1460,"y":G,"scale":0.9,"z":9},
 {"id":"rasel","character":"rasel","x":1520,"y":G,"scale":0.9,"z":9},
 {"id":"bhulu","character":"bhulu","x":1440,"y":G,"scale":0.72,"z":8},
]
props = [
 {"id":"magnet","x":593,"y":510,"z":10,"art":ms.MAGNET},
 {"id":"tin","x":120,"y":408,"z":9.5,"art":ms.TIN},
 {"id":"needle","x":820,"y":612,"z":8,"art":"<g transform='scale(0.55)'>"+ms.NEEDLE+"</g>"},
 {"id":"chain","x":1385,"y":472,"z":8.5,"art":ms.CHAIN},
] + [{"id":f"spoon{i}","x":40+i*32,"y":448,"z":9.6,"art":ms.SPOON} for i in range(1,6)] + \
    [{"id":f"biscuit{i}","x":1400,"y":606,"z":9.5,"art":ms.BISCUIT} for i in range(1,4)]

def cam(t,x,y,z): return {"at":t,"action":"camera","x":x,"y":y,"zoom":z,"duration":0}
def emo(t,a,v): return {"at":t,"actor":a,"action":"pose","control":"emotion","value":v,"duration":0.2}
def walk(t,a,x,d=0.8,clip=None):
    r={"at":t,"actor":a,"action":"walkTo","x":x,"duration":d}
    if clip: r["clip"]=clip
    return r
def play(t,a,c,d=2.5): return {"at":t,"actor":a,"action":"play","clip":c,"duration":d}
def face(t,a,d): return {"at":t,"actor":a,"action":"face","direction":d}
def reach(t,a,prop,point=(-10,-20)):
    return {"at":t,"actor":a,"action":"reach","chain":"handF","target":{"prop":prop,"point":list(point)},"duration":0.4}

script = [
 # 1 hook CU (stall left, puchu centre) — spoon1 flies to magnet
 cam(0,500,442,1.36), emo(0,"puchu","smug"), emo(0,"karim","surprised"), face(0,"karim","right"),
 # 2 wide establishing: stall / courtyard / veranda, ma enters right
 cam(3,640,390,1.0), walk(3,"ma",1050,1.6), face(3,"ma","left"), emo(3.4,"ma","sad"), emo(3.4,"puchu","curious"),
 # 3 tracking medium, puchu proud walk right, spoon1 stuck
 cam(6,640,438,1.22), walk(6,"puchu",700,2.4), emo(6,"puchu","smug"), walk(6,"ma",1420,1.8),
 # 4 medium-wide, spoons 2+3 stick, karim counts from stall
 cam(10,580,438,1.1), emo(10.5,"karim","angry"), play(10.5,"karim","point",4),
 # 5 CU strain, 3 spoons, head low
 cam(16,760,472,1.5), emo(16,"puchu","determined"), walk(16,"puchu",740,2.2,"sneak"),
 # 6 medium: arif hand-grips magnet reversed, bhulu right with chain
 cam(25,650,440,1.25), walk(25,"arif",680,1.4), face(25,"arif","left"), emo(25.4,"arif","determined"),
 reach(25.5,"arif","magnet"), walk(25,"puchu",430,1.4), face(26.8,"puchu","right"), emo(25.6,"puchu","surprised"),
 walk(25,"bhulu",1030,1.6), face(25,"bhulu","left"),
 # 7 wide: chain pulled, bhulu crashes arif, both down
 cam(30,640,430,1.08), walk(30,"bhulu",830,1.1,"run"), emo(30.4,"bhulu","surprised"),
 play(31.3,"arif","down",3.5), emo(31.3,"arif","dizzy"),
 # 8 wide: rasel grips magnet, tin slides from stall, biscuits spill, bhulu eats
 cam(36,600,430,1.08), walk(36,"rasel",640,1.4), face(36,"rasel","left"), emo(36.4,"rasel","smug"),
 reach(36.5,"rasel","magnet"), walk(36,"arif",1460,1.8), walk(36,"bhulu",600,1.2), play(37.6,"bhulu","pant",3.5),
 emo(37,"karim","angry"), play(37,"karim","point",4), face(36.2,"puchu","right"),
 # 9 wide: magnet back in puchu mouth, everything flies in
 cam(42,600,430,1.12), walk(42,"puchu",600,1.4), emo(42.6,"puchu","surprised"),
 walk(42,"rasel",900,1.4), walk(42,"bhulu",1010,1.6), walk(42,"arif",1460,1.8),
 # 10 CU pile: puchu stuck under spoons+lid+needle
 cam(50,660,480,1.5), emo(50,"puchu","determined"), walk(50,"rasel",1520,1.8), walk(50,"bhulu",1440,1.8),
 # 11 wide payoff: ma picks needle, karim counts spoons back at stall
 cam(58,620,420,1.02), walk(58,"ma",770,1.6), face(58,"ma","left"), emo(58.6,"ma","joy"),
 play(58.6,"ma","present",4), face(58.2,"bhulu","left"), walk(58,"karim",430,1.6), emo(58.6,"karim","happy"), play(58.6,"karim","point",4),
 # 12 tag: exact hook framing, spoon5 on tail
 cam(64,500,442,1.36), walk(64,"puchu",470,1.6), face(64.8,"puchu","right"), emo(64.6,"puchu","smug"),
 walk(64,"karim",275,1.6), emo(64.6,"karim","blank"), walk(64,"ma",1420,1.8), walk(64,"bhulu",1440,1.8),
]

def tr(points): return [[t,v] for t,v in points]
# magnet: puchu mouth (px+123,510) -> arif hand (655,465) -> rasel hand (615,465) -> puchu mouth
tracks = {
 "props.magnet.x": tr([(0,593),(6,593),(8.4,823),(16,823),(18.2,863),(25,863),(26.2,655),(36,655),(36.8,615),(42,615),(43.4,723),(58,723),(64,723),(65.6,593),(70,593)]),
 "props.magnet.y": tr([(0,510),(25,510),(26.2,465),(42,465),(43.4,510),(70,510)]),
 "props.spoon1.x": tr([(0,72),(1.2,72),(2,617),(6,617),(8.4,847),(16,847),(18.2,887),(25,887),(26.2,679),(36,679),(36.8,639),(42,639),(43.4,747),(58,747),(59.2,72),(70,72)]),
 "props.spoon1.y": tr([(0,448),(1.2,448),(2,488),(25,488),(26.2,443),(42,443),(43.4,488),(58,488),(59.2,448),(70,448)]),
 "props.spoon2.x": tr([(0,104),(12,104),(13.4,795),(16,795),(18.2,835),(25,835),(26.2,627),(36,627),(36.8,587),(42,587),(43.4,695),(58,695),(59.6,104),(70,104)]),
 "props.spoon2.y": tr([(0,448),(12,448),(13.4,500),(25,500),(26.2,475),(42,475),(43.4,520),(58,520),(59.6,448),(70,448)]),
 "props.spoon3.x": tr([(0,136),(14,136),(15.4,845),(18.2,885),(25,885),(26.2,705),(36,705),(36.8,665),(42,665),(43.4,755),(58,755),(60,136),(70,136)]),
 "props.spoon3.y": tr([(0,448),(14,448),(15.4,532),(25,532),(26.2,487),(42,487),(43.4,532),(58,532),(60,448),(70,448)]),
 "props.spoon4.x": tr([(0,168),(43,168),(44.6,680),(58,680),(60.4,168),(70,168)]),
 "props.spoon4.y": tr([(0,448),(43,448),(44.6,556),(58,556),(60.4,448),(70,448)]),
 # spoon5: counter -> pile -> puchu tail tip (470-118, 512) at tag
 "props.spoon5.x": tr([(0,200),(44,200),(45.6,742),(63,742),(65.6,352),(70,352)]),
 "props.spoon5.y": tr([(0,448),(44,448),(45.6,498),(63,498),(65.6,512),(70,512)]),
 "props.tin.x": tr([(0,120),(37,120),(38.6,470),(42,470),(43.6,535),(58,535),(59.2,120),(70,120)]),
 "props.tin.y": tr([(0,408),(37,408),(38.6,568),(58,568),(59.2,408),(70,408)]),
 "props.needle.x": tr([(0,820),(44,820),(45.6,735),(58,735),(59.2,712),(64,712),(65.5,1085),(70,1085)]),
 "props.needle.y": tr([(0,612),(44,612),(45.6,575),(58,575),(59.2,468),(64,468),(70,468)]),
 "props.chain.x": tr([(0,1385),(25,1385),(26.6,975),(30,975),(31.1,775),(36,775),(37.2,545),(42,545),(43.6,955),(50,955),(51.8,1385),(70,1385)]),
 "props.chain.y": tr([(0,472),(70,472)]),
 "props.biscuit1.x": tr([(0,1400),(38.6,1400),(39.2,505),(57,505),(58,1400),(70,1400)]),
 "props.biscuit1.y": tr([(0,606),(70,606)]),
 "props.biscuit2.x": tr([(0,1400),(38.6,1400),(39.4,555),(57,555),(58,1400),(70,1400)]),
 "props.biscuit2.y": tr([(0,614),(70,614)]),
 "props.biscuit3.x": tr([(0,1400),(38.6,1400),(39.6,600),(57,600),(58,1400),(70,1400)]),
 "props.biscuit3.y": tr([(0,600),(70,600)]),
}

sb = ms.scene(W,H,70,layers,actors,props,script,tracks,ground=G)
with open(os.path.join(OUT,"scene-storyboard-yt.json"),"w") as f:
    json.dump(sb,f,ensure_ascii=False,indent=1)

BEATS = [(2.2,"0–3 হুক (ক্লোজ-আপ)","পুচু: টান দিলেই আসে! / করিম: আরে! আমার চামচ!"),
 (5.4,"3–6 সেটআপ (ওয়াইড)","মা: পুচু, আমার সুইটা হারাইছে। খুঁজে দে তো।"),
 (9.2,"6–10 বাহাদুরি","পুচু: চিন্তা কইরো না। টান দিলেই আসে!"),
 (15.0,"10–16 ঝামেলা ১","করিম: একটা গেল... দুইটা... তিনটা!"),
 (20.0,"16–25 ভার বাড়ে","পুচু: সুই আসতেছে! আসতেছে!"),
 (28.4,"25–30 হাত বদল","আরিফ: এদিকে ধরো, সুই এদিকে।"),
 (33.0,"30–36 শিকলে টান","ভুলু ছুটে এসে ধাক্কা — দুজনেই বসে পড়ে!"),
 (40.4,"36–42 টিন উল্টে","রাসেল: আমি দেখাই! / করিম: আমার বিস্কুটও গেল!"),
 (47.0,"42–50 সব একসাথে","বাকি চামচ, ঢাকনা, সুই — সব পুচুর দিকে!"),
 (54.0,"50–58 থমকে গেল","পুচু: সব... আসছে..."),
 (61.4,"58–64 পাঞ্চ","মা: পাইছি! এই তো আমার সুই! / করিম: পাঁচ নম্বরটা কই?"),
 (67.4,"64–70 ট্যাগ","৫ নম্বর চামচ লেজে ঠং ঠং! পুচু: টান দিলেই আসে!")]

def render(job):
    t,name = job
    sp = os.path.join(FR,name.replace(".png",".scene.json"))
    with open(sp,"w") as f: json.dump(sb,f,ensure_ascii=False)
    r = subprocess.run(["npx","tsx","packages/cli/src/bin.ts","render",sp,"--time",str(t),
                        "-o",os.path.join(FR,name)],cwd=ROOT,capture_output=True,text=True,
                       env={**os.environ,"DO_NOT_TRACK":"1"})
    return name,r.returncode,(r.stdout+r.stderr)[-160:]

def compose():
    FB="/usr/share/fonts/truetype/noto/NotoSansBengali-Bold.ttf"
    FRg="/usr/share/fonts/truetype/noto/NotoSansBengali-Regular.ttf"
    def font(p,s): return ImageFont.truetype(p,s,layout_engine=ImageFont.Layout.RAQM)
    CREAM=(255,246,227); INK=(42,32,30); BROWN=(124,79,39)
    cols,rows=3,4; pw,ph,cap,title_h=640,360,96,96
    img=Image.new("RGB",(cols*pw+40,title_h+rows*(ph+cap)+20),CREAM); d=ImageDraw.Draw(img)
    d.text((img.width//2,48),"টান দিলেই আসে! — স্টোরিবোর্ড (~৭০ সেকেন্ড, ১৬:৯)",font=font(FB,42),fill=INK,anchor="mm")
    for i,(t,beat,dialogue) in enumerate(BEATS):
        cx=20+(i%cols)*pw; cy=title_h+(i//cols)*(ph+cap)
        panel=Image.open(os.path.join(FR,f"yt-{i+1:02d}.png")).resize((pw-12,ph))
        img.paste(panel,(cx+6,cy))
        d.rectangle([cx+6,cy,cx+pw-6,cy+ph],outline=BROWN,width=3)
        d.rectangle([cx+6,cy+ph,cx+pw-6,cy+ph+cap],fill=(255,255,255),outline=BROWN,width=2)
        d.text((cx+18,cy+ph+8),f"{i+1}. {beat}",font=font(FB,28),fill=BROWN)
        words=dialogue.split(); lines=[]; cur=""
        for w_ in words:
            if d.textlength(cur+" "+w_,font=font(FRg,26))>pw-44 and cur: lines.append(cur); cur=w_
            else: cur=(cur+" "+w_).strip()
        if cur: lines.append(cur)
        for j,ln in enumerate(lines[:2]):
            d.text((cx+18,cy+ph+48+j*34),ln,font=font(FRg,26),fill=INK)
    out=os.path.join(OUT,"storyboard-yt.jpg"); img.save(out,quality=90)
    print("storyboard-yt",img.size,os.path.getsize(out))

if __name__=="__main__":
    jobs=[(t,f"yt-{i+1:02d}.png") for i,(t,_,_) in enumerate(BEATS)]
    sel=[j for j in jobs if not sys.argv[1:] or any(a in j[1] for a in sys.argv[1:])]
    with ThreadPoolExecutor(2) as ex:
        for name,rc,msg in ex.map(render,sel):
            print(name,rc,msg.strip()[-110:],flush=True)
    if not sys.argv[1:] or 'compose' in sys.argv[1:]: compose()
