import json, pathlib
from bn_text import bn_text  # HarfBuzz-shaped outlines: the renderer mis-shaped ে
D=pathlib.Path(__file__).parent
INK="#2E1A10"
# Props. Grip points are ON the prop surface (Arif ball lesson: a centre fit puts the hand through it).
# Aluminium tea kettle, bail handle over the top: the grip point is the top of the handle.
KETTLE=("<ellipse cx='2' cy='34' rx='30' ry='7' fill='#000' opacity='0.12'/>"
 "<path d='M26 8 Q40 4 50 -14 L55 -12 Q46 10 30 18 Z' fill='#b9c2c8' stroke='#2E1A10' stroke-width='3' stroke-linejoin='round'/>"
 "<path d='M-30 10 Q-30 -12 0 -14 Q30 -12 30 10 Q30 30 0 32 Q-30 30 -30 10 Z' fill='#c9d1d6' stroke='#2E1A10' stroke-width='3'/>"
 "<path d='M-22 2 Q-20 -6 -8 -8' fill='none' stroke='#fff' stroke-width='4' opacity='0.7' stroke-linecap='round'/>"
 "<ellipse cx='0' cy='-14' rx='14' ry='5' fill='#9aa4ab' stroke='#2E1A10' stroke-width='2.5'/>"
 "<circle cx='0' cy='-20' r='4' fill='#2E1A10'/>"
 "<path d='M-24 -6 Q-24 -40 0 -40 Q24 -40 24 -6' fill='none' stroke='#2E1A10' stroke-width='5'/>"
 "<path d='M-24 -6 Q-24 -40 0 -40 Q24 -40 24 -6' fill='none' stroke='#8d969c' stroke-width='2.4'/>")
KETTLE_GRIP={"point":[0,-40],"anchor":"palm"}
import math
def turned(art, pt, deg):
    """The art pre-turned by deg (clockwise) about the prop origin, and its grip point with it: a held
    prop turns with the hand, so art meant to hang upright from a raised arm is drawn turned back."""
    a=math.radians(deg); x,y=pt
    return f"<g transform='rotate({deg})'>{art}</g>", [round(x*math.cos(a)-y*math.sin(a),2), round(x*math.sin(a)+y*math.cos(a),2)]
# Pour pose (pourTea at t=0): near arm -78-30 = -108 deg from hanging, far arm -36-8 = -44 (glass low, in front, under the spout; drawn over the kettle).
# (Held up off the ground: no ground shadow in the art.)
KETTLE_POUR, _kp = turned(KETTLE.split('/>',1)[1], [0,-40], 108)
KETTLE_POUR_GRIP={"point":_kp,"anchor":"palm"}
# Small tea glass (cha-er glass), milky tea inside; grip on its side wall, fingers wrap round it.
GLASS=("<path d='M-12 -18 L12 -18 L9 18 L-9 18 Z' fill='#eaf4f7' opacity='0.9' stroke='#2E1A10' stroke-width='2.6' stroke-linejoin='round'/>"
 "<path d='M-11 -8 L11 -8 L9 17 L-9 17 Z' fill='#c58a4e'/>"
 "<path d='M-11 -8 L11 -8' stroke='#e9c49a' stroke-width='2'/>"
 "<path d='M-7 -14 L-5 12' stroke='#fff' stroke-width='2' opacity='0.7'/>")
def glass_grip(anchor): return {"point":[-11,2],"anchor":anchor}
GLASS_POUR, _gp = turned(GLASS, [-11,2], 44)
GLASS_POUR_GRIP={"point":_gp,"anchor":"palmB"}
# A small bundle of taka notes (green-blue), held at its lower edge.
MONEY=("<rect x='-16' y='-10' width='32' height='18' rx='2' fill='#7fbf8a' stroke='#2E1A10' stroke-width='2.4' transform='rotate(-8)'/>"
 "<rect x='-15' y='-7' width='32' height='18' rx='2' fill='#9fd3a8' stroke='#2E1A10' stroke-width='2.4'/>"
 "<circle cx='1' cy='2' r='5' fill='none' stroke='#2E1A10' stroke-width='1.6'/>")
MONEY_GRIP={"point":[-12,8],"anchor":"palm"}

