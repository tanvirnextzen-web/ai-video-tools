#!/usr/bin/env python3
"""Character+expression sheet and storyboard for টান দিলেই আসে! (animeStudio cast).
Renders still frames with the engine CLI, composites with PIL/raqm Bangla labels.
No voice, no final video."""
import json, os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.expanduser("~/workspace/animeStudio")
OUT = os.path.join(ROOT, "demo-arif-puchu/tan-dilei-ashe")
FR = os.path.join(OUT, "frames"); os.makedirs(FR, exist_ok=True)
CAST = {n: f"../../hari/{n}.toon.json" for n in ["puchu","arif","ma","karim","rasel","bhulu"]}

MAGNET = ("<g transform='scale(0.62) rotate(18)'><path d='M-26 -34 L-26 6 Q-26 34 0 34 Q26 34 26 6 L26 -34 L8 -34 L8 4 Q8 16 0 16 Q-8 16 -8 4 L-8 -34 Z' "
          "fill='#d93a2b' stroke='#7c1a10' stroke-width='4'/><rect x='-26' y='-34' width='18' height='16' fill='#e8edf2' stroke='#7c1a10' stroke-width='3'/>"
          "<rect x='8' y='-34' width='18' height='16' fill='#e8edf2' stroke='#7c1a10' stroke-width='3'/></g>")
SPOON = ("<g transform='rotate(38)'><ellipse cx='0' cy='-26' rx='13' ry='19' fill='#cfd8e0' stroke='#7d8a96' stroke-width='3'/>"
         "<ellipse cx='0' cy='-26' rx='7' ry='12' fill='#eef3f7'/><rect x='-3.5' y='-10' width='7' height='52' rx='3.5' fill='#b9c4cf' stroke='#7d8a96' stroke-width='2.5'/></g>")
TIN = ("<g><rect x='-46' y='-40' width='92' height='84' rx='10' fill='#3f8f5f' stroke='#1f5233' stroke-width='4'/>"
       "<rect x='-50' y='-54' width='100' height='20' rx='8' fill='#d9a441' stroke='#8a5f14' stroke-width='4'/>"
       "<circle cx='0' cy='2' r='24' fill='#f6d7a8' stroke='#b45a1b' stroke-width='3'/><circle cx='-8' cy='-4' r='3.5' fill='#8a5a2b'/>"
       "<circle cx='9' cy='6' r='3.5' fill='#8a5a2b'/><circle cx='2' cy='-12' r='3' fill='#8a5a2b'/></g>")
CHAIN = ("<g fill='none' stroke='#8a939c' stroke-width='7'>" +
         "".join(f"<ellipse cx='{i*26-52}' cy='{int(10*((i%2)*2-1))}' rx='17' ry='10' transform='rotate({24 if i%2 else -24} {i*26-52} {int(10*((i%2)*2-1))})'/>" for i in range(5)) + "</g>")
NEEDLE = ("<g transform='rotate(-32)'><path d='M-70 0 L62 0 L78 0 L62 5 L-70 5 Z' fill='#cfd8e0' stroke='#7d8a96' stroke-width='2.5'/>"
          "<ellipse cx='-52' cy='2.5' rx='13' ry='3.2' fill='#fff' stroke='#7d8a96' stroke-width='2'/>"
          "<path d='M-64 2 Q-95 -22 -118 4' fill='none' stroke='#d93a2b' stroke-width='4'/></g>")
BISCUIT = "<g><circle r='17' fill='#e8b96a' stroke='#a86f24' stroke-width='3'/><circle cx='-6' cy='-4' r='2.6' fill='#8a5a2b'/><circle cx='7' cy='5' r='2.6' fill='#8a5a2b'/><circle cx='3' cy='-9' r='2.4' fill='#8a5a2b'/></g>"

