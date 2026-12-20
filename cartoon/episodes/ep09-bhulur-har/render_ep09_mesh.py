#!/usr/bin/env python3
"""Ep09 v2 mesh-rig version: same script/storyboard/voice as ep09-final,
but every pose of Arif+Puchu+Bhulu is driven by a 2D mesh rig
(triangulated grid + bone skinning weights, PIL MESH warp) instead of
whole-sprite paste. Bones per pose type: human / cat-front / quad-side /
dog-bust. Missing sheets generated from existing locked assets only:
Bhulu bust S3 + move poses, Arif/Puchu S3/S5 already in library."""
import math, subprocess
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import render_ep09 as r9

OUT = Path(__file__).parent
GX, GY = 14, 16

# bone: name, pivot(norm), tip(norm), gate(x0,x1,y0,y1)
RIGS = {
 "human": [("body",(.5,.45),(.5,.25),(0,1,.25,.75)),("head",(.5,.30),(.5,.08),(.15,.85,0,.42)),
   ("armL",(.38,.40),(.12,.62),(0,.45,.32,1)),("armR",(.62,.40),(.88,.62),(.55,1,.32,1)),
   ("legL",(.44,.68),(.38,.97),(0,.52,.6,1)),("legR",(.56,.68),(.62,.97),(.48,1,.6,1))],
 "catfront": [("body",(.5,.55),(.5,.35),(0,1,.3,.85)),("head",(.5,.38),(.5,.12),(.05,.95,0,.55)),
   ("earL",(.32,.22),(.22,.02),(0,.5,0,.35)),("earR",(.68,.22),(.78,.02),(.5,1,0,.35)),
   ("pawL",(.36,.72),(.22,.95),(0,.5,.62,1)),("pawR",(.64,.72),(.78,.95),(.5,1,.62,1)),
   ("tail",(.78,.78),(.97,.55),(.65,1,.4,1))],
 "quadside": [("body",(.48,.45),(.68,.42),(0,1,0,.7)),("head",(.72,.40),(.9,.28),(.55,1,0,.65)),
   ("tail1",(.18,.42),(.08,.2),(0,.32,.05,.6)),("tail2",(.08,.2),(.04,.03),(0,.24,0,.35)),
   ("legF",(.66,.6),(.76,.94),(.5,1,.5,1)),("legB",(.26,.6),(.18,.94),(0,.45,.5,1))],
 "dogbust": [("body",(.5,.6),(.5,.4),(0,1,.35,1)),("head",(.5,.42),(.5,.15),(.05,.95,0,.6)),
   ("earL",(.28,.25),(.14,.55),(0,.42,.05,.75)),("earR",(.72,.25),(.86,.55),(.58,1,.05,.75)),
   ("pawL",(.36,.8),(.26,.98),(0,.5,.68,1)),("pawR",(.64,.8),(.74,.98),(.5,1,.68,1))],
}
def rig_type(name, img):
    if name.startswith("arif"): return "human"
    if name in ("puchu-run",) or img.width > img.height*1.15 and name.startswith("puchu"): return "quadside"
    if name == "bhulu": return "dogbust" if img.height > img.width*0.8 else "quadside"
    return "catfront"

_cache = {}
def grid_weights(rig, W, H):
    key = (rig, W, H)
    if key in _cache: return _cache[key]
    bones = RIGS[rig]
    gp = np.array([[x/(GX-1)*W, y/(GY-1)*H] for y in range(GY) for x in range(GX)], np.float32)
    ws = []
    for name, piv, tip, (x0,x1,y0,y1) in bones:
        a = np.array([piv[0]*W, piv[1]*H]); b = np.array([tip[0]*W, tip[1]*H]); ab = b-a
        tt = np.clip(((gp-a)@ab)/(ab@ab), 0, 1)
        d = np.sqrt(((gp-(a+np.outer(tt,ab)))**2).sum(1))/W
        xn, yn = gp[:,0]/W, gp[:,1]/H
        g = (np.clip((xn-x0)/.1,0,1)*np.clip((x1-xn)/.1,0,1)*
             np.clip((yn-y0)/.1,0,1)*np.clip((y1-yn)/.1,0,1))
        ws.append(1.0/(d*d+0.006)*g)
    ws = np.stack(ws,1)**1.5; ws[:,0] += 1e-6; ws /= ws.sum(1,keepdims=True)
    _cache[key] = (gp, ws); return gp, ws

