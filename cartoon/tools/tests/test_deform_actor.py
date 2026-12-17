"""Deform-rig actors (synfig/deform_actor.py) through synfig.generate.

Library/structure tests need the locked art (assets-library PNGs are
not in git); render test also needs SYNFIG_BIN.
"""
import copy
import json
import os
import shutil
import subprocess
import xml.dom.minidom
from pathlib import Path

import pytest
from PIL import Image

from synfig import deform_actor as da
from synfig.generate import Scene

CARTOON = Path(__file__).resolve().parents[2]
SCENE = CARTOON / "episodes" / "deform-test" / "scene.json"
SYNFIG = os.environ.get("SYNFIG_BIN") or shutil.which("synfig")

RIGS = da.load_rigs()
SOURCES = [da.ASSETS / d["source"] for c, r in RIGS.items()
           if not c.startswith("_") for d in r["drawings"].values()]
needs_art = pytest.mark.skipif(not all(p.exists() for p in SOURCES),
                               reason="locked art not on this machine")


def _spec():
    return json.loads(SCENE.read_text(encoding="utf-8"))


def test_keyed_hold_and_ease():
    keys = [[1, 0], [2, 10], [3, 10], [4, 0, "back"]]
    assert da.keyed(keys, 0) == 0 and da.keyed(keys, 2.5) == 10
    assert da.keyed(keys, 1.5) == pytest.approx(5)
    # ease_back overshoots past the target before settling
    assert min(da.keyed(keys, 3 + u / 20) for u in range(21)) < -0.1
    assert da.keyed(keys, 9) == 0


@needs_art
def test_rig_library_consistent():
    for char, rig in RIGS.items():
        if char.startswith("_"):
            continue
        assert rig["default"] in rig["drawings"]
        for key, d in rig["drawings"].items():
            w, h = Image.open(da.ASSETS / d["source"]).size
            assert 0 <= d["feet"][0] <= w and 0 <= d["feet"][1] <= h + 5
            for name, (parent, a, b, rad, tip) in d["bones"].items():
                assert parent is None or parent in d["bones"], (key, name)
                assert rad > 0 and tip > 0
            for bone in d.get("limits", {}):
                assert bone in d["bones"]
            for x0, y0, x1, y1 in d.get("blink_eyes", []):
                assert 0 <= x0 < x1 <= w and 0 <= y0 < y1 <= h


