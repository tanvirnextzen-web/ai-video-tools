#!/usr/bin/env python3
"""Ep08 amta-kar: interactive audience-question hook + v2 fixes.

Interactive: 0-3s mango falls between Arif/Puchu, both reach, freeze,
big "আমটা কার?!" + "তুমি বলো!" ; Puchu asks audience directly;
end card question "তুমি হলে কাকে দিতে? কমেন্টে বলো!".
V2 fixes: syllable visemes (not codepoint), soft contact shadow
shrink/fade on jump, settle squash at pose swaps, listener reaction.
Locked sprites, mouthless base + S2 kit (via render_ep07). Voice
placeholder: SFX/BGM bed from ep06, lines in SCRIPT.md."""
import json, math, re, subprocess, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent / "ep07-chhayata-ke"))
import render_ep07 as e7
from render_ep07 import *
from PIL import Image, ImageDraw, ImageFilter

OUT = Path(__file__).parent
DUR = 52.0
v2, v4 = e7.v2, e7.v4

LINES = [
 (0.4,2.0,"পুচু","আমটা আমার!"),(2.2,3.8,"আরিফ","না, আমার আম!"),
 (4.2,6.4,"পুচু","তুমি বলো, কে পাবে?"),
 (8.0,9.6,"আরিফ","দৌড়ে ধরবো!"),(13.0,15.0,"পুচু","ধরলাম... গেল কই?"),
 (18.0,19.8,"আরিফ","ঝুড়িতে পড়লো!"),(24.0,25.6,"পুচু","লাফ দিলাম!"),
 (29.0,30.6,"আরিফ","মাথায় আম!"),(35.0,36.8,"পুচু","ভাগ করে খাই?"),
 (38.0,39.8,"আরিফ","অর্ধেক তোমার!"),
 (44.0,47.2,"পুচু","সোজাসুজি বুঝলে কি আর পুচু হতাম?!"),
]
# syllable visemes: cluster = consonant(s)+vowel sign; vowel drives shape
VOWEL = {"া":"D","ি":"G","ী":"G","ু":"F","ূ":"F","ে":"C","ৈ":"C","ো":"E","ৌ":"E","ৃ":"H"}
CONS = {"প":"A","ব":"A","ম":"A","ভ":"A","ফ":"F","ও":"E","উ":"F","আ":"D","অ":"D","এ":"C","ই":"G"}
def syllable_visemes(a,b,text):
    clusters = re.findall(r"[^\s?!।,.…]+?(?:[া-ৌৃ]|(?=[ক-হড়ঢ়য়])|$)", text.replace("্",""))
    clusters = [c for c in clusters if c.strip(" ?!।,.…")]
    if not clusters: clusters=[text]
    vs=[]; step=(b-a)/len(clusters)
    for i,c in enumerate(clusters):
        t0=a+i*step
        first=CONS.get(c[0],"B")
        vow=next((VOWEL[ch] for ch in c if ch in VOWEL), "C" if c[0] not in CONS else "D")
        vs.append([t0,t0+step*0.35,first]); vs.append([t0+step*0.35,t0+step,vow])
    return vs
TL=[]
for a,b,who,text in LINES:
    words=text.split(); wst=(b-a)/len(words)
    TL.append({"speaker":"puchu" if who=="পুচু" else "arif","start":a,"end":b,
      "speech_start":a,"speech_end":b,"script":text,
      "words":[{"a":a+i*wst,"b":a+(i+1)*wst,"w":w} for i,w in enumerate(words)],
      "visemes":syllable_visemes(a,b,text),
      "amp":[0.65]*(int((b-a)/0.05)+1),"amp_hop":0.05})
v2.LINES=LINES; v4.TL=TL

def line_at(t):
    return next((l for l in TL if l["start"]-.15<=t<=l["end"]+.15),None)
def viseme_at(ln,t):
    return next((v for a,b,v in ln["visemes"] if a<=t<b),"X")