def angles_for(name, rig, t, phase):
    ln = r9.line_at(t)
    char = "puchu" if name.startswith("puchu") else "arif" if name.startswith("arif") else "bhulu"
    speaking = ln and ln["speaker"] == char
    listening = ln and ln["speaker"] != char and char != "bhulu"
    s = math.sin(t*2.4+phase); a = {n:0.0 for n,_,_,_ in RIGS[rig]}
    a["body"] = 2.2*s; a["head"] = (5*math.sin(t*9) if speaking else -3.5 if listening else 2.5*s)
    if "tail" in a: a["tail"] = 14*math.sin(t*3.2+phase)
    if "tail1" in a: a["tail1"] = 16*math.sin(t*3.4+phase); a["tail2"] = 22*math.sin(t*3.4+phase-0.9)
    if "earL" in a: a["earL"] = 6*math.sin(t*3+phase); a["earR"] = -6*math.sin(t*3+phase+0.6)
    # beat actions
    if name.startswith("puchu") and 8 < t < 13:  # dig
        d = math.sin(t*14); a["pawL"] = a.get("pawL",0)+28*d; a["pawR"] = a.get("pawR",0)-28*d
        a["body"] += 8; a["head"] += 6*d
    if 20 < t < 27:  # chase run
        d = math.sin(t*11+phase)
        for k in ("legF","legL","armL","pawL"):
            if k in a: a[k] += 24*d
        for k in ("legB","legR","armR","pawR"):
            if k in a: a[k] -= 24*d
        a["body"] += 4*d
    if name.startswith("arif") and t > 41:  # share / laugh gesture
        a["armL"] += -18+8*math.sin(t*5); a["armR"] += 18-8*math.sin(t*5); a["head"] += 4*math.sin(t*5)
    if name == "puchu-wave" or t > 46 and name.startswith("puchu"):
        if "pawR" in a: a["pawR"] += -30+16*math.sin(t*7)
    if name == "bhulu" and 27 < t < 34:  # angry bark bounce
        a["head"] += 7*math.sin(t*10); a["earL"] += 10; a["earR"] -= 10
    if speaking and "armR" in a: a["armR"] += 10*math.sin(t*6)
    if speaking and "pawR" in a and not (8 < t < 13): a["pawR"] += 12*math.sin(t*6)
    return a

def mesh_warp(img, name, t, phase):
    rig = rig_type(name, img); W, H = img.size
    gp, ws = grid_weights(rig, W, H)
    ang = angles_for(name, rig, t, phase)
    # PIL MESH maps destination bbox -> source quad, so sample with the
    # inverse deform (negated bone angles; accurate for these small angles).
    out = np.zeros_like(gp)
    for i,(bn,piv,tip,_) in enumerate(RIGS[rig]):
        th = math.radians(-ang[bn]); c,sn = math.cos(th), math.sin(th)
        px,py = piv[0]*W, piv[1]*H; rel = gp-[px,py]
        rot = np.stack([rel[:,0]*c-rel[:,1]*sn, rel[:,0]*sn+rel[:,1]*c],1)+[px,py]
        out += rot*ws[:,i:i+1]
    pad = 40
    canvas = Image.new("RGBA",(W+2*pad,H+2*pad),(0,0,0,0))
    mesh = []
    for y in range(GY-1):
        for x in range(GX-1):
            i = y*GX+x
            bbox = (int(x/(GX-1)*W)+pad, int(y/(GY-1)*H)+pad, int((x+1)/(GX-1)*W)+pad, int((y+1)/(GY-1)*H)+pad)
            # PIL quad order: NW, SW, SE, NE (source coords, no pad)
            quad = tuple(float(v) for pt in (out[i], out[i+GX], out[i+GX+1], out[i+1]) for v in pt)
            mesh.append((bbox, quad))
    warped = img.transform(canvas.size, Image.MESH, mesh, Image.BICUBIC)
    return warped, pad, rig, ang

