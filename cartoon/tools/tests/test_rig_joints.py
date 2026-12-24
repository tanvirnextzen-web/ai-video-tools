"""The fix plan's step 4 on the committed rigs: Ma's arms capped where her art holds, Arif's held
prop gets a contact shadow under his fist."""
import json
from pathlib import Path

RIGS = Path(__file__).resolve().parents[2] / "demo-arif-puchu"


def _rig(name):
    return json.loads((RIGS / f"rig-{name}" / f"{name}-rig.toon.json").read_text(encoding="utf-8"))


def test_ma_arm_raise_capped_at_40():
    bones = {b["id"]: b for b in _rig("ma")["skeleton"]}
    lo, hi = bones["armU_R"]["limits"]["rotation"]
    assert hi <= 40 and lo < 0            # her right arm raises with positive angles: its armpit opens past ~42
    lo, hi = bones["armU_L"]["limits"]["rotation"]
    assert lo >= -62 and hi > 0           # her left (under the pallu) is clean to its -62 point


def test_karim_gamchha_two_node_spring():
    rig = _rig("karim")
    bones = {b["id"]: b for b in rig["skeleton"]}
    assert bones["gamchha2"]["parent"] == "gamchha" and bones["gamchha"]["to"] == bones["gamchha2"]["from"]
    spring = [p for p in rig["physics"] if p["type"] == "spring"]
    assert [p["bones"] for p in spring] == [["gamchha", "gamchha2"]]
    assert "gravity" not in spring[0]            # it hangs at its drawn rest, no sag off the sheet
    ids = [p["id"] for p in rig["parts"]]
    assert ids.index("gamchha2") == ids.index("gamchha") + 1      # the lower half over the upper's overlap


def test_arif_grip_contact_shadow():
    rig = _rig("arif")
    ids = [p["id"] for p in rig["parts"]]
    gs = rig["parts"][ids.index("grip_shadow")]
    assert gs["bone"] == "hand_R" and gs["default"] == "off" and set(gs["variants"]) == {"off", "grip"}
    assert ids.index("grip_shadow") == ids.index("hand_R") - 1      # drawn just under the fist
    assert "radialGradient" in gs["variants"]["grip"]
    assert rig["anchors"]["grip_R"]["bone"] == "hand_R"