def track(t,keys):
    if t<=keys[0][0]: return keys[0][1]
    for (t0,v0),(t1,v1) in zip(keys,keys[1:]):
        if t0<=t<t1: return lerp(v0,v1,ease_inout(seg(t,t0,t1)))
    return keys[-1][1]
def gauss(t,c,w): return math.exp(-(((t-c)/w)**2))

_shadow={}
def contact_shadow(fr,cx,w,lift=0.0):
    k=min(max(lift,0),150)/150; we=w*(1-.38*k); ae=130*(1-.55*k)
    key=(round(we/6),round(ae/6)); spr=_shadow.get(key)
    if spr is None:
        Wd,Hd,pad=int(we)+44,int(we*.20)+40,22
        spr=Image.new("RGBA",(Wd,Hd),(0,0,0,0)); d=ImageDraw.Draw(spr)
        d.ellipse([pad,pad,Wd-pad,Hd-pad],fill=(78,50,26,int(ae*.55)))
        cw=we*.58
        d.ellipse([Wd/2-cw/2,Hd/2-(Hd-2*pad)*.34,Wd/2+cw/2,Hd/2+(Hd-2*pad)*.34],fill=(70,44,22,int(ae*.72)))
        spr=spr.filter(ImageFilter.GaussianBlur(9)); _shadow[key]=spr
    fr.alpha_composite(spr,(int(cx-spr.width/2),int(GROUND+7-spr.height/2)))

MOUTH_W={"A":.40,"B":.43,"C":.48,"D":.49,"E":.38,"F":.34,"G":.49,"H":.47,"X":.34}
def paste2(fr,img,name,cx,bottom,h,t,rot=0.,sx=1.,sy=1.,phase=0.):
    br=math.sin(t*2.4+phase); sy*=1+.02*br; sx*=1-.012*br
    cx+=math.sin(t*1.6+phase)*4.5; rot+=math.sin(t*1.6+phase-.8)*1.3
    im=v2.scaled(img,h*sy,img.width*(h/img.height)*sx).copy()
    if name in e7.FIXED_ANCHORS:
        char,mx,my,_mw,_b,face,_mh=e7.FIXED_ANCHORS[name]
        ln=line_at(t); speaking=ln and ln["speaker"]==char and ln["start"]-.04<=t<ln["end"]+.04
        vis=viseme_at(ln,t) if speaking else "X"
        frac=(MOUTH_W[vis] if speaking else MOUTH_W["X"])*(.92 if char=="puchu" else 1)
        if speaking: frac*=.82+.18*min(seg(t,ln["start"],ln["start"]+.12),1-seg(t,ln["end"]-.02,ln["end"]+.10))
        spr=v4.MOUTHS[char][vis]; mwid=max(8,int(frac*face*im.width))
        mhei=max(4,int(mwid*spr.height/spr.width)); cap=int(.17*im.height)
        if mhei>cap: mwid=int(mwid*cap/mhei); mhei=cap
        ms=spr.resize((mwid,mhei),Image.LANCZOS)
        ms.putalpha(ms.getchannel("A").filter(ImageFilter.GaussianBlur(.8)))
        cy=my*im.height+(mhei*.14 if vis in "CDEFGH" else 0)
        im.alpha_composite(ms,(int(mx*im.width-mwid/2),int(cy-mhei/2)))
    if abs(rot)>.05: im=im.rotate(rot,resample=Image.BICUBIC,expand=True)
    fr.alpha_composite(im,(int(cx-im.width/2),int(bottom+abs(rot)*.5-im.height)))

PROP_TABLE=[("hook",0,8,"mango falls between, audience question"),("try1",8,17,"race, mango rolls away"),
 ("try2",17,23,"mango in basket, bounces out"),("try3",23,33,"jump, mango on Arif head"),
 ("share",33,42,"split half half"),("tag",42,49,"catchphrase + comment question"),("outro",49,52,"end card")]
