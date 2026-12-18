#!/usr/bin/env python3
"""Ep05 v6 — LAST fix round (Gemini v5: 52/100). Only these five flaws:

720x1280 24fps 54s. Everything from v5 (prop state table, voice-first sync,
mouthless bases, acting, closures, smooth camera) plus:
1. Basket+kolshi is a BACKGROUND layer: ground-locked at (492,GROUND) in
   every shot, drawn in locked_set BEFORE actors, wobble only. The flip-to-
   hat stacking on Puchu head (26.6-32) is REMOVED: blown backward, Puchu
   lands BESIDE the basket (x382, grounded), basket behind him, never on
   his head/back. FRAME_ORDER records draw order; test asserts basket first.
2. Mango ID chain: ONE hanging base table (MANGO_HANG) for every shot
   (hook included — no count/position drift across cuts), same radii
   M1 r44 / M2 r34 / M3 r30 hanging->fall->ground->held. Falls staggered
   38.75/39.5/40.25 (0.75s apart, sway builds before each detach, fall
   starts exactly at the hanging spot incl. sway/shake offset).
   End state: M1 held/bitten, M2+M3 ground rest in frame.
3. Shadows scale+fade by height above ground (height_shadow): airborne
   Puchu (hook, hops, roll, leaf flight, branch pendulum), leaf and
   mangoes get smaller/fainter shadows the higher they are, anchored at
   the actor/prop X. Grounded actors keep full shadow.
4. Leaf anticipation 32-33: leaf bends/tugs in the wind (rot -38 -> -52,
   flap up, x tug) and Puchu crouches 32.05-32.55 BEFORE the leaf lifts
   32.3-33.0; leaf then springs to Puchu, flight unchanged from 33.
5. Outro settle: tag settles (pendulum/wiggle decay 51.35-51.9), 0.45s
   dissolve 51.5-51.95 into the end card (no abrupt snap), logo 2-3 frame
   settle bounce after pop-in, paw badge moved clear of jaw/subtitle
   (tag badge top-left sky, outro badge top-right corner).
Outputs: video-only-v6.mp4, contact-v6.jpg, contact-v6-mouth.jpg,
prop-state-v6.json. Audio: mix-voice-v6.sh (voice+SFX loudnorm -16).
Not posted. Approval-first.
"""
import json, math, subprocess, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
import render_ep05_v4 as v4
import render_ep05_v2 as v2
from render_ep05_v2 import *  # noqa: F401,F403  (scene helpers/assets)

OUT = Path(__file__).resolve().parent
W, H, FPS, DUR = v2.W, v2.H, v2.FPS, v2.DUR
v2.mango = v4._orig_mango          # v4 branch-mango suppress hack removed
FRAME_ORDER = []                  # draw-order evidence (basket before actors)
_orig_paste_char = v4.paste_char  # mouthless/acting version
def paste_char(*a, **k):
    FRAME_ORDER.append("actor")
    return _orig_paste_char(*a, **k)
PUCHU_JUMP, PUCHU_SIT = v2.PUCHU_JUMP, v2.PUCHU_SIT

# ---------------- prop state table + recorder ----------------
FAN_X, FAN_Y = 140, 800            # locked set position/scale, all shots
BASKET_X = 492
MANGO_REST = {"M1": 300, "M2": 560, "M3": 648}
MANGO_HANG = {"M1": (560, 360, 44), "M2": (478, 336, 34), "M3": (648, 388, 30)}  # ONE base, all shots
MANGO_FALL_T = {"M1": 38.75, "M2": 39.5, "M3": 40.25}  # staggered 0.75s apart
PROP_STATE_TABLE = [
    # shot, t0, t1, mangoes, fan, basket, hand_fan, leaf
    ("hook", 0, 3, "M1+M2+M3 hanging", "off, locked set", "ground", "ground rest", "plant"),
    ("want", 3, 14, "M1+M2+M3 hanging", "off", "ground", "ground rest", "plant"),
    ("try1-handfan", 14, 22, "M1+M2+M3 hanging", "off", "ground", "held->dropped 16.5", "plant"),
    ("try2-tablefan", 22, 32, "M1+M2+M3 hanging", "on 22.6+", "ground locked, wobble only (bg layer)", "ground rest", "plant"),
    ("try3-leaf", 32, 44, "hanging->fall 38.75/39.5/40.25 staggered->ground rest->M1 pickup 43.5",
     "on till 40, then off", "ground", "ground rest", "anticipation bend 32-32.35->lift->sail->branch"),
    ("tag", 44, 51.5, "M1 held, M2+M3 ground rest", "off", "ground", "ground rest", "branch"),
    ("outro", 51.5, 54, "dissolve 51.5-51.95 -> end card settle (no props)", "-", "-", "-", "-"),
]
FRAME_PROPS = []
_cur_t = [0.0]

def _record(name, state, x, y, scale=1.0, rot=None):
    rec = {"t": round(_cur_t[0], 3), "prop": name, "state": state,
           "x": round(float(x), 1), "y": round(float(y), 1),
           "scale": round(float(scale), 3)}
    if rot is not None:
        rec["rot"] = round(float(rot), 1)
    FRAME_PROPS.append(rec)

def ground_shadow(d, cx, gy, w, alpha=110):
    """Shadow anchored at actor/prop X (grounded/full-size case)."""
    v2.shadow(d, cx, gy, w, alpha)
    _record("shadow", "ground", cx, gy, w)

def height_shadow(d, cx, bottom_y, base_w, base_alpha=112):
    """Airborne shadow: anchored at cx, width+alpha shrink/fade with the
    height of the actor/prop bottom above GROUND. Returns (w, alpha)."""
    hgt = max(0.0, GROUND - bottom_y)
    k = max(0.32, 1 - hgt / 560)
    w = base_w * k
    alpha = int(base_alpha * (0.25 + 0.75 * k * k))
    v2.shadow(d, cx, GROUND + 8, w, alpha)
    _record("shadow", "air" if hgt > 24 else "ground", cx, GROUND + 8, w)
    return w, alpha

