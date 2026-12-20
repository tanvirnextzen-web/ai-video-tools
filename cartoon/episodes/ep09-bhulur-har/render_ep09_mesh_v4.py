#!/usr/bin/env python3
"""Ep09 mesh v4 (Tanvir): bioscope BG + exact story beats.
- BG scroll is velocity-driven: S(t)=integral of camera velocity v(t).
  Ground layer depth 1.0 moves at exactly run speed v, FG 1.35 faster,
  mid .55 / hills .25 / sky .12 slower. World props (mound, basket,
  Arif) are world-anchored: x_screen = x_world - S(t) during chase.
  Run-cycle phase and dust are tied to S(t), not wall time.
- Story: Bhulu carries bone in mouth -> drops in hole -> buries it
  (mound grows over) -> Puchu digs it out (bone emerges) -> grabs it
  IN MOUTH (front, then run pose, rotates with head bob) -> chase ->
  basket hide (bone tip out) -> flip, bone arcs to Arif head -> share.
- Best poses re-mesh-rigged: bhulu-right/puchu-right side poses for
  bury/dig, S5 run cycle chase, arif walk cycle re-entry.
Fast render: 4 parallel chunk processes, concat."""
import json, math, subprocess, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import render_ep09_mesh as mesh
import render_ep09 as r9

OUT = Path(__file__).parent
ROOT = Path(__file__).resolve().parents[2]
W, H, GROUND = r9.W, r9.H, r9.GROUND
load = lambda p: Image.open(ROOT / p).convert("RGBA")

# ---------- velocity-driven bioscope scroll ----------
V_KEYS = [(0, 0), (19.5, 0), (20.5, 640), (22, 740), (24, 680),
          (25.5, 780), (26.5, 620), (28.5, 0), (52, 0)]  # px/s, ground speed
def vel(t):
    if t <= V_KEYS[0][0]: return V_KEYS[0][1]
    for (t0, v0), (t1, v1) in zip(V_KEYS, V_KEYS[1:]):
        if t0 <= t < t1: return r9.lerp(v0, v1, r9.ease_inout(r9.seg(t, t0, t1)))
    return V_KEYS[-1][1]
_DT = 0.01
_S = [0.0]
for _i in range(int(52 / _DT)):
    _S.append(_S[-1] + vel(_i * _DT) * _DT)
def scroll(t):  # world px travelled; BG offset = -S*depth
    i = min(max(t / _DT, 0), len(_S) - 1.001); j = int(i)
    return r9.lerp(_S[j], _S[j + 1], i - j)

# ---------- BG layers (from v2, locked Shimulpara plates) ----------
def fade_y(im, top=0, bottom=0):
    a = np.asarray(im.getchannel("A")).astype(np.float32); h = im.height
    if top: a[:top] *= np.linspace(0, 1, top)[:, None]
    if bottom: a[h-bottom:] *= np.linspace(1, 0, bottom)[:, None]
    im.putalpha(Image.fromarray(a.astype(np.uint8))); return im
def mirror_tile(im, total_w):
    tile = Image.new("RGBA", (im.width * 2, im.height), (0, 0, 0, 0))
    tile.alpha_composite(im, (0, 0))
    tile.alpha_composite(im.transpose(Image.FLIP_LEFT_RIGHT), (im.width, 0))
    out = Image.new("RGBA", (total_w, im.height), (0, 0, 0, 0))
    for x in range(0, total_w, tile.width): out.alpha_composite(tile, (x, 0))
    return out
def stitch(crops, height, feather=140):
    parts = [im.resize((int(im.width * height / im.height), height), Image.LANCZOS) for im in crops]
    total = sum(p.width for p in parts) - feather * (len(parts) - 1)
    out = Image.new("RGBA", (total, height), (0, 0, 0, 0)); x = 0
    for i, p in enumerate(parts):
        if i:
            a = np.asarray(p.getchannel("A")).astype(np.float32)
            a[:, :feather] *= np.linspace(0, 1, feather)[None, :]
            p.putalpha(Image.fromarray(a.astype(np.uint8))); x -= feather
        out.alpha_composite(p, (x, 0)); x += p.width
    return out

