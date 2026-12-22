import json,pathlib
D=pathlib.Path(__file__).parent
# Shimulpara BG: sky/sun/clouds, hills, tin-roof houses+trees, Karim tea stall (right), dirt ground, FG fence
sky="<rect x='-900' y='-500' width='2600' height='1900' fill='#bfe8f7'/><circle cx='610' cy='150' r='64' fill='#ffe27a'/><g fill='#fff'><ellipse cx='140' cy='170' rx='105' ry='36'/><ellipse cx='430' cy='105' rx='85' ry='30'/></g>"
hills="<path d='M-900 920 Q-300 640 350 880 T1500 840 L1500 1450 L-900 1450 Z' fill='#8ccb6a'/>"
def house(x,c): return f"<g transform='translate({x},790)'><rect width='210' height='190' fill='{c}'/><path d='M-18 0 L105 -84 L228 0 Z' fill='#9aa3a8'/><path d='M-18 0 L105 -84 L228 0' stroke='#6e787d' stroke-width='7' fill='none'/><rect x='80' y='86' width='52' height='104' fill='#6b4226'/><rect x='18' y='52' width='42' height='42' fill='#dff3ff'/></g>"
def tree(x,s=1): return f"<g transform='translate({x},980) scale({s})'><rect x='-13' width='26' height='130' fill='#8a5a3b'/><circle cy='-72' r='88' fill='#4fa34a'/><circle cx='-58' cy='-28' r='52' fill='#5cb356'/><circle cx='58' cy='-28' r='52' fill='#439544'/></g>"
houses=house(-620,'#f6d7a8')+house(-330,'#f9c6c0')+house(-40,'#cdeac0')+tree(-520)+tree(150,1.1)+tree(760,0.9)
# tea stall right: counter, posts, striped awning, jars, bench
stall="""<g>
<rect x='470' y='850' width='300' height='230' fill='#a9743f'/><rect x='455' y='830' width='330' height='34' rx='8' fill='#7c4f27'/>
<rect x='485' y='560' width='18' height='300' fill='#6b4226'/><rect x='740' y='560' width='18' height='300' fill='#6b4226'/>
<path d='M440 565 L620 470 L805 565 L770 600 L620 525 L475 600 Z' fill='#d93a2b'/>
<path d='M520 522 L620 470 L720 522 L695 548 L620 505 L545 548 Z' fill='#fff3d6'/>
<g><rect x='500' y='765' width='44' height='66' rx='8' fill='#dff3ff' stroke='#8a5a3b' stroke-width='4'/><circle cx='522' cy='800' r='15' fill='#f28c28'/></g>
<g><rect x='700' y='760' width='48' height='70' rx='8' fill='#dff3ff' stroke='#8a5a3b' stroke-width='4'/><rect x='708' y='785' width='32' height='36' fill='#8a5a3b'/></g>
<rect x='430' y='1010' width='180' height='26' rx='8' fill='#7c4f27'/><rect x='445' y='1036' width='18' height='60' fill='#6b4226'/><rect x='575' y='1036' width='18' height='60' fill='#6b4226'/>
</g>"""
ground="<rect x='-1200' y='1072' width='3400' height='420' fill='#c99a5b'/><path d='M-1200 1125 Q360 1095 2200 1125' stroke='#b48348' stroke-width='14' fill='none'/><g fill='#6db84f'><ellipse cx='60' cy='1150' rx='90' ry='20'/><ellipse cx='660' cy='1180' rx='110' ry='22'/></g>"
shadow="<g fill='#000' opacity='.22'><ellipse cx='105' cy='1078' rx='70' ry='14'/><ellipse cx='250' cy='1078' rx='80' ry='15'/><ellipse cx='405' cy='1078' rx='85' ry='15'/><ellipse cx='655' cy='1078' rx='80' ry='15'/><ellipse cx='600' cy='850' rx='70' ry='12'/></g>"
syrup="<path d='M0 0 Q30 90 18 190' stroke='#e07b1f' stroke-width='13' fill='none' stroke-linecap='round'/><circle cx='18' cy='200' r='13' fill='#e07b1f'/>"
fg="<g stroke='#7c4f27' stroke-width='13'><path d='M-40 1260 L760 1235'/></g><g fill='#8a5a3b'><rect x='20' y='1190' width='18' height='95'/><rect x='210' y='1185' width='18' height='95'/><rect x='640' y='1180' width='18' height='95'/></g>"
jilapi="<g><circle r='30' fill='#e07b1f' stroke='#9c4f08' stroke-width='5'/><path d='M-22 4 a22 22 0 1 1 22 18 a15 15 0 1 0 -15 -13 a8 8 0 1 1 8 7' fill='none' stroke='#ffb347' stroke-width='7' stroke-linecap='round'/><path d='M-8 -42 q8 -16 0 -30 M12 -42 q8 -16 0 -30' stroke='#fff' stroke-width='6' fill='none' opacity='.85' stroke-linecap='round'/></g>"
plate="<ellipse rx='62' ry='17' fill='#e8eef2' stroke='#9aa3a8' stroke-width='4'/>"
fan="<g><path d='M0 0 L-58 -92 A108 108 0 0 1 58 -92 Z' fill='#f6d7a8' stroke='#b48348' stroke-width='5'/><path d='M0 0 L-34 -104 M0 0 L0 -112 M0 0 L34 -104' stroke='#b48348' stroke-width='4'/><rect x='-6' y='-4' width='12' height='52' rx='6' fill='#7c4f27'/></g>"
kettle="<g><path d='M-52 38 L-38 -34 Q0 -58 38 -34 L52 38 Q0 54 -52 38Z' fill='#c7d0d6' stroke='#6e787d' stroke-width='5'/><path d='M38 -18 L82 -42 L88 -28 L48 2Z' fill='#aeb9c0' stroke='#6e787d' stroke-width='4'/><path d='M-40 -24 Q-82 -6 -70 30' fill='none' stroke='#6e787d' stroke-width='9'/><ellipse cy='-42' rx='34' ry='12' fill='#8a5a3b'/></g>"
lid="<ellipse rx='36' ry='13' fill='#8a5a3b' stroke='#5e3a1c' stroke-width='4'/>"
cup="<g><path d='M-26 -20 L26 -20 L18 26 L-18 26Z' fill='#fff' stroke='#9aa3a8' stroke-width='4'/><ellipse cy='-20' rx='26' ry='8' fill='#b45a1b'/></g>"
S=[]
def a(at,**kw): S.append({"at":at,**kw})
for who in ["arif","puchu","mitu","karim"]: a(0,actor=who,action="play",clip="idle",loop=True,layer=-1)
a(0,actor="puchu",action="lookAt",target="jilapi"); a(0,actor="arif",action="lookAt",target="puchu")
a(0,actor="mitu",action="lookAt",target="jilapi"); a(0,actor="karim",action="lookAt",target="jilapi")
# hook 0-3: steaming tower, Puchu fans
a(0.2,actor="puchu",action="pose",control="emotion",value="excited",duration=.3)
a(0,actor="puchu",action="grab",prop="fan",anchor="hand")
a(0.4,actor="puchu",action="play",clip="paw",duration=2.6)
a(0.5,actor="puchu",action="say",text="ঠান্ডা করছি!",duration=1.8)
a(0.5,action="fx",type="caption",style="title",text="গরম জিলাপি!",duration=2.2)
a(2.8,actor="arif",action="pose",control="emotion",value="surprised",duration=.3)
a(3.0,actor="arif",action="say",text="পুচু, আস্তে!",duration=1.6)
# 5-12 over-fanning, fan prop wobbles via impulse-less: use fx dust + paw faster, jilapi tower shake (small impulses countered? use set tracks not available for props -> fx)
a(5,actor="puchu",action="play",clip="paw",duration=4)
a(5.2,actor="puchu",action="say",text="আরো হাওয়া!",duration=1.8)
a(7.5,actor="mitu",action="pose",control="emotion",value="scared",duration=.3)
a(7.8,actor="mitu",action="say",text="উড়ে যাবে!",duration=1.6)
a(9,actor="karim",action="play",clip="point",duration=2)
a(9.2,actor="karim",action="say",text="আমার দোকান!",duration=1.8)
a(11,action="fx",type="dust",actor="puchu",anchor="origin")
# 12-18 launch arc (physics impulse) Mitu ducks (dodge), syrup arc = jilapi itself
a(12,prop="jilapi",action="impulse",vector=[255,-1208])
a(12.1,actor="mitu",action="play",clip="dodge",duration=1.6)
a(12.2,actor="arif",action="pose",control="emotion",value="gape",duration=.3)
a(12.3,actor="puchu",action="pose",control="emotion",value="surprised",duration=.3)
a(12.4,action="camera",x=430,y=700,zoom=1.05,duration=1.2)
a(13.2,action="shake",duration=.4,amount=7)
a(13.3,prop="lid",action="impulse",vector=[-160,-520])
a(13.4,actor="karim",action="pose",control="emotion",value="gape",duration=.3)
a(14,actor="karim",action="say",text="কেটলিতে পড়লো!",duration=2)
a(16,actor="puchu",action="play",clip="sit",duration=3)
a(16.2,actor="puchu",action="say",text="আমি করিনি!",duration=1.8)
a(18,actor="arif",action="play",clip="facepalm",duration=2)
a(18.2,actor="arif",action="say",text="পুচু...!",duration=1.5)
# 20-27 Karim pours syrupy chai, tastes
a(20,actor="karim",action="pose",control="emotion",value="happy",duration=.4)
a(20.5,actor="karim",action="play",clip="drink",duration=2.4)
a(23,actor="karim",action="say",text="বাহ! মিষ্টি চা!",duration=2)
a(25,actor="mitu",action="play",clip="clap",duration=2)
a(25.2,actor="mitu",action="say",text="স্পেশাল চা!",duration=1.8)
# 27-32 payoff
a(27,actor="karim",action="play",clip="present",duration=2.5)
a(27.2,actor="karim",action="say",text="দাম বেশি লাগবে!",duration=2.2)
a(29.5,actor="puchu",action="play",clip="jump",duration=1)
a(29.6,actor="puchu",action="say",text="সোজাসুজি বুঝলে কি আর পুচু হতাম?!",duration=2.3)
a(29.6,action="fx",type="caption",style="title",text="তুমি খেতে চাও?",duration=2.3)
a(30,actor="arif",action="play",clip="laugh",duration=1.8)

