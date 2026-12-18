#!/usr/bin/env python3
"""Ep05 v4 — proof-v4 system scaled to full 54s + Ricks-Clips lessons.

720x1280 24fps 54s. Upgrades over v3 (Gemini 27/100; proof shot 66/100):
- Voice-first sync: speech onset/offset measured from each line's amplitude
  envelope (silence-trimmed bounds); subtitles show only during actual
  speech, visemes from audio timeline, hard প/ব/ম closures held >=0.10s.
- Mouthless bases: baked mouth harmonic-inpainted ONCE per pose (no ellipse
  patch, no black ring); S2 viseme kit feathered, speaker mouth 34% of face
  width (hard cap 40%), listener rest mouth 28% — readable at full frame.
- Acting: listener tilt/shoulder-dip/weight-shift/reaction-blinks/end nod,
  speaker amp head-bob + inhale crouch + settle, breathing up, shear-lag
  secondary (tail/ear proxy), eyelid blink motion (fade+scale, not swap).
- 2.5D camera: keyframed push-in/zoom toward dialogue, wide on action,
  pan follow on flight, impact shake; FG grass/leaves = near plane,
  branch/props mid, BG far (scene cam pan) -> depth separation.
- Prop state: branch mango source removed once mangoes drop (38.9s).
Outputs: video-only-v4.mp4, contact-v4.jpg, contact-v4-mouth.jpg
Audio: mix-voice-v4.sh. Not posted.
"""
import copy, json, math, subprocess, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import render_ep05_v2 as v2

OUT = Path(__file__).resolve().parent
W, H, FPS, DUR = v2.W, v2.H, v2.FPS, v2.DUR
TL = copy.deepcopy(json.loads((OUT / "viseme-timeline.json").read_text())["lines"])

# voice-first: silence-trim bounds from amplitude envelope + hard closures
for ln in TL:
    amp = ln["amp"]
    on = next((i for i, a in enumerate(amp) if a > 0.08), 0)
    off = len(amp) - next((i for i, a in enumerate(reversed(amp)) if a > 0.08), 0)
    ln["speech_start"] = ln["start"] + on * ln["amp_hop"]
    ln["speech_end"] = ln["start"] + off * ln["amp_hop"]
    vs = ln["visemes"]
    for i, (a, b, v) in enumerate(vs):
        if v == "A" and b - a < 0.10 and i + 1 < len(vs):
            need = 0.10 - (b - a)
            vs[i][1] = b + need; vs[i + 1][0] = b + need

MOUTHS = {c: {s: v2.despill(v2.load(f"assets-library/mouths/{c}-s2-{s}.png"))
              for s in "ABCDEFGHX"} for c in ("arif", "puchu")}

# pose -> (char, mouth cx, cy, mouth width frac, baked width frac, face frac)
ANCHORS = {
    "arif-idle":     ("arif", .500, .355, .190, .18, .62),
    "arif-laughing": ("arif", .560, .395, .200, .19, .55),
    "arif-shocked":  ("arif", .610, .395, .120, .07, .50),
    "arif-confused": ("arif", .700, .465, .150, .12, .45),
    "puchu-idle":    ("puchu", .405, .425, .155, .14, .73),
    "puchu-happy":   ("puchu", .560, .415, .155, .14, .62),
    "puchu-confused": ("puchu", .340, .460, .210, .20, .55),
    "puchu-angry":   ("puchu", .390, .465, .175, .16, .55),
    "puchu-wave":    ("puchu", .480, .450, .145, .13, .35),
    "puchu-jump":    ("puchu", .730, .315, .080, .06, .30),
    "puchu-sit":     ("puchu", .740, .415, .100, .08, .35),
}
MOUTH_FACE = 0.34   # speaker mouth / face width (cap 0.40)
REST_FACE = 0.28    # listener rest mouth / face width

