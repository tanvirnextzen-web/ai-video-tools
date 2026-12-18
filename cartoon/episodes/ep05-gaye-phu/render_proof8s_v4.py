#!/usr/bin/env python3
"""Ep05 proof v4: Gemini 54/100 fixes, 720x1280 24fps.

Fixes vs v3 (Gemini 27/100): characters LARGE (Arif h740, Puchu h470 in a
720x1280 frame), mouth kit scaled 1.75x speaker / 1.35x listener-rest so
phoneme shapes read at full-frame size, no random pose/state swaps (one
pose per line; swaps only on motivated action: walk->stop, jump, land,
mango-bonk shock), stride-locked walk-in (x advance = stride * cycle
phase, leg rate decelerates with body velocity -> no skate), 3-4f
anticipation crouch before every line and before the jump, follow-through
settle after lines/landing, listener blink+tilt+nod, velocity-lean lag
(tail/ear proxy, baked sprites), 3+ parallax layers (far BG 0.35 /
branch 0.65 / characters+mango 1.0 / FG leaves 1.6) under camera pan +
push-in, mango gravity arc + 2 bounces + roll settle, karaoke subtitles.

Dialogue/voice reused from v3: lines 1-3 of viseme-timeline.json
(আমটা আমার চাই! / গাছে উঠতে পারবি? / উঠবো কেন, উড়বো!) time-shifted;
voice WAV segments in mix-proof8s.sh. Existing locked assets only
(render_ep05_v2 scene/props + S2 mouth kits); no code-made character art.
Outputs: proof-v4-video-only.mp4, proof-v4-contact.jpg, proof-v4-mouth.jpg
Final: ./mix-proof8s.sh -> proof-8s.mp4 (loudnorm -16). Not posted.
"""
import copy, json, math, subprocess, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter
import render_ep05_v2 as v2

OUT = Path(__file__).resolve().parent
W, H, FPS, DUR = 720, 1280, 24, 8.0
GROUND = 1065.0
# Gemini v1 flaw: mouth oversized vs head. Cap mouth at 35-40% of FACE
# width (face frac of sprite width, measured from locked sprites).
FACE_FRAC = {"arif-idle": 0.62, "puchu-idle": 0.73,
             "puchu-happy": 0.62, "puchu-jump": 0.30}
MOUTH_FACE_CAP = 0.36       # speaker mouth width / face width (<=0.40)
REST_FACE_FRAC = 0.30       # listener rest mouth / face width
STRIDE = 168.0              # px of ground per full walk cycle (locked)

# --- dialogue: v3 lines 1-3 shifted into the proof timeline ---
_src = json.loads((OUT / "viseme-timeline.json").read_text())["lines"]
TL = []
for idx, new_start in ((1, 1.83), (2, 3.21), (3, 4.88)):
    ln = copy.deepcopy(_src[idx])
    d = new_start - ln["start"]
    ln["start"] += d; ln["end"] += d
    ln["words"] = [{"w": w["w"], "a": w["a"] + d, "b": w["b"] + d} for w in ln["words"]]
    ln["visemes"] = [[a + d, b + d, v] for a, b, v in ln["visemes"]]
    TL.append(ln)

# Hard প/ব/ম closures: viseme A held >=0.10s (2-3 frames), stealing time
# from the following vowel so total line timing is unchanged. No ease.
for _ln in TL:
    _vs = _ln["visemes"]
    for _i, (_a, _b, _v) in enumerate(_vs):
        if _v == "A" and _b - _a < 0.10 and _i + 1 < len(_vs):
            _need = 0.10 - (_b - _a)
            _vs[_i][1] = _b + _need
            _vs[_i + 1][0] = _b + _need

MOUTHS = {c: {s: v2.despill(v2.load(f"assets-library/mouths/{c}-s2-{s}.png"))
              for s in "ABCDEFGHX"} for c in ("arif", "puchu")}
