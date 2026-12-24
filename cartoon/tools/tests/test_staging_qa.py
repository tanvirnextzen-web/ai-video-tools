import json
import pathlib
import sys

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "qa"))
import staging_qa  # noqa: E402


def _scene(tmp_path):
    p = tmp_path / "s.scene.json"
    p.write_text(json.dumps({"fps": 24, "width": 40, "height": 20, "actors": [{"id": "a"}, {"id": "b"}]}))
    return p


def _fake(monkeypatch, frames):
    monkeypatch.setattr(staging_qa, "masks", lambda scene, actor, work: frames[actor])


def test_clean_staging_passes(tmp_path, monkeypatch):
    a = np.zeros((3, 10, 20), bool); a[:, 4:9, 3:6] = True
    b = np.zeros((3, 10, 20), bool); b[:, 4:9, 12:15] = True
    _fake(monkeypatch, {"a": a, "b": b})
    fails, n = staging_qa.check(_scene(tmp_path), tmp_path)
    assert n == 3 and fails == []


def test_edge_crop_and_overlap_are_found_with_their_times(tmp_path, monkeypatch):
    a = np.zeros((3, 10, 20), bool); a[:, 4:9, 3:6] = True
    a[1, 4:9, 0:3] = True                      # frame 1: a touches the left edge
    b = np.zeros((3, 10, 20), bool); b[:, 4:9, 12:15] = True
    b[2, 4:9, 5:12] = True                     # frame 2: b's arm over a
    a[:, 9, 3:6] = True                        # the bottom edge: a framing cut, allowed
    _fake(monkeypatch, {"a": a, "b": b})
    fails, _ = staging_qa.check(_scene(tmp_path), tmp_path)
    assert any(f.startswith("edge crop: a") and "0.04-0.08" in f for f in fails), fails
    assert any(f.startswith("overlap: a and b") and "0.08-0.12" in f for f in fails), fails
    assert len(fails) == 2


def test_ranges_merge_consecutive_frames():
    assert staging_qa._ranges([0, 1, 2, 5, 6], 24) == [(0, 3 / 24), (5 / 24, 7 / 24)]
