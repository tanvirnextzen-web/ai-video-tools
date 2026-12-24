"""human_rig: the arm's inner-edge trim and the arm under an overlay (braids)."""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "layers"))
from cutout import Cut  # noqa: E402
from human_rig import _arm_src, _trim_inner  # noqa: E402


def _sheet(tmp_path):
    """A skin bar (the arm, x 10-29) beside a yellow one (the dress, x 34-59), a dark band (a braid)
    across the arm at rows 20-29."""
    im = Image.new("RGBA", (70, 60), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rectangle([10, 0, 29, 59], fill=(225, 160, 120, 255))
    d.rectangle([30, 0, 33, 59], fill=(200, 220, 235, 120))       # the keyed gap's light fringe
    d.rectangle([34, 0, 59, 59], fill=(250, 210, 100, 255))
    d.rectangle([5, 20, 35, 29], fill=(30, 30, 30, 255))
    p = tmp_path / "s.png"
    im.save(p)
    return Cut(p, res=2)


def test_trim_inner_cuts_past_the_skin_not_into_the_dress(tmp_path):
    C = _sheet(tmp_path)
    am = np.zeros(C.a.shape, bool)
    am[:, 10:34] = True                       # the diff's edge ran on into the gap
    t = _trim_inner(C.S, am, 0, 60, "R")
    assert t[40, 29] and t[40, 31] and not t[40, 32] and not t[40, 33]
    assert t[40, 10]                          # the outer side is left as it was


def test_arm_src_paints_the_arm_under_the_overlay(tmp_path):
    C = _sheet(tmp_path)
    over = np.zeros(C.a.shape, bool)
    over[20:30, 5:36] = True
    am = np.zeros(C.a.shape, bool)
    am[:, 10:30] = True
    under = am & over
    src = _arm_src(C, am, under, over)
    R = C.RES
    px = src[25 * R, 20 * R, :3].astype(int)           # mid-arm under the braid: skin again
    assert abs(px[0] - 225) < 12 and abs(px[1] - 160) < 12
    assert src[25 * R, 20 * R, 3] == 255
    px = src[25 * R, 45 * R, :3].astype(int)           # the dress, not under it, unchanged
    assert tuple(px) == (250, 210, 100)
