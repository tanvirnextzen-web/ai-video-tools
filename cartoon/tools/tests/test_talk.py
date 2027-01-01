"""The drawn talking arms (hip, finger, plead), the 3/4 turn in a talk, and the listeners' staggered
reactions. Reuses the ep900 walk test's auto camera (same id and marks), so no plate renders."""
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

SCRATCH = TOOLS.parents[1] / ".scratch/pytest-talk"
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
    tmp_path.mkdir(parents=True, exist_ok=True)
    p = tmp_path / "t.story.json"
    p.write_text(json.dumps(s, ensure_ascii=False), encoding="utf-8")
    ep = story.write_story(p, tmp_path / "out")
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        return build_episode(ep, tmp_path / "out" / "t.scene.json")


def _at(keys, t):
    before = [k for k in keys if k[0] <= t + 1e-6]
    return before[-1][1] if before else keys[0][1]


def _says(scene):
    return [a for a in scene["script"] if a.get("action") == "say" and a["text"] != "…"]


def _talk(tr, who, t):
    v = [_at(tr.get(f"actors.{who}.parts.talk_{s}.variant", [[0, "none"]]), t) for s in "RL"]
    return next((x for x in v if x != "none"), None)


def test_drawn_talking_arms_hide_the_bones_arm(tmp_path):
    scene, _ = _build(tmp_path, ["arif>ma: আমার তো কোনো দোষ নেই মা [hip]",
                                 "arif>ma: শোনো মা, একটা কথা আছে [finger ma]",
                                 "arif>ma: দয়া করে আমাকে মাফ করো [plead]"], acting=False)
    tr = scene["tracks"]
    l1, l2, l3 = _says(scene)[:3]
    mid = lambda l: l["at"] + l["duration"] / 2
    assert _talk(tr, "arif", mid(l1)) == "hip"
    assert _talk(tr, "arif", mid(l2)) == "finger"
    assert _talk(tr, "arif", mid(l3)) == "namaste"
    for s in "RL":                                 # namaste: both of the bones' arms hidden
        assert _at(tr[f"actors.arif.parts.armU_{s}.opacity"], mid(l3)) == 0
    end = l3["at"] + l3["duration"] + 0.8
    assert _talk(tr, "arif", end) is None and all(_at(tr[f"actors.arif.parts.armU_{s}.opacity"], end) == 1 for s in "RL")


def test_a_turn_hands_over_to_the_3q_drawing_which_says_the_line(tmp_path):
    scene, _ = _build(tmp_path, ["arif>ma: মা, আজকে বাজারে অনেক ভিড় ছিল, জানো? [turn]",
                                 "ma>arif: তাই নাকি রে?"], acting=False)
    ids = {a["id"] for a in scene["actors"]}
    assert "arif_q" in ids
    tr = scene["tracks"]
    l1 = _says(scene)[0]
    mid = l1["at"] + l1["duration"] / 2
    assert l1["actor"] == "arif_q"                 # the 3/4 drawing says it (its mouth)
    assert _at(tr["actors.arif_q.opacity"], mid) == 1 and _at(tr["actors.arif.opacity"], mid) == 0
    face = [a for a in scene["script"] if a.get("actor") == "arif_q" and a.get("action") == "face"]
    x = {a["id"]: a["x"] for a in scene["actors"]}
    assert face and face[0]["direction"] == ("left" if x["ma"] < x["arif"] else "right")   # turned towards Ma
    after = l1["at"] + l1["duration"] + 0.6
    assert _at(tr["actors.arif.opacity"], after) == 1 and _at(tr["actors.arif_q.opacity"], after) == 0


def test_automatic_turns_and_staggered_reactions(tmp_path):
    lines = ["arif>ma: মা, আজকে স্কুলে একটা মজার ঘটনা ঘটেছে, শুনবে?",
             "ma>arif: কী হয়েছে রে, বল তো শুনি একটু?",
             "arif>ma: আমাদের মাস্টারমশাই ক্লাসে এসে চেয়ারে বসতেই ভেঙে গেল!",
             "ma>arif: হায় হায়, উনি ব্যথা পাননি তো রে?",
             "arif>ma: না মা, উনি নিজেই হাসতে হাসতে উঠে দাঁড়ালেন আবার!"]
    scene, _ = _build(tmp_path, lines)
    assert any(a["actor"] == "arif_q" for a in _says(scene))          # some talk is turned
    reacts = {}
    for k, v in scene["tracks"].items():
        m = re.match(r"actors\.(\w+?)(_q)?\.parts\.brows\.variant$", k)
        if m:
            reacts.setdefault(m.group(1), []).extend(x[0] for x in v if x[1] != "rest")
    assert len([n for n in reacts if reacts[n]]) >= 2                 # more than the one spoken to reacts
    again, _ = _build(tmp_path / "again", lines)
    assert again["tracks"] == scene["tracks"]                          # the same build every time


def test_insert_cuts_in_on_the_hands_mid_line_and_back():
    from staging import camera
    placed = {"arif": {"x": 700, "y": 900, "width": 200, "height": 420, "kind": "human"},
              "ma": {"x": 1300, "y": 900, "width": 220, "height": 470, "kind": "human"}}
    lines = [{"actor": "arif", "at": 3.0, "duration": 5.0, "to": "ma", "insert": "hands"},
             {"actor": "ma", "at": 8.5, "duration": 2.5, "to": "arif"}]
    shots = camera.auto_shots(lines, placed, 12.0)
    ins = [s for s in shots if s["type"] == "insert"]
    assert len(ins) == 1 and ins[0]["on"] == ["arif"] and ins[0]["part"] == "hands"
    assert 3.0 < ins[0]["at"] < 8.0
    after = shots[shots.index(ins[0]) + 1]
    assert after["type"] != "insert" and after["at"] - ins[0]["at"] >= 1.6 - 1e-6
    planned, _, warns = camera.plan(shots, placed, (1920, 1080), (0, 0, 2400, 1100), 12.0, strict=False)
    p = next(s for s in planned if s["type"] == "insert")
    x0, y0, x1, y1 = camera.Camera((1920, 1080), (0, 0, 2400, 1100)).view(*p["b"])
    assert y1 - y0 < 0.45 * 420 * 1.3                     # in on the chest, not the whole figure
    assert not [w for w in warns if "shot 2" in w and "cut by the frame" in w]


def test_plead_gets_a_hands_insert_and_cheer_is_synchronized(tmp_path):
    scene, _ = _build(tmp_path, ["arif>ma: মা, দয়া করে আমাকে একটু খেলতে যেতে দাও, প্লিজ! [plead]",
                                 "ma>arif: আচ্ছা যা, কিন্তু তাড়াতাড়ি ফিরবি",
                                 "arif>ma: হুররে! [cheer with=ma]"], acting=False)
    tr = scene["tracks"]
    says = _says(scene)
    t = says[2]["at"] + 0.45
    rot = lambda who, b: _at(tr[f"actors.{who}.bones.{b}.rotation"], t)
    for who in ("arif", "ma"):
        assert abs(rot(who, "armU_R")) > 40 and abs(rot(who, "armU_L")) > 40, who
    hand = _at(tr["actors.arif.parts.hand_R.variant"], t)
    assert hand == "fist"
