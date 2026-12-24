"""The pilot's sound and subtitles (step 2): voices + SFX + BGM -> one mix at -14 LUFS (true peak under
-1 dBFS), one Bangla subtitle per line, muxed onto the rendered picture.

    python mix_pilot.py [picture.mp4] [out.mp4]
        default: ../../../.scratch/pilot/pilot.mp4 -> ../../../.scratch/pilot/pilot-final.mp4

- Voices: each line's part of its wav (voice-timeline.json), brought to one loudness (its stored gain),
  at its `say` in pilot.scene.json.
- SFX, timed from the scene: a whoosh as each spoon leaves the counter, a ding as it lands, a pop
  when Arif's fist closes on the spoon, a slide whistle when it slips out.
- BGM: assets-library/sfx/bgm-happy-ukulele-loop.wav, low and ducked under the voices.
- Loudness: two-pass loudnorm to -14 LUFS integrated, -1.5 dBTP.
- Subtitles: an .ass file burned in by ffmpeg's libass with complex (HarfBuzz) shaping, one per line, on
  screen for exactly the line's speech. (resvg, the engine's rasterizer, and PIL without raqm both
  break Bangla: vowel signs out of order, conjuncts unformed.)
"""
import json, re, subprocess, sys
from pathlib import Path

D = Path(__file__).resolve().parent
ROOT = D.parents[1]
SFX = ROOT / "assets-library/sfx"
WORK = D.parents[2] / ".scratch/pilot"
SR = 48000
FONT = "Nirmala UI"     # Windows; Noto Sans Bengali on Linux


def run(cmd, **kw):
    r = subprocess.run(cmd, capture_output=True, text=True, errors="replace", **kw)
    if r.returncode:
        raise RuntimeError(f"{cmd[0]} failed:\n{r.stderr[-3000:]}")
    return r


def events(scene):
    tr, script = scene["tracks"], scene["script"]
    ev = []
    for i in range(1, 6):
        ys = tr.get(f"props.spoon{i}.y")
        if not ys:
            continue
        rest = ys[0][1]
        leave = next(k[0] for k in ys[1:] if k[1] != rest)          # the first key off the counter
        prev = [k for k in ys if k[0] < leave][-1][0]
        ev.append(("whoosh.wav", prev + 0.02, 0.38, 0.32))
        if i < 5:
            ev.append(("ding.wav", ys[-1][0], 0.75, 0.55))
    for a in script:
        if a["action"] == "grab":
            ev.append(("pop.wav", a["at"], 0.14, 0.7))
        if a["action"] == "release":
            ev.append(("slide-whistle.wav", a["at"], 0.64, 0.4))
    return sorted(ev, key=lambda e: e[1])