def ground(w,h): return {"id":"ground","z":-10,"art":f"<rect x='-400' y='{h-80}' width='{w+800}' height='200' fill='#e8d8ae'/><rect x='-400' y='{h-84}' width='{w+800}' height='6' fill='#c9a86a'/>"}
def stall(x,h):  # tea-stall counter (wooden table with a tin tray), behind which Karim stands
    g=h-80
    return {"id":"stall","z":-5,"art":(f"<rect x='{x-150}' y='{g-150}' width='300' height='16' rx='3' fill='#a8703f' stroke='{INK}' stroke-width='3'/>"
      f"<rect x='{x-138}' y='{g-134}' width='16' height='134' fill='#8a5a30' stroke='{INK}' stroke-width='3'/><rect x='{x+122}' y='{g-134}' width='16' height='134' fill='#8a5a30' stroke='{INK}' stroke-width='3'/>"
      f"<rect x='{x-140}' y='{g-118}' width='280' height='70' fill='#c58a52' stroke='{INK}' stroke-width='3'/>"
      + bn_text("করিমের চা", x, g-75, 30, "#fff6e3"))}
def bench(x,h,seat):
    g=h-80
    return {"id":"bench","z":-4,"art":(f"<rect x='{x-110}' y='{g-seat}' width='220' height='14' rx='3' fill='#9b6a3c' stroke='{INK}' stroke-width='3'/>"
      f"<rect x='{x-96}' y='{g-seat+14}' width='12' height='{seat-14}' fill='#7c522c' stroke='{INK}' stroke-width='3'/><rect x='{x+84}' y='{g-seat+14}' width='12' height='{seat-14}' fill='#7c522c' stroke='{INK}' stroke-width='3'/>")}
