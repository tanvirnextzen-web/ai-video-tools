#!/bin/bash
# Ep05 v2 audio: BGM + SFX only (voice pending AI Studio). Run after render_ep05_v2.py
# v1 mix reused + footsteps (entries), spring (hops), gasp (bonks), zip (flight).
set -e; cd "$(dirname "$0")"; S=../../assets-library/sfx
ffmpeg -y -v error -i video-only-v2.mp4 \
 -stream_loop -1 -i $S/bgm-happy-ukulele-loop.wav -i $S/birds-chirp.wav \
 -i $S/whoosh.wav -i $S/pop.wav -i $S/whoosh.wav -i $S/boing.wav -i $S/whoosh.wav \
 -i $S/bonk.wav -i $S/slide-whistle.wav -i $S/whoosh.wav -i $S/boing.wav -i $S/boing.wav \
 -i $S/boing.wav -i $S/munch.wav -i $S/pop.wav -i $S/bell.wav \
 -i $S/footsteps.wav -i $S/spring.wav -i $S/spring.wav -i $S/gasp.wav -i $S/zip.wav \
 -filter_complex "[1:a]atrim=0:54,volume=0.30,afade=t=in:d=1,afade=t=out:st=51.5:d=2.5[bgm];[2:a]atrim=0:9,volume=0.10,afade=t=out:st=7:d=2[birds];[3:a]adelay=300|300,volume=0.9[s1];[4:a]adelay=3100|3100,volume=1.2[s2];[5:a]adelay=14600|14600,volume=1.0[s3];[6:a]atrim=0:0.9,adelay=16600|16600,volume=0.9[s4];[7:a]adelay=22700|22700,volume=1.1[s5];[8:a]adelay=26600|26600,volume=1.3[s6];[9:a]adelay=33000|33000,volume=0.9[s7];[10:a]adelay=36500|36500,volume=1.0[s8];[11:a]atrim=0:0.55,adelay=38900|38900,volume=1.1[s9];[12:a]atrim=0:0.55,adelay=39450|39450,volume=1.1[s10];[13:a]atrim=0:0.55,adelay=40000|40000,volume=1.1[s11];[14:a]adelay=44400|44400,volume=1.0[s12];[15:a]adelay=49000|49000,volume=1.2[s13];[16:a]atrim=0:1.6,adelay=51600|51600,volume=0.8[s14];[17:a]atrim=0:1.9,adelay=3050|3050,volume=0.55[s15];[18:a]atrim=0:0.7,adelay=6750|6750,volume=0.8[s16];[19:a]atrim=0:0.7,adelay=11500|11500,volume=0.85[s17];[20:a]atrim=0:0.8,adelay=38850|38850,volume=0.9[s18];[21:a]atrim=0:1.4,adelay=33100|33100,volume=0.7[s19];[bgm][birds][s1][s2][s3][s4][s5][s6][s7][s8][s9][s10][s11][s12][s13][s14][s15][s16][s17][s18][s19]amix=inputs=21:normalize=0,alimiter=limit=0.95,loudnorm=I=-16:TP=-1.5:LRA=11[a]" \
 -map 0:v -map "[a]" -c:v copy -c:a aac -b:a 160k -t 54 -movflags +faststart ep05-gaye-phu-v2.mp4
echo "ep05-gaye-phu-v2.mp4 done"
