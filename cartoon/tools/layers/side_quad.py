"""A side-view cut-out rig for a four-legged character (cat, dog) from a locked side sheet + Gemini side
layers, from a config. The rig faces RIGHT (the engine mirrors an actor walking left).

    from side_quad import build
    build(CFG, D)      # writes parts/, <name>-side-rig.svg, build/rest.png, build/report.json

Sheet px throughout (the sheet as the rig faces: `mirror: True` flips a left-facing locked sheet, and
Gemini's pieces drawn from it). What comes from where:
- head (with ears, face) and tail: the locked sheet's own pixels, cut by polygons
- body (no head, legs, tail): Gemini's edit of the sheet (a full-canvas edit, so it lines up exactly)
- legs: Gemini's two pieces per leg (upper; lower with the paw). The lower piece is registered on the
  sheet's leg (one scale for the image, from the first leg), the upper hung above it, its knee cap on
  the lower's top: the upper's top goes under the body
- face switches: Gemini eye and mouth patches registered on the sheet, clipped to an ellipse

CFG:
  name, sheet, mirror, layers, slice, body: {file, part}
  head: {poly, pivot}, tail: {poly, pivot, tip}
  legs: {file, scale_from (leg id), scales, order (draw order, far first),
         <id>: {upper, lower, search (box for the lower piece), bend}}   ids: fN fF bN bF
  face: {file_eyes, eyes {variant: part}, eye (cx, cy, rx, ry), eye_scales, eye_reg {scale, x, y} (optional),
         file_mouths, mouths {variant: part}, mouth (cx, cy, rx, ry), mouth_scales}
  top: the head's top y (the rig's height)
"""
import json
import numpy as np
from PIL import Image
from scipy import ndimage

import rigkit as rk
from register import register
from slice import slice_folder
from side_rig import RES, Piece, caps, _over, _resize


def _match_fur(canvas, S, RES, ell):
    """A face patch's fur (or skin) shifted to the sheet's colour round it (cfg "eye_match" /
    "mouth_match"): Gemini's eye pieces come on a patch of fur a shade off the sheet's, which showed
    as an oval round a closed eye. Both colours are measured on a band just outside the clip (the
    patch, not yet clipped, runs on past it), where neither has the eye; only pixels near the
    patch's fur colour move (the eye's ink, white and iris stay)."""
    H, W = S.shape[:2]
    sheet = np.asarray(Image.fromarray(S).resize((W * RES, H * RES), Image.BILINEAR)).astype(float)
    inside = ell > 0.02
    band = ndimage.binary_dilation(inside, iterations=6 * RES) & ~inside
    band &= (canvas[..., 3] > 200) & (sheet[..., 3] > 200)
    if band.sum() < 20:
        return canvas
    pc = canvas[..., :3].astype(float)
    fur_p = np.median(pc[band], 0)
    fur_s = np.median(sheet[..., :3][band], 0)
    near = np.clip(1 - np.linalg.norm(pc - fur_p, axis=-1) / 60.0, 0, 1)[..., None]
    out = canvas.copy()
    out[..., :3] = np.clip(pc + near * (fur_s - fur_p), 0, 255).astype(np.uint8)
    return out


def _load(SL, f, n, mirror):
    a = rk.load_rgba(SL / f / f"{n}.png")
    return a[:, ::-1].copy() if mirror else a


def _sole(a):
    """The middle of a paw's sole (piece px): the lowest opaque rows' centre."""
    m = a[..., 3] > 128
    ys, xs = np.nonzero(m)
    k = ys >= ys.max() - 3
    return float(xs[k].mean()), float(ys.max())


