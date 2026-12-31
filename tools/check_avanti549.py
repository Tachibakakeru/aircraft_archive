"""Check P.180 propeller travel, diameter and static airframe clearance."""
from pathlib import Path
import base64
import json
import math

import numpy as np

ROOT = Path(__file__).resolve().parents[1]


def unpack(e):
    points = np.frombuffer(base64.b64decode(e["q"]), "<u2").reshape(-1, 3)
    faces = np.frombuffer(base64.b64decode(e["i"]), "<u2").reshape(-1, 3)
    return points * e["qs"] + e["qo"], faces


def slab_gap(triangles, radius, depth):
    # Clip each triangle to the axial band swept by the blades. The closest
    # point of its enclosing YZ rectangle gives a conservative radial bound.
    active = triangles[(triangles[:,:,0].max(1) >= depth[0]) &
                       (triangles[:,:,0].min(1) <= depth[1])]
    gap = math.inf
    for triangle in active:
        polygon = list(triangle)
        for boundary, sign in zip(depth, (1,-1)):
            clipped = []
            for a,b in zip(polygon, polygon[1:] + polygon[:1]):
                keep = (a[0]-boundary)*sign >= 0
                if keep:
                    clipped.append(a)
                if keep != ((b[0]-boundary)*sign >= 0):
                    clipped.append(a + (b-a)*((boundary-a[0])/(b[0]-a[0])))
            polygon = clipped
        points = np.array(polygon)[:,1:]
        closest = np.clip(0, points.min(0), points.max(0))
        gap = min(gap, np.linalg.norm(closest) - radius)
    return gap


def check(model):
    factor = model["meta"]["length"] / 12
    pivots = {j["id"]: j for j in model["surfaces"]}
    assert model["meta"]["betaProp"]
    for side in (-1, 1):
        name = f"pusher{side}"
        hub = pivots[name]
        assert hub["ax"] == [-side, 0, 0] and hub["rpm"] > 0
        origin = np.array(hub["pv"])
        depth, radius = (0, 0), 0
        for i in range(5):
            grip = pivots[name + "pitch" + str(i)]
            beta = pivots[grip["parent"]]
            assert beta["parent"] == name and beta["channel"] == "reverse"
            assert hub["pv"] == beta["pv"] == grip["pv"] and beta["ax"] == grip["ax"]
            assert math.isclose(14 - side * math.degrees(beta["angle"]), -8)
            assert math.isclose(14 - side * math.degrees(grip["angle"]), 87.6)
            v = np.vstack([unpack(e)[0] for e in grip["e"]]) - origin
            # For rotation about a radial axis, x is a sinusoid. Bound
            # the displacement between samples by arc length, including
            # the full reverse and feather stops.
            axis = np.array(grip["ax"])
            assert not axis[0] and math.isclose(np.linalg.norm(axis), 1)
            angles = np.linspace(beta["angle"], grip["angle"], 201)
            x = v[:,0,None] * np.cos(angles) + np.cross(axis,v)[:,0,None] * np.sin(angles)
            margin = np.linalg.norm(np.cross(axis,v),axis=1).max()*abs(angles[1]-angles[0])/2
            depth = (min(depth[0], x.min()-margin), max(depth[1], x.max()+margin))
            radius = max(radius, np.linalg.norm(v, axis=1).max())
            assert 2.184 <= 2 * factor * np.linalg.norm(v[:, 1:], axis=1).max() <= 2.197
        assert 2 * radius * factor <= 2.197
        gaps = []
        for part in ("fuselage", "wing", "hstab", "vstab"):
            for e in model["parts"][part]:
                v, f = unpack(e)
                gaps.append((slab_gap(v[f] - origin, radius, depth) * factor, e["name"]))
        gap, part = min(gaps)
        print(name, "diameter bound %.5f m, clearance bound %.5f m" % (2*radius*factor, gap), part)
        assert gap > 0, (name, part, gap)


if __name__ == "__main__":
    check(json.loads((ROOT / "models/p180.json").read_bytes()))
