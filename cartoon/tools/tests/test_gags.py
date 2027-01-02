"""Showing the joke: a fall the others react to (dust, a jolt, flowers over the head), peeking under
something, cartoon fx, the iris sign-off, waist-up singles that vary, and the side rigs' feet on the floor.
Reuses the ep900 walk test's auto camera (same id and marks), so no plate renders."""
import json
import re
import sys
import warnings
from pathlib import Path

import pytest

TOOLS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(TOOLS))
sys.path.insert(0, str(TOOLS / "layers"))
from staging import camera, story  # noqa: E402
from staging.episode import build_episode  # noqa: E402

SCRATCH = TOOLS.parents[1] / ".scratch/pytest-gags"
BASE = {"id": "ep900-walk-test", "place": "uthan", "canvas": "16:9", "mood": "day", "weather": "clear",
        "cast": {"arif": "center-left", "puchu": "center-right", "ma": "door"}}


@pytest.fixture
def tmp_path(request):
    d = SCRATCH / re.sub(r"[^A-Za-z0-9_\-]+", "_", request.node.name)
    d.mkdir(parents=True, exist_ok=True)
    return d


def _build(tmp_path, lines, **kw):
    s = dict(BASE, lines=lines)
    s.update(kw)
    p = tmp_path / "t.story.json"
    p.write_text(json.dumps(s, ensure_ascii=False), encoding="utf-8")
    ep = story.write_story(p, tmp_path / "out")
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        return build_episode(ep, tmp_path / "out" / "t.scene.json")


def _acts(scene, action, **match):
    return [a for a in scene["script"] if a.get("action") == action and all(a.get(k) == v for k, v in match.items())]


def test_a_fall_is_seen_by_everyone_with_dust_a_jolt_and_flowers(tmp_path):
    scene, _ = _build(tmp_path, ["arif>ma: মা, দেখো! [fall @0.3 hold=1.4] [fx flowers @0.9 duration=2]",
                                 "ma>arif: আরিফ! কী হলো? [wait 2.6]"])
    fall = _acts(scene, "fall", actor="arif_side")[0]
    land = fall["at"] + fall["duration"]
    assert _acts(scene, "shake"), "the camera jolts as it lands"
    dust = _acts(scene, "fx", type="dust", actor="arif_side")
    assert dust and abs(dust[0]["at"] - land) < 0.05
    flowers = _acts(scene, "fx", type="flowers")
    assert flowers and flowers[0]["actor"] == "arif_side" and flowers[0]["scale"] > 2, "flowers over the fallen head, big enough to read"
    # the others react: a "!" stroke over Ma, her hands up (her arms move) and Puchu's face
    assert {a["actor"] for a in _acts(scene, "fx", type="surprise")} >= {"ma", "puchu"}
    tr = scene["tracks"]
    assert any(k.startswith("actors.ma.bones.armU_") for k in tr)
    # the fallen arms stick up at the sky while it lies, and are home before it gets up
    arm = tr["actors.arif_side.bones.armU_N.rotation"]
    lying = [v for t, v, *_ in arm if land + 0.2 < t < land + 1.0]
    assert lying and min(lying) < -80
    assert arm[-1][1] == 0


def test_a_mouth_off_a_line_goes_in_as_a_silent_cue(tmp_path):
    scene, _ = _build(tmp_path, ["arif>ma: মা, দেখো! [fall @0.3 hold=1.4]",
                                 "ma>arif: আরিফ! কী হলো? [wait 2.6]"])
    silent = [a for a in _acts(scene, "say") if a["text"] == "…"]
    assert silent and all(len(a["cues"]) == 1 for a in silent)


def test_peek_bends_down_on_the_side_drawing_and_comes_back(tmp_path):
    scene, _ = _build(tmp_path, ["puchu: দাঁড়াও, দেখি! [run left @end]",
                                 "puchu: কই? কিছু নাই! [wait 0.3] [peek left @-0.2 hold=1.2]"])
    tr = scene["tracks"]
    rot = tr["actors.puchu_side.bones.body.rotation"]
    assert max(v for _, v, *_ in rot) > 10, "the chest goes down"
    assert rot[-1][1] == 0
    # it waits for the run: the bend starts after the walker has arrived (the side rig is not run and bent at once)
    run_end = max(a["at"] + a["duration"] for a in scene["script"] if a.get("actor") == "puchu_side" and a["action"] == "walkTo")
    assert min(t for t, *_ in rot if t > 0) >= run_end - 1e-3