uthan = load("assets-library/backgrounds/bg-uthan-new.png")
rasta = load("assets-library/backgrounds/bg-gramer-rasta-new.png")
chadokan = load("assets-library/backgrounds/bg-cha-dokan-new.png")
sky = mirror_tile(rasta.crop((0, 0, 1920, 430)).resize((2160, 760), Image.LANCZOS), 4320)
sky = sky.filter(ImageFilter.GaussianBlur(5))
hills = Image.new("RGBA", (4320, 260), (0, 0, 0, 0)); hd = ImageDraw.Draw(hills)
for i in range(9):
    cx, r = i * 520 + 180, 340 + (i % 3) * 90
    hd.ellipse([cx - r, 260 - r * .62, cx + r, 260 + r * .4], fill=(120, 170, 105, 255))
hills = hills.filter(ImageFilter.GaussianBlur(14))
mid = stitch([uthan.crop((0, 60, 1920, 780)), chadokan.crop((0, 90, 1920, 800)),
              rasta.crop((0, 70, 1920, 740))], 640)
mid = fade_y(mid.filter(ImageFilter.GaussianBlur(1.1)), top=110, bottom=70)
ground = fade_y(mirror_tile(uthan.crop((0, 690, 1920, 1080)).resize((1440, 580), Image.LANCZOS), 4320), top=90)
fg = mirror_tile(load("assets-library/backgrounds/fg-uthan-bottomstrip.png").resize((870, 430), Image.LANCZOS), 4350)
fg = fg.filter(ImageFilter.GaussianBlur(1.6))

def blit_wrap(fr, layer, y, off):
    # crop only the visible window (fast); identical wrap result
    start = int(-off) % layer.width
    first = min(W, layer.width - start)
    fr.alpha_composite(layer.crop((start, 0, start + first, layer.height)), (0, y))
    if first < W:
        fr.alpha_composite(layer.crop((0, 0, W - first, layer.height)), (first, y))

def ground_detail(d, t, depth, ybase, n, seed0, col, sz):
    """World-anchored stones/tufts repeating; speed = v*depth exactly."""
    S = scroll(t) * depth; span = W + 240
    for k in range(n):
        x = ((k * 173 + seed0 - S) % span) - 120
        y = ybase + ((k * 67 + seed0) % 90)
        s = sz * (0.7 + (k % 4) * 0.22)
        d.ellipse([x - s, y - s * .35, x + s, y + s * .35], fill=col)
        for dx in (-0.6, 0, 0.6):
            d.line([x + dx * s, y, x + dx * s * 1.7, y - s * 1.5], fill=(86, 138, 62, 200), width=3)

def parallax_bg(t):
    S = scroll(t)
    fr = Image.new("RGBA", (W, H), (168, 216, 240, 255))
    blit_wrap(fr, sky, -40, -S * .12)
    blit_wrap(fr, hills, 560, -S * .25)
    blit_wrap(fr, mid, 300, -S * .55 - 700)
    blit_wrap(fr, ground, 745, -S * 1.0)
    d = ImageDraw.Draw(fr, "RGBA")
    ground_detail(d, t, 1.0, GROUND + 26, 9, 40, (150, 118, 82, 160), 13)
    return fr

# ---------- re-mesh best poses: rig/angle extensions ----------
BHULU_R = load("assets-library/characters/bhulu-right.png")
BHULU_L = load("assets-library/characters/bhulu-left.png")
PUCHU_R = load("assets-library/characters/puchu-right.png")
ARIF_WALK = [r9.v2.despill(load(f"assets-library/characters/arif-walk-s5-{i}.png")) for i in range(1, 9)]
_orig_rig, _orig_ang = mesh.rig_type, mesh.angles_for
def rig_type3(name, img):
    if name in ("bhulu-bury", "bhulu-run", "puchu-dig"): return "quadside"
    return _orig_rig(name, img)
