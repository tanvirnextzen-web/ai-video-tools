#!/usr/bin/env python3
"""Ep05 v3 — realistic remake: viseme lip-sync + acting layer over v2 scene.

720x1280 24fps 54s. Reuses render_ep05_v2 scene/props/ambient (fallback
untouched) and monkeypatches:
- paste_char: S2 mouth-kit overlay in sprite space (rotates/flips/scales
  with the pose), anchored per pose, ONLY the current speaker's mouth
  moves (viseme-timeline.json: Whisper word times + Bangla phoneme map +
  amplitude envelope). Baked mouth covered by a sampled skin/fur patch.
  Side-profile walk/run poses have no profile mouth kit -> baked mouth
  kept, listed as missing asset (not faked).
- Listener acting: blink on line onset, head-tilt/nod, weight shift;
  speaker: amplitude head-bob, pre-line inhale crouch (anticipation),
  post-line settle (follow-through), velocity lean w/ lag (secondary).
- Foot-plant dust on walk/run cycle plant frames (stride sync).
- camera_zoom: push-in + impact shake (landings/bonks), subtitle
  karaoke synced to Whisper word spans, extended to real voice end.
Outputs: video-only-v3.mp4, contact-v3.jpg, contact-v3-mouth.jpg
Audio: mix-voice-v3.sh (voice + ducked v2 SFX/BGM, loudnorm -16).
"""
import json, math, subprocess, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
import render_ep05_v2 as v2

OUT = Path(__file__).resolve().parent
W, H, FPS, DUR = v2.W, v2.H, v2.FPS, v2.DUR
TL = json.loads((OUT / "viseme-timeline.json").read_text())["lines"]

MOUTHS = {c: {s: v2.despill(v2.load(f"assets-library/mouths/{c}-s2-{s}.png"))
              for s in "ABCDEFGHX"} for c in ("arif", "puchu")}

# pose name -> (char, mouth cx frac, cy frac, mouth width frac, baked width frac)
ANCHORS = {
    "arif-idle":     ("arif", .500, .355, .190, .18),
    "arif-laughing": ("arif", .560, .395, .200, .19),
    "arif-shocked":  ("arif", .610, .395, .120, .07),
    "arif-confused": ("arif", .700, .465, .150, .12),
    "puchu-idle":    ("puchu", .405, .425, .155, .14),
    "puchu-happy":   ("puchu", .560, .415, .155, .14),
    "puchu-confused": ("puchu", .340, .460, .210, .20),
    "puchu-angry":   ("puchu", .390, .465, .175, .16),
    "puchu-wave":    ("puchu", .480, .450, .145, .13),
    "puchu-jump":    ("puchu", .730, .315, .080, .06),
    "puchu-sit":     ("puchu", .740, .415, .100, .08),
    # arif-walk-*/puchu-walk-*/puchu-run-*: side profile, NO kit -> None
}
POSE = {}
for name, img in v2.EXPR.items():
    POSE[id(img)] = name
POSE[id(v2.PUCHU_JUMP)] = "puchu-jump"
POSE[id(v2.PUCHU_SIT)] = "puchu-sit"
for i, img in enumerate(v2.ARIF_WALK):
    POSE[id(img)] = f"arif-walk-{i+1}"
for i, img in enumerate(v2.PUCHU_WALK):
    POSE[id(img)] = f"puchu-walk-{i+1}"
for i, img in enumerate(v2.PUCHU_RUN):
    POSE[id(img)] = f"puchu-run-{i+1}"
CHAR_OF = {n: ("arif" if n.startswith("arif") else "puchu") for n in POSE.values()}


def line_at(t):
    for ln in TL:
        if ln["start"] - 0.20 <= t <= ln["end"] + 0.30:
            return ln
    return None


def viseme_at(ln, t):
    if t < ln["start"]:
        return "A"                      # inhale / closed before line
    for a, b, v in ln["visemes"]:
        if a <= t < b:
            return v
        if t < a:
            return "A"                  # pause between words: mouth closes
    return "X"                          # rest smile after line


def amp_at(ln, t):
    k = int((t - ln["start"]) / ln["amp_hop"])
    return ln["amp"][k] if 0 <= k < len(ln["amp"]) else 0.0