def mouthless(name, img):
    """Harmonic inpaint of baked mouth (proof v3 fix: no patch, no ring)."""
    char, mx, my, mw, baked, _ = ANCHORS[name]
    cx, cy = mx * img.width, my * img.height
    pw = baked * img.width * 0.72
    ph = img.height * (0.036 if char == "arif" else 0.052)
    x0 = max(0, int(cx - pw * 1.5)); x1 = min(img.width, int(cx + pw * 1.5) + 1)
    y0 = max(0, int(cy - ph * 1.6)); y1 = min(img.height, int(cy + ph * 1.6) + 1)
    arr = np.asarray(img).astype(float).copy()
    crop = arr[y0:y1, x0:x1, :3].copy()
    yy, xx = np.mgrid[y0:y1, x0:x1]
    mask = ((xx - cx) / pw) ** 2 + ((yy - cy) / ph) ** 2 < 1.0
    u, w_ = (xx - cx) / pw, (yy - cy) / ph
    rr = u * u + w_ * w_
    lum = crop.mean(axis=2)
    ring = (rr > 1.3) & (rr < 3.0) & (arr[y0:y1, x0:x1, 3] > 200) & (lum > 150)
    if ring.sum() < 30:
        return img
    design = np.stack([np.ones_like(u), u, w_, u * u, w_ * w_, u * w_], axis=-1)
    coef, *_ = np.linalg.lstsq(design[ring], crop[ring], rcond=None)
    crop[mask] = np.clip(design @ coef, 0, 255)[mask]
    for _ in range(700):
        avg = 0.25 * (np.roll(crop, 1, 0) + np.roll(crop, -1, 0) +
                      np.roll(crop, 1, 1) + np.roll(crop, -1, 1))
        crop[mask] = avg[mask]
    arr[y0:y1, x0:x1, :3] = np.where(mask[..., None], crop, arr[y0:y1, x0:x1, :3])
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGBA")

# mouthless pose bases replace v2 sprites (same objects -> scene uses them)
POSE = {}
for name in list(v2.EXPR):
    if name in ANCHORS:
        v2.EXPR[name] = mouthless(name, v2.EXPR[name])
    POSE[id(v2.EXPR[name])] = name
v2.PUCHU_JUMP = mouthless("puchu-jump", v2.PUCHU_JUMP)
v2.PUCHU_SIT = mouthless("puchu-sit", v2.PUCHU_SIT)
POSE[id(v2.PUCHU_JUMP)] = "puchu-jump"
POSE[id(v2.PUCHU_SIT)] = "puchu-sit"
for i, img in enumerate(v2.ARIF_WALK):
    POSE[id(img)] = f"arif-walk-{i+1}"
for i, img in enumerate(v2.PUCHU_WALK):
    POSE[id(img)] = f"puchu-walk-{i+1}"
for i, img in enumerate(v2.PUCHU_RUN):
    POSE[id(img)] = f"puchu-run-{i+1}"
CHAR_OF = {n: ("arif" if n.startswith("arif") else "puchu") for n in POSE.values()}

# puchu blink eyelids recolored/shifted (proof fix)
_b = np.asarray(v2.BLINK["puchu"]).copy()
_m = (_b[..., 0] > 200) & (_b[..., 1] > 160) & (_b[..., 2] < 170) & (_b[..., 3] > 0)
_b[_m] = (246, 170, 95, 255)
_lid = Image.fromarray(_b, "RGBA").crop((124, 155, 254, 204))
BLINK_FIX = {"puchu": (_lid, 50, 156, 196, 64),
             "arif": (v2.BLINK["arif"], 0, 0, 297, 697)}

def line_at(t):
    for ln in TL:
        if ln["start"] - 0.20 <= t <= ln["end"] + 0.30:
            return ln
    return None

def viseme_at(ln, t):
    if t < ln["start"]:
        return "A"
    for a, b, v in ln["visemes"]:
        if a <= t < b:
            return v
        if t < a:
            return "A"
    return "X"

def amp_at(ln, t):
    k = int((t - ln["start"]) / ln["amp_hop"])
    return ln["amp"][k] if 0 <= k < len(ln["amp"]) else 0.0

