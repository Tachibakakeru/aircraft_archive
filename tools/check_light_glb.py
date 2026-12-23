"""Round-trip test. Blender -b -P tools/check_light_glb.py"""

from pathlib import Path
import bpy, sys, json

sys.path.insert(0, str(Path(__file__).resolve().parent))
from light_specs import TYPES

models = Path(__file__).resolve().parents[1] / "models"
ids=sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else list(TYPES)
for model in ids:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(models / f"glb/{model}.glb"))
    scene = bpy.context.scene
    surfaces = json.loads((models / f"{model}.json").read_text("utf8"))["surfaces"]
    assert all(r["id"] in scene.objects for r in surfaces), model

    def angles(frame):
        scene.frame_set(frame)
        return {r["id"]: scene.objects[r["id"]].matrix_local.to_quaternion().copy() for r in surfaces}

    neutral = angles(1)
    moving={s['id'] for s in surfaces if s.get("travel")}
    initial={k:scene.objects[k].matrix_local.translation.copy() for k in moving}
    travelled=set()
    for frame in (22,54,75,194,211):
        scene.frame_set(frame)
        for k in moving:
            if (initial[k]-scene.objects[k].matrix_local.translation).length>.001:
                travelled.add(k)
    assert travelled==moving,(model,moving-travelled)
    keys = [angles(frame) for frame in [3, 9, 19, 31, 57, 76, 112, 142, 169, 181, 193, 211, 230, 265]]
    for name, q in neutral.items():
        if name in moving: continue
        assert min(abs(q.dot(row[name])) for row in keys) < 0.9999, (model, name)
    for r in surfaces:
        if r.get("parent"):
            assert scene.objects[r["id"]].parent.name == r["parent"]
    if model in ("citationlong", "citationlat"):
        hinge = scene.objects["cargo_aftL"]
        leaf = next(o for o in hinge.children if o.name.startswith("Hatch "))

        def hatch(frame):
            scene.frame_set(frame)
            return leaf.matrix_world.copy()

        closed = hatch(1)
        for frame in (223, 301):
            pose = hatch(frame)
            assert (pose.translation - closed.translation).length < 0.001
            assert abs(pose.to_quaternion().dot(closed.to_quaternion())) > 0.99999
        if model == "citationlong":
            for frame in (230, 295):
                pushed = hatch(frame)
                assert abs(pushed.to_quaternion().dot(closed.to_quaternion())) > 0.99999
                assert abs((pushed.translation - closed.translation).y + 0.235) < 0.001
        angle = hatch(265).to_quaternion().rotation_difference(closed.to_quaternion()).angle
        expected = next(s["angle"] for s in surfaces if s["id"] == "cargo_aftL")
        assert abs(angle - expected) < 0.001, (model, angle, expected)
    print("PASS", model, len(surfaces), "animated nodes", flush=True)
