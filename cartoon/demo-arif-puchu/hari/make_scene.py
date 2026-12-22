import json,pathlib
D=pathlib.Path(__file__).parent
sky="<rect x='-900' y='-500' width='2600' height='1900' fill='#ffe9c4'/><circle cx='120' cy='140' r='58' fill='#ffd94d'/><g fill='#fff'><ellipse cx='420' cy='130' rx='100' ry='32'/><ellipse cx='650' cy='200' rx='80' ry='26'/></g>"
hills="<path d='M-900 920 Q-300 650 350 880 T1500 840 L1500 1450 L-900 1450 Z' fill='#8ccb6a'/>"
def house(x,c): return f"<g transform='translate({x},800)'><rect width='190' height='180' fill='{c}'/><path d='M-16 0 L95 -78 L206 0 Z' fill='#9aa3a8'/><rect x='72' y='82' width='48' height='98' fill='#6b4226'/></g>"
def tree(x,s=1): return f"<g transform='translate({x},980) scale({s})'><rect x='-12' width='24' height='120' fill='#8a5a3b'/><circle cy='-66' r='80' fill='#4fa34a'/><circle cx='-52' cy='-24' r='48' fill='#5cb356'/><circle cx='52' cy='-24' r='48' fill='#439544'/></g>"
houses=house(250,'#f6d7a8')+tree(210,1.05)+tree(520,.85)
# LEFT zone: Karim tea stall
stall="""<g><rect x='-30' y='860' width='230' height='220' fill='#a9743f'/><rect x='-42' y='842' width='254' height='30' rx='8' fill='#7c4f27'/>
<rect x='-10' y='580' width='16' height='280' fill='#6b4226'/><rect x='178' y='580' width='16' height='280' fill='#6b4226'/>
<path d='M-60 585 L92 492 L245 585 L212 618 L92 548 L-28 618 Z' fill='#d93a2b'/><path d='M15 540 L92 492 L170 540 L148 564 L92 528 L38 564 Z' fill='#fff3d6'/>
<rect x='8' y='772' width='40' height='62' rx='8' fill='#dff3ff' stroke='#8a5a3b' stroke-width='4'/><circle cx='28' cy='806' r='14' fill='#f28c28'/>
<rect x='128' y='768' width='44' height='66' rx='8' fill='#dff3ff' stroke='#8a5a3b' stroke-width='4'/></g>"""
# RIGHT zone: Ma veranda steps + house wall
veranda="""<g><rect x='585' y='600' width='300' height='480' fill='#f9e3c0'/><path d='M565 605 L735 505 L905 605 Z' fill='#b45a1b'/>
<rect x='690' y='760' width='86' height='210' fill='#6b4226'/><rect x='612' y='690' width='56' height='66' fill='#dff3ff'/>
<rect x='560' y='1010' width='240' height='26' fill='#c9a876'/><rect x='535' y='1038' width='265' height='26' fill='#bb9868'/><rect x='510' y='1066' width='290' height='26' fill='#a98858'/></g>"""
ground="<rect x='-1200' y='1072' width='3400' height='420' fill='#c99a5b'/><ellipse cx='360' cy='1115' rx='150' ry='30' fill='#7ec8e3' opacity='.85'/><ellipse cx='360' cy='1108' rx='105' ry='19' fill='#a8dcf2'/><g fill='#6db84f'><ellipse cx='90' cy='1160' rx='90' ry='18'/><ellipse cx='620' cy='1185' rx='110' ry='20'/></g>"
shadow="<g fill='#000' opacity='.2'><ellipse cx='360' cy='1080' rx='300' ry='16'/></g>"
fg="<g><circle cx='35' cy='1245' r='20' fill='#f5a623'/><circle cx='80' cy='1265' r='16' fill='#e2584a'/><circle cx='685' cy='1250' r='20' fill='#f5a623'/><circle cx='640' cy='1270' r='15' fill='#e2584a'/></g>"
pot="<g><ellipse cx='0' cy='46' rx='52' ry='13' fill='#d93a2b'/><path d='M-38 -38 Q-62 8 -34 42 Q0 58 34 42 Q62 8 38 -38 Q0 -24 -38 -38Z' fill='#b45a1b' stroke='#7c3a0e' stroke-width='5'/><ellipse cy='-40' rx='40' ry='13' fill='#7ec8e3' stroke='#7c3a0e' stroke-width='5'/><path d='M-30 -6 Q0 8 30 -6' stroke='#e08a3c' stroke-width='7' fill='none'/></g>"
brick="<g><rect x='-34' y='-16' width='68' height='32' rx='5' fill='#c0392b' stroke='#7b241c' stroke-width='4'/></g>"
drop="<path d='M0 -16 Q13 4 0 16 Q-13 4 0 -16Z' fill='#4db3e8'/>"
S=[]
def a(at,**kw): S.append({"at":at,**kw})
def say(at,who,text,dur=2.2):
 a(at,actor=who,action="say",text=text,duration=dur,bubble=False)
 a(at,actor=who,action="play",clip="talk",duration=min(dur,2.0))
