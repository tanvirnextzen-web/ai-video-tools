#!/usr/bin/env python3
"""Ep08 amta-kar: interactive audience-question hook + v2 fixes.

Interactive: 0-3s mango falls between Arif/Puchu, both reach, freeze,
big "ভুলুর হাড়!" + "পুচুর ভাগ?!" ; Puchu asks audience directly;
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
 (3.8,5.29,"পুচু","হাড়টা কোথায় গেল?!"),(6.5,7.74,"আরিফ","পুচু, থাম!"),
 (8.5,9.24,"পুচু","খুঁড়ে বের করবো!"),(10.5,11.74,"আরিফ","মাটি আমার মুখে!"),
 (14.0,14.72,"পুচু","ধরলাম হাড়!"),(38.5,40.02,"আরিফ","ঝুড়ি উল্টে গেল!"),
 (42.0,43.38,"পুচু","ভাগ করে খাই?"),(44.5,46.04,"আরিফ","অর্ধেক তোমার, অর্ধেক ভুলুর!"),
 (47.3,49.41,"পুচু","সোজাসুজি বুঝলে কি আর পুচু হতাম?!"),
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

PROP_TABLE=[("hook",0,6,"bhulu buries bone"),("dig",6,13,"puchu digs dirt on arif"),("held",13,20,"bone out bhulu shocked"),("chase",20,27,"bhulu chases"),("basket",27,34,"puchu hides basket"),("flip",34,41,"basket flips bone on arif head"),("share",41,47,"share half half"),("tag",47,52,"catchphrase comment")]
FRAME_PROPS=[]
BHULU=[v2.load(f"assets-library/characters/bhulu-move-{i}.png") for i in (1,2,3)]
BHULU_FRONT=v2.load("assets-library/characters/bhulu-front.png")
BHULU_S3={n:v2.load(f"assets-library/expressions/bhulu-s3-{n}.png") for n in ("neutral","happy","angry","shocked","sad","scared")}
def bone_draw(fr,x,y,rot=0,scale=1.0):
    im=Image.new("RGBA",(180,90),(0,0,0,0)); d=ImageDraw.Draw(im)
    d.rounded_rectangle([35,38,145,54],8,fill=(250,244,225,255),outline=(150,120,85,255),width=3)
    for cx,cy in [(35,32),(35,60),(145,32),(145,60)]: d.ellipse([cx-17,cy-17,cx+17,cy+17],fill=(250,244,225,255),outline=(150,120,85,255),width=3)
    im=im.resize((int(180*scale),int(90*scale)))
    if rot: im=im.rotate(rot,resample=Image.BICUBIC,expand=True)
    fr.alpha_composite(im,(int(x-im.width/2),int(y-im.height/2)))
def bone_pos(t):
    if t<6: return 520,GROUND-25,"buried"
    if t<13: return 430,GROUND-30,"digging"
    if t<20: return 360,760,"held"
    if t<27: return 300,760,"chase"
    if t<34: return 540,GROUND-170,"basket"
    if t<41: return 200,520,"head"
    return 360,GROUND-45,"shared"
    return 360,GROUND-40,"shared"

def scene(t):
    fr=bg_frame(980+math.sin(t*.5)*6); d=ImageDraw.Draw(fr,"RGBA")
    birds(d,t); falling_leaves_ambient(d,t,n=9)
    banana_leaf(fr,640,700+math.sin(t*1.8)*3,-38,0.72,flap=math.sin(t*2.2)*.3)
    bk=scaled(BASKET,300); contact_shadow(fr,540,200)
    brot=160*seg(t,34,36) if t>=34 else 0
    bkim=bk.rotate(brot,resample=Image.BICUBIC,expand=True) if brot else bk
    fr.alpha_composite(bkim,(int(540-bkim.width/2),int(GROUND-bkim.height+8)))
    table_fan(fr,d,110,800,t,on=False)
    # dirt mound
    d.ellipse([430,GROUND-38,610,GROUND+18],fill=(140,95,55,255))
    d.ellipse([465,GROUND-55,575,GROUND+5],fill=(165,115,68,255))
    px=track(t,[(0,300),(6,300),(8,430),(13,430),(15,360),(20,360),(27,300),(30,540),(34,540),(37,430),(41,330),(52,330)])
    ax=track(t,[(0,170),(13,170),(20,200),(34,200),(41,200),(52,200)])
    bx=track(t,[(0,560),(6,560),(13,600),(20,600),(27,470),(34,600),(41,560),(52,560)])
    p_move=(20<t<27); b_move=(20<t<27) or t<3
    jump=abs(math.sin(seg(t,30,34)*math.pi))*90 if 30<t<34 else 0
    dig=math.sin(t*14)*10 if 8<t<13 else 0
    psy=1-.08*gauss(t,13,.08)-.08*gauss(t,34,.08)+.04*gauss(t,13.2,.07)
    contact_shadow(fr,ax,205); contact_shadow(fr,px,190,lift=jump); contact_shadow(fr,bx,210)
    ln=line_at(t)
    a_rot=-4 if ln and ln["speaker"]=="puchu" else 0
    p_rot=4 if ln and ln["speaker"]=="arif" else 0
    a_img=EXPR["arif-laughing"] if t>41 else (EXPR["arif-confused"] if 10<t<13 or 34<t<41 else EXPR["arif-idle"])
    a_name="arif-laughing" if t>41 else "arif-idle"
    paste2(fr,a_img,a_name,ax,GROUND,470,t,rot=a_rot,phase=1.3)
    # Bhulu: full-body move in action, S3 bust for reactions
    if 13<t<20: b_img,b_h=BHULU_S3["shocked"],330
    elif 41<t: b_img,b_h=BHULU_S3["happy"],330
    elif b_move: b_img,b_h=cycle(BHULU,t,8),300
    elif 27<t<34: b_img,b_h=BHULU_S3["angry"],330
    else: b_img,b_h=BHULU_FRONT,360
    paste2(fr,b_img,"bhulu",bx,GROUND,b_h,t,rot=math.sin(t*3)*2 if b_move else 0,phase=2.1)
    if p_move: p_img,p_name=cycle(PUCHU_RUN,t,9),"puchu-run"
    elif t>46: p_img,p_name=EXPR["puchu-wave"],"puchu-wave"
    elif 8<t<13: p_img,p_name=EXPR["puchu-angry"],"puchu-angry"
    elif 34<t<41: p_img,p_name=EXPR["puchu-confused"],"puchu-confused"
    else: p_img,p_name=EXPR["puchu-idle"],"puchu-idle"
    # hide in basket: only head-ish, lower bottom behind basket rim illusion
    p_bottom=GROUND-jump+(120 if 30<t<34 else 0)+dig*0.3
    paste2(fr,p_img,p_name,px+dig,p_bottom,330,t,rot=p_rot+ (12 if 8<t<13 else 0),sy=psy,phase=.2)
    if 8<t<13:  # dirt particles toward Arif
        for i in range(14):
            ph=(t*2+i/14)%1; x=lerp(430,200,ph); y=GROUND-60-math.sin(ph*math.pi)*180
            d.ellipse([x-6,y-6,x+6,y+6],fill=(140,95,55,230))
    bx2,by2,bstate=bone_pos(t)
    if bstate=="shared":
        bone_draw(fr,bx2-70,by2,rot=-15,scale=.75); bone_draw(fr,bx2+90,by2,rot=15,scale=.75)
    elif bstate!="buried":
        bone_draw(fr,bx2,by2,rot=(t*60)%30-15)
    else:
        bone_draw(fr,bx2,by2+18,rot=8,scale=.8)
    FRAME_PROPS.append({"t":round(t,3),"prop":"bone","state":bstate,"x":round(bx2,1),"y":round(by2,1)})
    if t<1.4: stars(d,520,GROUND-80,70,t,n=6)
    paw_print(d,650,300,0.55)
    foreground_grass(d,t)
    zoom=track(t,[(0,1.06),(13,1.09),(27,1.05),(41,1.08),(52,1.03)])
    cw,ch=W/zoom,H/zoom
    fr=fr.crop((int(W/2-cw/2),int(H*.52-ch/2),int(W/2+cw/2),int(H*.52+ch/2))).resize((W,H),Image.BILINEAR)
    d=ImageDraw.Draw(fr,"RGBA")
    def banner(txt,y,sz=56):
        f=font(sz); tw=d.textlength(txt,font=f)
        d.rounded_rectangle([(W-tw)/2-28,y-12,(W+tw)/2+28,y+sz+26],28,fill=(255,214,64,248),outline=(110,66,28,255),width=5)
        d.text(((W-tw)/2,y),txt,font=f,fill=(84,40,8,255))
    if t<4: banner("ভুলুর হাড়!",56,62)
    if 4<=t<8: banner("পুচুর ভাগ?!",56,54)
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
      str(OUT/"ep09.mp4")],check=True)
    times=[1,4.5,9,11,15,23,31,36,39,43,45.5,48]
    sheet=Image.new("RGB",(720,1704),(20,20,20))
    for i,tt in enumerate(times):
        sheet.paste(frame_at(tt).convert("RGB").resize((240,426)),((i%3)*240,(i//3)*426))
    sheet.save(OUT/"contact.jpg",quality=85)
    th=frame_at(2).convert("RGB"); d=ImageDraw.Draw(th); f=font(68); txt="ভুলুর হাড়!"
    tw=d.textlength(txt,font=f)
    d.rounded_rectangle([(W-tw)/2-28,60,(W+tw)/2+28,168],30,fill=(255,214,64),outline=(110,66,28),width=5)
    d.text(((W-tw)/2,80),txt,font=f,fill=(84,40,8)); th.save(OUT/"thumbnail.png")
    (OUT/"prop-state.json").write_text(json.dumps({"table":PROP_TABLE,"frames":FRAME_PROPS},ensure_ascii=False,indent=1))
    print("done",n)

if __name__=="__main__": main()
