import json, pathlib
D=pathlib.Path(__file__).parent
def base(w,h,dur):
    return {"format":"toon-scene","version":1,"width":w,"height":h,"fps":24,"background":"#fff6e3",
    "world":{"gravity":[0,2200],"ground":h-80,"walls":True},
    "layers":[{"id":"ground","z":-10,"art":f"<rect x='-400' y='{h-80}' width='{w+800}' height='200' fill='#e8d8ae'/><rect x='-400' y='{h-84}' width='{w+800}' height='6' fill='#c9a86a'/>"}],
    "duration":dur,"characters":{"arif":"./arif.toon.json"},
    "camera":{"x":w//2,"y":h//2,"zoom":1},"actors":[],"props":[],"tracks":{},"script":[]}
shots={
 "front": ([{"at":0,"actor":"arif","action":"face","direction":"right"},
            {"at":0,"actor":"arif","action":"pose","control":"view","value":"front","duration":0},
            {"at":0,"actor":"arif","action":"pose","control":"emotion","value":"happy","duration":0}],1),
 "profile":([{"at":0,"actor":"arif","action":"face","direction":"right"}],1),
 "joy": ([{"at":0,"actor":"arif","action":"face","direction":"right"},
          {"at":0,"actor":"arif","action":"pose","control":"view","value":"front","duration":0},
          {"at":0,"actor":"arif","action":"pose","control":"emotion","value":"joy","duration":0}],1),
 "surprised":([{"at":0,"actor":"arif","action":"face","direction":"right"},
          {"at":0,"actor":"arif","action":"pose","control":"view","value":"front","duration":0},
          {"at":0,"actor":"arif","action":"pose","control":"emotion","value":"surprised","duration":0}],1),
 "facepalm":([{"at":0,"actor":"arif","action":"face","direction":"right"},
          {"at":0,"actor":"arif","action":"pose","control":"view","value":"front","duration":0},
          {"at":0,"actor":"arif","action":"play","clip":"facepalm","duration":1.6}],1.6),
 "scratch":([{"at":0,"actor":"arif","action":"face","direction":"right"},
          {"at":0,"actor":"arif","action":"pose","control":"view","value":"front","duration":0},
          {"at":0,"actor":"arif","action":"play","clip":"scratchHead","duration":2.2}],2.2),
 "sitcross":([{"at":0,"actor":"arif","action":"face","direction":"right"},
          {"at":0,"actor":"arif","action":"pose","control":"view","value":"front","duration":0},
          {"at":0,"actor":"arif","action":"play","clip":"sitCross","duration":2.0}],2.0),
}
for name,(script,dur) in shots.items():
    s=base(640,720,dur)
    s["actors"]=[{"id":"arif","character":"arif","x":320,"y":640,"scale":1.35,"z":6}]
    s["script"]=script
    (D/f"sheet-{name}.scene.json").write_text(json.dumps(s,ensure_ascii=False))
# behaviour test
s=base(1280,720,24)
s["actors"]=[{"id":"arif","character":"arif","x":220,"y":640,"scale":1.15,"z":6}]
# a ball prop to grab
s["props"]=[{"id":"ball","x":760,"y":612,"z":7,"art":"<circle cx='0' cy='0' r='28' fill='#e63946'/><path d='M-28 0 A28 28 0 0 1 28 0' fill='none' stroke='#fff' stroke-width='5'/>"}]
cues=[{"start":i*0.22,"end":i*0.22+0.18,"value":v} for i,v in enumerate(["D","B","E","C","D","A","G","D"])]
def play(at,clip,dur,**kw): return {"at":at,"actor":"arif","action":"play","clip":clip,"duration":dur,**kw}
s["script"]=[
 {"at":0,"actor":"arif","action":"face","direction":"right"},
 {"at":0.1,"actor":"arif","action":"walkTo","x":480,"duration":2.0},
 {"at":2.2,"actor":"arif","action":"say","text":"পুচু, বলটা ধরো!","duration":1.8,"bubble":False,"cues":cues},
 play(4.1,"point",1.4),
 {"at":5.6,"actor":"arif","action":"pose","control":"emotion","value":"surprised","duration":0.3},
 play(6.4,"laugh",1.8),
 play(8.3,"facepalm",1.6),
 play(10.0,"scratchHead",2.2),
 {"at":12.3,"actor":"arif","action":"walkTo","x":720,"duration":1.4},
 play(12.3,"run",1.4),
 {"at":13.8,"actor":"arif","action":"grab","prop":"ball","anchor":"hand"},
 play(14.2,"jump",1.2),
 {"at":15.6,"actor":"arif","action":"release","prop":"ball"},
 play(16.2,"sitCross",3.0),
 {"at":19.4,"actor":"arif","action":"pose","control":"emotion","value":"joy","duration":0.3},
 play(20.0,"wave",1.6),
 {"at":21.8,"actor":"arif","action":"walkTo","x":980,"duration":1.8},
]
(D/"test.scene.json").write_text(json.dumps(s,ensure_ascii=False))
print("scenes ok")
