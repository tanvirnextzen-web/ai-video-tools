"""cutout: soft masks, fringe/underlap and the bent-joint patches on a small drawn limb."""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "layers"))
from cutout import Cut  # noqa: E402


def _limb_sheet(tmp_path):
    """A 60x120 sheet: an orange bar with a dark outline, standing upright."""
    im = Image.new("RGBA", (60, 120), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rectangle([18, 10, 42, 110], fill=(230, 150, 80, 255), outline=(46, 26, 16, 255), width=2)
    p = tmp_path / "limb.png"
    im.save(p)
    return Cut(p, res=2)


def test_soft_masks_are_half_on_the_line(tmp_path):
    c = _limb_sheet(tmp_path)
    b = c.beyond((0, 60), (0, 1))
    assert b[0, 0] == 0 and b[-1, 0] == 1
    assert b[119, 0] == 0 and b[120, 0] == 1           # the edge sits on y = 60 (2x rows 119|120)
    assert c.inside((30, 60), 5)[120, 60] == 1 and c.inside((30, 60), 5)[0, 0] == 0


def test_underlap_grows_only_under_the_piece_above(tmp_path):
    c = _limb_sheet(tmp_path)
    m = np.zeros((c.H, c.W), bool)
    m[60:, 18:43] = True
    above = np.zeros_like(m)
    above[:60, 18:43] = True
    u = c.underlap(m, above, px=3)
    assert u[57:60, 30].all() and not u[50, 30]
    assert not u[70, 10]                              # not out into the empty side


def test_joint_patches_both_ways(tmp_path):
    c = _limb_sheet(tmp_path)
    near = c.rgba(c.up(c.a, push=0) * (1 - c.beyond((0, 60), (0, 1))))
    far = c.rgba(c.up(c.a, push=0) * c.beyond((0, 60), (0, 1)))
    pt = c.joint_patches(near, far, (30, 60), 12, np.array([0.0, 1.0]), signs=(1, -1), max_deg=12, step=4)
    assert sorted(pt) == ["m004", "m008", "m012", "p004", "p008", "p012"]
    for v in pt.values():
        assert v.shape == (240, 120, 4) and v[..., 3].max() == 255
        assert v[:80, :, 3].max() == 0                # only round the joint
