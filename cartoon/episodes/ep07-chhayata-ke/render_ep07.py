#!/usr/bin/env python3
"""Ep07 chhayata-ke, v6 system: mouthless bases, closures, acting, prop table.
Voice PLACEHOLDER: synthetic viseme timeline from script; real Zephyr/Puck
voice to be generated in AI Studio by parent, then re-mux."""
import json, math, subprocess, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent / "ep05-gaye-phu"))
from PIL import Image, ImageDraw
import render_ep05_v4 as v4
import render_ep05_v2 as v2
from render_ep05_v2 import *

OUT = Path(__file__).parent
DUR = 52.0
LINES6 = [
 (0.4,2.0,"পুচু","কে আমার পেছনে?"),(3.2,4.8,"আরিফ","ওটা তোর ছায়া!"),
 (5.0,6.6,"পুচু","ছায়া ধরবো!"),(6.8,8.4,"আরিফ","ধরতে পারবি?"),
 (11.0,12.6,"পুচু","দৌড় দিলাম!"),(14.0,15.6,"আরিফ","এখনো পেছনে!"),
 (19.0,20.8,"পুচু","লুকিয়ে গেলাম!"),(22.4,24.0,"আরিফ","ছায়া দেখা যায়!"),
 (27.0,28.6,"পুচু","লাফ দিলাম!"),(33.0,34.8,"আরিফ","সূর্য দেখ তো!"),
 (44.0,47.2,"পুচু","সোজাসুজি বুঝলে কি আর পুচু হতাম?!"),
]
v2.LINES = LINES6
# synthetic viseme timeline (placeholder until real voice)
VMAP = {"প":"A","ব":"A","ম":"A","ফ":"F","উ":"F","ও":"E","আ":"D","অ":"D","এ":"C","ই":"G","স":"G","ল":"H","ত":"H","দ":"H","ন":"H","র":"H","ক":"B","গ":"B","চ":"B","ছ":"B","জ":"B","ঝ":"B","ট":"H","ড":"H","হ":"C","শ":"G","খ":"B","ঘ":"B","ভ":"A","থ":"H","ধ":"H"}
TL=[]
for a,b,who,text in LINES6:
    chars=[c for c in text if c not in " ?!।"]
    vs=[]; step=(b-a)/max(1,len(chars))
    for i,c in enumerate(chars):
        v=VMAP.get(c,"B")
        vs.append([a+i*step, a+(i+1)*step, v])
    amp=[0.55+0.35*abs(math.sin(i*1.7)) for i in range(int((b-a)/0.05)+1)]
    words=text.split(); wst=(b-a)/len(words)
    TL.append({"speaker":"puchu" if who=="পুচু" else "arif","start":a,"end":b,
               "speech_start":a,"speech_end":b,"script":text,
               "words":[{"a":a+i*wst,"b":a+(i+1)*wst,"w":w} for i,w in enumerate(words)],
               "visemes":vs,"amp":amp,"amp_hop":0.05})
v4.TL = TL

PROP_TABLE=[
 ("hook",0,5,"shadow behind Puchu","ground","plant","sun"),
 ("want",5,9,"Puchu wants catch shadow","ground","plant","sun"),
 ("try1-run",9,17,"shadow follows run","ground","plant","sun"),
 ("try2-hide",17,25,"shadow visible beside basket","hide prop","plant","sun"),
 ("try3-jump",25,32,"shadow shrinks under jump","ground","plant","sun"),
 ("reveal",32,42,"Arif points sun, Puchu sits shadow sits","ground","plant","sun"),
 ("tag",42,49,"catchphrase, wave shadow waves","ground","plant","sun"),
 ("outro",49,52,"end card","-","-","-"),
]
FRAME_PROPS=[]
def rec(t,name,state,x,y):
    FRAME_PROPS.append({"t":round(t,3),"prop":name,"state":state,"x":round(x,1),"y":round(y,1)})

def track(t,keys):
    if t<=keys[0][0]: return keys[0][1]
    for (t0,v0),(t1,v1) in zip(keys,keys[1:]):
        if t0<=t<t1: return lerp(v0,v1,ease_inout(seg(t,t0,t1)))
    return keys[-1][1]

