import subprocess,pathlib,glob
D=pathlib.Path(__file__).parent
F=sorted(glob.glob('/home/hatch/workspace/browser_downloads/sess-1919606950/*.wav'))
# burst segments from silencedetect -35dB/0.25s; mapping by pitch/burst-count (see README)
segs=[# (file,start,end,place)
 (0,0,2.24,0.4),(0,2.58,3.08,6.4),(0,3.72,4.42,18.4),(0,6.04,6.68,27.4),(0,7.29,7.83,48.4),
 (1,0,0.63,54.4),(1,1.31,1.84,60.4),(1,2.22,2.79,69.4),
 (2,0,1.11,9.4),(2,1.73,2.71,36.4),
 (3,0,0.75,15.4),(3,1.16,1.90,21.4),(3,2.47,3.42,39.4),(3,3.83,4.61,51.4),
 (4,0,0.93,3.4),(4,1.80,2.43,45.4),(4,2.69,3.32,57.4)]
cmd=["ffmpeg","-y","-i",str(D/"hari-raw.mp4")]
for f in F: cmd+=["-i",f]
fc="";labels=[]
for i,(fi,a,b,t) in enumerate(segs):
 fc+=f"[{fi+1}:a]atrim={a}:{b},asetpts=PTS-STARTPTS,adelay={int(t*1000)}|{int(t*1000)}[a{i}];";labels.append(f"[a{i}]")
fc+="".join(labels)+f"amix=inputs={len(segs)}:normalize=0,apad,loudnorm=I=-16:TP=-1[aout]"
cmd+=["-filter_complex",fc,"-map","0:v","-map","[aout]","-c:v","copy","-c:a","aac","-t","72",str(D/"hari-voice.mp4")]
r=subprocess.run(cmd,capture_output=True,text=True); print(r.stderr[-600:])
