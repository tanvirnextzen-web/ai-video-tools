"""Talking gestures (explain, think, chest, shrug, fist, no) and the automatic acting on lines with none.
Reuses the ep900 walk test's auto camera (same id and marks), so no plate renders."""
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

SCRATCH = TOOLS.parents[1] / ".scratch/pytest-acting"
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


def _said(scene, who, n=0):
    return [a for a in scene["script"] if a.get("action") == "say" and a["actor"] == who and a["text"] != "…"][n]


def _arm_up(tr, who, t):
    return max(abs(_at(tr.get(f"actors.{who}.bones.armU_{s}.rotation", [[0, 0]]), t)) for s in "LR")


def _talk(tr, who, t):
    """The drawn talking arm that shows at t (None: the bones' arms)."""
    v = [_at(tr.get(f"actors.{who}.parts.talk_{s}.variant", [[0, "none"]]), t) for s in "RL"]
    return next((x for x in v if x != "none"), None)


def _gesturing(tr, who, t):
    return _arm_up(tr, who, t) > 10 or _talk(tr, who, t) is not None


def test_explicit_gestures_move_the_arm_and_the_face(tmp_path):
    scene, _ = _build(tmp_path, ["arif>ma: আমি পারব মা! [chest]",
                                 "ma>arif: সত্যি? [shrug]",
                                 "arif>ma: হ্যাঁ, দেখো না! [fist ma]"], acting=False)
    tr = scene["tracks"]
    l1, l2, l3 = _said(scene, "arif"), _said(scene, "ma"), _said(scene, "arif", 1)
    mid = lambda l: l["at"] + 0.6
    assert _talk(tr, "arif", mid(l1)) == "chest"     # his drawn hand-on-chest arm, the bones' one hidden
    assert any(_at(tr[f"actors.arif.parts.armU_{s}.opacity"], mid(l1)) == 0 for s in "LR"
               if f"actors.arif.parts.armU_{s}.opacity" in tr)
    for s in "LR":                                 # both palms out in a shrug
        assert _at(tr[f"actors.ma.parts.hand_{s}.variant"], mid(l2)) == "open"
    assert _at(tr["actors.arif.parts.brows.variant"], mid(l3)) == "angry"
    hands = {_at(tr.get(f"actors.arif.parts.hand_{s}.variant", [[0, "relaxed"]]), mid(l3)) for s in "LR"}
    assert "fist" in hands
    assert _arm_up(tr, "arif", l3["at"] + l3["duration"] + 1.2) < 1     # home again after the line
    assert _talk(tr, "arif", l3["at"] + l3["duration"] + 1.2) is None


def test_automatic_acting_picks_from_the_text_and_can_be_turned_off(tmp_path):
    lines = ["arif>ma: আমি আজকে অনেক বড় একটা মাছ ধরেছি মা!",
             "ma>arif: তাই নাকি? কোথায় সেটা, দেখাও তো আমাকে একবার?"]
    on, _ = _build(tmp_path / "on", lines)
    off, _ = _build(tmp_path / "off", lines, acting=False)
    l1 = _said(on, "arif")
    assert _talk(on["tracks"], "arif", l1["at"] + 0.7) == "chest"     # "আমি" first: a hand on the chest
    assert not _gesturing(off["tracks"], "arif", l1["at"] + 0.7)
    again, _ = _build(tmp_path / "again", lines)                   # the same build every time
    assert again["tracks"] == on["tracks"]


def test_a_head_shake_survives_the_looks(tmp_path):
    scene, _ = _build(tmp_path, ["arif>ma: না না, আমি যাব না। [no]"], acting=False)
    l1 = _said(scene, "arif")
    keys = scene["tracks"]["actors.arif.bones.head.rotation"]
    shake = [k[1] for k in keys if l1["at"] < k[0] < l1["at"] + 0.8]
    assert max(shake) - min(shake) > 5