for who in ["arif","puchu","rasel","mitu","bhulu","ma","karim"]:
 a(0,actor=who,action="play",clip="idle",loop=True,layer=-1)
a(0,actor="puchu",action="grab",prop="pot",anchor="head",fit=[{"point":[0,58],"anchor":"head"}])
# beats: (time, speaker, line)
lines=[(0.4,"puchu","ধরলাম তো!"),(3.4,"karim","মা’র কাছে নিয়ে যা।"),(6.4,"puchu","এক ফোঁটাও না!"),
(9.4,"arif","ইটটা সরাই!"),(12.4,"arif","হয়ে গেছে!"),(15.4,"rasel","দৌড়া, চ্যাম্প!"),(18.4,"puchu","আস্তে, আস্তে!"),
(21.4,"mitu","ডান দিকে!"),(24.4,"mitu","মাথা নিচু!"),(27.4,"puchu","ব্যালান্স ঠিক আছে!"),
(36.4,"arif","ধরে রেখেছি!"),(39.4,"rasel","হায়, ভিজে গেলাম!"),(42.4,"puchu","সব ঠিক আছে!"),
(45.4,"karim","পানি গেল কই?"),(48.4,"puchu","পৌঁছে গেছি!"),(51.4,"mitu","ভেতরে দেখো।"),
(54.4,"ma","বাহ, খুব সুন্দর।"),(57.4,"karim","পানি শেষ?"),(60.4,"ma","এক ফোঁটা বাকি।"),
(63.4,"puchu","আমিই তো—"),(69.4,"ma","ধরলাম তো!")]
for at,who,t in lines: say(at,who,t)
# Puchu journey left->right, pauses at beats
journey=[(0,175),(6,175),(9,235),(15,270),(21,320),(27,365),(33,405),(39,445),(45,485),(51,545),(72,545)]
for (t0,x0),(t1,x1) in zip(journey,journey[1:]):
 if x1!=x0: a(t0,actor="puchu",action="walkTo",x=x1,duration=t1-t0)