def draw_shadow(fr,t,px,jump=0):
    state="jumping" if jump>20 else ("hiding" if 19<t<25 else ("running" if 9<t<17 else "following"))
    x=px+105; rec(t,"shadow",state,x,GROUND)
    d=ImageDraw.Draw(fr,"RGBA"); k=max(.45,1-jump/260)
    d.ellipse([x-95*k,GROUND-16,x+95*k,GROUND+20],fill=(40,35,60,int(120*k)))
    d.ellipse([x+55*k,GROUND-34,x+105*k,GROUND-4],fill=(40,35,60,int(110*k)))  # head blob
    # sun
    sx,sy=610,150; d.ellipse([sx-52,sy-52,sx+52,sy+52],fill=(255,205,60,255),outline=(230,150,30,255),width=6)
    for a in range(8):
        ang=a*math.pi/4+t*.15
        d.line([sx+math.cos(ang)*62,sy+math.sin(ang)*62,sx+math.cos(ang)*84,sy+math.sin(ang)*84],fill=(255,180,40,255),width=7)
    rec(t,"sun","shining",sx,sy)

def basket_rot(t):
    if 34.5<t<36: return -38*ease_inout(seg(t,34.5,36))
    if 36<=t<38: return -38+38*ease_inout(seg(t,36,38))
    return math.sin(t*20)*2*pulse(t,2.6,3.2)

def scene(t):
    cam=track(t,[(0,900),(9,980),(25,1050),(42,980),(52,980)])
    fr=bg_frame(cam+math.sin(t*.5)*6); d=ImageDraw.Draw(fr,"RGBA")
    birds(d,t); falling_leaves_ambient(d,t,n=9)
    # locked set behind actors
    leaf_lift=pulse(t,11,15)
    banana_leaf(fr,640,700-leaf_lift*90,-38-leaf_lift*30+math.sin(t*1.8)*3,0.72,flap=math.sin(t*2.2)*.3)
    rec(t,"leaf","lifted" if leaf_lift>.5 else "plant",640,700)
    bk=scaled(BASKET,300); rot=basket_rot(t)
    if abs(rot)>.05: bk=bk.rotate(rot,resample=Image.BICUBIC,expand=True)
    shadow(d,500,GROUND+8,200,95)
    fr.alpha_composite(bk,(int(500-bk.width/2),int(GROUND-bk.height+8)))
    rec(t,"basket","tipped" if abs(rot)>10 else "ground",500,GROUND)
    table_fan(fr,d,140,800,t,on=False); rec(t,"fan","off",140,800)
    # actors
    px=track(t,[(0,280),(9,280),(13,560),(15,300),(17,300),(19,500),(25,500),(27,380),(36,300),(52,300)])
    ax=track(t,[(0,610),(17,610),(25,360),(32,610),(42,570),(52,570)])
    p_moving = (9<t<17) or (17<t<19) or (25<t<27)
    a_moving = (23<t<25) or (30<t<32)
    shadow(d,px,GROUND+8,190,105); shadow(d,ax,GROUND+8,220,105)
    # Arif
    a_img=cycle(ARIF_WALK,t,7) if a_moving else (EXPR["arif-laughing"] if t>42 else EXPR["arif-idle"])
    paste_char(fr,a_img,ax,GROUND,470,t=t,phase=1.3)
    # Puchu
    if t<3 or 9<t<17: p_img=cycle(PUCHU_RUN,t,9)
    elif p_moving: p_img=cycle(PUCHU_WALK,t,8)
    elif 27<t<32: p_img=EXPR["puchu-confused"]
    elif t>42: p_img=EXPR["puchu-wave"]
    elif 5<t<9: p_img=EXPR["puchu-angry"]
    else: p_img=EXPR["puchu-idle"]
    jump = abs(math.sin(seg(t,27,32)*math.pi*3))*110 if 27<t<32 else (abs(math.sin(seg(t,39,41)*math.pi))*70 if 39<t<41 else 0)
    paste_char(fr,p_img,px,GROUND-jump,330,t=t,phase=0.2)
    draw_shadow(fr,t,px,jump)
    if 19<t<25: fr.alpha_composite(bk,(int(500-bk.width/2),int(GROUND-bk.height+8)))  # hide behind basket, shadow still visible
    # search markers: question stars at each search
    for t0,cx in [(12.8,640),(21,140),(29,560)]:
        if t0<t<t0+1.2: stars(d,cx,620,60,t,n=5)
    if 36<t<36.5: stars(d,500,820,70,t,n=6)
    foreground_grass(d,t)
    # smooth camera push
    zoom=track(t,[(0,1.03),(9,1.08),(25,1.06),(42,1.10),(49,1.08),(52,1.03)])
    cw,ch=W/zoom,H/zoom
    box=(int(W/2-cw/2),int(H*.52-ch/2),int(W/2+cw/2),int(H*.52+ch/2))
    fr=fr.crop(box).resize((W,H),Image.BILINEAR); d=ImageDraw.Draw(fr,"RGBA")
    if t<3:
        f=font(58); txt="ছায়াটা কে?!"
        tw=d.textlength(txt,font=f); y=56+math.sin(t*3.2)*3
        d.rounded_rectangle([(W-tw)/2-30,y-14,(W+tw)/2+30,y+84],30,fill=(255,214,64,245),outline=(110,66,28,255),width=5)
        d.text(((W-tw)/2,y),txt,font=f,fill=(84,40,8,255))
    subtitle(d,t)
    return fr

