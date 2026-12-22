#!/usr/bin/env python3
import json, subprocess
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
D=Path(__file__).parent
tl=json.loads((D/"timeline.json").read_text())["lines"]
font=ImageFont.truetype("/usr/share/fonts/truetype/noto/NotoSansBengali-Bold.ttf",40,layout_engine=ImageFont.Layout.RAQM)
for i,l in enumerate(tl):
    im=Image.new("RGBA",(1280,100),(0,0,0,0)); d=ImageDraw.Draw(im)
    w=d.textlength(l["script"],font=font); x=(1280-w)/2
    d.rounded_rectangle([x-16,18,x+w+16,78],14,fill=(20,16,12,205))
    d.text((x,24),l["script"],font=font,fill="#fff7e0"); im.save(D/f"sub-{i}.png")
cmd=["ffmpeg","-y","-hide_banner","-i",str(D/"raw.mp4"),"-i",str(D.parent/"tv-proof-15s/mix.wav")]
for i in range(len(tl)): cmd+=["-i",str(D/f"sub-{i}.png")]
fc="";cur="0:v"
for i,l in enumerate(tl):
    a=l["place"];b=round(a+l["dur"],2)
    fc+=f"[{cur}][{i+2}:v]overlay=0:612:enable='between(t,{a},{b})'[v{i}];";cur=f"v{i}"
cmd+=["-filter_complex",fc.rstrip(";"),"-map",f"[{cur}]","-map","1:a","-c:v","libx264","-crf","20","-preset","veryfast","-pix_fmt","yuv420p","-c:a","aac","-b:a","160k","-t","15",str(D/"proof-15s-new.mp4")]
subprocess.run(cmd,check=True)
# contact 10 frames
times=[0.8,2.5,4.8,6.9,8.4,9.7,10.5,11.5,12.8,14.2]
for i,t in enumerate(times):
    subprocess.run(["ffmpeg","-y","-hide_banner","-loglevel","error","-ss",str(t),"-i",str(D/"proof-15s-new.mp4"),"-frames:v","1",str(D/f"c{i}.png")],check=True)
ims=[Image.open(D/f"c{i}.png").resize((426,240)) for i in range(10)]
sheet=Image.new("RGB",(426*2,240*5),"white")
for i,im in enumerate(ims): sheet.paste(im,((i%2)*426,(i//2)*240))
sheet.save(D/"contact.jpg",quality=85)
print("finished")
