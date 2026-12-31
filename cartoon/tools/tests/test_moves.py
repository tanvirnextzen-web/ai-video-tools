"""Whole-body beats in a story: walk, run, fall, sit, stand (side rigs, hand-overs, cut-short walks).
The 3D para stories reuse the ep900 walk test's auto camera (same id and marks), so no plate renders."""
import json
import re
import sys
import warnings
from pathlib import Path

import pytest

TOOLS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(TOOLS))
from staging import story  # noqa: E402
from staging.episode import build_episode  # noqa: E402

SCRATCH = TOOLS.parents[1] / ".scratch/pytest-moves"
WALK = {"id": "ep900-walk-test", "place": "uthan", "canvas": "16:9", "mood": "day", "weather": "clear",
        "cast": {"arif": "center-left", "puchu": "center-right", "ma": "door"}}


@pytest.fixture
def tmp_path(request):
    d = SCRATCH / re.sub(r"[^A-Za-z0-9_\-]+", "_", request.node.name)
    d.mkdir(parents=True, exist_ok=True)
    return d


def _build(tmp_path, lines, **kw):
    s = dict(WALK, lines=lines)
    s.update(kw)
    p = tmp_path / "t.story.json"
    p.write_text(json.dumps(s, ensure_ascii=False), encoding="utf-8")
    ep = story.write_story(p, tmp_path / "out")
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        return build_episode(ep, tmp_path / "out" / "t.scene.json")


def _at(keys, t):
    before = [k for k in keys if k[0] <= t + 1e-6]
    return before[-1][1] if before else keys[0][1]


@pytest.fixture(scope="module")
def walked(request):
    d = SCRATCH / "walked"
    d.mkdir(parents=True, exist_ok=True)
    return _build(d, ["arif>puchu: পুচু, টিউবওয়েলের কাছে চল। [walk tubewell @end+0.2]",
                      "puchu>arif: আমি দৌড়ে যাই! [wait 1.6] [run arif @end]",
                      "ma>arif: আরিফ, সাবধানে! [wait 1.8]",
                      "arif: আরে আরে! [fall @0.3 hold=0.9]",
                      "puchu>arif: হি হি! [wait 2.6] [happy @end]"])


def test_a_walk_hands_over_to_the_side_rig_and_back(walked):
    scene, info = walked
    tr = scene["tracks"]
    legs = [m for m in info["moves"] if m["who"] == "arif" and m["clip"] == "walk"]
    assert legs and legs[0]["first"] and legs[-1]["last"]
    mid = legs[0]["w0"] + 0.5                   # walking, off the cut
    assert _at(tr["actors.arif.opacity"], mid) == 0 and _at(tr["actors.arif_side.opacity"], mid) == 1
    end = legs[-1]["t1"] + 0.5
    assert _at(tr["actors.arif.opacity"], end) == 1 and _at(tr["actors.arif_side.opacity"], end) == 0
    # the front drawing comes back where the walk stopped, its shadow with it
    to = legs[-1]["to"]
    assert abs(_at(tr["actors.arif.x"], end) - to["x"]) < 1
    assert abs(_at(tr["layers.sh_arif.x"], end) - to["x"]) < 40


def test_a_long_walk_is_cut_short_on_a_frame(walked):
    scene, info = walked
    fps = scene["fps"]
    for who in ("arif", "puchu"):
        legs = [m for m in info["moves"] if m["who"] == who]
        if len(legs) > 1:
            t = legs[1]["t0"]
            assert abs(t * fps - round(t * fps)) < 1e-3
            assert any(abs(s["at"] - t) < 1e-3 for s in info["shots"]), f"{who}: no cut at the jump"
    assert any(len([m for m in info["moves"] if m["who"] == w]) > 1 for w in ("arif", "puchu"))


def test_a_run_stops_beside_who_it_runs_to(walked):
    _, info = walked
    run = [m for m in info["moves"] if m["who"] == "puchu" and m["clip"] == "run"]
    arif = [m for m in info["moves"] if m["who"] == "arif"][-1]["to"]
    assert run and 0 < abs(run[-1]["to"]["x"] - arif["x"]) < 600


def test_a_fall_hands_over_and_thuds(walked):
    scene, info = walked
    tr = scene["tracks"]
    falls = [s for s in scene["script"] if s.get("actor") == "arif_side" and s.get("action") == "fall"]
    assert falls and any(s.get("action") == "getUp" for s in scene["script"] if s.get("actor") == "arif_side")
    t = falls[0]["at"]
    assert _at(tr["actors.arif_side.opacity"], t + 0.2) == 1
    sfx = json.loads((SCRATCH / "walked/out/t.sfx.json").read_text(encoding="utf-8"))["events"]
    assert any(e[0] == "thud.wav" and t < e[1] < t + 1.5 for e in sfx)


def test_sit_and_stand(tmp_path):
    scene, info = _build(tmp_path, ["arif>puchu: বসি একটু। [sit @end]", "puchu: ম্যাঁও! [wait 1.2]",
                                    "arif: উঠি। [stand @end]"])
    tr = scene["tracks"]
    assert any(k.startswith("actors.arif_side.ik.leg") for k in tr)
    dy = tr["actors.arif_side.bones.body.y"]
    assert max(k[1] for k in dy) > 20 and dy[-1][1] == 0


def test_a_stand_needs_a_sit(tmp_path):
    with pytest.raises(ValueError, match="not sitting"):
        _build(tmp_path, ["arif: উঠি। [stand @end]"])


def test_a_long_walk_cut_keeps_its_speed_across_the_cut(walked):
    """No ramp where a walk is cut (walkTo rampOut / rampIn 0): the feet do not skate there."""
    scene, info = walked
    legs = [m for m in info["moves"] if m["who"] == "arif" and m["clip"] == "walk"]
    if len(legs) < 2:
        pytest.skip("this walk is not cut short")
    walks = [a for a in scene["script"] if a.get("actor") == "arif_side" and a["action"] == "walkTo"]
    assert walks[0].get("rampOut") == 0 and "rampIn" not in walks[0]
    assert walks[-1].get("rampIn") == 0 and "rampOut" not in walks[-1]


def test_a_far_speaker_during_a_walk_gets_a_cutaway(walked):
    """Ma speaks from the door while Puchu runs: a close-up on her, not a frame wide enough for all."""
    scene, info = walked
    ma = next(s for s in info["shots"] if s["at"] <= 7.7 < s["to"])
    assert ma["on"] == ["ma"] and ma["type"] == "close"
    wide = [s for s in info["shots"] if s["type"] == "wide"]
    assert all(s["a"][2] > 1.0 for s in wide[1:])          # no speck of a walker after the opening


def test_a_fall_waits_for_its_walker(tmp_path):
    scene, info = _build(tmp_path, ["arif>puchu: পুচু, টিউবওয়েলের কাছে চল। [walk tubewell @end]",
                                    "arif: আরে আরে! [fall @0.1]",
                                    "puchu: হি হি! [wait 2.4]"])
    walk_end = max(m["t1"] for m in info["moves"] if m["who"] == "arif")
    fall = next(a for a in scene["script"] if a.get("actor") == "arif_side" and a["action"] == "fall")
    assert fall["at"] > walk_end