# pose -> (char, mouth cx frac, cy frac, mouth width frac) from v3 anchors
ANCHORS = {
    "arif-idle":    ("arif", .500, .355, .190),
    "puchu-idle":   ("puchu", .405, .425, .155),
    "puchu-happy":  ("puchu", .560, .415, .155),
    "puchu-jump":   ("puchu", .730, .315, .080),
}
POSES = {"arif-idle": v2.EXPR["arif-idle"],
         "puchu-idle": v2.EXPR["puchu-idle"], "puchu-happy": v2.EXPR["puchu-happy"],
         "puchu-jump": v2.PUCHU_JUMP}

# --- mouthless bases: harmonic inpaint of the baked mouth, ONCE per pose ---
# v2 erased the baked mouth per frame with a blurred RGBA ellipse whose
# transparent surround was black -> black ring/shadow around the mouth, and
# its flat colour mismatched skin. Instead the baked mouth is inpainted
# once in the sprite itself (Laplace diffusion from the ellipse boundary,
# so tone/gradient continue seamlessly, no patch edge at all); the viseme
# kit is then composited on a clean mouthless face.
import numpy as _np
def _mouthless(pose, img):
    char, mx, my, mw = ANCHORS[pose]
    cx, cy = mx * img.width, my * img.height
    pw = mw * img.width * 0.72
    ph = img.height * (0.036 if char == "arif" else 0.052)
    x0 = max(0, int(cx - pw * 1.5)); x1 = min(img.width, int(cx + pw * 1.5) + 1)
    y0 = max(0, int(cy - ph * 1.6)); y1 = min(img.height, int(cy + ph * 1.6) + 1)
    arr = _np.asarray(img).astype(float).copy()
    crop = arr[y0:y1, x0:x1, :3].copy()
    yy, xx = _np.mgrid[y0:y1, x0:x1]
    mask = ((xx - cx) / pw) ** 2 + ((yy - cy) / ph) ** 2 < 1.0
    # seed with annulus quadratic fit, then diffuse (boundary pixels fixed)
    u, w_ = (xx - cx) / pw, (yy - cy) / ph
    rr = u * u + w_ * w_
    lum = crop.mean(axis=2)
    ring = (rr > 1.3) & (rr < 3.0) & (arr[y0:y1, x0:x1, 3] > 200) & (lum > 150)
    design = _np.stack([_np.ones_like(u), u, w_, u * u, w_ * w_, u * w_], axis=-1)
    coef, *_ = _np.linalg.lstsq(design[ring], crop[ring], rcond=None)
    crop[mask] = _np.clip(design @ coef, 0, 255)[mask]
    for _ in range(900):
        avg = 0.25 * (_np.roll(crop, 1, 0) + _np.roll(crop, -1, 0) +
                      _np.roll(crop, 1, 1) + _np.roll(crop, -1, 1))
        crop[mask] = avg[mask]
    arr[y0:y1, x0:x1, :3] = _np.where(mask[..., None], crop, arr[y0:y1, x0:x1, :3])
    return Image.fromarray(_np.clip(arr, 0, 255).astype(_np.uint8), "RGBA")
POSES = {k: _mouthless(k, v) for k, v in POSES.items()}

