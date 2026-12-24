import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "layers"))
from bn_visemes import cues, tokens  # noqa: E402


def letters(text):
    return "".join(v for v, _ in tokens(text))


def test_vowel_signs_and_inherent_vowel():
    assert letters("আমার") == "DADH"        # আ, ম + া, র at the word's end: no vowel
    assert letters("মা") == "AD"
    assert letters("পুচু") == "AFBF"
    assert letters("কই") == "BEB"           # ক keeps its inherent vowel before ই (ko-i)


def test_punctuation_pauses():
    assert "X" in letters("আরে! আমার")
    assert letters("একটা গেল...").endswith("X")


def test_cues_cover_the_line_hold_two_frames_and_end_on_rest():
    c = cues("চিন্তা কইরো না। টান দিলেই আসে!", 2.6)
    assert c[0]["start"] == 0 and c[-1]["value"] == "X"
    assert abs(c[-2]["end"] - 2.6) < 0.1
    assert all(x["end"] - x["start"] >= 2 / 24 - 1e-6 for x in c)
    assert all(a["end"] <= b["start"] + 1e-6 for a, b in zip(c, c[1:]))


def test_intervals_keep_silence_closed():
    c = cues("আরে! আমার চামচ!", 2.0, intervals=[(0.0, 0.5), (0.9, 2.0)])
    gap = [x for x in c if x["start"] < 0.88 and x["end"] > 0.52]     # cues overlapping the silence
    assert gap and all(x["value"] == "X" for x in gap)


def test_energy_softens_and_closes_the_mouth():
    loud = cues("আমার", 0.6, energy=[(i / 100, 1.0) for i in range(61)])
    assert "D" in {x["value"] for x in loud}
    soft = cues("আমার", 0.6, energy=[(i / 100, 0.2) for i in range(61)])
    assert not {"C", "D", "E"} & {x["value"] for x in soft}
    silent = cues("আমার", 0.6, energy=[(i / 100, 0.0) for i in range(61)])
    assert {x["value"] for x in silent} == {"X"}
