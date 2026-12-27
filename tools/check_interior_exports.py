"""Read back the indoor .blend / .glb files. Run with Blender -b --python-exit-code 1 -P <script> -- [ids]."""
import json
from pathlib import Path
import struct
import sys

import bpy

ROOT = Path(__file__).resolve().parents[1] / "models"


def verify(file):
    data = json.loads(file.read_bytes())
    name = file.stem + "_interior"
    bpy.ops.wm.open_mainfile(filepath=str(ROOT / "blender" / (name + ".blend")), use_scripts=False)
    scene = bpy.context.scene
    assert sum(o.type == "CAMERA" for o in scene.objects) == len(data["views"]), name
    for part in data["meshes"]:
        obj = bpy.data.objects[part["name"]]
        assert obj.type == "MESH", (name, part["name"])
        if "repeatZ" in part:
            assert obj.data.users >= len(part["repeatZ"]), (name, part["name"])
    joints = [bpy.data.objects[j["id"]] for j in data["rig"]]
    scene.frame_set(1)
    start = [o.matrix_world.copy() for o in joints]
    for frame in (34, 121):
        scene.frame_set(frame)
        for obj, first in zip(joints, start):
            pose = obj.matrix_world
            angle = pose.to_quaternion().rotation_difference(first.to_quaternion()).angle
            dist = (pose.translation - first.translation).length
            if frame == 34:
                assert angle > .01 or dist > .005, (name, obj.name, "stationary")
            else:
                assert angle < .002 and dist < .001, (name, obj.name, "did not return")
    glb = (ROOT / "glb" / (name + ".glb")).read_bytes()
    magic, version, size, length, tag = struct.unpack_from("<4sIII4s", glb)
    assert (magic, version, size, tag) == (b"glTF", 2, len(glb), b"JSON"), name
    doc = json.loads(glb[20:20+length])
    animated = {doc["nodes"][c["target"]["node"]]["name"] for c in doc["animations"][0]["channels"]}
    missing = {o.name for o in joints} - animated
    assert not missing, (name, missing)
    print("Verified", file.stem, flush=True)


if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
    directory = ROOT / "interiors"
    for path in [directory / (k + ".json") for k in args] or sorted(directory.glob("*.json")):
        verify(path)