def base(w,h,dur,layers=()):
    return {"format":"toon-scene","version":1,"width":w,"height":h,"fps":24,"background":"#fff6e3",
    "world":{"gravity":[0,2200],"ground":h-80,"walls":True},
    "layers":[ground(w,h),*layers],
    "duration":dur,"characters":{"karim":"./karim.toon.json"},
    "camera":{"x":w//2,"y":h//2,"zoom":1},"actors":[],"props":[],"tracks":{},"script":[]}
def play(at,clip,dur,**kw): return {"at":at,"actor":"karim","action":"play","clip":clip,"duration":dur,**kw}
def face(d,at=0): return {"at":at,"actor":"karim","action":"face","direction":d}
def view(v,at=0): return {"at":at,"actor":"karim","action":"pose","control":"view","value":v,"duration":0}
def emo(v,at=0,dur=0): return {"at":at,"actor":"karim","action":"pose","control":"emotion","value":v,"duration":dur}
def grab(prop,fit,at=0): return {"at":at,"actor":"karim","action":"grab","prop":prop,"anchor":fit["anchor"],"fit":[fit]}
def say(at,text,dur):
    vs=["D","B","E","C","D","A","G","D","B","E"]; n=int(dur/0.2)
    return {"at":at,"actor":"karim","action":"say","text":text,"duration":dur,"bubble":False,
            "cues":[{"start":i*0.2,"end":i*0.2+0.16,"value":vs[i%len(vs)]} for i in range(n)]}

# --- sheet stills (640x720) ---
def still(name, script, dur, props=(), layers=(), x=320, scale=1.2):
    s=base(640,720,dur,layers)
    s["actors"]=[{"id":"karim","character":"karim","x":x,"y":640,"scale":scale,"z":6}]
    s["props"]=list(props); s["script"]=script
    (D/f"sheet-{name}.scene.json").write_text(json.dumps(s,ensure_ascii=False))
still("front",[face("right"),view("front"),emo("happy")],1)
still("profile",[face("right")],1)
still("profileL",[face("left")],1)
still("pour",[face("right"),view("side"),grab("kettle",KETTLE_POUR_GRIP),grab("glass",GLASS_POUR_GRIP),play(0,"pourTea",3.4)],3.4,
      props=[{"id":"kettle","x":420,"y":380,"z":7,"scale":1.9,"art":KETTLE_POUR},{"id":"glass","x":420,"y":470,"z":8,"scale":1.5,"art":GLASS_POUR}])
still("wipe",[face("left"),view("side"),grab("glass",glass_grip("palm")),play(0,"wipeGlass",2.8)],2.8,
      props=[{"id":"glass","x":260,"y":420,"z":7,"scale":1.5,"art":GLASS}])
still("count",[face("right"),view("side"),grab("money",MONEY_GRIP),play(0,"countMoney",3.0),emo("smug")],3.0,
      props=[{"id":"money","x":360,"y":430,"z":7,"scale":1.4,"art":MONEY}])
still("laugh",[face("right"),play(0,"bellyLaugh",2.2),emo("joy")],2.2)
still("call",[face("right"),play(0,"callOut",2.4),emo("happy")],2.4)
still("scold",[face("right"),play(0,"scold",2.6),emo("annoyed")],2.6)
still("sit",[face("right"),view("side"),play(0,"sitBench",3.4),emo("calm")],3.4,layers=[bench(300,720,72)])
import json as _j
_p=D/"sheet-sit.scene.json"; _s=_j.loads(_p.read_text(encoding="utf-8")); _s["tracks"]={"actors.karim.parts.skirt.opacity":[[0,1],[0.35,1],[0.6,0]]}; _p.write_text(_j.dumps(_s,ensure_ascii=False),encoding="utf-8")
# grip close-up proof: big scale, kettle handle in the fist
s=base(640,720,3.4); s["actors"]=[{"id":"karim","character":"karim","x":170,"y":980,"scale":2.0,"z":6}]
s["props"]=[{"id":"kettle","x":420,"y":300,"z":7,"scale":3.2,"art":KETTLE_POUR},{"id":"glass","x":420,"y":470,"z":8,"scale":2.5,"art":GLASS_POUR}]
s["script"]=[face("right"),view("side"),grab("kettle",KETTLE_POUR_GRIP),grab("glass",GLASS_POUR_GRIP),play(0,"pourTea",3.4)]
(D/"sheet-kettlegrip.scene.json").write_text(json.dumps(s,ensure_ascii=False))

# --- behaviour test: six shots, hard cuts (1280x720) ---
W,H=1280,720
def shot(name,dur,actor,script,props=(),layers=(),cam=None):
    s=base(W,H,dur,layers); s["actors"]=[actor]; s["props"]=list(props); s["script"]=script
    if cam: s["camera"]=cam
    (D/f"test-{name}.scene.json").write_text(json.dumps(s,ensure_ascii=False))
MED=lambda x:{"x":x,"y":335,"zoom":1.15}
A=lambda x,scale=1.15:{"id":"karim","character":"karim","x":x,"y":640,"scale":scale,"z":6}
# 1 wide: stall, idle breathing then he calls customers, smiles
shot("1call",6.0,A(520),[face("right"),play(0.1,"idle",2.4),emo("happy",2.4,0.3),play(2.5,"callOut",2.4),say(2.6,"এই যে! গরম চা, গরম চা!",2.2),play(5.0,"idle",1.0)],
     layers=[stall(820,H)])
# 2 medium: the long pour, eyes on the glass
shot("2pour",3.4,A(560),[face("right"),view("side"),grab("kettle",KETTLE_POUR_GRIP),grab("glass",GLASS_POUR_GRIP),play(0,"pourTea",3.4),emo("calm",0,0)],
     props=[{"id":"kettle","x":700,"y":330,"z":7,"scale":1.82,"art":KETTLE_POUR},{"id":"glass","x":700,"y":420,"z":8,"scale":1.43,"art":GLASS_POUR}],layers=[stall(900,H)],cam=MED(640))
# 3 medium, facing left: wipes the glass on the gamchha on his near chest
shot("3wipe",4.2,A(700),[face("left"),view("side"),grab("glass",glass_grip("palm")),play(0.2,"wipeGlass",2.8),emo("calm"),play(3.1,"idle",1.1)],
     props=[{"id":"glass","x":600,"y":420,"z":7,"scale":1.43,"art":GLASS}],layers=[stall(380,H)],cam=MED(640))
# 4 medium front: counts the day's money, a pleased smug face
shot("4count",4.2,A(600),[face("right"),view("side"),grab("money",MONEY_GRIP),play(0.2,"countMoney",3.0),emo("smug",0.3,0.4),play(3.3,"idle",0.9)],
     props=[{"id":"money","x":680,"y":430,"z":7,"scale":1.35,"art":MONEY}],cam=MED(640))
# 5 wide: scolds (finger wag) then laughs it off with his belly
shot("5scoldlaugh",6.0,A(640),[face("right"),emo("annoyed",0.1,0.3),play(0.2,"scold",2.6),say(0.4,"এ্যাই! বাকি দিবো না!",1.6),emo("joy",3.0,0.2),play(3.0,"bellyLaugh",2.2),play(5.3,"idle",0.7)])
# 6 wide: walks to the bench and sits down slowly, settles
shot("6sit",6.0,A(260),[face("right"),{"at":0.2,"actor":"karim","action":"walkTo","x":610,"duration":2.2},{"at":2.4,"actor":"karim","action":"pose","control":"view","value":"side","duration":0.4},play(2.6,"sitBench",3.4),emo("calm",2.6,0.4)],
     layers=[bench(600,H,72)])
_p=D/"test-6sit.scene.json"; _s=_j.loads(_p.read_text(encoding="utf-8")); _s["tracks"]={"actors.karim.parts.skirt.opacity":[[0,1],[3.0,1],[3.08,0]]}; _p.write_text(_j.dumps(_s,ensure_ascii=False),encoding="utf-8")
print("scenes ok")
