#!/usr/bin/env python3
import os, subprocess, glob
HOME=os.path.expanduser("~"); OUT=f"{HOME}/workspace/animeStudio/demo-arif-puchu/tv-proof-15s/"
files=sorted(glob.glob(f"{HOME}/workspace/browser_downloads/sess-871808117/*.wav"))
LINES=[(2,0,3.12,0.4),(0,1.44,4.02,3.8),(3,3.84,5.08,6.7),(3,5.38,6.58,8.1),(3,7.14,7.70,9.5),(0,7.94,9.02,11.0),(2,4.0,5.18,12.4),(3,15.88,16.76,13.8)]
SFX=f"{HOME}/workspace/video-tools/cartoon/assets-library/sfx/"
sfx=[("pop.wav",6.95),("pop.wav",8.35),("pop.wav",9.65),("gasp.wav",10.25),("boing.wav",10.6),("sparkle.wav",12.35),("pop.wav",14.55)]
inputs=["-i",SFX+"bgm-quirky-loop.wav"]; filt=["[0:a]atrim=0:15,volume=0.16[bgm]"]; labels=["[bgm]"]; idx=1
for f,ss,se,pl in LINES:
    inputs+=["-i",files[f]]; filt.append(f"[{idx}:a]atrim={ss}:{se},asetpts=PTS-STARTPTS,adelay={int(pl*1000)}:all=1,volume=1.15[v{idx}]"); labels.append(f"[v{idx}]"); idx+=1
for name,pl in sfx:
    inputs+=["-i",SFX+name]; filt.append(f"[{idx}:a]adelay={int(pl*1000)}:all=1,volume=0.7[s{idx}]"); labels.append(f"[s{idx}]"); idx+=1
filt.append("".join(labels)+f"amix=inputs={len(labels)}:normalize=0,alimiter=limit=0.89[mix]")
subprocess.run(["ffmpeg","-y","-hide_banner",*inputs,"-filter_complex",";".join(filt),"-map","[mix]","-t","15",OUT+"mix-raw.wav"],check=True)
# two-pass loudnorm to -14 / TP -1.5
import json,re
err=subprocess.run(["ffmpeg","-hide_banner","-i",OUT+"mix-raw.wav","-af","loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json","-f","null","-"],capture_output=True,text=True).stderr
d=json.loads(re.search(r'\{\s*"input_i".*?\}',err,re.S).group(0)); print(d)
subprocess.run(["ffmpeg","-y","-hide_banner","-i",OUT+"mix-raw.wav","-af",
 f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={d['input_i']}:measured_TP={d['input_tp']}:measured_LRA={d['input_lra']}:measured_thresh={d['input_thresh']}:offset={d['target_offset']}:linear=true",
 "-t","15",OUT+"mix.wav"],check=True)
subprocess.run(["ffmpeg","-y","-hide_banner","-framerate","24","-i",OUT+"frames/f%04d.png","-i",OUT+"mix.wav",
 "-c:v","libx264","-pix_fmt","yuv420p","-crf","20","-c:a","aac","-b:a","160k","-t","15",OUT+"proof-15s.mp4"],check=True)
print("done")
