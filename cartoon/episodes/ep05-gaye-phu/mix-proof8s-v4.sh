#!/bin/bash
# Proof 8s audio: v3 voice segments (Puchu=Zephyr, Arif=Puck) retimed to the
# proof timeline + existing SFX/BGM ducked under voice, loudnorm -16.
# Puchu আমটা আমার চাই 1.45-2.52 -> 1.83 | Arif গাছে উঠতে পারবি 0-1.36 -> 3.21
# Puchu উঠবো কেন উড়বো 2.89-4.54 -> 4.88
set -e; cd "$(dirname "$0")"; S=../../assets-library/sfx
P=$HOME/workspace/browser_downloads/sess-1362096149/browser-download-20261217T164429.879913560Z-3-Generated_Audio_December_17__2026_-_10_44PM.wav
A=$HOME/workspace/browser_downloads/sess-1362096149/browser-download-20261217T164914.340494279Z-4-Generated_Audio_December_17__2026_-_10_49PM.wav
ffmpeg -y -v error -i proof-v4-video-only.mp4 -i "$P" -i "$A" \
 -stream_loop -1 -i $S/bgm-happy-ukulele-loop.wav -i $S/birds-chirp.wav \
 -i $S/footsteps.wav -i $S/spring.wav -i $S/thud.wav -i $S/boing.wav -i $S/gasp.wav \
 -filter_complex "\
[1:a]asplit=2[p0][p1];\
[p0]atrim=1.45:2.52,asetpts=PTS-STARTPTS,adelay=1830|1830[v0];\
[p1]atrim=2.89:4.54,asetpts=PTS-STARTPTS,adelay=4880|4880[v1];\
[2:a]atrim=0:1.36,asetpts=PTS-STARTPTS,adelay=3210|3210[v2];\
[v0][v1][v2]amix=inputs=3:normalize=0,apad=whole_dur=8,volume=1.4,asplit=2[voice][vkey];\
[3:a]atrim=0:8,volume=0.20,afade=t=in:d=0.6,afade=t=out:st=7.2:d=0.8[bgm];\
[4:a]atrim=0:8,volume=0.07,afade=t=out:st=6.5:d=1.5[birds];\
[5:a]atrim=0:1.5,adelay=50|50,volume=0.5[s0];\
[6:a]atrim=0:0.7,adelay=5580|5580,volume=0.8[s1];\
[7:a]adelay=6865|6890,volume=0.9[s2];\
[8:a]atrim=0:0.55,adelay=7438|7460,volume=0.45[s3];\
[9:a]atrim=0:0.8,adelay=6925|6950,volume=0.55[s4];\
[bgm][birds][s0][s1][s2][s3][s4]amix=inputs=7:normalize=0,apad=whole_dur=8[base];\
[base][vkey]sidechaincompress=threshold=0.02:ratio=8:attack=20:release=350[ducked];\
[ducked][voice]amix=inputs=2:normalize=0,alimiter=limit=0.95,loudnorm=I=-16:TP=-1.5:LRA=11[a]" \
 -map 0:v -map "[a]" -c:v copy -c:a aac -b:a 160k -t 8 -movflags +faststart proof-8s-v4.mp4
echo "proof-8s-v4.mp4 done"
