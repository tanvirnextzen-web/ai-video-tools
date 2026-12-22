import json, pathlib
D=pathlib.Path(__file__).parent
BALL=("<ellipse cx='4' cy='10' rx='24' ry='18' fill='#8f1d28' opacity='0.35'/>"  # contact shadow under fingers
"<circle cx='0' cy='0' r='30' fill='#e63946' stroke='#2E1A10' stroke-width='3'/>"  # full outline, no white mask/halo
"<path d='M-21 -21 A30 30 0 0 1 21 21' fill='none' stroke='#8f1d28' stroke-width='3' opacity='0.5'/>"
"<ellipse cx='-9' cy='-12' rx='8' ry='5' fill='#fff' opacity='0.35'/>")
# Grip fix (Tanvir: "haat ball er vitor diye jacche"): the old grab put the hand anchor on the
# ball CENTRE, so the hand sank through it. fit places a point ON the ball's surface
# (left-lower edge, where fingers wrap) onto the hand anchor; the engine draws the holding
# hand (grip variant, fingers closed) OVER the prop. Ball r34 vs hand ~26px: fingers wrap
# the curve instead of swallowing / being swallowed.
GRAB={"actor":"arif","action":"grab","prop":"ball","anchor":"palm",
      "fit":[{"point":[0,0],"anchor":"palm"}]}
def base(w,h,dur):
    return {"format":"toon-scene","version":1,"width":w,"height":h,"fps":24,"background":"#fff6e3",
    "world":{"gravity":[0,2200],"ground":h-80,"walls":True},
    "layers":[{"id":"ground","z":-10,"art":f"<rect x='-400' y='{h-80}' width='{w+800}' height='200' fill='#e8d8ae'/><rect x='-400' y='{h-84}' width='{w+800}' height='6' fill='#c9a86a'/>"}],
    "duration":dur,"characters":{"arif":"./arif.toon.json"},
    "camera":{"x":w//2,"y":h//2,"zoom":1},"actors":[],"props":[],"tracks":{},"script":[]}
def play(at,clip,dur,**kw): return {"at":at,"actor":"arif","action":"play","clip":clip,"duration":dur,**kw}
shots={
 "front": ([{"at":0,"actor":"arif","action":"face","direction":"right"},
            {"at":0,"actor":"arif","action":"pose","control":"view","value":"front","duration":0},
            {"at":0,"actor":"arif","action":"pose","control":"emotion","value":"happy","duration":0}],1),
 "profile":([{"at":0,"actor":"arif","action":"face","direction":"right"}],1),
 "joy": ([{"at":0,"actor":"arif","action":"face","direction":"right"},
          {"at":0,"actor":"arif","action":"pose","control":"view","value":"front","duration":0},
          {"at":0,"actor":"arif","action":"pose","control":"emotion","value":"joy","duration":0}],1),
 "scratch":([{"at":0,"actor":"arif","action":"face","direction":"right"},
          {"at":0,"actor":"arif","action":"pose","control":"view","value":"front","duration":0},
          play(0,"scratchHead",2.2)],2.2),
 "fidget":([{"at":0,"actor":"arif","action":"face","direction":"right"},
          {"at":0,"actor":"arif","action":"pose","control":"view","value":"front","duration":0},
          play(0,"fidget",3.0)],3.0),
}
for name,(script,dur) in shots.items():
    s=base(640,720,dur)
    s["actors"]=[{"id":"arif","character":"arif","x":320,"y":640,"scale":1.35,"z":6}]
    s["script"]=script
    (D/f"sheet-{name}.scene.json").write_text(json.dumps(s,ensure_ascii=False))
# ball grip close-up proof scene (big scale, hand+ball fill frame)
s=base(640,720,3.0)
s["actors"]=[{"id":"arif","character":"arif","x":250,"y":660,"scale":1.9,"z":6}]
s["props"]=[{"id":"ball","x":430,"y":430,"z":7,"scale":1.65,"art":BALL}]
s["script"]=[{"at":0,"actor":"arif","action":"face","direction":"right"},
             {**GRAB,"at":0.1}, play(0.4,"stance",1.2), play(1.7,"jump",0.9)]
(D/"sheet-ballgrip.scene.json").write_text(json.dumps(s,ensure_ascii=False))
# behaviour test: human nature sequence
s=base(1280,720,28)
s["actors"]=[{"id":"arif","character":"arif","x":200,"y":640,"scale":1.15,"z":6}]
s["props"]=[{"id":"ball","x":820,"y":598,"z":7,"art":BALL}]
cues=[{"start":i*0.22,"end":i*0.22+0.18,"value":v} for i,v in enumerate(["D","B","E","C","D","A","G","D"])]
s["script"]=[
 {"at":0,"actor":"arif","action":"face","direction":"right"},
 play(0.1,"idle",4.0),                                  # weight shift, toe tap, glances
 play(4.2,"fidget",3.0),                                # kid fidget
 play(7.3,"lookTurn",1.0),                              # head looks before body turns
 {"at":8.4,"actor":"arif","action":"walkTo","x":520,"duration":2.2},  # arm swing opposite legs
 {"at":10.7,"actor":"arif","action":"say","text":"পুচু, বলটা ধরো!","duration":1.8,"bubble":False,"cues":cues},
 play(12.6,"point",1.4),
 play(14.1,"laugh",1.8),
 play(16.0,"scratchHead",2.2),
 {"at":18.3,"actor":"arif","action":"walkTo","x":760,"duration":1.6},
 {**GRAB,"at":20.0},                                    # hand ON ball surface
 play(20.4,"stance",1.4),
 play(21.9,"jump",1.0),                                 # anticipation squash + land squash, ball held
 {"at":23.1,"actor":"arif","action":"release","prop":"ball"},
 play(23.6,"wave",1.6),
 {"at":25.3,"actor":"arif","action":"walkTo","x":1020,"duration":2.0},
]
(D/"test.scene.json").write_text(json.dumps(s,ensure_ascii=False))
print("scenes ok")