# helpers enter / act
a(3,actor="karim",action="play",clip="point",duration=2)
a(9,actor="arif",action="walkTo",x=300,duration=3)
a(12,actor="arif",action="play",clip="dribble",duration=1.2)
a(12.3,prop="brick",action="impulse",vector=[420,-260])
a(15,actor="rasel",action="walkTo",x=470,duration=2.5)
a(15.2,actor="rasel",action="play",clip="cheer",duration=2.4)
a(21,actor="mitu",action="walkTo",x=500,duration=2.5)
a(24,actor="mitu",action="play",clip="dodge",duration=1.8)
a(30,actor="bhulu",action="walkTo",x=330,duration=3)
a(30.5,actor="bhulu",action="play",clip="bark",duration=2)
a(33.5,actor="bhulu",action="play",clip="paw",duration=2)
a(36,actor="arif",action="walkTo",x=390,duration=2)
a(36.2,actor="arif",action="play",clip="hold",duration=2.4)
a(39,actor="rasel",action="walkTo",x=520,duration=1.5)
a(39.6,actor="rasel",action="play",clip="shake" if False else "scared",duration=1.8)
a(45,actor="karim",action="play",clip="shrug",duration=2)
a(51,actor="mitu",action="play",clip="point",duration=2)
a(54,actor="ma",action="play",clip="present",duration=2.4)
a(54.2,actor="puchu",action="release",prop="pot")
a(60,actor="ma",action="play",clip="hold",duration=2.4)
a(66,actor="puchu",action="pose",control="emotion",value="surprised",duration=.3)
a(69,actor="ma",action="play",clip="present",duration=2.6)
for who,emo,t in [("puchu","excited",0.2),("arif","surprised",12.2),("rasel","joy",15.2),("mitu","scared",24.2),("puchu","surprised",39.5),("ma","happy",54.2)]:
 a(t,actor=who,action="pose",control="emotion",value=emo,duration=.3)
# spill drops: impulse from pot approx positions at spill beats
spills=[(7,235),(13,285),(19,335),(25,380),(34,420),(40,460)]
for t,x in spills:
 a(t,actor="puchu",action="fx",type="splash",anchor="head",duration=1.1,scale=.32,offset=[0,-70])
a(66.5,actor="puchu",action="fx",type="splash",anchor="head",duration=1.2,scale=.22,offset=[0,-70])
# camera cuts
cams=[(0,300,820,1.35),(3,360,780,.92),(9,330,850,1.15),(15,400,800,1.05),(24,430,820,1.15),(33,440,800,1.05),(42,460,780,.95),(51,540,820,1.2),(60,580,800,1.3),(66,580,820,1.45),(69.5,580,820,1.45)]
for t,x,y,z in cams: a(t,action="camera",x=x,y=y,zoom=z,duration=.5)
props=[{"id":"pot","x":175,"y":820,"z":8,"art":pot},
 {"id":"brick","x":300,"y":1056,"z":3,"art":brick,"body":{"type":"dynamic","shape":{"box":[68,32]},"restitution":.25,"friction":.8,"density":1}}]

scene={"format":"toon-scene","version":1,"width":720,"height":1280,"fps":24,"duration":72,"background":"#ffe9c4",
"characters":{k:f"{k}.toon.json" for k in ["arif","puchu","rasel","mitu","bhulu","ma","karim"]},
"world":{"gravity":[0,2200],"ground":1072,"walls":True},
"camera":{"x":300,"y":820,"zoom":1.35},
"layers":[{"id":"sky","parallax":0,"z":-100,"art":sky},{"id":"hills","parallax":.3,"z":-80,"art":hills},
{"id":"houses","parallax":.6,"z":-60,"art":houses},{"id":"stall","parallax":.85,"z":-45,"art":stall},
{"id":"veranda","parallax":.85,"z":-44,"art":veranda},{"id":"ground","z":-40,"art":ground},
{"id":"shadow","z":-35,"art":shadow},{"id":"fg","parallax":1.25,"z":40,"art":fg}],
"actors":[
{"id":"karim","character":"karim","x":95,"y":1072,"scale":1.05,"z":2},
{"id":"puchu","character":"puchu","x":175,"y":1072,"scale":1.1,"z":5},
{"id":"arif","character":"arif","x":-260,"y":1072,"scale":1.1,"z":3},
{"id":"rasel","character":"rasel","x":980,"y":1072,"scale":1.05,"z":3},
{"id":"mitu","character":"mitu","x":990,"y":1072,"scale":1.05,"z":3},
{"id":"bhulu","character":"bhulu","x":-280,"y":1072,"scale":1.05,"z":4},
{"id":"ma","character":"ma","x":645,"y":1038,"scale":1.08,"flip":True,"z":2}],
"props":props,"script":S}
(D/"scene.json").write_text(json.dumps(scene,ensure_ascii=False,indent=1))
print("scene",len(S),"lines",len(lines))
