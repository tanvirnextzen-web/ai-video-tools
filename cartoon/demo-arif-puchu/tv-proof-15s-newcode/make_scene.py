#!/usr/bin/env python3
import json, copy
from pathlib import Path
D=Path(__file__).parent; SRC=D.parent/"tan-dilei-ashe"
scene=json.loads((SRC/"scene-final.json").read_text())
voice=json.loads((SRC/"voice-timeline-final.json").read_text())["lines"]
tl=json.loads((D.parent/"tv-proof-15s/timeline.json").read_text())
scene["duration"]=15
scene["actors"]=[a for a in scene["actors"] if a["id"] in ("karim","puchu","ma","arif")]
pos={"karim":275,"puchu":470,"ma":1130,"arif":950}
for a in scene["actors"]: a["x"]=pos[a["id"]]
keep=("magnet","spoon1","spoon2","spoon3","needle","shadow_karim","shadow_puchu","shadow_ma","shadow_arif")
scene["props"]=[p for p in scene["props"] if p["id"] in keep]
# Puchu walks 620->470 (6.5-10.2); magnet mouth offset (+123,-110) from 6.5, drops 10.6
scene["tracks"]={
 "props.magnet.x":[[0,660],[6.5,660],[6.7,610],[10.2,840],[10.6,840],[15,840]],
 "props.magnet.y":[[0,600],[6.5,600],[6.7,510],[10.2,510],[10.6,600],[15,600]],
 "props.spoon1.x":[[0,72],[6.7,72],[6.95,634],[10.2,864],[10.6,870],[15,870]],
 "props.spoon1.y":[[0,448],[6.7,448],[6.95,488],[10.2,488],[10.6,585],[15,585]],
 "props.spoon2.x":[[0,104],[8.1,104],[8.35,740],[10.2,832],[10.6,838],[15,838]],
 "props.spoon2.y":[[0,448],[8.1,448],[8.35,500],[10.2,500],[10.6,595],[15,595]],
 "props.spoon3.x":[[0,136],[9.5,136],[9.65,830],[10.2,888],[10.6,894],[15,894]],
 "props.spoon3.y":[[0,448],[9.5,448],[9.65,525],[10.2,525],[10.6,605],[15,605]],
 "props.needle.x":[[0,820],[12.35,820],[12.6,860],[13.2,1010],[15,1010]],
 "props.needle.y":[[0,612],[12.35,612],[12.6,560],[13.2,470],[15,470]],
 "props.shadow_karim.x":[[0,275],[15,275]],
 "props.shadow_puchu.x":[[0,470],[6.5,470],[10.2,700],[15,700]],
 "props.shadow_ma.x":[[0,1130],[15,1130]],
 "props.shadow_arif.x":[[0,950],[15,950]],
}
def say(at,idx,dur):
    l=voice[idx]; cues=[]
    for c in l["cues"]:
        s=c["start"]*dur/l["dur"]; e=min(dur,c["end"]*dur/l["dur"])
        cues.append({"start":round(s,3),"end":round(e,3),"value":c["value"]})
    return {"at":at,"actor":l["speaker"],"action":"say","text":l["script"],"duration":dur,"bubble":False,"cues":cues}
def cam(at,x,y,z): return {"at":at,"action":"camera","x":x,"y":y,"zoom":z,"duration":0}
def pose(at,actor,v): return {"at":at,"actor":actor,"action":"pose","control":"emotion","value":v,"duration":0.2}
def face(at,actor,d): return {"at":at,"actor":actor,"action":"face","direction":d}
S=[cam(0,640,390,1.0),face(0,"karim","right"),face(0,"puchu","right"),face(0,"ma","left"),face(0,"arif","left"),
 pose(0,"ma","sad"),pose(0,"puchu","curious"),pose(0,"karim","blank"),pose(0,"arif","neutral"),
 say(0.4,2,3.12),
 cam(3.8,620,430,1.3),pose(3.8,"puchu","smug"),pose(3.8,"ma","neutral"),
 say(3.8,3,2.58),
 # magnet pickup: head down via determined, walk left quadruped
 cam(6.5,620,450,1.25),face(6.5,"puchu","right"),pose(6.5,"puchu","determined"),
 {"at":6.5,"actor":"puchu","action":"walkTo","x":700,"duration":3.7},
 pose(6.7,"karim","surprised"),say(6.7,4,1.24),
 pose(8.1,"karim","angry"),say(8.1,5,1.2),
 pose(9.5,"karim","surprised"),say(9.5,6,0.56),
 cam(10.2,950,430,1.9),pose(10.2,"arif","surprised"),
 {"at":10.3,"actor":"arif","action":"reach","chain":"handF","target":{"prop":"magnet","point":[-10,-20]},"duration":0.4},
 {"at":10.8,"actor":"arif","action":"reach","chain":"handF","target":None,"duration":0.3},
 cam(11.0,760,480,1.8),face(11.0,"puchu","right"),pose(11.0,"puchu","smug"),say(11.0,15,1.08),
 cam(12.4,920,430,1.35),pose(12.4,"ma","joy"),
 {"at":12.4,"actor":"ma","action":"reach","chain":"handF","target":{"prop":"needle","point":[0,0]},"duration":0.5},
 say(12.4,12,1.18),
 {"at":13.4,"actor":"ma","action":"reach","chain":"handF","target":None,"duration":0.3},
 cam(13.8,320,470,1.55),pose(13.8,"karim","blank"),say(13.8,14,0.88),
 pose(14.6,"karim","surprised"),
]
scene["script"]=S
(D/"scene.json").write_text(json.dumps(scene,ensure_ascii=False))
(D/"timeline.json").write_text(json.dumps(tl,ensure_ascii=False,indent=1))
logic=json.loads((D.parent/"tv-proof-15s/logic.json").read_text())
(D/"logic.json").write_text(json.dumps(logic,indent=1))
print("scene ok",len(S))