def outro(t):
    fr=Image.new("RGBA",(W,H),(250,243,226,255)); d=ImageDraw.Draw(fr,"RGBA")
    falling_leaves_ambient(d,t,n=10); birds(d,t+6)
    s=back_out(seg(t,49.3,50.0)); lh=int(610*max(.05,s)); lg=scaled(LOGO,lh)
    fr.alpha_composite(lg,(int(W/2-lg.width/2),300))
    f=font(54); txt="আবার দেখা হবে!"
    d.text(((W-d.textlength(txt,font=f))/2,980),txt,font=f,fill=(84,40,8,255))
    paw_print(d,620,180,0.8)
    return fr

def frame_at(t):
    if t>=49:
        fr=scene(48.9)
        if t<49.45:
            ov=outro(t); ov.putalpha(ov.getchannel("A").point(lambda v:int(v*seg(t,49,49.45))))
            fr.alpha_composite(ov); return fr
        return outro(t)
    return scene(t)

def main():
    n=int(DUR*FPS)
    cmd=["ffmpeg","-y","-v","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}",
         "-r",str(FPS),"-i","-","-c:v","libx264","-pix_fmt","yuv420p","-crf","19",
         str(OUT/"video-only.mp4")]
    p=subprocess.Popen(cmd,stdin=subprocess.PIPE)
    for i in range(n):
        p.stdin.write(frame_at(i/FPS).convert("RGB").tobytes())
    p.stdin.close(); p.wait()
    # contact + thumbnail
    times=[1,4,7,13,16,21,24,29,35,38,45,50.5]
    sheet=Image.new("RGB",(720,1704),(20,20,20))
    for i,tt in enumerate(times):
        im=frame_at(tt).convert("RGB").resize((240,426))
        sheet.paste(im,((i%3)*240,(i//3)*426))
    sheet.save(OUT/"contact.jpg",quality=85)
    th=frame_at(45).convert("RGB"); d=ImageDraw.Draw(th)
    f=font(64); txt="ছায়াটা কে?!"
    tw=d.textlength(txt,font=f)
    d.rounded_rectangle([(W-tw)/2-28,60,(W+tw)/2+28,160],30,fill=(255,214,64),outline=(110,66,28),width=5)
    d.text(((W-tw)/2,78),txt,font=f,fill=(84,40,8))
    th.save(OUT/"thumbnail.png")
    (OUT/"prop-state.json").write_text(json.dumps(
        {"table":PROP_TABLE,"frames":FRAME_PROPS},ensure_ascii=False,indent=1))
    print("done",n)

if __name__=="__main__": main()
