#!/bin/bash
set -e; cd "$(dirname "$0")"
P=$HOME/workspace/browser_downloads/sess-3421370076/browser-download-20261220T055115.054369939Z-0-Generated_Audio_December_20__2026_-_11_51AM.wav
A=$HOME/workspace/browser_downloads/sess-3421370076/browser-download-20261220T055243.814501500Z-1-Generated_Audio_December_20__2026_-_11_52AM.wav
# Energy/silence split (verified bursts): Puchu/Zephyr 6 lines, Arif/Puck 5 lines.
# Zephyr: 0.20-1.03 / 1.50-2.37 / 3.03-4.78 (dhorlam...gel koi, pause kept) /
#         5.43-6.00 / 6.78-8.17 / 8.73-11.21 catchphrase
# Puck:   0.03-1.50 (na, amar am) / 1.63-2.43 / 2.68-3.53 / 3.78-4.78 / 5.03-5.90
# Placed at SCRIPT.md timings: P 0.4/4.2/13/24/35/44, A 2.2/8/18/29/38
ffmpeg -y -v error -i ep08.mp4 -i "$P" -i "$A" -filter_complex "\
[1:a]asplit=6[p0][p1][p2][p3][p4][p5];[2:a]asplit=5[a0][a1][a2][a3][a4];\
[p0]atrim=0.20:1.03,asetpts=PTS-STARTPTS,adelay=400|400[v0];\
[p1]atrim=1.50:2.37,asetpts=PTS-STARTPTS,adelay=4200|4200[v1];\
[p2]atrim=3.03:4.78,asetpts=PTS-STARTPTS,adelay=13000|13000[v2];\
[p3]atrim=5.43:6.00,asetpts=PTS-STARTPTS,adelay=24000|24000[v3];\
[p4]atrim=6.78:8.17,asetpts=PTS-STARTPTS,adelay=35000|35000[v4];\
[p5]atrim=8.73:11.21,asetpts=PTS-STARTPTS,adelay=44000|44000[v5];\
[a0]atrim=0.03:1.50,asetpts=PTS-STARTPTS,adelay=2200|2200[v6];\
[a1]atrim=1.63:2.43,asetpts=PTS-STARTPTS,adelay=8000|8000[v7];\
[a2]atrim=2.68:3.53,asetpts=PTS-STARTPTS,adelay=18000|18000[v8];\
[a3]atrim=3.78:4.78,asetpts=PTS-STARTPTS,adelay=29000|29000[v9];\
[a4]atrim=5.03:5.90,asetpts=PTS-STARTPTS,adelay=38000|38000[v10];\
[v0][v1][v2][v3][v4][v5][v6][v7][v8][v9][v10]amix=inputs=11:normalize=0,apad=whole_dur=52,volume=1.4,asplit=2[voice][vkey];\
[0:a]apad=whole_dur=52[base];\
[base][vkey]sidechaincompress=threshold=0.02:ratio=8:attack=20:release=350[ducked];\
[ducked][voice]amix=inputs=2:normalize=0,alimiter=limit=0.95,loudnorm=I=-16:TP=-1.5:LRA=11,volume=1.4dB,alimiter=limit=0.95[a]" \
 -map 0:v -map "[a]" -c:v copy -c:a aac -b:a 160k -t 52 -movflags +faststart ep08-final.mp4
ffmpeg -y -v error -i ep08-final.mp4 -vf scale=720:1280 -c:v libx264 -crf 28 -preset medium -c:a aac -b:a 128k -movflags +faststart ep08-upload.mp4
ls -lh ep08-final.mp4 ep08-upload.mp4