def mix(scene, out_wav):
    tl = {l["text"]: l for l in json.loads((D / "voice-timeline.json").read_text(encoding="utf-8"))["lines"]}
    says = [a for a in scene["script"] if a["action"] == "say"]
    dur = scene["duration"]
    cmd, fc, labels, k = ["ffmpeg", "-y", "-v", "error"], "", [], 0
    voice_labels = []
    for a in says:
        v = tl[a["text"]]
        cmd += ["-i", str(D / v["file"])]
        ms = int(round(a["at"] * 1000))
        fc += (f"[{k}:a]aresample={SR},aformat=channel_layouts=mono,atrim={v['src_start']}:{v['src_end']},"
               f"asetpts=PTS-STARTPTS,volume={v['gain_db']}dB,afade=t=in:d=0.01,afade=t=out:st={max(0, v['dur'] - 0.03):.3f}:d=0.03,"
               f"adelay={ms}|{ms}[v{k}];")
        voice_labels.append(f"[v{k}]"); k += 1
    fc += "".join(voice_labels) + f"amix=inputs={len(voice_labels)}:normalize=0,apad=whole_dur={dur}[vox];"
    fc += "[vox]asplit=2[voxm][voxk];"
    sfx_labels = []
    for f, at, d, vol in events(scene):
        cmd += ["-i", str(SFX / f)]
        ms = int(round(at * 1000))
        fc += (f"[{k}:a]aresample={SR},aformat=channel_layouts=mono,atrim=0:{d},asetpts=PTS-STARTPTS,volume={vol},"
               f"adelay={ms}|{ms}[s{k}];")
        sfx_labels.append(f"[s{k}]"); k += 1
    fc += "".join(sfx_labels) + f"amix=inputs={len(sfx_labels)}:normalize=0[sfx];"
    cmd += ["-stream_loop", "-1", "-i", str(SFX / "bgm-happy-ukulele-loop.wav")]
    fc += (f"[{k}:a]aresample={SR},aformat=channel_layouts=mono,atrim=0:{dur},asetpts=PTS-STARTPTS,volume=0.16,"
           f"afade=t=in:d=0.6,afade=t=out:st={dur - 0.8}:d=0.8[bgm];"
           f"[bgm][voxk]sidechaincompress=threshold=0.02:ratio=5:attack=15:release=350[duck];"
           f"[voxm][sfx][duck]amix=inputs=3:normalize=0,atrim=0:{dur}[pre]")
    pre = WORK / "pilot-premix.wav"
    run(cmd + ["-filter_complex", fc, "-map", "[pre]", "-ar", str(SR), "-ac", "1", str(pre)])
    # two-pass loudness normalisation
    m = run(["ffmpeg", "-hide_banner", "-i", str(pre), "-af", "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json",
             "-f", "null", "-"]).stderr
    j = json.loads(m[m.rindex("{"):m.rindex("}") + 1])
    af = (f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={j['input_i']}:measured_TP={j['input_tp']}:"
          f"measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true")
    run(["ffmpeg", "-y", "-v", "error", "-i", str(pre), "-af", af, "-ar", str(SR), "-ac", "2", str(out_wav)])
    return len(voice_labels), len(sfx_labels)


ASS_HEAD = """[Script Info]
ScriptType: v4.00+
PlayResX: {w}
PlayResY: {h}
WrapStyle: 2

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Sub,{font},42,&H00E0F7FF,&H00FFFFFF,&H000A121A,&H96000000,-1,0,0,0,100,100,0,0,1,4,1.5,2,60,60,30,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""


def _ts(t):
    cs = int(round(t * 100))
    return f"{cs // 360000}:{cs // 6000 % 60:02d}:{cs // 100 % 60:02d}.{cs % 100:02d}"


def subtitles(scene, path):
    """One subtitle per line, on screen for exactly the line's speech."""
    says = sorted((a for a in scene["script"] if a["action"] == "say"), key=lambda a: a["at"])
    body = "".join(f"Dialogue: 0,{_ts(a['at'])},{_ts(a['at'] + a['duration'])},Sub,,0,0,0,,{a['text']}\n" for a in says)
    path.write_text(ASS_HEAD.format(w=scene["width"], h=scene["height"], font=FONT) + body, encoding="utf-8")
    return len(says)


def main(argv):
    pic = Path(argv[0]) if argv else WORK / "pilot.mp4"
    out = Path(argv[1]) if len(argv) > 1 else WORK / "pilot-final.mp4"
    WORK.mkdir(parents=True, exist_ok=True)
    scene = json.loads((D / "pilot.scene.json").read_text(encoding="utf-8"))
    wav = WORK / "pilot-mix.wav"
    nv, ns = mix(scene, wav)
    ns_sub = subtitles(scene, WORK / "pilot.ass")
    # libass shapes the Bangla with HarfBuzz only with complex shaping (the `ass` filter's option);
    # run in WORK so the .ass path needs no escaping
    run(["ffmpeg", "-y", "-v", "error", "-i", str(pic.resolve()), "-i", str(wav.resolve()),
         "-vf", "ass=pilot.ass:shaping=complex", "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-crf", "18",
         "-preset", "medium", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-t", str(scene["duration"]),
         str(out.resolve())], cwd=str(WORK))
    print(f"wrote {out}: {nv} voice lines, {ns} sfx, BGM ducked, {ns_sub} subtitles")


if __name__ == "__main__":
    main(sys.argv[1:])
