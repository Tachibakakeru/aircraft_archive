"""Blender -b -P tools/check_jt8d_clearance.py -- <poses folder>
Use the current flight_poses.cjs --transport-sweep output. Cross the two
independent controls at 1% intervals rather than testing only the diagonals.
"""
import json
import sys
from pathlib import Path
from mathutils.bvhtree import BVHTree

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from check_engine_access import geometry, np


def sweep(surfaces, channel, side, poses):
    pieces = []
    for s in surfaces:
        if s.get("channel") != channel or f"_{side}_" not in s["id"]:
            continue
        if channel == "flaps" and f"_{side}_0" not in s["id"]:
            continue
        for entry in s["e"]:
            pieces.append((s["id"], entry, *geometry([entry])))
    assert pieces
    if channel == "flaps":
        for name in ("Moving flap track fairing tail", "Flap carriage rail", "Flap vane"):
            assert any(e["name"].startswith(name) for _, e, _, _ in pieces), (side, name)
    else:
        assert len({key for key, *_ in pieces}) == 6
    triangles = []
    offset = 0
    for _, _, v, f in pieces:
        triangles.extend((f + offset).tolist())
        offset += len(v)
    for i in range(101):
        points = []
        for key, e, v, _ in pieces:
            matrix = poses[i].get(key)
            assert matrix is not None or i == 0, (key, i)
            if "slide" in e:
                start = e.get("slideStart", 0)
                stop = e.get("slideEnd", 1)
                v = v + np.array(e["slide"]) * max(0, min(1, (i / 100 - start) / (stop - start)))
            if matrix:
                v = v @ np.array(matrix[:12]).reshape(3, 4)[:, :3] + matrix[12:15]
            points.append(v)
        v = np.vstack(points)
        yield BVHTree.FromPolygons(v.tolist(), triangles, all_triangles=True), v.min(0), v.max(0)


def check(folder, model_id):
    f = ROOT / "models" / (model_id + ".json")
    p = folder / f.name
    assert p.stat().st_mtime_ns >= f.stat().st_mtime_ns, "regenerate poses first"
    surfaces = json.loads(f.read_bytes())["surfaces"]
    poses = {round(q["reverse"] * 100): mat for q, mat in json.loads(p.read_bytes())["outer"]
             if "flaps" in q and q["flaps"] == q.get("reverse")}
    assert len(poses) == 101
    for side in "LR":
        flaps = list(sweep(surfaces, "flaps", side, poses))
        for i, (doors, lo, hi) in enumerate(sweep(surfaces, "reverse", side, poses)):
            for j, (wing, low, high) in enumerate(flaps):
                if (lo > high).any() or (hi < low).any():
                    continue
                assert not doors.overlap(wing), (model_id, side, "reverse", i, "flaps", j)
        print(model_id, side, "10201 independent reverser/flap positions clear", flush=True)


if __name__ == "__main__":
    folder = Path(sys.argv[sys.argv.index("--") + 1])
    for key in ("b731", "b732"):
        check(folder, key)
