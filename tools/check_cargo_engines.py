"""Blender -b --python-exit-code 1 -P tools/check_cargo_engines.py [-- model ...]

Test the quantized viewer meshes, independently varying the baggage door and
each cowl/reverser. Rotors and propellers are included at their parked pose.
"""
import json
import sys
from base64 import b64decode
from pathlib import Path

import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

ROOT = Path(__file__).resolve().parents[1] / "models"


def decode(entries):
    points, faces = [], []
    offset = 0
    for e in entries:
        vs = np.frombuffer(b64decode(e["q"]), "<u2").reshape(-1, 3) * e["qs"] + e["qo"]
        idx = np.frombuffer(b64decode(e["i"]), "<u4" if e["iw"] == 4 else "<u2")
        faces.append(idx.astype(np.int32).reshape(-1, 3) + offset)
        offset += len(vs)
        points.append((vs, e))
    return points, np.vstack(faces).tolist()


def positions(points, s, t):
    start = s.get("start", 0)
    f = max(0, (t - start) / (1 - start))
    if s.get("motion"):
        f = np.interp(t, *zip(*s["motion"]))
    p = np.array(s["pv"])
    rot = np.array(Matrix.Rotation(s["angle"] * f, 3, Vector(s["ax"])))
    chunks = []
    for vs, e in points:
        if "slide" in e:
            a, b = e.get("slideStart", 0), e.get("slideEnd", 1)
            vs = vs + np.array(e["slide"]) * np.clip((t - a) / (b - a), 0, 1)
        chunks.append((vs - p) @ rot.T + p)
    return np.vstack(chunks) + np.array(s.get("travel", [0, 0, 0])) * f


def bounds(vs):
    return vs.min(axis=0), vs.max(axis=0)


def apart(a, b):
    return np.any(a[1] < b[0]) or np.any(b[1] < a[0])


def check(path):
    model = json.loads(path.read_text("utf8"))
    surfaces = model.get("surfaces", [])
    doors = [s for s in surfaces if any(word in str(s.get("channel")) + str(s.get("id"))
             for word in ("cargo", "baggage", "luggage", "hold", "bulk_door"))]
    if not doors:
        return 0, 0
    fixed = list(model["parts"]["engine"])
    moving = []
    for s in surfaces:
        if s.get("part") != "engine":
            continue
        if s.get("channel") in ("fan_cowl", "engine_access", "reverse"):
            moving.append(s)
        else:
            fixed.extend(s["e"])
    targets = [(None, decode(fixed))] if fixed else []
    targets.extend((s, decode(s["e"])) for s in moving)
    errors = 0
    for door in doors:
        assert not door.get("parent"), door["id"]
        points, faces = decode(door["e"])
        poses = [positions(points, door, n / 100) for n in range(101)]
        envelope = bounds(np.vstack(poses))
        boxes = [bounds(v) for v in poses]
        trees = {}
        for s, (parts, indices) in targets:
            hits = set()
            for k in range(101 if s else 1):
                vs = positions(parts, s, k / 100) if s else np.vstack([v for v, _ in parts])
                box = bounds(vs)
                if apart(box, envelope):
                    continue
                other = BVHTree.FromPolygons(vs.tolist(), indices, all_triangles=True)
                for n, b in enumerate(boxes):
                    if n in hits or apart(box, b):
                        continue
                    if n not in trees:
                        trees[n] = BVHTree.FromPolygons(poses[n].tolist(), faces, all_triangles=True)
                    if trees[n].overlap(other):
                        hits.add(n)
            if hits:
                errors += 1
                print("CONTACT", path.stem, door["id"], s["id"] if s else "fixed",
                      min(hits), max(hits), len(hits), flush=True)
    return len(doors), errors


ids = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
paths = [ROOT / (i + ".json") for i in ids] if ids else sorted(ROOT.glob("*.json"))
results = [check(path) for path in paths]
print("Models", sum(bool(n) for n, _ in results), "doors", sum(n for n, _ in results),
      "contacts", sum(e for _, e in results), flush=True)
assert all(not e for _, e in results) and any(n for n, _ in results)
