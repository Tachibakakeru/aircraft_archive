"""v556 exterior-only fit correction. Run from the project root.

    python -B tools/contact556_boeing.py --apply
    node tools/flight_poses.cjs <absolute path to Three r128> models_src/civil556/boeingextra/after --transport-sweep <ids>
    blender -b -t 1 --factory-startup --python-exit-code 1 -P tools/contact556_boeing.py -- --probe after

Use --probe before with a separate pre-patch pose set and the original models.
The probe checks the actual viewer matrices, not requested slider values.
"""
from pathlib import Path
import argparse
import base64
import json
import os
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "models_src/civil556/boeingextra"
IDS = "a300b2 a300b4 a306 a312 a313 b731 b732 b733 b734 b735".split()


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def surfaces(model):
    return {s["id"]: s for s in model["surfaces"]}


def repair(model, key):
    require(model["meta"]["model"] == key, key + " model mismatch")
    meta = model["meta"]
    rig = surfaces(model)
    if key.startswith("b"):
        # The inboard engine access door and the extended Krueger occupy
        # overlapping volumes. Use the viewer's existing maintenance lock.
        # The controls keep their full independent travel in both directions.
        require(meta.get("civilRevision") and not meta.get("entryFlapLock"),
                key + " incompatible lock configuration")
        for side, suffix in (("L", "1"), ("R", "-1")):
            require(rig[f"cowl_{side}_{suffix}"]["channel"] == "fan_cowl" and
                    rig[f"krueger_{side}_1"]["channel"] == "slats", key + " unexpected rig")
        if meta.get("slatCowlLock") is True:
            return False
        meta["slatCowlLock"] = True
        return True

    # The service bands and cowls already open correctly. Only the right
    # shoes were assigned to the opposite panel. Preserve the neutral shoe
    # positions and the narrowed widths from detail556, byte for byte.
    panels = [rig["cowl_R_-1"], rig["cowl_R_1"]]
    require(all(s["channel"] == "fan_cowl" for s in panels), key + " missing fan cowl")
    mid = sum(s["pv"][2] for s in panels) / 2
    require(panels[0]["pv"][2] > mid > panels[1]["pv"][2], key + " hinge order changed")
    slots = [[i for i, e in enumerate(s["e"]) if e["name"] == "Cowl latch shoe"]
             for s in panels]
    require(all(len(indices) == 4 for indices in slots), key + " unexpected latch count")
    outer, inner = (s["e"] for s in panels)
    def low(e):
        return e["qo"][2]

    def high(e):
        return low(e) + 65535 * e["qs"][2]

    changed = False
    for a, b in zip(*slots):
        left, right = outer[a], inner[b]
        require(left["qo"][:2] == right["qo"][:2], key + " latch stations differ")
        # qo/qs encode each box from min to max on the normalized Z axis.
        if low(left) > mid > high(right):
            continue
        require(low(right) > mid > high(left), key + " ambiguous latch placement")
        outer[a], inner[b] = right, left
        changed = True
    return changed


def write_change(path, old, model):
    data = json.dumps(model, ensure_ascii=False, separators=(",", ":"), allow_nan=False).encode()
    require(not repair(json.loads(data), path.stem), "non-idempotent correction")
    OUT.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=OUT, prefix=path.stem, suffix=".tmp", delete=False) as f:
        temp = Path(f.name)
        f.write(data)
    try:
        require(path.read_bytes() == old, path.name + " changed concurrently, refusing to replace")
        os.replace(temp, path)
    finally:
        temp.unlink(missing_ok=True)


