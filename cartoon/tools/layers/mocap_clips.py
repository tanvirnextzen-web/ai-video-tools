"""Walk, run and teeter clips for a drawn human side rig (facing right) from motion data.

The data: assets-library/motion/ajian-cycles.json, a few curves seen from the side (one averaged gait cycle of a
walk and of a run, and a teeter on the heels), taken from Ajian Motion's MIT motion data (see the README there).
Only joint angles and timing: no character, no art.

    python mocap_clips.py extract <ajian-motion checkout>     # re-makes the data file

What makes it fit a cartoon child: the drawn shoe is long for so short a leg, so the feet are not copied but
re-planted: while a foot is down its own heel or toe stays on one spot of the floor (no slide by construction),
and it rolls about that point. The legs are IK; the arms, trunk and head take the data's angles."""
import json
import math
import sys
from pathlib import Path

import numpy as np

LIB = Path(__file__).resolve().parents[2] / "assets-library/motion"
DATA = LIB / "ajian-cycles.json"
M = 96                 # samples a cycle
LEG_M = 0.835          # the data figure's leg, hip to ankle (m)
# tempo: short legs step quicker than an adult's. wide: a longer reach than the data's (a run must cover ground)
GAITS = {"walk": {"tempo": 1.26, "wide": 1.0, "roll": (-13, 20), "swing": (-13, 20), "lean": 3.0, "elbow": 60, "lift": 9.0},
         "run": {"tempo": 1.26, "wide": 1.35, "roll": (-10, 20), "swing": (-25, 55), "lean": 9.0, "elbow": 95, "lift": 6.0}}


def _rot(p, deg):
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    return np.array([p[0] * c - p[1] * s, p[0] * s + p[1] * c])


def foot_box(doc, leg):
    """The drawn shoe about its ankle: (heel x, toe x, sole y), from its picture's box."""
    import re
    part = next(p for p in doc["parts"] if p["id"] == f"foot_{leg}")
    art = part.get("art") or part["variants"][part.get("default", "flat")]
    tx, ty = map(float, re.search(r"matrix\(1 0 0 1 (-?[\d.]+) (-?[\d.]+)\)", art).groups())
    x, w = (float(re.search(rf"<image[^>]* {k}=\"(-?[\d.]+)\"", art).group(1)) for k in ("x", "width"))
    ank = next(b for b in doc["skeleton"] if b["id"] == f"shin_{leg}")["to"]
    a, b = x + tx - ank[0], x + tx + w - ank[0]
    return a + 0.07 * w, b, -ank[1]