def angles3(name, rig, t, phase):
    a = _orig_ang(name, rig, t, phase)
    if name == "bhulu-bury" and t < 6:      # head down, front paws dig/pat
        d = math.sin(t * 11); a["head"] += 20 + 6 * d; a["legF"] += 17 * d; a["body"] += 6
    if name == "puchu-dig" and 6 < t < 13:  # side dig, front legs rake
        d = math.sin(t * 13); a["legF"] += 20 * d; a["head"] += 14 + 5 * d; a["body"] += 7
    if name == "arif-walk" and 27 < t < 31:
        d = math.sin(t * 10); a["legL"] += 22 * d; a["legR"] -= 22 * d
        a["armL"] -= 16 * d; a["armR"] += 16 * d
    return a
mesh.rig_type, mesh.angles_for = rig_type3, angles3
mesh.GX, mesh.GY = 11, 13
_scaled_cache = {}
_orig_scaled = r9.v2.scaled
def _scaled_cached(img, h, w=None):
    k = (id(img), round(float(h)), None if w is None else round(float(w)))
    if k not in _scaled_cache: _scaled_cache[k] = _orig_scaled(img, h, w)
    return _scaled_cache[k]
r9.v2.scaled = _scaled_cached
_warp_cache = {}
_orig_warp = mesh.mesh_warp
def _warp_cached(img, name, t, phase):
    # ear/tail/head angles held on twos (12fps) -> cacheable, no constant wiggle
    th = int(t * 12) / 12
    k = (name, img.size, th, phase)
    if k not in _warp_cache:
        w, pad, rig, ang = _orig_warp(img, name, th, phase)
        _warp_cache[k] = (w, pad, rig, ang)
    w, pad, rig, ang = _warp_cache[k]
    return w.copy(), pad, rig, ang
mesh.mesh_warp = _warp_cached
r9.line_at = lambda t: next((l for l in r9.TL if l["start"] <= t < l["end"]), None)

PROP_TABLE = [("bury-mouth", 0, 1.6, "bone in bhulu mouth"), ("bury-drop", 1.6, 2.6, "bone into hole"),
 ("buried", 2.6, 11, "mound over bone"), ("emerging", 11, 13, "puchu digs bone out"),
 ("mouth-grip", 13, 27, "bone gripped in puchu mouth"), ("basket", 27, 34, "tip out of basket"),
 ("head", 34, 41, "arc to arif head"), ("shared", 41, 52, "halves shared")]
FRAME_PROPS = []

def mound(d, cx, grow):
    """Dirt mound; grow 0..1 as Bhulu buries, hole visible while open."""
    w_, h_ = 90 + 95 * grow, 24 + 52 * grow
    d.ellipse([cx - w_, GROUND - h_, cx + w_, GROUND + 20], fill=(122, 78, 42, 255))
    d.ellipse([cx - w_ * .62, GROUND - h_ * 1.45, cx + w_ * .62, GROUND + 6], fill=(148, 98, 54, 255))
    if grow < 0.85:
        d.ellipse([cx - 52, GROUND - 30 - 14 * grow, cx + 52, GROUND - 2], fill=(74, 48, 28, 255))
    for i in range(7):
        x = cx - w_ * .7 + i * w_ * .23; y = GROUND - h_ * (0.4 + (i % 3) * .3)
        d.ellipse([x - 7, y - 5, x + 7, y + 5], fill=(120, 80, 45, 220))