def blink_amt(t, phase, ln, listening):
    ph = (t + phase) % 3.4
    amt = math.sin(min(1.0, ph / 0.20) * math.pi) if ph < 0.20 else 0.0
    if listening and ln:
        for a in (ln["start"] + 0.18, ln["start"] + 0.85):
            if a <= t < a + 0.16:
                amt = max(amt, math.sin((t - a) / 0.16 * math.pi))
    return amt

_state = {"prev": {}, "lean": {}, "plant": {}, "last_t": -1.0, "t": 0.0}

def paste_char(frame, img, cx, bottom, h, rot=0.0, sx=1.0, sy=1.0, flip=False,
               blink=None, t=0.0, phase=0.0, idle=1.0, bob=0.0, alpha=1.0):
    if t < _state["last_t"] - 0.01:
        _state["prev"].clear(); _state["lean"].clear(); _state["plant"].clear()
    _state["last_t"] = max(_state["last_t"], t) if t >= _state["last_t"] - 0.01 else t
    name = POSE.get(id(img), "?")
    char = CHAR_OF.get(name)
    ln = line_at(t) if alpha >= 1.0 else None
    speaking = ln is not None and ln["speaker"] == char
    listening = ln is not None and not speaking and char is not None

    if alpha >= 1.0 and char:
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
        bottom -= a * 7.0
        sy *= 1 + a * 0.016
        if t < ln["start"]:
            q = v2.seg(t, ln["start"] - 0.20, ln["start"])
            sy *= 1 - 0.045 * q; sx *= 1 + 0.028 * q
        elif t > ln["end"]:
            q = v2.pulse(t, ln["end"], ln["end"] + 0.32)
            sy *= 1 - 0.032 * q; sx *= 1 + 0.02 * q
    if listening:
        rot += (4.6 if char == "arif" else -4.0) + math.sin(t * 1.9 + phase) * 2.4
        dip = v2.pulse(t, ln["start"], ln["start"] + 0.45)
        sy *= 1 - 0.034 * dip; sx *= 1 + 0.022 * dip
        cx += math.sin(t * 0.9 + phase) * 10.0
        idle = max(idle, 0.9)
        if ln["end"] - 0.05 <= t <= ln["end"] + 0.32:
            rot += math.sin(v2.seg(t, ln["end"] - 0.05, ln["end"] + 0.32) * math.pi) * 5.2

    br = math.sin(t * 2.8 + phase)
    sy2 = sy * (1 + 0.023 * br * idle); sx2 = sx * (1 - 0.015 * br * idle)
    sway_x = math.sin(t * 1.7 + phase) * 5.5 * idle
    lag_rot = math.sin(t * 1.7 + phase - 0.8) * 1.5 * idle
    bob_y = math.sin(t * 2.6 + phase) * bob
    hh = h * sy2; ww = img.width * (h / img.height) * sx2
    im = v2.scaled(img, hh, ww).copy()
    if flip:
        im = im.transpose(Image.FLIP_LEFT_RIGHT)
    # eyelid blink motion on idle poses (fade+scale)
    if name in ("arif-idle", "puchu-idle") and alpha >= 1.0:
        bamt = blink_amt(t, phase, ln, listening)
        if bamt > 0.03:
            bimg, bx, by, bw, bh = BLINK_FIX[char]
            lid = bimg.resize((max(2, int(bw * im.width / img.width)),
                               max(2, int(bh * im.height / img.height * (0.35 + 0.65 * bamt)))),
                              Image.LANCZOS)
            lid.putalpha(lid.getchannel("A").point(lambda v: int(v * min(1.0, bamt * 1.15))))
            if flip:
                lid = lid.transpose(Image.FLIP_LEFT_RIGHT)
                bx = img.width - bx - bw
            im.alpha_composite(lid, (int(bx * im.width / img.width),
                                     int(by * im.height / img.height)))
    # mouth on mouthless base: speaker viseme / listener rest, scale eases
    if name in ANCHORS and alpha >= 1.0:
        _, mx, my, mw, baked, face_frac = ANCHORS[name]
        if flip:
            mx = 1 - mx
        face_w = face_frac * im.width
        if speaking:
            vis = viseme_at(ln, t)
            ease = min(v2.seg(t, ln["start"] - 0.13, ln["start"]),
                       1 - v2.seg(t, ln["end"], ln["end"] + 0.13))
            frac = v2.lerp(REST_FACE, MOUTH_FACE, max(0.0, ease))
        else:
            vis, frac = "X", REST_FACE
        spr = MOUTHS[char][vis]
        mwid = max(8, int(min(frac, 0.40) * face_w *
                          {"F": .80, "E": .84, "D": .94, "A": .92}.get(vis, 1.0)))
        mhei = max(4, int(mwid * spr.height / spr.width))
        ms = spr.resize((mwid, mhei), Image.LANCZOS)
        ms.putalpha(ms.getchannel("A").filter(ImageFilter.GaussianBlur(1.1)))
        if flip:
            ms = ms.transpose(Image.FLIP_LEFT_RIGHT)
        im.alpha_composite(ms, (int(mx * im.width - mwid / 2),
                                int(my * im.height - mhei / 2)))
    # shear-lag secondary (head/ear/tail proxy)
    shear = math.sin(t * 1.7 + phase - 0.95) * 0.014 * idle
    if abs(shear) > 0.002 and alpha >= 1.0:
        pad = int(abs(shear) * im.height) + 2
        canvas = Image.new("RGBA", (im.width + pad * 2, im.height), (0, 0, 0, 0))
        canvas.alpha_composite(im, (pad, 0))
        im = canvas.transform(canvas.size, Image.AFFINE,
                              (1, shear, -shear * im.height, 0, 1, 0),
                              resample=Image.BICUBIC)
    r = rot + lag_rot
    if abs(r) > 0.05:
        im = im.rotate(r, resample=Image.BICUBIC, expand=True)
    if alpha < 1.0:
        im = v2.ghost(im, alpha)
    frame.alpha_composite(im, (int(cx + sway_x - im.width / 2),
                               int(bottom + bob_y - im.height)))
    if alpha >= 1.0 and ("walk" in name or "run" in name):
        idx = int(name.rsplit("-", 1)[1])
        plant = idx in ((1, 5) if "arif" in name else (1, 3))
        if plant and _state["plant"].get(char) != (idx, round(t, 1)):
            _state["plant"][char] = (idx, round(t, 1))
            v2.dust(ImageDraw.Draw(frame, "RGBA"), cx, v2.GROUND, t, t - 0.02,
                    n=4, spread=70)
    return im.width