def paste_mesh(fr, img, name, cx, bottom, h, t, rot=0., sx=1., sy=1., phase=0.):
    br = math.sin(t*2.4+phase); sy *= 1+.02*br; sx *= 1-.012*br
    base = r9.v2.scaled(img, h, img.width*(h/img.height)).copy()
    warped, pad, rig, ang = mesh_warp(base, name, t, phase)
    # mouth viseme on warped sprite (anchor shifted by head angle approx)
    if name in r9.e7.FIXED_ANCHORS:
        char,mx,my,_mw,_b,face,_mh = r9.e7.FIXED_ANCHORS[name]
        ln = r9.line_at(t); speaking = ln and ln["speaker"]==char and ln["start"]-.04<=t<ln["end"]+.04
        vis = r9.viseme_at(ln,t) if speaking else "X"
        frac = (r9.MOUTH_W[vis] if speaking else r9.MOUTH_W["X"])*(.92 if char=="puchu" else 1)
        spr = r9.v4.MOUTHS[char][vis]; mwid = max(8,int(frac*face*base.width))
        mhei = max(4,int(mwid*spr.height/spr.width)); cap = int(.17*base.height)
        if mhei > cap: mwid = int(mwid*cap/mhei); mhei = cap
        ms = spr.resize((mwid,mhei),Image.LANCZOS)
        ms.putalpha(ms.getchannel("A").filter(ImageFilter.GaussianBlur(.8)))
        # head pivot approx (.5,.35): rotate anchor by head angle
        th = math.radians(ang.get("head",0)); px,py = .5*base.width,.35*base.height
        ax_,ay_ = mx*base.width, my*base.height+(mhei*.14 if vis in "CDEFGH" else 0)
        rx = px+(ax_-px)*math.cos(th)-(ay_-py)*math.sin(th)
        ry = py+(ax_-px)*math.sin(th)+(ay_-py)*math.cos(th)
        warped.alpha_composite(ms,(int(pad+rx-mwid/2),int(pad+ry-mhei/2)))
    if sx != 1 or sy != 1:
        warped = warped.resize((max(1,int(warped.width*sx)),max(1,int(warped.height*sy))),Image.BICUBIC)
    if abs(rot) > .05: warped = warped.rotate(rot,resample=Image.BICUBIC,expand=True)
    fr.alpha_composite(warped,(int(cx-warped.width/2),int(bottom+pad*sy-warped.height)))

r9.paste2 = paste_mesh  # scene() now mesh-driven for all 3 characters

def main():
    n = int(r9.DUR*r9.FPS)
    cmd = ["ffmpeg","-y","-v","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{r9.W}x{r9.H}",
           "-r",str(r9.FPS),"-i","-","-c:v","libx264","-pix_fmt","yuv420p","-crf","19",
           str(OUT/"video-only-mesh.mp4")]
    p = subprocess.Popen(cmd,stdin=subprocess.PIPE)
    for i in range(n): p.stdin.write(r9.frame_at(i/r9.FPS).convert("RGB").tobytes())
    p.stdin.close(); p.wait(); assert p.returncode==0
    times=[1,4.5,9,11,15,23,31,36,39,43,45.5,48]
    sheet=Image.new("RGB",(720,1704),(20,20,20))
    for i,tt in enumerate(times):
        sheet.paste(r9.frame_at(tt).convert("RGB").resize((240,426)),((i%3)*240,(i//3)*426))
    sheet.save(OUT/"contact-mesh.jpg",quality=85)
    print("mesh video-only done",n)

if __name__=="__main__": main()
