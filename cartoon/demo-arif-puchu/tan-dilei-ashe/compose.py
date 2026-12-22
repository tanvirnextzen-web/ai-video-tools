#!/usr/bin/env python3
import os
from PIL import Image, ImageDraw, ImageFont
from make_sheets import ROWS, BEATS, OUT, FR

FB="/usr/share/fonts/truetype/noto/NotoSansBengali-Bold.ttf"
FRg="/usr/share/fonts/truetype/noto/NotoSansBengali-Regular.ttf"
def font(p,s): return ImageFont.truetype(p,s,layout_engine=ImageFont.Layout.RAQM)
CREAM=(255,246,227); INK=(42,32,30); BROWN=(124,79,39)

# ---- character + expression sheet ----
W=1400; title_h=110; row_label=54; row_h=520; expr_label=46
props_h=380
H=title_h+len(ROWS)*(row_label+row_h+expr_label)+row_label+props_h+expr_label+30
img=Image.new("RGB",(W,H),CREAM); d=ImageDraw.Draw(img)
d.text((W//2,55),"টান দিলেই আসে! — চরিত্র ও অঙ্গভঙ্গি",font=font(FB,46),fill=INK,anchor="mm")
y=title_h
for name,label,scale,exprs in ROWS:
    d.rectangle([0,y,W,y+row_label],fill=BROWN)
    d.text((30,y+row_label//2),label,font=font(FB,32),fill=(255,255,255),anchor="lm")
    y+=row_label
    row=Image.open(os.path.join(FR,f"row-{name}.png")).resize((1280,row_h))
    img.paste(row,((W-1280)//2,y)); y+=row_h
    for i,(_,_,el) in enumerate(exprs):
        cx=(W-1280)//2+190+i*310
        d.text((cx,y+expr_label//2),el,font=font(FRg,27),fill=INK,anchor="mm")
    y+=expr_label
d.rectangle([0,y,W,y+row_label],fill=BROWN)
d.text((30,y+row_label//2),"প্রপ — চুম্বক (লোহা টানে) | চামচ ১–৫ | বিস্কুটের টিন | শিকল | সুই",font=font(FB,32),fill=(255,255,255),anchor="lm")
y+=row_label
img.paste(Image.open(os.path.join(FR,"row-props.png")).resize((1280,props_h)),((W-1280)//2,y)); y+=props_h
labels=[(140,"চুম্বক / শিকল"),(405,"১"),(510,"২"),(615,"৩"),(720,"৪ / সুই"),(825,"৫"),(1010,"বিস্কুটের টিন")]
for x,el in labels:
    yy=y+ (6 if el in ("শিকল","সুই (বড় করে)") else 6)
    d.text(((W-1280)//2+x,yy+expr_label//2),el,font=font(FRg,27),fill=INK,anchor="mm")
img.save(os.path.join(OUT,"character-expression-sheet.jpg"),quality=90)
print("sheet",img.size)

# ---- storyboard ----
cols,rows=3,4; pw=460; ph=int(pw*1280/720); cap=118; title_h=100
W=cols*pw+40; H=title_h+rows*(ph+cap)+20
img=Image.new("RGB",(W,H),CREAM); d=ImageDraw.Draw(img)
d.text((W//2,50),"টান দিলেই আসে! — স্টোরিবোর্ড (~৭০ সেকেন্ড, 9:16)",font=font(FB,42),fill=INK,anchor="mm")
for i,(t,beat,dialogue) in enumerate(BEATS):
    cx=20+(i%cols)*pw; cy=title_h+(i//cols)*(ph+cap)
    panel=Image.open(os.path.join(FR,f"sb-{i+1:02d}.png")).resize((pw-12,ph))
    img.paste(panel,(cx+6,cy))
    d.rectangle([cx+6,cy,cx+pw-6,cy+ph],outline=BROWN,width=3)
    d.rectangle([cx+6,cy+ph,cx+pw-6,cy+ph+cap],fill=(255,255,255),outline=BROWN,width=2)
    d.text((cx+18,cy+ph+8),f"{i+1}. {beat.replace(chr(115)+chr(32),chr(32))}",font=font(FB,27),fill=BROWN)
    # wrap dialogue by width
    words=dialogue.split(); lines=[]; cur=""
    for w_ in words:
        if d.textlength(cur+" "+w_,font=font(FRg,25))>pw-40 and cur: lines.append(cur); cur=w_
        else: cur=(cur+" "+w_).strip()
    if cur: lines.append(cur)
    for j,ln in enumerate(lines[:3]):
        d.text((cx+18,cy+ph+44+j*32),ln,font=font(FRg,25),fill=INK)
img.save(os.path.join(OUT,"storyboard.jpg"),quality=90)
print("storyboard",img.size)
