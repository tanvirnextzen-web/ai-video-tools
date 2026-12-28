"""tools/staging/para: the 3D Shimulpara as staging sets (spec parsing, auto-camera cache names, plate crops).
The real render needs the browser (apps/para) and is checked by hand, not here."""
import base64
import io
import json
import sys
import zlib
from pathlib import Path

import pytest

TOOLS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(TOOLS))
from staging import para, sets  # noqa: E402

SCRATCH = TOOLS.parents[1] / ".scratch/pytest-para"


@pytest.fixture
def tmp_path(request):
    d = SCRATCH / request.node.name.replace("[", "_").replace("]", "")
    d.mkdir(parents=True, exist_ok=True)
    return d


@pytest.fixture
def calls(monkeypatch):
    seen = []

    def run(args):
        seen.append(args)
        return Path("rendered.set.json")
    monkeypatch.setattr(para, "_run", run)
    monkeypatch.setattr(para, "_plates_ok", lambda p: True)
    return seen


def test_plain_sets_pass_through(calls):
    assert para.resolve("tea-stall-vector") == "tea-stall-vector"
    assert para.resolve("sets/x.set.json") == "sets/x.set.json"
    assert not calls


def test_named_views(calls):
    first = next(iter(para.spots()["cha-dokan"]["views"]))
    assert para.resolve("para:cha-dokan").name == f"para-cha-dokan-{first}.set.json"
    assert para.resolve("para:uthan/reverse").name == "para-uthan-reverse.set.json"
    assert para.resolve({"para": "pukur-par", "view": "bank"}).name == "para-pukur-par-bank.set.json"


def test_bad_specs_name_the_choices(calls):
    with pytest.raises(KeyError, match="spots"):
        para.resolve("para:haat")
    with pytest.raises(KeyError, match="auto"):
        para.resolve("para:uthan/roof")


def test_auto_is_seeded_by_the_scene_and_fits_the_cast(calls, monkeypatch):
    monkeypatch.setattr(para, "PARA", Path("nowhere"))
    para.resolve({"para": "uthan", "view": "auto"}, seed_from="ep07", need=["right", "left", "left"])
    args = calls[-1]
    seed = zlib.crc32(b"ep07/uthan") % 100000
    assert args[:5] == ["auto", "--spot", "uthan", "--seed", str(seed)]
    assert args[5:] == ["--need", "left,right"]
    para.resolve({"para": "uthan", "view": "auto", "seed": 17})
    assert calls[-1] == ["auto", "--spot", "uthan", "--seed", "17"]
    para.resolve({"para": "uthan", "view": "auto"}, seed_from="ep08")
    assert calls[-1][4] != str(seed)          # another episode, another camera


def test_custom_camera(calls):
    para.resolve({"para": "uthan", "from": [2, -40], "look": [0, -56], "eye": 1.3})
    assert calls[-1] == ["view", "--spot", "uthan", "--from", "2,-40", "--look", "0,-56", "--eye", "1.3"]


def test_map_spots_are_complete():
    m = json.loads(para.MAP.read_text(encoding="utf-8"))
    ids = {i.get("id") for i in m["items"]}
    for name, s in m["spots"].items():
        assert s["views"] and s["marks"] and "orbit" in s, name
        for mk, v in s["marks"].items():
            assert v.get("behind") is None or v["behind"] in ids, (name, mk)
        for vn, v in s["views"].items():
            assert "from" in v and "look" in v, (name, vn)


def test_rendered_para_sets_match_the_map():
    sp = para.spots()
    for p in sorted(sets.LIB.glob("para-*.set.json")):
        d = json.loads(p.read_text(encoding="utf-8"))
        src = d["source"]
        assert src["spot"] in sp and src["view"] in sp[src["spot"]]["views"], p.name
        assert d["status"] == "draft", p.name           # 3D art waits for Tanvir's lock
        x0, y0, x1, y1 = d["bounds"]
        for mk, v in d["marks"].items():
            assert x0 <= v["x"] <= x1 and v["y"] > d["floor"]["horizon"], (p.name, mk)


