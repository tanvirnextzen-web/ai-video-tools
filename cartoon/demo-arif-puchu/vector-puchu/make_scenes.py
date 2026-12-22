import json, pathlib
D = pathlib.Path(__file__).parent
def base(w,h,dur):
    return {"format":"toon-scene","version":1,"width":w,"height":h,"fps":24,
      "background":"#fff6e3",
      "world":{"gravity":[0,2200],"ground":h-80,"walls":True},
      "layers":[{"id":"ground","z":-10,"art":f"<rect x='-400' y='{h-80}' width='{w+800}' height='200' fill='#e8d8ae'/><rect x='-400' y='{h-84}' width='{w+800}' height='6' fill='#c9a86a'/>"}],
      "duration":dur,"characters":{"puchu":"./puchu.toon.json"},
      "camera":{"x":w//2,"y":h//2,"zoom":1},"actors":[],"props":[],"tracks":{},"script":[]}

# sheet stills: front / profile / half / joy / surprised / sit
shots = {
 "front":     ([{"at":0,"actor":"puchu","action":"pose","control":"view","value":"front","duration":0}], 0.1),
 "profile":   ([{"at":0,"actor":"puchu","action":"face","direction":"right"}], 0.1),
 "half":      ([{"at":0,"actor":"puchu","action":"pose","control":"view","value":"half","duration":0}], 0.1),
 "joy":       ([{"at":0,"actor":"puchu","action":"pose","control":"view","value":"front","duration":0},
                {"at":0,"actor":"puchu","action":"pose","control":"emotion","value":"joy","duration":0}], 0.1),
 "surprised": ([{"at":0,"actor":"puchu","action":"pose","control":"emotion","value":"surprised","duration":0}], 0.1),
 "sit":       ([{"at":0,"actor":"puchu","action":"play","clip":"sit","duration":2}], 1.2),
}
for name,(script,t) in shots.items():
    s = base(640,720,2)
    s["actors"]=[{"id":"puchu","character":"puchu","x":320,"y":640,"scale":1.25,"z":6}]
    s["script"]=script
    (D/f"sheet-{name}.scene.json").write_text(json.dumps(s))

# 8s movement test: walk -> talk (viseme cues) -> jump -> sit+wag, joy/surprised
s = base(1280,720,8)
s["actors"]=[{"id":"puchu","character":"puchu","x":300,"y":640,"scale":1.35,"z":6}]
cues=[{"start":i*0.22,"end":i*0.22+0.18,"value":v} for i,v in enumerate(["D","B","E","C","D","A","G","D"])]
s["script"]=[
 {"at":0,"actor":"puchu","action":"face","direction":"right"},
 {"at":0.2,"actor":"puchu","action":"walkTo","x":760,"duration":2.4},
 {"at":2.8,"actor":"puchu","action":"pose","control":"emotion","value":"surprised","duration":0.25},
 {"at":3.1,"actor":"puchu","action":"say","text":"টান দিলেই আসে!","duration":1.8,"bubble":False,"cues":cues},
 {"at":5.1,"actor":"puchu","action":"play","clip":"jump","duration":1.1},
 {"at":6.3,"actor":"puchu","action":"play","clip":"sit","duration":1.6},
 {"at":6.5,"actor":"puchu","action":"play","clip":"wag","duration":1.4,"layer":1,"blend":"additive"},
 {"at":6.6,"actor":"puchu","action":"pose","control":"emotion","value":"joy","duration":0.3},
]
(D/"test.scene.json").write_text(json.dumps(s,ensure_ascii=False))
print("scenes ok")
