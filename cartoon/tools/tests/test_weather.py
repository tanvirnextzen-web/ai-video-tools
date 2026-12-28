"""tools/staging/weather.py: time of day and weather as data (mood / weather, one value or a timeline)."""
import importlib
import json
import sys
from pathlib import Path

import pytest

TOOLS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(TOOLS))
B = importlib.import_module("staging.build")
from staging.episode import build_episode  # noqa: E402
from staging.sets import load_set  # noqa: E402
from staging.weather import Sky  # noqa: E402

PILOT = TOOLS.parent / "demo-arif-puchu/pilot-akp"
SCRATCH = TOOLS.parents[1] / ".scratch/pytest-weather"


@pytest.fixture
def tmp_path(request):
    d = SCRATCH / request.node.name.replace("[", "_").replace("]", "")
    d.mkdir(parents=True, exist_ok=True)
    return d


def _scene(tmp_path, **sky):
    st = json.loads((PILOT / "pilot.staging.json").read_text(encoding="utf-8"))
    st.update(duration=10, shots=[{"at": 0, "type": "wide", "on": ["karim", "arif", "puchu"]}], **sky)
    scene, info = B.build(st, tmp_path / "t.scene.json")
    return scene, info


def _ids(scene):
    return {l["id"] for l in scene["layers"]}


def test_clear_day_adds_nothing(tmp_path):
    scene, _ = _scene(tmp_path)
    assert not [a for a in scene["script"] if a.get("preset") in ("rain", "leaves")]
    assert not [k for k in scene["tracks"] if k.startswith("lighting.")]
    assert set(scene.get("lighting", {})) == {"vignette"}          # the set's own, no empty passes
    assert "sun" in _ids(scene) and "night-sky" not in _ids(scene) and "grey-sky" not in _ids(scene)


def test_night_hides_sun_shows_moon(tmp_path):
    scene, _ = _scene(tmp_path, mood="night")
    assert "sun" not in _ids(scene) and "night-sky" in _ids(scene)
    assert scene["lighting"]["ambient"]["opacity"] >= 0.35


def test_rain_at_night_stays_dark(tmp_path):
    night, _ = _scene(tmp_path, mood="night")
    wet, info = _scene(tmp_path, mood="night", weather="rain")
    assert wet["lighting"]["ambient"]["opacity"] >= night["lighting"]["ambient"]["opacity"]
    assert [a for a in wet["script"] if a.get("preset") == "rain"]
    assert {"night-sky", "grey-sky"} <= _ids(wet)
    assert {a["file"] for a in info["ambience"]} == {"rain.wav", "crickets.wav"}


def test_timeline_changes_light_and_layers(tmp_path):
    scene, _ = _scene(tmp_path, mood=[{"at": 0, "mood": "afternoon"}, {"at": 4, "mood": "night", "over": 3}],
                      weather=[{"at": 0, "weather": "clear"}, {"at": 6, "weather": "rain", "over": 1}])
    amb = scene["tracks"]["lighting.ambient.opacity"]
    assert amb[0][1] < 0.1 and amb[-1][1] >= 0.35 and any(k[0] == 4 for k in amb) and any(k[0] == 7 for k in amb)
    sun = scene["tracks"]["layers.sun.opacity"]
    assert sun[0][1] == 1 and sun[-1][1] == 0
    rain = [a for a in scene["script"] if a.get("preset") == "rain"]
    assert len(rain) == 1 and rain[0]["at"] == 6 and rain[0]["duration"] == 4
    clouds = scene["tracks"]["layers.clouds.x"]               # the wind picks up with the rain
    assert (clouds[-1][1] - clouds[-2][1]) / (clouds[-1][0] - clouds[-2][0]) > (clouds[1][1] - clouds[0][1]) / clouds[1][0]


def test_storm_flashes_are_seeded(tmp_path):
    a, _ = _scene(tmp_path, weather="storm")
    b, _ = _scene(tmp_path, weather="storm")
    g = a["tracks"]["lighting.grade.opacity"]
    assert g == b["tracks"]["lighting.grade.opacity"]
    peaks = [k for k in g if k[1] >= 0.9]
    assert 1 <= len(peaks) <= 3                              # one every 3.5-6.5 s over 10 s
    assert all(x[0] < y[0] for x, y in zip(g, g[1:]))


def test_fog_and_wind(tmp_path):
    fog, _ = _scene(tmp_path, weather="fog")
    assert {"fog-far", "fog-near"} <= _ids(fog)
    far = next(l for l in fog["layers"] if l["id"] == "fog-far")
    assert -60 < far["z"] < -45                              # over the backdrop, behind the stall front
    windy, _ = _scene(tmp_path, weather="windy")
    assert [x for x in windy["script"] if x.get("preset") == "leaves"]


def test_unknown_sky_is_an_error(tmp_path):
    with pytest.raises(ValueError, match="weather 'snowstorm'"):
        _scene(tmp_path, weather="snowstorm")
    with pytest.raises(ValueError, match="mood 'dusk'"):
        _scene(tmp_path, mood=[{"at": 0, "mood": "dusk"}])


def test_episode_weather_by_line(tmp_path):
    ep = json.loads((PILOT / "pilot.episode.json").read_text(encoding="utf-8"))
    ep["voices"] = str(PILOT / ep["voices"])
    ep["staging"] = str(PILOT / "pilot.staging.json")
    ep["weather"] = [{"at": 0, "weather": "cloudy"}, {"at": {"line": "k2"}, "weather": "rain", "over": 1}]
    (tmp_path / "t.episode.json").write_text(json.dumps(ep, ensure_ascii=False), encoding="utf-8")
    scene, _ = build_episode(tmp_path / "t.episode.json", tmp_path / "t.scene.json")
    k2 = next(a["at"] for a in scene["script"] if a["action"] == "say" and a["text"] == next(
        l["text"] for l in ep["lines"] if l["id"] == "k2"))
    rain = next(a for a in scene["script"] if a.get("preset") == "rain")
    assert abs(rain["at"] - k2) < 0.01
    sfx = json.loads((tmp_path / "t.sfx.json").read_text(encoding="utf-8"))
    assert sfx["ambience"] and sfx["ambience"][0]["file"] == "rain.wav"


def test_sky_alone():
    sky = Sky(load_set("tea-stall-vector"), "evening", None)
    assert sky.static() and sky.lightning_times(20, 7) == []


def test_indoor_sets_keep_the_light_and_sound_but_not_the_rain():
    st = load_set("tea-stall-vector")
    out = Sky(st, "day", "storm")
    st.d["indoor"] = True
    try:
        inside = Sky(st, "day", "storm")
        assert out.particles(10) and inside.particles(10) == []          # no rain falls in a room
        assert inside.fog_layers(10) == ([], {}) and Sky(st, "day", "fog").fog_layers(10) == ([], {})
        assert inside.state("day", "storm") == out.state("day", "storm")  # the storm's light comes in
        assert inside.lightning_times(20, 7) == out.lightning_times(20, 7) != []
        assert [s["file"] for s in inside.sounds(10)] == ["rain.wav"]     # and its sound
    finally:
        st.d.pop("indoor")