# v2 camera cuts CU, hook mid-action, plate unparent drop, syrup pour, fast tag
a(0,action="camera",x=380,y=860,zoom=1.45,duration=0.1)
a(2.6,action="camera",x=360,y=750,zoom=0.94,duration=0.6)
a(7.4,action="camera",x=180,y=820,zoom=1.3,duration=0.5)
a(9.6,action="camera",x=360,y=750,zoom=0.94,duration=0.6)
a(12.05,prop="plate",action="impulse",vector=[-90,-260])
a(12.0,action="camera",x=500,y=720,zoom=1.25,duration=0.8)
a(14.6,action="camera",x=610,y=780,zoom=1.35,duration=0.6)
a(17,action="camera",x=360,y=750,zoom=0.94,duration=0.7)
a(20.2,action="camera",x=590,y=850,zoom=1.4,duration=0.6)
a(24,action="camera",x=360,y=750,zoom=0.94,duration=0.7)
a(29.4,action="camera",x=405,y=850,zoom=1.35,duration=0.4)
for e in S:
    if e.get("action")=="say": e["bubble"]=False
S=[e for e in S if not(e.get("action")=="fx" and e.get("type")=="caption")]
scene={"format":"toon-scene","version":1,"width":720,"height":1280,"fps":24,"duration":32,"background":"#bfe8f7",
"characters":{k:f"{k}.toon.json" for k in ["arif","puchu","mitu","karim"]},
"world":{"gravity":[0,2200],"ground":1072,"walls":True},
"camera":{"x":360,"y":750,"zoom":0.94},
"layers":[{"id":"sky","parallax":0,"z":-100,"art":sky},{"id":"hills","parallax":.3,"z":-80,"art":hills},
{"id":"houses","parallax":.6,"z":-60,"art":houses},{"id":"stall","parallax":.85,"z":-45,"art":stall},
{"id":"ground","z":-40,"art":ground},{"id":"shadow","z":-35,"art":shadow},{"id":"fg","parallax":1.25,"z":40,"art":fg}],
"actors":[
{"id":"mitu","character":"mitu","x":125,"y":1072,"scale":1.25,"z":2},
{"id":"arif","character":"arif","x":250,"y":1072,"scale":1.2,"z":3},
{"id":"puchu","character":"puchu","x":405,"y":1072,"scale":1.15,"flip":True,"z":4},
{"id":"karim","character":"karim","x":655,"y":1072,"scale":1.12,"flip":True,"z":2}],
"props":[
{"id":"plate","x":345,"y":905,"z":5,"art":plate,"body":{"type":"dynamic","shape":{"box":[130,18]},"restitution":.2,"friction":.9,"density":.5}},
{"id":"stool","x":345,"y":985,"z":1,"art":"<g><rect x='-55' y='-70' width='110' height='16' rx='6' fill='#7c4f27'/><rect x='-45' y='-54' width='14' height='120' fill='#6b4226'/><rect x='31' y='-54' width='14' height='120' fill='#6b4226'/></g>","body":{"type":"static","shape":{"box":[120,150]}}},
{"id":"fan","x":430,"y":930,"z":6,"art":fan},
{"id":"jilapi","x":345,"y":868,"z":7,"art":jilapi,"body":{"type":"dynamic","shape":{"circle":30},"restitution":.12,"friction":.8,"density":1}},
{"id":"kettle","x":600,"y":800,"z":6,"art":kettle,"body":{"type":"static","shape":{"box":[95,75]}}},
{"id":"lid","x":600,"y":752,"z":8,"art":lid,"body":{"type":"dynamic","shape":{"circle":24},"restitution":.35,"friction":.5,"density":.6}},
{"id":"cup","x":545,"y":985,"z":6,"art":cup}],
"script":S}
# jilapi must not fall before impulse: dynamic body falls from t0 -> problem. Check body types: maybe static then? impulse on static? Keep dynamic but plate? No colliders for props.
(D/"scene-v2.json").write_text(json.dumps(scene,ensure_ascii=False,indent=1))
print("scene",len(S))