v2.paste_char = paste_char

# prop state: branch mango source gone after drop starts (38.9s)
_orig_mango = v2.mango
def mango_state(frame, cx, cy, r=40, rot=0.0, sx=1.0, sy=1.0):
    if _state["t"] >= 38.9 and abs(cy - 412) < 3 and 540 < cx < 620:
        return
    _orig_mango(frame, cx, cy, r, rot, sx, sy)
v2.mango = mango_state

# 2.5D camera keyframes: (t, zoom, cx_offset) dialogue push / action wide
CAM_KEYS = [(0, 1.02, -15), (3, 1.10, 0), (3.01, 1.0, 0), (8, 1.12, -25),
            (8.01, 1.02, 15), (14, 1.10, -15), (14.01, 1.0, 0), (22, 1.06, 10),
            (22.01, 1.0, 0), (32, 1.08, 15), (32.01, 1.0, 0), (38, 1.07, 25),
            (44, 1.05, 0), (44.01, 1.07, -10), (51.5, 1.14, 10), (51.51, 1.0, 0),
            (54, 1.03, 0)]
IMPACTS = [7.55, 12.35, 16.5, 19.6, 26.6, 38.2, 39.32, 39.87, 40.42]
def camera_zoom(scene, t):
    zoom, off = CAM_KEYS[-1][1], CAM_KEYS[-1][2]
    for (t0, z0, o0), (t1, z1, o1) in zip(CAM_KEYS, CAM_KEYS[1:]):
        if t0 <= t < t1:
            p = v2.ease_inout(v2.seg(t, t0, t1))
            zoom, off = v2.lerp(z0, z1, p), v2.lerp(o0, o1, p)
            break
    shx = shy = 0.0
    for ti in IMPACTS:
        lt = t - ti
        if 0 <= lt < 0.45:
            amp = 7.0 * (1 - lt / 0.45)
            shx += math.sin(lt * 55) * amp
            shy += math.cos(lt * 47) * amp * 0.7
    cw, ch = W / zoom, H / zoom
    cx = W / 2 + off + math.sin(t * .8) * 5 + shx
    cy = H * .52 + math.cos(t * .63) * 5 + shy
    cx = max(cw / 2, min(W - cw / 2, cx)); cy = max(ch / 2, min(H - ch / 2, cy))
    box = (int(cx - cw / 2), int(cy - ch / 2), int(cx + cw / 2), int(cy + ch / 2))
    return scene.crop(box).resize((W, H), Image.BILINEAR)
