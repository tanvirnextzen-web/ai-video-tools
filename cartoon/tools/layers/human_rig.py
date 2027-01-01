"""A front cut-out rig for a human character from a locked sheet + Gemini layers, from a config:
the Karim method (tools/layers/cutout.py) for every human in the cast, no per-character rewrite.

    from human_rig import build
    build(CFG, D)      # D: the rig folder; writes parts/, <name>-rig.svg, build/report.json

CFG (sheet px):
  name, sheet, layers                    the rig's name, the locked sheet, the Gemini layer folder
  body                                    the Gemini body's folder (sleeveless, neck stub), e.g. "01-body"
  origin                                  the root's foot point (x, y)
  headz, neck                             the head's zone (polygon: above the jaw, the jaw's ink in) and pivot
  head_under                              how far the body runs on under the head (px, default 4)
  arms: {"R"|"L": {...}}                  his/her right arm is "R" (viewer's left)
      region   polygon: the arm is the sheet inside it (cut along the sleeve's seam), or
      diff     True: the arm is where the sheet differs from the Gemini body (diff_t, default 90)
               inside box (x0, y0, x1, y1), plus any `add` polygons
      sh, wr, tip, hem                    shoulder pivot, wrist, hand tip, the inner seam's hem end
      under_r, under_add, smooth, inner_ink   optional: see _arm_mask, _arm_src
      light_sleeve                        a white / cream sleeve (its elbow patches take its colour)
  elbow_y, wrist_y, fore_end              rows (or per side in the arm's dict)
  hands: {folder, variants (a list, or {R, L}: per side), boxes {R, L}, caps {R, L},
          mirror "L"|"R"|"auto"|None, scales}
                                          (mirror "L": the left hand is the right row mirrored, when
                                          Gemini drew both rows as the same hand)
  face: {folder, mouth {ref, box, scales, ell (cx, cy, rx, ry), variants},
         eyes {box, scales, centres, r (rx, ry), looks {folder, parts {variant: part}, reg}}, brows {box, scales, centres, r, variants} | None}
                                          (any of the three: reg {scale, x, y} instead of registering, when
                                          the Gemini piece is drawn too unlike the sheet to find: measured)
  overlay(C) -> mask                      optional: sheet pixels lying over the arms that belong to other
                                          pieces (braids): kept out of the arms' diff, the arm under them
                                          painted with its own colours and outline, holed in the static body
  extra(ctx) -> None                      optional: more pieces (ctx has C, S, A, parts, svg hooks)
"""
import json
import numpy as np
from PIL import Image
from scipy import ndimage

import rigkit as rk
from cutout import Cut, Svg, build_arm, build_hands, inpaint, save_parts, talk_arms
from register import register
from slice import slice_folder


def _arm_mask(C, cfg_arm, body1, headz, over):
    """(the arm's mask, the part of it under `over`)."""
    A = C.a
    if cfg_arm.get("region"):
        m = A & rk.poly_mask(C.S.shape, cfg_arm["region"]) & ~headz
    else:
        b = body1
        diff = np.abs(C.S[..., :3].astype(int) - b[..., :3].astype(int)).sum(axis=2)
        diff = np.where(b[..., 3] > 128, diff, 765)
        x0, y0, x1, y1 = cfg_arm["box"]
        box = np.zeros(A.shape, bool)
        box[y0:y1, x0:x1] = True
        m = (diff > cfg_arm.get("diff_t", 90)) & A & box & ~headz & ~over
        m = ndimage.binary_opening(m, iterations=1)
        m = rk.largest(m)
        for poly in cfg_arm.get("add", []):
            m |= A & rk.poly_mask(C.S.shape, poly) & ~headz
        m = ndimage.binary_fill_holes(ndimage.binary_closing(m, iterations=2)) & A & box
        # the arm's outline pixels next to it that the body does not have
        m |= ndimage.binary_dilation(m, iterations=2) & A & box & (diff > 40) & ~headz & ~over
    m = rk.largest(m)
    # the overlay where the arm runs on under it: its concavities across the overlay closed
    # (under_r 0: only the `under_add` polygons, where the overlay hides the arm's whole edge)
    r = cfg_arm.get("under_r", 30)
    under = np.zeros(m.shape, bool)
    if r:
        pad = np.pad(m, r + 2)
        under = ndimage.binary_closing(pad, structure=_disk(r))[r + 2:-r - 2, r + 2:-r - 2] & over & ~m
    for poly in cfg_arm.get("under_add", []):
        under |= over & rk.poly_mask(C.S.shape, poly)
    m = m | under
    # smooth: the diff's edge against the body steps pixel by pixel (sigma, sheet px)
    sg = cfg_arm.get("smooth", 0)
    if sg:
        m = rk.largest((ndimage.gaussian_filter(m.astype(np.float32), sg) > 0.5) & A & ~headz)
        under &= m
    return m, under


