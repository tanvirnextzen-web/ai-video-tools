"""A side-view (profile) cut-out rig from a locked side sheet + Gemini side layers, from a config.

    from side_rig import build
    build(CFG, D)      # D: the rig folder; writes parts/, <name>-side-rig.svg, build/report.json

The rig faces RIGHT (the engine mirrors an actor walking left), so it is built on the locked
`-right.png` sheet and the Gemini pieces (drawn facing left, from the `-left.png` sheet) are
mirrored. Sheet px throughout, y down; the root sits on the ground under the hips.

What comes from where:
- head: the locked sheet's own pixels above the neck line (`head_cut`): the drawing does not change
- body (torso without head, arms, legs): Gemini's edit of the sheet, registered on the sheet
- arms, legs, feet, hands: Gemini pieces, each placed upright in a chain: a piece's top joint
  (the middle of its rounded cap) on the joint above, its bottom joint is the next piece's top.
  One scale per Gemini image (registered once), so the pieces keep Gemini's proportions and the
  joints meet; the legs' length then gives the ground.
- face switches (eyes, mouths): Gemini patches registered on the sheet's eye and mouth, clipped

CFG:
  name, sheet, layers (Gemini folder), slice (where to slice it)
  body: {file, part, search (box), scales}
  head_cut: polygon (sheet px) of the head; neck: the head's pivot
  arms: {file, scale | reg: {part, search, scales}, upper, fore, hands: {variant: (part, wrist side)},
         far: {upper, fore, hands}, far_dx, shoulder (optional: else from reg)}
  legs: {file, scale, hip (near hip joint), far_dx, near: {thigh, shin, foot, toes}, far: {...}}
  face: {file, eyes: {variant: part}, eye: (cx, cy, rx, ry), eye_scales, mouths: {variant: part},
         mouth: (cx, cy, rx, ry), mouth_scales}
"""
import json
import numpy as np
from PIL import Image
from scipy import ndimage

import rigkit as rk
from register import register
from slice import slice_folder

RES = 3   # working resolution of the placed pieces (x sheet px)