def scene(w,h,dur,layers,actors,props,script,tracks=None,ground=1072):
    return {"format":"toon-scene","version":1,"width":w,"height":h,"fps":24,"background":"#fff6e3",
            "world":{"gravity":[0,2200],"ground":ground,"walls":True},"layers":layers,"duration":dur,
            "characters":CAST,"camera":{"x":w//2,"y":h//2,"zoom":1},"actors":actors,"props":props,
            "tracks":tracks or {},"script":script}

def plain_layers(w,h,ground):
    return [{"id":"bg","z":-100,"art":f"<rect x='-200' y='-200' width='{w+400}' height='{h+400}' fill='#fff6e3'/>"},
            {"id":"ground","z":-40,"art":f"<rect x='-200' y='{ground}' width='{w+400}' height='{h-ground+200}' fill='#e8cf9f'/><rect x='-200' y='{ground}' width='{w+400}' height='8' fill='#c9a876'/>"}]

# ---------- character / expression rows ----------
ROWS = [
 ("puchu","পুচু (বিড়াল) — চুম্বক মুখে কামড়ে, চার পা মাটিতে",1.0,
  [("smug",None,"গর্ব — টান দিলেই আসে!"),("surprised",None,"অবাক"),("determined",None,"ভারে কষ্ট"),("joy",None,"খুশি")]),
 ("arif","আরিফ",0.92,
  [("determined",None,"আমি ধরি"),("surprised",None,"অবাক"),("scared","scared","ভয়"),("joy","laugh","হাসি")]),
 ("ma","মা",0.82,
  [("sad",None,"সুই হারাইছে"),("surprised",None,"অবাক"),("joy",None,"পাইছি!"),("calm",None,"শান্ত")]),
 ("karim","করিম চাচা",0.78,
  [("angry",None,"আমার চামচ!"),("surprised",None,"অবাক"),("blank",None,"গম্ভীর (ডেডপ্যান)"),("happy",None,"গুনে ফেরত")]),
 ("rasel","রাসেল",0.92,
  [("smug",None,"আমি দেখাই!"),("joy","laugh","হাসি"),("surprised",None,"অবাক"),("scared","scared","ভয়")]),
 ("bhulu","ভুলু (কুকুর) — চার পা মাটিতে",0.72,
  [("happy","wag","খুশি"),("surprised",None,"শিকলে টান!"),("scared",None,"ভয়"),("happy","pant","বিস্কুট খাওয়া")]),
]
jobs = []  # (scene_dict, time, outfile)
for name,label,scale,exprs in ROWS:
    W,H,G = 1280,520,470
    actors,script,props=[],[],[]
    for i,(emo,clip,_) in enumerate(exprs):
        aid=f"{name}{i}"; x=190+i*310
        actors.append({"id":aid,"character":name,"x":x,"y":G,"scale":scale,"z":9})
        script.append({"at":0,"actor":aid,"action":"pose","control":"emotion","value":emo,"duration":0.1})
        if clip: script.append({"at":0,"actor":aid,"action":"play","clip":clip,"duration":3})
    if name=="puchu":  # magnet mouth-grip + spoon stuck, on first (proud) Puchu
        props=[{"id":"magnet","x":190+138,"y":G-118,"z":10,"art":MAGNET},
               {"id":"spoon1","x":190+178,"y":G-150,"z":11,"art":SPOON}]
    if name=="bhulu":
        props=[{"id":"chain","x":190+310+108,"y":G-168,"z":10,"art":CHAIN}]
    jobs.append((scene(W,H,3,plain_layers(W,H,G),actors,props,script,ground=G),1.2,f"row-{name}.png"))

# props row
W,H,G=1280,380,320
props=[{"id":"magnet","x":140,"y":190,"z":9,"art":MAGNET}] + \
      [{"id":f"spoon{i}","x":300+i*105,"y":195,"z":9,"art":SPOON} for i in range(1,6)] + \
      [{"id":"tin","x":1010,"y":205,"z":9,"art":TIN},{"id":"chain","x":140,"y":282,"z":9,"art":CHAIN},
       {"id":"needle","x":620,"y":282,"z":9,"art":NEEDLE}]
jobs.append((scene(W,H,3,plain_layers(W,H,G),[],props,[],ground=G),1.0,"row-props.png"))

# ---------- storyboard scene ----------
proof=json.load(open(os.path.join(ROOT,"demo-arif-puchu/hari/proof-v6/scene-proof-v6.json")))
layers=[l for l in proof["layers"] if l["id"] in ("sky","hills","houses","stall","veranda","ground","fg")]
G=1072
actors=[{"id":"karim","character":"karim","x":150,"y":G,"scale":0.95,"z":6},
        {"id":"puchu","character":"puchu","x":400,"y":G,"scale":1.05,"z":9},
        {"id":"ma","character":"ma","x":900,"y":G,"scale":0.95,"flip":True,"z":6},
        {"id":"arif","character":"arif","x":950,"y":G,"scale":1.05,"z":9},
        {"id":"rasel","character":"rasel","x":1000,"y":G,"scale":1.05,"z":9},
        {"id":"bhulu","character":"bhulu","x":1050,"y":G,"scale":0.8,"z":8}]
# prop start positions: spoons on stall counter (left), tin on stall, needle on ground right
props=[{"id":"magnet","x":535,"y":950,"z":10,"art":MAGNET},
       {"id":"tin","x":95,"y":800,"z":9.5,"art":TIN},
       {"id":"needle","x":640,"y":1058,"z":8,"art":"<g transform='scale(0.38)'>"+NEEDLE+"</g>"},
       {"id":"chain","x":1050,"y":905,"z":8,"art":CHAIN}] + \
      [{"id":f"spoon{i}","x":60+i*28,"y":838,"z":8,"art":SPOON} for i in range(1,6)] + \
      [{"id":f"biscuit{i}","x":1200,"y":1045,"z":9.5,"art":BISCUIT} for i in range(1,4)]

def cam(t,x,y,z): return {"at":t,"action":"camera","x":x,"y":y,"zoom":z,"duration":0}
def emo(t,a,v): return {"at":t,"actor":a,"action":"pose","control":"emotion","value":v,"duration":0.2}
def walk(t,a,x,d=0.6,clip=None):
    a_={"at":t,"actor":a,"action":"walkTo","x":x,"duration":d}
    if clip: a_["clip"]=clip
    return a_
def play(t,a,c,d=2.5): return {"at":t,"actor":a,"action":"play","clip":c,"duration":d}
def face(t,a,d): return {"at":t,"actor":a,"action":"face","direction":d}
def reach(t,a,prop,point=(-10,-20)):
    return {"at":t,"actor":a,"action":"reach","chain":"handF","target":{"prop":prop,"point":list(point)},"duration":0.4}

script=[
 # beat1 hook CU: puchu 400 mouth~535,950 magnet there, spoon1 flies in
 cam(0,370,880,1.35), emo(0,"puchu","smug"), emo(0,"karim","surprised"), face(0,"karim","right"),
 # beat2 ma enters right, needle lost
 cam(3,560,880,1.25), walk(3,"ma",640), face(3,"ma","left"), emo(3.2,"ma","sad"), emo(3.2,"puchu","curious"),
 # beat3 puchu proud walk right, spoon1 on magnet
 cam(6,520,880,1.35), walk(6,"puchu",560,2.5), emo(6,"puchu","smug"), walk(6,"ma",920),
 # beat4 spoons 2,3 stick, karim counts
 cam(10,400,880,1.15), walk(10,"puchu",430,1.2), face(11.3,"puchu","right"), emo(10.5,"karim","angry"), play(10.5,"karim","point"),
 # beat5 strain, 3 spoons, head low (determined)
 cam(16,470,880,1.5), emo(16,"puchu","determined"), walk(16,"puchu",470,2.0,"sneak"),
 # beat6 arif holds magnet reversed, hand grip
 cam(25,520,880,1.3), walk(25,"arif",560), face(25,"arif","left"), emo(25.3,"arif","determined"),
 reach(25.4,"arif","magnet"), walk(25,"puchu",330), emo(25.5,"puchu","surprised"),
 # beat7 bhulu chain pulled, crash, both down
 cam(30,560,880,1.3), walk(30,"bhulu",640,1.2,"run"), emo(30.5,"bhulu","surprised"),
 play(31.4,"arif","down",3), emo(31.4,"arif","dizzy"), walk(31.4,"bhulu",600,0.5),
 # beat8 rasel magnet, tin slides, biscuits spill, bhulu eats
 cam(36,500,880,1.25), walk(36,"rasel",540), face(36,"rasel","left"), emo(36.3,"rasel","smug"),
 reach(36.4,"rasel","magnet"), walk(36,"arif",900), walk(36,"bhulu",430,1.0), play(37.5,"bhulu","pant",3),
 emo(37,"karim","angry"),
 # beat9 magnet back to puchu, everything flies
 cam(42,480,880,1.35), walk(42,"puchu",450,1.0), emo(42.5,"puchu","surprised"), walk(42,"rasel",940), walk(42,"bhulu",880),
 # beat10 puchu stuck under pile
 cam(50,470,880,1.5), emo(50,"puchu","determined"),
 # beat11 ma picks needle, karim counts spoons back
 cam(58,500,880,1.15), walk(58,"ma",610), walk(58,"karim",275), face(58,"ma","left"), emo(58.5,"ma","joy"),
 play(58.5,"ma","present"), emo(58.5,"karim","happy"), play(58.5,"karim","point"),
 # beat12 tag: spoon5 on tail, same framing as hook
 cam(64,395,880,1.42), walk(64,"puchu",400,0.8), face(64.6,"puchu","right"), emo(64.5,"puchu","smug"), emo(64.5,"karim","blank"),
 walk(64,"ma",920), walk(64,"karim",185),
]
# prop tracks: [t, x] / [t, y]
def tr(points): return [[t,v] for t,v in points]
MOUTH=lambda px: (px+136,950)   # puchu mouth at scale 1.05
tracks={
 # magnet: puchu mouth -> arif hand (560-28,895) -> rasel hand -> puchu mouth
 "props.magnet.x": tr([(0,536),(6,536),(8.5,696),(10,696),(11.2,566),(16,566),(18,606),(25,606),(25.6,532),(30,532),(36,532),(36.6,512),(42,512),(43,586),(50,586),(58,586),(64,586),(64.8,536),(70,536)]),
 "props.magnet.y": tr([(0,950),(25,950),(25.6,895),(36,895),(36.6,895),(42,895),(43,950),(70,950)]),
 # spoon1: counter -> magnet at hook, follows magnet/pile, back to karim count at 58
 "props.spoon1.x": tr([(0,150),(1.2,150),(2,560),(6,560),(8.5,720),(11.2,590),(18,630),(25,630),(26,556),(36,556),(37,536),(42,536),(43,610),(58,610),(59,180),(70,180)]),
 "props.spoon1.y": tr([(0,838),(1.2,838),(2,925),(25,925),(26,872),(42,872),(43,925),(58,925),(59,838),(70,838)]),
 "props.spoon2.x": tr([(0,116),(12,116),(13.5,545),(16,545),(18,585),(25,585),(26,508),(36,508),(37,488),(42,488),(43,565),(58,565),(59.5,215),(70,215)]),
 "props.spoon2.y": tr([(0,838),(12,838),(13.5,960),(25,960),(26,918),(42,918),(43,960),(58,960),(59.5,838),(70,838)]),
 "props.spoon3.x": tr([(0,144),(14,144),(15.5,575),(18,615),(25,615),(26,580),(36,580),(37,560),(42,560),(43,600),(58,600),(60,250),(70,250)]),
 "props.spoon3.y": tr([(0,838),(14,838),(15.5,975),(25,975),(26,935),(42,935),(43,975),(58,975),(60,838),(70,838)]),
 # spoon4,5 stay on counter until beat9; 4 returned at count, 5 ends on puchu tail (400-105, 880)
 "props.spoon4.x": tr([(0,172),(43,172),(44.5,560),(58,560),(60.5,285),(70,285)]),
 "props.spoon4.y": tr([(0,838),(43,838),(44.5,1000),(58,1000),(60.5,838),(70,838)]),
 "props.spoon5.x": tr([(0,200),(44,200),(45.5,625),(58,625),(63,625),(64.8,300),(70,300)]),
 "props.spoon5.y": tr([(0,838),(44,838),(45.5,985),(63,985),(64.8,885),(70,885)]),
 # tin: stall -> slides to rasel beat8 -> pile -> back near stall
 "props.tin.x": tr([(0,95),(37,95),(38.5,420),(42,420),(43.5,520),(58,520),(59,150),(70,150)]),
 "props.tin.y": tr([(0,800),(37,800),(38.5,1015),(58,1015),(59,800),(70,800)]),
 # needle: ground -> pile beat9 -> ma hand beat11
 "props.needle.x": tr([(0,640),(44,640),(45.5,600),(58,600),(59,585),(63,585),(64.5,905),(70,905)]),
 "props.needle.y": tr([(0,1058),(44,1058),(45.5,1010),(58,1010),(59,900),(70,880)]),
 # chain: bhulu neck follows bhulu, pulled beat7
 "props.chain.x": tr([(0,1050),(30,1050),(31.2,690),(36,690),(37,540),(42,580),(43,1030),(70,1030)]),
 "props.chain.y": tr([(0,905),(70,905)]),
 "props.biscuit1.x": tr([(0,1200),(38.5,1200),(39,400),(57,400),(58,1200),(70,1200)]),
 "props.biscuit1.y": tr([(0,1045),(70,1045)]),
 "props.biscuit2.x": tr([(0,1200),(38.5,1200),(39.2,455),(70,455)]),
 "props.biscuit2.y": tr([(0,1055),(70,1055)]),
 "props.biscuit3.x": tr([(0,1200),(38.5,1200),(39.4,500),(57,500),(58,1200),(70,1200)]),
 "props.biscuit3.y": tr([(0,1040),(70,1040)]),
}
sb = scene(720,1280,70,layers,actors,props,script,tracks)
with open(os.path.join(OUT,"scene-storyboard.json"),"w") as f: json.dump(sb,f,ensure_ascii=False,indent=1)
BEATS=[(2.2,"0–3s হুক","পুচু: টান দিলেই আসে! / করিম: আরে! আমার চামচ!"),
 (5.0,"3–6s সেটআপ","মা: পুচু, আমার সুইটা হারাইছে। খুঁজে দে তো।"),
 (8.8,"6–10s বাহাদুরি","পুচু: চিন্তা কইরো না। টান দিলেই আসে!"),
 (15.0,"10–16s ঝামেলা ১","করিম: একটা গেল... দুইটা... তিনটা!"),
 (20.0,"16–25s ভার বাড়ে","পুচু: সুই আসতেছে! আসতেছে!"),
 (28.0,"25–30s হাত বদল","আরিফ: এদিকে ধরো, সুই এদিকে।"),
 (32.6,"30–36s শিকলে টান","ভুলু ছুটে এসে ধাক্কা — দুজনেই বসে পড়ে!"),
 (40.0,"36–42s টিন উল্টে","রাসেল: আমি দেখাই! / করিম: আমার বিস্কুটও গেল!"),
 (47.0,"42–50s সব একসাথে","বাকি চামচ, ঢাকনা, সুই — সব পুচুর দিকে!"),
 (54.0,"50–58s থমকে গেল","পুচু: সব... আসছে..."),
 (61.0,"58–64s পাঞ্চ","মা: পাইছি! এই তো আমার সুই! / করিম: পাঁচ নম্বরটা কই?"),
 (67.0,"64–70s ট্যাগ","৫ নম্বর চামচ লেজে ঠং ঠং! পুচু: টান দিলেই আসে!")]
for i,(t,_,_) in enumerate(BEATS):
    jobs.append((sb,t,f"sb-{i+1:02d}.png"))

# ---------- render ----------
def render(job):
    sc,t,name = job
    sp = os.path.join(FR, name.replace(".png",".scene.json"))
    with open(sp,"w") as f: json.dump(sc,f,ensure_ascii=False)
    r = subprocess.run(["npx","tsx","packages/cli/src/bin.ts","render",sp,"--time",str(t),
                        "-o",os.path.join(FR,name)],cwd=ROOT,capture_output=True,text=True,
                       env={**os.environ,"DO_NOT_TRACK":"1"})
    return name, r.returncode, (r.stdout+r.stderr)[-200:]

if __name__=="__main__":
    sel=[j for j in jobs if not sys.argv[1:] or any(a in j[2] for a in sys.argv[1:])]
    with ThreadPoolExecutor(3) as ex:
        for name,rc,msg in ex.map(render,sel):
            print(name,rc,msg.strip()[-120:],flush=True)
