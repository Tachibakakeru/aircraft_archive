"""Separate the original FR24 generic helicopter's shafts for viewer playback.

Run after convert_fr24. Keep the original quantisation, UVs and geometry.
The site's AW139 entry uses this older four-blade proxy, not an AW139 rig.
"""
from base64 import b64decode, b64encode
import json
from pathlib import Path

import numpy as np


def split_rotor(entry, axis, select, count):
    q = np.frombuffer(b64decode(entry["q"]), "<u2").reshape(-1, 3)
    faces = np.frombuffer(b64decode(entry["i"]), "<u%d" % entry["iw"]).reshape(-1, 3)
    moving = select(q[:, axis] * entry["qs"][axis] + entry["qo"][axis])
    assert moving.sum() == count and (moving[faces] == moving[faces[:, :1]]).all()

    def subset(mask):
        indices = np.cumsum(mask) - 1
        triangles = indices[faces[mask[faces[:, 0]]]].astype(faces.dtype)
        result = {**entry, "q": b64encode(q[mask]).decode(), "i": b64encode(triangles).decode()}
        if "u" in entry:
            uv = np.frombuffer(b64decode(entry["u"]), "<u2").reshape(-1, 2)
            result["u"] = b64encode(uv[mask]).decode()
        return result

    return subset(~moving), subset(moving)


def main():
    path = Path(__file__).resolve().parents[1] / "models" / "heli.json"
    model = json.loads(path.read_bytes())
    if model["meta"].get("rotorcraft"):
        return
    assert model["meta"]["model"] == "heli.glb" and not model.get("surfaces")
    parts = model["parts"]
    engine = parts["engine"]
    engine[0], tail = split_rotor(engine[0], 0, lambda x: x < -4.4, 100)
    engine[1], main_blades = split_rotor(engine[1], 1, lambda y: y > 3, 2108)
    # The two pairs of markings are stored separately from the blades.
    markings = [parts["fuselage"].pop(5), parts["wing"].pop(1)]
    grip = parts["fuselage"].pop(4)
    model["surfaces"] = [
        dict(id="mainshaft", part="wing", pv=[.881, 3.20, 0], ax=[0, 1, 0],
             rpm=-39, bladeCount=4, e=[grip, main_blades, *markings]),
        dict(id="tailshaft", part="vstab", pv=[-4.9975, 2.2613, .102], ax=[0, 0, -1],
             rpm=157, bladeCount=10, e=[tail])
    ]
    model["meta"].update(rotorcraft=True, fixedGear=True)
    path.write_text(json.dumps(model, separators=(",", ":")), encoding="utf8")


if __name__ == "__main__":
    main()