def _trim_inner(S, am, y0, y1, side):
    """Rows y0..y1: the arm cut 2 px past its last skin pixel on the body's side (the diff's edge
    there wanders through the dress's outline and the keyed gap)."""
    a = S[..., :3].astype(int)
    skin = rk.skin_like(S) & (a[..., 1] - a[..., 2] < 70) & am      # not the yellow dress
    am = am.copy()
    for y in range(y0, y1):
        xs = np.nonzero(skin[y])[0]
        if len(xs) < 4:
            continue
        if side == "R":
            am[y, xs.max() + 3:] = False
        else:
            am[y, :max(0, xs.min() - 2)] = False
    return am


def _light(rgb):
    """A white / cream sleeve's colour: light, not a line."""
    a = rgb[..., :3].astype(np.float32)
    return (0.299 * a[..., 0] + 0.587 * a[..., 1] + 0.114 * a[..., 2]) / 255 > 0.6


def _disk(r):
    y, x = np.mgrid[-r:r + 1, -r:r + 1]
    return x * x + y * y <= r * r


def _arm_src(C, am, under, over, inner_ink=None, side="R", wrist_y=None):
    """The sheet at RES with the arm under an overlay painted from its own pixels round it, and the
    arm's outline drawn along the painted part's edge; the rest of the overlay painted from what is
    round it (no braid in the armpit's gusset). inner_ink (a row): from it to the wrist, the arm's
    inner edge (the body's side) inked 2 px wide and opaque (where the arm's outline and the dress's
    are one line on the sheet the cut left half of it, and the keyed gap's light fringe)."""
    if not over.any() and inner_ink is None:
        return None
    S = C.S.copy()
    if inner_ink is not None:
        band = am & ndimage.binary_dilation(~am, iterations=2)
        band[:inner_ink] = False
        if wrist_y is not None:
            band[wrist_y:] = False
        ys, xs = np.nonzero(am)
        mid = np.zeros(am.shape[0])
        for y in np.unique(ys):
            r = xs[ys == y]
            mid[y] = (r.min() + r.max()) / 2
        X = np.arange(am.shape[1])[None, :]
        band &= (X > mid[:, None]) if side == "R" else (X < mid[:, None])
        S[band] = rk.INK
        S[..., 3] = np.where(band, 255, S[..., 3])
        fringe = ndimage.binary_dilation(band, iterations=3) & ~am      # the keyed edge's light halo: ink
        S[fringe, :3] = rk.INK[:3]
    rest = over & ~under
    ip = C.inpaint(rest, C.a & ~over & ~am)
    S[rest] = ip[rest]
    if under.any():
        ip = C.inpaint(under, am & ~under)
        S[under] = ip[under]
    edge = under & ndimage.binary_dilation(~am, iterations=2)
    S[edge] = rk.INK
    S[..., 3] = np.where(under, 255, S[..., 3])
    return rk.resize(S, (C.W * C.RES, C.H * C.RES))


def _hand_pieces(part, folder, side, variants, mirror):
    own = {v: part(folder, f"hand_{side}_{v}") for v in variants}
    if not mirror:
        return own, False
    other = "L" if side == "R" else "R"
    flip = {v: np.ascontiguousarray(part(folder, f"hand_{other}_{v}")[:, ::-1]) for v in variants}
    return own, flip


def _reg(S, piece, f):
    if f.get("reg"):
        return {**f["reg"], "score": None}
    return register(S, piece, f["box"], f.get("scales", (0.15, 0.5)))


