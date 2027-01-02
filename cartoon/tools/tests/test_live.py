"""The para's life (staging/live.py): grass, water, birds, reveal; fewer of each on a slow machine."""
import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from staging import live  # noqa: E402
from staging.episode import build_episode  # noqa: E402
from staging.story import write_story  # noqa: E402

STORY = {"id": "ep990-live-test", "place": "uthan", "view": "front", "mood": "day", "weather": "clear",
         "canvas": "16:9", "cast": {"arif": "center-left", "puchu": "right"},
         "lines": ["arif>puchu: পুচু, দেখ, উঠানটা কী সুন্দর!", "puchu>arif: হ্যাঁ, ঘাসগুলো নাচছে!"]}


def _build(tmp_path, monkeypatch, level, **extra):
    monkeypatch.setenv("STAGING_LIVE", level)
    src = tmp_path / f"{level}.story.json"
    src.write_text(json.dumps(dict(STORY, **extra), ensure_ascii=False), encoding="utf-8")
    ep = write_story(src, out_dir=tmp_path / level)
    return build_episode(ep, tmp_path / level / "x.scene.json")


def test_levels_and_off(tmp_path, monkeypatch):
    if not (Path(live.__file__).parents[2] / "assets-library/para/plates/uthan-front").exists():
        pytest.skip("the uthan plates are not rendered on this machine")
    counts, sway = {}, {}
    for level in live.LEVELS:
        scene, info = _build(tmp_path, monkeypatch, level)
        ids = [l["id"] for l in scene["layers"]]
        counts[level] = sum(i.startswith("live-") and not i.startswith("live-grass") for i in ids)
        sway[level] = sum(k.startswith("layers.live-grass") and k.endswith(".rotation") for k in scene["tracks"])
        assert info["live"]["level"] == level
    # off: nothing moves; the tufts cut out of the plate are still drawn (or the plate has holes)
    assert counts["off"] == 0 and sway["off"] == 0
    assert counts["rich"] > counts["lite"] > 0 and sway["rich"] > sway["lite"] > 0


def test_reveal_off_has_no_grey(tmp_path, monkeypatch):
    if not (Path(live.__file__).parents[2] / "assets-library/para/plates/uthan-front").exists():
        pytest.skip("the uthan plates are not rendered on this machine")
    scene, _ = _build(tmp_path, monkeypatch, "lite", reveal=False)
    assert not any("reveal" in l["id"] for l in scene["layers"])
    scene, _ = _build(tmp_path, monkeypatch, "lite")
    assert any("reveal" in l["id"] for l in scene["layers"])


def test_unknown_level_is_an_error(monkeypatch):
    monkeypatch.setenv("STAGING_LIVE", "ultra")
    with pytest.raises(ValueError):
        live.level_of({})
