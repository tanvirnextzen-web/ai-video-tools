#!/bin/bash
set -e; cd "$(dirname "$0")"
P=$HOME/workspace/browser_downloads/sess-2115053618/browser-download-20261219T045004.555529138Z-0-Generated_Audio_December_19__2026_-_10_50AM.wav
A=$HOME/workspace/browser_downloads/sess-2115053618/browser-download-20261219T045047.072472001Z-1-Generated_Audio_December_19__2026_-_10_50AM.wav
# silence/energy split: Puchu 6 lines, Arif 5 lines, placed at LINES6 timings
ffmpeg -y -v error -i video-only-v2.mp4 -i ep07.mp4 -i "$P" -i "$A" -filter_complex "\
[2:a]asplit=6[p0][p1][p2][p3][p4][p5];[3:a]asplit=5[a0][a1][a2][a3][a4];\
[p0]atrim=0:1.08,asetpts=PTS-STARTPTS,adelay=400|400[v0];\
[p1]atrim=1.45:2.31,asetpts=PTS-STARTPTS,adelay=5000|5000[v1];\
[p2]atrim=2.73:3.25,asetpts=PTS-STARTPTS,adelay=11000|11000[v2];\
[p3]atrim=3.25:3.95,asetpts=PTS-STARTPTS,adelay=19000|19000[v3];\
[p4]atrim=3.95:5.37,asetpts=PTS-STARTPTS,adelay=27000|27000[v4];\
[p5]atrim=5.86:8.31,asetpts=PTS-STARTPTS,adelay=44000|44000[v5];\
[a0]atrim=0:1.09,asetpts=PTS-STARTPTS,adelay=3200|3200[v6];\
[a1]atrim=1.48:2.13,asetpts=PTS-STARTPTS,adelay=6800|6800[v7];\
[a2]atrim=2.58:3.29,asetpts=PTS-STARTPTS,adelay=14000|14000[v8];\
[a3]atrim=3.53:4.22,asetpts=PTS-STARTPTS,adelay=22400|22400[v9];\
[a4]atrim=4.59:5.22,asetpts=PTS-STARTPTS,adelay=33000|33000[v10];\
[v0][v1][v2][v3][v4][v5][v6][v7][v8][v9][v10]amix=inputs=11:normalize=0,apad=whole_dur=52,volume=1.4,asplit=2[voice][vkey];\
[1:a]apad=whole_dur=52[base];\
[base][vkey]sidechaincompress=threshold=0.02:ratio=8:attack=20:release=350[ducked];\
[ducked][voice]amix=inputs=2:normalize=0,alimiter=limit=0.95,loudnorm=I=-16:TP=-1.5:LRA=11,volume=1.4dB,alimiter=limit=0.95[a]" \
 -map 0:v -map "[a]" -c:v copy -c:a aac -b:a 160k -t 52 -movflags +faststart ep07-v2.mp4
ffmpeg -y -v error -i ep07-v2.mp4 -vf scale=720:1280 -c:v libx264 -crf 28 -preset medium -c:a aac -b:a 128k -movflags +faststart ep07-v2-upload.mp4
ls -lh ep07-v2.mp4 ep07-v2-upload.mp4
