"""Blender -b --python-exit-code 1 -P tools/check_engine_access.py [-- m500 ...]

Screen closed maintenance lids against the actual v2 skin. A second skin
immediately behind most of a lid is suspicious. A fan case farther inside
the nacelle is normal. This is a screening test, not a clearance certificate.
"""
from base64 import b64decode
import json
from pathlib import Path
import sys

from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
import numpy as np

ROOT = Path(__file__).resolve().parents[1] / "models"
CHANNELS = {"engine_access", "fan_cowl"}


def geometry(entries):
    vs, fs = [], []
    offset = 0
    for e in entries:
        v = np.frombuffer(b64decode(e["q"]), "<u2").reshape(-1, 3) * e["qs"] + e["qo"]
        f = np.frombuffer(b64decode(e["i"]), "<u4" if e["iw"] == 4 else "<u2")
        fs.append(f.astype(np.int32).reshape(-1, 3) + offset)
        vs.append(v)
        offset += len(v)
    return np.vstack(vs), np.vstack(fs)


def tree(v, f):
    return BVHTree.FromPolygons(v.tolist(), f.tolist(), all_triangles=True)


def inspect(path, model=None):
    if model is None:
        model = json.loads(path.read_bytes())
    lids = [s for s in model.get("surfaces", []) if s.get("channel") in CHANNELS]
    if not lids:
        return 0
    fixed = list(model["parts"]["engine"])
    for s in model["surfaces"]:
        if s.get("id") == "kneel-engine":
            fixed.extend(s["e"])
    skin = tree(*geometry(fixed))
    internals = [e for e in fixed if e.get("name", "").startswith("Powerplant ")]
    equipment = tree(*geometry(internals)) if internals else None
    if any(s["channel"] == "engine_access" for s in lids):
        assert equipment, (path.stem, "missing engine bay")
    if equipment:
        # Identify the area of a protrusion, not just a blocked hatch.
        shell = [e for e in fixed if not e.get("name", "").startswith("Powerplant ")]
        for i, e in enumerate(shell):
            hit = equipment.overlap(tree(*geometry([e])))
            if hit:
                print("CONTACT", path.stem, "fixed", i, len(hit), flush=True)
                errors.add(path.stem)
        fixed_names = [e.get("name", "").startswith("Powerplant ") for e in fixed
                       for _ in range(len(b64decode(e["i"])) // (3 * e["iw"]))]
    worst = 0
    for lid in lids:
        v, f = geometry(lid["e"])
        tri = v[f]
        centres = tri.mean(axis=1)
        normals = np.cross(tri[:, 1]-tri[:, 0], tri[:, 2]-tri[:, 0])
        areas = np.linalg.norm(normals, axis=1)
        # Equal area samples prevent dense latch and fastener meshes dominating.
        samples = np.searchsorted(np.cumsum(areas), areas.sum() * (np.arange(128)+0.5)/128)
        size = np.linalg.norm(np.ptp(v, axis=0))
        near = sum(skin.find_nearest(Vector(centres[i]))[3] < size * 0.02 for i in samples)
        worst = max(worst, near / len(samples))
        if equipment:
            p = np.asarray(lid["pv"])
            axis = Vector(lid["ax"])
            for n in range(101):
                rot = np.array(Matrix.Rotation(lid["angle"] * n / 100, 3, axis))
                delta = np.array(lid.get('travel',(0,0,0))) * (n/100)
                opened = tree((v - p) @ rot.T + p + delta, f)
                if opened.overlap(equipment):
                    print("CONTACT", path.stem, lid["id"], n, flush=True)
                    errors.add(path.stem)
                    break
            visible = 0
            for i in samples:
                p0, normal = Vector(centres[i]), Vector(normals[i]).normalized()
                for direction in (normal, -normal):
                    hit = skin.ray_cast(p0, direction)[2]
                    if hit is not None and fixed_names[hit]:
                        visible += 1
                        break
            if "--detail" in sys.argv:
                print(path.stem, lid["id"], visible, "of", len(samples), flush=True)
            if not visible:
                print("OCCLUDED", path.stem, lid["id"])
                errors.add(path.stem)
    if worst > 0.35:
        print("Review", path.stem, f"{worst:.0%}", flush=True)
    if equipment:
        assert worst < 0.35, path.stem
    return len(lids)


errors = set()
if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
    ids = [arg for arg in args if arg != "--detail"]
    paths = [ROOT / (i+".json") for i in ids] if ids else sorted(ROOT.glob("*.json"))
    counts = [inspect(path) for path in paths]
    print("Models", sum(bool(n) for n in counts), "panels", sum(counts))
    assert not errors, sorted(errors)