_patch_cache = {}
def patch_color(img, name, mx, my):
    if name in _patch_cache:
        return _patch_cache[name]
    a = np.asarray(img).astype(int)
    dx = 0.09 if name.startswith("arif") else -0.09
    x = int((mx + dx) * img.width); y = max(2, int(my * img.height))
    px = a[max(0, y - 3):y + 3, max(0, x - 3):x + 3].reshape(-1, 4)
    px = px[px[:, 3] > 200]
    col = tuple(int(np.median(px[:, i])) for i in range(3)) if len(px) else (242, 177, 131)
    _patch_cache[name] = col
    return col


_state = {"prev": {}, "lean": {}, "plant": {}, "last_t": -1.0}
_orig_paste = v2.paste_char

def paste_char(frame, img, cx, bottom, h, rot=0.0, sx=1.0, sy=1.0, flip=False,
               blink=None, t=0.0, phase=0.0, idle=1.0, bob=0.0, alpha=1.0):
    if t < _state["last_t"] - 0.01:      # non-sequential call: reset lag state
        _state["prev"].clear(); _state["lean"].clear(); _state["plant"].clear()
    _state["last_t"] = max(_state["last_t"], t) if t >= _state["last_t"] - 0.01 else t
    name = POSE.get(id(img), "?")
    char = CHAR_OF.get(name)
    ln = line_at(t) if alpha >= 1.0 else None
    speaking = ln is not None and ln["speaker"] == char
    listening = ln is not None and not speaking and char is not None

    if alpha >= 1.0 and char:
        # velocity lean with lag (secondary follow-through proxy for tail/ear/hair)
        prev = _state["prev"].get(char)
        vx = (cx - prev[0]) / max(1e-3, t - prev[1]) if prev and t > prev[1] else 0.0
        lean = _state["lean"].get(char, 0.0)
        lean += (max(-6.0, min(6.0, -vx * 0.012)) - lean) * 0.18
        _state["lean"][char] = lean
        _state["prev"][char] = (cx, t)
        if abs(vx) > 40:
            rot += lean
    if speaking:
        a = amp_at(ln, t)
        bottom -= a * 5.0                       # head bob on stressed syllables
        sy *= 1 + a * 0.012
        if t < ln["start"]:                     # anticipation inhale crouch
            q = v2.seg(t, ln["start"] - 0.20, ln["start"])
            sy *= 1 - 0.035 * q; sx *= 1 + 0.02 * q
        elif t > ln["end"]:                     # follow-through settle
            q = v2.pulse(t, ln["end"], ln["end"] + 0.30)
            sy *= 1 - 0.025 * q; sx *= 1 + 0.015 * q
    if listening:
        rot += math.sin(t * 1.9 + phase) * 2.0 + 1.6   # head tilt toward speaker
        if ln["end"] - 0.05 <= t <= ln["end"] + 0.30:  # nod at line end
            rot += math.sin(v2.seg(t, ln["end"] - 0.05, ln["end"] + 0.30) * math.pi) * 3.0
        idle = max(idle, 0.85)                  # weight shift stays alive
        if blink is None and name in ("arif-idle", "puchu-idle") \
                and 0.22 <= t - ln["start"] < 0.40:
            blink = v2.BLINK[char]              # reaction blink on line onset

    # --- replicate v2 paste, with mouth composited in sprite space ---
    br = math.sin(t * 2.8 + phase)
    sy2 = sy * (1 + 0.016 * br * idle); sx2 = sx * (1 - 0.011 * br * idle)
    sway_x = math.sin(t * 1.7 + phase) * 5.0 * idle
    lag_rot = math.sin(t * 1.7 + phase - 0.7) * 1.7 * idle
    bob_y = math.sin(t * 2.6 + phase) * bob
    hh = h * sy2; ww = img.width * (h / img.height) * sx2
    im = v2.scaled(img, hh, ww).copy()
    if flip:
        im = im.transpose(Image.FLIP_LEFT_RIGHT)
    if blink is not None and ((t + phase) % 3.4 < 0.17 or listening):
        if (t + phase) % 3.4 < 0.17 or (ln and 0.22 <= t - ln["start"] < 0.40):
            bl = v2.scaled(blink, im.height, im.width)
            if flip:
                bl = bl.transpose(Image.FLIP_LEFT_RIGHT)
            im.alpha_composite(bl, (0, 0))
    if speaking and name in ANCHORS:
        _, mx, my, mw, baked = ANCHORS[name]
        if flip:
            mx = 1 - mx
        vis = viseme_at(ln, t)
        spr = MOUTHS[char][vis]
        mwid = max(8, int(mw * im.width * {"F": .78, "E": .82, "D": .92}.get(vis, 1.0)))
        mhei = max(4, int(mwid * spr.height / spr.width))
        cxp, cyp = mx * im.width, my * im.height
        d = ImageDraw.Draw(im, "RGBA")
        pw = max(mwid, baked * im.width) * 0.60
        ph = min(im.height * 0.045, max(mhei * 0.5, im.height * (0.04 if char == "puchu" else 0.028)))
        col = (242, 177, 131) if char == "arif" else (255, 243, 224)
        d.ellipse([cxp - pw, cyp - ph, cxp + pw, cyp + ph], fill=col + (238,))
        ms = spr.resize((mwid, mhei), Image.LANCZOS)
        if flip:
            ms = ms.transpose(Image.FLIP_LEFT_RIGHT)
        im.alpha_composite(ms, (int(cxp - mwid / 2), int(cyp - mhei / 2)))
    r = rot + lag_rot
    if abs(r) > 0.05:
        im = im.rotate(r, resample=Image.BICUBIC, expand=True)
    if alpha < 1.0:
        im = v2.ghost(im, alpha)
    frame.alpha_composite(im, (int(cx + sway_x - im.width / 2),
                               int(bottom + bob_y - im.height)))
    # foot-plant dust synced to cycle plant frames
    if alpha >= 1.0 and ("walk" in name or "run" in name):
        idx = int(name.rsplit("-", 1)[1])
        plant = idx in ((1, 5) if "arif" in name else (1, 3))
        if plant and _state["plant"].get(char) != (idx, round(t, 1)):
            _state["plant"][char] = (idx, round(t, 1))
            v2.dust(ImageDraw.Draw(frame, "RGBA"), cx, v2.GROUND, t, t - 0.02,
                    n=4, spread=70)
    return im.width

