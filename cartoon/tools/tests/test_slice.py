"""slice.py on a synthetic magenta sheet: keying, despill, rows, naming, full-canvas bodies."""
import json, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "layers"))
import slice as sl  # noqa: E402

LAYOUTS = {"_kinds": {}, "toy": {"02-hands": [["a", "b", "c"], ["tall", "d"]]}}


def sheet(path, size, shapes):
    im = Image.new("RGB", size, (255, 0, 255))
    d = ImageDraw.Draw(im)
    for box, col in shapes:
        d.ellipse(box, fill=col, outline=(40, 25, 15), width=6)
    im.save(path)


def test_rows_names_and_key(tmp_path):
    f = tmp_path / "toy-layers"
    f.mkdir()
    skin = (230, 170, 120)
    # row 1: three shapes; row 2: a tall shape and a small one whose centre is inside it
    sheet(f / "02-hands.png", (1600, 900), [
        ((100, 80, 300, 260), skin), ((500, 90, 700, 250), skin), ((900, 70, 1100, 270), (240, 130, 150)),
        ((100, 380, 300, 860), skin), ((500, 560, 700, 700), skin)])
    rep = sl.slice_folder(f, tmp_path / "out", layouts=LAYOUTS)
    assert rep == ["02-hands.png: rows [3, 2] (named)"]
    m = json.loads((tmp_path / "out/manifest.json").read_text())
    parts = m["files"]["02-hands"]["parts"]
    assert set(parts) == {"a", "b", "c", "tall", "d"}
    c = np.asarray(Image.open(tmp_path / "out/02-hands/c.png"))
    # a pink part keeps its colour and is opaque; the corners (background) are clear
    assert c[c.shape[0] // 2, c.shape[1] // 2, 3] == 255
    assert tuple(c[c.shape[0] // 2, c.shape[1] // 2, :3]) == (240, 130, 150)
    assert c[0, 0, 3] == 0
    # no magenta cast left on any visible pixel
    a = np.asarray(Image.open(tmp_path / "out/02-hands/a.png")).astype(int)
    vis = a[..., 3] > 30
    tint = (a[..., 0] + a[..., 2]) / 2 - a[..., 1]
    assert (tint[vis] <= 60).all()


def test_mismatch_falls_back_to_generic(tmp_path):
    f = tmp_path / "toy-layers"
    f.mkdir()
    sheet(f / "02-hands.png", (1600, 900), [((100, 80, 300, 260), (200, 200, 200))])
    rep = sl.slice_folder(f, tmp_path / "out", layouts=LAYOUTS)
    assert "generic names" in rep[0]
    assert (tmp_path / "out/02-hands/r1c1.png").exists()


def test_portrait_body_keeps_full_canvas(tmp_path):
    f = tmp_path / "toy-layers"
    f.mkdir()
    sheet(f / "01-body.png", (400, 900), [((100, 200, 300, 800), (80, 140, 80))])
    sl.slice_folder(f, tmp_path / "out", layouts=LAYOUTS)
    b = Image.open(tmp_path / "out/01-body/body.png")
    assert b.size == (400, 900)