def _hide_joins(body, uppers, band):
    """Paint the dark outline pixels in the body's edge band that lie over a leg's top with the colour
    of the nearest light body pixel. Returns how many pixels were painted."""
    from scipy import ndimage
    a = body.a
    B = a[..., 3] > 128
    edge = B & ~ndimage.binary_erosion(B, iterations=band * RES)
    leg = np.zeros(B.shape, bool)
    for u in uppers:
        c = rk.paste(B.shape, u.a, int(round(u.x * RES)), int(round(u.y * RES)))[..., 3] > 200
        leg |= ndimage.binary_erosion(c, iterations=RES)    # well inside the leg, not its own outline
    lum = a[..., :3].astype(np.float32) @ np.array([0.3, 0.59, 0.11], np.float32)
    dark = lum < 125
    near = ndimage.binary_dilation(edge & leg & dark, iterations=2 * RES) & leg
    fix = near & B
    fringe = near & ~B          # the outline's soft outer edge, over the leg: dropped
    if not fix.any():
        return 0
    good = B & ~fix & ~ndimage.binary_dilation(dark, iterations=RES)
    _, (iy, ix) = ndimage.distance_transform_edt(~good, return_indices=True)
    out = a.copy()
    src = out[..., :3][iy, ix]
    soft = ndimage.gaussian_filter(fix.astype(np.float32), RES * 0.7)[..., None]
    out[..., :3] = (out[..., :3] * (1 - soft) + src * soft).astype(np.uint8)
    out[..., 3] = np.maximum(out[..., 3], (fix * 255).astype(np.uint8))
    out[..., 3][fringe] = 0
    body.a = out
    return int(fix.sum())


