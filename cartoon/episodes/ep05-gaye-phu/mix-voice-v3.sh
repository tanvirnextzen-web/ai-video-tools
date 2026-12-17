#!/bin/bash
# Ep05 final: Zephyr(Puchu)+Puck(Arif) lines split by silence, placed at LINES timings,
# SFX/BGM (v2 audio) ducked under voice via sidechain, loudnorm -16.
set -e; cd "$(dirname "$0")"
P=$HOME/workspace/browser_downloads/sess-1362096149/browser-download-20261217T164429.879913560Z-3-Generated_Audio_December_17__2026_-_10_44PM.wav
A=$HOME/workspace/browser_downloads/sess-1362096149/browser-download-20261217T164914.340494279Z-4-Generated_Audio_December_17__2026_-_10_49PM.wav
# segments src_start:src_end -> delay_ms (LINES start)
# Puchu: .22-1.16@400 1.45-2.52@3400 2.89-4.54@6700 4.94-6.02@11400 6.46-7.69@27600 8.06-8.94@46200 9.46-11.80@49600
# Arif: 0-1.36@5100 1.90-3.45@8600 3.67-4.74@18600 5.15-6.03@44300 6.22-7.05@48000
ffmpeg -y -v error -i video-only-v3.mp4 -i ep05-gaye-phu-v2.mp4 -i "$P" -i "$A" -filter_complex "\
[2:a]asplit=7[p0][p1][p2][p3][p4][p5][p6];[3:a]asplit=5[a0][a1][a2][a3][a4];\
[p0]atrim=0.22:1.16,asetpts=PTS-STARTPTS,adelay=400|400[v0];\
[p1]atrim=1.45:2.52,asetpts=PTS-STARTPTS,adelay=3400|3400[v1];\
[p2]atrim=2.89:4.54,asetpts=PTS-STARTPTS,adelay=6700|6700[v2];\
[p3]atrim=4.94:6.02,asetpts=PTS-STARTPTS,adelay=11400|11400[v3];\
[p4]atrim=6.46:7.69,asetpts=PTS-STARTPTS,adelay=27600|27600[v4];\
[p5]atrim=8.06:8.94,asetpts=PTS-STARTPTS,adelay=46200|46200[v5];\
[p6]atrim=9.46:11.80,asetpts=PTS-STARTPTS,adelay=49600|49600[v6];\
[a0]atrim=0:1.36,asetpts=PTS-STARTPTS,adelay=5100|5100[v7];\
[a1]atrim=1.90:3.45,asetpts=PTS-STARTPTS,adelay=8600|8600[v8];\
[a2]atrim=3.67:4.74,asetpts=PTS-STARTPTS,adelay=18600|18600[v9];\
[a3]atrim=5.15:6.03,asetpts=PTS-STARTPTS,adelay=44300|44300[v10];\
[a4]atrim=6.22:7.05,asetpts=PTS-STARTPTS,adelay=48000|48000[v11];\
[v0][v1][v2][v3][v4][v5][v6][v7][v8][v9][v10][v11]amix=inputs=12:normalize=0,apad=whole_dur=54,volume=1.4,asplit=2[voice][vkey];\
[1:a]apad=whole_dur=54[base];\
[base][vkey]sidechaincompress=threshold=0.02:ratio=8:attack=20:release=350[ducked];\
[ducked][voice]amix=inputs=2:normalize=0,alimiter=limit=0.95,loudnorm=I=-16:TP=-1.5:LRA=11[a]" \
 -map 0:v -map "[a]" -c:v copy -c:a aac -b:a 160k -t 54 -movflags +faststart ep05-gaye-phu-v3.mp4
echo done
