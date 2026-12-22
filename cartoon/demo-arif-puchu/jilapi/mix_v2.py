import subprocess,pathlib
D=pathlib.Path(__file__).parent
P="/home/hatch/workspace/browser_downloads/sess-812779036/browser-download-20261220T105052.898545380Z-0-Generated_Audio_December_20__2026_-_4_50PM.wav"
K="/home/hatch/workspace/browser_downloads/sess-812779036/browser-download-20261220T105132.514427098Z-1-Generated_Audio_December_20__2026_-_4_51PM.wav"
# (file,start,end,place,speed)
segs=[(P,0,0.96,0.4,1),(P,1.9,2.47,5.2,1),(P,3.04,4.47,16.2,1),(K,0,4.5,22.8,1),(P,5.02,9.91,27.4,1.12)]
cmd=["ffmpeg","-y","-i",str(D/"jilapi-v2-raw.mp4"),"-i",P,"-i",K]
fc="";labels=[]
for i,(f,a,b,t,sp) in enumerate(segs):
    src=1 if f==P else 2
    fc+=f"[{src}:a]atrim={a}:{b},asetpts=PTS-STARTPTS,atempo={sp},adelay={int(t*1000)}|{int(t*1000)}[a{i}];";labels.append(f"[a{i}]")
fc+="".join(labels)+f"amix=inputs={len(segs)}:normalize=0,loudnorm=I=-16:TP=-1[aout]"
cmd+=["-filter_complex",fc,"-map","0:v","-map","[aout]","-c:v","copy","-c:a","aac","-t","32",str(D/"jilapi-v2-voice.mp4")]
print(subprocess.run(cmd,capture_output=True,text=True).stderr[-500:])
