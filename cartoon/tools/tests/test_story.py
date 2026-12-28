"""tools/staging/story: one short story file -> staging + episode (the agent's daily format)."""
import json
import re
import sys
from pathlib import Path

import pytest

TOOLS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(TOOLS))
from staging import story  # noqa: E402

SCRATCH = TOOLS.parents[1] / ".scratch/pytest-story"


@pytest.fixture
def tmp_path(request):
    d = SCRATCH / re.sub(r"[^A-Za-z0-9_\-]+", "_", request.node.name)
    d.mkdir(parents=True, exist_ok=True)
    return d


def _story(tmp_path, **kw):
    s = {"id": "t-ep", "place": "uthan", "cast": ["ma", "arif", "puchu"],
         "lines": ["ma>arif: আরিফ, এদিকে আয়। [point arif @0.3]", "arif: আসছি মা! [smile @end]",
                   "puchu: আমিও আসি? [wait 0.8] [tap] [surprised who=arif @end+0.2]"]}
    s.update(kw)
    p = tmp_path / "t.story.json"
    p.write_text(json.dumps(s, ensure_ascii=False), encoding="utf-8")
    return p


def test_lines_and_beats(tmp_path):
    staging, ep, out = story.from_story(_story(tmp_path), tmp_path / "out")
    l1, l2, l3 = ep["lines"]
    assert (l1["actor"], l1["to"], l1["text"], l1["at"]) == ("ma", "arif", "আরিফ, এদিকে আয়।", 0.7)
    assert l3["gap"] == 0.8 and "at" not in l2 and 0.3 <= l2["gap"] <= 0.5
    assert all(l["duration"] >= 0.6 for l in ep["lines"])
    b = {(x["do"], x["line"]): x for x in ep["beats"]}
    assert b[("point", "l1")] == {"do": "point", "line": "l1", "at": "arif", "who": "ma", "offset": 0.3}
    assert b[("emote", "l2")]["face"] == "smile" and b[("emote", "l2")]["end"] is True
    sur = b[("emote", "l3")]
    assert (sur["who"], sur["face"], sur["end"], sur["offset"]) == ("arif", "surprised", True, 0.2)
    assert b[("tap", "l3")]["who"] == "puchu"
    assert ep["duration"] == {"line": "l3", "end": True, "offset": story.END_HOLD}


def test_same_id_same_episode_new_id_new_one(tmp_path):
    a = story.from_story(_story(tmp_path), tmp_path)[:2]
    b = story.from_story(_story(tmp_path), tmp_path)[:2]
    assert a == b
    others = {json.dumps(story.from_story(_story(tmp_path, id=f"ep{i}"), tmp_path)[0]["cast"]) for i in range(8)}
    assert len(others) > 1                    # other days stand elsewhere


def test_marks_and_sky(tmp_path):
    staging, _, _ = story.from_story(_story(tmp_path, mood="evening", weather="rain"), tmp_path)
    assert staging["set"] == {"para": "uthan", "view": "auto"} and staging["canvas"] == "9:16"
    assert (staging["mood"], staging["weather"]) == ("evening", "rain")
    marks = [c["mark"] for c in staging["cast"]]
    assert len(set(marks)) == 3
    staging, _, _ = story.from_story(_story(tmp_path, place="cha-dokan", cast=["karim", "arif", "puchu"],
                                            lines=["karim: চা খাবি? [shock]"], view="front"), tmp_path)
    assert staging["cast"][0] == {"id": "karim", "mark": "counter"}          # the stall-keeper behind his counter
    assert staging["set"] == "para:cha-dokan/front"
    staging, _, _ = story.from_story(_story(tmp_path, cast={"ma": "door", "arif": None, "puchu": None}), tmp_path)
    assert staging["cast"][0]["mark"] == "door"


def test_marks_pointed_at_are_kept_in_view(tmp_path):
    staging, _, _ = story.from_story(_story(tmp_path, lines=["ma: ওই দেখ! [point haystack]"]), tmp_path)
    assert staging["see"] == ["haystack"]


@pytest.mark.parametrize("line,msg", [
    ("nobody: hi", "not in the cast"),
    ("ma hi", "actor: text"),
    ("ma: [smile]", "no words"),
    ("ma: হাঁ [dance]", "unknown beat"),
    ("ma: হাঁ [emote grumpy]", "face"),
    ("ma: হাঁ [point]", "needs a place"),
])
def test_clear_errors(tmp_path, line, msg):
    with pytest.raises(ValueError, match=msg):
        story.from_story(_story(tmp_path, lines=[line]), tmp_path)


def test_story_fields_are_checked(tmp_path):
    with pytest.raises(ValueError, match="unknown field"):
        story.from_story(_story(tmp_path, music="x"), tmp_path)
    with pytest.raises(ValueError, match="not a character"):
        story.from_story(_story(tmp_path, cast=["ma", "dracula"]), tmp_path)
    with pytest.raises(ValueError, match="lower-case"):
        story.from_story(_story(tmp_path, id="Ep 1"), tmp_path)


def test_speak_time_tracks_the_pilot_voices():
    for text, real in [("টান দিলেই আসে!", 1.35), ("চিন্তা কইরো না। টান দিলেই আসে!", 2.6),
                       ("পুচু, আমি ধরে রেখেছি।", 1.9), ("দুইটা গেল...", 1.2)]:
        assert abs(story.speak_time(text) - real) < 0.6, (text, story.speak_time(text))


def test_a_retry_moves_the_cast_but_keeps_the_sky(tmp_path):
    first = story.from_story(_story(tmp_path, place="rannaghar"), tmp_path)[0]
    marks = {json.dumps(story.from_story(_story(tmp_path, place="rannaghar"), tmp_path, attempt=k)[0]["cast"]) for k in range(1, 5)}
    assert len(marks | {json.dumps(first["cast"])}) > 1               # other groups of marks to try
    again = story.from_story(_story(tmp_path, place="rannaghar"), tmp_path, attempt=2)[0]
    assert (again["mood"], again["weather"]) == (first["mood"], first["weather"])