def build(cfg, D):
    SL = cfg["slice"]
    if not (SL / "manifest.json").exists():
        slice_folder(cfg["layers"], SL)
    (D / "build").mkdir(exist_ok=True)
    mir = cfg.get("mirror", False)
    S = rk.load_rgba(cfg["sheet"])
    if mir:
        S = S[:, ::-1].copy()
    H, W = S.shape[:2]
    rep = {"sheet": cfg["sheet"].name, "size": [W, H], "mirror": mir}

    # body: Gemini's full-canvas edit, resized onto the sheet
    b = _load(SL, cfg["body"]["file"], cfg["body"]["part"], mir)
    ba = _resize(b, W * RES / b.shape[1])
    if ba.shape[:2] != (H * RES, W * RES):   # Gemini's canvas ratio can round a pixel off the sheet's
        ba = np.asarray(Image.fromarray(b).resize((W * RES, H * RES), Image.LANCZOS))
    body = Piece(ba, 0, 0)
    # only inside the sheet's silhouette: Gemini's edit may run a little past it (a neck stub)
    from scipy import ndimage
    sil = ndimage.binary_dilation(_resize(S, RES)[..., 3] > 40, iterations=RES)
    body.a = body.a.copy()
    body.a[..., 3] = (body.a[..., 3] * sil).astype(np.uint8)

    def sheet_cut(poly):
        m = rk.soft_cut((H, W), poly, cfg.get("cut_grow", 4))
        a = S.copy()
        a[..., 3] = (a[..., 3] * m).astype(np.uint8)
        return Piece(_resize(a, RES), 0, 0)

    head = sheet_cut(cfg["head"]["poly"])
    tail = sheet_cut(cfg["tail"]["poly"]) if cfg.get("tail") else None

    # legs
    lg = cfg["legs"]
    first = lg["scale_from"]
    spec = lg[first]
    lo = _load(SL, lg["file"], spec["lower"], mir)
    r0 = register(S, lo, spec["search"], lg["scales"])
    scale = r0["scale"]
    rep["leg_scale"] = r0
    legs = {}
    for lid in lg["order"]:
        sp = lg[lid]
        lo = _load(SL, lg["file"], sp["lower"], mir)
        up = _load(SL, lg["file"], sp["upper"], mir)
        r = register(S, lo, sp["search"], (scale * 0.97, scale * 1.03), steps=5)
        rep[f"leg_{lid}"] = r
        lower = Piece.at(lo, r["scale"], (0, 0), (r["x"], r["y"]))
        lt = caps(lo)[0]
        knee = lower.sheet_point(lt, r["scale"])
        sole = lower.sheet_point(_sole(lo), r["scale"])
        ut, ub = caps(up)
        if lg.get("near_over") and lid.endswith("N"):
            # drawn over the body: the top fades into it (the haunch, the shoulder), no cap line
            up = up.copy()
            ys = np.nonzero(up[..., 3].max(1) > 0)[0]
            y0, y1 = ys.min(), int(ut[1] + lg.get("fade", 0.35) * (ub[1] - ut[1]))
            ramp = np.clip((np.arange(up.shape[0]) - y0) / max(1, y1 - y0), 0, 1) ** 1.5
            up[..., 3] = (up[..., 3] * ramp[:, None]).astype(np.uint8)
        upper = Piece.at(up, r["scale"], ub, knee)
        hip = upper.sheet_point(ut, r["scale"])
        # a shoulder blade or haunch top past the sheet's outline (above the back) is cut off
        x0, y0 = int(round(upper.x * RES)), int(round(upper.y * RES))
        win = rk.paste(upper.a.shape[:2], sil.astype(np.uint8)[..., None].repeat(4, -1) * 255, -x0, -y0)[..., 3] > 0
        upper.a = upper.a.copy()
        upper.a[..., 3] = (upper.a[..., 3] * win).astype(np.uint8)
        legs[lid] = {"U": upper, "L": lower, "hip": hip, "knee": knee, "sole": sole, "bend": sp.get("bend", 1)}
    ground = max(l["sole"][1] for l in legs.values())
    # every paw on the ground: a leg whose registered sole sits a little high is moved down onto it
    for l in legs.values():
        dy = ground - l["sole"][1]
        if dy > 0:
            for k in ("U", "L"):
                l[k].y += dy
            l["hip"], l["knee"], l["sole"] = [(p[0], p[1] + dy) for p in (l["hip"], l["knee"], l["sole"])]
    rep["ground"] = ground

    # the body's own outline where a leg hangs from it (Gemini drew the body alone, so it closes its
    # haunch and shoulder with a dark line): painted over with the fur next to it, not cut away, so a
    # swinging leg opens no notch in the body
    if lg.get("hide_joins", True):
        rep["joins_hidden_px"] = _hide_joins(body, [l[k] for l in legs.values() for k in ("U", "L")], lg.get("join_band", 9))

    # face switches
    face = {"eyes": {}, "mouths": {}}
    fc = cfg.get("face") or {}
    for kind, fkey, skey, ekey, sckey in (("eyes", "file_eyes", "eyes", "eye", "eye_scales"),
                                         ("mouths", "file_mouths", "mouths", "mouth", "mouth_scales")):
        if not fc.get(skey):
            continue
        cx, cy, rx, ry = fc[ekey]
        ell = rk.ellipse_mask((H * RES, W * RES), cx * RES, cy * RES, rx * RES, ry * RES, feather=1.5 * RES)
        ref = None
        for v, part in fc[skey].items():
            src = _load(SL, fc[fkey], part, mir)
            if ref is None and fc.get(f"{ekey}_reg"):
                # measured instead of registered (cfg "eye_reg" / "mouth_reg": {scale, x, y}), when
                # Gemini's piece is drawn too unlike the sheet for the search to find
                ref = dict(fc[f"{ekey}_reg"], score=None)
                rep[f"face_{kind}"] = ref
            if ref is None:
                box = (max(0, int(cx - rx * 2.4)), max(0, int(cy - ry * 2.4)), min(W, int(cx + rx * 2.4)), min(H, int(cy + ry * 2.4)))
                ref = register(S, src, box, fc[sckey])
                rep[f"face_{kind}"] = ref
            pc = Piece.at(src, ref["scale"], (0, 0), (ref["x"], ref["y"]))
            canvas = rk.paste((H * RES, W * RES), pc.a, int(round(pc.x * RES)), int(round(pc.y * RES)))
            if fc.get(f"{ekey}_match"):
                canvas = _match_fur(canvas, S, RES, ell)
            canvas[..., 3] = (canvas[..., 3] * ell).astype(np.uint8)
            face[kind][v] = canvas

    # review: the head with every face switch, for checking where the patches sit
    if face["eyes"] or face["mouths"]:
        (D / "build").mkdir(exist_ok=True)
        tiles = []
        for kind in ("eyes", "mouths"):
            for v, c in face[kind].items():
                t = _over(c, head.a if head.a.shape == c.shape else rk.paste(c.shape[:2], head.a, int(round(head.x * RES)), int(round(head.y * RES))))
                tiles.append(t)
        if tiles:
            bx = rk.crop_box(head.a)
            crop = [t[bx[1]:bx[3], bx[0]:bx[2]] for t in tiles]
            strip = np.concatenate(crop, 1)
            Image.fromarray(strip).save(D / "build" / "face.png")

    # --- SVG
    L = []
    # an animal sitting up (a rabbit) may have hind legs only: its front paws stay in the body drawing
    near_soles = [legs[k]["sole"][0] for k in ("fN", "bN") if k in legs]
    ox = sum(near_soles) / len(near_soles)
    L.append(f"<circle id='origin' cx='{ox:.2f}' cy='{ground:.2f}' r='2'/>")

    def bone(name, a, b_, parent=None):
        pid = f"bone:{name}" + (f"@{parent}" if parent else "")
        L.append(f"<line id='{pid}' x1='{a[0]:.2f}' y1='{a[1]:.2f}' x2='{b_[0]:.2f}' y2='{b_[1]:.2f}'/>")

    def img(pc=None, canvas=None):
        arr, x, y = (pc.a, pc.x, pc.y) if pc is not None else (canvas, 0, 0)
        bx = rk.crop_box(arr)
        if bx is None:
            return "<rect width='0' height='0'/>"
        x0, y0, x1, y1 = bx
        return rk.svg_image_placed(arr[y0:y1, x0:x1], x + x0 / RES, y + y0 / RES, (x1 - x0) / RES, (y1 - y0) / RES)

    def part(name, bn, pc):
        L.append(f"<g id='part:{name}@{bn}'>{img(pc)}</g>")

    def switch(name, v, bn, canvas=None):
        body_ = img(canvas=canvas) if canvas is not None else "<rect width='0' height='0'/>"
        L.append(f"<g id='switch:{name}/{v}@{bn}'>{body_}</g>")

    hips = [legs["bN"]["hip"], legs["bF"]["hip"]]
    shoulders = [legs[k]["hip"] for k in ("fN", "fF") if k in legs] or [tuple(cfg["body"]["shoulder"])]
    hip = (sum(p[0] for p in hips) / 2, sum(p[1] for p in hips) / 2)
    sh = (sum(p[0] for p in shoulders) / 2, sum(p[1] for p in shoulders) / 2)
    bone("body", hip, sh)
    hp = cfg["head"]["pivot"]
    bone("head", hp, (hp[0] + 40, hp[1] - 60), "body")
    if tail:
        bone("tail", cfg["tail"]["pivot"], cfg["tail"]["tip"], "body")
    for lid, l in legs.items():
        bone(f"leg_{lid}", l["hip"], l["knee"], "body")
        bone(f"low_{lid}", l["knee"], l["sole"], f"leg_{lid}")

    if tail:
        part("tail", "tail", tail)
    for lid in lg["order"]:
        if lid.endswith("F"):
            part(f"leg_{lid}", f"leg_{lid}", legs[lid]["U"])
            part(f"low_{lid}", f"low_{lid}", legs[lid]["L"])
    near = [lid for lid in lg["order"] if lid.endswith("N")]

    def near_legs():
        for lid in near:
            part(f"low_{lid}", f"low_{lid}", legs[lid]["L"])
            part(f"leg_{lid}", f"leg_{lid}", legs[lid]["U"])

    if not lg.get("near_over"):
        near_legs()
    part("body", "body", body)
    if lg.get("near_over"):
        near_legs()
    part("head", "head", head)
    if face["eyes"]:
        switch("eyes", "open", "head")
        for v, c in face["eyes"].items():
            if v != "open":
                switch("eyes", v, "head", c)
    if face["mouths"]:
        switch("mouth", "rest", "head")
        for v, c in face["mouths"].items():
            switch("mouth", v, "head", c)
    top = cfg.get("top", 5)
    L.append(f"<circle id='anchor:head@head' cx='{hp[0] + 30:.2f}' cy='{(hp[1] + top) / 2:.2f}' r='2'/>")
    L.append(f"<circle id='anchor:top@head' cx='{hp[0]:.2f}' cy='{top:.2f}' r='2'/>")
    svg_h = int(np.ceil(ground + 4))
    svg = f"<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 {W} {svg_h}'>\n" + "\n".join(L) + "\n</svg>"
    (D / f"{cfg['name']}-side-rig.svg").write_text(svg, encoding="utf-8")

    comp = np.zeros((svg_h * RES, W * RES, 4), np.uint8)
    order = ([tail] if tail else []) + [legs[l][k] for l in lg["order"] if l.endswith("F") for k in ("U", "L")] \
        + ([body] + [legs[l][k] for l in near for k in ("L", "U")] if lg.get("near_over") else [legs[l][k] for l in near for k in ("L", "U")] + [body]) + [head]
    for pc in order:
        comp = _over(rk.paste(comp.shape[:2], pc.a, int(round(pc.x * RES)), int(round(pc.y * RES))), comp)
    Image.fromarray(comp).save(D / "build" / "rest.png")
    rep["joints"] = {lid: {k: l[k] for k in ("hip", "knee", "sole")} for lid, l in legs.items()}
    rep["origin"] = (ox, ground)
    (D / "build" / "report.json").write_text(json.dumps(rep, indent=1, default=float), encoding="utf-8")
    return rep
