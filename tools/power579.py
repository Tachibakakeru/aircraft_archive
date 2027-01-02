"""Rebuild PW617F1-E fan direction from v578. Run in background Blender.
See docs/power579.md for ALF versus inlet view. Stage only, no model overwrite.
"""
from pathlib import Path
import json
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import power578 as exporter

if __name__ == "__main__":
    key = "phenom100ex"
    exporter.W = exporter.ROOT / "models_src/power579"
    exporter.DIRECTION = {key: 1}  # ALF clockwise = +X, including shafts with local -X.
    exporter.CLOCK = set()
    exporter.bake(key)
    before = json.loads((exporter.M / f"{key}.json").read_bytes())
    after = json.loads((exporter.W / key / f"{key}.json").read_bytes())
    fans = [s for s in before["surfaces"] if s.get("rpm")]
    assert {s["id"] for s in fans} == {"fan_L", "fan_R"}
    for s in fans:
        assert s["ax"][0] < -0.999
        s["rpm"] = -abs(s["rpm"])
    assert before == after, "Only the two fan directions may change"