def test_the_episode_ends_on_an_iris_unless_the_story_cuts(tmp_path):
    scene, _ = _build(tmp_path, ["arif>ma: মা, আমি যাই।", "ma>arif: যাও বাবা!"])
    iris = _acts(scene, "transition", type="iris")
    assert iris and iris[0]["target"] == "ma" and iris[0]["at"] > scene["duration"] - 1.2
    scene2, _ = _build(tmp_path, ["arif>ma: মা, আমি যাই।", "ma>arif: যাও বাবা!"], ending="cut")
    assert not _acts(scene2, "transition", type="iris")


def test_an_unknown_fx_is_refused(tmp_path):
    with pytest.raises(ValueError, match="fx: type"):
        _build(tmp_path, ["arif: হা হা! [fx fireworks]"])


def test_lone_speakers_are_waist_up_big_lines_close_and_never_three_alike():
    fig = lambda x, kind="human": {"x": x, "y": 600, "height": 400, "width": 120, "kind": kind}
    placed = {"arif": fig(200), "ma": fig(1400), "puchu": fig(800, "quad")}
    lines = []
    t = 3.0
    for k in range(4):                      # arif speaks to far Ma four times, Ma answers between
        lines.append({"actor": "arif", "at": t, "duration": 2.0, "to": "ma"})
        lines.append({"actor": "ma", "at": t + 2.2, "duration": 2.0, "to": "arif"})
        t += 4.4
    lines.append({"actor": "arif", "at": t, "duration": 2.0, "to": "ma", "big": True})
    shots = camera.auto_shots(lines, placed, t + 3.0)
    arif = [s for s in shots if s.get("speaker") == "arif"]
    assert arif[0]["type"] == "medium" and arif[0]["prefer"][0] == "left", "waist-up, room to look into on the right"
    runs = [(s["type"], s.get("prefer", ["center"])[0]) for s in arif[:-1]]
    assert all(not (runs[i] == runs[i + 1] == runs[i + 2]) for i in range(len(runs) - 2))
    assert arif[-1]["type"] == "close", "a big line is a close-up"


def test_side_clips_keep_the_planted_feet_on_the_floor():
    """The engine's bone y offset points down: the crouch sinks the body (it lifted it once, and the feet
    of every walk and run hung over the floor)."""
    import side_walk
    doc = json.loads((TOOLS.parent / "demo-arif-puchu/rig-arif/side/arif-side-rig.toon.json").read_text(encoding="utf-8"))
    for clip in ("walk", "run"):
        ys = [v for _, v in doc["clips"][clip]["tracks"]["bones.body.y"]]
        assert sum(ys) / len(ys) > 0, f"{clip}: the body sinks (positive y)"
    w = dict(side_walk.WALK)
    r = side_walk.run_params(w)
    mid = r["STANCE"] / 2                     # a run is lowest at mid-stance, highest in the flight
    assert side_walk._bob(mid, r, True) < side_walk._bob(mid + 0.25, r, True)


def test_a_trip_gets_up_by_sitting_up_while_the_others_worry(tmp_path):
    scene, _ = _build(tmp_path, ["arif>ma: মা, দেখো! [fall @0.3 hold=1.0 trip=0.4]", "ma: উঠে পড়ো, বাবা।"])
    fall = _acts(scene, "fall", actor="arif_side")[0]
    up = _acts(scene, "getUp", actor="arif_side")[0]
    tr = scene["tracks"]
    body = [k for k in tr["actors.arif_side.bones.body.rotation"] if k[0] > up["at"]]
    assert max(k[1] for k in body) > 35 and body[-1][1] == 0, "folds at the hips to sit up, then straightens"
    step = [a for a in _acts(scene, "set", actor="arif_side") if a.get("channel") == "x" and a["at"] < fall["at"]]
    assert step and step[-1]["at"] + step[-1]["duration"] < fall["at"], "steps back, and stands still before it goes over"
    sh = [k for k in tr["layers.sh_arif.x"] if k[0] >= fall["at"]]
    assert len({k[1] for k in sh}) > 1 and sh[0][1] == sh[-1][1], "the shadow goes under the body and back to the feet"
    brows = tr["actors.ma.parts.brows.variant"]
    assert any(k[1] == "sad" and fall["at"] < k[0] < up["at"] for k in brows), "worried until it is up"
