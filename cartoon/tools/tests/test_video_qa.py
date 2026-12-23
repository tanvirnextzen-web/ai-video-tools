"""video_qa.py on tiny synthetic videos made with ffmpeg."""
import subprocess, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "qa"))
import video_qa as qa  # noqa: E402


def make(path, src, secs):
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", f"{src}{':' if '=' in src else '='}size=1280x720:rate=24:duration={secs}",
                    "-pix_fmt", "yuv420p", "-c:v", "libx264", str(path)], check=True)


def test_moving_video_passes(tmp_path):
    v = tmp_path / "ok.mp4"
    make(v, "testsrc2", 2)
    fails, warns, stats = qa.check(str(v), duration=2)
    assert fails == [], fails
    assert stats["frames"] == 48


def test_black_and_wrong_size_fail(tmp_path):
    v = tmp_path / "black.mp4"
    make(v, "color=c=black", 1)
    fails, _, _ = qa.check(str(v), size=(1920, 1080))
    assert any("size" in f for f in fails)
    assert any("black" in f for f in fails)


def test_dwell_limit(tmp_path):
    v = tmp_path / "still.mp4"
    make(v, "color=c=gray", 5)
    fails, _, _ = qa.check(str(v), dwell=4)
    assert any(f.startswith("dwell") for f in fails)
