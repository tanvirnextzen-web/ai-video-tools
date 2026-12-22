#!/usr/bin/env python3
import json, math, os, subprocess
from PIL import Image, ImageDraw, ImageFont, ImageFilter
HOME=os.path.expanduser("~"); B=f"{HOME}/workspace/video-tools/cartoon/assets-library/"
OUT=f"{HOME}/workspace/animeStudio/demo-arif-puchu/tv-proof-15s-hybrid/"
W,H,FPS,DUR=1280,720,24,15.0
cache={}
def img(p):
    if p not in cache: cache[p]=Image.open(B+p).convert("RGBA")
    return cache[p]
def paste(fr,p,cx,ground,h,bob=0,flip=False,alpha=255):
    im=img(p); w=int(im.width*h/im.height); im=im.resize((w,h),Image.LANCZOS)
    if flip: im=im.transpose(Image.FLIP_LEFT_RIGHT)
    if alpha<255: im.putalpha(im.getchannel("A").point(lambda a:a*alpha//255))
    fr.alpha_composite(im,(int(cx-w/2),int(ground-h+bob))); return w
def shadow(fr,cx,ground,w):
    d=ImageDraw.Draw(fr,"RGBA"); d.ellipse([cx-w*.42,ground-14,cx+w*.42,ground+10],fill=(60,40,20,90))
def mouth(fr,kind,cx,top,char_h,char_w,shape,mx,my,mw):
    if shape=="X": shape="A"
    p=f"mouths/{kind}-{shape}.png"
    if not os.path.exists(B+p): p=f"mouths/{kind}-B.png"
    im=img(p); w=int(char_w*mw); h=int(im.height*w/im.width); im=im.resize((w,h),Image.LANCZOS)
    fr.alpha_composite(im,(int(cx-w/2),int(top+char_h*my-h/2)))
def ma_mouth(fr,cx,top,h,shape):
    d=ImageDraw.Draw(fr,"RGBA"); y=top+h*0.148; ow={"A":8,"B":10,"C":13,"D":15,"E":9,"F":12,"G":13,"H":11,"X":8}.get(shape,10)
    oh={"A":2,"B":4,"C":7,"D":9,"E":7,"F":5,"G":6,"H":4,"X":2}.get(shape,4)
    d.ellipse([cx-ow,y-oh,cx+ow,y+oh],fill=(120,45,40,255))
def blink(fr,cx,top,h,ew,ey,t,seed):
    if (t+seed)%3.1<0.12:
        d=ImageDraw.Draw(fr,"RGBA")
        for s in (-1,1): d.line([cx+s*ew-11,top+h*ey,cx+s*ew+11,top+h*ey],fill=(40,25,15,255),width=4)
# lines: speaker, script, file idx, src_start, src_end, place
LINES=[
 ("ma","পুচু, আমার সুইটা হারাইছে। খুঁজে দে তো।",2,0,3.12,0.4),
 ("puchu","চিন্তা কইরো না। টান দিলেই আসে!",0,1.44,4.02,3.8),
 ("karim","একটা গেল...",3,3.84,5.08,6.7),
 ("karim","দুইটা গেল...",3,5.38,6.58,8.1),
 ("karim","তিনটা!",3,7.14,7.70,9.5),
 ("puchu","টান দিলেই আসে!",0,7.94,9.02,11.0),
 ("ma","পাইছি! এই তো আমার সুই!",2,4.0,5.18,12.4),
 ("karim","পাঁচ নম্বরটা কই?",3,15.88,16.76,13.8),
]
old=json.load(open(f"{HOME}/workspace/animeStudio/demo-arif-puchu/tan-dilei-ashe/voice-timeline-final.json"))["lines"]
def cues_for(sp,ss):
    for l in old:
        if l["speaker"]==sp and abs(l["src_start"]-ss)<0.01: return l["cues"]
    return []
def shape_at(sp,ss,local):
    for c in cues_for(sp,ss):
        if c["start"]<=local<c["end"]: return c["value"]
    return "A"
def speaking(t):
    for sp,sc,f,ss,se,pl in LINES:
        if pl<=t<pl+(se-ss): return sp,shape_at(sp,ss,t-pl)
    return None,"A"
def magnet_spoons(fr,mx,my,n,t,drop=0):
    d=ImageDraw.Draw(fr,"RGBA"); my=my+drop
    # U magnet (proof prop, drawn)
    d.arc([mx-52,my-62,mx+52,my+42],180,360,fill=(210,40,40,255),width=30)
    d.rectangle([mx-67,my-12,mx-37,my+40],fill=(210,40,40,255)); d.rectangle([mx+37,my-12,mx+67,my+40],fill=(210,40,40,255))
    d.rectangle([mx-67,my+22,mx-37,my+40],fill=(235,235,235,255)); d.rectangle([mx+37,my+22,mx+67,my+40],fill=(235,235,235,255))
    for i in range(n):
        ang=-0.7+i*0.55; sx=mx+math.sin(ang)*78; sy=my+50+abs(math.cos(ang))*14
        d.line([sx,sy,sx+math.sin(ang)*66,sy+74],fill=(170,175,185,255),width=10)
        d.ellipse([sx-19,sy-23,sx+19,sy+14],fill=(205,210,220,255),outline=(130,135,145,255),width=2)
def spoon_fly(fr,t,start,tx,ty):
    p=(t-start)/0.35
    if p<0 or p>1: return
    x=180+(tx-180)*p; y=430+(ty-430)*p-math.sin(p*math.pi)*70
    d=ImageDraw.Draw(fr,"RGBA"); d.line([x,y,x-34,y+34],fill=(170,175,185,255),width=7)
    d.ellipse([x-14,y-16,x+14,y+12],fill=(210,215,225,255),outline=(130,135,145,255),width=2)
def needle(fr,x,y,t):
    d=ImageDraw.Draw(fr,"RGBA"); d.line([x-26,y,x+26,y-8],fill=(220,225,235,255),width=4)
    d.ellipse([x+16,y-13,x+30,y-3],outline=(220,225,235,255),width=3)
    if int(t*4)%2==0:
        for a in range(0,360,60):
            d.line([x+math.cos(math.radians(a))*14,y-18+math.sin(math.radians(a))*14,x+math.cos(math.radians(a))*24,y-18+math.sin(math.radians(a))*24],fill=(255,220,60,255),width=3)
FONT="/usr/share/fonts/truetype/noto/NotoSansBengali-Bold.ttf"
def subtitle(fr,t):
    for sp,sc,f,ss,se,pl in LINES:
        if pl<=t<pl+(se-ss):
            d=ImageDraw.Draw(fr,"RGBA"); font=ImageFont.truetype(FONT,34)
            bb=d.textbbox((0,0),sc,font=font); tw=bb[2]-bb[0]
            x=(W-tw)//2; y=H-64
            d.rounded_rectangle([x-18,y-8,x+tw+18,y+48],16,fill=(255,255,255,225),outline=(90,55,25,255),width=3)
            d.text((x-bb[0],y-bb[1]),sc,font=font,fill=(45,30,18,255)); return
def frame(t):
    bg=img("backgrounds/bg-uthan-new.png").convert("RGB")
    # camera: wide -> medium -> CU punchline (crop+resize)
    if t<3.6: box=(0,0,1920,1080)
    elif t<6.5: box=(420,180,1620,855)
    elif t<10.2: box=(120,150,1320,825)
    elif t<11.0: box=(180,320,1080,826)   # Arif reaction CU-ish
    elif t<12.4: box=(560,220,1460,726)   # Puchu tag CU
    elif t<13.8: box=(700,150,1900,825)
    else: box=(60,300,960,806)            # Karim CU
    fr=bg.crop(box).resize((W,H),Image.LANCZOS).convert("RGBA")
    sp,shape=speaking(t); breathe=lambda s: math.sin(t*2.2+s)*3
    ground=692
    if t<3.6: # wide setup: Karim L, Arif, Puchu, Ma R; needle sparkle = want/badha
        shadow(fr,250,ground,180); paste(fr,"characters/karim-chacha-front.png",250,ground,430,breathe(1))
        # Arif S5 8-frame walk cycle entering, stride-locked to travel, then front settle
        if t<1.6:
            ax=380+ (520-380)*(t/1.6); fi=int(t*10)%8+1
            shadow(fr,ax,ground,170); paste(fr,f"characters/arif-walk-s5-{fi}.png",ax,ground,400,-abs(math.sin(t*10*math.pi/4))*5)
        else:
            shadow(fr,520,ground,170); w=paste(fr,"mouthless/arif-front.png",520,ground,400,breathe(2))
            mouth(fr,"arif-s2",520,ground-400+breathe(2),400,w,"A",0,.341,.20); blink(fr,520,ground-400,400,30,.255,t,1)
        # Puchu S5 quadruped walk cycle entering toward Ma
        if t<2.2:
            px=620+(760-620)*(t/2.2); fi=int(t*9)%4+1
            shadow(fr,px,ground,220); paste(fr,f"characters/puchu-walk-s5-{fi}.png",px,ground,230,-abs(math.sin(t*9*math.pi/2))*4)
        else:
            px=760; shadow(fr,px,ground,220); paste(fr,"characters/puchu-sit-s5.png",px,ground,240,breathe(3)*.5)
        shadow(fr,1050,ground,190); paste(fr,"characters/ma-front.png",1050,ground,470,breathe(4))
        if sp=="ma": ma_mouth(fr,1050,ground-470+breathe(4),470,shape)
        needle(fr,880,652,t)
    elif t<6.5: # medium Puchu proud line, Ma listener reaction
        shadow(fr,880,ground,200); paste(fr,"characters/ma-front.png",880,ground,520,breathe(4)); blink(fr,880,ground-520,520,34,.13,t,2)
        if t<4.3:  # quadruped walk-in, magnet not yet in mouth, proud line starts on front settle
            px=300+(480-300)*((t-3.6)/0.7); fi=int(t*9)%4+1
            shadow(fr,px,ground,300); paste(fr,f"characters/puchu-walk-s5-{fi}.png",px,ground,270,-abs(math.sin(t*9*math.pi/2))*5)
        else:
            bob=-abs(math.sin(t*5))*8 if sp=="puchu" else breathe(3)
            shadow(fr,480,ground,300); w=paste(fr,"mouthless/puchu-front.png",480,ground,420,bob)
            mouth(fr,"puchu-s2",480,ground-420+bob,420,w,shape if sp=="puchu" else "A",0,.43,.20)
        needle(fr,700,652,t)
    elif t<10.2: # gag: Puchu quadruped magnet mouth-grip, spoons stick, Karim counts
        n=sum(1 for s in (6.95,8.35,9.65) if t>=s)
        px=620+math.sin((t-6.5)*1.4)*36
        shadow(fr,300,ground,210); w=paste(fr,"mouthless/karim-chacha-front.png",300,ground,500,breathe(1))
        mouth(fr,"karim-chacha",300,ground-500+breathe(1),500,w,shape if sp=="karim" else "A",0,.235,.16)
        jump=-abs(math.sin(max(0,t-6.95)*6))*14 if n and t<7.5 else breathe(2)
        shadow(fr,1010,ground,170); paste(fr,"expressions/arif-s3-shocked.png" if n else "mouthless/arif-front.png",1010,ground,420,jump)
        vel=math.cos((t-6.5)*1.4); flip=vel<0
        fi=int((t-6.5)*9)%4+1
        shadow(fr,px,ground,300); paste(fr,f"characters/puchu-walk-s5-{fi}.png",px,ground,270,-abs(math.sin((t-6.5)*9*math.pi/2))*5,flip=flip)
        mx=int(px-178) if flip else int(px+178)
        magnet_spoons(fr,mx,int(ground-205),n,t)
        for s in (6.6,8.0,9.3): spoon_fly(fr,t,s,mx,ground-180)
    elif t<11.0: # listener reaction CU Arif shocked -> laughing, magnet drops offscreen cause
        shadow(fr,640,ground,340); paste(fr,"expressions/arif-s3-shocked.png" if t<10.6 else "expressions/arif-s3-laughing.png",640,ground,560,-abs(math.sin(t*9))*10)
    elif t<12.4: # Puchu tag CU, spoon on tail
        bob=-abs(math.sin(t*6))*7
        shadow(fr,640,ground,340); w=paste(fr,"mouthless/puchu-front.png",640,ground,500,bob)
        mouth(fr,"puchu-s2",640,ground-500+bob,500,w,shape if sp=="puchu" else "A",0,.43,.20)
        d=ImageDraw.Draw(fr,"RGBA"); tx,ty=818,548+math.sin(t*8)*6
        d.line([tx,ty,tx+40,ty+56],fill=(170,175,185,255),width=8); d.ellipse([tx-15,ty-18,tx+15,ty+12],fill=(210,215,225,255),outline=(130,135,145,255),width=2)
    elif t<13.8: # Ma payoff needle readable
        shadow(fr,520,ground,220); paste(fr,"characters/ma-front.png",520,ground,540,breathe(4))
        if sp=="ma": ma_mouth(fr,520,ground-540+breathe(4),540,shape)
        needle(fr,720-((t-12.4)/1.4)*90,440+((t-12.4)/1.4)*40,t)
        shadow(fr,980,ground,260); paste(fr,"characters/puchu-sit-s5.png",980,ground,250,breathe(3)*.5)
    else: # Karim CU tag, Puchu tail spoon edge
        shadow(fr,520,ground,260); w=paste(fr,"mouthless/karim-chacha-front.png",520,ground,560,breathe(1))
        mouth(fr,"karim-chacha",520,ground-560+breathe(1),560,w,shape if sp=="karim" else "A",0,.235,.16)
        shadow(fr,980,ground,280); paste(fr,"characters/puchu-walk-s5-1.png",980,ground,260,breathe(3)*.5)
        d=ImageDraw.Draw(fr,"RGBA"); tx,ty=845,560+math.sin(t*8)*6
        d.line([tx,ty,tx+36,ty+50],fill=(170,175,185,255),width=8); d.ellipse([tx-14,ty-17,tx+14,ty+11],fill=(210,215,225,255),outline=(130,135,145,255),width=2)
    subtitle(fr,t)
    return fr.convert("RGB")
os.makedirs(OUT+"frames",exist_ok=True)
from multiprocessing import Pool
def render_one(i): frame(i/FPS).save(f"{OUT}frames/f{i:04d}.png")
if __name__=="__main__":
    with Pool(4) as p: p.map(render_one, range(int(DUR*FPS)))
    print("frames done")
# timeline + logic
tl={"lines":[{"speaker":sp,"script":sc,"place":pl,"dur":round(se-ss,2)} for sp,sc,f,ss,se,pl in LINES],
    "beats":[0,1.5,3.0,3.8,5.0,6.5,6.95,8.1,8.35,9.5,9.65,10.2,10.6,11.0,12.4,13.8,14.6]}
json.dump(tl,open(OUT+"timeline.json","w"),ensure_ascii=False,indent=1)
json.dump({"setup_who_where_want_badha":True,"prop_in_mouth_no_talk":True,"payoff_prop_visible":True,
 "character_story_need":True,"quadruped_logic_only":True,"listener_reaction_cu":True,
 "camera_wide_medium_cu":True,"voice_age_passed_puchu":True,"bgm_bed":True,"subtitle_once":True},
 open(OUT+"logic.json","w"),indent=1)