def draw_mango(frame, mid, cx, cy, r=40, rot=0.0, sx=1.0, sy=1.0, state="hanging"):
    d = ImageDraw.Draw(frame, "RGBA")
    height_shadow(d, cx, cy + r, r * 2.1, 108)   # scale+fade by height
    v2.mango(frame, cx, cy, r, rot, sx, sy)
    _record(mid, state, cx, cy, r, rot=rot)

def draw_fan(frame, d, cx, cy, t, on=True):
    assert (cx, cy) == (FAN_X, FAN_Y), f"fan moved: {cx},{cy}"
    ground_shadow(d, FAN_X, GROUND + 10, 150, 95)
    hx, hy = v2.table_fan(frame, d, FAN_X, FAN_Y, t, on=on)
    _record("fan", "on" if on else "off", FAN_X, FAN_Y, 1.0)
    return hx, hy

def draw_basket(frame, d, cx, bottom, h=192, rot=0.0, state="ground"):
    # BACKGROUND layer only: ground-locked, wobble rot, drawn before actors
    assert (cx, bottom, state) == (BASKET_X, GROUND, "ground"), (cx, bottom, state)
    FRAME_ORDER.append("basket")
    ground_shadow(d, cx, GROUND + 8, h * 0.95, 95)
    bk = scaled(BASKET, h)
    if abs(rot) > 0.05:
        bk = bk.rotate(rot, resample=Image.BICUBIC, expand=True)
    frame.alpha_composite(bk, (int(cx - bk.width / 2), int(bottom - bk.height + 8)))
    _record("basket", state, cx, bottom, h, rot=rot)

def draw_handfan(frame, cx, cy, ang, alpha=1.0, state="held"):
    if alpha >= 1.0:      # anchored shadow, height-scaled when held/dropped
        d = ImageDraw.Draw(frame, "RGBA")
        height_shadow(d, cx, cy + 60, 132, 84)
    v2.hand_fan(frame, cx, cy, ang, alpha)
    if alpha >= 1.0:
        _record("hand_fan", state, cx, cy, 1.0)

def draw_leaf(frame, cx, cy, rot, scale=1.0, flap=0.0, state="sail"):
    d = ImageDraw.Draw(frame, "RGBA")
    height_shadow(d, cx, cy + 70 * scale, 195 * scale, 92)  # anchored, by height
    v2.banana_leaf(frame, cx, cy, rot, scale, flap)
    _record("leaf", state, cx, cy, scale, rot=rot)

def mango_sway(t, i, amp=1.0):
    return math.sin(t * (2.4 + i * 0.35) + i * 1.1) * (10 - i * 2) * amp

def hanging_mangoes(frame, t):
    """Same 3 mangoes at the ONE MANGO_HANG base in every shot (sway only)."""
    for i, mid in enumerate(("M1", "M2", "M3")):
        bx, by, r = MANGO_HANG[mid]
        sw = mango_sway(t, i)
        draw_mango(frame, mid, bx + sw, by + abs(math.cos(t * 2.6 + i)) * 4,
                   r, rot=sw * 1.2, state="hanging")

def locked_set(frame, d, t, fan_on=False, basket=True, handfan=True, leaf=True, basket_rot=0.0):
    """Set pieces that exist in every shot (drawn behind actors)."""
    if leaf:
        draw_leaf(frame, 640, 700, -38 + math.sin(t * 1.8) * 3, 0.72,
                  flap=math.sin(t * 2.2) * 0.3, state="plant")
    if basket:   # background layer: before fan/handfan and all actors
        draw_basket(frame, d, BASKET_X, GROUND, rot=basket_rot)
    draw_fan(frame, d, FAN_X, FAN_Y, t, on=fan_on)
    if handfan:
        draw_handfan(frame, 282, GROUND - 30, 68, state="ground")

def closure(d, t, t0, cx, cy, r=90):
    """Impact closure beat: ring + dust + stars resolving over 0.4s."""
    lt = t - t0
    if 0 <= lt < 0.42:
        p = lt / 0.42
        rr = r * (0.35 + 0.85 * ease_out(p))
        d.ellipse([cx - rr, cy - rr * 0.42, cx + rr, cy + rr * 0.42],
                  outline=(255, 240, 200, int(210 * (1 - p))), width=6)
        dust(d, cx, GROUND, t, t0, n=6, spread=120)
        if lt < 0.3:
            stars(d, cx, cy - 60, 62, t, n=5)

# ---------------- consistent camera (smooth keys, no snaps) ----------------
CAM_KEYS = [(0, 1.03), (3, 1.06), (8, 1.08), (14, 1.05), (22, 1.04),
            (32, 1.06), (38, 1.07), (44, 1.07), (51.5, 1.09), (54, 1.03)]
IMPACTS = [4.4, 7.55, 12.35, 16.5, 19.6, 26.6, 38.2, 39.17, 39.92, 40.67, 43.5]
def zoom_at(t):
    for (t0, z0), (t1, z1) in zip(CAM_KEYS, CAM_KEYS[1:]):
        if t0 <= t < t1:
            return lerp(z0, z1, ease_inout(seg(t, t0, t1)))
    return CAM_KEYS[-1][1]

def camera_zoom(scene, t):
    zoom = zoom_at(t)
    shx = shy = 0.0
    for ti in IMPACTS:
        lt = t - ti
        if 0 <= lt < 0.4:
            amp = 4.0 * (1 - lt / 0.4)
            shx += math.sin(lt * 55) * amp
            shy += math.cos(lt * 47) * amp * 0.7
    cw, ch = W / zoom, H / zoom
    cx = max(cw / 2, min(W - cw / 2, W / 2 + math.sin(t * .45) * 6 + shx))
    cy = max(ch / 2, min(H - ch / 2, H * .52 + math.cos(t * .38) * 5 + shy))
    box = (int(cx - cw / 2), int(cy - ch / 2), int(cx + cw / 2), int(cy + ch / 2))
    return scene.crop(box).resize((W, H), Image.BILINEAR)