v2.camera_zoom = camera_zoom

WHO = {"puchu": "পুচু", "arif": "আরিফ"}
def subtitle(d, t):
    for ln in TL:
        if ln["speech_start"] <= t < ln["speech_end"] + 0.12:  # exact speech, no linger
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
            active = max([i for i, wd in enumerate(ln["words"]) if t >= wd["a"]], default=0)
            lh, pad = 62, 26
            box_h = lh * len(lines) + pad
            pop = v2.back_out(v2.seg(t, ln["speech_start"], ln["speech_start"] + 0.12))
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

def frame_at(t):
    _state["t"] = t
    return v2.frame_at(t)

CONTACT_TIMES = v2.CONTACT_TIMES
def contact_sheet():
    cols, tw, th = 4, 270, 480
    rows = (len(CONTACT_TIMES) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * tw, rows * (th + 26)), (24, 24, 24))
    d = ImageDraw.Draw(sheet)
    for i, tt in enumerate(CONTACT_TIMES):
        sheet.paste(frame_at(tt).resize((tw, th), Image.LANCZOS),
                    ((i % cols) * tw, (i // cols) * (th + 26) + 26))
        d.text(((i % cols) * tw + 8, (i // cols) * (th + 26) + 5),
               f"t={tt}s", fill=(255, 255, 120))
    sheet.save(OUT / "contact-v4.jpg", quality=88)

MOUTH_SHOTS = [
    (0.9, (170, 330, 520, 680)), (4.6, (60, 640, 420, 1000)),
    (5.6, (360, 560, 700, 920)), (7.0, (60, 560, 420, 920)),
    (9.6, (330, 540, 690, 900)), (12.0, (60, 540, 420, 900)),
    (19.2, (380, 540, 720, 900)), (28.4, (330, 560, 690, 920)),
    (45.0, (140, 520, 500, 880)), (46.6, (380, 300, 720, 660)),
    (48.5, (140, 520, 500, 880)), (50.4, (380, 300, 720, 660)),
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
    sheet.save(OUT / "contact-v4-mouth.jpg", quality=90)

def main():
    if "--contact" in sys.argv:
        contact_sheet(); mouth_sheet(); print("contact-v4 ok"); return
    if "--still" in sys.argv:
        tt = float(sys.argv[sys.argv.index("--still") + 1])
        frame_at(tt).save(OUT / f"still-v4-{tt}.png"); print("still", tt); return
    contact_sheet(); mouth_sheet()
    cmd = ["ffmpeg", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
           "-r", str(FPS), "-i", "-", "-an", "-c:v", "libx264", "-pix_fmt", "yuv420p",
           "-crf", "18", "-preset", "medium", str(OUT / "video-only-v4.mp4")]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=subprocess.DEVNULL)
    for i in range(int(DUR * FPS)):
        proc.stdin.write(frame_at(i / FPS).tobytes())
        if i % 240 == 0:
            print(f"frame {i}", flush=True)
    proc.stdin.close(); proc.wait()
    print("video-only-v4 rc", proc.returncode)

if __name__ == "__main__":
    main()
