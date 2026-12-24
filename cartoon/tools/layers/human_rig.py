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
  elbow_y, wrist_y, fore_end              rows (or per side in the arm's dict)
  hands: {folder, variants, boxes {R, L}, caps {R, L}, mirror "L"|"R"|"auto"|None, scales}
                                          (mirror "L": the left hand is the right row mirrored, when
                                          Gemini drew both rows as the same hand)
  face: {folder, mouth {ref, box, scales, ell (cx, cy, rx, ry), variants},
         eyes {box, scales, centres, r (rx, ry)}, brows {box, scales, centres, r, variants} | None}
  extra(ctx) -> None                      optional: more pieces (ctx has C, S, A, parts, svg hooks)
"""
import json
import numpy as np
from PIL import Image
from scipy import ndimage

import rigkit as rk
from cutout import Cut, Svg, build_arm, build_hands, save_parts
from register import register
from slice import slice_folder


def _arm_mask(C, cfg_arm, body1, headz):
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
        m = (diff > cfg_arm.get("diff_t", 90)) & A & box & ~headz
        m = ndimage.binary_opening(m, iterations=1)
        m = rk.largest(m)
        for poly in cfg_arm.get("add", []):
            m |= A & rk.poly_mask(C.S.shape, poly) & ~headz
        m = ndimage.binary_fill_holes(ndimage.binary_closing(m, iterations=2)) & A & box
        # the arm's outline pixels next to it that the body does not have
        m |= ndimage.binary_dilation(m, iterations=2) & A & box & (diff > 40) & ~headz
    return rk.largest(m)


def _hand_pieces(part, folder, side, variants, mirror):
    own = {v: part(folder, f"hand_{side}_{v}") for v in variants}
    if not mirror:
        return own, False
    other = "L" if side == "R" else "R"
    flip = {v: np.ascontiguousarray(part(folder, f"hand_{other}_{v}")[:, ::-1]) for v in variants}
    return own, flip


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
    for s in "RL":
        ca = cfg["arms"][s]
        am = _arm_mask(C, ca, body1, headz)
        j = {k: tuple(ca[k]) for k in ("sh", "wr", "tip", "hem")}
        torso_side = A & ~am & ~headz
        ARM[s] = build_arm(C, am, j["sh"], ca.get("elbow_y", cfg.get("elbow_y")), j["wr"], j["hem"], s, BODY,
                           torso_side=torso_side, fore_end=ca.get("fore_end", cfg.get("fore_end")),
                           wrist_y=ca.get("wrist_y", cfg.get("wrist_y")),
                           sh_r=ca.get("sh_r", 14), sh_cover=ca.get("sh_cover", 20), gusset_drop=ca.get("gusset_drop", 22))
        j["el"] = ARM[s]["el"]
        JOINTS[s] = j
    arms_any = ARM["R"]["mask"] | ARM["L"]["mask"]

    # hands: each side's relaxed piece registered on the sheet's hand; with mirror "auto", the other
    # side's pieces flipped are used instead when they match the sheet's hand better
    ch = cfg["hands"]
    hand_choice = {}
    for s in "RL":
        mode = ch.get("mirror")
        own, flip = _hand_pieces(part, ch["folder"], s, ch["variants"], mode in ("auto", s))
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
    holes = head_inner | arms_any | (ndimage.binary_dilation(arms_any, iterations=4) & ~A)
    STATIC = S.copy()
    STATIC[..., 3] = (S[..., 3] * ~holes).astype(np.uint8)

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
    rm = register(S, ref, fm["box"], fm.get("scales", (0.15, 0.5)))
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
    re_ = register(S, eo, fe["box"], fe.get("scales", (0.15, 0.5)))
    ex_r, ey_r = fe["r"]
    lids = np.clip(sum(rk.ellipse_mask(R2, ex * RES, ey * RES, ex_r * RES, ey_r * RES, feather=2 * RES)
                       for ex, ey in fe["centres"]), 0, 1) * head2_in
    LIDS = {name: C.face_patch(_centred(C, part(cf["folder"], f"eyes_{name}"), eo, re_), lids) for name in ("half", "closed")}
    BROWS, rb = {}, None
    fb = cf.get("brows")
    if fb:
        bn = part(cf["folder"], "brows_neutral")
        rb = register(S, bn, fb["box"], fb.get("scales", (0.15, 0.5)))
        bx_r, by_r = fb["r"]
        clip_b = np.clip(sum(rk.ellipse_mask(R2, bx * RES, by * RES, bx_r * RES, by_r * RES, feather=2 * RES)
                             for bx, by in fb["centres"]), 0, 1) * head2_in
        for name in fb.get("variants", ["raised", "angry", "sad"]):
            BROWS[name] = C.face_patch(_centred(C, part(cf["folder"], f"brows_{name}"), bn, rb), clip_b)

    ctx = {"C": C, "S": S, "A": A, "W": W, "H": H, "RES": RES, "part": part, "BODY": BODY, "body1": body1,
           "headz": headz, "head_a": head_a, "ARM": ARM, "JOINTS": JOINTS, "STATIC": STATIC,
           "behind": [], "front": [], "head_front": [], "bones": [], "pieces": {}}
    if cfg.get("extra"):
        cfg["extra"](ctx)
        STATIC = ctx["STATIC"]

    # review PNGs
    pieces = {"body": BODY, "static": STATIC, "head": HEAD}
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
    g.part("static", "body", STATIC)
    for s in "LR":
        g.arm(s, ARM[s], HANDS[s])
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
              "mouth_reg": rm, "eyes_reg": re_, "brows_reg": rb, "hand_mirror": hand_choice,
              "hands": {s: {k: HANDS[s][k] for k in ("scale", "score", "skin_offset", "trim")} for s in "RL"},
              "svg_kb": round(n / 1024)}
    (D / "build").mkdir(exist_ok=True)
    (D / "build/report.json").write_text(json.dumps(report, indent=1, default=float), encoding="utf-8")
    print(json.dumps(report, default=float))
    return ctx