def _eye_fit(piece, centres):
    """Where a two-eye piece goes on the sheet: its two eyes (the largest non-skin shapes: whites,
    irises, ink) laid on the sheet's eye centres, the scale from their spacing. Registering a
    glancing-eyes piece on the sheet's straight eyes found tiny wrong matches."""
    a = piece[..., 3] > 128
    m = a & ~rk.skin_like(piece)
    m = ndimage.binary_opening(m, iterations=1)
    lab, n = ndimage.label(m)
    if n < 2:
        raise ValueError("eye piece: fewer than two eyes found")
    sz = ndimage.sum(m, lab, range(1, n + 1))
    big = 1 + np.argsort(sz)[-2:]
    cs = []
    for k in big:
        ys, xs = np.nonzero(lab == k)
        cs.append(((xs.min() + xs.max()) / 2, (ys.min() + ys.max()) / 2))
    cs.sort()
    (sx0, sy0), (sx1, sy1) = sorted(centres)
    (px0, py0), (px1, py1) = cs
    sc = float(np.hypot(sx1 - sx0, sy1 - sy0) / max(np.hypot(px1 - px0, py1 - py0), 1))
    return {"scale": sc, "x": float((sx0 + sx1) / 2 - (px0 + px1) / 2 * sc),
            "y": float((sy0 + sy1) / 2 - (py0 + py1) / 2 * sc), "score": None}


def _centred(C, piece, ref_piece, reg):
    s = reg["scale"]
    return C.place(piece, s, reg["x"] + (ref_piece.shape[1] - piece.shape[1]) * s / 2,
                   reg["y"] + (ref_piece.shape[0] - piece.shape[0]) * s / 2)