v2.paste_char = paste_char

IMPACTS = [7.55, 12.35, 16.5, 19.6, 26.6, 38.2, 39.32, 39.87, 40.42]
def camera_zoom(scene, t):
    for a, b in v2.BEATS:
        if a <= t < b:
            p = v2.ease_inout(v2.seg(t, a, b))
            zoom = v2.lerp(1.0, 1.085, p)
            shx = shy = 0.0
            for t0 in IMPACTS:                  # decaying impact shake
                lt = t - t0
                if 0 <= lt < 0.45:
                    amp = 7.0 * (1 - lt / 0.45)
                    shx += math.sin(lt * 55) * amp
                    shy += math.cos(lt * 47) * amp * 0.7
            cw, ch = W / zoom, H / zoom
            cx = W / 2 + math.sin(t * .8) * 5 + shx
            cy = H * .52 + math.cos(t * .63) * 5 + shy
            box = (int(cx - cw / 2), int(cy - ch / 2),
                   int(cx + cw / 2), int(cy + ch / 2))
            return scene.crop(box).resize((W, H), Image.BILINEAR)
    return scene

v2.camera_zoom = camera_zoom

WHO = {"puchu": "পুচু", "arif": "আরিফ"}
def subtitle(d, t):
    for ln in TL:
        if ln["start"] <= t <= ln["end"] + 0.25:
            who, text = WHO[ln["speaker"]], ln["script"]
            words = text.split(); f = v2.font(46)
            lines, cur = [], ""
            for w_ in words:
                trial = (cur + " " + w_).strip()
                if d.textlength(trial, font=f) > 600 and cur:
                    lines.append(cur); cur = w_
                else:
                    cur = trial
            lines.append(cur)
            active = 0
            for i, wd in enumerate(ln["words"]):
                if t >= wd["a"]:
                    active = i
            lh, pad = 62, 26
            box_h = lh * len(lines) + pad
            pop = v2.back_out(v2.seg(t, ln["start"], ln["start"] + 0.3))
            y1 = 1218 + (1 - pop) * 46; y0 = y1 - box_h
            d.rounded_rectangle([36, y0, W - 36, y1], 34, fill=(255, 252, 244, 242),
                                outline=(110, 66, 28, 255), width=5)
            chip = (238, 122, 26) if who == "পুচু" else (16, 138, 140)
            d.rounded_rectangle([56, y0 - 30, 56 + d.textlength(who, font=v2.font(34)) + 36, y0 + 16],
                                20, fill=chip + (255,))
            d.text((74, y0 - 26), who, font=v2.font(34), fill=(255, 255, 255, 255))
            wi = 0
            for li, line in enumerate(lines):
                lw = [d.textlength(w_ + " ", font=f) for w_ in line.split()]
                x = (W - sum(lw)) / 2 + 8
                for w_, ww in zip(line.split(), lw):
                    col = (232, 140, 0, 255) if wi == active else (52, 34, 18, 255)
                    if wi == active:
                        d.rounded_rectangle([x - 6, y0 + 12 + li * lh, x + ww - 8,
                                             y0 + 12 + li * lh + 56], 14, fill=(255, 224, 92, 255))
                    d.text((x, y0 + 14 + li * lh), w_, font=f, fill=col)
                    x += ww; wi += 1
            return

