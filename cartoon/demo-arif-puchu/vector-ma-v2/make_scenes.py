import json, pathlib
D=pathlib.Path(__file__).parent
# Steel plate with rice mound; grip point ON rim surface (Arif ball lesson:
# centre fit = hand through prop). Fingers wrap rim, thumb under.
PLATE=("<ellipse cx='0' cy='4' rx='46' ry='13' fill='#9aa7b1' stroke='#2E1A10' stroke-width='3'/>"
"<ellipse cx='0' cy='0' rx='46' ry='13' fill='#d7dee5' stroke='#2E1A10' stroke-width='3'/>"
"<ellipse cx='0' cy='-1' rx='34' ry='8' fill='#f4f7f9'/>"
"<path d='M-20 -2 Q0 -26 20 -2 Q0 4 -20 -2' fill='#fffdf5' stroke='#d8cfb8' stroke-width='2'/>"
"<circle cx='8' cy='-12' r='4' fill='#7fb069'/><circle cx='-6' cy='-9' r='3.5' fill='#e63946'/>")
GRAB={"actor":"ma","action":"grab","prop":"plate","anchor":"palm",
      "fit":[{"point":[-18,10],"anchor":"palm"}]}
def base(w,h,dur):
    return {"format":"toon-scene","version":1,"width":w,"height":h,"fps":24,"background":"#fff6e3",
    "world":{"gravity":[0,2200],"ground":h-80,"walls":True},
    "layers":[{"id":"ground","z":-10,"art":f"<rect x='-400' y='{h-80}' width='{w+800}' height='200' fill='#e8d8ae'/><rect x='-400' y='{h-84}' width='{w+800}' height='6' fill='#c9a86a'/>"}],
    "duration":dur,"characters":{"ma":"./ma.toon.json"},
    "camera":{"x":w//2,"y":h//2,"zoom":1},"actors":[],"props":[],"tracks":{},"script":[]}
def play(at,clip,dur,**kw): return {"at":at,"actor":"ma","action":"play","clip":clip,"duration":dur,**kw}
def front(emotion=None):
    s=[{"at":0,"actor":"ma","action":"face","direction":"right"},
       {"at":0,"actor":"ma","action":"pose","control":"view","value":"front","duration":0}]
    if emotion: s.append({"at":0,"actor":"ma","action":"pose","control":"emotion","value":emotion,"duration":0})
    return s
shots={
 "front":(front("happy"),1),
 "profile":([{"at":0,"actor":"ma","action":"face","direction":"right"}],1),
 "joy":(front("joy"),1),
 "scold":(front()+[play(0,"scold",2.6)],2.6),
 "gasp":(front("surprised")+[play(0,"gasp",2.0)],2.0),
 "sit":(front()+[play(0,"sitDown",2.4)],2.4),
 "bend":([{"at":0,"actor":"ma","action":"face","direction":"right"},play(0,"bendPick",2.6)],1.4),
}
for name,(script,dur) in shots.items():
    s=base(640,720,dur)
    s["actors"]=[{"id":"ma","character":"ma","x":320,"y":640,"scale":1.3,"z":6}]
    s["script"]=script
    (D/f"sheet-{name}.scene.json").write_text(json.dumps(s,ensure_ascii=False))
# plate grip close-up
s=base(640,720,3.0)
s["actors"]=[{"id":"ma","character":"ma","x":240,"y":660,"scale":1.85,"z":6}]
s["props"]=[{"id":"plate","x":450,"y":430,"z":7,"scale":1.5,"art":PLATE}]
s["script"]=[{"at":0,"actor":"ma","action":"face","direction":"right"},
             {**GRAB,"at":0.1}, play(0.4,"hold",2.4)]
(D/"sheet-plategrip.scene.json").write_text(json.dumps(s,ensure_ascii=False))
# behaviour test: mother nature sequence
s=base(1280,720,32)
s["actors"]=[{"id":"ma","character":"ma","x":180,"y":640,"scale":1.12,"z":6}]
s["props"]=[{"id":"plate","x":760,"y":626,"z":7,"art":PLATE}]
cues=[{"start":i*0.22,"end":i*0.22+0.18,"value":v} for i,v in enumerate(["D","B","E","C","D","A","G","D"])]
s["script"]=[
 {"at":0,"actor":"ma","action":"face","direction":"right"},
 play(0.1,"idle",3.0),
 {"at":3.2,"actor":"ma","action":"walkTo","x":460,"duration":2.6},   # saree sway walk
 {"at":6.0,"actor":"ma","action":"say","text":"পুচু, খেতে আয়!","duration":1.8,"bubble":False,"cues":cues},
 play(8.0,"scold",2.6),                                              # hands waist, finger wag
 play(10.8,"laugh",1.6),
 {"at":12.6,"actor":"ma","action":"pose","control":"emotion","value":"surprised","duration":0.2},
 play(12.7,"gasp",2.0),                                               # hand to mouth
 {"at":14.9,"actor":"ma","action":"pose","control":"emotion","value":"happy","duration":0.2},
 {"at":15.0,"actor":"ma","action":"walkTo","x":700,"duration":2.0},
 play(17.2,"bendPick",2.6),                                           # bend to plate
 {**GRAB,"at":18.6},                                                  # grasp at bottom of bend
 play(20.0,"hold",1.2),
 {"at":21.4,"actor":"ma","action":"walkTo","x":950,"duration":2.4},   # carry plate
 {"at":24.0,"actor":"ma","action":"release","prop":"plate"},
 play(24.4,"sitDown",2.4),
 play(27.0,"wave",1.6),                                               # call wave
 {"at":28.8,"actor":"ma","action":"say","text":"আরিফ, এদিকে আয়!","duration":1.8,"bubble":False,"cues":cues},
]
(D/"test.scene.json").write_text(json.dumps(s,ensure_ascii=False))
print("scenes ok")