def build(cfg, D):
    SL = D / "build/slice"
    P = D / "parts"
    if not (SL / "manifest.json").exists():
        slice_folder(cfg["layers"], SL)
    part = lambda f, n: rk.load_rgba(SL / f / f"{n}.png")
    RES = cfg.get("res", 2)
    C = Cut(cfg["sheet"], RES)
    S, H, W, A = C.S, C.H, C.W, C.a
    R2 = (H * RES, W * RES)
    body_full = part(cfg["body"], "body")
    BODY = rk.resize(body_full, (W * RES, H * RES))
    body1 = rk.resize(body_full, (W, H))

    # head
    HEADZ = cfg["headz"]
    headz = rk.poly_mask(S.shape, HEADZ)
    head_a = A & headz
    head_inner = ndimage.binary_erosion(headz, iterations=cfg.get("head_under", 4), border_value=1)
    HEAD = C.rgba(C.up(head_a, push=2) * ndimage.gaussian_filter(
        rk.poly_mask(R2, [(x * RES, y * RES) for x, y in HEADZ]).astype(np.float32), 0.6 * RES))

    # arms
    ARM, HANDS, JOINTS = {}, {}, {}
    over = cfg["overlay"](C) if cfg.get("overlay") else np.zeros(A.shape, bool)
    for s in "RL":
        ca = cfg["arms"][s]
        am, under = _arm_mask(C, ca, body1, headz, over)
        if ca.get("inner_ink") is not None:
            am = _trim_inner(S, am, ca["inner_ink"], ca.get("wrist_y", cfg.get("wrist_y")), s)
        j = {k: tuple(ca[k]) for k in ("sh", "wr", "tip", "hem")}
        torso_side = A & ~am & ~headz & ~over
        ARM[s] = build_arm(C, am, j["sh"], ca.get("elbow_y", cfg.get("elbow_y")), j["wr"], j["hem"], s, BODY,
                           src=_arm_src(C, am, under, over, ca.get("inner_ink"), s,
                                        ca.get("wrist_y", cfg.get("wrist_y"))), torso_side=torso_side, fore_end=ca.get("fore_end", cfg.get("fore_end")),
                           wrist_y=ca.get("wrist_y", cfg.get("wrist_y")),
                           colour_ok=_light if ca.get("light_sleeve") else None,
                           sh_r=ca.get("sh_r", 14), sh_cover=ca.get("sh_cover", 20), gusset_drop=ca.get("gusset_drop", 22))
        j["el"] = ARM[s]["el"]
        JOINTS[s] = j
    arms_any = ARM["R"]["mask"] | ARM["L"]["mask"]
    # armpit fill (cfg "armpit": px below the shoulder): the torso behind each arm's top, on the torso side
    # of the seam (shoulder -> hem), painted from the torso round it; the sheet has the sleeve there
    # and Gemini's body stops short, so a raised arm showed the background in the armpit
    ARMPIT = None
    if cfg.get("armpit"):
        ARMPIT = np.zeros((H, W, 4), np.uint8)
        dark = C.luma < 0.36
        Yg, Xg = np.mgrid[0:H, 0:W]
        for s in "RL":
            j = JOINTS[s]
            sh, hem = np.array(j["sh"], float), np.array(j["hem"], float)
            e = hem - sh
            nrm = np.array([e[1], -e[0]]) if s == "R" else np.array([-e[1], e[0]])
            side = ((Xg - sh[0]) * nrm[0] + (Yg - sh[1]) * nrm[1]) > -1
            rows = (Yg >= sh[1] - 4) & (Yg <= sh[1] + cfg["armpit"])
            region = ARM[s]["mask"] & side & rows & ~headz
            src = A & ~arms_any & ~headz & ~over & (Yg >= sh[1] - 4) & (Yg <= sh[1] + cfg["armpit"] + 8)
            ARMPIT = np.maximum(ARMPIT, inpaint(S, A, dark, region, src, sigma=5))

    # hands: each side's relaxed piece registered on the sheet's hand; with mirror "auto", the other
    # side's pieces flipped are used instead when they match the sheet's hand better
    ch = cfg["hands"]
    hand_choice = {}
    for s in "RL":
        mode = ch.get("mirror")
        variants = ch["variants"][s] if isinstance(ch["variants"], dict) else ch["variants"]
        own, flip = _hand_pieces(part, ch["folder"], s, variants, mode in ("auto", s))
        use = own
        if flip and mode == s:       # this side always takes the other row, mirrored
            use = flip
            hand_choice[s] = {"used": "mirrored (forced)"}
        elif flip:
            r_own = register(S, own["relaxed"], ch["boxes"][s], ch.get("scales", (0.12, 0.35)))
            r_flip = register(S, flip["relaxed"], ch["boxes"][s], ch.get("scales", (0.12, 0.35)))
            if r_flip["score"] > r_own["score"]:
                use = flip
            hand_choice[s] = {"own": round(float(r_own["score"]), 3), "mirrored": round(float(r_flip["score"]), 3),
                              "used": "mirrored" if use is flip else "own"}
        caps = ch.get("caps", {}).get(s)
        if flip and use is flip:     # the other side's pieces, flipped: their caps flip too
            swap = {"left": "right", "right": "left"}
            caps = {v: swap.get(c, c) for v, c in (ch.get("caps", {}).get("L" if s == "R" else "R") or {}).items()}
        HANDS[s] = build_hands(C, use, ch["boxes"][s], JOINTS[s]["wr"], JOINTS[s]["tip"], ARM[s]["hand"],
                               cap=caps, scales=ch.get("scales", (0.12, 0.35)))

    # static body: the sheet with holes where the moving pieces are
    holes = head_inner | arms_any | over | (ndimage.binary_dilation(arms_any | over, iterations=4) & ~A)
    if cfg.get("static_min"):        # the keyed fringe's islands left beside the arms' cut
        keep = (S[..., 3] > 0) & ~holes
        lab, n = ndimage.label(keep)
        sz = ndimage.sum(keep, lab, range(1, n + 1))
        holes |= keep & np.isin(lab, 1 + np.nonzero(sz < cfg["static_min"])[0])
    STATIC = S.copy()
    STATIC[..., 3] = (S[..., 3] * ~holes).astype(np.uint8)
    # an inked arm's inner edge (`inner_ink`): the arm's outline there is also the body's (one line
    # on the sheet). The static body keeps that line, inked, under the arm's inked edge, instead of a
    # hole: the arm's soft (upscaled) edge over a hole let what is under it show at every pixel step,
    # a dotted light line between the two inks in a close-up. A raised arm leaves the line as the
    # dress's outline. Narrow keyed gaps beside it (a few px between the outlines) are inked too; a
    # gap wider than the closing (the arm off the body lower down) stays open.
    solid = S[..., 3] > 200
    narrow = ndimage.binary_closing(solid, structure=_disk(2)) & ~solid
    for s in "RL":
        ca = cfg["arms"][s]
        if ca.get("inner_ink") is None:
            continue
        am = ARM[s]["mask"]
        seam = am & ndimage.binary_dilation(~am, iterations=2)
        ys, xs = np.nonzero(am)
        mid = np.full(am.shape[0], np.nan)
        for y in np.unique(ys):
            mid[y] = (xs[ys == y].min() + xs[ys == y].max()) / 2
        X = np.arange(am.shape[1])[None, :]
        with np.errstate(invalid="ignore"):
            seam &= (X > mid[:, None]) if s == "R" else (X < mid[:, None])
        seam |= narrow & ndimage.binary_dilation(am, iterations=3) & ~am
        # only where it touches the body: lower down the arm hangs off the dress, and a line kept
        # there would hang in the air when the arm is raised
        seam &= ndimage.binary_dilation(solid & ~arms_any & ~headz & ~over, iterations=2)
        seam[:ca["inner_ink"]] = False
        seam[ca.get("wrist_y", cfg.get("wrist_y")):] = False
        STATIC[seam, :3] = rk.INK[:3]
        STATIC[seam, 3] = 255

    # face
    cf = cfg["face"]
    head2_in = C.up_hard(ndimage.binary_erosion(head_a, iterations=3))
    fm = cf["mouth"]
    cx, cy, rx, ry = fm["ell"]
    # the mouth stays 6 px inside the face's outline (the jaw line) and under the nose (fm["top"])
    head6 = ndimage.binary_erosion(head_a, iterations=6)
    clip_m = rk.ellipse_mask(R2, cx * RES, cy * RES, rx * RES, ry * RES, feather=fm.get("feather", 4) * RES)
    clip_m = clip_m * ndimage.gaussian_filter(C.up_hard(head6).astype(np.float32), RES)
    if fm.get("top"):
        clip_m = clip_m * np.clip((C.Y2 - fm["top"]) / 2.0, 0, 1)
    ref = part(cf["folder"], f"mouth_{fm['ref']}")
    rm = _reg(S, ref, fm)
    lip_y = rm["y"] + rk.first_dark_row(ref) * rm["scale"]
    mid_x = rm["x"] + ref.shape[1] * rm["scale"] / 2
    # under every mouth but the sheet's own: the sheet's mouth painted out with the skin round it, so
    # a smaller mouth never shows the rest mouth's corners, and no patch shows its own keyed rim
    # (the painted area reaches 5 px past the clip, so its hard sheet-res edge never shows)
    ell1 = rk.ellipse_mask(S.shape, cx, cy, rx + 5, ry + 5) > 0.5
    skin_ring = ndimage.binary_dilation(ell1, iterations=10) & ~ell1 & head6 & rk.skin_like(S)
    base = C.inpaint(ell1 & head6, skin_ring, sigma=fm.get("base_sigma", 5))
    BASE = rk.with_alpha(rk.resize(base, (W * RES, H * RES)), clip_m)
    MOUTHS = {}
    for name in fm["variants"]:
        pc = part(cf["folder"], f"mouth_{name}")
        sc = rm["scale"]
        patch = C.face_patch(C.place(pc, sc, mid_x - pc.shape[1] * sc / 2, lip_y - rk.first_dark_row(pc) * sc), clip_m, own_edge=2)
        MOUTHS[name] = C.over(patch, BASE)
    fe = cf["eyes"]
    eo = part(cf["folder"], "eyes_open")
    re_ = _reg(S, eo, fe)
    ex_r, ey_r = fe["r"]
    lids = np.clip(sum(rk.ellipse_mask(R2, ex * RES, ey * RES, ex_r * RES, ey_r * RES, feather=2 * RES)
                       for ex, ey in fe["centres"]), 0, 1) * head2_in
    LIDS = {name: C.face_patch(_centred(C, part(cf["folder"], f"eyes_{name}"), eo, re_), lids) for name in ("half", "closed")}
    # more eyes (cfg eyes.looks {folder, parts {variant: part}}): Gemini's side-glance set (left and
    # right: looking to the viewer's left / right; up, worried, tear), its own image, so placed on the
    # sheet's eyes on its own (the first part's two eyes on the sheet's eye centres, see _eye_fit), the
    # rest centred on that one; the same lid clip
    rl = None
    if fe.get("looks"):
        fl = fe["looks"]
        names = list(fl["parts"].items())
        lref = part(fl["folder"], names[0][1])
        rl = fl.get("reg") and {**fl["reg"], "score": None} or _eye_fit(lref, fe["centres"])
        for name, pn in names:
            LIDS[name] = C.face_patch(_centred(C, part(fl["folder"], pn), lref, rl), lids)
    BROWS, rb = {}, None
    fb = cf.get("brows")
    if fb:
        bn = part(cf["folder"], "brows_neutral")
        rb = _reg(S, bn, fb)
        bx_r, by_r = fb["r"]
        clip_b = np.clip(sum(rk.ellipse_mask(R2, bx * RES, by * RES, bx_r * RES, by_r * RES, feather=2 * RES)
                             for bx, by in fb["centres"]), 0, 1) * head2_in
        if fb.get("no_hair"):        # the hair's mass (bangs) stays the sheet's: brows go under it
            lum = C.luma if C.luma.max() <= 1 else C.luma / 255
            hair = rk.largest(head_a & (lum < 0.3))
            clip_b = clip_b * ndimage.gaussian_filter((~C.up_hard(ndimage.binary_dilation(hair, iterations=2))).astype(np.float32), RES)
        for name in fb.get("variants", ["raised", "angry", "sad"]):
            BROWS[name] = C.face_patch(_centred(C, part(cf["folder"], f"brows_{name}"), bn, rb), clip_b,
                                       own_edge=fb.get("own_edge"))

    ctx = {"C": C, "S": S, "A": A, "W": W, "H": H, "RES": RES, "part": part, "BODY": BODY, "body1": body1,
           "headz": headz, "head_a": head_a, "over": over, "ARM": ARM, "JOINTS": JOINTS, "STATIC": STATIC,
           "behind": [], "front": [], "head_front": [], "bones": [], "pieces": {}}
    if cfg.get("extra"):
        cfg["extra"](ctx)
        STATIC = ctx["STATIC"]

    # review PNGs
    pieces = {"body": BODY, "static": STATIC, "head": HEAD, **({"armpit": ARMPIT} if ARMPIT is not None else {})}
    for s in "RL":
        for k in ("gusset", "shoulder", "cover", "U", "L", "hand"):
            pieces[f"arm_{s}_{k}"] = ARM[s][k]
        for k in ("d040", "d088", "d128"):
            if k in ARM[s]["elbows"]:
                pieces[f"elbow_{s}_{k}"] = ARM[s]["elbows"][k]
    pieces.update({f"mouth_{k}": v for k, v in MOUTHS.items()})
    pieces.update({f"eyes_{k}": v for k, v in LIDS.items()})
    pieces.update({f"brows_{k}": v for k, v in BROWS.items()})
    pieces.update(ctx["pieces"])
    save_parts(P, pieces)

    # SVG
    OX, OY = cfg["origin"]
    NECK = cfg["neck"]
    g = Svg(C, (OX, OY))
    g.bone("body", (OX, OY), (OX, NECK[1] + 14))
    g.bone("head", NECK, (NECK[0], 30), "body")
    for s in "RL":
        j = JOINTS[s]
        g.arm_bones(s, j["sh"], j["el"], j["wr"], j["tip"])
    for b in ctx["bones"]:
        g.bone(*b)
    for s in "LR":
        g.gusset(s, ARM[s])
    for f in ctx["behind"]:
        f(g)
    g.part("bodyL1", "body", BODY)
    if ARMPIT is not None:
        g.part("armpit", "body", ARMPIT)
    g.part("static", "body", STATIC)
    # the talking arms (23-hands-talk), when the character has them
    TALKS, talk_rep = ({"R": {}, "L": {}}, {})
    if (SL / "23-hands-talk").exists() and cfg.get("talk", True):
        TALKS, talk_rep = talk_arms(C, part, "23-hands-talk", JOINTS)
    for s in "LR":
        g.arm(s, ARM[s], HANDS[s], TALKS[s])
    for f in ctx["front"]:
        f(g)
    g.part("head", "head", HEAD)
    g.switch("mouth", "rest", "head")
    for k, v in MOUTHS.items():
        g.switch("mouth", k, "head", v)
    g.switch("eyes", "open", "head")
    for k, v in LIDS.items():
        g.switch("eyes", k, "head", v)
    if fb:
        g.switch("brows", "rest", "head")
        for k, v in BROWS.items():
            g.switch("brows", k, "head", v)
    for f in ctx["head_front"]:
        f(g)
    n = g.write(D / f"{cfg['name']}-rig.svg")

    report = {"joints": {s: {k: [round(float(c), 1) for c in v] for k, v in JOINTS[s].items()} for s in "RL"},
              "elbow_er": {s: round(float(ARM[s]["er"]), 1) for s in "RL"},
              "mouth_reg": rm, "eyes_reg": re_, "looks_reg": rl, "brows_reg": rb, "hand_mirror": hand_choice, "talk_scale": talk_rep,
              "hands": {s: {k: HANDS[s][k] for k in ("scale", "score", "skin_offset", "trim")} for s in "RL"},
              "svg_kb": round(n / 1024)}
    (D / "build").mkdir(exist_ok=True)
    (D / "build/report.json").write_text(json.dumps(report, indent=1, default=float), encoding="utf-8")
    print(json.dumps(report, default=float))
    return ctx