@needs_art
def test_bone_capsules_cover_all_art():
    """Pixels outside every bone capsule are dropped by Synfig."""
    for char, rig in RIGS.items():
        if char.startswith("_"):
            continue
        for key, d in rig["drawings"].items():
            art, _sil = da.ensure_drawing(char, key)
            im = Image.open(art)
            a = im.getchannel("A").resize((im.width // 4, im.height // 4))
            caps = list(d["bones"].values())
            missed = 0
            for y in range(a.height):
                for x in range(a.width):
                    if a.getpixel((x, y)) < 128:
                        continue
                    px, py = x * 4 + 2, y * 4 + 2
                    if not any(_in_capsule(px, py, c) for c in caps):
                        missed += 1
            assert missed == 0, (char, key, missed)


def _in_capsule(px, py, cap):
    _p, (ax, ay), (bx, by), r0, r1 = cap
    vx, vy = bx - ax, by - ay
    t = max(0.0, min(1.0, ((px - ax) * vx + (py - ay) * vy)
                     / (vx * vx + vy * vy or 1)))
    r = r0 + (r1 - r0) * t
    return (px - ax - vx * t) ** 2 + (py - ay - vy * t) ** 2 <= r * r


@needs_art
def test_scene_sif_structure():
    sif = Scene(_spec()).to_sif(step=0.25)
    xml.dom.minidom.parseString(sif)
    # per actor: drawing switch + ground cast-shadow switch
    assert sif.count('type="switch"') == 4
    # every used drawing contributes rest+pose bones
    want = 0
    for a in _spec()["actors"]:
        used = {k for _t, k in a["poses"]}
        want += sum(2 * len(RIGS[a["char"]]["drawings"][k]["bones"])
                    for k in used)
    import re
    assert len(re.findall(r'<bone type="bone_object" guid="[0-9A-F]+"><name>', sif)) == want
    assert "happy" in sif and "confused" in sif and "angry" in sif


@needs_art
def test_limits_clamp_arm():
    spec = _spec()
    arif = spec["actors"][0]
    arif["bone_keys"]["armR"] = [[0, 40], [8, 40]]
    actor = da.DeformActor(Scene(spec), arif, 0)
    lo, hi = RIGS["arif"]["drawings"]["front"]["limits"]["armR"]
    assert actor.bone_delta("front", "armR", 3.0) <= hi


@needs_art
def test_mirror_flips_cast_shadow():
    spec = _spec()
    plain = Scene(copy.deepcopy(spec)).to_sif(step=1.0)
    spec["actors"][1]["mirror"] = True
    mirrored = Scene(spec).to_sif(step=1.0)
    assert 'desc="front-silrot"' in plain
    assert plain.count('<angle value="-68"/>') != \
        mirrored.count('<angle value="-68"/>')


@needs_art
@pytest.mark.skipif(not SYNFIG, reason="no synfig CLI")
def test_render_actors_visible_no_holes(tmp_path):
    spec = _spec()
    spec.pop("background")
    spec["duration"] = 1
    sif = tmp_path / "s.sif"
    sif.write_text(Scene(spec).to_sif(), encoding="utf-8")
    subprocess.run([SYNFIG, str(sif), "-t", "png", "--time", "0.5s",
                    "-o", str(tmp_path / "o.png")], check=True,
                   capture_output=True)
    a = Image.open(tmp_path / "o.png").convert("RGBA").getchannel("A")
    assert a.getpixel((20, 20)) == 0            # transparent outside
    # Arif chest and Puchu chest are solid (no deform holes)
    assert a.getpixel((500, 420)) > 240
    assert a.getpixel((790, 560)) > 240


# ---------------- episode format (full engine) ----------------
from synfig import deform_motions as dm  # noqa: E402


def _episode_spec(**over):
    spec = {
        "name": "deform-episode-test", "width": 1280, "height": 720,
        "fps": 24, "duration": 6, "timeline": "baked-v16",
        "actors": [
            {"char": "arif", "rig": "deform", "x": 420, "y": 650,
             "height": 460, "z": 1, "look_target": {"actor": 1},
             "segments": [
                 {"motion": "talk", "start": 0, "end": 2},
                 {"motion": "walk", "start": 2, "end": 4,
                  "dx_from": 0, "dx_to": 0.3},
                 {"motion": "angry", "start": 4, "end": 6,
                  "dx_from": 0.3, "dx_to": 0.3}],
             "face": [{"expr": "talk", "start": 0.2, "end": 1.8},
                      {"expr": "angry", "start": 4.2, "end": 5.8},
                      {"expr": "blink", "start": 3.0, "end": 3.16}],
             "speaking": [[0.2, 1.8]]},
            {"char": "puchu", "rig": "deform", "x": 900, "y": 655,
             "height": 280, "z": 0, "look_target": {"actor": 0},
             "segments": [
                 {"motion": "idle", "start": 0, "end": 1},
                 {"motion": "run", "start": 1, "end": 3,
                  "dx_from": 0, "dx_to": -0.6},
                 {"motion": "jump", "start": 3, "end": 4.5,
                  "dx_from": -0.6, "dx_to": -0.6},
                 {"motion": "sleep", "start": 4.5, "end": 6,
                  "dx_from": -0.6, "dx_to": -0.6}]}],
        "props": [{"file": "assets-library/props/prop-red-ball.png",
                   "desc": "ball", "x": 600, "y": 640, "w": 40, "h": 40,
                   "z": 5, "attach": {"actor": 0, "joint": "handR",
                                      "dx": 0, "dy": 0}}],
    }
    spec.update(over)
    return spec


def test_motion_library_complete():
    import math
    motions = json.loads((CARTOON / "synfig" / "motions.json")
                         .read_text(encoding="utf-8"))["motions"]
    # every cut-part motion exists here; deform-only extras allowed
    # (catch, hold_stone)
    assert set(motions) <= set(dm.NAMES) and len(dm.NAMES) >= 30
    for name in dm.NAMES:
        for i in range(11):
            c = dm.channels(name, i / 10, i * 0.3, 3.0, {"intensity": 0.9})
            for k in ("dy", "rot", "sx", "sy", "shake"):
                assert math.isfinite(c[k]), (name, k)
            assert all(math.isfinite(v) for v in c["bones"].values())
            assert abs(c["rot"]) <= 90 and -0.4 <= c["dy"] <= 0.05


@needs_art
def test_every_cast_drawing_rigged():
    cast = RIGS["_cast"]
    for char, ce in cast.items():
        if char.startswith("_"):
            continue
        dr = RIGS[char]["drawings"]
        for key in list(ce.get("views", {})) + ce.get("expressions", []):
            src = CARTOON / "assets-library" / dar.drawing_source(char, key, ce)
            if not src.exists():
                continue        # art not synced to this machine
            assert key in dr, (char, key)
            d = dr[key]
            assert {"body", "head"} <= set(d["bones"]), (char, key)
            assert d["art_h"] > 50 and "joints" in d
        for cyc, frames in RIGS[char].get("cycles", {}).items():
            assert all(f in dr and dr[f].get("faces") for f in frames)
        assert dr["front"].get("blink_eyes"), char   # every front blinks


@needs_art
def test_episode_scene_engine():
    from synfig.deform_actor import DeformTimeline
    sc = Scene(_episode_spec())
    sif = sc.to_sif()
    xml.dom.minidom.parseString(sif)
    tl = sc.baked
    assert isinstance(tl, DeformTimeline) and not tl.errors
    j = tl.to_json()
    assert len(j["frames"]) == 6 * 24 + 1
    arif = [f["actors"][0] for f in j["frames"]]
    puchu = [f["actors"][1] for f in j["frames"]]
    # lip-sync: visemes while speaking, none after, mouthless art used
    talk = [a["mouth"] for a in arif[6:42]]
    assert all(talk) and len(set(talk)) >= 3
    # listener: closed mouth "A" on the mouthless art, never a flap
    assert all(a["mouth"] == "A" for a in arif[48:])
    assert "front-mouthless" in sif and "front-mouth-" in sif
    # angry face track swaps to the angry drawing (held >= MIN_HOLD)
    assert {a["drawing"] for a in arif[105:135]} == {"angry"}
    # walking right: Arif's walk-cycle drawings, or his right side view
    # where the cycle art is not on this machine; faces the travel way
    R = da.load_rigs()
    flip = {"left": "right", "right": "left"}

    def facing(rig, a):
        f = R[rig]["drawings"][a["drawing"]]["faces"]
        return flip[f] if a["mirror"] else f
    walk = set(R["arif"]["cycles"].get("walk", [])) or {"right"}
    assert {a["drawing"] for a in arif[50:95]} <= walk
    assert {facing("arif", a) for a in arif[50:95]} == {"right"}
    assert arif[95]["dx"] > 0.2
    # running left: Puchu's run cycle frames (or side view), facing left
    run = {a["drawing"] for a in puchu[30:70]}
    if R["puchu"]["cycles"].get("run"):
        assert len(run) >= 2 and run <= set(R["puchu"]["cycles"]["run"])
    assert {facing("puchu", a) for a in puchu[30:70]} == {"left"}
    # jump lifts off the ground; contact shadow stays on the ground
    assert min(a["dy"] for a in puchu[72:108]) < -0.1
    # sleep holds the eyes shut
    assert all(a["blink"] == 2 for a in puchu[115:])
    # blink from the face track: half, shut, shut, half
    assert [a["blink"] for a in arif[72:76]] == [1, 2, 2, 1]
    # attached ball follows Arif's hand through talk, walk and angry
    balls = [f["props"][0] for f in j["frames"]]
    hand = [a["joints"]["handR"] for a in arif]
    for ti in (10, 50, 70, 90, 120):
        assert abs(balls[ti]["x"] - hand[ti][0]) < 0.6
        assert abs(balls[ti]["y"] - hand[ti][1]) < 0.6
    assert balls[90]["x"] - balls[50]["x"] > 80
    assert all(b["state"] == "attached" for b in balls)


@needs_art
def test_mixed_cut_part_and_deform():
    spec = _episode_spec(timeline=None, props=[])
    spec["actors"][0] = {"char": "arif", "x": 420, "y": 650,
                         "height": 460, "z": 1, "parts": "v2",
                         "segments": [{"motion": "wave", "start": 0,
                                       "end": 6}]}
    spec["props"] = [{"file": "assets-library/props/prop-red-ball.png",
                      "x": 0, "y": 0, "w": 30, "attach": {
                          "actor": 1, "joint": "pawR"}},
                     {"file": "assets-library/props/prop-red-ball.png",
                      "x": 0, "y": 0, "w": 30, "attach": {
                          "actor": 0, "joint": "handR"}}]
    sc = Scene(spec)
    sif = sc.to_sif(step=0.5)
    xml.dom.minidom.parseString(sif)
    assert "arif-torso" in sif and "puchu-pose" in sif
    p = sc.baked.frames[3]["props"]
    assert p[0][3] == 1.0 and p[1][3] == 1.0


@needs_art
def test_vertical_and_every_character():
    chars = [c for c in RIGS if not c.startswith("_")]
    actors = [{"char": c, "rig": "deform", "x": 100 + 100 * i, "y": 1700,
               "height": 420, "segments": [{"motion": "talk", "start": 0,
                                            "end": 2}],
               "speaking": [[0.2, 1.8]]} for i, c in enumerate(chars)]
    sc = Scene({"width": 1080, "height": 1920, "fps": 24, "duration": 2,
                "actors": actors})
    sif = sc.to_sif(step=0.5)
    xml.dom.minidom.parseString(sif)
    assert 'width="1080" height="1920"' in sif
    assert len(chars) >= 9


@needs_art
@pytest.mark.skipif(not SYNFIG, reason="no synfig CLI")
def test_render_episode_frame(tmp_path):
    """One real frame mid-line: lip-sync art + bones accepted by Synfig."""
    spec = _episode_spec(duration=2)
    spec["actors"][0]["segments"] = [{"motion": "talk", "start": 0,
                                      "end": 2}]
    spec["actors"][1]["segments"] = [{"motion": "idle", "start": 0,
                                      "end": 2}]
    spec["props"] = []
    sif = tmp_path / "e.sif"
    sif.write_text(Scene(spec).to_sif(), encoding="utf-8")
    r = subprocess.run([SYNFIG, str(sif), "-t", "png", "--time", "1s",
                        "-o", str(tmp_path / "o.png")],
                       capture_output=True, text=True)
    assert r.returncode == 0, r.stderr[-2000:]
    a = Image.open(tmp_path / "o.png").convert("RGBA").getchannel("A")
    assert a.getpixel((20, 20)) == 0
    assert a.getpixel((420, 450)) > 240        # Arif's shirt
    assert a.getpixel((900, 560)) > 240        # Puchu's chest


@needs_art
def test_scene_level_rig_default():
    spec = _episode_spec(rig="deform", props=[])
    for a in spec["actors"]:
        a.pop("rig")
    spec["actors"].append({"char": "arif", "rig": "cut", "x": 200,
                           "y": 650, "height": 400, "parts": "v2",
                           "segments": [{"motion": "idle", "start": 0,
                                         "end": 6}]})
    sc = Scene(spec)
    assert [a["rig"] for a in sc.spec["actors"]] == ["deform", "deform",
                                                     "cut"]
    assert all("rig" not in a for a in spec["actors"][:2])  # input intact
    sif = sc.to_sif(step=0.5)
    assert "puchu-pose" in sif and "arif-pose" in sif
    assert "arif-torso" in sif                   # the cut-part Arif


# ---------------- v38 regressions ----------------
from synfig import deform_autorig as dar  # noqa: E402


@needs_art
def test_pose_swaps_are_hard_cuts_not_crossfades():
    """v38 crossfade showed two drawings at once (ghost) and the old
    drawing with the new one's stretch + no mouth overlay (flash)."""
    sif = Scene(_spec()).to_sif(step=0.25)
    for a in _spec()["actors"]:
        assert f'desc="{a["char"]}-pose"' in sif     # one switch per actor


def test_missing_art_drops_only_that_drawing(tmp_path):
    hand = json.loads((CARTOON / "assets-library" / "rigs"
                       / "deform-rigs.json").read_text(encoding="utf-8"))
    hand = {"_cast": {}, "puchu": hand["puchu"]}
    hand["puchu"]["drawings"]["ghost"] = dict(
        hand["puchu"]["drawings"]["front"], source="nowhere/missing.png")
    hand["puchu"]["cycles"] = {"run": ["front", "ghost"]}
    with pytest.warns(UserWarning, match="missing art"):
        lib = dar.library(hand, CARTOON / "assets-library",
                          tmp_path / "cache.json")
    assert "ghost" not in lib["puchu"]["drawings"]
    assert "front" in lib["puchu"]["drawings"]
    assert "run" not in lib["puchu"]["cycles"]   # <2 frames left


def test_cover_art_grows_thin_capsule():
    im = Image.new("RGBA", (120, 120), (0, 0, 0, 0))
    for y in range(10, 110):
        for x in range(30, 90):
            im.putpixel((x, y), (200, 80, 40, 255))
    thin = {"body": [None, [60, 110], [60, 10], 8, 8]}
    fixed, missed = dar.cover_art(im, thin)
    assert missed > 0 and fixed["body"][3] >= 30 and fixed["body"][4] >= 30
    again, missed2 = dar.cover_art(im, fixed)
    assert missed2 == 0 and again == fixed


@needs_art
def test_mouth_slots_only_on_front_drawings():
    for char, rig in RIGS.items():
        if char.startswith("_"):
            continue
        for key, d in rig["drawings"].items():
            if d.get("mouth"):
                assert d.get("faces", "front") == "front", (char, key)
                assert d.get("view", "front") not in (
                    "left", "right", "back"), (char, key)


@needs_art
def test_arif_front_arms_stay_on_shirt():
    """Front arms lie on the shirt: >6 deg stretches it (v38 hem pull)."""
    lim = RIGS["arif"]["drawings"]["front"]["limits"]
    for bone in ("armL", "armR", "foreL", "foreR"):
        assert max(abs(v) for v in lim[bone]) <= 6, bone


def test_speaking_overlap_validator():
    from synfig.timeline import validate_speaking_overlap
    ok = [{"char": "arif", "speaking": [[0, 2]]},
          {"char": "puchu", "speaking": [[2, 4]]}]
    assert validate_speaking_overlap(ok) == []
    bad = [{"char": "arif", "speaking": [[0, 3]]},
           {"char": "puchu", "speaking": [[2, 4]]}]
    errs = validate_speaking_overlap(bad)
    assert len(errs) == 1 and "overlap" in errs[0]


def test_framing_validator():
    from synfig.timeline import validate_framing
    ok = [(0.0, "arif", 100, 100, 300, 650),      # fully inside
          (1.0, "arif", -400, 100, -10, 650)]     # fully outside
    assert validate_framing(ok, 1280, 720) == []
    shoe_cut = [(39.5, "arif", 100, 300, 400, 725)]   # feet below frame
    errs = validate_framing(shoe_cut, 1280, 720)
    assert len(errs) == 1 and "half-cut" in errs[0]
    half = [(2.0, "puchu", 1200, 100, 1400, 600)]     # half in right edge
    assert len(validate_framing(half, 1280, 720)) == 1


def test_camera_crop_validator():
    """fc32 regression: wide framing passed but the fall-beat crop
    (864x486 at 128,180) half-cut Puchu (box to x=1078 > crop right
    992). fc39 fall crop 960x540 at 278,150 contains both actors."""
    import re
    from pathlib import Path
    from synfig.timeline import validate_camera_crops
    fall = [(40.0, "arif", 437, 193, 757, 644),
            (40.0, "puchu", 892, 348, 1078, 646)]
    old = [(1280, 720, 0, 0)] * 13 + [(864, 486, 128, 180)]
    errs = validate_camera_crops(fall, old)
    assert len(errs) == 2 and any("puchu" in e for e in errs)
    fc = Path(__file__).resolve().parents[2] / \
        "episodes/pilot-synfig/fc39.txt"
    crops = [(int(w), int(h), int(x), int(y)) for w, h, x, y in
             re.findall(r"crop=(\d+):(\d+):(\d+):(\d+)",
                        fc.read_text())]
    assert len(crops) == 20
    assert validate_camera_crops(fall, crops) == []
    run = [(10.0, "arif", 307, 166, 783, 651),
           (10.0, "puchu", 601, 313, 1231, 643)]
    assert validate_camera_crops(run, crops) == []


@needs_art
def test_v39_locked_fall_and_s5_run():
    """Fall drawing = Tanvir-locked S3 art (not code-made candidate);
    Arif run cycle = locked S5 stride frames."""
    if not (CARTOON / "assets-library" / "expressions"
            / "arif-fall.png").exists():
        pytest.skip("v39 locked S3/S5 art not synced to this machine")
    assert RIGS["arif"]["drawings"]["fall"]["source"] == \
        "expressions/arif-fall.png"
    assert RIGS["arif"]["cycles"]["run"] == \
        [f"walk-s5-{i}" for i in range(1, 9)]
    assert RIGS["puchu"]["cycles"]["run"] == \
        [f"run-s5-{i}" for i in range(1, 5)]


def test_v40_fall_inbetweens_and_mouth_lead():
    """Gemini v39: fall needs anticipation/impact/get-up in-betweens;
    speaking starts after a lead-in (closed mouth at beat start)."""
    import json
    from pathlib import Path
    from synfig import deform_motions
    ant = deform_motions.channels("fall", 0.1, 0.3, 3.0,
                                  {"dir": -1, "duration": 2.15})
    imp = deform_motions.channels("fall", 0.37, 1.12, 3.0,  # v42 impact 0.90s + squash pulse
                                  {"dir": -1, "duration": 2.15})
    up = deform_motions.channels("fall", 0.85, 2.55, 3.0,
                                 {"dir": -1, "duration": 2.15})
    assert ant["sy"] < 0.92            # knee-bend anticipation crouch
    assert imp["sy"] < ant["sy"]       # impact squash deeper
    assert abs(up["rot"]) < abs(imp["rot"])  # rising back upright
    scene = json.loads((Path(__file__).resolve().parents[2] /
                        "episodes/pilot-synfig/pilot-v40.scene.json")
                       .read_text())
    for a in scene["actors"]:
        for s, _e in a["speaking"]:
            assert s % 3 >= 0.35 or s == 42.6, (a["char"], s)
    # jar + ball present from frame 0: no edge pop-in
    for desc in ("biscuit-jar", "red-ball"):
        prop = next(p for p in scene["props"] if p["desc"] == desc)
        assert prop["visible"][0] == 0.0
        assert prop["lifecycle"][0] == [0, "resting"]


def test_v40_hold_stone_inside_shirt_limits():
    from synfig import deform_motions
    for tin in (0.5, 1.5, 2.5):
        c = deform_motions.channels("hold_stone", tin / 3, tin, 3.0, {})
        for bone in ("armL", "armR", "foreL", "foreR"):
            assert abs(c["bones"][bone]) <= 6.5, (tin, bone)


def test_v40_run_contact_and_spawn_at_start():
    from synfig import deform_motions
    from synfig.timeline import validate_prop_spawn
    lifts = [deform_motions.channels("run", t / 3.34, t, 3.34,
                                     {"freq": 3.0})["dy"]
             for t in [i / 24 for i in range(80)]]
    assert min(lifts) > -0.04          # was -0.052: floating read
    prop = {"desc": "red-ball", "w": 64, "h": 64}
    frames = [(700, 648, 1, 1.0, 0, "resting")] * 10
    assert validate_prop_spawn(prop, frames, 1280, 720) == []
    pop = [(700, 648, 1, 0.0, 0, "hidden"),
           (700, 648, 1, 1.0, 0, "trajectory")]
    assert validate_prop_spawn(prop, pop, 1280, 720)  # still caught


# ---------------- v40 mouth regressions ----------------
@needs_art
def test_lip_sync_only_on_verified_face_slots():
    """v40: a guessed slot on Arif's facepalm drawing put a laughing
    mouth on the hand covering his face."""
    anchors = json.loads((CARTOON / "assets-library" / "mouths"
                          / "anchors.json").read_text(encoding="utf-8"))
    for char, rig in RIGS.items():
        if char.startswith("_"):
            continue
        front = (anchors["characters"].get(rig.get("mouths") or "")
                 or {}).get("front_png")
        for key, d in rig["drawings"].items():
            if d.get("mouth"):
                assert d["source"] == front or d.get("mouth_verified"), \
                    (char, key)
    assert not RIGS["arif"]["drawings"]["confused"].get("mouth")


@needs_art
def test_visemes_keep_upper_lip_fixed():
    """One scale per set, every shape's top edge on the closed mouth's
    lip line, centred on the slot x (jaw drops, lip never jumps)."""
    for char in ("arif", "puchu"):
        rig = RIGS[char]
        mo = rig["drawings"]["front"]["mouth"]
        boxes = da.viseme_boxes(rig, mo)
        assert set("ABCDE") <= set(boxes)
        tops, centres, scales = set(), set(), set()
        for shape, (vp, (x0, y0), (x1, y1)) in boxes.items():
            w, h, (bx0, by0, bx1, by1) = da._alpha_box(vp)
            s = (x1 - x0) / w
            scales.add(round(s, 6))
            tops.add(round(y0 + by0 * s, 3))
            centres.add(round(x0 + (bx0 + bx1) / 2 * s, 3))
        assert len(scales) == 1 and len(tops) == 1 and len(centres) == 1
        # closed mouth A: alpha width = base set's closed-mouth width at
        # slot scale, top on the base lip line, centred on the base
        # closed mouth's centre. (With a tight-cropped S2 kit present
        # the PNG box is narrower than the slot canvas width mo["w"].)
        base = next(CARTOON / "assets-library" / "mouths"
                    / f"{rig['mouths']}-{sh}.png"
                    for sh in ("A", "X")
                    if (CARTOON / "assets-library" / "mouths"
                        / f"{rig['mouths']}-{sh}.png").exists())
        cw, ch, (bx0, by0, bx1, _by1) = da._alpha_box(base)
        s0 = mo["w"] / cw
        lip_y = mo["y"] - ch * s0 / 2 + by0 * s0
        cx = mo["x"] - cw * s0 / 2 + (bx0 + bx1) / 2 * s0
        vp, (ax0, ay0), (ax1, _ay1) = boxes["A"]
        w, _h, (abx0, aby0, abx1, _aby1) = da._alpha_box(vp)
        s = (ax1 - ax0) / w
        assert abs((abx1 - abx0) * s - (bx1 - bx0) * s0) < 1e-6
        assert abs(ay0 + aby0 * s - lip_y) < 1e-6
        assert abs(ax0 + (abx0 + abx1) / 2 * s - cx) < 1e-6


def test_visemes_tight_cropped_set(tmp_path, monkeypatch):
    """A locked S2 kit cut out tight per shape (different PNG sizes)
    lands at the same lip line and the base set's closed-mouth width."""
    from PIL import ImageDraw
    m = tmp_path / "mouths"
    m.mkdir()

    def sprite(path, size, box):
        im = Image.new("RGBA", size, (0, 0, 0, 0))
        ImageDraw.Draw(im).rectangle(box, fill=(150, 30, 30, 255))
        im.save(path)
    # base set: 200x100 canvases, closed mouth A at y 60..70, x 50..150
    sprite(m / "cat-A.png", (200, 100), (50, 60, 149, 69))
    sprite(m / "cat-D.png", (200, 100), (40, 10, 159, 99))
    # S2 kit: tight crops of different sizes
    sprite(m / "cat-s2-A.png", (50, 6), (0, 0, 49, 5))
    sprite(m / "cat-s2-D.png", (60, 40), (0, 0, 59, 39))
    monkeypatch.setattr(da, "ASSETS", tmp_path)
    rig = {"mouths": "cat", "mouth_set": "cat-s2"}
    mo = {"x": 300.0, "y": 400.0, "w": 100.0}    # canvas 200 -> scale 0.5
    boxes = da.viseme_boxes(rig, mo)
    lip = 400 - 100 * 0.5 / 2 + 60 * 0.5          # base A top on the face
    for shape in ("A", "D"):
        vp, (x0, y0), (x1, y1) = boxes[shape]
        assert vp.name.startswith("cat-s2-")
        assert abs(y0 - lip) < 1e-6
        assert abs((x0 + x1) / 2 - 300) < 1e-6
    _vp, (x0, _), (x1, _) = boxes["A"]
    assert abs((x1 - x0) - 50) < 1e-6               # base A width 100*0.5
    _vp, (x0, y0), (x1, y1) = boxes["D"]
    assert abs((x1 - x0) - 60) < 1e-6 and y1 - y0 == pytest.approx(40)


# ---------------- v40 stone regressions (catch / hold / release) -------
def test_grip_overlay_only_while_held():
    from synfig.timeline import is_grip, validate_lifecycle
    fingers = {"desc": "stone-fingers", "attach": {"from": 1, "to": 2},
               "file": "assets-library/props/prop-stone-fingers.png"}
    assert is_grip(fingers)
    assert not is_grip({"desc": "stone", "attach": {"from": 1, "to": 2}})
    assert not is_grip(dict(fingers, grip=False))
    # a grip may be put away on release (attached -> hidden is legal)
    fingers["lifecycle"] = [[0, "hidden"], [1, "attached"], [2, "hidden"]]
    assert validate_lifecycle(fingers, 3) == []
    # baked: visible while attached, gone the frame after the release
    spec = _episode_spec(duration=3)
    spec["props"] = [dict(fingers, x=600, y=640, w=40, h=40, z=6,
                          path=[[1, 900, 300], [2, 900, 300], [3, 1100, 640]],
                          attach={"actor": 0, "joint": "handR",
                                  "from": 1, "to": 2},
                          file="assets-library/props/prop-red-ball.png")]
    sc = Scene(spec)
    sc.to_sif()
    am = [f["props"][0][3] for f in sc.baked.frames]
    assert all(a == 1.0 for a in am[24:48]) and not any(am[48:])


def test_handoff_blends_path_onto_hand():
    """v40 17.55/21.55s: path aimed 190px off the hand = jump on catch
    and release. The engine eases the path onto/off the real hand."""
    spec = _episode_spec(duration=4)
    spec["props"] = [{"file": "assets-library/props/prop-stone.png",
                      "desc": "stone", "x": 0, "y": 0, "w": 60, "h": 45,
                      "z": 5, "parabolic": True, "visible": [0.5, 4],
                      "lifecycle": [[0, "hidden"], [0.5, "trajectory"],
                                    [1.5, "attached"], [2.5, "trajectory"],
                                    [3.5, "resting"]],
                      "path": [[0.5, -40, 500], [1.5, 560, 420],
                               [2.5, 560, 420], [3.5, 760, 640]],
                      "attach": {"actor": 0, "joint": "handR",
                                 "from": 1.5, "to": 2.5}}]
    spec["actors"][0]["segments"] = [
        {"motion": "catch", "start": 0, "end": 2.1},
        {"motion": "throw", "start": 2.1, "end": 4}]
    sc = Scene(spec)
    sc.to_sif()
    tl = sc.baked
    assert not tl.errors, tl.errors
    fp = [f["props"][0] for f in tl.frames]
    steps = [((b[0] - a[0]) ** 2 + (b[1] - a[1]) ** 2) ** 0.5
             for a, b in zip(fp[13:], fp[14:]) if a[3] and b[3]]
    assert max(steps) < 34
    from synfig.timeline import validate_handoff
    jump = [(1000, 200, 1, 1, 0, "trajectory"), (500, 450, 1, 1, 0, "attached")]
    assert validate_handoff({"desc": "s", "attach": {"from": 0}}, jump)


def test_slide_and_release_validators():
    from synfig.timeline import validate_prop_slide, validate_release_gesture
    glide = [(x * 20.0, 644, 1, 1.0, 0, "trajectory") for x in range(12)]
    prop = {"desc": "stone", "w": 108}
    assert validate_prop_slide(prop, glide)          # v40 16.0-16.45s
    assert validate_prop_slide(dict(prop, roll=True), glide) == []
    turning = [(x * 20.0, 644, 1, 1.0, x * 12.0, "trajectory")
               for x in range(12)]
    assert validate_prop_slide(prop, turning) == []
    actors = [{"char": "arif", "segments": [
        {"motion": "hold_stone", "start": 18, "end": 21},
        {"motion": "hold_stone", "start": 21, "end": 24}]}]
    held = {"desc": "stone", "attach": {"actor": 0, "from": 17.55,
                                        "to": 21.55}}
    assert validate_release_gesture(held, actors, 60)   # v40 21.55s
    actors[0]["segments"][1] = {"motion": "throw", "start": 21.1, "end": 24}
    assert validate_release_gesture(held, actors, 60) == []


def test_roll_turns_by_ground_distance():
    spec = _episode_spec(duration=3)
    spec["props"] = [{"file": "assets-library/props/prop-stone.png",
                      "desc": "stone", "x": 0, "y": 0, "w": 60, "h": 60,
                      "z": 5, "roll": True, "arc_min": 0,
                      "visible": [0.0, 3],
                      "lifecycle": [[0, "trajectory"], [2, "resting"]],
                      "path": [[0, 200, 640], [2, 200 + 30 * 3.14159, 640]]}]
    sc = Scene(spec)
    sc.to_sif()
    ang = [f["props"][0][4] for f in sc.baked.frames]
    assert abs(ang[48] - 180.0) < 12 and ang[48] > 0   # half turn, clockwise
    assert abs(ang[-1] - ang[48]) < 1e-6               # resting: no spin


def test_v40_stone_beat_scene_clean():
    from synfig.timeline import is_grip
    spec = json.loads((CARTOON / "episodes" / "pilot-synfig" /
                       "pilot-v40.scene.json").read_text(encoding="utf-8"))
    props = {p["desc"]: p for p in spec["props"]}
    assert props["stone"]["roll"] and is_grip(props["stone-fingers"])
    assert props["stone-fingers"]["visible"][1] == \
        props["stone-fingers"]["attach"]["to"]
    arif = spec["actors"][0]["segments"]
    assert any(g["motion"] == "throw" and 20.95 <= g["start"] <= 21.45
               for g in arif)


# ---------------- cat mouth kit (v40: "biral er mouth bosei na") -------
def _kit_tool():
    import importlib.util
    spec = importlib.util.spec_from_file_location(
        "make_cat_mouth_kit", CARTOON / "tools" / "make-cat-mouth-kit.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


@pytest.mark.skipif(not (da.ASSETS / "characters" / "puchu-front.png")
                    .exists(), reason="locked Puchu art not on this machine")
def test_cat_mouth_kit_keeps_nose_and_omega(tmp_path):
    import numpy as np
    kit = _kit_tool()
    src = da.ASSETS / "characters" / "puchu-front.png"
    kit.main(src, tmp_path, 116, 236, 186, 290, 150)
    art = np.array(Image.open(src).convert("RGBA")).astype(int)
    ml = np.array(Image.open(tmp_path / "mouthless.png")).astype(int)
    lum = lambda a, x, y: a[y, x, :3].sum()  # noqa: E731
    # ω line and philtrum stay ink; the nose is untouched
    for x, y in ((140, 247), (160, 246), (150, 236), (175, 250)):
        assert lum(ml, x, y) < 330, (x, y)
    assert (ml[205:232] == art[205:232]).all()
    # the open mouth is gone, refilled light (muzzle, not orange fur)
    for x, y in ((150, 250), (150, 266), (140, 270)):
        assert lum(ml, x, y) > 640 and ml[y, x, 2] > 190, (x, y)
    # D = the locked mouth itself; every shape hangs from the ω line
    d = np.array(Image.open(tmp_path / "D.png")).astype(int)
    on = d[..., 3] == 255
    assert on.sum() > 800 and (d[on][:, :3] == art[on][:, :3]).all()
    for s in "BCE":
        o = np.array(Image.open(tmp_path / f"{s}.png"))[..., 3]
        assert o.shape == art.shape[:2]
        cols = np.nonzero(o.max(0) > 128)[0]
        for x in cols[3:-3]:
            top = np.nonzero(o[:, x] > 128)[0].min()
            assert lum(art, x, top - 2) < 330 or lum(art, x, top - 1) < 330
    b = (np.array(Image.open(tmp_path / "B.png"))[..., 3] > 128).sum()
    assert b < on.sum() * 0.6            # B is a slight opening


def test_kit_shape_mapping_and_source_guard(tmp_path, monkeypatch):
    for s in "BCDE":
        Image.new("RGBA", (4, 4)).save(tmp_path / f"{s}.png")
    assert da.kit_shape(tmp_path, "A") is None       # closed = ω only
    assert da.kit_shape(tmp_path, "X") is None
    assert da.kit_shape(tmp_path, "F").name == "E.png"
    assert da.kit_shape(tmp_path, "H").name == "C.png"
    Image.new("RGBA", (4, 4)).save(tmp_path / "mouthless.png")
    (tmp_path / "kit.json").write_text(json.dumps(
        {"source": "assets-library/characters/someone-else.png"}))
    rigs = copy.deepcopy(da.load_rigs())
    rigs["puchu"]["drawings"]["front"]["mouth_kit"] = str(tmp_path)
    monkeypatch.setattr(da, "load_rigs", lambda: rigs)
    with pytest.warns(UserWarning, match="ignored"):
        assert da.mouth_kit("puchu", "front") is None


# ---------------- v42 (motion_skills timing, stone/run/fall/tail) ----
def test_v42_fall_hero_timing():
    """300ms anticipation -> 600ms accelerating topple -> impact
    overshoot squash at 0.90s; arm bones inside +-5/6 throughout."""
    from synfig import deform_motions as dm
    p = {"dir": -1, "duration": 2.5}
    ant = dm.channels("fall", 0.1, 0.30, 3.2, p)
    assert ant["sy"] < 0.90                    # crouch anticipation
    rots = [abs(dm.channels("fall", t / 3.2, t, 3.2, p)["rot"])
            for t in (0.45, 0.60, 0.75, 0.90)]
    steps = [b - a for a, b in zip(rots, rots[1:])]
    assert steps[0] < steps[1] < steps[2]      # accelerating topple
    imp = dm.channels("fall", 0.35, 1.12, 3.2, p)
    assert imp["sy"] < 0.88                    # impact squash pulse
    up = dm.channels("fall", 0.9, 2.85, 3.2, p)   # push-up mid-rise
    assert up["sy"] < 0.96 and abs(up["rot"]) < 14
    for i in range(77):
        c = dm.channels("fall", i / 76, i / 24, 3.2, p)
        for bone, lim in (("armL", 5), ("armR", 5),
                          ("foreL", 6), ("foreR", 6)):
            assert abs(c["bones"].get(bone, 0)) <= lim + 1e-9


def test_v42_run_cadence_and_bob_breathe():
    """Stride rate and bob amplitude vary (no metronome run)."""
    from synfig import deform_motions as dm
    ph = [dm.channels("run", t / 2.9, t, 2.9,
                      {"freq": 3.0, "phase": -1.634})["cycle_phase"]
          for t in (i / 24 for i in range(70))]
    rates = [b - a for a, b in zip(ph, ph[1:])]
    assert max(rates) > 1.2 * min(rates)       # cadence breathes
    lifts = [dm.channels("run", t / 2.9, t, 2.9, {"freq": 3.0})["dy"]
             for t in (i / 24 for i in range(70))]
    assert min(lifts) > -0.04                  # feet still plant


def test_v42_scene_stone_run_fall_tail():
    spec = json.loads((CARTOON / "episodes" / "pilot-synfig" /
                       "pilot-v42.scene.json").read_text(encoding="utf-8"))
    arif, puchu = spec["actors"]
    seg = {(a["char"], s["motion"], s["start"]): s
           for a in spec["actors"] for s in a["segments"]}
    # run entry anticipation 300ms, Puchu staggered +60ms, settle out
    assert seg[("arif", "crouch", 8.5)]["end"] == 8.8
    assert seg[("puchu", "crouch", 8.56)]["end"] == 8.86
    assert seg[("arif", "run", 8.8)]["end"] == 11.7
    assert seg[("arif", "crouch", 11.7)]       # decelerate settle
    assert seg[("puchu", "idle", 11.76)]["end"] == 12.0
    # tail clip: Puchu leads +0.06 travel, eases back on the hop
    assert seg[("puchu", "run", 8.86)]["dx_to"] == 0.61
    assert seg[("puchu", "hop", 12.0)]["dx_from"] == 0.61
    assert seg[("puchu", "hop", 12.0)]["dx_to"] == 0.55
    # fall get-up: push-up 41.5 -> standing/throw 42.2 (700ms)
    fall = seg[("arif", "fall", 39.0)]
    assert fall["end"] == 42.2 and fall["params"]["duration"] == 2.5
    assert seg[("arif", "throw", 42.2)]
    # stone arc-in ease-out: offscreen start, decelerating keys,
    # crop edge (x=256) crossed slowly enough for partial frames
    stone = next(p for p in spec["props"] if p["desc"] == "stone")
    path = [k for k in stone["path"] if k[0] <= 17.55]
    assert path[0][1] + stone["w"] / 2 <= 0    # spawns offscreen
    speeds = [(b[1] - a[1]) / (b[0] - a[0])
              for a, b in zip(path, path[1:])]
    assert speeds[0] > speeds[-1] * 2          # ease-out entry
    cross = next(s for (a, b), s in zip(zip(path, path[1:]), speeds)
                 if a[1] < 256 <= b[1])
    assert cross < 360                         # ~8 partial frames