def scene(t):
    S, v = scroll(t), vel(t)
    fr = parallax_bg(t); d = ImageDraw.Draw(fr, "RGBA")
    r9.birds(d, t); r9.falling_leaves_ambient(d, t, n=9, wind=min(v / 300, 2.4))
    # world anchors: mound/basket fixed in world, screen x shifts by -S
    mound_x = 560 - S
    basket_x = 545 + (scroll(28.5) - S) if t < 34 else 545
    grow = r9.seg(t, 2.4, 5.2) if t < 11 else 1 - .45 * r9.seg(t, 11, 13)
    if -220 < mound_x < 940: mound(d, mound_x, grow)
    bk = r9.scaled(r9.BASKET, 300)
    brot = 160 * r9.seg(t, 34, 36) if t >= 34 else 0
    bkim = bk.rotate(brot, resample=Image.BICUBIC, expand=True) if brot else bk
    basket_xy = (int(basket_x - bkim.width / 2), int(GROUND - bkim.height + 8))
    if -260 < basket_x < 980: fr.alpha_composite(bkim, basket_xy)  # basket BACK layer
    # --- character tracks ---
    px = r9.track(t, [(0, 300), (6, 300), (7.5, 415), (13, 415), (14.5, 360), (19.5, 360),
                      (20.5, 445), (27, 445), (28.5, 470), (30, 545), (34, 545), (37, 430), (41, 330), (52, 330)])
    if 20.5 < t < 27: px += math.sin((t - 20.5) * 2.1) * 26          # surge
    ax = r9.track(t, [(0, 155), (19.5, 185), (27, 185), (30.5, 200), (52, 200)])
    if 19.5 <= t < 27: ax = 185 - (S - scroll(19.5))                  # world-anchored, exits left
    elif 27 <= t < 30.5: ax = r9.lerp(-90, 200, r9.ease_out(r9.seg(t, 27, 30.5)))  # walks back in
    bx = r9.track(t, [(0, 405), (6, 405), (7.5, 625), (16, 625), (19.5, 215), (20.5, 205),
                      (27, 205), (28.5, 300), (34, 615), (37, 590), (41, 565), (52, 565)])
    if 20.5 < t < 27: bx += math.sin((t - 20.5) * 2.1 - 1.1) * 34     # almost catches
    chase = 19.5 < t < 28.5
    jump = abs(math.sin(r9.seg(t, 29, 30.2) * math.pi)) * 120 if 29 < t < 30.2 else 0
    psy = 1 - .08 * r9.gauss(t, 13, .08) - .08 * r9.gauss(t, 34, .08) + .04 * r9.gauss(t, 13.2, .07)
    bob_p = abs(math.sin(S / 58)) * 16 if chase else 0
    bob_b = abs(math.sin(S / 58 - 1.2)) * 13 if chase else 0
    if -260 < basket_x < 980: r9.contact_shadow(fr, basket_x, 210)
    if -220 < mound_x < 940: r9.contact_shadow(fr, mound_x, 230)
    r9.contact_shadow(fr, ax, 205)
    r9.contact_shadow(fr, px, 200, lift=jump + bob_p)
    r9.contact_shadow(fr, bx, 205, lift=bob_b)
    if v > 60:  # dust kicked back, travels left at ground speed
        for i in range(12):
            ph = (S / 260 + i / 12) % 1
            for cx in (px - 120, bx - 60):
                x = cx - ph * v * .42; y = GROUND - 6 - ph * 52; r = 7 + ph * 19
                d.ellipse([x - r, y - r * .6, x + r, y + r * .6], fill=(198, 162, 114, int(125 * (1 - ph))))
        # white speed streaks REMOVED (Gemini v3 fix); dust only
    ln = next((l for l in r9.TL if l["start"] <= t < l["end"]), None)
    a_rot = -4 if ln and ln["speaker"] == "puchu" else 0
    p_rot = 4 if ln and ln["speaker"] == "arif" else 0
    # --- Arif ---
    if 27 <= t < 30.5:
        r9.paste2(fr, ARIF_WALK[int(t * 9) % 8], "arif-walk", ax, GROUND, 460, t, phase=1.3)
    else:
        # same Arif pose all episode (no kneeling/laughing head pop); reaction = mesh/rot only
        a_react = -7 * r9.gauss(t, 35.4, .35) + 5 * r9.gauss(t, 11, .5)
        r9.paste2(fr, r9.EXPR["arif-idle"], "arif-idle", ax, GROUND, 470, t, rot=a_rot + a_react, phase=1.3)
    # --- Bhulu ---
    if t < 6:
        r9.paste2(fr, BHULU_R, "bhulu-bury", bx, GROUND, 305, t, rot=10 + 3 * math.sin(t * 11), phase=2.1)
    elif t < 16:
        # full-body front only (S3 bust pop-in removed); shock = head/ear mesh bounce
        r9.paste2(fr, r9.BHULU_FRONT, "bhulu", bx, GROUND - 14 * r9.gauss(t, 13.2, .3), 305, t,
                  rot=-6 * r9.gauss(t, 13.2, .35), phase=2.1)
    elif t < 19.5:  # trots behind Puchu, facing left
        r9.paste2(fr, BHULU_L, "bhulu-run", bx, GROUND - abs(math.sin(t * 9)) * 10, 295, t, phase=2.1)
    elif chase:
        r9.paste2(fr, BHULU_R, "bhulu-run", bx, GROUND - 22 - bob_b, 285, t, rot=4, phase=2.1)
    else:
        r9.paste2(fr, r9.BHULU_FRONT, "bhulu", bx, GROUND, 305, t, phase=2.1)
    # --- Puchu ---
    p_bottom = GROUND - jump - bob_p + (58 if 30.2 < t < 34 else 0)
    if chase:
        frame = r9.PUCHU_RUN[int(S / 95) % 4]      # stride locked to ground travel
        r9.paste2(fr, frame, "puchu-run", px, p_bottom, 285, t, rot=3, sy=psy, phase=.2)
    elif 6 <= t < 13:
        r9.paste2(fr, PUCHU_R, "puchu-dig", px, GROUND, 320, t, rot=11 + 2.5 * math.sin(t * 13), sy=psy, phase=.2)
    else:  # same front pose; wave/confusion via mesh paw/head, no sprite pop
        r9.paste2(fr, r9.EXPR["puchu-idle"], "puchu-idle", px, p_bottom, 330, t, rot=p_rot, sy=psy, phase=.2)
    # Z-ORDER LOCK: BG < mound < shadows < Arif < Bhulu < Puchu < basket-front < bone < dirt < FG < banner/subtitle
    if -260 < basket_x < 980:
        if 30.2 <= t < 34:
            fh = int(bkim.height * .62)  # hiding: rim/front over Puchu lower body
            fr.alpha_composite(bkim.crop((0, bkim.height - fh, bkim.width, bkim.height)),
                               (basket_xy[0], basket_xy[1] + bkim.height - fh))
    # dirt particles: bury (Bhulu paws) + dig (toward Arif)
    if 2.2 < t < 5.6 or 7 < t < 13:
        src = mound_x; dst = bx - 60 if t < 6 else ax + 40
        for i in range(10):
            ph = (t * 2.2 + i / 14) % 1
            x = r9.lerp(src, dst, ph); y = GROUND - 55 - math.sin(ph * math.pi) * 165
            d.ellipse([x - 6, y - 6, x + 6, y + 6], fill=(140, 95, 55, 230))
    # --- bone: ONE socket track, continuous handoffs, no teleport ---
    def puchu_socket(tt):
        # front mouth anchor; chase muzzle; blended across pose swap 19.5-20.3
        im = r9.EXPR["puchu-idle"]; w_ = 330 * im.width / im.height
        front = (px + (.42 - .5) * w_ + 46, p_bottom - 330 + .43 * 330)  # grip end at mouth
        run = (px + 196, p_bottom - 176)
        k = r9.ease_inout(r9.seg(tt, 19.5, 20.3))
        return (r9.lerp(front[0], run[0], k), r9.lerp(front[1], run[1], k))
    basket_socket = (basket_x + 58, GROUND - 268)
    head_socket = (ax + 6, GROUND - 452)  # resting in hair, not brow/face, not floating
    if t < 1.6:
        k = r9.ease_inout(r9.seg(t, 0.9, 1.6)); state = "bury-mouth"
        bx2 = r9.lerp(bx + 126, mound_x, k); by2 = r9.lerp(GROUND - 238, GROUND - 66, k)
        brot2, bscale = r9.lerp(-6, 24, k), .78
    elif t < 2.6:
        k = r9.ease_inout(r9.seg(t, 1.6, 2.6)); state = "bury-drop"
        bx2, by2 = mound_x, r9.lerp(GROUND - 66, GROUND - 26, k)
        brot2, bscale = 24 + 14 * k, .78
    elif t < 11:
        state = "buried"; bx2, by2 = mound_x, GROUND - 26
        brot2, bscale = 38, .78 * (1 - .55 * r9.seg(t, 2.6, 4.2))  # sinks under mound, same socket
        if bscale > .05: r9.bone_draw(fr, bx2, by2, rot=brot2, scale=bscale)
        brot2 = None
    elif t < 13:  # emerges straight into Puchu mouth socket
        k = r9.ease_out(r9.seg(t, 11, 13)); state = "emerging"
        sx_, sy_ = puchu_socket(13)
        bx2 = r9.lerp(mound_x, sx_, k); by2 = r9.lerp(GROUND - 26, sy_, k) - math.sin(k * math.pi) * 40
        brot2, bscale = r9.lerp(38, -5, k), .45 + .25 * k
    elif t < 27:
        state = "mouth-grip"; bx2, by2 = puchu_socket(t)
        brot2 = -5 + 3 * math.sin(t * 5) if not chase else -7 + 7 * math.sin(S / 58)
        bscale = .70 if not chase else .80
    elif t < 34:  # carried into basket: grip socket -> basket socket during jump/hide
        state = "basket"; k = r9.ease_inout(r9.seg(t, 27, 30.2))
        gx, gy = puchu_socket(27)
        bx2 = r9.lerp(gx, basket_socket[0], k)
        by2 = r9.lerp(gy, basket_socket[1], k) - math.sin(k * math.pi) * 70
        brot2, bscale = r9.lerp(-7, 52, k), .80 - .08 * k
    elif t < 41:
        state = "head"; k = r9.ease_inout(r9.seg(t, 34, 35.4))
        bx2 = r9.lerp(basket_socket[0], head_socket[0], k)
        by2 = r9.lerp(basket_socket[1], head_socket[1], k) - math.sin(k * math.pi) * 120
        brot2, bscale = r9.lerp(52, -14, k), .85
    elif t < 42.2:  # taken down from head to share point (no pop to ground)
        state = "shared"; k = r9.ease_inout(r9.seg(t, 41, 42.2))
        bx2 = r9.lerp(head_socket[0], (px + bx) / 2, k)
        by2 = r9.lerp(head_socket[1], GROUND - 30, k) - math.sin(k * math.pi) * 60
        brot2, bscale = r9.lerp(-14, 0, k), .85
    else:  # split into halves separating from the single socket
        state = "shared"; k = r9.ease_out(r9.seg(t, 42.2, 43.2))
        cx_ = (px + bx) / 2; bx2, by2 = cx_, GROUND - 30
        r9.contact_shadow(fr, cx_ - 96 * k, 120); r9.contact_shadow(fr, cx_ + 96 * k, 120)
        r9.bone_draw(fr, cx_ - 96 * k, GROUND - 14, rot=-12 * k, scale=.8)
        r9.bone_draw(fr, cx_ + 96 * k, GROUND - 14, rot=12 * k, scale=.8)
        brot2 = None
    if brot2 is not None:
        if by2 < GROUND - 60: r9.contact_shadow(fr, bx2, 110, lift=GROUND - by2)
        r9.bone_draw(fr, bx2, by2, rot=brot2, scale=bscale)
    FRAME_PROPS.append({"t": round(t, 3), "prop": "bone", "state": state,
                        "x": round(float(bx2), 1), "y": round(float(by2), 1),
                        "scroll": round(S, 1), "vel": round(v, 1)})
    # blink holds (2-frame eyelid lines, staggered; no sprite swap)
    for (cx_, cy_, w_, per, off) in [(ax, GROUND - 470 + 132, 26, 3.4, 0.0),
                                     (px - 26, p_bottom - 330 + 112, 22, 2.9, 1.1)]:
        if (t + off) % per < 2 / 24 and not chase:
            d.line([cx_ - w_, cy_, cx_ - 4, cy_ + 3], fill=(60, 35, 20, 255), width=5)
            d.line([cx_ + 8, cy_ + 3, cx_ + w_ + 8, cy_], fill=(60, 35, 20, 255), width=5)
    if t < 1.4: r9.stars(d, mound_x, GROUND - 110, 66, t, n=6)
    r9.paw_print(d, 650, 300, 0.55)
    blit_wrap(fr, fg, 1055, -S * 1.35)       # FG fastest = nearest
    d2 = ImageDraw.Draw(fr, "RGBA")
    ground_detail(d2, t, 1.35, GROUND + 120, 7, 210, (140, 108, 74, 150), 17)
    zoom = r9.track(t, [(0, 1.06), (13, 1.09), (20, 1.04), (27, 1.04), (41, 1.08), (52, 1.03)])
    cw, ch = W / zoom, H / zoom
    fr = fr.crop((int(W / 2 - cw / 2), int(H * .52 - ch / 2),
                  int(W / 2 + cw / 2), int(H * .52 + ch / 2))).resize((W, H), Image.BILINEAR)
    d = ImageDraw.Draw(fr, "RGBA")
    def banner(txt, y, sz=56):
        f = r9.font(sz); tw = d.textlength(txt, font=f)
        d.rounded_rectangle([(W - tw) / 2 - 28, y - 12, (W + tw) / 2 + 28, y + sz + 26], 28,
                            fill=(255, 214, 64, 248), outline=(110, 66, 28, 255), width=5)
        d.text(((W - tw) / 2, y), txt, font=f, fill=(84, 40, 8, 255))
    if t < 4: banner("ভুলুর হাড়!", 56, 62)
    if 4 <= t < 8: banner("পুচুর ভাগ?!", 56, 54)
    if 40 <= t < 44: banner("কমেন্টে বলো!", 56, 54)
    r9.subtitle(d, t)
    return fr