def probe(model, key, stage):
    """Recheck all 404 transport combinations and the other viewer poses.
    Equal pair transforms share a BVH, including the stationary bind pose.
    """
    import numpy as np
    from mathutils.bvhtree import BVHTree

    rig = surfaces(model)
    rows = json.loads((OUT / stage / (key + ".json")).read_bytes())["outer"]
    combined = [s for s, _ in rows if all(c in s for c in ("gear", "steer", "slats", "flaps", "spoilers", "ailerons"))]
    for i in range(101):
        t = i / 100
        for u in (t, 1-t):
            require(any(q["gear"] == t and q.get("fan_cowl") == t and q["slats"] == u
                        and q["flaps"] == t and q.get("reverse") == u for q in combined),
                    key + " missing full sweep")
            require(any(q["gear"] == t and "fan_cowl" not in q and q["slats"] == t
                        and q["flaps"] == u for q in combined), key + " missing cross sweep")
    require(len(combined) >= 404, key + " incomplete transport sweep")
    airbus = key.startswith("a")
    hits = {}
    bad_lock = 0
    for side, inward in (("L", "1"), ("R", "-1")):
        cache = {}
        if airbus:
            pairs = [(f"cowl_{side}_-1", f"cowl_{side}_1")]
        else:
            pairs = [(f"cowl_{side}_{inward}", f"krueger_{side}_{index}") for index in (0, 1)]
        for first, second in pairs:
            # Raw fan and slat percentages can both be non-zero in an
            # impossible requested pose. The viewer arbitrates before drawing.
            unique = {}
            for q, mat in rows:
                u, v = tuple(mat.get(first, ())), tuple(mat.get(second, ()))
                unique.setdefault((u, v), []).append(q.get("fan_cowl", 0))
                if not airbus and u and v:
                    bad_lock += 1
            for index, name in enumerate((first, second)):
                if name in cache:
                    continue
                s = rig[name]
                require(not s.get("parent") and not any(e.get("slide") for e in s["e"]),
                        name + " direct rigid body required")
                points, triangles, count = [], [], 0
                for e in s["e"]:
                    p = np.frombuffer(base64.b64decode(e["q"]), "<u2").reshape(-1, 3)
                    points.append(p * e["qs"] + e["qo"])
                    ix = np.frombuffer(base64.b64decode(e["i"]), "<u%d" % e["iw"])
                    triangles.append(ix.reshape(-1, 3).astype(int) + count)
                    count += len(p)
                xyz = np.vstack(points)
                faces = np.vstack(triangles).tolist()
                cache[name] = trees = {}
                for transform in {pair[index] for pair in unique}:
                    coords = xyz
                    if transform:
                        coords = xyz @ np.asarray(transform[:12]).reshape(3, 4)[:, :3] + transform[12:]
                    trees[transform] = BVHTree.FromPolygons(coords.tolist(), faces, all_triangles=True)
                require(len(trees) >= 101, key + "/" + name + " sweep lost positions")
            contact = []
            for (u, v), samples in unique.items():
                if cache[first][u].overlap(cache[second][v]):
                    contact.extend(samples)
            if contact:
                hits[first + "/" + second] = (len(contact), round(min(contact), 4), round(max(contact), 4))
    print(key, stage, "poses", len(rows), "combined", len(combined),
          "splitLatch", model["meta"].get("splitLatch"), "hits", hits, flush=True)
    if stage == "after":
        require(not hits and not bad_lock, key + " residual contact or simultaneous opening")


def main():
    args = argparse.ArgumentParser()
    options = args.add_mutually_exclusive_group()
    options.add_argument("--apply", action="store_true")
    options.add_argument("--probe", choices=("before", "after"))
    args.add_argument("ids", nargs="*")
    opt = args.parse_args(sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else None)
    ids = opt.ids or IDS
    require(set(ids) <= set(IDS), "out of scope")
    for key in ids:
        path = ROOT / "models" / (key + ".json")
        raw = path.read_bytes()
        model = json.loads(raw)
        if opt.probe:
            probe(model, key, opt.probe)
            continue
        changed = repair(model, key)
        if changed and opt.apply:
            write_change(path, raw, model)
        print(key, ("updated" if opt.apply else "pending") if changed else "unchanged", flush=True)


if __name__ == "__main__":
    main()