def gait(doc, kind, n_keys=48):
    d, g = json.loads(DATA.read_text(encoding="utf-8"))[kind], GAITS[kind]
    A = {k: np.array(v) for k, v in d.items() if isinstance(v, list)}
    sk = {b["id"]: b for b in doc["skeleton"]}
    leg = min(sum(math.dist(sk[f"{b}_{L}"]["from"], sk[f"{b}_{L}"]["to"]) for b in ("thigh", "shin")) for L in "NF")
    k = leg / LEG_M
    T = d["T"] / g["tempo"]
    travel = d["speed"] * d["T"] * k * g["wide"]           # px a cycle
    tr, feet = {}, {}
    for L, s in (("N", "right"), ("F", "left")):
        heel, toe, sole = foot_box(doc, L)
        dn = A[s + "_down"] > 0.5
        a = next(i for i in range(M) if dn[i] and not dn[i - 1])
        n = int(dn.sum())
        raw = np.roll(A[s + "_pitch"], -a)                 # screen: + = toe down
        ph = np.sign(raw) * np.maximum(np.abs(raw) - 4, 0)
        ph[:n] = np.clip(ph[:n], *g["roll"])
        ph[n:] = np.clip(ph[n:], *g["swing"])
        if kind == "run":                                  # the swing's bigger angles meet the planted ones at its ends
            u = np.arange(1, M - n + 1) / (M - n + 1)
            e = np.minimum(1, np.minimum(u, 1 - u) / 0.15)
            ph[n:] = e * ph[n:] + (1 - e) * (ph[n - 1] * (1 - u) + ph[0] * u)
        ax, ay = np.roll(A[s + "_x"], -a) * k * g["wide"], np.roll(A[s + "_y"], -a) * k
        mid = n // 2
        x0 = ax[mid] + travel * mid / M

        def planted(j):
            c = np.array([heel if ph[j % M] < 0 else toe, sole])
            return np.array([x0 - travel * j / M, 0.0]) + c - _rot(c, ph[j % M])
        t = np.array([planted(j) if j < n else (0.0, 0.0) for j in range(M)])
        e0, e1 = planted(n - 1), planted(M) + [travel, 0]
        for j in range(n, M):
            u = (j - n + 1) / (M - n + 1)
            f = (ax[j] - ax[n - 1]) / (ax[0] - ax[n - 1])
            low = max(_rot(np.array([c, sole]), ph[j])[1] for c in (heel, toe)) - sole       # keeps the sole off the floor
            own = ay[j] - (ay[n - 1] * (1 - u) + ay[0] * u) if kind == "run" else 10 * math.sin(math.pi * u)
            t[j] = [e0[0] + f * (e1[0] - e0[0]),
                    min(e0[1] * (1 - u) + e1[1] * u - own, -low - g["lift"] * math.sin(math.pi * u))]
        feet[L] = (np.roll(t, a, 0), np.roll(ph, a), dn)
    hipx = {L: sk[f"thigh_{L}"]["from"] for L in "NF"}
    ank = {L: sk[f"shin_{L}"]["to"] for L in "NF"}
    bob = (A["hipY"].max() - A["hipY"]) * k                # down +
    need = 0.0
    for L in "NF":                                         # low enough for each planted foot to be in its leg's reach
        t, _, dn = feet[L]
        for j in np.nonzero(dn)[0]:
            dx = ank[L][0] + t[j][0] - hipx[L][0]
            if abs(dx) < 0.97 * leg:
                need = max(need, ank[L][1] + t[j][1] - hipx[L][1] - bob[j] - math.sqrt((0.985 * leg) ** 2 - dx ** 2))

    def keys(sig):
        out = [[round(i * T / n_keys, 4), round(float(sig[i * M // n_keys]), 3)] for i in range(n_keys)]
        return out + [[round(T, 4), out[0][1]]]
    for L in "NF":
        tr[f"ik.leg{L}.x"], tr[f"ik.leg{L}.y"] = keys(feet[L][0][:, 0]), keys(feet[L][0][:, 1])
        tr[f"bones.foot_{L}.rotation"] = keys(feet[L][1])
    sway = A["trunk"] - A["trunk"].mean()
    body = sway + g["lean"]
    tr["bones.body.y"], tr["bones.body.rotation"] = keys(bob + need), keys(body)
    tr["bones.head.rotation"] = keys(-0.8 * sway - 0.67 * g["lean"])
    for L, s in (("N", "right"), ("F", "left")):
        tr[f"bones.armU_{L}.rotation"] = keys(-A[s + "_up"] - body)
        tr[f"bones.armL_{L}.rotation"] = keys(-np.clip(A[s + "_lo"] - A[s + "_up"], 2, g["elbow"]))
    return {"duration": round(T, 4), "loop": True, "stride": round(travel, 3), "tracks": tr}


def add_gaits(doc, kinds=("walk", "run")):
    for kind in kinds:
        doc["clips"][kind] = gait(doc, kind)
    return doc


def teeter():
    """{duration, trunk, armN, armF, foreN, foreF}: the teeter on the heels before a fall backwards: curves of
    (t 0..1, degrees on the rig: + = back for an arm, the trunk + = forward)."""
    return json.loads(DATA.read_text(encoding="utf-8"))["teeter"]


def extract(repo):
    repo = Path(repo)
    rig = json.loads((repo / "rig.json").read_text(encoding="utf-8"))
    ids, names = rig["ids"], rig["names"]
    J = {n: i for i, n in enumerate(names)}
    rest = np.array([rig["rest"][i] for i in ids])
    at = {i: k for k, i in enumerate(ids)}
    par = [at.get(rig["parent"][i], -1) for i in ids]

    def mul(a, b):
        v = a[:, 3:] * b[:, :3] + b[:, 3:] * a[:, :3] + np.cross(a[:, :3], b[:, :3])
        return np.hstack([v, a[:, 3:] * b[:, 3:] - (a[:, :3] * b[:, :3]).sum(1, keepdims=True)])

    def turn(q, v):
        t = 2 * np.cross(q[:, :3], v)
        return v + q[:, 3:] * t + np.cross(q[:, :3], t)

    def joints(p):
        d = json.loads((repo / f"Motions/JSON/{p}.json").read_text(encoding="utf-8"))
        a = np.array(d["poses"], float)
        q = a[:, 3:].reshape(len(a), -1, 4)
        W, P = np.zeros_like(q), np.zeros(q.shape[:2] + (3,))
        for k, p_ in enumerate(par):
            W[:, k] = q[:, k] if p_ < 0 else mul(W[:, p_], q[:, k])
            P[:, k] = a[:, :3] if p_ < 0 else P[:, p_] + turn(W[:, p_], np.tile(rest[k] - rest[p_], (len(a), 1)))
        return P, (len(a) - 1) / d["duration"]
    deg = lambda y, x: np.degrees(np.arctan2(y, x))

    def side(P):                                           # (they go along +z): forward, up
        S, Y = P[..., 2], P[..., 1]
        up = lambda a, b: deg(S[:, J[b]] - S[:, J[a]], Y[:, J[b]] - Y[:, J[a]])
        hang = lambda a, b: deg(S[:, J[b]] - S[:, J[a]], Y[:, J[a]] - Y[:, J[b]])
        o = {"trunk": up("hips", "neck"), "hipY": Y[:, J["hips"]]}
        for s in ("right", "left"):
            f, t = J[s + "Foot"], J[s + "Toes"]
            o[s + "_x"], o[s + "_y"] = S[:, f] - S[:, J["hips"]], Y[:, f]
            o[s + "_pitch"] = -(deg(Y[:, t] - Y[:, f], S[:, t] - S[:, f]) - deg(-0.05, 0.104))
            o[s + "_up"], o[s + "_lo"] = hang(s + "UpperArm", s + "LowerArm"), hang(s + "LowerArm", s + "Hand")
        return S, Y, o
    out = {"about": "Side-view curves from Ajian Motion's motion data (MIT, see README.md). Degrees, metres, seconds."}
    for kind, p in (("walk", "move/firstwalk"), ("run", "move/naturalRun")):
        P, f = joints(p)
        S, Y, o = side(P)
        rel, hip, n = o["right_x"], S[:, J["hips"]], len(P)
        pk = [i for i in range(5, n - 5) if rel[i] == rel[i - 5:i + 6].max() and rel[i] > 0.15 and 0.8 * f < i < n - 0.3 * f]
        for s in ("right", "left"):
            t, a = J[s + "Toes"], J[s + "Foot"]
            toe = (Y[:, t] < Y[:, t].min() + 0.02) & (np.abs(np.gradient(S[:, t])) * f < 0.25 + 0.1 * (kind == "run"))
            o[s + "_down"] = (toe | (np.abs(np.gradient(S[:, a])) * f < 0.3)).astype(float)
        avg = lambda v: np.mean([np.interp(np.linspace(a, b, M + 1)[:-1], np.arange(n), v) for a, b in zip(pk, pk[1:])], 0)
        out[kind] = {"from": p, "T": round(float(np.diff(pk).mean() / f), 4),
                     "speed": round(float((hip[pk[-1]] - hip[pk[0]]) / ((pk[-1] - pk[0]) / f)), 4),
                     **{k: [round(float(x), 4) for x in avg(v)] for k, v in o.items()}}
    P, f = joints("balance/SaveHeels")
    _, _, o = side(P)
    i = np.linspace(0.95 * f, 1.32 * f, 10)
    g = lambda v: [round(float(x), 1) for x in np.interp(i, np.arange(len(P)), v)]
    out["teeter"] = {"from": "balance/SaveHeels 0.95-1.32 s", "duration": 0.37, "trunk": g(o["trunk"] - o["trunk"][0]),
                     **{f"arm{L}": g(-o[s + "_up"]) for L, s in (("N", "right"), ("F", "left"))},
                     **{f"fore{L}": g(-(o[s + "_lo"] - o[s + "_up"])) for L, s in (("N", "right"), ("F", "left"))}}
    DATA.write_text(json.dumps(out, separators=(",", ":")) + "\n", encoding="utf-8")
    return out


if __name__ == "__main__":
    if sys.argv[1:2] != ["extract"]:
        raise SystemExit(__doc__)
    o = extract(sys.argv[2])
    print("wrote", DATA, DATA.stat().st_size // 1024, "KB;", json.dumps(o["teeter"]))
