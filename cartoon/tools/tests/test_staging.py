"""tools/staging: sets, marks, the cast's sizes, shots measured from where everyone stands."""
import json
import sys
import warnings
from pathlib import Path

import pytest

TOOLS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(TOOLS))
import staging  # noqa: E402
from staging import camera  # noqa: E402
from staging.sets import ASSETS, Set  # noqa: E402

CANVASES = {"16:9": (1280, 720), "9:16": (720, 1280)}
SCRATCH = TOOLS.parents[1] / ".scratch/pytest-staging"     # work files on this drive, not the system temp


@pytest.fixture
def tmp_path(request):
    d = SCRATCH / request.node.name.replace("[", "_").replace("]", "")
    d.mkdir(parents=True, exist_ok=True)
    return d


def _set(world=(1280, 720), horizon=None, marks=None, bounds=None):
    return {"id": "t", "world": list(world), "bounds": bounds or [0, 0, *world], "floor": {"y": 680, "horizon": horizon},
            "marks": marks or {"l": {"x": 400, "y": 680}, "r": {"x": 800, "y": 680}, "up": {"x": 600, "y": 600}},
            "layers": [{"id": "bg", "z": -100, "art": "<rect width='10' height='10'/>"}]}


def _write(tmp_path, d):
    p = tmp_path / "t.set.json"
    p.write_text(json.dumps(d), encoding="utf-8")
    return str(p)


def test_every_set_in_the_library_loads():
    names = staging.list_sets()
    assert {"tea-stall-vector", "cha-dokan", "uthan", "gramer-rasta", "rannaghar"} <= set(names)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        for n in names:
            st = staging.load_set(n)
            x0, y0, x1, y1 = st.bounds
            for m, v in st.marks.items():
                assert x0 <= v["x"] <= x1 and y0 <= v["y"] <= y1, (n, m)
                if st.floor.get("horizon") is not None:
                    assert v["y"] > st.floor["horizon"], (n, m)
            built = {l["id"]: l for l in st.layers()}
            for l in st.d["layers"]:
                if "image" in l and (ASSETS / l["image"]).exists():
                    assert built[l["id"]]["art"].startswith("<image"), (n, l["id"])


def test_unknown_fields_are_errors(tmp_path):
    d = _set()
    d["marks"]["l"]["facing"] = "left"
    with pytest.raises(ValueError, match="unknown field"):
        Set(d)
    with pytest.raises(ValueError, match="unknown field"):
        staging.build({"set": _write(tmp_path, _set()), "duration": 3, "cast": [{"id": "arif", "mark": "l"}],
                       "shots": [{"at": 0, "type": "wide", "zoomTo": 2}]}, tmp_path / "s.json")


def test_perspective_shrinks_upstage_and_flat_does_not():
    cast = staging.load_cast()
    flat = Set(_set())
    deep = Set(_set(horizon=400))
    members = [{"id": "karim", "mark": "l"}, {"id": "arif", "mark": "up"}]
    pf = staging.place(flat, cast, members)
    pd = staging.place(deep, cast, members)
    assert pf["arif"]["height"] == pytest.approx(cast["arif"]["height"])
    assert pd["arif"]["height"] == pytest.approx(cast["arif"]["height"] * (600 - 400) / (680 - 400))
    assert pd["karim"]["height"] == pytest.approx(cast["karim"]["height"])
    assert pd["arif"]["z"] < pd["karim"]["z"]                      # upstage drawn behind
    assert pd["arif"]["scale"] == round(pd["arif"]["height"] / cast["arif"]["rigHeight"], 4)