def _load(SL, f, n, mirror=True, rotate=0):
    """A sliced piece. Gemini draws most sets facing left, so they are mirrored by default; a group
    with "mirror": False is already facing right. "rotate" (90, 180, 270, clockwise) stands a piece
    drawn lying down upright, before the mirror."""
    a = rk.load_rgba(SL / f / f"{n}.png")
    if rotate == "auto":
        a = upright(a)
    elif rotate and rotate % 90 == 0:
        a = np.ascontiguousarray(np.rot90(a, k=-(rotate // 90)))
    elif rotate:
        a = np.asarray(Image.fromarray(a).rotate(-rotate, resample=Image.BICUBIC, expand=True))
    return a[:, ::-1].copy() if mirror else a


def upright(a):
    """A limb piece drawn at a slant (Gemini lays sleeves and forearms at any angle) stood upright: its
    long axis (the alpha's principal axis) turned vertical, the end nearer the piece's top-left (the
    shoulder or elbow end, where Gemini starts a limb) at the top."""
    ys, xs = np.nonzero(a[..., 3] > 128)
    P = np.stack([xs, ys], 1).astype(float)
    c = P.mean(0)
    w, V = np.linalg.eigh(np.cov((P - c).T))
    v = V[:, np.argmax(w)]
    t = (P - c) @ v
    lo, hi = P[t <= np.quantile(t, 0.1)], P[t >= np.quantile(t, 0.9)]
    if lo.sum(1).mean() > hi.sum(1).mean():      # the top-left end must come out on top
        v = -v
    ang = np.degrees(np.arctan2(v[1], v[0]))      # image coords (y down): 90 = pointing down
    d = 90.0 - ang                                # clockwise turn that points the axis down
    if abs(d) < 0.5:
        return a
    return np.asarray(Image.fromarray(a).rotate(-d, resample=Image.BICUBIC, expand=True))


def _ld(SL, grp, n):
    return _load(SL, grp["file"], n, grp.get("mirror", True), grp.get("rotate", 0))


def _resize(a, s):
    im = Image.fromarray(a)
    return np.asarray(im.resize((max(2, round(im.width * s)), max(2, round(im.height * s))), Image.LANCZOS))


def caps(a, side_a="top", side_b="bottom", band=0.12):
    """The middles of a limb piece's two end caps (piece px): the centre of the opaque run a little in
    from each end (the cap's widest row is its centre: a rounded cap's middle sits its half-width in)."""
    m = a[..., 3] > 128
    ys, xs = np.nonzero(m)
    out = []
    for side in (side_a, side_b):
        if side in ("top", "bottom"):
            y0, y1 = ys.min(), ys.max()
            span = y1 - y0
            w = (xs.max() - xs.min())
            # the cap's middle: half the piece's width in from the end (a round cap)
            yc = int(y0 + min(w * 0.45, span * 0.3)) if side == "top" else int(y1 - min(w * 0.45, span * 0.3))
            row = np.nonzero(m[yc])[0]
            out.append(((row.min() + row.max()) / 2, yc))
        else:
            x0, x1 = xs.min(), xs.max()
            span = x1 - x0
            h = ys.max() - ys.min()
            xc = int(x0 + min(h * 0.45, span * 0.3)) if side == "left" else int(x1 - min(h * 0.45, span * 0.3))
            col = np.nonzero(m[:, xc])[0]
            out.append((xc, (col.min() + col.max()) / 2))
    return out


def edge_point(a, side, frac=0.06):
    """The middle of a piece's edge on one side (a hand's wrist cut): the opaque pixels within `frac`
    of the piece's extent from that edge."""
    m = a[..., 3] > 128
    ys, xs = np.nonzero(m)
    if side == "top":
        k = ys <= ys.min() + frac * (ys.max() - ys.min())
    elif side == "bottom":
        k = ys >= ys.max() - frac * (ys.max() - ys.min())
    elif side == "left":
        k = xs <= xs.min() + frac * (xs.max() - xs.min())
    else:
        k = xs >= xs.max() - frac * (xs.max() - xs.min())
    return float(xs[k].mean()), float(ys[k].mean())


def shorten(a, new_len, axis_top, axis_bot):
    """A limb piece made shorter by taking a band out of its middle: the rows between the caps are a
    near-straight tube, so the two halves join with no step (a 6-row cross-fade over the seam).
    axis_top/bottom: the cap middles' y; new_len: the cap-to-cap length wanted (piece px)."""
    cut = int(round((axis_bot - axis_top) - new_len))
    if cut <= 2:
        return a, 0
    mid = int((axis_top + axis_bot) / 2)
    y0, y1 = mid - cut // 2, mid - cut // 2 + cut
    top, bot = a[:y0].astype(np.float32), a[y1:].astype(np.float32)
    n = min(6, len(top), len(bot))
    w = np.linspace(0, 1, n)[:, None, None]
    seam = top[-n:] * (1 - w) + bot[:n] * w
    out = np.concatenate([top[:-n], seam, bot[n:]], 0)
    return out.clip(0, 255).astype(np.uint8), cut


def sock_top(a, min_frac=0.45):
    """The first row (from the top) of a foot piece where the sock starts: most opaque pixels near
    white. The leg stub above it is cut off, so the shin is the only leg drawn above the ankle."""
    op = a[..., 3] > 128
    rgb = a[..., :3].astype(int)
    white = op & (rgb.min(-1) > 150) & (rgb.max(-1) - rgb.min(-1) < 40)   # light and grey: the sock (darker on the far leg)
    for y in range(a.shape[0]):
        n = op[y].sum()
        if n > 8 and white[y].sum() / n >= min_frac:
            return y
    return sock_top(a, min_frac - 0.1) if min_frac > 0.2 else None


class Piece:
    """A piece at its rest place: RGBA at RES x sheet px, its top-left in sheet px."""

    def __init__(self, arr_sheet_scale, x, y):
        self.a = arr_sheet_scale      # RGBA, at RES px per sheet px
        self.x, self.y = x, y

    @staticmethod
    def at(src, scale, anchor_src, anchor_sheet):
        """Gemini piece `src` scaled to sheet px by `scale`, with its point `anchor_src` on `anchor_sheet`."""
        a = _resize(src, scale * RES)
        ax, ay = anchor_src
        return Piece(a, anchor_sheet[0] - ax * scale, anchor_sheet[1] - ay * scale)

    def sheet_point(self, src_pt, scale):
        return (self.x + src_pt[0] * scale, self.y + src_pt[1] * scale)

    def box(self):
        return (self.x, self.y, self.a.shape[1] / RES, self.a.shape[0] / RES)


def _chain(src_pieces, scale, start, dx=0.0, targets=None):
    """Upright pieces hung one under the other: each piece's top cap on the joint above. targets: the
    sheet y each limb piece's bottom joint should reach (None: its own length); a longer piece is
    shortened in its middle (`shorten`), a shorter one is left as it is."""
    out, joints, p = [], [], (start[0] + dx, start[1])
    targets = list(targets or [])
    for src, kind in src_pieces:
        if kind == "limb":
            (ta, tb) = caps(src)
            want = targets.pop(0) if targets else None
            if want is not None:
                src, _ = shorten(src, (want - p[1]) / scale, ta[1], tb[1])
                (ta, tb) = caps(src)
            pc = Piece.at(src, scale, ta, p)
            joints.append(p)
            p = pc.sheet_point(tb, scale)
        else:                                  # a foot or hand: anchored at its top edge's middle
            ta = kind
            pc = Piece.at(src, scale, ta, p)
            joints.append(p)
        out.append(pc)
    joints.append(p)
    return out, joints


def cloth_legs(SL, lg):
    """Legs under a long cloth (a frock, a lungi, a saree): Gemini's shin+foot pieces only. The thigh
    is a bone with nothing drawn (the cloth hides it); each shin+foot piece is cut at its ankle (the
    first row clearly wider than the shin) into a shin on the shin bone and a foot on the foot bone.
    The shin is lengthened upward (its own cross-section repeated) so its top stays under the hem.
    lg: scale (piece px -> sheet px), hip (near hip, sheet px), knee_y, ankle_y, far_dx, near/far
    {"leg": part}."""
    out = {}
    ls = lg["scale"]
    hx, hy = lg["hip"]
    for side, spec, dx in (("N", lg["near"], 0.0), ("F", lg["far"], lg.get("far_dx", 0.0))):
        P = _ld(SL, lg, spec["leg"])
        m = P[..., 3] > 128
        H = m.shape[0]
        w = np.array([np.ptp(np.nonzero(r)[0]) if r.any() else 0 for r in m])
        w0 = float(np.median(w[int(H * 0.1):int(H * 0.4)]))
        ank = next(i for i in range(int(H * 0.3), H) if w[i] > 1.35 * w0)
        row = np.nonzero(m[ank - 3])[0]
        ax = (row.min() + row.max()) / 2                       # the shin's middle just above the ankle
        ov = int(0.2 * w0)
        shin = P[:ank + ov].copy()
        foot = P.copy(); foot[:ank, :, 3] = 0                  # over the shin: it hides the shin's cut end
        knee = (hx + dx, lg["knee_y"])
        ankle = (hx + dx, lg["ankle_y"])
        need = int(np.ceil((knee[1] - 14 - (ankle[1] - ank * ls)) / -ls))   # rows to add on top
        if need > 0:
            band = shin[int(ank * 0.3):int(ank * 0.3) + 1]
            shin = np.concatenate([np.repeat(band, need, 0), shin], 0)
            ank_s = ank + need
        else:
            ank_s = ank
        sp = Piece.at(shin, ls, (ax, ank_s), ankle)
        fp = Piece.at(foot, ls, (ax, ank), ankle)
        fa = fp.a[..., 3] > 128
        ys, xs = np.nonzero(fa)
        empty = Piece(np.zeros((2, 2, 4), np.uint8), 0, 0)
        out[side] = {"T": empty, "S": sp, "foot": {"flat": fp}, "hip": (hx + dx, hy), "knee": knee, "ankle": ankle,
                     "sole": fp.y + ys.max() / RES, "toe": fp.x + xs.max() / RES, "heel": fp.x + xs.min() / RES}
    return out


def build(cfg, D):
    SL = cfg["slice"]
    if not (SL / "manifest.json").exists():
        slice_folder(cfg["layers"], SL)
    S = rk.load_rgba(cfg["sheet"])
    H, W = S.shape[:2]
    rep = {"sheet": str(cfg["sheet"].name), "size": [W, H]}

    # --- body: Gemini's edit of the sheet, registered
    b = cfg["body"]
    bsrc = _ld(SL, b, b["part"])
    # "place": {scale, x, y} measured from landmarks (silhouette widths, the shirt and shorts hems)
    # when the edge registration is weak; otherwise registered in "search"
    r = dict(b["place"], score=None) if "place" in b else register(S, bsrc, b["search"], b["scales"])
    body = Piece.at(bsrc, r["scale"], (0, 0), (r["x"], r["y"]))
    rep["body"] = r

    # --- head: the sheet's own pixels inside head_cut
    hm = rk.soft_cut((H, W), cfg["head_cut"], cfg.get("cut_grow", 4))
    head_sheet = S.copy()
    head_sheet[..., 3] = (head_sheet[..., 3] * hm).astype(np.uint8)
    head = Piece(_resize(head_sheet, RES), 0, 0)

    # --- overlays: locked sheet pixels the Gemini body lacks (Karim's gamchha), on the body bone over
    # the body. "keep": a colour test for the cloth ("red"); its outline is the 3 px around it.
    overlays = []
    for ov in cfg.get("overlays", []):
        m = rk.poly_mask((H, W), ov["poly"]) > 0.5
        if ov.get("keep") == "red":
            rgb = S[..., :3].astype(int)
            red = (rgb[..., 0] > rgb[..., 1] + 35) & (rgb[..., 0] > rgb[..., 2] + 35) | \
                  ((rgb.min(-1) > 170) & (rgb[..., 0] > rgb[..., 1] + 8))          # its pink-white checks
            from scipy.ndimage import binary_dilation, binary_opening
            red = binary_opening(red & m, iterations=1)
            m = binary_dilation(red, iterations=3) & m
        o = S.copy()
        o[..., 3] = (o[..., 3] * m).astype(np.uint8)
        # under: behind the body (Ma's pallu); swing: (pivot, tip) of its own bone `cloth_<name>` hung from
        # the body, which side_walk.finish_human puts on a spring (it lags the walk and swings back)
        overlays.append((ov["name"], Piece(_resize(o, RES), 0, 0), ov.get("under", False), ov.get("swing")))

    # --- arms
    am = cfg["arms"]
    if "reg" in am:
        rr = am["reg"]
        src = _ld(SL, am, rr["part"])
        ra = register(S, src, rr["search"], rr["scales"])
        a_scale = ra["scale"]
        top, _ = caps(src)
        shoulder = (ra["x"] + top[0] * a_scale, ra["y"] + top[1] * a_scale)
        rep["arm_reg"] = ra
    else:
        a_scale, shoulder = am["scale"], am["shoulder"]
    arms = {}
    for side, spec, dx in (("N", am, 0.0), ("F", am["far"], am.get("far_dx", 0.0))):
        U = _ld(SL, am, spec["upper"])
        L = _ld(SL, am, spec["fore"])
        (pcs, joints) = _chain([(U, "limb"), (L, "limb")], a_scale, shoulder, dx, [None, am.get("wrist_y")])
        wrist = joints[-1]
        hands = {}
        for v, hs in spec["hands"].items():
            part, wside = hs[0], hs[1]          # (part, the wrist's side[, its own rotation])
            rot = hs[2] if len(hs) > 2 else am.get("rotate", 0)
            h = _load(SL, am["file"], part, am.get("mirror", True), rot)
            hands[v] = Piece.at(h, am.get("hand_scale", a_scale), edge_point(h, wside), wrist)
        arms[side] = {"U": pcs[0], "L": pcs[1], "shoulder": joints[0], "elbow": joints[1], "wrist": wrist, "hands": hands}
    rep["arm_scale"] = a_scale

    # --- a held arm (Rahim's cane arm): the forearm and hands turned forward about the elbow at rest
    # ("bend": {"N": deg}, counter-clockwise on screen), and props held in a hand: a piece on its own
    # bone from the grip straight down (a cane: the walk keeps it upright, inheritRotation off)
    props = []
    for s_, deg in am.get("bend", {}).items():
        a = arms[s_]
        ex, ey = a["elbow"]
        th = np.radians(deg)

        def rot_pt(pt):
            dx, dy = pt[0] - ex, pt[1] - ey
            return (ex + dx * np.cos(th) + dy * np.sin(th), ey - dx * np.sin(th) + dy * np.cos(th))

        def rot_pc(pc):
            canvas = rk.paste((H * RES * 2, W * RES * 2), pc.a, int(round(pc.x * RES)), int(round(pc.y * RES)))
            r_ = np.asarray(Image.fromarray(canvas).rotate(deg, resample=Image.BICUBIC, center=(ex * RES, ey * RES)))
            return Piece(r_, 0, 0)

        a["hand_dir"] = rot_pt((a["wrist"][0], a["wrist"][1] + 30))
        a["L"] = rot_pc(a["L"])
        a["hands"] = {v: rot_pc(pc) for v, pc in a["hands"].items()}
        a["wrist"] = rot_pt(a["wrist"])

    # --- legs
    lg = cfg["legs"]
    legs = {}
    if lg.get("cloth"):
        legs = cloth_legs(SL, lg)
    for side, spec, dx in () if lg.get("cloth") else (("N", lg["near"], 0.0), ("F", lg["far"], lg.get("far_dx", 0.0))):
        T = _ld(SL, lg, spec["thigh"])
        Sh = _ld(SL, lg, spec["shin"])
        Ft = _ld(SL, lg, spec["foot"])
        ft_top = caps(Ft)[0]                                   # the foot's top cap: the ankle
        if lg.get("sock"):                                     # the leg stub above the sock is the shin's
            ys_ = sock_top(Ft)
            Ft = Ft.copy(); Ft[:ys_, :, 3] = 0
            row = np.nonzero(Ft[ys_ + 2, :, 3] > 128)[0]
            ft_top = ((row.min() + row.max()) / 2, ys_)
        ls = lg["scale"]
        # the thigh hangs from the knee up (its top, the shorts leg, goes under the body's shorts)
        tt, tb_ = caps(T)
        T = T.copy()
        T[int(tb_[1]) + 2:, :, 3] = 0       # the thigh stops at the knee's middle: the shin's cap covers the join
        knee = (lg["knee"][0] + dx, lg["knee"][1])
        thigh = Piece.at(T, ls, tb_, knee)
        hip = thigh.sheet_point(tt, ls)
        sh_r = float(np.ptp(np.nonzero(Sh[..., 3].max(0) > 128)[0])) * ls * 0.45   # the shin's cap radius, sheet px
        ay = lg.get("ankle_y")
        (pcs, joints) = _chain([(Sh, "limb")], ls, knee, 0.0, [ay + sh_r if (ay and lg.get("sock")) else ay])
        ankle = (joints[-1][0], ay) if (ay and lg.get("sock")) else joints[-1]
        fs = lg.get("foot_scale", ls)
        foot = Piece.at(Ft, fs, ft_top, ankle)
        pcs = [thigh, pcs[0], foot]
        fa = foot.a[..., 3] > 128
        ys, xs = np.nonzero(fa)
        sole = foot.y + ys.max() / RES
        toe = foot.x + xs.max() / RES
        heel = foot.x + xs.min() / RES
        variants = {"flat": foot}
        if spec.get("toes"):
            Tt = _ld(SL, lg, spec["toes"])
            tt_top = caps(Tt)[0]
            if lg.get("sock"):
                ys_ = sock_top(Tt)
                Tt = Tt.copy(); Tt[:ys_, :, 3] = 0
                row = np.nonzero(Tt[ys_ + 2, :, 3] > 128)[0]
                tt_top = ((row.min() + row.max()) / 2, ys_)
            variants["toes"] = Piece.at(Tt, fs, tt_top, ankle)
        legs[side] = {"T": pcs[0], "S": pcs[1], "foot": variants, "hip": hip, "knee": knee, "ankle": ankle,
                      "sole": sole, "toe": toe, "heel": heel}
    ground = max(legs["N"]["sole"], legs["F"]["sole"])
    rep["leg_scale"] = lg["scale"]
    rep["ground"] = ground

    # --- face switches
    face = {"eyes": {}, "mouths": {}}
    fc = cfg.get("face")
    if fc:
        for kind, spec_key, ell_key, sc_key in (("eyes", "eyes", "eye", "eye_scales"), ("mouths", "mouths", "mouth", "mouth_scales")):
            cx, cy, rx, ry = fc[ell_key]
            ell = rk.ellipse_mask((H * RES, W * RES), cx * RES, cy * RES, rx * RES, ry * RES, feather=1.5 * RES)
            ref = None
            for v, part in fc[spec_key].items():
                src = _ld(SL, fc, part)
                if ref is None:
                    search = (int(cx - rx * 2.2), int(cy - ry * 2.2), int(cx + rx * 2.2), int(cy + ry * 2.2))
                    search = (max(0, search[0]), max(0, search[1]), min(W, search[2]), min(H, search[3]))
                    rr = register(S, src, search, fc[sc_key])
                    ref = rr
                    rep[f"face_{kind}"] = rr
                pc = Piece.at(src, ref["scale"], (0, 0), (ref["x"], ref["y"]))
                canvas = np.zeros((H * RES, W * RES, 4), np.uint8)
                x0, y0 = int(round(pc.x * RES)), int(round(pc.y * RES))
                canvas = rk.paste((H * RES, W * RES), pc.a, x0, y0)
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

    # props: a piece held at the wrist + "off" (sheet px), hanging straight down to the ground; "top": the
    # piece's share above the grip (the cane's hook), so the piece is scaled to reach the floor
    for pr in am.get("props", []):
        src = _load(SL, am["file"], pr["part"], am.get("mirror", True), pr.get("rotate", 0))
        m_ = src[..., 3] > 128
        ys_ = np.nonzero(m_.any(1))[0]
        low = np.nonzero(m_[ys_.max() - 10])[0]
        shaft_x = (low.min() + low.max()) / 2           # the shaft's middle near its foot
        wr = arms[pr["hand"]]["wrist"]
        grip = (wr[0] + pr["off"][0], wr[1] + pr["off"][1])
        top = pr.get("top", 0.1) * (ys_.max() - ys_.min()) + ys_.min()
        cs = (ground - grip[1]) / (ys_.max() - top)
        props.append((pr["name"], pr["hand"], grip, Piece.at(src, cs, (shaft_x, top), grip)))
    rep["props"] = [(n_, g_) for n_, _, g_, _ in props]

    # --- write the SVG (bones, parts, switches) in sheet px
    ox = (legs["N"]["hip"][0] + legs["F"]["hip"][0]) / 2
    origin = (ox, ground)
    L = [f"<circle id='origin' cx='{origin[0]:.2f}' cy='{origin[1]:.2f}' r='2'/>"]

    def bone(name, a, b_, parent=None):
        pid = f"bone:{name}" + (f"@{parent}" if parent else "")
        L.append(f"<line id='{pid}' x1='{a[0]:.2f}' y1='{a[1]:.2f}' x2='{b_[0]:.2f}' y2='{b_[1]:.2f}'/>")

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
        L.append(f"<g id='part:{name}@{bn}'>{img(pc)}</g>")

    def switch(name, v, bn, pc=None, canvas=None):
        body_ = "<rect width='0' height='0'/>" if pc is None and canvas is None else (img(pc) if pc is not None else img_canvas(canvas))
        L.append(f"<g id='switch:{name}/{v}@{bn}'>{body_}</g>")

    hipc = ((legs["N"]["hip"][0] + legs["F"]["hip"][0]) / 2, (legs["N"]["hip"][1] + legs["F"]["hip"][1]) / 2)
    neck = cfg["neck"]
    bone("body", hipc, neck)
    bone("head", neck, (neck[0], 10), "body")
    for n_, _pc, _u, sw in overlays:
        if sw:
            bone(f"cloth_{n_}", sw[0], sw[1], "body")
    for s in "NF":
        a = arms[s]
        bone(f"armU_{s}", a["shoulder"], a["elbow"], "body")
        bone(f"armL_{s}", a["elbow"], a["wrist"], f"armU_{s}")
        bone(f"hand_{s}", a["wrist"], a.get("hand_dir", (a["wrist"][0], a["wrist"][1] + 30)), f"armL_{s}")
        l = legs[s]
        bone(f"thigh_{s}", l["hip"], l["knee"], "body")
        bone(f"shin_{s}", l["knee"], l["ankle"], f"thigh_{s}")
        # along the floor (foot locking holds the ball of the foot: 70% of a level foot bone)
        bone(f"foot_{s}", l["ankle"], (l["toe"], l["ankle"][1]), f"shin_{s}")

    # draw order: far arm, far leg, near leg, body, head, face, near arm
    def arm_layers(s):
        a = arms[s]
        part(f"armU_{s}", f"armU_{s}", a["U"])
        part(f"armL_{s}", f"armL_{s}", a["L"])
        first = True
        for v, pc in a["hands"].items():
            switch(f"hand_{s}", v, f"hand_{s}", pc)

    def leg_layers(s):
        l = legs[s]
        part(f"thigh_{s}", f"thigh_{s}", l["T"])         # under the shin: its knee cap hides under the shin's top
        part(f"shin_{s}", f"shin_{s}", l["S"])
        for v, pc in l["foot"].items():                  # over the shin: the sock covers the shin's round end
            switch(f"foot_{s}", v, f"foot_{s}", pc)

    arm_layers("F")
    leg_layers("F")
    leg_layers("N")
    for n_, pc_, under, sw in overlays:
        if under:
            part(n_, f"cloth_{n_}" if sw else "body", pc_)
    part("body", "body", body)
    for n_, pc_, under, sw in overlays:
        if not under:
            part(n_, f"cloth_{n_}" if sw else "body", pc_)
    part("head", "head", head)
    if face["eyes"]:
        switch("eyes", "open", "head")
        for v, c in face["eyes"].items():
            if v != "open":
                switch("eyes", v, "head", canvas=c)
    if face["mouths"]:
        switch("mouth", "rest", "head")
        for v, c in face["mouths"].items():
            switch("mouth", v, "head", canvas=c)
    for n_, hs, grip, pc_ in props:                     # under the hand that holds it
        bone(f"prop_{n_}", grip, (grip[0], grip[1] + 40), f"hand_{hs}")
        part(n_, f"prop_{n_}", pc_)
    arm_layers("N")
    top = cfg.get("top", 8)
    L.append(f"<circle id='anchor:head@head' cx='{neck[0]:.2f}' cy='{(neck[1] + top) / 2:.2f}' r='2'/>")
    L.append(f"<circle id='anchor:top@head' cx='{neck[0]:.2f}' cy='{top:.2f}' r='2'/>")
    svg_h = int(np.ceil(ground + 4))
    svg = f"<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 {W} {svg_h}'>\n" + "\n".join(L) + "\n</svg>"
    out = D / f"{cfg['name']}-side-rig.svg"
    out.write_text(svg, encoding="utf-8")

    # review parts and a rest-pose composite (sheet px x RES) next to the sheet
    comp = np.zeros((svg_h * RES, W * RES, 4), np.uint8)

    def over(pc):
        nonlocal comp
        layer = rk.paste(comp.shape[:2], pc.a, int(round(pc.x * RES)), int(round(pc.y * RES)))
        comp = _over(layer, comp)

    for pc in (arms["F"]["U"], arms["F"]["L"], arms["F"]["hands"][next(iter(arms["F"]["hands"]))],
               legs["F"]["T"], legs["F"]["S"], legs["F"]["foot"]["flat"],
               legs["N"]["T"], legs["N"]["S"], legs["N"]["foot"]["flat"], *[o_[1] for o_ in overlays if o_[2]], body,
               *[o_[1] for o_ in overlays if not o_[2]], head,
               *[p_[3] for p_ in props], arms["N"]["U"], arms["N"]["L"], arms["N"]["hands"][next(iter(arms["N"]["hands"]))]):
        over(pc)
    Image.fromarray(comp).save(D / "build" / "rest.png") if (D / "build").exists() else None
    rep["origin"] = origin
    rep["joints"] = {s: {k: arms[s][k] for k in ("shoulder", "elbow", "wrist")} | {k: legs[s][k] for k in ("hip", "knee", "ankle")} for s in "NF"}
    rep["svg_bytes"] = len(svg)
    (D / "build").mkdir(exist_ok=True)
    Image.fromarray(comp).save(D / "build" / "rest.png")
    (D / "build" / "report.json").write_text(json.dumps(rep, indent=1, default=float), encoding="utf-8")
    return rep


def _over(top, bottom):
    ta = top[..., 3:4] / 255.0
    ba = bottom[..., 3:4] / 255.0
    oa = ta + ba * (1 - ta)
    rgb = (top[..., :3] * ta + bottom[..., :3] * ba * (1 - ta)) / np.maximum(oa, 1e-6)
    return np.concatenate([rgb, oa * 255], -1).clip(0, 255).astype(np.uint8)