def test_plate_crop_keeps_the_pixels(tmp_path, monkeypatch):
    from PIL import Image
    (tmp_path / "para").mkdir(exist_ok=True)
    im = Image.new("RGBA", (400, 200))
    im.putdata([(x % 256, y, (x * 7 + y) % 256, 255) for y in range(200) for x in range(400)])
    im.save(tmp_path / "para" / "p.png")
    monkeypatch.setattr(sets, "ASSETS", tmp_path)
    layer = {"id": "world-day", "image": "para/p.png", "width": 200, "height": 100, "z": 0}
    out = sets.embed_image(dict(layer), crop=(50, 20, 120, 70))           # plate is 2 px per world unit
    assert (out["x"], out["y"]) == (50, 20)
    href = out["art"].split("base64,")[1].rstrip("'/>")
    cut = Image.open(io.BytesIO(base64.b64decode(href)))
    assert cut.size == (140, 100)
    assert list(cut.getdata()) == list(im.crop((100, 40, 240, 140)).getdata())
    assert "width='70.000' height='50.000'" in out["art"]
    whole = sets.embed_image(dict(layer), crop=(-500, -500, 900, 900))      # sees it all: embedded as is
    assert "x" not in whole and "width='200'" in whole["art"]
    locked = sets.embed_image({"id": "bg", "image": "para/../para/p.png", "width": 200, "height": 100}, crop=None)
    assert "width='200'" in locked["art"]


def test_vertical_frames_and_pointed_marks_get_their_own_camera(calls, monkeypatch):
    monkeypatch.setattr(para, "PARA", Path("nowhere"))
    para.resolve({"para": "uthan", "view": "auto", "seed": 5}, need=["left"], span=364, also=["haystack", "left"])
    assert calls[-1][-4:] == ["--span", "364", "--also", "haystack"]     # a mark the cast stands on is not repeated
    para.resolve({"para": "uthan", "view": "auto", "seed": 5}, need=["left"])
    assert "--span" not in calls[-1] and "--also" not in calls[-1]


def test_the_map_has_the_villages_places_indoors_and_out():
    m = json.loads(para.MAP.read_text(encoding="utf-8"))
    sp = m["spots"]
    for s in ("cha-dokan", "uthan", "pukur-par", "rastar-mor", "gramer-rasta", "masjid", "bazar", "school", "math",
              "khal-par", "ghorer-bhitor", "rannaghar", "baranda"):
        assert s in sp, s
    types = {i["type"] for i in m["items"]}
    assert {"mosque", "school", "flagpole", "shop", "umbrella", "goal", "sanko", "chouki", "chula"} <= types
    assert m["canals"] and any(i["type"] == "sanko" for i in m["items"])
    rooms = {i["id"]: i for i in m["items"] if i.get("inside")}
    assert set(rooms) == {"arif-ghar", "rannaghar"}
    for name in ("ghorer-bhitor", "rannaghar"):
        s = sp[name]
        assert s["indoor"] and s["floor"] > 0, name                     # under a roof, standing on the plinth
        x0, z0, x1, z1 = s["orbit"]["box"]
        for v in s["views"].values():                                    # every camera is inside the room
            assert x0 - 0.3 <= v["from"][0] <= x1 + 0.3 and z0 - 0.3 <= v["from"][1] <= z1 + 0.3, (name, v)
    assert sp["baranda"]["floor"] > 0 and not sp["baranda"].get("indoor")  # a veranda: raised, but the rain is seen


def test_indoor_sets_say_so():
    for p in sorted(sets.LIB.glob("para-*.set.json")):
        d = json.loads(p.read_text(encoding="utf-8"))
        indoor = d["source"]["spot"] in ("ghorer-bhitor", "rannaghar")
        assert bool(d.get("indoor")) == indoor, p.name