@pytest.mark.parametrize("canvas", sorted(CANVASES))
@pytest.mark.parametrize("kind", ["wide", "full", "two", "medium", "close"])
def test_every_shot_type_keeps_its_subjects_in_frame(kind, canvas):
    cast = staging.load_cast()
    st = Set(_set(world=(2400, 1400), bounds=[-400, -400, 2400, 1400]))
    placed = staging.place(st, cast, [{"id": "karim", "mark": "l"}, {"id": "arif", "mark": "r"},
                                      {"id": "puchu", "mark": "up"}])
    on = ["karim", "arif"] if kind in ("wide", "full", "two") else ["arif"]
    planned, tr, warns = camera.plan([{"at": 0, "type": kind, "on": on}], placed, CANVASES[canvas], st.bounds, 4.0)
    cam = camera.Camera(CANVASES[canvas], st.bounds)
    for c in (planned[0]["a"], planned[0]["b"]):
        v = cam.view(*c)
        assert v[0] >= st.bounds[0] - 1e-6 and v[2] <= st.bounds[2] + 1e-6
        for n in on:
            b = camera.box(placed[n])
            assert b[0] >= v[0] - 0.5 and b[2] <= v[2] + 0.5 and b[1] >= v[1] - 0.5, (kind, n)
    assert planned[0]["b"] == planned[0]["a"] and planned[0]["why"].startswith("static")    # still, and says why
    assert tr["camera.zoom"][0][0] == 0 and tr["camera.zoom"][-1][0] == 4.0


@pytest.mark.parametrize("move", sorted(camera.PRESETS) + sorted(camera.MOVE_KEYS))
def test_every_camera_move_keeps_its_subject_in_frame(move):
    cast = staging.load_cast()
    st = Set(_set(world=(2400, 1400), bounds=[-400, -400, 2400, 1400]))
    placed = staging.place(st, cast, [{"id": "karim", "mark": "l"}, {"id": "arif", "mark": "r"}])
    planned, tr, warns = camera.plan([{"at": 0, "type": "medium", "on": ["arif"], "move": move}], placed,
                                     (1920, 1080), st.bounds, 4.0)
    sh = planned[0]
    assert sh["why"], move                                        # every move says why
    cam = camera.Camera((1920, 1080), st.bounds)
    m = sh["move"]
    for c in (sh["a"], sh["b"]):
        v = cam.view(*c)
        assert v[0] >= st.bounds[0] - 1e-6 and v[2] <= st.bounds[2] + 1e-6
        b = camera.box(placed["arif"])
        if c is sh["b"] or not (m.get("pan") or m.get("tilt")):     # a pan / tilt finds its subject at its end
            assert b[0] >= v[0] - 0.5 and b[2] <= v[2] + 0.5, move
    if m.get("pan"):
        assert sh["a"][0] != sh["b"][0]
    if m.get("push"):
        assert sh["b"][2] > sh["a"][2]
    if m.get("dolly"):
        assert sh["b"][2] == sh["a"][2]                          # the face holds: the set swells (layer scale)
    if m.get("pull"):
        assert sh["b"][2] < sh["a"][2]
    if m.get("handheld"):
        assert any(k[1] > 0 for k in tr["camera.handheld"])
    if m.get("orbit"):
        assert any(k[1] != 0 for k in tr["camera.rotation"])


def test_a_whip_needs_room_on_both_sides_of_its_cut():
    cast = staging.load_cast()
    st = Set(_set(world=(2400, 1400), bounds=[-400, -400, 2400, 1400]))
    placed = staging.place(st, cast, [{"id": "karim", "mark": "l"}, {"id": "arif", "mark": "r"}])
    for length, whip in ((3.0, True), (0.42, False)):
        shots = [{"at": 0, "type": "medium", "on": ["karim"]}, {"at": 3, "type": "medium", "on": ["arif"], "move": "change"}]
        planned, tr, _ = camera.plan(shots, placed, (1280, 720), st.bounds, 3 + length)
        assert bool(planned[1].get("whip")) is whip
        assert "camera.motionBlur" not in tr              # the export smears the picture (--smear)


def test_unknown_camera_move_is_an_error():
    with pytest.raises(ValueError):
        camera.move_of("spin")