v2.subtitle = subtitle
frame_at = v2.frame_at

CONTACT_TIMES = v2.CONTACT_TIMES
def contact_sheet():
    cols, rows, tw, th = 4, 4, 270, 480
    sheet = Image.new("RGB", (cols * tw, rows * (th + 26)), (24, 24, 24))
    d = ImageDraw.Draw(sheet)
    for i, tt in enumerate(CONTACT_TIMES):
        im = frame_at(tt).resize((tw, th), Image.LANCZOS)
        x, y = (i % cols) * tw, (i // cols) * (th + 26)
        sheet.paste(im, (x, y + 26)); d.text((x + 8, y + 5), f"t={tt}s", fill=(255, 255, 120))
    sheet.save(OUT / "contact-v3.jpg", quality=88)

# face crops at speaking moments: (t, crop box) around speaker head
MOUTH_SHOTS = [
    (0.9, (170, 330, 520, 680)),    # puchu jump hook ফুঁ
    (4.6, (60, 640, 420, 1000)),    # puchu sit/idle
    (5.6, (360, 560, 700, 920)),    # arif confused
    (7.0, (60, 560, 420, 920)),     # puchu hop
    (9.6, (330, 540, 690, 900)),    # arif laughing/idle
    (12.0, (60, 540, 420, 900)),    # puchu happy idea
    (19.2, (380, 540, 720, 900)),   # arif idle
    (28.4, (330, 560, 690, 920)),   # puchu basket confused
    (45.0, (140, 520, 500, 880)),   # arif idle chewing line
    (46.6, (380, 300, 720, 660)),   # puchu upside-down
    (48.5, (140, 520, 500, 880)),   # arif laughing
    (50.4, (380, 300, 720, 660)),   # puchu upside-down happy
]
def mouth_sheet():
    cols, tw, th = 4, 350, 350
    rows = (len(MOUTH_SHOTS) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * tw, rows * (th + 26)), (24, 24, 24))
    d = ImageDraw.Draw(sheet)
    for i, (tt, box) in enumerate(MOUTH_SHOTS):
        im = frame_at(tt).crop(box).resize((tw, th), Image.LANCZOS)
        x, y = (i % cols) * tw, (i // cols) * (th + 26)
        ln = line_at(tt)
        vis = viseme_at(ln, tt) if ln else "-"
        sheet.paste(im, (x, y + 26))
        d.text((x + 8, y + 5), f"t={tt}s viseme={vis}", fill=(255, 255, 120))
    sheet.save(OUT / "contact-v3-mouth.jpg", quality=90)

def main():
    if "--contact" in sys.argv:
        contact_sheet(); mouth_sheet(); print("contact-v3 ok"); return
    if "--still" in sys.argv:
        tt = float(sys.argv[sys.argv.index("--still") + 1])
        frame_at(tt).save(OUT / f"still-v3-{tt}.png"); print("still", tt); return
    contact_sheet(); mouth_sheet()
    cmd = ["ffmpeg", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
           "-r", str(FPS), "-i", "-", "-an", "-c:v", "libx264", "-pix_fmt", "yuv420p",
           "-crf", "19", "-preset", "medium", str(OUT / "video-only-v3.mp4")]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=subprocess.DEVNULL)
    for i in range(int(DUR * FPS)):
        proc.stdin.write(frame_at(i / FPS).tobytes())
        if i % 240 == 0:
            print(f"frame {i}", flush=True)
    proc.stdin.close(); proc.wait()
    print("video-only-v3 rc", proc.returncode)

if __name__ == "__main__":
    main()
