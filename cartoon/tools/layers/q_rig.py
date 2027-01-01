"""A three-quarter (3/4) cut-out rig for a human, built from Gemini's locked 3/4 pieces alone: there is
no 3/4 sheet, so the pieces are put together here.

    from q_rig import build
    build(CFG, D)      # D: the rig folder; writes <name>-q-rig.svg, build/rest.png, build/report.json

The figure is turned towards the viewer's RIGHT (the engine mirrors it to face left). Pieces
(assets-library/candidates/<name>-layers, see GEMINI-ACTING-PROMPTS.md Q1-Q3):
  20-q-body   r1: torso (with a neck stub), head (no face, with its neck), legs (with the feet)
  21-q-arms   r1 near, r2 far: upper arm (with the sleeve), forearm, hands relaxed / open (palm up,
              offered) / point / fist
  22-q-face   r1 eyes open, half, closed, left, right; r2 brows rest, raised, angry, sad;
              r3 mouths closed, slight, open, wide, o, smile (each piece on a patch of skin; the eye
              and mouth patches have a nose drawn on them, which places them: see _face)

How they go together (Gemini px of 20-q-body first, then one scale to the front sheet's height):
  - the torso's neck stub above its neckline is cut off; the head goes UNDER the torso, its neck's
    foot a little below the neckline, centred on the stub
  - the legs go under the torso, their waistband under the shirt's hem
  - arms hang from shoulders on the torso's silhouette, chained like the side rig's arms
    (side_rig._chain), the length a share of the figure's height; hands hang from the wrist
  - face pieces: one scale, each patch's own nose laid on the head's nose, clipped to the eyes /
    brows / mouth and matched to the head's skin

CFG:
  name, layers (the Gemini folder), slice (where to slice it), height (sheet px: the front sheet's)
  body_row (default 1), arm_len (shoulder to wrist, share of the height, default 0.215)
  head_k (the head's scale against the body, default 1), neck_in (how far the head's neck goes under
  the neckline, share of the torso's height, default 0.10), head_dx (share of the torso's height)
  legs_under_skirt: the legs piece has a skirt under a frock (Mitu): its hem at the frock's hem
  shoulder: {y (share of the torso's height below the neckline), near, far (share of the torso's
             width in from its edge)}
  face: {eyes_dy, brows_gap (share of the eye's height), mouth_dy: sheet px nudges}
  hands: {variant: col} (default relaxed 3, open 4, point 5, fist 6)
"""
import json
import numpy as np
from PIL import Image
from scipy import ndimage

import rigkit as rk
from cutout import Cut
from side_rig import RES, Piece, _load, _chain, edge_point, _over
from slice import slice_folder

FACE = {"eyes": {"open": "r1c1", "half": "r1c2", "closed": "r1c3", "left": "r1c4", "right": "r1c5"},
        "brows": {"rest": "r2c1", "raised": "r2c2", "angry": "r2c3", "sad": "r2c4"},
        "mouth": {"closed": "r3c1", "slight": "r3c2", "open": "r3c3", "wide": "r3c4", "o": "r3c5", "smile": "r3c6"}}


def _rows(m):
    ys = np.nonzero(m.any(1))[0]
    return ys.min(), ys.max()


def _mid_x(m, y0, y1):
    xs = np.nonzero(m[y0:y1 + 1].any(0))[0]
    return (xs.min() + xs.max()) / 2


