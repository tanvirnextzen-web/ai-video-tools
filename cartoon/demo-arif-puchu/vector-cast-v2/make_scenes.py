import json, pathlib
D=pathlib.Path(__file__).parent
CH=["arif","puchu","ma","karim","rasel","mitu","bhulu"]
def base(w,h,dur):
    return {"format":"toon-scene","version":1,"width":w,"height":h,"fps":24,"background":"#fff6e3",
    "world":{"gravity":[0,2200],"ground":h-80,"walls":True},
    "layers":[{"id":"ground","z":-10,"art":f"<rect x='-400' y='{h-80}' width='{w+800}' height='200' fill='#e8d8ae'/><rect x='-400' y='{h-84}' width='{w+800}' height='6' fill='#c9a86a'/>"}],
    "duration":dur,"characters":{c:f"./{c}.toon.json" for c in CH},
    "camera":{"x":w//2,"y":h//2,"zoom":1},"actors":[],"props":[],"tracks":{},"script":[]}
# individual sheet frames
for c in CH:
    s=base(640,720,1)
    scale={"arif":1.35,"puchu":1.3,"ma":1.2,"karim":1.2,"rasel":1.35,"mitu":1.45,"bhulu":1.3}[c]
    s["actors"]=[{"id":c,"character":c,"x":320,"y":640,"scale":scale,"z":6}]
    s["script"]=[{"at":0,"actor":c,"action":"face","direction":"right"}]
    if c not in ("puchu","bhulu"):
        s["script"].append({"at":0,"actor":c,"action":"pose","control":"view","value":"front","duration":0})
        s["script"].append({"at":0,"actor":c,"action":"pose","control":"emotion","value":"happy","duration":0})
    (D/f"sheet-{c}.scene.json").write_text(json.dumps(s))
# 5s movement test
s=base(1280,720,5)
pos={"karim":150,"ma":330,"mitu":500,"arif":640,"puchu":800,"rasel":960,"bhulu":1120}
scale={"arif":0.95,"puchu":1.0,"ma":0.88,"karim":0.88,"rasel":0.95,"mitu":1.0,"bhulu":0.95}
s["actors"]=[{"id":c,"character":c,"x":pos[c],"y":640,"scale":scale[c],"z":6} for c in CH]
cues=[{"start":i*0.22,"end":i*0.22+0.18,"value":v} for i,v in enumerate(["D","B","E","C","D","A","G","D"])]
S=[{"at":0,"actor":c,"action":"face","direction":"right"} for c in CH]
S+=[{"at":0.2,"actor":"arif","action":"walkTo","x":760,"duration":2.2},
 {"at":0.2,"actor":"puchu","action":"walkTo","x":920,"duration":2.2},
 {"at":0.4,"actor":"arif","action":"say","text":"টান দিলেই আসে!","duration":1.8,"bubble":False,"cues":cues},
 {"at":2.6,"actor":"ma","action":"pose","control":"emotion","value":"joy","duration":0.3},
 {"at":2.6,"actor":"karim","action":"pose","control":"emotion","value":"surprised","duration":0.3},
 {"at":2.8,"actor":"rasel","action":"walkTo","x":860,"duration":1.6},
 {"at":2.8,"actor":"bhulu","action":"walkTo","x":1010,"duration":1.6},
 {"at":3.0,"actor":"mitu","action":"pose","control":"emotion","value":"joy","duration":0.3},
 {"at":3.2,"actor":"puchu","action":"pose","control":"emotion","value":"smug","duration":0.3}]
s["script"]=S
(D/"test.scene.json").write_text(json.dumps(s,ensure_ascii=False))
print("scenes ok")
