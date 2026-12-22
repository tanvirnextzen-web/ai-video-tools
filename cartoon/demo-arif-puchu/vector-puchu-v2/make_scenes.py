import json, pathlib
D = pathlib.Path(__file__).parent
def base(w,h,dur):
    return {"format":"toon-scene","version":1,"width":w,"height":h,"fps":24,
      "background":"#fff6e3",
      "world":{"gravity":[0,2200],"ground":h-80,"walls":True},
      "layers":[{"id":"ground","z":-10,"art":f"<rect x='-400' y='{h-80}' width='{w+800}' height='200' fill='#e8d8ae'/><rect x='-400' y='{h-84}' width='{w+800}' height='6' fill='#c9a86a'/>"}],
      "duration":dur,"characters":{"puchu":"./puchu.toon.json"},
      "camera":{"x":w//2,"y":h//2,"zoom":1},"actors":[],"props":[],"tracks":{},"script":[]}

# sheet stills at each behaviour's peak
shots = {
 "sit":     ([{"at":0,"actor":"puchu","action":"play","clip":"sit","duration":1.4}], 1.4),
 "loaf":    ([{"at":0,"actor":"puchu","action":"play","clip":"loaf","duration":1.8}], 1.8),
 "stretch": ([{"at":0,"actor":"puchu","action":"play","clip":"stretch","duration":1.8}], 1.8),
 "groom":   ([{"at":0,"actor":"puchu","action":"play","clip":"groom","duration":3.2}], 3.2),
}
for name,(script,dur) in shots.items():
    s = base(640,720,dur)
    s["actors"]=[{"id":"puchu","character":"puchu","x":300,"y":640,"scale":1.25,"z":6}]
    s["script"]=script
    (D/f"sheet-{name}.scene.json").write_text(json.dumps(s))

# behaviour sequence: every real-cat clip in one test
s = base(1280,720,23.5)
# a post/leg to rub against + a toy mouse spot for the pounce
s["layers"].append({"id":"post","z":5,"art":"<rect x='1005' y='300' width='34' height='340' rx='14' fill='#8a5a33'/><rect x='1005' y='300' width='10' height='340' fill='#a87444'/>"})
s["actors"]=[{"id":"puchu","character":"puchu","x":240,"y":640,"scale":1.3,"z":6}]
def play(at,clip,dur,**kw): return {"at":at,"actor":"puchu","action":"play","clip":clip,"duration":dur,**kw}
s["script"]=[
 {"at":0,"actor":"puchu","action":"face","direction":"right"},
 {"at":0.1,"actor":"puchu","action":"walkTo","x":520,"duration":1.9},
 play(2.1,"headTilt",2.0),
 play(4.2,"earTwitch",1.6),
 play(5.9,"slowBlink",2.6),
 play(8.6,"sit",1.4),
 play(9.4,"tailFlick",1.8,layer=1,blend="additive"),
 play(11.3,"groom",3.2),
 play(14.6,"loaf",1.8),
 play(16.5,"knead",2.4),
 play(19.0,"stretch",1.7),
 # walk to the post and rub past it, then pounce back at a spot
 {"at":20.8,"actor":"puchu","action":"walkTo","x":880,"duration":1.2},
]
# rub+pounce need their own tail end; extend duration
s["duration"]=26.5
s["script"] += [play(22.1,"rub",2.4), play(24.6,"pounce",2.2)]
# pounce faces right past the post; prey spot implied
(D/"test.scene.json").write_text(json.dumps(s,ensure_ascii=False))
print("scenes ok")