def test_presets_pick_the_camera_for_the_beat():
    shots = [{"at": 0, "type": "wide", "on": ["arif"]}, {"at": 3, "type": "medium", "on": ["arif"]},
             {"at": 6, "type": "close", "on": ["arif"]}, {"at": 9, "type": "close", "on": ["arif"]},
             {"at": 12, "type": "medium", "on": ["arif"], "walker": "arif"}]
    lines = [{"at": 3.2, "cam": {"move": "change"}}, {"at": 6.1, "cam": {"move": "shock", "auto": True}},
             {"at": 9.1, "cam": {"move": "shock", "auto": True}}]
    moves = [{"who": "arif", "clip": "run", "t0": 12, "t1": 14, "from": {"x": 900}, "to": {"x": 300}}]
    out = camera.apply_moves([dict(s) for s in shots], lines, moves)
    assert out[0]["move"] == camera.move_of("hook")[0]                  # the hook: a push-in
    assert out[1]["move"] == camera.move_of("change")[0]                # a scene change: a whip
    assert out[2]["move"].get("dolly")                                  # a shock: a dolly zoom
    assert not out[3]["move"].get("dolly") and out[3]["move"].get("push")   # too soon for another: tension
    assert out[4]["move"]["truck"] < 0                                  # the chase trucks with the runner (left)
    assert all(s["why"] for s in out)


def test_a_fall_and_the_last_step_of_a_run_are_not_chased():
    run = [{"who": "arif", "clip": "run", "t0": 2, "t1": 5.06, "from": {"x": 300}, "to": {"x": 900}}]
    shots = [{"at": 0, "type": "wide", "on": ["arif"]}, {"at": 2, "type": "wide", "on": ["arif"], "walker": "arif"},
             {"at": 5, "type": "wide", "on": ["arif"], "walker": "arif"}]
    out = camera.apply_moves([dict(s) for s in shots], [], run)
    assert out[1]["move"].get("truck") and not (out[2].get("move") or {}).get("truck")
    shots[1]["fall"] = True
    assert not (camera.apply_moves([dict(s) for s in shots], [], run)[1].get("move") or {}).get("truck")


def test_a_truck_is_made_smaller_before_it_cuts_a_bystander():
    fig = lambda x, w=90: {"x": x, "y": 700, "width": w, "height": 210}
    bounds = [0, 0, 4000, 1000]
    view = camera.Camera((1280, 720), bounds).view
    shot = [{"at": 0, "type": "wide", "on": ["a"], "move": "chase", "place": "center"}]
    alone = camera.plan(shot, {"a": fig(2000)}, (1280, 720), bounds, 3)[0][0]
    assert alone["move"] == camera.move_of("chase")[0]                      # nobody near: the whole chase
    eased = 0
    for x in range(2100, 2700, 10):                                         # someone standing ever further off
        placed = {"a": fig(2000), "b": fig(x, 50)}
        out, _, warns = camera.plan(shot, placed, (1280, 720), bounds, 3, strict=False)
        s = out[0]
        if warns:                                                           # cannot be left out: build.py takes them in
            assert "truck" not in s["move"]
            continue
        eased += s["move"] != alone["move"]
        shake = s["move"].get("handheld", 0)
        for k in range(21):
            c = [p + (q - p) * k / 20 for p, q in zip(s["a"], s["b"])]
            v, m = view(*c), shake / c[2] - 0.5
            l, r = x - 25, x + 25
            assert r <= v[0] - m or l >= v[2] + m or (l >= v[0] + m and r <= v[2] - m), (x, k)
    assert eased


def test_close_is_tighter_than_medium_than_wide():
    cast = staging.load_cast()
    st = Set(_set(world=(2400, 1400), bounds=[-400, -400, 2400, 1400]))
    placed = staging.place(st, cast, [{"id": "karim", "mark": "l"}])
    z = {k: camera.plan([{"at": 0, "type": k, "on": ["karim"], "move": None}], placed, (1280, 720), st.bounds, 2)[0][0]["a"][2]
         for k in ("wide", "medium", "close")}
    assert z["wide"] < z["medium"] < z["close"]


def test_frame_stays_inside_the_bounds():
    cast = staging.load_cast()
    st = Set(_set())
    placed = staging.place(st, cast, [{"id": "karim", "mark": {"mark": "l", "dx": -380}}])
    planned, _, _ = camera.plan([{"at": 0, "type": "close", "on": ["karim"]}], placed, (1280, 720), st.bounds, 2,
                                strict=False)
    v = camera.Camera((1280, 720), st.bounds).view(*planned[0]["a"])
    assert v[0] >= -0.1 and v[1] >= -0.1 and v[2] <= 1280.1 and v[3] <= 720.1


