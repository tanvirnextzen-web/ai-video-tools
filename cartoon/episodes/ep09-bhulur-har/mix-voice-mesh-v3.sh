#!/bin/bash
set -e; cd "$(dirname "$0")"
P=$HOME/workspace/browser_downloads/sess-1510040920/browser-download-20261220T062637.717400893Z-4-Generated_Audio_December_20__2026_-_12_26PM.wav
A=$HOME/workspace/browser_downloads/sess-1510040920/browser-download-20261220T062903.721272865Z-6-Generated_Audio_December_20__2026_-_12_29PM.wav
# Silence split verified: Zephyr 0-1.49/1.90-2.64/3.17-3.88/4.71-6.09/6.86-8.97 (5 lines)
# Puck 0-1.24/1.55-2.79/3.11-4.63/4.98-6.52 (4 lines)
# Placed storyboard: P 3.8/8.5/14/42/47.3  A 6.5/10.5/38.5/44.5
ffmpeg -y -v error -i video-only-mesh-v3.mp4 -i ep09.mp4 -i "$P" -i "$A" -filter_complex "\
[2:a]asplit=5[p0][p1][p2][p3][p4];[3:a]asplit=4[a0][a1][a2][a3];\
[p0]atrim=0:1.49,asetpts=PTS-STARTPTS,adelay=3800|3800[v0];\
[p1]atrim=1.90:2.64,asetpts=PTS-STARTPTS,adelay=8500|8500[v1];\
[p2]atrim=3.17:3.88,asetpts=PTS-STARTPTS,adelay=14000|14000[v2];\
[p3]atrim=4.71:6.09,asetpts=PTS-STARTPTS,adelay=42000|42000[v3];\
[p4]atrim=6.86:8.97,asetpts=PTS-STARTPTS,adelay=47300|47300[v4];\
[a0]atrim=0:1.24,asetpts=PTS-STARTPTS,adelay=6500|6500[v5];\
[a1]atrim=1.55:2.79,asetpts=PTS-STARTPTS,adelay=10500|10500[v6];\
[a2]atrim=3.11:4.63,asetpts=PTS-STARTPTS,adelay=38500|38500[v7];\
[a3]atrim=4.98:6.52,asetpts=PTS-STARTPTS,adelay=44500|44500[v8];\
[v0][v1][v2][v3][v4][v5][v6][v7][v8]amix=inputs=9:normalize=0,apad=whole_dur=52,volume=1.4,asplit=2[voice][vkey];\
[1:a]apad=whole_dur=52[base];\
[base][vkey]sidechaincompress=threshold=0.02:ratio=8:attack=20:release=350[ducked];\
[ducked][voice]amix=inputs=2:normalize=0,alimiter=limit=0.95,loudnorm=I=-16:TP=-1.5:LRA=11,alimiter=limit=0.84,volume=-2dB[a]" \
 -map 0:v -map "[a]" -c:v copy -c:a aac -b:a 160k -t 52 -movflags +faststart ep09-mesh-v3-final.mp4
ffmpeg -y -v error -i ep09-mesh-v3-final.mp4 -vf scale=720:1280 -c:v libx264 -crf 28 -preset medium -c:a aac -b:a 128k -movflags +faststart ep09-mesh-v3-upload.mp4
ls -lh ep09-mesh-v3-final.mp4 ep09-mesh-v3-upload.mp4
