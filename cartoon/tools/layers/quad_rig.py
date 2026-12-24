"""A front cut-out rig for a sitting quadruped (cat, dog) from a locked sheet + Gemini layers, from a
config: the Puchu rig generalised (tools/layers/cutout.py), no per-character rewrite.

    from quad_rig import build
    build(CFG, D)      # D: the rig folder; writes parts/, <name>-rig.svg, build/report.json

Sheet px throughout. "L" / "R" are the picture's left / right here (as in the Puchu rig).
CFG:
  name, sheet, layers, body ("01-front-body"), head ("02-head"): the Gemini folders
  origin, neck, head_tip_y, body_top_y   the root (feet), the head's pivot, the bones' far ends
  headz, head_under                       the head's zone (polygon) and how far the body runs on under it
  head_under_x (x0, x1)                   optional: only there (the chest) the body runs on under it, not
                                          beside it (whiskers, cheeks over the background)
  ears: {L, R: {a, b, tip, pivot (optional)}}, ear_cut_y, ear_under, ear_fill_band (y0, y1), ear_fill_depth
        each ear cut along a -> b (its base), the part beyond it on the tip's side and above
        ear_cut_y; the head's fur painted behind each ear's root
  legs: top, cut, paw_y, edge {L, R} (the outer line's x at paw_y), inner {L, R} (the leg's inner
        bound: L's right end, R's left end) or poly {L, R} (the leg above the paw as a polygon),
        paws {L, R: (seed, (x0, x1))} (optional: a paw on the belly is in the polygon), paw_parts
        (toes split by lines), pivot {L, R}, tip {L, R}, behind_src (y0, y1) (optional) | l1_keep
        (Gemini's body, legs removed, is what is behind them: kept under the legs), l1_match (sigma:
        its tone matched to the sheet's round the legs), trim (line px, margin px: each leg cut
        inside its own outline, from its pivot, and `margin` px of the light fur past the line, where
        its soft edge falls on matched colours; a paw's shadow on the belly stays with the body)
        each front leg from its outer outline (followed up row by row from the paw) to `inner`,
        under a chest cover fading out at `cut`; the paw lifts by foreshortening
  tail (optional: none seen from the front): box (polygon), haunch_rows (y0, y1), haunch_x (x0, x1) |
        haunch_ellipse (cx, cy, rx, ry), root_rows (y0, y1), base, joint, tip, er, max_deg
        right of the haunch's outline, two segments with a drawn joint
  neck_fill: {poly, src_rows (y0, y1), sigma}   the chest's fur painted under the head's lower part
  mouth: {ell (cx, cy, rx, ry), box, scales, variants, head_cut_y, own_edge}
  eyes: {centres, r (rx, ry), box, scales, own_edge (the lid patch's keyed rim off, px)}
  light_fur   the fur is lighter than skin: the face patches' colour matched on light pixels
"""
import json
import numpy as np
from scipy import ndimage

import rigkit as rk
from cutout import Cut, Svg, save_parts, unit
from register import register
from slice import slice_folder


def _band(H, W, y0, y1):
    m = np.zeros((H, W), bool)
    m[max(0, y0):min(H, y1)] = True
    return m


