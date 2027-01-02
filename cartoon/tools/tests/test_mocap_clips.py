"""The gaits made from motion data: a planted shoe stays on its spot of the floor and never goes under it."""
import json
import math
import sys
from pathlib import Path

import pytest

CARTOON = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(CARTOON / "tools/layers"))
import mocap_clips as mc  # noqa: E402

DOC = json.loads((CARTOON / "demo-arif-puchu/rig-arif/side/arif-side-rig.toon.json").read_text(encoding="utf-8"))


@pytest.mark.parametrize("kind", ["walk", "run"])
def test_planted_foot_keeps_its_spot(kind):
    c = mc.gait(DOC, kind)
    T, v = c["duration"], c["stride"] / c["duration"]
    for L in "NF":
        heel, toe, sole = mc.foot_box(DOC, L)
        xs, ys, rs = (c["tracks"][n] for n in (f"ik.leg{L}.x", f"ik.leg{L}.y", f"bones.foot_{L}.rotation"))
        down = 0
        prev = {}
        for (t, x), (_, y), (_, r) in list(zip(xs, ys, rs))[:-1]:
            for side, q in (("heel", heel), ("toe", toe)):
                p = mc._rot([q, sole], r)
                px, py = x + p[0] + v * t, y + p[1] - sole      # on the floor, the body moving at the stride's pace
                assert py < 1.0, (kind, L, side, t, py)          # never through the floor
                on = py > -0.3
                down += on
                if on and prev.get(side) is not None:
                    # (2.5 px of 709: the last frame of the swing may already touch, still coming down)
                    assert abs(px - prev[side]) < 2.5, (kind, L, side, t, px - prev[side])
                prev[side] = px if on else None
        assert down > 4


def test_gait_loops_and_carries_our_own_rig_only():
    for kind in ("walk", "run"):
        c = mc.gait(DOC, kind)
        assert c["loop"] and c["stride"] > 0
        for name, keys in c["tracks"].items():
            assert keys[0][1] == keys[-1][1] and math.isclose(keys[-1][0], c["duration"]), name
            if name.startswith("bones."):
                assert any(b["id"] == name.split(".")[1] for b in DOC["skeleton"]), name


def test_the_teeter_tips_back():
    t = mc.teeter()
    assert min(t["trunk"]) < -10 and len({len(t[k]) for k in ("trunk", "armN", "armF", "foreN", "foreF")}) == 1


def test_the_shadow_keeps_an_even_pace_after_a_cut():
    """A key with no ease is curved by the engine: after the cut's jump that threw the shadow far ahead."""
    sys.path.insert(0, str(CARTOON / "tools"))
    from types import SimpleNamespace as NS
    from staging.episode import Episode
    put = {}
    ep = NS(layers=[{"id": "sh_a"}], actors={"a": NS(home={"x": 0, "y": 0, "height": 200})},
            tr=NS(put=lambda ch, keys, rest=None: put.__setitem__(ch, keys)))
    leg = {"w0": 2.0, "w1": 3.5, "first": False, "last": True, "from": {"x": 900, "y": 5, "height": 200}, "to": {"x": 1200, "y": 5, "height": 200}}
    Episode.shadow_leg(ep, "a", leg)
    assert all(len(k) == 3 for k in put["layers.sh_a.x"][1:])