v2.camera_zoom = camera_zoom

def outro_frame(t):
    """End card: logo pop + 2-3 frame settle, paw badge clear of the jaw."""
    fr = Image.new("RGBA", (W, H), (250, 243, 226, 255)); d = ImageDraw.Draw(fr, "RGBA")
    falling_leaves_ambient(d, t, n=10)
    birds(d, t + 6.0)
    s = back_out(seg(t, 51.85, 52.55))  # pop AFTER dissolve
    settle = (1 + 0.022 * math.sin((t - 52.55) * 20) * math.exp(-(t - 52.55) * 7)
              if t > 52.55 else 1.0)          # decaying 2-3 frame settle
    lh = int(610 * max(.05, s) * settle); lg = scaled(LOGO, lh)
    lg = lg.rotate(math.sin(t * 2.2) * 2.2, resample=Image.BICUBIC, expand=True)
    fr.alpha_composite(lg, ((W - lg.width) // 2, 292 + int(math.sin(t * 2.6) * 9)))
    f = font(46); txt = "আবার দেখা হবে!"
    ty = 982 + math.sin(t * 3.4) * 5
    d.text(((W - d.textlength(txt, font=f)) / 2, ty), txt, font=f,
           fill=(110, 66, 28, int(255 * seg(t, 52.1, 52.7))))
    for i in range(6):  # paw prints appear walking L->R
        appear = seg(t, 52.0 + i * .3, 52.3 + i * .3)
        if appear > 0:
            paw_print(d, 110 + i * 102, 1135 - (i % 2) * 34, .8 * back_out(appear),
                      color=(110, 66, 28, int(200 * appear)), leaf=(i == 5))
    paw_print(d, 648, 140, .6, color=(110, 66, 28, 130), leaf=True)  # corner, off jaw
    closure(d, t, 51.9, W // 2, 600, 300)
    return fr

def _scene_raw(t):
    if t < 3: cam = lerp(1240, 1170, ease_out(seg(t, 0, 3)))
    elif t < 14: cam = lerp(760, 980, ease_inout(seg(t, 3, 14)))
    elif t < 32: cam = lerp(980, 1080, ease_inout(seg(t, 14, 32)))
    else: cam = lerp(1080, 1220, ease_inout(seg(t, 32, 44)))
    drift = math.sin(t * .5) * 7
    fr = bg_frame(cam + drift); d = ImageDraw.Draw(fr, "RGBA")
    birds(d, t)
    wind_str = 2.2 if (22.6 < t < 32 or 32.4 < t < 40) else (1.4 if t < 3 or 14 < t < 22 else 0.7)
    wind_particles(d, t, wind_str)
    falling_leaves_ambient(d, t, wind=1.0 if wind_str > 1.5 else 0.25)

    if t < 3:  # HOOK: Puchu mid-air reaching, mango swinging
        locked_set(fr, d, t)
        branch(d, 250, 300, t, shake=math.sin(t * 6) * 3)
        hanging_mangoes(fr, t)
        bob = math.sin(t * 5.2) * 16
        puff = 1 + .13 * math.sin(t * 7)
        for dx, dy, r in [(-95, -150, 52), (95, -160, 56), (0, -215, 60), (-110, -60, 44), (110, -60, 44)]:
            rr = r * (1 + .18 * math.sin(t * 6 + dx))
            d.ellipse([330 + dx * puff - rr, 640 + dy + bob - rr, 330 + dx * puff + rr, 640 + dy + bob + rr],
                      fill=(255, 255, 255, 58))
        height_shadow(d, 335, 668 + bob, 192, 112)   # airborne: scale+fade by height
        paste_char(fr, PUCHU_JUMP, 335, 668 + bob, int(300 * puff), rot=-10 + math.sin(t * 5.2 - .8) * 7,
                   sx=puff, sy=2 - puff if puff > 1 else 1 / puff, t=t, phase=1.0, idle=.6)
        wind(d, 110, 520, t, n=4, span=280)
        speed_lines(d, 300, 560, t, direction=-1, n=5)
        s = back_out(seg(t, .2, .8)); lh = int(120 * max(.01, s))
        lg = scaled(LOGO, lh)
        fr.alpha_composite(lg, (18, 150 + int(math.sin(t * 3) * 5)))

    elif t < 14:  # WANT + OBSTACLE: walk/run entries, pacing, idea hop
        locked_set(fr, d, t)
        branch(d, 300, 270, t)
        hanging_mangoes(fr, t)
        # --- Arif: walk cycle in from right (flipped), then idle/laugh/step
        if t < 5.0:
            p = ease_out(seg(t, 3.1, 5.0)); ax = lerp(840, 520, p)
            ground_shadow(d, ax, GROUND, 205)
            paste_char(fr, cycle(ARIF_WALK, t, 9), ax, GROUND, 468, flip=True, t=t,
                       phase=.4, idle=.25, bob=3)
            dust(d, ax + 60, GROUND, t, 4.85, n=5)
        else:
            ax = 520
            if 10.6 < t < 11.4:      # steps toward Puchu
                ax = lerp(520, 492, ease_inout(seg(t, 10.6, 11.4)))
                ground_shadow(d, ax, GROUND, 205)
                paste_char(fr, cycle(ARIF_WALK, t, 8), ax, GROUND, 468, flip=True, t=t, phase=.4, idle=.25, bob=3)
            else:
                if t >= 11.4: ax = 492
                laugh = (8.6 < t < 9.35) or (9.95 < t < 10.6)
                aimg = EXPR["arif-laughing"] if laugh else (EXPR["arif-confused"] if 5.1 < t < 6.6 else EXPR["arif-idle"])
                rock = math.sin(t * 13) * 2.6 if laugh else 0
                squash = 1 - .05 * abs(math.sin(t * 13)) if laugh else 1
                ground_shadow(d, ax, GROUND, 210)
                paste_char(fr, aimg, ax, GROUND, 470, rot=rock, sy=squash, sx=2 - squash,
                           blink=BLINK["arif"] if aimg is EXPR["arif-idle"] else None,
                           t=t, phase=.4, bob=2 if laugh else 0)
        # --- Puchu: run in, skid, hop at 6.7, pace, idea hop 11.4
        if t < 4.4:
            p = ease_out(seg(t, 3.0, 4.4)); px = lerp(-110, 225, p)
            height_shadow(d, px, GROUND - abs(math.sin(t * 13)) * 12, 178, 110)
            paste_char(fr, cycle(PUCHU_RUN, t, 13), px, GROUND - abs(math.sin(t * 13)) * 12, 262,
                       t=t, phase=1.2, idle=.2)
        elif t < 4.75:  # skid stop squash + dust
            q = pulse(t, 4.4, 4.75)
            ground_shadow(d, 225, GROUND, 180)
            paste_char(fr, PUCHU_SIT, 225, GROUND, 300, sx=1 + .16 * q, sy=1 - .18 * q, t=t, phase=1.2)
            closure(d, t, 4.42, 225, GROUND - 20, 110)
        elif t < 8:
            px = 225
            crouch = pulse(t, 6.45, 6.75)
            air = pulse(t, 6.75, 7.55)
            land = pulse(t, 7.55, 7.95)
            height_shadow(d, px, GROUND - air * 150, 182, 112)   # leap shadow by height
            if air > 0.02:
                paste_char(fr, PUCHU_JUMP, px, GROUND - air * 150, 285, rot=-8 * air,
                           sx=1 - .08 * air, sy=1 + .12 * air, t=t, phase=1.2, idle=.4)
            else:
                pimg = EXPR["puchu-happy"] if t > 6.6 else EXPR["puchu-idle"]
                paste_char(fr, pimg, px, GROUND, 300, sx=1 + .14 * crouch + .13 * land,
                           sy=1 - .16 * crouch - .15 * land,
                           blink=BLINK["puchu"] if pimg is EXPR["puchu-idle"] else None,
                           t=t, phase=1.2, bob=2)
            closure(d, t, 7.55, px, GROUND - 16, 105)
        elif t < 11.25:  # pacing walk cycle, direction flips
            ph = (t - 8) / 3.25
            px = 225 + math.sin(ph * math.pi * 2) * 58
            facing_right = math.cos(ph * math.pi * 2) > 0
            ground_shadow(d, px, GROUND, 172)
            paste_char(fr, cycle(PUCHU_WALK, t, 10), px, GROUND, 252, flip=not facing_right,
                       t=t, phase=1.2, idle=.25, bob=2.5)
        else:  # idea: crouch -> big hop overshoot -> squash land
            crouch = pulse(t, 11.25, 11.5)
            air = pulse(t, 11.5, 12.35)
            land = pulse(t, 12.35, 12.8)
            height_shadow(d, 225, GROUND - air * 185, 186, 112)  # idea-hop shadow by height
            if air > 0.02:
                paste_char(fr, PUCHU_JUMP, 225, GROUND - air * 185, 292, rot=-12 * air + math.sin(t * 9) * 3,
                           sx=1 - .09 * air, sy=1 + .14 * air, t=t, phase=1.2, idle=.4)
                stars(d, 225, GROUND - 360, 100, t)
            else:
                pimg = EXPR["puchu-happy"] if t > 12.3 else EXPR["puchu-confused"]
                hop_bob = abs(math.sin(t * 6)) * 9 if t > 12.8 else 0
                paste_char(fr, pimg, 225, GROUND - hop_bob, 302, sx=1 + .15 * crouch + .14 * land,
                           sy=1 - .17 * crouch - .16 * land, t=t, phase=1.2)
                if t > 12.8: stars(d, 225, GROUND - 335, 92, t)
            closure(d, t, 12.35, 225, GROUND - 16, 115)

    elif t < 22:  # TRY1 hand fan -> puff ball roll
        locked_set(fr, d, t, handfan=False)
        branch(d, 320, 260, t)
        hanging_mangoes(fr, t)
        laugh = t > 17.6 and int((t - 17.6) / 0.85) % 2 == 0
        rock = math.sin(t * 13) * 2.8 if laugh else 0
        hopb = bounce(seg(t, 17.8, 20.5)) * 36 if t > 17.8 else 0
        height_shadow(d, 540, GROUND - hopb, 214, 112)
        paste_char(fr, EXPR["arif-laughing"] if laugh else (EXPR["arif-confused"] if 15.5 < t < 17.6 else EXPR["arif-idle"]),
                   540, GROUND - hopb, 470, rot=rock,
                   blink=BLINK["arif"] if t <= 15.5 else None, t=t, phase=.4, bob=2 if laugh else 0)
        if t < 16.5:  # fanning own belly, puff pulsing
            puff = 1 + .3 * ease_out(seg(t, 14.6, 16.5)) + .035 * math.sin(t * 11)
            ground_shadow(d, 225, GROUND, 185 * puff)
            paste_char(fr, EXPR["puchu-angry"], 225 + math.sin(t * 11) * 3, GROUND, int(300 * puff),
                       sx=puff, sy=2 - puff, rot=math.sin(t * 5.5 - .7) * 3, t=t, phase=1.2, idle=.5)
            ang = -38 + math.sin(t * 13) * 36
            pick = ease_out(seg(t, 14.0, 14.6))   # pickup from ground rest
            fx, fy = lerp(282, 332, pick), lerp(GROUND - 30, 832, pick)
            fang = lerp(68, ang, pick)
            if pick >= 1:
                draw_handfan(fr, fx, fy, fang - 16, alpha=.35)  # motion ghost
            draw_handfan(fr, fx, fy, fang, state="held" if pick > .5 else "ground")
            wind(d, 332, 862, t, n=3, direction=-1, span=165)
        elif t < 19.6:  # roll: trail ghosts, bounce squash, dust
            drop = ease_in(seg(t, 16.5, 16.95))  # hand fan drops to rest
            draw_handfan(fr, lerp(332, 282, drop), lerp(832, GROUND - 30, drop),
                         lerp(-38, 68, drop), state="ground" if drop > .5 else "held")
            p = ease_inout(seg(t, 16.5, 19.6))
            px = lerp(225, 428, p)
            lift = bounce(seg(t, 16.5, 19.6)) * 92
            py = GROUND - lift
            ground_q = clamp(1 - lift / 46)               # squash near ground contact
            height_shadow(d, px, py, 202, 112)   # roll-bounce shadow by height
            for k in (3, 2, 1):                            # motion trail
                pp = ease_inout(seg(t - k * .055, 16.5, 19.6))
                paste_char(fr, EXPR["puchu-confused"], lerp(225, 428, pp),
                           GROUND - bounce(seg(t - k * .055, 16.5, 19.6)) * 92, 332,
                           rot=-pp * 345, sx=1 + .1 * ground_q, sy=1 - .12 * ground_q,
                           t=t, phase=1.2, idle=0, alpha=.16 * (4 - k) / 3)
            paste_char(fr, EXPR["puchu-confused"], px, py, 332, rot=-p * 345,
                       sx=1 + .12 * ground_q, sy=1 - .14 * ground_q, t=t, phase=1.2, idle=.3)
            speed_lines(d, px, py - 150, t, direction=1, n=5)
            burst_leaves(d, t, 16.6, 300, 760, n=6)
            dust(d, px - 70, GROUND, t, 17.4, n=5); dust(d, px - 40, GROUND, t, 18.6, n=5)
        else:  # dizzy settle wobble
            draw_handfan(fr, 282, GROUND - 30, 68, state="ground")
            closure(d, t, 19.6, 428, GROUND - 20, 120)
            wob = math.sin(t * 7) * 6 * max(.25, 1 - (t - 19.6) / 2.4)
            ground_shadow(d, 428, GROUND, 185)
            paste_char(fr, EXPR["puchu-confused"] if t < 20.9 else EXPR["puchu-happy"], 428, GROUND, 308,
                       rot=wob, t=t, phase=1.2, bob=2)
            stars(d, 428, GROUND - 345, 92, t)

    elif t < 32:  # TRY2 table fan blows Puchu backward into basket
        basket_rock = (math.sin(t * 6.5) * 4 * seg(t, 24.5, 26.6) if t < 26.6
                       else math.sin((t - 26.6) * 10) * 5 * math.exp(-(t - 26.6) * 2.2))
        locked_set(fr, d, t, fan_on=t > 22.6, basket_rot=basket_rock)  # bg layer
        hx, hy = FAN_X, FAN_Y
        branch(d, 330, 255, t)
        hanging_mangoes(fr, t)
        # Arif watches, steps back with walk cycle, shocked
        if 25.4 < t < 26.3:
            ax = lerp(545, 592, ease_inout(seg(t, 25.4, 26.3)))
            ground_shadow(d, ax, GROUND, 205)
            paste_char(fr, cycle(ARIF_WALK, t, 9), ax, GROUND, 462, t=t, phase=.4, idle=.25, bob=3)
        else:
            ax = 592 if t >= 26.3 else 545
            shocked = 25.5 < t < 28.2
            ground_shadow(d, ax, GROUND, 212)
            paste_char(fr, EXPR["arif-shocked"] if shocked else EXPR["arif-idle"], ax, GROUND, 462,
                       rot=math.sin(t * 9) * 1.6 if shocked else 0,
                       blink=BLINK["arif"] if not shocked else None, t=t, phase=.4)
        if t < 23.2:  # Puchu braces, anticipation lean-in
            lean = seg(t, 22.2, 23.2)
            ground_shadow(d, 320, GROUND, 175)
            paste_char(fr, EXPR["puchu-angry"], 320, GROUND, 300, rot=-9 * lean,
                       sx=1 + .08 * lean, sy=1 - .09 * lean, t=t, phase=1.2)
        elif t < 26.6:  # scrambling run-cycle slide backward in gusts
            p = seg(t, 23.2, 26.6) ** 1.55
            gust = math.sin(t * 4.6) * 13 * p
            px = lerp(320, 382, p) + gust  # toward basket SIDE
            height_shadow(d, px, GROUND - abs(math.sin(t * 15)) * 10, 178, 110)
            paste_char(fr, cycle(PUCHU_RUN, t, 15), px, GROUND - abs(math.sin(t * 15)) * 10, 258,
                       flip=True, rot=10 + p * 14, t=t, phase=1.2, idle=.2)
            wind(d, hx + 110, 800, t, n=5, span=285)
            speed_lines(d, px + 40, 880, t, direction=1, n=5)
            dust(d, px - 80, GROUND, t, 24.6, n=5); dust(d, px - 60, GROUND, t, 25.8, n=5)
        else:  # lands BESIDE the basket, grounded; basket stays behind, wobbling
            settle = bounce(seg(t, 26.6, 28.2))
            land_q = pulse(t, 26.6, 27.1)
            height_shadow(d, 382, GROUND - settle * 18, 192, 112)
            paste_char(fr, EXPR["puchu-confused"], 382, GROUND - settle * 18, 312,
                       rot=math.sin(t * 4.2 - .8) * 4, sx=1 + .13 * land_q, sy=1 - .15 * land_q,
                       t=t, phase=1.2, bob=2)
            stars(d, 382, GROUND - 355, 105, t)
            wind(d, hx + 110, 800, t, n=4, span=280)
            closure(d, t, 26.6, 382, GROUND - 20, 130)

    elif t < 44:  # TRY3 banana-leaf sail flight, spiral, mangoes on Arif
        locked_set(fr, d, t, fan_on=32.4 < t < 40, leaf=False)
        hx, hy = FAN_X, FAN_Y
        shake = math.sin(t * 26) * 7 if 37.8 < t < 41.5 else math.sin(t * 2) * 2
        branch(d, 250, 330, t, shake=shake)
        # Arif tracks flight: sway + follow steps, bonk squash
        bonk = sum(pulse(t, t0 + .42, t0 + .78) for t0 in (38.75, 39.5, 40.25))
        if 42.4 < t < 43.6:  # walks to fallen M1 to pick it up
            ax = lerp(470, 312, ease_inout(seg(t, 42.4, 43.6)))
            ground_shadow(d, ax, GROUND, 210)
            paste_char(fr, cycle(ARIF_WALK, t, 9), ax, GROUND, 472, flip=True,
                       t=t, phase=.4, idle=.25, bob=3)
        elif t >= 43.6:  # crouch + lift M1 (closure beat before tag)
            crouch = pulse(t, 43.6, 44.0)
            ground_shadow(d, 312, GROUND, 218)
            paste_char(fr, EXPR["arif-confused"], 312, GROUND, 475,
                       sx=1 + .1 * crouch, sy=1 - .14 * crouch, t=t, phase=.4)
            closure(d, t, 43.55, 312, GROUND - 24, 105)
        elif 34.2 < t < 35.6:
            ax = lerp(470, 522, ease_inout(seg(t, 34.2, 35.6)))
            ground_shadow(d, ax, GROUND, 210)
            paste_char(fr, cycle(ARIF_WALK, t, 9), ax, GROUND, 472, t=t, phase=.4, idle=.25, bob=3)
        else:
            ax = 522 if 35.6 <= t < 38.6 else 470
            if 38.6 <= t: ax = 470
            shocked = t > 38.6 and int((t - 38.6) / 0.9) % 2 == 0
            ground_shadow(d, ax, GROUND, 215)
            paste_char(fr, EXPR["arif-shocked"] if shocked else (EXPR["arif-confused"] if t > 38.6 else EXPR["arif-idle"]), ax, GROUND, 475,
                       rot=math.sin(t * 2.2 - .6) * 2.2, sx=1 + .1 * bonk, sy=1 - .12 * bonk,
                       blink=BLINK["arif"] if not shocked else None, t=t, phase=.4)
        if t < 33.0:  # anticipation: leaf bends/tugs + Puchu crouches, THEN lift
            anticip = seg(t, 32.0, 32.35)              # wind tug builds
            p_lift = seg(t, 32.3, 33.0)
            lift = p_lift * (0.7 + 0.3 * ease_inout(p_lift))  # spring, no burst
            bend = anticip * (1 - lift)                # bend releases as it lifts
            crouch = seg(t, 32.05, 32.55)              # crouch BEFORE lift
            ground_shadow(d, 300, GROUND, 185)
            lx0, ly0 = 640 - 16 * anticip, 700 + 12 * anticip   # tugged plant spot
            draw_leaf(fr, lerp(lx0, 272, lift), lerp(ly0, GROUND - 329, lift),
                      lerp(-38 - 14 * bend, -16, lift) + math.sin(t * 5) * 5 * (1 - lift),
                      lerp(0.72, 1.02, lift),
                      flap=math.sin(t * 9) * .85 * bend + math.sin(t * 6) * .5 * lift,
                      state="plant" if lift <= 0 else "lift")
            paste_char(fr, EXPR["puchu-angry"],
                       300 + math.sin(t * 20) * 2.5 * bend, GROUND, 300,
                       rot=5 * bend, sx=1 + .15 * crouch,
                       sy=1 - .18 * crouch, t=t, phase=1.2)
            wind(d, hx + 105, 800, t, n=5, span=230)
        elif t < 38.2:  # spiral flight, stretch, trail, leaf lag+flap
            p = seg(t, 33.0, 38.2); e = ease_inout(p)
            def flight_pos(tt):
                pp = seg(tt, 33.0, 38.2); ee = ease_inout(pp)
                return (lerp(300, 500, ee) + math.sin(pp * math.pi * 4) * 95 * (1 - pp),
                        lerp(GROUND - 300, 472, back_out(pp, 1.2)) + math.cos(pp * math.pi * 4) * 42 * (1 - pp), pp)
            px, py, _ = flight_pos(t)
            height_shadow(d, px, py, 198, 115)   # leaf-flight shadow by height, anchored X
            for k in (3, 2, 1):
                gx, gy, gp = flight_pos(t - k * .06)
                paste_char(fr, PUCHU_JUMP, gx, gy, 300, rot=-14 + math.sin(gp * math.pi * 4) * 18,
                           t=t, phase=1.2, idle=0, alpha=.13 * (4 - k) / 3)
            leaf_rot = -24 + math.sin(t * 6 - 1.1) * 15      # secondary lag behind body
            join = ease_out(seg(t, 33.0, 33.8))  # leaf joins flight, no jump
            draw_leaf(fr, lerp(272, px - 58, join), lerp(GROUND - 329, py - 218, join),
                      lerp(-16, leaf_rot, join), lerp(1.02, 1.06, join),
                      flap=math.sin(t * 8.5), state="sail")
            stretch = 1 + .13 * math.sin(p * math.pi)
            paste_char(fr, PUCHU_JUMP, px, py, 302, rot=-14 + math.sin(p * math.pi * 4) * 19,
                       sx=2 - stretch, sy=stretch, t=t, phase=1.2, idle=.35)
            wind(d, 240, 690, t, n=5, span=260)
            speed_lines(d, px, py - 130, t, direction=-1, n=6)
            burst_leaves(d, t, 36.8, 480, 330, n=8)
        else:  # stuck on branch, pendulum + struggle wiggle
            sway = math.sin(t * 3.2) * 8
            wiggle = math.sin(t * 15) * 5 * (0.4 + 0.6 * abs(math.sin(t * .9)))
            draw_leaf(fr, 468, 302 + sway * .4, 32 + math.sin(t * 3.2 - 1.0) * 9, .95,
                        flap=math.sin(t * 5) * .6, state="branch")
            height_shadow(d, 520 + sway * 1.6, 562 + sway, 192, 112)  # pendulum, anchored X
            closure(d, t, 38.2, 520, 560, 120)
            paste_char(fr, EXPR["puchu-confused"], 520 + sway * 1.6, 562 + sway, 315,
                       rot=158 + sway + wiggle, t=t, phase=1.2, idle=.5)
            burst_leaves(d, t, 38.3, 500, 360, n=8)
        for i, mid in enumerate(("M1", "M2", "M3")):
            t0 = MANGO_FALL_T[mid]
            hx0, hy0, r = MANGO_HANG[mid]
            sway = mango_sway(t, i, 1 + 0.9 * seg(t, t0 - 0.8, t0))  # builds pre-detach
            rest_x, rest_rot = MANGO_REST[mid], (-18, 24, -30)[i]
            bonk_x = 470 + (i - 1) * 44
            if t < t0:  # hanging at the unified base (+ branch shake)
                draw_mango(fr, mid, hx0 + sway + shake,
                           hy0 + abs(math.cos(t * 2.6 + i)) * 4, r,
                           rot=sway * 1.2, state="hanging")
            elif t < t0 + .42:  # falls FROM its exact hanging spot onto Arif
                fp = seg(t, t0, t0 + .42)
                sx0 = hx0 + mango_sway(t0, i, 1.9) + (math.sin(t0 * 26) * 7
                      if 37.8 < t0 < 41.5 else math.sin(t0 * 2) * 2)
                sy0 = hy0 + abs(math.cos(t0 * 2.6 + i)) * 4
                draw_mango(fr, mid, lerp(sx0, bonk_x, ease_in(fp)),
                           lerp(sy0, GROUND - 502, fp * fp), r,
                           rot=lerp(mango_sway(t0, i, 1.9) * 1.2, (i - 1) * 40, fp),
                           sx=1 - .16 * fp, sy=1 + .22 * fp, state="falling")
            elif t < t0 + 1.35:  # bounce/roll to ground rest, rotation settles
                bp = seg(t, t0 + .42, t0 + 1.35)
                sq = pulse(t, t0 + .42, t0 + .72) + pulse(t, t0 + 1.05, t0 + 1.35)
                draw_mango(fr, mid, lerp(bonk_x, rest_x, ease_out(bp)),
                           lerp(GROUND - 502, GROUND - 32, bp) - bounce(bp) * 110, r,
                           rot=lerp((i - 1) * 40, rest_rot, ease_out(bp)),
                           sx=1 + .18 * sq, sy=1 - .2 * sq, state="bounce")
                closure(d, t, t0 + .42, bonk_x, GROUND - 500, 95)
            else:  # ground rest (M1 lifted by Arif 43.5-44)
                if mid == "M1" and t > 43.5:
                    lp = ease_inout(seg(t, 43.5, 44.0))
                    draw_mango(fr, mid, lerp(rest_x, 392, lp),
                               lerp(GROUND - 32, GROUND - 238, lp), r,
                               rot=lerp(rest_rot, 0, lp), state="pickup")
                else:
                    draw_mango(fr, mid, rest_x, GROUND - 32, r, rot=rest_rot,
                               state="ground")

    elif t < 51.95:  # TAG (+ settle under outro dissolve): Arif bites, Puchu pendulum
        locked_set(fr, d, t, leaf=False)
        branch(d, 250, 330, t, shake=math.sin(t * 2) * 2)
        draw_leaf(fr, 468, 302 + math.sin(t * 3.1) * 3, 32 + math.sin(t * 3.1 - 1.0) * 9,
                  .95, flap=math.sin(t * 5) * .6, state="branch")
        draw_mango(fr, "M2", MANGO_REST["M2"], GROUND - 32, 34, rot=24, state="ground")
        draw_mango(fr, "M3", MANGO_REST["M3"], GROUND - 32, 30, rot=-30, state="ground")
        ground_shadow(d, 300, GROUND, 222)
        chew = abs(math.sin(t * 7)) if 44.3 < t < 46 else 0
        aimg = EXPR["arif-laughing"] if 48.0 < t < 49.6 else EXPR["arif-idle"]
        paste_char(fr, aimg, 300, GROUND, 480, rot=math.sin(t * 2.1 - .6) * 2 + chew * 1.5,
                   sy=1 - .03 * chew, blink=BLINK["arif"] if aimg is EXPR["arif-idle"] else None,
                   t=t, phase=.4, bob=2)
        bite = pulse(t, 44.5, 45.3) + pulse(t, 45.7, 46.4) * .8   # mango to mouth, lag rot
        mx = lerp(392, 338, bite) + math.sin(t * 2.1 - 1.2) * 5
        my = lerp(GROUND - 238, GROUND - 402, bite)
        draw_mango(fr, "M1", mx, my, 44, rot=-24 * bite + math.sin(t * 3 - 1) * 6, state="held")
        if bite > .75:  # bite notch sparkle
            stars(d, mx, my - 46, 40, t, n=4)
        settle_k = 1 - 0.75 * seg(t, 51.35, 51.9)   # outro settle decay
        sway = math.sin(t * 3.1) * 8 * settle_k
        wiggle = math.sin(t * 14) * 4 * abs(math.sin(t * .8)) * settle_k
        height_shadow(d, 545 + sway * 1.7, 578 + sway, 192, 112)
        paste_char(fr, EXPR["puchu-confused"] if t < 49.6 else EXPR["puchu-happy"],
                   545 + sway * 1.7, 578 + sway, 315, rot=162 + sway + wiggle,
                   t=t, phase=1.2, idle=.5)
        paw_print(d, 92, 205, .7, color=(110, 76, 38, 150), leaf=True)  # sky, off jaw/subtitle
        if t > 48.6:  # leaf flutters down onto Puchu face, then rests w/ sway
            lp = ease_inout(seg(t, 48.6, 49.5))
            ly = lerp(330, 502, lp) + (math.sin(t * 3.1) * 4 if lp >= 1 else 0)
            lx = lerp(612, 545, lp) + math.sin(lp * 10) * 26
            rw = 58 * (0.55 + 0.45 * abs(math.cos(lp * 7)))
            d.ellipse([lx - rw, ly - 30, lx + rw, ly + 30], fill=(70, 158, 62, 255),
                      outline=(38, 100, 36, 255), width=4)
            d.ellipse([lx - rw * .6, ly - 22, lx + rw * .3, ly + 2], fill=(104, 190, 88, 170))
            d.line([lx - rw * .9, ly, lx + rw * .9, ly], fill=(38, 104, 40, 255), width=4)
        if t > 49.6: stars(d, 545, 428, 102, t)

    else:  # OUTRO end card (dissolved in by scene_at_v6)
        return outro_frame(t)

    parallax_fg(fr, t, drift)
    return fr
def scene_at_v6(t):
    if 51.5 <= t < 51.95:      # 0.45s dissolve tag -> end card, no snap
        base = _scene_raw(t)
        return Image.blend(base, outro_frame(t), ease_inout(seg(t, 51.5, 51.95)))
    return _scene_raw(t)
v2.scene_at = scene_at_v6

def frame_at(t):
    FRAME_PROPS.clear()
    FRAME_ORDER.clear()
    _cur_t[0] = t
    v4._state["t"] = t
    if t >= 51.5:   # outro: subtitle fades WITH the dissolve (no 51.94 pop)
        scene = camera_zoom(scene_at_v6(t), t)
        d = ImageDraw.Draw(scene, "RGBA")
        foreground_grass(d, t)
        title_card(d, t)
        if t < 51.95:
            ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            v4.subtitle(ImageDraw.Draw(ov, "RGBA"), t)
            fade = 1 - ease_inout(seg(t, 51.5, 51.95))
            ov.putalpha(ov.getchannel("A").point(lambda v: int(v * fade)))
            scene.alpha_composite(ov)
        return scene.convert("RGB")
    return v2.frame_at(t)

CONTACT_TIMES = [1.5, 7.1, 9.5, 12.0, 15.6, 18.2, 25.2, 28.5, 32.3, 35.8,
                 39.6, 42.5, 46.8, 50.3, 51.7, 52.9]  # incl. anticipation+dissolve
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
    sheet.save(OUT / "contact-v6.jpg", quality=88)

def mouth_sheet():
    cols, tw, th = 4, 350, 350
    shots = [(tt, (180, 560, 540, 920) if tt == 28.4 else box)
             for tt, box in v4.MOUTH_SHOTS]  # Puchu now beside basket x382
    rows = (len(shots) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * tw, rows * (th + 26)), (24, 24, 24))
    d = ImageDraw.Draw(sheet)
    for i, (tt, box) in enumerate(shots):
        im = frame_at(tt).crop(box).resize((tw, th), Image.LANCZOS)
        x, y = (i % cols) * tw, (i // cols) * (th + 26)
        ln = v4.line_at(tt)
        vis = v4.viseme_at(ln, tt) if ln else "-"
        sheet.paste(im, (x, y + 26))
        d.text((x + 8, y + 5), f"t={tt}s viseme={vis}", fill=(255, 255, 120))
    sheet.save(OUT / "contact-v6-mouth.jpg", quality=90)

def prop_state_dump():
    """Sampled prop state table (every 1s + transitions) as JSON evidence."""
    times = [i * 1.0 for i in range(54)] + [16.7, 26.7, 32.3, 32.7, 39.0, 39.75,
                                            40.5, 41.8, 43.7, 44.2, 51.7]
    rows = []
    for tt in sorted(set(times)):
        frame_at(tt)
        rows.append({"t": tt, "props": [p for p in FRAME_PROPS
                                        if p["prop"] != "shadow"]})
    (OUT / "prop-state-v6.json").write_text(json.dumps(
        {"table": PROP_STATE_TABLE, "samples": rows}, indent=1, ensure_ascii=False))
    print("prop-state-v6.json ok")

def main():
    if "--contact" in sys.argv:
        contact_sheet(); mouth_sheet(); prop_state_dump()
        print("contact-v6 ok"); return
    if "--still" in sys.argv:
        tt = float(sys.argv[sys.argv.index("--still") + 1])
        frame_at(tt).save(OUT / f"still-v6-{tt}.png"); print("still", tt); return
    contact_sheet(); mouth_sheet(); prop_state_dump()
    cmd = ["ffmpeg", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
           "-r", str(FPS), "-i", "-", "-an", "-c:v", "libx264", "-pix_fmt", "yuv420p",
           "-crf", "18", "-preset", "medium", str(OUT / "video-only-v6.mp4")]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=subprocess.DEVNULL)
    for i in range(int(DUR * FPS)):
        proc.stdin.write(frame_at(i / FPS).tobytes())
        if i % 240 == 0:
            print(f"frame {i}", flush=True)
    proc.stdin.close(); proc.wait()
    print("video-only-v6 rc", proc.returncode)

if __name__ == "__main__":
    main()
