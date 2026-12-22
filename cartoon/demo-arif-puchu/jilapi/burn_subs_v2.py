import json,subprocess,pathlib,sys
from PIL import Image,ImageDraw,ImageFont
D=pathlib.Path(__file__).parent
scene=json.loads((D/"scene-v2.json").read_text())
lines=[(e["at"],e["at"]+e.get("duration",1.8),e["text"]) for e in scene["script"] if e.get("action")=="say"]
lines+= [(0.3,2.6,"গরম জিলাপির চুরি!"),(29.6,32,"তুমি খেতে চাও? কমেন্টে বলো!")]
font=ImageFont.truetype("/usr/share/fonts/truetype/noto/NotoSansBengali-Bold.ttf",44)
for i,(a,b,t) in enumerate(lines):
    im=Image.new("RGBA",(720,140),(0,0,0,0)); d=ImageDraw.Draw(im)
    # wrap by width
    words=t.split(); rows=[]; cur=""
    for w in words:
        if d.textlength(cur+" "+w,font=font)>640 and cur: rows.append(cur);cur=w
        else: cur=(cur+" "+w).strip()
    rows.append(cur)
    y=140-18-len(rows)*54
    for r in rows:
        w=d.textlength(r,font=font); x=(720-w)/2
        d.rounded_rectangle([x-16,y-6,x+w+16,y+52],14,fill=(20,16,12,205))
        d.text((x,y),r,font=font,fill="#fff7e0")
        y+=54
    im.save(D/f"sub{i}.png")
src=sys.argv[1]; out=sys.argv[2]
cmd=["ffmpeg","-y","-i",src]
for i in range(len(lines)): cmd+=["-i",str(D/f"sub{i}.png")]
fc=""; cur="0:v"
for i,(a,b,t) in enumerate(lines):
    fc+=f"[{cur}][{i+1}:v]overlay=0:1140:enable='between(t,{a},{b})'[v{i}];"; cur=f"v{i}"
fc=fc.rstrip(";")
cmd+=["-filter_complex",fc,"-map",f"[{cur}]","-map","0:a?","-c:v","libx264","-crf","20","-preset","veryfast","-c:a","aac","-shortest",out]
print(subprocess.run(cmd,capture_output=True,text=True).stderr[-800:])
print("subs",len(lines))