def test_jump_cuts_short_shots_and_strangers_are_errors():
    cast = staging.load_cast()
    st = Set(_set(world=(2400, 1400), bounds=[-400, -400, 2400, 1400]))
    placed = staging.place(st, cast, [{"id": "karim", "mark": "l"}, {"id": "arif", "mark": "r"}])
    args = (placed, (1280, 720), st.bounds, 6.0)
    with pytest.raises(ValueError, match="jump cut"):
        camera.plan([{"at": 0, "type": "two", "on": ["karim", "arif"]}, {"at": 3, "type": "two", "on": ["karim", "arif"]}], *args)
    with pytest.raises(ValueError, match="shorter than"):
        camera.plan([{"at": 0, "type": "wide"}, {"at": 3, "type": "close", "on": ["arif"]}, {"at": 3.2, "type": "wide"}], *args)
    with pytest.raises(ValueError, match="not in the cast"):
        camera.plan([{"at": 0, "type": "close", "on": ["ma"]}], *args)
    ok, _, _ = camera.plan([{"at": 0, "type": "wide"}, {"at": 3, "type": "close", "on": ["arif"]}], *args)
    assert len(ok) == 2


def test_auto_shots_cover_the_lines_with_the_speaker_in_shot(tmp_path):
    lines = [{"actor": "arif", "at": 0.5, "duration": 1.5}, {"actor": "karim", "at": 3.0, "duration": 2.0},
             {"actor": "arif", "at": 6.0, "duration": 1.5, "to": "karim"}, {"actor": "puchu", "at": 8.5, "duration": 1.0},
             {"actor": "karim", "at": 10.5, "duration": 1.2, "to": "all"}]
    marks = {"l": {"x": 400, "y": 680}, "r": {"x": 800, "y": 680}, "side": {"x": 1500, "y": 690}}
    stg = {"set": _write(tmp_path, _set(world=(2400, 1400), bounds=[-400, -400, 2400, 1400], marks=marks)),
           "duration": 13, "cast": [{"id": "karim", "mark": "l"}, {"id": "arif", "mark": "r"}, {"id": "puchu", "mark": "side"}],
           "shots": "auto", "lines": lines}
    scene, info = staging.build(stg, tmp_path / "s.scene.json")
    kinds = [(s["type"], s["on"]) for s in info["shots"]]
    assert kinds[0][0] == "wide" and ("medium", ["karim"]) in kinds          # a lone person: waist up and ("two", ["karim", "arif"]) in kinds
    assert not [w for w in info["warnings"] if "speaks out of the shot" in w], info["warnings"]
    assert all(b["at"] - a["at"] >= 1.6 for a, b in zip(info["shots"], info["shots"][1:]))
    assert scene["characters"]["arif"].endswith("rig-arif/arif-rig.toon.json")


def test_pan_across_a_panorama(tmp_path):
    marks = {"stall": {"x": 500, "y": 900}, "pond": {"x": 3300, "y": 900}}
    d = _set(world=(3840, 1080), marks=marks, bounds=[0, 0, 3840, 1080])
    d["floor"] = {"y": 900, "horizon": None}
    stg = {"set": _write(tmp_path, d), "duration": 8, "cast": [{"id": "karim", "mark": "stall"}, {"id": "arif", "mark": "pond"}],
           "shots": [{"at": 0, "type": "full", "on": ["karim"], "panTo": ["arif"]},
                     {"at": 5, "type": "close", "on": ["arif"]}]}
    _, info = staging.build(stg, tmp_path / "s.json")
    pan = info["shots"][0]
    assert pan["a"][2] == pan["b"][2] and pan["b"][0] - pan["a"][0] > 2000      # one zoom, across the set
    stg["shots"][0]["panTo"] = ["pond"]                                         # a mark works too
    stg["cast"] = [{"id": "karim", "mark": "stall"}]
    stg["shots"][1]["on"] = ["karim"]
    _, info = staging.build(stg, tmp_path / "s.json")
    assert info["shots"][0]["b"][0] > 2500