r9.scene = scene
def frame_at4(t):
    if t >= 49.45: return r9.outro(t)  # clear outro, nothing overlaid
    return scene(t)
r9.frame_at = frame_at4

def render_chunk(idx, nchunks):
    n = int(r9.DUR * r9.FPS); per = (n + nchunks - 1) // nchunks
    a, b = idx * per, min(n, (idx + 1) * per)
    out = OUT / f"seg-v4-{idx}.mp4"
    cmd = ["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
           "-s", f"{W}x{H}", "-r", str(r9.FPS), "-i", "-", "-c:v", "libx264",
           "-pix_fmt", "yuv420p", "-crf", "19", "-preset", "veryfast", str(out)]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for i in range(a, b): p.stdin.write(r9.frame_at(i / r9.FPS).convert("RGB").tobytes())
    p.stdin.close(); p.wait(); assert p.returncode == 0
    (OUT / f"props-v4-{idx}.json").write_text(json.dumps(FRAME_PROPS))
    print("chunk", idx, a, b, flush=True)

def main():
    if len(sys.argv) > 2 and sys.argv[1] == "chunk":
        render_chunk(int(sys.argv[2]), int(sys.argv[3])); return
    nch = 4
    procs = [subprocess.Popen([sys.executable, __file__, "chunk", str(i), str(nch)]) for i in range(nch)]
    for p in procs: assert p.wait() == 0
    lst = OUT / "seg-v4.txt"
    lst.write_text("".join(f"file 'seg-v4-{i}.mp4'\n" for i in range(nch)))
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(lst),
                    "-c", "copy", str(OUT / "video-only-mesh-v4.mp4")], check=True)
    frames = []
    for i in range(nch):
        frames += json.loads((OUT / f"props-v4-{i}.json").read_text())
        (OUT / f"seg-v4-{i}.mp4").unlink(); (OUT / f"props-v4-{i}.json").unlink()
    lst.unlink()
    frames.sort(key=lambda f: f["t"])
    (OUT / "prop-state-v4.json").write_text(json.dumps(
        {"table": PROP_TABLE, "frames": frames}, ensure_ascii=False, indent=1))
    times = [0.8, 2.1, 4.5, 9, 12, 15, 18, 21.5, 23.5, 25.5, 29.5, 32, 35, 38, 44, 48]
    sheet = Image.new("RGB", (960, 1704), (20, 20, 20))
    for i, tt in enumerate(times):
        sheet.paste(r9.frame_at(tt).convert("RGB").resize((240, 426)), ((i % 4) * 240, (i // 4) * 426))
    sheet.save(OUT / "contact-mesh-v4.jpg", quality=85)
    print("mesh v4 video-only done; scroll chase", round(scroll(20.5)), round(scroll(26.5)),
          round(scroll(28.5)), "vel@23", round(vel(23)))

if __name__ == "__main__": main()
