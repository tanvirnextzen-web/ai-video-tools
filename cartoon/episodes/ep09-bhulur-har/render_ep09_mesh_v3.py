#!/usr/bin/env python3
"""Ep09 mesh v3 (Tanvir): bioscope BG + exact story beats.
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
    x = int(off) % layer.width
    fr.alpha_composite(layer, (x - layer.width, y)); fr.alpha_composite(layer, (x, y))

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
    if -260 < basket_x < 980:
        r9.contact_shadow(fr, basket_x, 200)
        fr.alpha_composite(bkim, (int(basket_x - bkim.width / 2), int(GROUND - bkim.height + 8)))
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
    r9.contact_shadow(fr, ax, 205)
    r9.contact_shadow(fr, px, 200, lift=jump + bob_p)
    r9.contact_shadow(fr, bx, 205, lift=bob_b)
    if v > 60:  # dust kicked back, travels left at ground speed
        for i in range(12):
            ph = (S / 260 + i / 12) % 1
            for cx in (px - 120, bx - 60):
                x = cx - ph * v * .42; y = GROUND - 6 - ph * 52; r = 7 + ph * 19
                d.ellipse([x - r, y - r * .6, x + r, y + r * .6], fill=(198, 162, 114, int(125 * (1 - ph))))
        for i in range(7):  # speed streaks
            y = 640 + (i * 53) % 330; x = ((i * 331 - S * 1.15) % 980) - 130
            d.line([x, y, x + 90 + v * .09, y], fill=(255, 255, 255, 66), width=4)
    ln = r9.line_at(t)
    a_rot = -4 if ln and ln["speaker"] == "puchu" else 0
    p_rot = 4 if ln and ln["speaker"] == "arif" else 0
    # --- Arif ---
    if 27 <= t < 30.5:
        r9.paste2(fr, ARIF_WALK[int(t * 9) % 8], "arif-walk", ax, GROUND, 460, t, phase=1.3)
    else:
        a_img = r9.EXPR["arif-laughing"] if t > 41 else (r9.EXPR["arif-confused"] if 10 < t < 13 or 34 < t < 41 else r9.EXPR["arif-idle"])
        r9.paste2(fr, a_img, "arif-laughing" if t > 41 else "arif-idle", ax, GROUND, 470, t, rot=a_rot, phase=1.3)
    # --- Bhulu ---
    if t < 6:
        r9.paste2(fr, BHULU_R, "bhulu-bury", bx, GROUND, 305, t, rot=10 + 3 * math.sin(t * 11), phase=2.1)
    elif t < 13:
        r9.paste2(fr, r9.BHULU_FRONT, "bhulu", bx, GROUND, 340, t, phase=2.1)
    elif t < 16:
        r9.paste2(fr, r9.BHULU_S3["shocked"], "bhulu", bx, GROUND, 300, t, phase=2.1)
    elif t < 19.5:  # trots behind Puchu, facing left
        r9.paste2(fr, BHULU_L, "bhulu-run", bx, GROUND - abs(math.sin(t * 9)) * 10, 295, t, phase=2.1)
    elif chase:
        r9.paste2(fr, BHULU_R, "bhulu-run", bx, GROUND - 22 - bob_b, 285, t, rot=4, phase=2.1)
    elif t < 34:
        r9.paste2(fr, r9.BHULU_S3["angry"], "bhulu", bx, GROUND, 300, t, phase=2.1)
    elif t > 41:
        r9.paste2(fr, r9.BHULU_S3["happy"], "bhulu", bx, GROUND, 300, t, phase=2.1)
    else:
        r9.paste2(fr, r9.BHULU_FRONT, "bhulu", bx, GROUND, 340, t, phase=2.1)
    # --- Puchu ---
    p_bottom = GROUND - jump - bob_p + (125 if 30.2 < t < 34 else 0)
    if chase:
        frame = r9.PUCHU_RUN[int(S / 95) % 4]      # stride locked to ground travel
        r9.paste2(fr, frame, "puchu-run", px, p_bottom, 285, t, rot=3, sy=psy, phase=.2)
    elif 6 <= t < 13:
        r9.paste2(fr, PUCHU_R, "puchu-dig", px, GROUND, 320, t, rot=11 + 2.5 * math.sin(t * 13), sy=psy, phase=.2)
    elif t > 46:
        r9.paste2(fr, r9.EXPR["puchu-wave"], "puchu-wave", px, p_bottom, 330, t, rot=p_rot, sy=psy, phase=.2)
    elif 34 < t < 41:
        r9.paste2(fr, r9.EXPR["puchu-confused"], "puchu-confused", px, p_bottom, 330, t, rot=p_rot, sy=psy, phase=.2)
    else:
        r9.paste2(fr, r9.EXPR["puchu-idle"], "puchu-idle", px, p_bottom, 330, t, rot=p_rot, sy=psy, phase=.2)
    # dirt particles: bury (Bhulu paws) + dig (toward Arif)
    if 2.2 < t < 5.6 or 7 < t < 13:
        src = mound_x; dst = bx - 60 if t < 6 else ax + 40
        for i in range(10):
            ph = (t * 2.2 + i / 14) % 1
            x = r9.lerp(src, dst, ph); y = GROUND - 55 - math.sin(ph * math.pi) * 165
            d.ellipse([x - 6, y - 6, x + 6, y + 6], fill=(140, 95, 55, 230))
    # --- bone: exact story states ---
    if t < 1.6:      # in Bhulu's mouth, head lowering
        k = r9.seg(t, 0.9, 1.6); state = "bury-mouth"
        bx2 = r9.lerp(bx + 126, mound_x, k); by2 = r9.lerp(GROUND - 238, GROUND - 66, k)
        r9.bone_draw(fr, bx2, by2, rot=r9.lerp(-6, 24, k), scale=.78)
    elif t < 2.6:    # dropped into hole
        k = r9.seg(t, 1.6, 2.6); state = "bury-drop"
        bx2, by2 = mound_x, r9.lerp(GROUND - 66, GROUND - 26, k)
        r9.bone_draw(fr, bx2, by2, rot=24 + 14 * k, scale=.92 - .14 * k)
    elif t < 11:     # buried, tip disappears under mound
        state = "buried"; bx2, by2 = mound_x, GROUND - 24
        if t < 4.2: r9.bone_draw(fr, bx2 + 26, by2 - 6, rot=38, scale=.55)
    elif t < 13:     # dug out, emerging tilted
        k = r9.ease_out(r9.seg(t, 11, 13)); state = "emerging"
        bx2 = r9.lerp(mound_x, px + 96, k); by2 = r9.lerp(GROUND - 30, GROUND - 168, k)
        r9.bone_draw(fr, bx2, by2, rot=r9.lerp(38, -8, k), scale=.8 + .12 * k)
    elif t < 27:     # GRIPPED IN PUCHU'S MOUTH
        state = "mouth-grip"
        if chase:    # run pose muzzle, rotates with head bob
            bx2 = px + 196; by2 = p_bottom - 176
            r9.bone_draw(fr, bx2, by2, rot=-7 + 7 * math.sin(S / 58), scale=.95)
        else:        # front pose mouth anchor (.42,.43 of sprite)
            im = r9.EXPR["puchu-idle"]; w_ = 330 * im.width / im.height
            bx2 = px + (.42 - .5) * w_; by2 = p_bottom - 330 + .43 * 330
            r9.bone_draw(fr, bx2, by2, rot=-5 + 3 * math.sin(t * 5), scale=.92)
    elif t < 34:     # tip sticking out of basket
        state = "basket"; bx2, by2 = basket_x + 58, GROUND - 268
        r9.bone_draw(fr, bx2, by2, rot=52, scale=.8)
    elif t < 41:     # arc to Arif's head, rests there
        state = "head"; k = r9.seg(t, 34, 35.4)
        bx2 = r9.lerp(basket_x + 58, ax + 6, r9.ease_out(k))
        by2 = r9.lerp(GROUND - 268, GROUND - 452, k) - math.sin(k * math.pi) * 130
        r9.bone_draw(fr, bx2, by2, rot=r9.lerp(52, -14, k) + (0 if k >= 1 else 160 * k), scale=.85)
    else:            # shared halves on ground before each
        state = "shared"; bx2, by2 = px + 60, GROUND - 26
        r9.bone_draw(fr, px + 96, GROUND + 16, rot=-12, scale=.8)
        r9.bone_draw(fr, bx - 96, GROUND + 16, rot=12, scale=.8)
    FRAME_PROPS.append({"t": round(t, 3), "prop": "bone", "state": state,
                        "x": round(float(bx2), 1), "y": round(float(by2), 1),
                        "scroll": round(S, 1), "vel": round(v, 1)})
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

def render_chunk(idx, nchunks):
    n = int(r9.DUR * r9.FPS); per = (n + nchunks - 1) // nchunks
    a, b = idx * per, min(n, (idx + 1) * per)
    out = OUT / f"seg-v3-{idx}.mp4"
    cmd = ["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
           "-s", f"{W}x{H}", "-r", str(r9.FPS), "-i", "-", "-c:v", "libx264",
           "-pix_fmt", "yuv420p", "-crf", "19", str(out)]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for i in range(a, b): p.stdin.write(r9.frame_at(i / r9.FPS).convert("RGB").tobytes())
    p.stdin.close(); p.wait(); assert p.returncode == 0
    (OUT / f"props-v3-{idx}.json").write_text(json.dumps(FRAME_PROPS))
    print("chunk", idx, a, b, flush=True)

def main():
    if len(sys.argv) > 2 and sys.argv[1] == "chunk":
        render_chunk(int(sys.argv[2]), int(sys.argv[3])); return
    nch = 4
    procs = [subprocess.Popen([sys.executable, __file__, "chunk", str(i), str(nch)]) for i in range(nch)]
    for p in procs: assert p.wait() == 0
    lst = OUT / "seg-v3.txt"
    lst.write_text("".join(f"file 'seg-v3-{i}.mp4'\n" for i in range(nch)))
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(lst),
                    "-c", "copy", str(OUT / "video-only-mesh-v3.mp4")], check=True)
    frames = []
    for i in range(nch):
        frames += json.loads((OUT / f"props-v3-{i}.json").read_text())
        (OUT / f"seg-v3-{i}.mp4").unlink(); (OUT / f"props-v3-{i}.json").unlink()
    lst.unlink()
    frames.sort(key=lambda f: f["t"])
    (OUT / "prop-state-v3.json").write_text(json.dumps(
        {"table": PROP_TABLE, "frames": frames}, ensure_ascii=False, indent=1))
    times = [0.8, 2.1, 4.5, 9, 12, 15, 18, 21.5, 23.5, 25.5, 29.5, 32, 35, 38, 44, 48]
    sheet = Image.new("RGB", (960, 1704), (20, 20, 20))
    for i, tt in enumerate(times):
        sheet.paste(r9.frame_at(tt).convert("RGB").resize((240, 426)), ((i % 4) * 240, (i // 4) * 426))
    sheet.save(OUT / "contact-mesh-v3.jpg", quality=85)
    print("mesh v3 video-only done; scroll chase", round(scroll(20.5)), round(scroll(26.5)),
          round(scroll(28.5)), "vel@23", round(vel(23)))

if __name__ == "__main__": main()
