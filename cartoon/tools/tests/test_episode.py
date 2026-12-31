"""tools/staging/episode.py: an episode as data (lines, props, beats) -> the scene, with no episode code.
These build the pilot's episode, on its own marks and on others, and check the beats follow the marks."""
import json
import math
import re
import sys
import warnings
from pathlib import Path

import pytest

TOOLS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(TOOLS))
from staging import episode as ep_mod  # noqa: E402
from staging.sets import load_set  # noqa: E402

PILOT = TOOLS.parent / "demo-arif-puchu/pilot-akp"
SCRATCH = TOOLS.parents[1] / ".scratch/pytest-episode"
LIMB = re.compile(r"actors\.\w+\.bones\.(arm|leg)\w*\.rotation")


@pytest.fixture
def tmp_path(request):
    d = SCRATCH / request.node.name.replace("[", "_").replace("]", "")
    d.mkdir(parents=True, exist_ok=True)
    return d


def _episode(tmp_path, staging_edit=None, episode_edit=None):
    """The pilot's episode (and staging) copied to tmp_path, edited, built."""
    st = json.loads((PILOT / "pilot.staging.json").read_text(encoding="utf-8"))
    ep = json.loads((PILOT / "pilot.episode.json").read_text(encoding="utf-8"))
    if staging_edit:
        staging_edit(st)
    if episode_edit:
        episode_edit(ep)
    ep["voices"] = str(PILOT / ep["voices"])
    (tmp_path / "t.staging.json").write_text(json.dumps(st, ensure_ascii=False), encoding="utf-8")
    ep["staging"] = "t.staging.json"
    (tmp_path / "t.episode.json").write_text(json.dumps(ep, ensure_ascii=False), encoding="utf-8")
    e = ep_mod.Episode(ep, tmp_path / "t.episode.json", tmp_path / "t.scene.json")
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        scene, info = e.build()
    return e, scene


def _at(keys, t):
    """A channel's value at t (the keys' own eases ignored: on the keys it is exact)."""
    before = [k for k in keys if k[0] <= t + 1e-6]
    return before[-1][1] if before else keys[0][1]


def _weak_limbs(tracks):
    """test_pilot's weight rule: a big limb move ends past where it stops (an overshoot), soon after."""
    weak = []
    for ch, keys in tracks.items():
        if not LIMB.match(ch):
            continue
        runs = []
        for k in range(1, len(keys)):
            d = keys[k][1] - keys[k - 1][1]
            if d == 0:
                continue
            sg = 1 if d > 0 else -1
            if runs and runs[-1][0] == sg and runs[-1][2] == k - 1:
                runs[-1][2] = k
            else:
                runs.append([sg, k - 1, k])
        for j, (sg, i0, i1) in enumerate(runs):
            if abs(keys[i1][1] - keys[i0][1]) < 20:
                continue
            nxt = runs[j + 1] if j + 1 < len(runs) else None
            if not (nxt and nxt[0] == -sg and keys[nxt[1]][0] - keys[i1][0] <= 0.15):
                weak.append((ch, keys[i1][0]))
    return weak


@pytest.fixture(scope="module")
def pilot(request):
    d = SCRATCH / "pilot"
    d.mkdir(parents=True, exist_ok=True)
    return _episode(d)


def test_lines_follow_each_other_at_the_voices_lengths(pilot):
    e, scene = pilot
    says = [a for a in scene["script"] if a["action"] == "say" and a["text"] != "…"]   # (not the silent mouth cues)
    vt = {l["text"]: l for l in json.loads((PILOT / "voice-timeline.json").read_text(encoding="utf-8"))["lines"]}
    for a, b in zip(says, says[1:]):
        assert a["duration"] == vt[a["text"]]["dur"]
        assert b["at"] > a["at"] + a["duration"]                       # nobody talks over anybody
    last = e.by_line["a1"]
    assert abs(scene["duration"] - (last["at"] + last["duration"] + 1.91)) < 1e-3   # the duration names a line


def test_every_big_limb_move_overshoots_and_settles(pilot):
    assert not _weak_limbs(pilot[1]["tracks"])


def test_heads_look_but_never_past_a_tilt(pilot):
    for ch, keys in pilot[1]["tracks"].items():
        if ch.endswith("bones.head.rotation"):
            assert max(abs(k[1]) for k in keys) <= ep_mod.LOOK_MAX + 1e-9, ch
            assert len(keys) > 4, ch                                        # they do look about


def test_the_sounds_come_from_the_beats(pilot):
    sfx = json.loads((SCRATCH / "pilot/t.sfx.json").read_text(encoding="utf-8"))["events"]
    names = [e[0] for e in sfx]
    assert names.count("ding.wav") == 4 and names.count("pop.wav") == 1 and names.count("whoosh.wav") == 5


def _palm_at_grab(e, scene):
    grab = next(a for a in scene["script"] if a["action"] == "grab")
    a = e.actors[grab["actor"]]
    side = grab["anchor"][-1]
    tr = scene["tracks"]
    ru = _at(tr[f"actors.{a.id}.bones.armU_{side}.rotation"], grab["at"])
    rl = _at(tr[f"actors.{a.id}.bones.armL_{side}.rotation"], grab["at"])
    body = _at(tr.get(f"actors.{a.id}.bones.body.rotation", [[0, 0]]), grab["at"])
    palm = a.palm(side, ru, rl, body)
    spoon = (_at(tr[f"props.{grab['prop']}.x"], grab["at"]), _at(tr[f"props.{grab['prop']}.y"], grab["at"]))
    return palm, spoon


def test_the_catch_lands_in_the_hand(pilot):
    palm, spoon = _palm_at_grab(*pilot)
    assert math.dist(palm, spoon) < 1.5, (palm, spoon)


def test_restaged_on_other_marks_the_beats_follow(tmp_path):
    """Arif and Puchu swap sides of the magnet's mark: the catch still lands in Arif's hand, Karim
    still points at the magnet, nothing is keyed to the old places."""
    def swap(st):
        st["cast"] = [{"id": "karim", "mark": "counter"}, {"id": "arif", "mark": "front-center"},
                      {"id": "puchu", "mark": "front-left"}]

    def magnet_right(ep):
        ep["props"][0]["mark"] = "far-right"
    e, scene = _episode(tmp_path, swap, magnet_right)
    palm, spoon = _palm_at_grab(e, scene)
    assert math.dist(palm, spoon) < 1.5, (palm, spoon)
    assert not _weak_limbs(scene["tracks"])
    mag = next(p for p in scene["props"] if p["id"] == "magnet")
    x, y, _ = load_set("tea-stall-vector").mark("far-right")
    assert (mag["x"], mag["y"]) == (x, y)
    # every spoon that flies lands on the magnet's heap, wherever the magnet is
    for i in range(1, 5):
        xs = scene["tracks"][f"props.spoon{i}.x"]
        assert abs(xs[-1][1] - x) < 20, (i, xs[-1])


def test_unknown_beats_and_fields_are_errors(tmp_path):
    with pytest.raises(ValueError, match="unknown beat"):
        _episode(tmp_path, episode_edit=lambda ep: ep["beats"].append({"do": "dance", "who": "arif", "at": 1}))
    with pytest.raises(ValueError, match="unknown field"):
        _episode(tmp_path, episode_edit=lambda ep: ep["beats"].append({"do": "tap", "who": "puchu", "at": 1, "speed": 2}))
    with pytest.raises(ValueError, match="no arms"):
        _episode(tmp_path, episode_edit=lambda ep: ep["beats"].append({"do": "point", "who": "puchu", "at": 1, "to": "arif"}))