FRAME_PROPS=[]
def mango_pos(t):
    # (x,y,state)
    if t<1.2: return 360,lerp(300,GROUND-40,ease_in(seg(t,0,1.2))),"falling"
    if t<10: return 360,GROUND-40,"between"
    if t<14: return lerp(360,620,ease_out(seg(t,10,14))),GROUND-40-abs(math.sin(seg(t,10,14)*math.pi*3))*70,"rolling"
    if t<18: return lerp(620,500,ease_inout(seg(t,14,18))),GROUND-40,"rolling"
    if t<20: return 500,lerp(GROUND-40,GROUND-190,math.sin(seg(t,18,20)*math.pi)),"basket"
    if t<26: return lerp(500,380,ease_inout(seg(t,20,26))),GROUND-40-abs(math.sin(seg(t,20,26)*math.pi*2))*60,"rolling"
    if t<30: return 380,lerp(GROUND-40,560,math.sin(seg(t,26,30)*math.pi*.5)),"air"
    if t<34: return 560,560,"head"
    if t<49: return 360,GROUND-40,"shared"
    return 360,GROUND-40,"shared"

def scene(t):
    fr=bg_frame(980+math.sin(t*.5)*6); d=ImageDraw.Draw(fr,"RGBA")
    birds(d,t); falling_leaves_ambient(d,t,n=9)
    banana_leaf(fr,640,700+math.sin(t*1.8)*3,-38,0.72,flap=math.sin(t*2.2)*.3)
    bk=scaled(BASKET,300); contact_shadow(fr,500,200)
    fr.alpha_composite(bk,(int(500-bk.width/2),int(GROUND-bk.height+8)))
    table_fan(fr,d,140,800,t,on=False)
    px=track(t,[(0,230),(8,230),(12,520),(16,280),(23,280),(26,380),(34,280),(52,280)])
    ax=track(t,[(0,560),(8,560),(12,300),(16,560),(30,560),(34,500),(52,500)])
    p_move=(8<t<16) or (23<t<26); a_move=(8<t<16)
    jump=abs(math.sin(seg(t,24,29)*math.pi*2))*120 if 24<t<29 else 0
    # settle squash at pose swaps
    psy=1-.08*gauss(t,8,.08)-.08*gauss(t,16,.08)+.04*gauss(t,8.2,.07)
    asy=1-.08*gauss(t,8,.08)-.08*gauss(t,16,.08)+.04*gauss(t,16.2,.07)
    contact_shadow(fr,ax,205); contact_shadow(fr,px,190,lift=jump)
    a_img=cycle(ARIF_WALK,t,8) if a_move else (EXPR["arif-laughing"] if t>38 else EXPR["arif-idle"])
    a_name="arif-walk" if a_move else ("arif-laughing" if t>38 else "arif-idle")
    # listener reaction tilt
    ln=line_at(t); a_rot=-4 if ln and ln["speaker"]=="puchu" else 0
    p_rot=4 if ln and ln["speaker"]=="arif" else 0
    paste2(fr,a_img,a_name,ax,GROUND,470,t,rot=a_rot,sy=asy,phase=1.3)
    if p_move: p_img,p_name=cycle(PUCHU_RUN,t,9),"puchu-run"
    elif 4<t<8 or t>42: p_img,p_name=EXPR["puchu-wave"],"puchu-wave"
    elif t<4: p_img,p_name=EXPR["puchu-angry"],"puchu-angry"
    elif 29<t<34: p_img,p_name=EXPR["puchu-confused"],"puchu-confused"
    else: p_img,p_name=EXPR["puchu-idle"],"puchu-idle"
    paste2(fr,p_img,p_name,px,GROUND-jump,330,t,rot=p_rot,sy=psy,phase=.2)
    mx,my,mstate=mango_pos(t)
    if t>=34:  # two halves
        mango(fr,mx-55,my,38,rot=-18); mango(fr,mx+55,my,38,rot=18)
    else:
        mango(fr,mx,my,42,rot=(t*90)%40-20)
    FRAME_PROPS.append({"t":round(t,3),"prop":"mango","state":mstate,"x":round(mx,1),"y":round(my,1)})
    if t<1.4: stars(d,360,GROUND-60,70,t,n=6)
    foreground_grass(d,t)
    zoom=track(t,[(0,1.08),(8,1.10),(16,1.05),(34,1.08),(49,1.06),(52,1.03)])
    cw,ch=W/zoom,H/zoom
    fr=fr.crop((int(W/2-cw/2),int(H*.52-ch/2),int(W/2+cw/2),int(H*.52+ch/2))).resize((W,H),Image.BILINEAR)
    d=ImageDraw.Draw(fr,"RGBA")
    # interactive overlays
    def banner(txt,y,sz=56):
        f=font(sz); tw=d.textlength(txt,font=f)
        d.rounded_rectangle([(W-tw)/2-28,y-12,(W+tw)/2+28,y+sz+26],28,fill=(255,214,64,248),outline=(110,66,28,255),width=5)
        d.text(((W-tw)/2,y),txt,font=f,fill=(84,40,8,255))
    if t<4: banner("আমটা কার?!",56,62)
    if 4<=t<8: banner("তুমি বলো!",56,54)
    if 40<=t<44: banner("কমেন্টে বলো!",56,54)
    subtitle(d,t)
    return fr

