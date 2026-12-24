"""rigkit's elbow switch helpers: bend buckets and the variant track from sampled angles."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "layers"))
import rigkit as rk  # noqa: E402


def test_elbow_bucket_rounds_to_step_and_is_off_near_rest():
    s = rk.ELBOW_STEP
    assert rk.elbow_bucket(0) == "off"
    assert rk.elbow_bucket(s / 2 - 0.01) == "off"
    assert rk.elbow_bucket(s) == f"d{s:03d}"
    assert rk.elbow_bucket(-s) == f"d{s:03d}"          # the left arm bends the other way, same drawing index
    assert rk.elbow_bucket(127.9) == f"d{round(127.9 / s) * s:03d}"


def test_bend_track_keys_only_changes():
    vals = [0, 0.5, 5, 9, 9.2, 30, 30, 2, 0]
    tr = rk.bend_track(vals, fps=24, step=8)
    assert [v for _, v in tr] == ["off", "d008", "d032", "off"]
    assert tr[0][0] == 0 and tr[1][0] == round(2 / 24, 4)


def test_signed_buckets_for_joints_that_bend_both_ways():
    assert rk.elbow_bucket(8, step=4, signed=True) == "p008"
    assert rk.elbow_bucket(-8, step=4, signed=True) == "m008"
    assert rk.elbow_bucket(1, step=4, signed=True) == "off"
    tr = rk.bend_track([0, 9, -9, 0], fps=24, step=4, signed=True)
    assert [v for _, v in tr] == ["off", "p008", "m008", "off"]