def _inpaint(S, A, dark, region, source, sigma=6):
    """A sheet-res RGBA canvas: `region` painted with the colours of the `source` pixels round it
    (a normalised blur, the nearest source pixel where none is close); lines are not sources."""
    H, W = S.shape[:2]
    src = source & A & ~ndimage.binary_dilation(dark, iterations=2)
    wgt = ndimage.gaussian_filter(src.astype(np.float32), sigma)
    sm = np.stack([ndimage.gaussian_filter(S[..., k].astype(np.float32) * src, sigma) for k in range(3)], axis=2)
    idx = ndimage.distance_transform_edt(~src, return_distances=False, return_indices=True)
    near = S[..., :3][idx[0], idx[1]].astype(np.float32)
    rgb = np.where(wgt[..., None] > 0.02, sm / np.maximum(wgt[..., None], 1e-6), near)
    out = np.zeros((H, W, 4), np.uint8)
    out[..., :3] = np.clip(rgb, 0, 255).round().astype(np.uint8)
    out[..., 3] = region * 255
    return out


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
    dark = C.luma < 0.36
    band = lambda y0, y1: _band(H, W, y0, y1)
    inpaint = lambda region, source, sigma=6: _inpaint(S, A, dark, region, source, sigma)

    def soft_poly(pts, blur=0.6):
        m = rk.poly_mask(R2, [(x * RES, y * RES) for x, y in pts]).astype(np.float32)
        return ndimage.gaussian_filter(m, blur * RES)

    BODY_L1 = rk.resize(part(cfg["body"], "body"), (W * RES, H * RES))
    HF = cfg["head"]

    # ------------------------------------------------------------ head and ears
    HEADZ = cfg["headz"]
    headz = rk.poly_mask(S.shape, HEADZ)
    head_a = A & headz
    head_inner = ndimage.binary_erosion(headz, iterations=cfg.get("head_under", 6), border_value=1)
    if cfg.get("head_under_x"):
        ux0, ux1 = cfg["head_under_x"]
        cols = np.arange(W)[None, :]
        head_inner |= headz & ((cols < ux0) | (cols >= ux1))
    soft_head = soft_poly(HEADZ)
    EAR = {s: dict(e) for s, e in cfg["ears"].items()}
    cut_y = cfg["ear_cut_y"]
    below = np.clip((cut_y - C.Y2) * RES + 0.5, 0, 1)
    ear_soft = {}
    for s, e in EAR.items():
        d = unit(e["a"], e["b"])
        n = np.array([-d[1], d[0]])
        if np.dot(np.subtract(e["tip"], e["a"]), n) < 0:
            n = -n
        e["n"] = n
        e["pivot"] = tuple(e["pivot"]) if "pivot" in e else tuple(np.add(e["a"], e["b"]) / 2 - n * 4)
        ear_soft[s] = (C.beyond(e["a"], n, 0) * below, C.beyond(e["a"], n, -cfg.get("ear_under", 5)) * below)
    ha = C.up(head_a, push=2)
    EAR_FILL = np.zeros((H, W, 4), np.uint8)
    fb0, fb1 = cfg.get("ear_fill_band", (50, 150))
    depth = cfg.get("ear_fill_depth", 24)
    for e in EAR.values():
        q = np.stack(np.mgrid[0:H, 0:W][::-1], axis=-1).astype(float) - np.asarray(e["a"], float)
        dist = q @ e["n"]
        base = ndimage.binary_erosion(head_a, iterations=2) & (dist > -3) & (dist < depth) & (np.arange(H)[:, None] < cut_y)
        f = inpaint(base, head_a & (dist < -2) & band(fb0, fb1), sigma=6)
        EAR_FILL = np.maximum(EAR_FILL, f)
    EARS = {s: C.rgba(ha * ear_soft[s][1] * soft_head) for s in EAR}
    head_alpha = ha * soft_head
    for s in EAR:
        head_alpha = head_alpha * (1 - ear_soft[s][0])
    HEAD = C.rgba(head_alpha)

    # ------------------------------------------------------------ front legs
    cl = cfg["legs"]
    LEG_TOP, LEG_CUT, PAW_Y = cl["top"], cl["cut"], cl["paw_y"]
    legm = {"L": np.zeros((H, W), bool), "R": np.zeros((H, W), bool)}
    edge = dict(cl.get("edge", {}))
    inner = cl.get("inner", {})
    for y in range(PAW_Y - 1, LEG_TOP - 8, -1) if not cl.get("poly") else []:
        for s in "LR":
            x0 = edge[s]
            win = np.arange(x0 - 5, x0 + 4)
            hits = win[dark[y, win]]
            if len(hits):
                edge[s] = int(hits.min()) if s == "L" else int(hits.max())
            if s == "L":
                legm["L"][y, edge["L"] - 1:inner["L"]] = True
            else:
                legm["R"][y, inner["R"]:edge["R"] + 2] = True
    for s, pts in (cl.get("poly") or {}).items():          # the leg drawn as a polygon (outlines shaded into the haunch)
        legm[s] = rk.poly_mask(S.shape, pts) & band(LEG_TOP, PAW_Y)
    for s in "LR" if cl.get("paws") else []:
        seed, box = cl["paws"][s]
        m = A & ~dark & band(PAW_Y, H)
        m[:, :box[0]] = False
        m[:, box[1]:] = False
        paw = rk.largest(m, seed)
        if cl.get("paw_parts"):         # toes split by their lines: every cream part in the box, closed
            lab, n = ndimage.label(m)
            sz = ndimage.sum(m, lab, range(1, n + 1))
            paw = np.isin(lab, 1 + np.nonzero(sz >= 30)[0])
            paw = ndimage.binary_fill_holes(ndimage.binary_closing(paw, iterations=3))
        paw = ndimage.binary_dilation(paw, iterations=3) & A & band(PAW_Y, H)
        paw &= np.arange(W)[None, :] >= box[0]
        paw &= np.arange(W)[None, :] < box[1]
        legm[s] |= paw
    for s in "LR":
        legm[s] &= A & band(LEG_TOP, H)
    if cl.get("trim"):
        line_r, margin = cl["trim"]
        for s in "LR":
            m = legm[s]
            inside = rk.largest(m & ~dark, cl["pivot"][s])
            leg = ndimage.binary_fill_holes(inside | (m & dark & ndimage.binary_dilation(inside, iterations=line_r)))
            legm[s] = leg | (ndimage.binary_dilation(leg, iterations=margin) & m & A)
    leg_any = legm["L"] | legm["R"]
    behind = ndimage.binary_dilation(leg_any, iterations=1) & band(LEG_TOP, PAW_Y + 4) & A
    if cl.get("behind_src"):
        bs0, bs1 = cl["behind_src"]
        BEHIND = inpaint(behind, A & ~leg_any & band(bs0, bs1), sigma=7)
    else:
        BEHIND = np.zeros((H, W, 4), np.uint8)
    LEGS = {s: C.rgba(C.up(legm[s], push=2)) for s in "LR"}
    cover_cols = {s: ndimage.binary_dilation(legm[s], iterations=3) & band(LEG_TOP - 6, LEG_CUT + 4) for s in "LR"}
    fade_cut = np.clip((LEG_CUT - C.Y2) / 3.0, 0, 1)
    COVERS = {s: C.rgba(C.up(cover_cols[s] & A, push=0) * fade_cut) for s in "LR"}

    # ------------------------------------------------------------ tail (behind the right haunch)
    ct = cfg.get("tail")
    tail = np.zeros((H, W), bool)
    TAIL1 = TAIL2 = None
    TAIL_JOINT = {}
    if ct:
        tail = A & rk.poly_mask(S.shape, ct["box"])
        haunch = np.zeros((H, W), bool)
        hr0, hr1 = ct["haunch_rows"]
        hx0, hx1 = ct.get("haunch_x", (0, 0))
        if ct.get("haunch_ellipse"):     # the haunch an ellipse (its outline in) and all left of its centre
            ecx, ecy, erx, ery = ct["haunch_ellipse"]
            haunch = rk.ellipse_mask(S.shape, ecx, ecy, erx + 2, ery + 2) > 0.5
            haunch |= (np.arange(W)[None, :] < ecx) & band(hr0, hr1)
        for y in range(hr0, hr1) if not ct.get("haunch_ellipse") else []:
            xs = np.nonzero(dark[y, hx0:hx1])[0]
            if len(xs) == 0:
                continue
            run_end = hx0 + xs[0]
            while run_end + 1 < W and dark[y, run_end + 1]:
                run_end += 1
            haunch[y, :run_end + 1] = True
        tail &= ~haunch
        tail &= ~band(hr1, H)
        tail = rk.largest(ndimage.binary_opening(tail, iterations=1))
        tail = ndimage.binary_fill_holes(tail)
        if ct.get("grow"):                  # the outline's thin wisps the opening took off
            tail |= ndimage.binary_dilation(tail, iterations=ct["grow"]) & A & rk.poly_mask(S.shape, ct["box"]) & ~haunch
        rr0, rr1 = ct["root_rows"]
        tail_root = ndimage.binary_dilation(tail, iterations=10) & haunch & A & band(rr0, rr1) & ~leg_any
        TB, TJ, TT, TER = ct["base"], ct["joint"], ct["tip"], ct["er"]
        d1, d2 = unit(TB, TJ), unit(TJ, TT)
        ta = C.up(tail, push=2) + C.up(tail_root, push=0) * (1 - C.up(tail, push=2))
        ta_in = C.up(ndimage.binary_erosion(tail, iterations=3), push=0)
        far = C.beyond(TJ, d2)
        TAIL2 = C.rgba(ta * np.maximum(far, C.inside(TJ, TER - 1)))
        TAIL1 = C.rgba(np.clip(ta * (1 - far) + ta_in * C.inside(TJ, TER) * far, 0, 1))
        TAIL_JOINT = C.joint_patches(TAIL1, TAIL2, TJ, TER, d1, signs=(1, -1), max_deg=ct.get("max_deg", 40), ink=3.0,
                                     colour_ok=lambda rgb: rk.skin_like(rgb) | (rgb[..., :3].min(axis=-1) > 200))

    # ------------------------------------------------------------ static body (the sheet, holes cut)
    holes = head_inner | leg_any | tail | (ndimage.binary_dilation(leg_any | tail, iterations=4) & ~A)
    ct = ct or {}
    if ct.get("fringe_r"):             # the keyed background's light fringe round the tail (it showed when the tail swung)
        holes |= ndimage.binary_dilation(tail, iterations=ct["fringe_r"]) & (S[..., 3] < 200)
    if cfg.get("static_min"):        # the keyed fringe's islands left beside the cut pieces
        keep = (S[..., 3] > 0) & ~holes
        lab, n = ndimage.label(keep)
        sz = ndimage.sum(keep, lab, range(1, n + 1))
        holes |= keep & np.isin(lab, 1 + np.nonzero(sz < cfg["static_min"])[0])
    STATIC = S.copy()
    STATIC[..., 3] = (S[..., 3] * ~holes).astype(np.uint8)
    cn = cfg["neck_fill"]
    under = ndimage.binary_erosion(head_a, iterations=4) & rk.poly_mask(S.shape, cn["poly"])
    NECK = inpaint(under, A & ~headz & band(*cn["src_rows"]), sigma=cn.get("sigma", 8))
    l1 = ndimage.binary_erosion(A, iterations=3)
    if not cl.get("l1_keep"):          # Gemini's legs are redrawn: none under the sheet's
        l1 &= ~(ndimage.binary_dilation(leg_any, iterations=4) & band(LEG_TOP - 10, H))
    if ct.get("l1_clear"):             # Gemini's body has its own (shorter) tail: none under the sheet's
        l1 &= ~ndimage.binary_dilation(tail, iterations=ct["l1_clear"])
    if cl.get("l1_match"):            # Gemini's body a shade off the sheet's: a smooth offset field, from round the legs
        sg = cl["l1_match"] * RES
        ok = C.up_hard(A & ~ndimage.binary_dilation(leg_any | dark, iterations=3)) & (BODY_L1[..., 3] > 200)
        ok &= BODY_L1[..., :3].min(axis=-1) > 120
        diff = C.S2[..., :3].astype(np.float32) - BODY_L1[..., :3].astype(np.float32)
        wgt = ndimage.gaussian_filter(ok.astype(np.float32), sg)
        off = np.stack([ndimage.gaussian_filter(diff[..., k] * ok, sg) for k in range(3)], axis=2) / np.maximum(wgt[..., None], 1e-6)
        idx = ndimage.distance_transform_edt(wgt < 0.02, return_distances=False, return_indices=True)
        off = off[idx[0], idx[1]]
        BODY_L1 = BODY_L1.copy()
        BODY_L1[..., :3] = np.clip(BODY_L1[..., :3] + off, 0, 255).round().astype(np.uint8)
    BODY_L1 = rk.with_alpha(BODY_L1, C.up(l1, push=0))

    # ------------------------------------------------------------ face (Gemini mouths and lids)
    fm = cfg["mouth"]
    fur_ok = (lambda rgb: rgb[..., :3].min(axis=-1) > 190) if cfg.get("light_fur") else None
    cx, cy, rx, ry = fm["ell"]
    head2_in = C.up_hard(ndimage.binary_erosion(head_a & ~band(fm["head_cut_y"], H), iterations=3))
    clip_m = rk.ellipse_mask(R2, cx * RES, cy * RES, rx * RES, ry * RES, feather=3 * RES) * head2_in
    mc = part(HF, f"mouth_{fm.get('ref', 'closed')}")
    rm = register(S, mc, fm["box"], fm["scales"])
    MOUTHS, MREG = {}, {}
    for name in fm["variants"]:
        pc = part(HF, f"mouth_{name}")
        s = rm["scale"]
        # same scale as the closed mouth; each lined up on its own nose (the top 35 % of the piece)
        wgt = np.zeros(pc.shape[:2], np.float32)
        wgt[: int(pc.shape[0] * 0.35)] = 1
        r = register(S, pc, (rm["x"] - 14, rm["y"] - 14, rm["x"] + 14 + round(pc.shape[1] * s) + 2,
                             rm["y"] + 14 + round(pc.shape[0] * s) + 2), (s * 0.999, s * 1.001), steps=2, weight=wgt)
        MREG[name] = {k: round(float(v), 3) for k, v in r.items()}
        MOUTHS[name] = C.face_patch(C.place(pc, s, r["x"], r["y"]), clip_m, own_edge=fm.get("own_edge"), colour_ok=fur_ok)
    fe = cfg["eyes"]
    eo = part(HF, "eyes_open")
    re_ = register(S, eo, fe["box"], fe["scales"])
    erx, ery = fe["r"]
    lids = np.clip(sum(rk.ellipse_mask(R2, ex * RES, ey * RES, erx * RES, ery * RES, feather=2 * RES)
                       for ex, ey in fe["centres"]), 0, 1) * head2_in
    LIDS = {}
    for name in ["half", "closed"]:
        pc = part(HF, f"eyes_{name}")
        s = re_["scale"]
        LIDS[name] = C.face_patch(C.place(pc, s, re_["x"] + (eo.shape[1] - pc.shape[1]) * s / 2,
                                          re_["y"] + (eo.shape[0] - pc.shape[0]) * s / 2), lids,
                                   own_edge=fe.get("own_edge"), colour_ok=fur_ok)

    # ------------------------------------------------------------ review PNGs
    save_parts(P, {"body_l1": BODY_L1, "static": STATIC, "neck_fill": NECK, "ear_fill": EAR_FILL, "behind_legs": BEHIND,
                   "head": HEAD, **{f"ear_{s}": v for s, v in EARS.items()}, **{f"leg_{s}": v for s, v in LEGS.items()},
                   **{f"cover_{s}": v for s, v in COVERS.items()}, **({"tail1": TAIL1, "tail2": TAIL2} if cfg.get("tail") else {}),
                   **{f"tailj_{k}": v for k, v in TAIL_JOINT.items() if k in ("p020", "m020", "p040", "m040")},
                   **{f"mouth_{k}": v for k, v in MOUTHS.items()}, **{f"eyes_{k}": v for k, v in LIDS.items()}})

    # ------------------------------------------------------------ SVG for `toon import`
    OX, OY = cfg["origin"]
    NECK_P = cfg["neck"]
    g = Svg(C, (OX, OY))
    g.bone("body", (OX, OY), (OX, cfg.get("body_top_y", 300)))
    g.bone("head", NECK_P, (NECK_P[0], cfg.get("head_tip_y", 40)), "body")
    for s, e in EAR.items():
        g.bone(f"ear_{s}", e["pivot"], e["tip"], "head")
    for s in "LR":
        g.bone(f"leg_{s}", cl["pivot"][s], cl["tip"][s], "body")
    if cfg.get("tail"):
        g.bone("tail1", TB, TJ, "body")
        g.bone("tail2", TJ, TT, "tail1")
    # back to front: the tail, the body, the fills, the legs and their covers, ears, head, face
    if cfg.get("tail"):
        g.part("tail2", "tail2", TAIL2)
        g.part("tail1", "tail1", TAIL1)
        g.switch("tailj", "off", "tail1")
        for k, v in TAIL_JOINT.items():
            g.switch("tailj", k, "tail1", v)
    g.part("bodyL1", "body", BODY_L1)
    g.part("neckFill", "body", NECK)
    g.part("static", "body", STATIC)
    if cl.get("behind_src"):
        g.part("behindLegs", "body", BEHIND)
    for s in "LR":
        g.part(f"leg_{s}", f"leg_{s}", LEGS[s])
        g.part(f"cover_{s}", "body", COVERS[s])
    g.part("earFill", "head", EAR_FILL)
    for s in EAR:
        g.part(f"ear_{s}", f"ear_{s}", EARS[s])
    g.part("head", "head", HEAD)
    g.switch("mouth", "rest", "head")
    for k, v in MOUTHS.items():
        g.switch("mouth", k, "head", v)
    g.switch("eyes", "open", "head")
    for k, v in LIDS.items():
        g.switch("eyes", k, "head", v)
    n = g.write(D / f"{cfg['name']}-rig.svg")

    report = {"mouth_reg": MREG, "eyes_reg": {k: round(float(v), 3) for k, v in re_.items()},
              "tail_joint_variants": len(TAIL_JOINT), "svg_kb": round(n / 1024)}
    (D / "build").mkdir(exist_ok=True)
    (D / "build/report.json").write_text(json.dumps(report, indent=1), encoding="utf-8")
    print(json.dumps(report))
