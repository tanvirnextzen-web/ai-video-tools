#!/usr/bin/env python3
"""Ep07 chhayata-ke v2: mouth shadow/ring fix.

Root cause of v1 ring/smudge: v4 ANCHORS no longer match the current
expression sprites (e.g. puchu-idle mouth cx .405 vs actual .50,
puchu-wave .48 vs .67) and the inpaint ellipse was shorter than the
baked mouth, so mouth corners/edges survived as dark smudges and the
ellipse boundary showed as a shadow oval. Fix (proof v3 method):
reload original sprites, harmonic-inpaint the baked mouth ONCE per
pose with corrected anchors + mask covering the whole baked mouth,
feathered mask edge (no patch ellipse, no ring), then S2 viseme kit
on the clean mouthless base. Outputs video-only-v2.mp4; voice mux
mix-voice-v2.sh -> ep07-v2.mp4."""
import json, math, subprocess, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent / "ep05-gaye-phu"))
import numpy as np
from PIL import Image, ImageDraw
import render_ep05_v4 as v4
import render_ep05_v2 as v2
from render_ep05_v2 import *

# pose -> (char, mouth cx, cy, mouth w frac, baked w frac, face frac, mask h frac)
FIXED_ANCHORS = {
    "arif-idle":     ("arif", .500, .350, .190, .30, .62, .050),
    "arif-laughing": ("arif", .610, .395, .200, .22, .55, .090),
    "puchu-idle":    ("puchu", .420, .430, .155, .20, .75, .070),
    "puchu-angry":   ("puchu", .335, .410, .175, .17, .60, .135),
    "puchu-confused":("puchu", .260, .440, .210, .24, .65, .110),
    "puchu-wave":    ("puchu", .500, .450, .145, .16, .55, .090),
}

def mouthless_fixed(name, img):
    """Harmonic inpaint, mask covers whole baked mouth, feathered edge."""
    char, mx, my, mw, baked, face, mh = FIXED_ANCHORS[name]
    cx, cy = mx * img.width, my * img.height
    _ms = (0.68, 0.72)
    pw = baked * img.width * _ms[0]        # half-width + margin over corners
    ph = mh * img.height * _ms[1]          # half-height + margin
    x0 = max(0, int(cx - pw * 1.7)); x1 = min(img.width, int(cx + pw * 1.7) + 1)
    y0 = max(0, int(cy - ph * 1.7)); y1 = min(img.height, int(cy + ph * 1.7) + 1)
    arr = np.asarray(img).astype(float).copy()
    crop = arr[y0:y1, x0:x1, :3].copy()
    yy, xx = np.mgrid[y0:y1, x0:x1]
    u, w_ = (xx - cx) / pw, (yy - cy) / ph
    rr = u * u + w_ * w_
    mask = rr < 1.0
    lum = crop.mean(axis=2)
    if char == "arif":  # skin only: exclude hair/outline/mouth interior
        skin = (crop[..., 0] > 150) & (crop[..., 1] > 85) & (crop[..., 2] < 175) & (crop[..., 0] > crop[..., 1] + 18)
    else:               # white muzzle / light fur only
        skin = (lum > 175) & (crop[..., 0] > 180)
    ring = (rr > 1.25) & (rr < 3.2) & (arr[y0:y1, x0:x1, 3] > 200) & skin
    # vertical skin-gradient fill: per column lerp clean skin above the
    # mouth to clean skin below it (boundary diffusion pulled dark
    # mouth/outline colour in as a blotch on laughing/wave/confused)
    med = np.median(crop[ring], axis=0)
    filled = crop.copy()
    for j in range(crop.shape[1]):
        col_mask = mask[:, j]
        if not col_mask.any():
            continue
        rows = np.where(col_mask)[0]
        top, bot = rows.min(), rows.max()
        above = next((crop[k, j] for k in range(top - 1, -1, -1) if skin[k, j]), med)
        below = next((crop[k, j] for k in range(bot + 1, crop.shape[0]) if skin[k, j]), med)
        for k in rows:
            f = (k - top + 1) / (bot - top + 2)
            filled[k, j] = above * (1 - f) + below * f
    crop[mask] = filled[mask]
    for _ in range(300):  # light harmonic smoothing of the gradient fill
        avg = 0.25 * (np.roll(crop, 1, 0) + np.roll(crop, -1, 0) +
                      np.roll(crop, 1, 1) + np.roll(crop, -1, 1))
        crop[mask] = 0.5 * crop[mask] + 0.5 * avg[mask]
    # feathered blend at mask edge: no oval boundary / shadow ring
    feather = np.clip((1.0 - np.sqrt(rr)) / 0.18, 0.0, 1.0)[..., None]
    feather = feather * feather * (3 - 2 * feather)
    arr[y0:y1, x0:x1, :3] = feather * crop + (1 - feather) * arr[y0:y1, x0:x1, :3]
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGBA")

for _name, _a in FIXED_ANCHORS.items():
    _orig = v2.load(f"assets-library/expressions/{_name}.png")
    v2.EXPR[_name] = mouthless_fixed(_name, _orig)
    v4.ANCHORS[_name] = _a[:6]
    v4.POSE[id(v2.EXPR[_name])] = _name
    v4.CHAR_OF[_name] = _a[0]
EXPR = v2.EXPR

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
         str(OUT/"video-only-v2.mp4")]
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
    sheet.save(OUT/"contact-v2.jpg",quality=85)
    # mouth closeups: speaking + listener faces, ring check
    shots=[(1.0,(380,560,720,900)),(4.0,(380,560,720,900)),
           (4.0,(140,640,480,980)),(5.8,(180,640,520,980)),
           (7.5,(380,560,720,900)),(20.0,(340,640,680,980)),
           (28.0,(220,560,560,900)),(45.5,(360,560,720,920)),
           (45.5,(120,640,460,980))]
    ms=Image.new("RGB",(340*3,366*3),(20,20,20)); md=ImageDraw.Draw(ms)
    for i,(tt,box) in enumerate(shots):
        ms.paste(frame_at(tt).convert("RGB").crop(box),((i%3)*340,(i//3)*366+26))
        md.text(((i%3)*340+8,(i//3)*366+5),f"t={tt}s box={box}",fill=(255,255,120))
    ms.save(OUT/"contact-v2-mouth.jpg",quality=90)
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