def _neckline(torso):
    """(the neckline's row, the stub's middle x) of a torso with a neck stub: the first row below the
    stub where the silhouette is twice the stub's width."""
    m = torso[..., 3] > 128
    y0, y1 = _rows(m)
    w = m.sum(1)
    stub = np.median(w[y0:y0 + max(3, (y1 - y0) // 14)])
    y = y0
    while y < y1 and w[y] < 2.0 * stub:
        y += 1
    return y, _mid_x(m, y0, y0 + max(3, (y1 - y0) // 14))


def _dark_blobs(a, lum_t=0.35, min_px=30):
    """Connected dark ink shapes of a piece: [(area, (cx, cy), (x0, y0, x1, y1))], largest first."""
    al = a[..., 3] > 128
    lum = (a[..., :3].astype(np.float32) @ np.array([0.299, 0.587, 0.114], np.float32)) / 255
    lab, n = ndimage.label(al & (lum < lum_t))
    out = []
    for k, sl in enumerate(ndimage.find_objects(lab), 1):
        if sl is None:
            continue
        mk = lab[sl] == k
        area = int(mk.sum())
        if area < min_px:
            continue
        ys, xs = np.nonzero(mk)
        out.append((area, (xs.mean() + sl[1].start, ys.mean() + sl[0].start),
                    (sl[1].start, sl[0].start, sl[1].stop, sl[0].stop)))
    return sorted(out, key=lambda b: -b[0])


def _features(a):
    """A face piece's non-skin shapes (eyes: whites, irises, ink; a mouth; brows), largest first:
    [(area, (cx, cy), box)]."""
    al = a[..., 3] > 128
    m = al & ~rk.skin_like(a)
    m = ndimage.binary_opening(m, iterations=2)
    lab, n = ndimage.label(m)
    out = []
    for k, sl in enumerate(ndimage.find_objects(lab), 1):
        if sl is None:
            continue
        mk = lab[sl] == k
        ys, xs = np.nonzero(mk)
        out.append((int(mk.sum()), (xs.mean() + sl[1].start, ys.mean() + sl[0].start),
                    (sl[1].start, sl[0].start, sl[1].stop, sl[0].stop)))
    return sorted(out, key=lambda b: -b[0])


def _nose(a, where):
    """The nose drawn on a face patch: of the features in the patch's middle third (x), the one
    lowest ("bottom", an eye patch) or highest ("top", a mouth patch)."""
    W = a.shape[1]
    fs = [f for f in _features(a) if W * 0.3 < f[1][0] < W * 0.7 and f[0] > 40]
    if not fs:
        return None
    f = max(fs, key=lambda f: f[1][1]) if where == "bottom" else min(fs, key=lambda f: f[1][1])
    return f


def _head_nose(head):
    """The nose on the (faceless) head: the ink inside the face's skin, away from its outline."""
    al = head[..., 3] > 128
    skin = rk.largest(al & rk.skin_like(head))
    skin = ndimage.binary_fill_holes(skin)
    # the neck is not the face: below the jaw (the lowest row still 60 % of the face's width) it goes
    w = skin.sum(1)
    wide = np.nonzero(w > 0.6 * w.max())[0]
    skin[wide.max():] = False
    y0, y1 = _rows(skin)
    xs = np.nonzero(skin.any(0))[0]
    fw = xs.max() - xs.min()
    inner = ndimage.binary_erosion(skin, iterations=max(2, int(fw * 0.08)))
    lum = (head[..., :3].astype(np.float32) @ np.array([0.299, 0.587, 0.114], np.float32)) / 255
    ink = inner & (lum < 0.45)
    # the nose: the largest ink shape that is not wide and flat (a moustache drawn on the head)
    lab, n = ndimage.label(ndimage.binary_dilation(ink, iterations=2))
    best = None
    for k_, sl in enumerate(ndimage.find_objects(lab), 1):
        if sl is None:
            continue
        w_, h_ = sl[1].stop - sl[1].start, sl[0].stop - sl[0].start
        area = int((lab[sl] == k_).sum())
        if w_ > 2.2 * h_ or area < 20:
            continue
        if best is None or area > best[0]:
            best = (area, k_)
    ys, xs2 = np.nonzero((lab == best[1]) & ink) if best else np.nonzero(ink)
    return (xs2.mean(), ys.mean()), (xs.min(), y0, xs.max(), y1), skin


def build(cfg, D):
    SL = cfg["slice"]
    if not (SL / "manifest.json").exists():
        slice_folder(cfg["layers"], SL)
    rep = {}
    row = cfg.get("body_row", 1)
    ld = lambda f, n, **k: _load(SL, f, n, mirror=False, **k)
    torso = ld("20-q-body", f"r{row}c1").copy()
    head = ld("20-q-body", f"r{row}c2")
    legs = ld("20-q-body", f"r{row}c3")

    # --- the figure in Gemini px (torso's top-left at 0, 0)
    tm = torso[..., 3] > 128
    ty0, ty1 = _rows(tm)
    th = ty1 - ty0
    neck_y, stub_x = _neckline(torso)
    # the stub (its skin and its outline) above the neckline goes; the neck skin under it fades in
    # over a band, so the head's own neck (drawn under the torso) runs into the torso's without the
    # straight cut across two skins that showed
    sw = np.nonzero(torso[max(int(neck_y) - 2, 0), :, 3] > 128)[0]       # the stub's width
    stub = torso[max(int(neck_y) - 12, 0): int(neck_y)]
    stub_sk = (stub[..., 3] > 128) & rk.skin_like(stub)
    neck_rgb = np.median(stub[..., :3][stub_sk].astype(np.float32), 0) if stub_sk.any() else None
    seed_row = (torso[int(neck_y) - 1, :, 3] > 128) if int(neck_y) >= 1 else None
    torso[: int(neck_y), :, 3] = 0
    if neck_rgb is not None and len(sw):
        band = max(4, int(cfg.get("neck_in", 0.10) * th * 0.6))
        y0_, x0_, x1_ = int(neck_y), sw.min(), sw.max() + 1
        reg = torso[y0_: y0_ + band, x0_: x1_]
        # the neck's skin and its shade: what runs on from the stub without crossing an outline (not
        # a shirt of a skin-like orange, nor a gamchha's pale checks touching the neck)
        m = rk.skin_like(reg) & (np.abs(reg[..., :3].astype(np.float32) - neck_rgb).max(-1) < 60)
        lab, _ = ndimage.label(m)
        ids = np.unique(lab[0][(lab[0] > 0) & seed_row[x0_: x1_]]) if seed_row is not None else []
        m = np.isin(lab, ids) if len(ids) else np.zeros_like(m)
        ramp = np.linspace(0, 1, band, dtype=np.float32)[: reg.shape[0], None]
        a_ = reg[..., 3].astype(np.float32)
        reg[..., 3] = np.where(m, a_ * ramp, a_).astype(reg.dtype)
    # the head, scaled (cfg head_k: Gemini drew the 3/4 head smaller than the front sheet's) about
    # its neck's foot, which goes cfg neck_in of the torso's height under the neckline
    hk = cfg.get("head_k", 1.0)
    if hk != 1.0:
        head = np.asarray(Image.fromarray(head).resize((round(head.shape[1] * hk), round(head.shape[0] * hk)), Image.LANCZOS))
    hm = head[..., 3] > 128
    hy0, hy1 = _rows(hm)
    hnx = _mid_x(hm, hy1 - max(3, (hy1 - hy0) // 25), hy1)
    head_at = (stub_x - hnx + cfg.get("head_dx", 0) * th, neck_y + cfg.get("neck_in", 0.10) * th - hy1)
    lm = legs[..., 3] > 128
    ly0, ly1 = _rows(lm)
    lwx = _mid_x(lm, ly0, ly0 + max(3, (ly1 - ly0) // 20))
    hem_x = _mid_x(tm, ty1 - max(3, th // 20), ty1)
    if cfg.get("legs_under_skirt"):
        # a frock over a skirt piece (Gemini drew the legs with the frock's skirt): the skirt's hem (the
        # lowest row still 60 % of its widest) goes to the frock's hem, so the frock hides the skirt
        w_ = lm.sum(1)
        widest = int(np.argmax(w_))
        below = np.nonzero(w_[widest:] < 0.6 * w_.max())[0]
        skirt_hem = widest + (below.min() if len(below) else 0)
        legs_at = (hem_x - lwx, ty1 - cfg.get("hem_over", 0.02) * th - skirt_hem)
    else:
        legs_at = (hem_x - lwx, ty1 - cfg.get("hem_over", 0.12) * th - ly0)
    top = head_at[1] + hy0
    bottom = legs_at[1] + ly1
    k = cfg["height"] / (bottom - top)              # Gemini px -> sheet px
    M = 10                                          # margin, sheet px
    xs0 = min(0, head_at[0], legs_at[0])
    xs1 = max(torso.shape[1], head_at[0] + head.shape[1], legs_at[0] + legs.shape[1])
    W = int(np.ceil((xs1 - xs0) * k + 2 * M))
    H = int(np.ceil(cfg["height"] + 2 * M))
    to_sheet = lambda p: ((p[0] - xs0) * k + M, (p[1] - top) * k + M)
    T = Piece.at(torso, k, (0, 0), to_sheet((0, 0)))
    HD = Piece.at(head, k, (0, 0), to_sheet(head_at))
    LG = Piece.at(legs, k, (0, 0), to_sheet(legs_at))
    ground = to_sheet((0, bottom))[1]
    neck = to_sheet((stub_x, neck_y))
    rep.update({"scale": k, "size": [W, H], "ground": ground, "neck": neck})

    # --- arms
    sh = cfg.get("shoulder", {})
    t_sheet = rk.paste((H * RES, W * RES), T.a, int(round(T.x * RES)), int(round(T.y * RES)))[..., 3] > 128
    th_s = th * k
    sy = neck[1] + sh.get("y", 0.13) * th_s
    rowm = np.nonzero(t_sheet[int(sy * RES)])[0] / RES
    xl, xr = rowm.min(), rowm.max()
    tw = xr - xl
    shoulders = {"N": (xl + sh.get("near", 0.16) * tw, sy), "F": (xr - sh.get("far", 0.16) * tw, sy)}
    hands_cols = cfg.get("hands", {"relaxed": 3, "open": 4, "point": 5, "fist": 6})
    arms = {}
    U0 = ld("21-q-arms", "r1c1", rotate="auto")
    L0 = ld("21-q-arms", "r1c2", rotate="auto")
    from side_rig import caps
    (ua, ub), (la, lb) = caps(U0), caps(L0)
    a_len = np.hypot(ub[0] - ua[0], ub[1] - ua[1]) + np.hypot(lb[0] - la[0], lb[1] - la[1])
    a_scale = cfg.get("arm_len", 0.215) * cfg["height"] / a_len
    for s, r_ in (("N", 1), ("F", 2)):
        U = ld("21-q-arms", f"r{r_}c1", rotate="auto")
        L = ld("21-q-arms", f"r{r_}c2", rotate="auto")
        pcs, joints = _chain([(U, "limb"), (L, "limb")], a_scale, shoulders[s])
        wrist = joints[-1]
        hands = {}
        for v, c in hands_cols.items():
            h = ld("21-q-arms", f"r{r_}c{c}", rotate=90)   # drawn lying, the wrist on the left: stood up
            hands[v] = Piece.at(h, a_scale, edge_point(h, "top"), wrist)
        arms[s] = {"U": pcs[0], "L": pcs[1], "shoulder": joints[0], "elbow": joints[1], "wrist": wrist, "hands": hands}
    rep["arm_scale"] = a_scale

    # --- a sheet of the rest figure (no face yet), for the face patches' skin match
    comp = np.zeros((H * RES, W * RES, 4), np.uint8)

    def over(pc):
        nonlocal comp
        comp = _over(rk.paste(comp.shape[:2], pc.a, int(round(pc.x * RES)), int(round(pc.y * RES))), comp)

    for pc in (arms["F"]["U"], arms["F"]["L"], arms["F"]["hands"]["relaxed"], LG, HD, T):
        over(pc)
    (D / "build").mkdir(parents=True, exist_ok=True)
    sheet_path = D / "build" / "q-sheet.png"
    Image.fromarray(comp).resize((W, H), Image.LANCZOS).save(sheet_path)
    C = Cut(sheet_path, RES)
    C.S2 = comp                                          # the RES composite itself, not re-upscaled

    # --- face
    face = _face(cfg, SL, C, HD, rep)

    # --- SVG
    L_ = [f"<circle id='origin' cx='{(LG.x + LG.a.shape[1] / RES / 2):.2f}' cy='{ground:.2f}' r='2'/>"]

    def bone(name, a, b_, parent=None):
        pid = f"bone:{name}" + (f"@{parent}" if parent else "")
        L_.append(f"<line id='{pid}' x1='{a[0]:.2f}' y1='{a[1]:.2f}' x2='{b_[0]:.2f}' y2='{b_[1]:.2f}'/>")

    def img(pc):
        bx = rk.crop_box(pc.a)
        if bx is None:
            return "<rect width='0' height='0'/>"
        x0, y0, x1, y1 = bx
        return rk.svg_image_placed(pc.a[y0:y1, x0:x1], pc.x + x0 / RES, pc.y + y0 / RES, (x1 - x0) / RES, (y1 - y0) / RES)

    def img_canvas(arr):
        bx = rk.crop_box(arr)
        if bx is None:
            return "<rect width='0' height='0'/>"
        x0, y0, x1, y1 = bx
        return rk.svg_image_placed(arr[y0:y1, x0:x1], x0 / RES, y0 / RES, (x1 - x0) / RES, (y1 - y0) / RES)

    def part(name, bn, pc):
        L_.append(f"<g id='part:{name}@{bn}'>{img(pc)}</g>")

    def switch(name, v, bn, canvas=None, pc=None):
        body_ = img(pc) if pc is not None else (img_canvas(canvas) if canvas is not None else "<rect width='0' height='0'/>")
        L_.append(f"<g id='switch:{name}/{v}@{bn}'>{body_}</g>")

    hip = (LG.x + LG.a.shape[1] / RES / 2, LG.y + 0.1 * LG.a.shape[0] / RES)
    bone("body", hip, neck)
    bone("head", neck, (neck[0], M), "body")
    for s in "NF":
        a = arms[s]
        bone(f"armU_{s}", a["shoulder"], a["elbow"], "body")
        bone(f"armL_{s}", a["elbow"], a["wrist"], f"armU_{s}")
        bone(f"hand_{s}", a["wrist"], (a["wrist"][0], a["wrist"][1] + 30), f"armL_{s}")

    def arm_layers(s):
        a = arms[s]
        part(f"armU_{s}", f"armU_{s}", a["U"])
        part(f"armL_{s}", f"armL_{s}", a["L"])
        for v, pc in a["hands"].items():
            switch(f"hand_{s}", v, f"hand_{s}", pc=pc)

    arm_layers("F")
    part("legs", "body", LG)
    part("head", "head", HD)
    for kind in ("eyes", "brows", "mouth"):
        for v, c in face[kind].items():
            switch(kind, v, "head", canvas=c)
    part("torso", "body", T)
    arm_layers("N")
    L_.append(f"<circle id='anchor:head@head' cx='{neck[0]:.2f}' cy='{rep['face_mid'][1]:.2f}' r='2'/>")
    L_.append(f"<circle id='anchor:top@head' cx='{neck[0]:.2f}' cy='{HD.y + 2:.2f}' r='2'/>")
    svg_h = int(np.ceil(ground + 4))
    svg = f"<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 {W} {svg_h}'>\n" + "\n".join(L_) + "\n</svg>"
    (D / f"{cfg['name']}-q-rig.svg").write_text(svg, encoding="utf-8")

    # review: the rest pose with the face, and every face switch
    rest = comp.copy()
    for kind, v in (("eyes", "open"), ("brows", "rest"), ("mouth", "closed")):
        rest = _over(face[kind][v], rest)
    for pc in (arms["N"]["U"], arms["N"]["L"], arms["N"]["hands"]["relaxed"]):
        rest = _over(rk.paste(rest.shape[:2], pc.a, int(round(pc.x * RES)), int(round(pc.y * RES))), rest)
    Image.fromarray(rest).save(D / "build" / "rest.png")
    rep["joints"] = {s: {k_: arms[s][k_] for k_ in ("shoulder", "elbow", "wrist")} for s in "NF"}
    rep["svg_bytes"] = len(svg)
    (D / "build" / "report.json").write_text(json.dumps(rep, indent=1, default=float), encoding="utf-8")
    return rep


def _skin_to(pc, target):
    """A face piece's skin moved to the head's skin colour `target` (RGB): Gemini drew the face patches
    a shade lighter than the head, which showed as a pale oval round the mouth; pixels near the
    patch's own skin colour move, lines, lips, teeth and eyes stay."""
    al = pc[..., 3] > 200
    sk = al & rk.skin_like(pc)
    if sk.sum() < 50:
        return pc
    rgb = pc[..., :3].astype(np.float32)
    own = np.median(rgb[sk], 0)
    near = np.clip(1 - np.linalg.norm(rgb - own, axis=-1) / 70.0, 0, 1)[..., None]
    out = pc.copy()
    out[..., :3] = np.clip(rgb + near * (np.asarray(target, np.float32) - own), 0, 255).astype(np.uint8)
    return out


def _face(cfg, SL, C, HD, rep):
    """Eyes, brows and mouths on the faceless head: one scale from the eye patch's nose-to-eyes
    distance against the head's, each patch's nose on the head's nose."""
    fc = cfg.get("face", {})
    R = RES
    hcanvas = rk.paste((C.H * R, C.W * R), HD.a, int(round(HD.x * R)), int(round(HD.y * R)))
    (nx, ny), (fx0, fy0, fx1, fy1), skin = _head_nose(hcanvas)
    nose = (nx / R, ny / R)
    if fc.get("nose"):
        # the head's nose by hand, in the head piece's Gemini px (a nose drawn into the moustache)
        hs_ = cfg.get("head_k", 1.0) * rep["scale"]
        nose = (HD.x + fc["nose"][0] * hs_, HD.y + fc["nose"][1] * hs_)
    fw, fh = (fx1 - fx0) / R, (fy1 - fy0) / R
    rep["head_nose"], rep["face_box"] = nose, [fx0 / R, fy0 / R, fx1 / R, fy1 / R]
    # face patches stay on the face's skin (never over the hair or the ears' outline)
    head_in = ndimage.gaussian_filter(ndimage.binary_erosion(skin, iterations=3 * R).astype(np.float32), R)
    # the head's own skin: the face's middle, off the nose and cheeks' blush (median)
    hs = ndimage.binary_erosion(skin, iterations=6 * R) & rk.skin_like(hcanvas)
    skin_rgb = np.median(hcanvas[..., :3][hs].astype(np.float32), 0)
    rep["skin"] = skin_rgb.round().tolist()
    ld = lambda n: _skin_to(_load(SL, "22-q-face", n, mirror=False), skin_rgb)

    # the scale: the eye patch's two eyes spread over fc eye_span (share of the face's width)
    eo = ld(FACE["eyes"]["open"])
    fs = _features(eo)[:2]
    (e0, e1) = sorted(f[1] for f in fs)
    s = fc.get("eye_span", 0.40) * fw / max(np.hypot(e1[0] - e0[0], e1[1] - e0[1]), 1)
    pn = _nose(eo, "bottom")
    # the eyes' middle: above the nose by the patch's own nose-to-eyes distance (scaled)
    eye_mid_p = ((e0[0] + e1[0]) / 2, (e0[1] + e1[1]) / 2)
    # (an eye patch with no nose on it (Karim's): the eyes a share of the face's height above the nose)
    up = (pn[1][1] - eye_mid_p[1]) * s if pn else fc.get("eyes_up", 0.2) * fh
    eye_mid = (nose[0] + fc.get("eyes_dx", -0.04) * fw, nose[1] - up + fc.get("eyes_dy", 0))
    ex = lambda p: (eye_mid[0] + (p[0] - eye_mid_p[0]) * s, eye_mid[1] + (p[1] - eye_mid_p[1]) * s)
    eye_boxes = [f[2] for f in fs]
    clip_e = np.zeros((C.H * R, C.W * R), np.float32)
    for (x0, y0, x1, y1) in eye_boxes:
        c0, c1 = ex((x0, y0)), ex((x1, y1))
        cx, cy = (c0[0] + c1[0]) / 2, (c0[1] + c1[1]) / 2
        clip_e = np.maximum(clip_e, rk.ellipse_mask(clip_e.shape, cx * R, cy * R, (c1[0] - c0[0]) * 0.62 * R,
                                                    (c1[1] - c0[1]) * 0.68 * R, feather=1.5 * R))
    clip_e *= head_in
    out = {"eyes": {}, "brows": {}, "mouth": {}}
    for v, pn_ in FACE["eyes"].items():
        pc = ld(pn_)
        placed = C.place(pc, s, eye_mid[0] - eye_mid_p[0] * s + (eo.shape[1] - pc.shape[1]) * s / 2,
                         eye_mid[1] - eye_mid_p[1] * s + (eo.shape[0] - pc.shape[0]) * s / 2)
        out["eyes"][v] = C.face_patch(placed, clip_e, own_edge=2)

    # brows: their two ink strokes over the eyes, a gap above them
    e_h = max((b[3] - b[1]) for b in eye_boxes) * s
    bro = ld(FACE["brows"]["rest"])
    bs = sorted(b[1] for b in _dark_blobs(bro)[:2])
    b_mid_p = ((bs[0][0] + bs[1][0]) / 2, (bs[0][1] + bs[1][1]) / 2)
    b_mid = (eye_mid[0], eye_mid[1] - e_h * fc.get("brows_gap", 0.95))
    clip_b = np.zeros_like(clip_e)
    for b in _dark_blobs(bro)[:2]:
        x0, y0, x1, y1 = b[2]
        cx = b_mid[0] + ((x0 + x1) / 2 - b_mid_p[0]) * s
        cy = b_mid[1] + ((y0 + y1) / 2 - b_mid_p[1]) * s
        clip_b = np.maximum(clip_b, rk.ellipse_mask(clip_b.shape, cx * R, cy * R, (x1 - x0) * s * 0.75 * R,
                                                    (y1 - y0) * s * 1.6 * R + 4 * R, feather=1.5 * R))
    clip_b *= head_in
    for v, pn_ in FACE["brows"].items():
        pc = ld(pn_)
        placed = C.place(pc, s, b_mid[0] - b_mid_p[0] * s + (bro.shape[1] - pc.shape[1]) * s / 2,
                         b_mid[1] - b_mid_p[1] * s + (bro.shape[0] - pc.shape[0]) * s / 2)
        out["brows"][v] = C.face_patch(placed, clip_b, own_edge=2)

    # mouths: each patch's nose on the head's nose, clipped below the nose to the widest mouth
    mouths = {}
    boxes = []
    for v, pn_ in FACE["mouth"].items():
        pc = ld(pn_)
        n_ = _nose(pc, "top")
        npt = n_[1] if n_ else (pc.shape[1] / 2, 0.18 * pc.shape[0])
        nbot = n_[2][3] if n_ else 0.3 * pc.shape[0]
        x, y = nose[0] - npt[0] * s, nose[1] - npt[1] * s + fc.get("mouth_dy", 0)
        mouths[v] = (pc, x, y)
        # the mouth: shapes below the nose, not the patch's own outline (Gemini drew each mouth on a
        # patch of lower face with its chin line, which touches the patch's edge)
        ph, pw = pc.shape[:2]
        lower = [f for f in _features(pc) if f[1][1] > nbot + 2
                 and f[2][0] > 0.06 * pw and f[2][2] < 0.94 * pw and f[2][3] < 0.9 * ph]
        if lower:
            bx = np.array([f[2] for f in lower])
            boxes.append((x + bx[:, 0].min() * s, y + bx[:, 1].min() * s, x + bx[:, 2].max() * s, y + bx[:, 3].max() * s,
                          y + nbot * s))
    bx = np.array(boxes)
    mx0, my0, mx1, my1, mtop = bx[:, 0].min(), bx[:, 1].min(), bx[:, 2].max(), bx[:, 3].max(), bx[:, 4].max()
    clip_m = rk.ellipse_mask((C.H * R, C.W * R), (mx0 + mx1) / 2 * R, (my0 + my1) / 2 * R, (mx1 - mx0) * 0.62 * R,
                             (my1 - my0) * 0.7 * R, feather=2 * R)
    clip_m = clip_m * np.clip((C.Y2 - (mtop + 1.5)) / 2.0, 0, 1) * head_in
    for v, (pc, x, y) in mouths.items():
        out["mouth"][v] = C.face_patch(C.place(pc, s, x, y), clip_m, own_edge=2)
    rep["face_scale"] = s
    rep["face_mid"] = ((eye_mid[0] + nose[0]) / 2, (eye_mid[1] + nose[1]) / 2)
    return out


VISEMES = {"X": "closed", "A": "closed", "B": "slight", "C": "open", "D": "wide", "E": "o", "F": "o", "G": "smile", "H": "open"}


def finish(toon_path):
    """Controls and behaviours on an imported 3/4 rig (`toon import` writes none): the mouth follows
    visemes, the eyes blink, the body breathes and sways a little, the arms are IK chains (FK by
    default) for a reach."""
    doc = json.loads(toon_path.read_text(encoding="utf-8"))
    doc["controls"] = {"mouth": {"type": "viseme", "part": "mouth", "map": VISEMES}}
    doc["behaviors"] = [
        {"type": "blink", "id": "blink", "part": "eyes", "open": "open", "closed": "closed", "interval": [1.8, 2.8], "duration": 0.14},
        {"type": "breathe", "id": "breathe", "bone": "body", "amount": 0.012, "period": 3.0},
        {"type": "sway", "id": "sway", "bone": "body", "angle": 0.5, "period": 4.4},
    ]
    doc["ik"] = [{"id": "handN", "bones": ["armU_N", "armL_N"], "bend": 1, "mix": 0},
                 {"id": "handF", "bones": ["armU_F", "armL_F"], "bend": 1, "mix": 0}]
    toon_path.write_text(json.dumps(doc, ensure_ascii=False), encoding="utf-8")
    return doc


def rigtest(D, name, front=None, out=None):
    """A 6 s rig test: the 3/4 rig and its mirror face each other (shot / reverse), talk in turn with
    every mouth, glance, raise brows and offer an open palm; `front` (a front rig) stands beside for
    scale. Writes <D>/rigtest.scene.json."""
    W, H, G = 1280, 720, 690
    E, OUT, IO = "sineInOut", [0.33, 1, 0.68, 1], [0.65, 0, 0.35, 1]
    seq = ["B", "C", "D", "B", "E", "C", "G", "B", "X", "C", "D", "E", "B", "A", "C", "X"]
    cues = lambda t0, dur: [{"start": round(i * 0.15, 2), "end": round(i * 0.15 + 0.13, 2), "value": seq[i % len(seq)]}
                            for i in range(int(dur / 0.15))]
    chars = {"q": f"./{name}-q-rig.toon.json"}
    actors = [{"id": "a", "character": "q", "x": 470, "y": G, "scale": 0.8, "z": 6},
              {"id": "b", "character": "q", "x": 810, "y": G, "scale": 0.8, "z": 5, "flip": True}]
    if front:
        chars["f"] = front
        actors.append({"id": "f", "character": "f", "x": 1130, "y": G, "scale": 0.8, "z": 4})
    tr = {
        "actors.a.bones.head.rotation": [[0, 0], [0.4, 0], [0.7, -3, OUT], [1.6, 2, IO], [2.6, 0, IO], [6, 0]],
        "actors.a.parts.brows.variant": [[0, "rest"], [0.5, "raised"], [1.3, "rest"], [4.2, "angry"], [5.0, "rest"]],
        "actors.a.parts.eyes.variant": [[0, "open"], [3.3, "right"], [4.0, "open"], [4.6, "up"], [5.2, "open"]],
        # his near arm offers an open palm towards the other one (anticipation, overshoot, the forearm late)
        "actors.a.bones.armU_N.rotation": [[0, 0], [0.9, 0], [1.0, 4, E], [1.35, -38, OUT], [2.3, -34], [2.6, 0, IO], [6, 0]],
        "actors.a.bones.armL_N.rotation": [[0, 0], [0.95, 0], [1.05, 6, E], [1.45, -62, OUT], [2.3, -58], [2.65, 0, IO], [6, 0]],
        "actors.a.parts.hand_N.variant": [[0, "relaxed"], [1.2, "open"], [2.45, "relaxed"]],
        "actors.b.parts.eyes.variant": [[0, "open"], [0.8, "half"], [1.6, "open"], [5.0, "left"], [5.6, "open"]],
        "actors.b.parts.brows.variant": [[0, "rest"], [3.2, "raised"], [4.0, "sad"], [4.8, "rest"]],
        "actors.b.bones.armU_N.rotation": [[0, 0], [3.3, 0], [3.7, -30, OUT], [4.5, -28], [4.8, 0, IO], [6, 0]],
        "actors.b.bones.armL_N.rotation": [[0, 0], [3.35, 0], [3.8, -70, OUT], [4.5, -66], [4.85, 0, IO], [6, 0]],
        "actors.b.parts.hand_N.variant": [[0, "relaxed"], [3.55, "point"], [4.7, "relaxed"]],
    }
    scene = {
        "format": "toon-scene", "version": 1, "width": W, "height": H, "fps": 24, "background": "#efe4cc",
        "layers": [{"id": "ground", "z": -10, "art": f"<rect x='-400' y='{G}' width='{W + 800}' height='200' fill='#d9c79a'/>"}],
        "duration": 6.0, "characters": chars, "camera": {"x": W // 2, "y": H // 2, "zoom": 1},
        "actors": actors, "props": [], "tracks": tr,
        "script": [
            {"at": 0.4, "actor": "a", "action": "say", "text": "...", "duration": 2.4, "bubble": False, "cues": cues(0.4, 2.4)},
            {"at": 3.1, "actor": "b", "action": "say", "text": "...", "duration": 2.2, "bubble": False, "cues": cues(3.1, 2.2)},
        ],
    }
    p = (out or D) / "rigtest.scene.json"
    p.write_text(json.dumps(scene, ensure_ascii=False), encoding="utf-8")
    return p
