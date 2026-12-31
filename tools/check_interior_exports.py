"""Read back the indoor .blend / .glb files. Run with Blender -b --python-exit-code 1 -P <script> -- [ids]."""
import json
from pathlib import Path
import struct
import sys

import bpy

ROOT = Path(__file__).resolve().parents[1] / "models"


def check_deck551(k, data, scene):
    outside = json.loads((ROOT / (k + ".json")).read_bytes())
    available = {c["id"] for c in outside["controls"]}
    pitch = "pitchtrim" if k.startswith("atr") else "trim"
    linked = {"gear", "rudder", pitch, "steer"}
    if data.get("deck553") and not any(j["channel"]=="steer" for j in data["rig"]):
        linked.remove("steer")
    if data.get("deck552"):
        if k.startswith("atr"):
            linked.update({"propbrake", "pitch", "rolltrim"})
        if k == "q400":
            linked.add("pitch")
    if data.get("freighter"):
        linked.add("main_cargo")
    joints = data["rig"]
    assert linked <= available & {j["channel"] for j in joints}, k
    for side in (-1, 1):
        feet = [j["foot"] for j in joints if j["channel"] == "rudder" and j["pv"][0]*side > 0]
        assert sorted(feet) == [-1, 1], (k, side, feet)
    trim = [j for j in joints if j["channel"] == pitch]
    side_stick=k in ("a359", "a35k", "a380", "c919")
    drum=k in ("b461","bae146","b463","rj70","rj85","rj100")
    alternate = data.get("deck552") and k.startswith(("b74","b77","b78"))
    expected = 1 if side_stick else 4 if k == "b738bcf" else 2
    if drum or alternate:
        expected += 1
        assert any(j["id"] == ("Elevator trim drum" if drum else "Alternate pitch trim") for j in trim), k
    if data.get("deck553"):
        grips = {j["id"] for j in joints if j["channel"] == "ailerons"}
        console = k in ("f6x","f8x","praetor500e","praetor600e")
        expected = 1 if console else 2 + int(k in ("citationm2","cj1","cj2","cj3","citationcj3"))
        if k in ("global7500","global8000","g500","g600","g700","g800","cj4","citationcj4","c750","c750p","phenom100ex","phenom300ev"):
            expected+=1
            assert any(j["id"]=="Secondary pitch trim" and not j.get("parent") for j in trim),k
        assert len(grips)==2 and {j["parent"] for j in trim if j.get("parent")} == (set() if console else grips), k
    assert len(trim) == expected, k
    if k.startswith(("b", "cs")) or data.get("deck552") and not side_stick:
        grips = {j["id"] for j in joints if j["channel"] == "ailerons"}
        assert len(grips) == 2 and {j["parent"] for j in trim if j.get("parent")} == grips, k
    assert data["gearGroups551"] == (5 if k in ("a380","b744","b748") else 4 if k.startswith("a34") or k in ("dc10","dc1040","md11") else 3), k
    assert scene["yaw_start"] == 1 + scene.render.fps * data["yawStart551"], k


def check_deck554(k, data, scene):
    """Read local joint transforms at both ends, including switches attached to moving grips."""
    from mathutils import Quaternion
    outside = json.loads((ROOT / (k + ".json")).read_bytes())
    limits = {c["id"]: c["min"] for c in outside["controls"]}
    linked = {"trim", "rudder", "flaps"} | (limits.keys() & {"gear", "roll_trim"})
    channels = {j["channel"] for j in data["rig"]}
    assert linked <= channels & limits.keys(), k
    assert ("gear" in channels) == ("gear" in limits), k
    if data["yawView554"]:
        assert scene["yaw_start"] == 1 + scene.render.fps * data["yawStart551"], k
    parents = {j["id"] for j in data["rig"] if j["channel"] == "ailerons"}
    for frame, direction in [(34, 1), (90, -1), (121, 0)]:
        scene.frame_set(frame)
        for j in data["rig"]:
            ch = j["channel"]
            if ch not in ("trim", "roll_trim", "gear", "pitch"):
                continue
            if j.get("parent"):
                assert j["parent"] in parents, (k, j["id"])
            x, y, z = j["ax"]
            expected = Quaternion((x, -z, y), j["angle"] * max(direction, limits[ch]))
            actual = bpy.data.objects[j["id"]].matrix_local.to_quaternion()
            assert abs(actual.dot(expected)) > .999999, (k, frame, j["id"])