def outro(t):
    fr=Image.new("RGBA",(W,H),(250,243,226,255)); d=ImageDraw.Draw(fr,"RGBA")
    falling_leaves_ambient(d,t,n=10); birds(d,t+6)
    s=back_out(seg(t,49.3,50.0)); lg=scaled(LOGO,int(610*max(.05,s)))
    fr.alpha_composite(lg,(int(W/2-lg.width/2),260))
    f=font(48); txt="তুমি হলে কাকে দিতে?"
    d.text(((W-d.textlength(txt,font=f))/2,920),txt,font=f,fill=(84,40,8,255))
    f2=font(40); txt2="কমেন্টে বলো!"
    d.text(((W-d.textlength(txt2,font=f2))/2,990),txt2,font=f2,fill=(160,60,20,255))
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
    for i in range(n): p.stdin.write(frame_at(i/FPS).convert("RGB").tobytes())
    p.stdin.close(); p.wait(); assert p.returncode==0
    # placeholder audio: ep06 SFX/BGM bed (no voice), loudnorm
    bed=OUT.parent/"ep06-bolta-koi"/"ep06.mp4"
    subprocess.run(["ffmpeg","-y","-v","error","-i",str(OUT/"video-only.mp4"),
      "-i",str(bed),"-map","0:v","-map","1:a","-t",str(DUR),
      "-af","loudnorm=I=-16:TP=-1.5:LRA=11","-c:v","copy","-c:a","aac",
      str(OUT/"ep08.mp4")],check=True)
    times=[1,3,5.5,11,14.5,19,22,27,31,36,42,45.5]
    sheet=Image.new("RGB",(720,1704),(20,20,20))
    for i,tt in enumerate(times):
        sheet.paste(frame_at(tt).convert("RGB").resize((240,426)),((i%3)*240,(i//3)*426))
    sheet.save(OUT/"contact.jpg",quality=85)
    th=frame_at(2).convert("RGB"); d=ImageDraw.Draw(th); f=font(68); txt="আমটা কার?!"
    tw=d.textlength(txt,font=f)
    d.rounded_rectangle([(W-tw)/2-28,60,(W+tw)/2+28,168],30,fill=(255,214,64),outline=(110,66,28),width=5)
    d.text(((W-tw)/2,80),txt,font=f,fill=(84,40,8)); th.save(OUT/"thumbnail.png")
    (OUT/"prop-state.json").write_text(json.dumps({"table":PROP_TABLE,"frames":FRAME_PROPS},ensure_ascii=False,indent=1))
    print("done",n)

if __name__=="__main__": main()