def test_pilot_staging_keeps_the_pilot_places():
    stg = json.loads((TOOLS.parent / "demo-arif-puchu/pilot-akp/pilot.staging.json").read_text(encoding="utf-8"))
    out = TOOLS.parent / "demo-arif-puchu/pilot-akp/pilot.scene.json"
    scene, info = staging.build(stg, out)
    got = {a["id"]: (a["x"], a["y"], a["scale"]) for a in scene["actors"]}
    assert got == {"karim": (175, 610, 0.4043), "arif": (470, 682, 0.3098), "puchu": (730, 684, 0.1864)}
    assert scene["characters"]["karim"] == "../rig-karim/karim-rig.toon.json"
    assert [s["type"] for s in info["shots"]] == ["wide", "close", "two"] and not info["warnings"]


def test_auto_shots_take_in_a_bystander_they_cannot_leave_out(tmp_path):
    # Puchu stands between Karim and Arif, upstage: a two-shot of them cannot leave him out
    lines = [{"actor": "arif", "at": 3.0, "duration": 1.5, "to": "karim"}]
    stg = {"set": _write(tmp_path, _set(world=(2400, 1400), bounds=[-400, -400, 2400, 1400])), "duration": 7,
           "cast": [{"id": "karim", "mark": "l"}, {"id": "arif", "mark": "r"}, {"id": "puchu", "mark": "up"}],
           "shots": "auto", "lines": lines}
    _, info = staging.build(stg, tmp_path / "s.json")
    assert not [w for w in info["warnings"] if "half in the frame" in w], info["warnings"]


def _three(world=(2400, 720)):
    st = Set(_set(world=world, marks={"a": {"x": 700, "y": 680}, "b": {"x": 1200, "y": 680}, "c": {"x": 1700, "y": 680}}), "t")
    cast = staging.load_cast()
    return st, staging.place(st, cast, [{"id": "karim", "mark": "a"}, {"id": "arif", "mark": "b"}, {"id": "puchu", "mark": "c"}])


def test_cuts_land_on_frames():
    st, placed = _three()
    planned, tr, _ = camera.plan([{"at": 0, "type": "wide"}, {"at": 2.01, "type": "close", "on": ["arif"]}],
                                 placed, (1280, 720), st.bounds, 5, fps=24)
    assert planned[1]["at"] * 24 == pytest.approx(round(planned[1]["at"] * 24), abs=1e-3)
    # no frame falls between the two keys of the cut
    keys = [k[0] for k in tr["camera.zoom"]]
    cut = planned[1]["at"]
    assert not any(cut - 0.0105 < f / 24 < cut for f in range(0, 120)) and cut - 0.01 in [round(k, 4) for k in keys]


def test_a_gesture_widens_the_shots_over_it():
    st, placed = _three()
    shots = [{"at": 0, "type": "close", "on": ["arif"]}]
    plain = camera.plan(shots, placed, (720, 1280), st.bounds, 3, strict=False)[0][0]
    arms = camera.plan(shots, placed, (720, 1280), st.bounds, 3, strict=False, reach=[("arif", 0.5, 1.5, 2.4)])[0][0]
    assert arms["a"][2] < plain["a"][2]          # zoomed out to hold both arms
    later = camera.plan(shots, placed, (720, 1280), st.bounds, 3, strict=False, reach=[("arif", 5, 6, 2.4)])[0][0]
    assert later["a"] == plain["a"]


def test_auto_shots_reverse_across_someone_and_do_not_sit_on_the_wide():
    st, placed = _three()
    lines = [{"actor": "karim", "at": 0.7, "duration": 3.0, "to": "puchu"},     # arif stands between them
             {"actor": "puchu", "at": 4.8, "duration": 2.0, "to": "karim"},
             {"actor": "karim", "at": 7.2, "duration": 1.7, "to": "puchu"}]
    shots = camera.auto_shots(lines, placed, 9)
    assert [(s["type"], s["on"]) for s in shots] == [("wide", ["karim", "arif", "puchu"]), ("close", ["puchu"]),
                                                     ("medium", ["karim"])]     # an animal close, a person waist up
    lines = [{"actor": "karim", "at": 0.7, "duration": 2.0, "to": "arif"}, {"actor": "arif", "at": 3.0, "duration": 1.8, "to": "karim"},
             {"actor": "karim", "at": 5.2, "duration": 2.0, "to": "arif"}]
    shots = camera.auto_shots(lines, placed, 9)
    assert len(shots) > 1 and shots[1]["at"] < 5.5      # the wide is not held through a whole talk