def verify(file):
    data = json.loads(file.read_bytes())
    name = file.stem + "_interior"
    bpy.ops.wm.open_mainfile(filepath=str(ROOT / "blender" / (name + ".blend")), use_scripts=False)
    scene = bpy.context.scene
    if data.get("deck551") or data.get("deck552") or data.get("deck553"):
        check_deck551(file.stem, data, scene)
    if data.get("deck554"):
        check_deck554(file.stem, data, scene)
    assert sum(o.type == "CAMERA" for o in scene.objects) == len(data["views"]), name
    for part in data["meshes"]:
        obj = bpy.data.objects[part["name"]]
        assert obj.type == "MESH", (name, part["name"])
        if "repeatZ" in part:
            assert obj.data.users >= len(part["repeatZ"]), (name, part["name"])
    joints = [bpy.data.objects[j["id"]] for j in data["rig"]]
    scene.frame_set(1)
    for obj,j in zip(joints,data["rig"]):
        assert (obj.parent.name if obj.parent else None) == j.get('parent'), (name,obj.name)
    start = [o.matrix_local.copy() for o in joints]
    frames = {'toga':11, 'reverse':104}
    for frame in (11,34,104,121):
        scene.frame_set(frame)
        for obj, first in zip(joints, start):
            peak = frames.get(obj["channel"],34)
            if frame not in (peak,121) and not (frame==34 and peak==104): continue
            pose = obj.matrix_local
            angle = pose.to_quaternion().rotation_difference(first.to_quaternion()).angle
            dist = (pose.translation - first.translation).length
            if frame == peak:
                assert angle > .01 or dist > (.0001 if peak!=34 else .005), (name, obj.name, "stationary")
            else:
                assert angle < .002 and dist < .001, (name, obj.name, "did not return")
    glb = (ROOT / "glb" / (name + ".glb")).read_bytes()
    magic, version, size, length, tag = struct.unpack_from("<4sIII4s", glb)
    assert (magic, version, size, tag) == (b"glTF", 2, len(glb), b"JSON"), name
    doc = json.loads(glb[20:20+length])
    animated = {doc["nodes"][c["target"]["node"]]["name"] for c in doc["animations"][0]["channels"]}
    if data.get('deck555'):
        import math
        cameras=doc['cameras']
        assert len(cameras)==len(data['views']), name
        for node in doc['nodes']:
            if 'camera' not in node:continue
            view=data['views'][int(node['name'].removeprefix('View '))-1]
            lens=cameras[node['camera']]['perspective']
            assert abs(math.degrees(lens['yfov'])-view['fov'])<.01, (name,lens,view)
            assert math.dist(node['translation'],view['eye'])<1e-5,name
    missing = {o.name for o in joints} - animated
    assert not missing, (name, missing)
    if data.get('deck549') or data.get('deck551') or data.get('deck552') or data.get('deck553') or data.get('lamps554') or name=='h225_interior':
        red=data.get('gearTransit')=='red' or data.get('deck551') and file.stem.startswith(('a31','a32','a33','a34'))
        lamps={'Undercarriage down lamps green','Undercarriage transit lamps '+('red' if red else 'amber')}
        assert lamps <= animated, (name,lamps-animated)
        for frame,down,transit in [(1,1,0),(17,0,1),(34,0,0),(75,0,1),(121,1,0)]:
            scene.frame_set(frame)
            for title in lamps:
                value=bpy.data.objects[title].scale.x
                assert abs(value-(down if ' down ' in title else transit))<.001,(name,frame,title,value)
    if (data.get('refit548') and data.get('yawView554',True)) or (data.get('deck550') and file.stem in ('an26','an32','an72','an74','an132','at802f','c208','c208b')):
        assert {'RUD TRIM grip','RUD TRIM indicator'}<=animated and scene.get('yaw_sync'),name
        nodes={n['name']:n for n in doc['nodes']}
        for joint in joints:
            assert any(o.type=='MESH' for o in joint.children), (name, joint.name)
            node=nodes[joint.name]
            assert any('mesh' in doc['nodes'][i] for i in node.get('children',[])), (name,joint.name)
    print("Verified", file.stem, flush=True)


if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
    directory = ROOT / "interiors"
    for path in [directory / (k + ".json") for k in args] or sorted(directory.glob("*.json")):
        verify(path)