# puchu blink eyelids are yellow + offset right in the asset: recolor to fur
# and shift onto the eyes (measured bbox vs idle eye positions).
import numpy as _np
_b = _np.asarray(v2.BLINK["puchu"]).copy()
_m = (_b[..., 0] > 200) & (_b[..., 1] > 160) & (_b[..., 2] < 170) & (_b[..., 3] > 0)
_b[_m] = (246, 170, 95, 255)
_lid = Image.fromarray(_b, "RGBA").crop((124, 155, 254, 204))  # eyelid pair only
BLINK_FIX = {"puchu": (_lid, 50, 156, 196, 64),   # paste box in sprite coords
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

# --- camera: pan + push-in, per-layer parallax rates ---
def camera(t):
    if t < 1.5:    pan = v2.lerp(-64, 6, v2.ease_inout(v2.seg(t, 0, 1.5)))
    elif t < 4.9:  pan = v2.lerp(6, 34, v2.ease_inout(v2.seg(t, 1.5, 4.9)))
    else:          pan = v2.lerp(34, 52, v2.ease_inout(v2.seg(t, 4.9, 8.0)))
    zoom = v2.lerp(1.0, 1.11, v2.ease_inout(v2.seg(t, 0, 8.0)))
    return pan, zoom

def X(wx, t, rate=1.0):
    pan, zoom = camera(t)
    return 360 + (wx - 360) * (1 + (zoom - 1) * rate) - pan * rate

def Y(wy, t, rate=1.0):
    _, zoom = camera(t)
    return GROUND - (GROUND - wy) * (1 + (zoom - 1) * rate)

def S(t, rate=1.0):
    return 1 + (camera(t)[1] - 1) * rate

# --- character paste with big mouth kit in sprite space ---
def paste(frame, pose, cx, bottom, h, t, rot=0.0, sx=1.0, sy=1.0,
          blink=False, idle=1.0, phase=0.0):
    img = POSES[pose]
    char = ANCHORS[pose][0]
    ln = line_at(t)
    speaking = ln is not None and ln["speaker"] == char
    listening = ln is not None and not speaking
    # acting
    if speaking:
        a = amp_at(ln, t)
        bottom -= a * 7.0 * S(t)                    # stress head-bob
        sy *= 1 + a * 0.016
        if t < ln["start"]:                          # anticipation inhale crouch
            q = v2.seg(t, ln["start"] - 0.20, ln["start"])
            sy *= 1 - 0.045 * q; sx *= 1 + 0.028 * q
        elif t > ln["end"]:                          # follow-through settle
            q = v2.pulse(t, ln["end"], ln["end"] + 0.32)
            sy *= 1 - 0.032 * q; sx *= 1 + 0.02 * q
    if listening:
        # brow/head/shoulder reaction: tilt + shoulder dip (sy) + weight shift
        rot += (4.6 if char == "arif" else -4.0) + math.sin(t * 1.9 + phase) * 2.4
        sy *= 1 - 0.034 * v2.pulse(t, ln["start"], ln["start"] + 0.45)
        sx *= 1 + 0.022 * v2.pulse(t, ln["start"], ln["start"] + 0.45)
        cx += math.sin(t * 0.9 + phase) * 10.0           # weight shift
        if 0.18 <= t - ln["start"] < 0.34 or 0.85 <= t - ln["start"] < 1.0:
            blink = True                                # reaction blinks
        if ln["end"] - 0.05 <= t <= ln["end"] + 0.32:   # nod at line end
            rot += math.sin(v2.seg(t, ln["end"] - 0.05, ln["end"] + 0.32) * math.pi) * 5.2
    br = math.sin(t * 2.8 + phase)                      # breathing, never frozen
    sy2 = sy * (1 + 0.023 * br * idle); sx2 = sx * (1 - 0.015 * br * idle)
    sway = math.sin(t * 1.7 + phase) * 5.5 * idle
    lag_rot = math.sin(t * 1.7 + phase - 0.8) * 1.5 * idle   # secondary lag proxy
    hh, ww = h * sy2, img.width * (h / img.height) * sx2
    im = v2.scaled(img, hh, ww).copy()
    bamt = float(blink) if isinstance(blink, (int, float)) else (1.0 if blink else 0.0)
    if bamt > 0.03 and pose in ("arif-idle", "puchu-idle"):
        bimg, bx, by, bw, bh = BLINK_FIX[char]
        lid = bimg.resize((max(2, int(bw * im.width / img.width)),
                           max(2, int(bh * im.height / img.height * (0.35 + 0.65 * bamt)))),
                          Image.LANCZOS)
        a = lid.getchannel("A").point(lambda v: int(v * min(1.0, bamt * 1.15)))
        lid.putalpha(a)
        im.alpha_composite(lid, (int(bx * im.width / img.width),
                                 int(by * im.height / img.height)))
    # mouth: speaker viseme at 1.75x, listener rest X at 1.35x, scale eases
    # across line boundaries over ~3 frames so there is no size pop.
    _, mx, my, mw = ANCHORS[pose]
    face_w = FACE_FRAC[pose] * im.width
    if speaking:
        vis = viseme_at(ln, t)
        ease = min(v2.seg(t, ln["start"] - 0.13, ln["start"]),
                   1 - v2.seg(t, ln["end"], ln["end"] + 0.13))
        frac = v2.lerp(REST_FACE_FRAC, MOUTH_FACE_CAP, max(0.0, ease))
    else:
        vis, frac = "X", REST_FACE_FRAC
    spr = MOUTHS[char][vis]
    # hard cap: never wider than 40% of face width (Gemini fix)
    mwid = max(10, int(min(frac, 0.40) * face_w *
                       {"F": .80, "E": .84, "D": .94, "A": .92}.get(vis, 1.0)))
    mhei = max(5, int(mwid * spr.height / spr.width))
    cxp, cyp = mx * im.width, my * im.height
    mspr = spr.resize((mwid, mhei), Image.LANCZOS)
    ma = mspr.getchannel("A").filter(ImageFilter.GaussianBlur(1.1))
    mspr.putalpha(ma)  # feathered edge: skin-integrated, no stamp/ring
    im.alpha_composite(mspr, (int(cxp - mwid / 2), int(cyp - mhei / 2)))
    shear = math.sin(t * 1.7 + phase - 0.95) * 0.014 * idle
    if abs(shear) > 0.002:
        pad = int(abs(shear) * im.height) + 2
        canvas = Image.new("RGBA", (im.width + pad * 2, im.height), (0, 0, 0, 0))
        canvas.alpha_composite(im, (pad, 0))
        im = canvas.transform(canvas.size, Image.AFFINE,
                              (1, shear, -shear * im.height, 0, 1, 0),
                              resample=Image.BICUBIC)
    r = rot + lag_rot
    if abs(r) > 0.05:
        im = im.rotate(r, resample=Image.BICUBIC, expand=True)
    frame.alpha_composite(im, (int(cx + sway - im.width / 2), int(bottom - im.height)))
    return mwid

# --- stride-locked walk-in: x = x0 + STRIDE * phase(t) ---
def walk_phase(t):
    """2.0 cycles total; rate 1.6 cyc/s then decelerates to 0 at t=1.5,
    so leg speed always matches body speed (no skate, no ease-out slide)."""
    if t <= 1.0:
        return 1.6 * t
    u = min(1.0, (t - 1.0) / 0.5)
    return 1.6 + 0.8 * u - 0.4 * u * u

WALK_X0 = 205 - STRIDE * 2.0          # ends at cx=205 exactly on a plant frame
PLANTS = [(0.3125, 0.5), (0.625, 1.0), (0.9375, 1.5), (1.5, 2.0)]  # (t, phase)

def mango_pos(t):
    """Hanging swing -> detach 5.95 -> gravity arc -> bounce -> bounce -> roll."""
    if t < 5.70:                     # hanging swing
        return 345 + math.sin(t * 2.4) * 11, 322 + abs(math.cos(t * 2.4)) * 5, \
               math.sin(t * 2.4) * 13, 1.0, 1.0
    if t < 5.95:                     # 3-key arc key 1: stem tug, stretch down
        u = v2.seg(t, 5.70, 5.95)
        tug = math.sin(u * math.pi * 2.2) * 6 * u
        return 345 + tug, 322 + 26 * u * u, tug * 1.6, 1 - 0.05 * u, 1 + 0.09 * u
    g, gy = 1500.0, GROUND - 40       # centre height at ground contact
    # segment 1: fall from (345,322) vx=-40 vy=25
    t1 = 0.915                         # solves 348+25t+750t^2 = gy
    if t < 5.95 + t1:
        lt = t - 5.95
        return 345 - 40 * lt, 348 + 25 * lt + 0.5 * g * lt * lt, lt * 260, 1.0, 1.0
    x1 = 345 - 40 * t1
    # bounce 1: vy=-430, air 0.573s, vx=-30
    lt = t - (5.95 + t1)
    if lt < 0.573:
        sq = v2.pulse(t, 5.95 + t1, 5.95 + t1 + 0.09)
        return x1 - 30 * lt, gy - 430 * lt + 0.5 * g * lt * lt, 245 + lt * 200, \
               1 + 0.18 * sq, 1 - 0.22 * sq
    x2 = x1 - 30 * 0.573
    lt2 = lt - 0.573                   # bounce 2: vy=-195, air 0.26s
    if lt2 < 0.26:
        return x2 - 16 * lt2, gy - 195 * lt2 + 0.5 * g * lt2 * lt2, \
               360 + lt2 * 120, 1.0, 1.0
    lt3 = lt2 - 0.26                   # roll + wobble settle
    roll = 26 * (1 - math.exp(-lt3 * 3.2))
    wob = math.sin(lt3 * 16) * math.exp(-lt3 * 4.5) * 7
    return x2 - 4 + roll, gy, 392 + roll * 1.4 + wob, 1.0, 1.0

WHO = {"puchu": "পুচু", "arif": "আরিফ"}
def subtitle(d, t):
    for ln in TL:
        if ln["start"] <= t < ln["end"]:  # exact audio timing, no linger
            who, text = WHO[ln["speaker"]], ln["script"]
            f = v2.font(50)
            active = max([i for i, wd in enumerate(ln["words"]) if t >= wd["a"]],
                         default=0)
            pop = v2.back_out(v2.seg(t, ln["start"], ln["start"] + 0.12))
            y1 = 1226 + (1 - pop) * 40; y0 = y1 - 88
            d.rounded_rectangle([36, y0, W - 36, y1], 34, fill=(255, 252, 244, 244),
                                outline=(110, 66, 28, 255), width=5)
            chip = (238, 122, 26) if who == "পুচু" else (16, 138, 140)
            d.rounded_rectangle([56, y0 - 30, 56 + d.textlength(who, font=v2.font(34)) + 36, y0 + 16],
                                20, fill=chip + (255,))
            d.text((74, y0 - 26), who, font=v2.font(34), fill=(255, 255, 255, 255))
            words = text.split()
            widths = [d.textlength(w_ + " ", font=f) for w_ in words]
            x = (W - sum(widths)) / 2 + 8
            for wi, (w_, ww) in enumerate(zip(words, widths)):
                if wi == active:
                    d.rounded_rectangle([x - 6, y0 + 14, x + ww - 8, y0 + 72], 14,
                                        fill=(255, 224, 92, 255))
                d.text((x, y0 + 16), w_, font=f,
                       fill=(232, 140, 0, 255) if wi == active else (52, 34, 18, 255))
                x += ww
            return

def blink_amt(t, offset=0.0):
    ph = (t + offset) % 3.4
    amt = math.sin(min(1.0, ph / 0.20) * math.pi) if ph < 0.20 else 0.0
    for a, b in ((5.72, 5.92), (6.89, 7.09), (2.0, 2.2)):
        if a <= t < b:
            amt = max(amt, math.sin((t - a) / (b - a) * math.pi))
    return amt

def frame_at(t):
    pan, zoom = camera(t)
    # layer 1 (far, 0.35): background crop, slow pan + slight push
    zf = 1 + (zoom - 1) * 0.25   # plane 1 far 0.25
    cw = int(W / zf)
    bx = int(max(0, min(v2.BG_BIG.width - cw, 850 + pan * 0.25)))
    fr = v2.BG_BIG.crop((bx, int(H - H / zf), bx + cw, H)).resize((W, H), Image.BILINEAR).copy()
    d = ImageDraw.Draw(fr, "RGBA")
    v2.birds(d, t)
    v2.falling_leaves_ambient(d, t, n=11, wind=0.3)
    # layer 2 (mid, 0.65): branch + second hanging mango
    shake = (math.sin((t - 5.70) * 30) * 4 * v2.seg(t, 5.70, 5.95) if 5.70 < t <= 5.95 else
             math.sin((t - 5.95) * 26) * 8 * math.exp(-max(0.0, t - 5.95) * 3) if t > 5.95 else 0)
    v2.branch(d, X(90, t, 0.55), Y(222, t, 0.55), t, shake=shake)  # plane 2 mid 0.55
    v2.mango(fr, X(628 + math.sin(t * 2.9 + 1) * 8, t, 0.55), Y(305, t, 0.55),
             int(34 * S(t, 0.55)), rot=math.sin(t * 2.9) * 10)
    d = ImageDraw.Draw(fr, "RGBA")

    # ---- Arif (right, LARGE h740) ----
    ax = 505 + (20 * v2.ease_out(v2.seg(t, 6.865, 7.25)) if t > 6.865 else 0)
    ax += -18 * v2.pulse(t, 1.83, 3.05)          # lean in, listening to Puchu
    ax += 12 * v2.pulse(t, 5.58, 6.45)           # recoil/track the jump
    ax += -10 * v2.pulse(t, 6.45, 7.30)          # eye-dart toward mango
    # eye-dart proxy (pupils baked): head/body shift toward falling mango
    ax += -14 * v2.pulse(t, 6.45, 7.30)
    a_pose = "arif-idle"                        # shocked pose is a running body: no swap
    a_lean = (-7.0 * v2.pulse(t, 6.865, 7.6) - 4.0 * v2.pulse(t, 6.45, 7.1)
              + 5.0 * v2.pulse(t, 1.83, 3.05) - 6.0 * v2.pulse(t, 5.58, 6.45)
              + 3.5 * math.sin(max(0.0, t - 7.45) * 14) * v2.pulse(t, 7.45, 8.0))
    v2.shadow(d, X(ax, t), Y(GROUND, t), 320 * S(t), 165)  # firm contact shadow
    paste(fr, a_pose, X(ax, t), Y(GROUND, t), 740 * S(t), t,
          rot=a_lean, phase=0.4,
          blink=blink_amt(t, 0.4),
          sy=(1 - 0.075 * v2.pulse(t, 6.865, 7.35) - 0.05 * v2.pulse(t, 3.0, 3.21)
              - 0.045 * v2.pulse(t, 5.58, 6.1)
              + 0.03 * abs(math.sin(max(0.0, t - 7.45) * 12)) * v2.pulse(t, 7.45, 8.0)),
          sx=(1 + 0.06 * v2.pulse(t, 6.865, 7.35) + 0.04 * v2.pulse(t, 3.0, 3.21)))

    # ---- Puchu (left, LARGE) ----
    if t < 1.5:                                  # stride-locked walk-in
        ph = walk_phase(t)
        px = WALK_X0 + STRIDE * ph
        idx = int(ph * 4) % 4
        bob = abs(math.sin(ph * 2 * math.pi)) * 8
        plant = min(abs(ph % 0.5), 0.5 - abs(ph % 0.5))
        squash = 1 - 0.035 * math.exp(-(plant / 0.06) ** 2)
        v2.shadow(d, X(px, t), Y(GROUND, t), (300 - bob * 2) * S(t), 120)
        img = v2.PUCHU_WALK[idx]
        hh = 352 * S(t) * squash
        im = v2.scaled(img, hh, img.width * hh / img.height)
        lean = -4.0 * min(1.0, (1.6 if t < 1.0 else 1.6 * (1 - (t - 1.0) / 0.5)) / 1.6)
        im = im.rotate(lean, resample=Image.BICUBIC, expand=True)  # velocity lean
        fr.alpha_composite(im, (int(X(px, t) - im.width / 2),
                                int(Y(GROUND - bob, t) - im.height)))
        d = ImageDraw.Draw(fr, "RGBA")
        for tp, pp in PLANTS:                    # plant dust, stride-synced
            if 0 <= t - tp < 0.7:
                v2.dust(d, X(WALK_X0 + STRIDE * pp, t), Y(GROUND, t), t, tp,
                        n=5, spread=80)
    else:
        px = 205
        crouch = (v2.pulse(t, 1.5, 1.78) * 0.9            # stop settle
                  + v2.pulse(t, 4.66, 4.9) * 0.8           # pre-line crouch
                  + v2.pulse(t, 5.40, 5.60))              # anticipation before jump
        land = v2.pulse(t, 6.40, 6.72) + 0.45 * v2.pulse(t, 6.72, 6.95)
        if 5.58 <= t < 6.40:                              # jump / "fly"
            u = (t - 5.58) / 0.82
            air = math.sin(min(1.0, u) * math.pi) ** 0.85  # eased arc, hang at apex
            v2.shadow(d, X(px + 12 * u, t), Y(GROUND, t), (290 - air * 110) * S(t), 115)
            paste(fr, "puchu-jump", X(px + 12 * u, t), Y(GROUND - 245 * air, t),
                  332 * S(t), t, rot=-11 * math.sin(u * math.pi),
                  sx=1 - 0.07 * air, sy=1 + 0.11 * air, phase=1.2, idle=0.5)
        else:
            pose = "puchu-happy" if t >= 6.40 else "puchu-idle"
            v2.shadow(d, X(px, t), Y(GROUND, t), 285 * S(t), 120)
            paste(fr, pose, X(px, t), Y(GROUND, t), 470 * S(t), t,
                  sx=1 + 0.13 * crouch + 0.14 * land,
                  sy=1 - 0.15 * crouch - 0.16 * land,
                  phase=1.2, blink=blink_amt(t, 1.2))
            if 0 <= t - 6.40 < 0.7:
                d = ImageDraw.Draw(fr, "RGBA")
                v2.dust(d, X(px + 12, t), Y(GROUND, t), t, 6.40, n=6, spread=95)

    # ---- mango prop (layer 1.0): gravity arc + bounces ----
    mx, my, mrot, msx, msy = mango_pos(t)
    d = ImageDraw.Draw(fr, "RGBA")
    if t < 5.95:  # stem connects mango to branch until it snaps
        d.line([X(345, t, 0.55), Y(238, t, 0.55), X(mx, t), Y(my - 38, t)],
               fill=(90, 58, 20, 255), width=7)
    else:         # snapped stub stays on branch; source mango is gone
        stub = 16 + 6 * math.sin((t - 5.95) * 18) * math.exp(-(t - 5.95) * 3)
        d.line([X(345, t, 0.55), Y(238, t, 0.55),
                X(345 + stub * 0.3, t, 0.55), Y(238 + stub, t, 0.55)],
               fill=(90, 58, 20, 255), width=7)
        if t < 6.6:
            v2.burst_leaves(d, t, 5.95, X(345, t, 0.55), Y(260, t, 0.55), n=7)
    hgt = max(0.0, (GROUND - 40 - my)) / 700.0
    v2.shadow(d, X(mx, t), Y(GROUND, t), (135 - hgt * 75) * S(t), int(170 - hgt * 95))  # shadow scales/fades with height
    v2.mango(fr, X(mx, t), Y(my, t), int(44 * S(t)), rot=mrot, sx=msx, sy=msy)
    for tb in (6.865, 7.438):                      # bounce dust
        if 0 <= t - tb < 0.65:
            d = ImageDraw.Draw(fr, "RGBA")
            v2.dust(d, X(mango_pos(tb)[0], t), Y(GROUND, t), t, tb, n=6, spread=85)

    # layer 4 (near, 1.6): FG leaves + grass, fastest parallax
    v2.parallax_fg(fr, t, pan / 6.0)   # plane 4 near ~1.7
    d = ImageDraw.Draw(fr, "RGBA")
    for i in range(46):
        x = i * 16.5 - 6; hgt = 30 + (i % 5) * 9
        sway = math.sin(t * 1.6 + i * 0.55) * 4
        col = [(58, 138, 52), (74, 158, 60), (46, 120, 46)][i % 3]
        d.polygon([(x - 6, 1280), (x + sway, 1280 - hgt), (x + 7, 1280)], fill=col + (225,))
    for i in range(9):  # ground tufts: anchored, low, calm (no jitter/float)
        x = 20 + i * 82; sway = math.sin(t * 1.8 + i) * 2.2
        for k in (-1, 0, 1):
            d.line([x + k * 7, GROUND + 18, x + k * 9 + sway, GROUND + 2 - (i % 3) * 4],
                   fill=(66, 148, 56, 120), width=3)
    subtitle(d, t)
    return fr.convert("RGB")

def contact_sheet():
    cols, rows, tw, th = 4, 4, 270, 480
    sheet = Image.new("RGB", (cols * tw, rows * (th + 26)), (24, 24, 24))
    d = ImageDraw.Draw(sheet)
    for i in range(16):
        tt = i * 0.5 + 0.25
        sheet.paste(frame_at(tt).resize((tw, th), Image.LANCZOS),
                    ((i % cols) * tw, (i // cols) * (th + 26) + 26))
        d.text(((i % cols) * tw + 8, (i // cols) * (th + 26) + 5),
               f"t={tt:.2f}s", fill=(255, 255, 120))
    sheet.save(OUT / "proof-v4-contact.jpg", quality=88)

# (t, face centre) speaking closeups across visemes
MOUTH_SHOTS = [(2.05, (185, 790)), (2.35, (185, 790)), (2.65, (185, 790)),
               (3.45, (505, 585)), (3.85, (505, 585)), (4.25, (505, 585)),
               (5.05, (185, 790)), (5.35, (185, 790)), (5.85, (300, 560)),
               (6.15, (300, 560)), (6.48, (225, 760)), (7.30, (225, 760))]
def mouth_sheet():
    cols, tw, th = 4, 340, 340
    rows = (len(MOUTH_SHOTS) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * tw, rows * (th + 26)), (24, 24, 24))
    d = ImageDraw.Draw(sheet)
    for i, (tt, (fx, fy)) in enumerate(MOUTH_SHOTS):
        box = (max(0, fx - 170), max(0, fy - 170), fx + 170, fy + 170)
        im = frame_at(tt).crop(box).resize((tw, th), Image.LANCZOS)
        x, y = (i % cols) * tw, (i // cols) * (th + 26)
        ln = line_at(tt)
        vis = viseme_at(ln, tt) if ln and tt >= ln["start"] else "-"
        who = ln["speaker"] if ln else "-"
        sheet.paste(im, (x, y + 26))
        d.text((x + 8, y + 5), f"t={tt}s {who} viseme={vis}", fill=(255, 255, 120))
    sheet.save(OUT / "proof-v4-mouth.jpg", quality=90)

def main():
    if "--contact" in sys.argv:
        contact_sheet(); mouth_sheet(); print("proof v4 contact ok"); return
    if "--still" in sys.argv:
        tt = float(sys.argv[sys.argv.index("--still") + 1])
        frame_at(tt).save(OUT / f"proof-v4-still-{tt}.png"); print("still", tt); return
    contact_sheet(); mouth_sheet()
    cmd = ["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
           "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-an", "-c:v", "libx264",
           "-pix_fmt", "yuv420p", "-crf", "18", "-preset", "medium",
           str(OUT / "proof-v4-video-only.mp4")]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for i in range(int(DUR * FPS)):
        proc.stdin.write(frame_at(i / FPS).tobytes())
    proc.stdin.close(); proc.wait()
    print("proof-v4-video-only rc", proc.returncode)

if __name__ == "__main__":
    main()
