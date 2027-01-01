"""Build the portable archive rig in Blender. Defaults to An-225; pass -- a359 for the Airbus."""
import json
import math
from array import array
from base64 import b64decode
from pathlib import Path
import sys
import tempfile

import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/"tools"))
from export_blender_glb import export
import pitch_trim

model_id = sys.argv[sys.argv.index("--")+1] if "--" in sys.argv else "an225"
civil = globals().get('civil_length')
model_length = civil or (22.67 if model_id.startswith("atr42") else {"an225":84, "a359":66.8, "atr72":27.166, "atr72f":27.166, "atr42":22.67}[model_id])
model = json.loads((ROOT/f"models/{model_id}.json").read_text(encoding="utf8"))
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = "METRIC"
scene.frame_end = 181
scene.render.fps = 30
if not model.get('texture'):
    image=None
elif model["texture"].startswith("data:"):
    with tempfile.TemporaryDirectory() as temp:
        path = Path(temp)/"Airframe livery.jpg"
        path.write_bytes(b64decode(model["texture"].split(",",1)[1]))
        image = bpy.data.images.load(str(path))
        image.pack()
else:
    image = bpy.data.images.load(str(ROOT/model["texture"]))
    image.pack()
materials = {}
pivots = {}
centers = {}


def vector(v):
    return Vector((v[0], -v[2], v[1]))


def metres(v):
    return (model_length/12)*vector(v)


def unpack(entry, key, code):
    result = array(code)
    result.frombytes(b64decode(entry[key]))
    return result


def material(entry):
    key = (entry["t"], tuple(entry["c"]),entry.get("alphaTest"))
    if key in materials:
        return materials[key]
    mat = bpy.data.materials.new("Livery" if key[0] else "Cargo equipment")
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    bsdf = nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = entry["c"]
    if key[0]:
        tex = nodes.new("ShaderNodeTexImage")
        tex.image = image
        mat.node_tree.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
        if key[2]:
            mat.node_tree.links.new(tex.outputs["Alpha"], bsdf.inputs["Alpha"])
    materials[key] = mat
    return mat


def travel(s,t):
    curve = s.get("motion")
    if not curve:
        return t
    for (a,y),(b,z) in zip(curve,curve[1:]):
        if t<=b:
            return y+(z-y)*max(0,(t-a)/(b-a))
    return curve[-1][1]


if model_id.startswith("atr"):
    scene.timeline_markers.new("Ground access",frame=100)


def amount(channel, frame):
    if civil:
        if model_id=='emb203' and channel=='pitch':
            return civil_poses['drive']['pitch'][frame-1]
        if channel=="reverse" and model["meta"].get("jt8dTarget"):
            # Leave enough baked frames for the non-linear four-bar linkage.
            return max(0,min(1,(frame-81)/18,(133-frame)/18))
        if channel in ('engine_access','fan_cowl','crew_door','cargo_aft','service_door','main_cargo','fire_gate'):
            return max(0,min(1,(frame-135)/18,(181-frame)/18))
        if channel in ('cabin_doors','cargo_fwd','lower_hold'):
            return max(0,min(1,(frame-92)/16,(134-frame)/16))
    # Sweep through both signs so each roll spoiler appears in the portable clip.
    if model_id.startswith("atr") and channel=="ailerons":
        return math.sin(math.tau*(frame-1)/80) if frame<=81 else 0
    if model_id.startswith("atr") and channel in ("service_door","engine_access"):
        return max(0,min(1,(frame-100)/24,(166-frame)/24))
    if model_id=="an225" and channel in ("fan_cowl","crew_door"):
        return max(0,min(1,(frame-100)/23,(178-frame)/22))
    if channel=="propbrake": return float(20 <= frame <= 40)
    # First deploy/retract flying controls, then illustrate loading on the ground.
    if model_id=="a359" and channel=="wheels": return max(0,min(1,(frame-91)/60))
    if channel in ("steer","reverse","wheels"): return max(0,min(1,(frame-81)/4,(91-frame)/5))
    if channel in ("loading","cargo","stairs","tailprop"): return max(0,min(1,(frame-91)/55,(181-frame)/25))
    return max(0,min(1,(frame-1)/40,(81-frame)/30))


def mesh(entry, pid, hinge=None, spec=None):
    name = entry.get("name",pid)
    q = unpack(entry,"q","H")
    verts = [metres([q[i+j]*entry["qs"][j]+entry["qo"][j] for j in range(3)])
             for i in range(0,len(q),3)]
    indices = unpack(entry,"i","H" if entry["iw"]==2 else "I")
    geom = bpy.data.meshes.new(name)
    geom.from_pydata(verts,[],[indices[i:i+3] for i in range(0,len(indices),3)])
    if civil: geom.validate(clean_customdata=False)
    geom.update()
    if civil or model_id=="an225" and name.startswith(("Mriya ","Cowl frame ","Powerplant ","Bypass cascade ","Strut ","Hold ")):
        # Smooth the circumferential facets of small rods, but preserve
        # corners, flanges and end caps. Avoid duplicating each triangle's
        # vertices for flat normals in the portable GLB.
        geom.polygons.foreach_set('use_smooth',[True]*len(geom.polygons))
        geom.set_sharp_from_angle(angle=math.radians(56))
    if entry.get("u"):
        uv = unpack(entry,"u","H")
        layer = geom.uv_layers.new()
        layer.data.foreach_set("uv",[value for loop in geom.loops for value in
                                   (uv[2*loop.vertex_index]/65535,1-uv[2*loop.vertex_index+1]/65535)])
    obj = bpy.data.objects.new(('Panel ' if civil else '')+name,geom)
    scene.collection.objects.link(obj)
    obj["partId"] = pid
    geom.materials.append(material(entry))
    if hinge is not None:
        obj.parent = hinge
        base = -metres(spec["pv"])
        obj.location = base
        if entry.get("slide"):
            start,end = entry.get("slideStart",0),entry.get("slideEnd",1)
            for frame in range(1,182):
                amt = amount(spec["channel"],frame)
                obj.location = base+metres(entry["slide"])*max(0,min(1,(amt-start)/(end-start)))
                obj.keyframe_insert(data_path="location",frame=frame)


for pid,entries in model["parts"].items():
    for entry in entries: mesh(entry,pid)
for s in model["surfaces"]:
    pivot = bpy.data.objects.new(s["id"],None)
    scene.collection.objects.link(pivot)
    pivot.empty_display_size = .24
    pivot["channel"] = s["channel"]
    center = metres(s["pv"])
    pivot.location = center
    if "parent" in s:
        pivot.parent = pivots[s["parent"]]
        pivot.location -= centers[s["parent"]]
    pivots[s["id"]] = pivot
    centers[s["id"]] = center
    axis = vector(s["ax"]).normalized()
    pivot.rotation_mode = "AXIS_ANGLE"
    base_position=pivot.location.copy()
    phase = 0.0
    for frame in range(1,182):
        if "visibleFrom" in s:
            installed = float(amount(s["channel"],frame)>=s["visibleFrom"])
            pivot.scale = (installed,)*3
            pivot.keyframe_insert(data_path="scale",frame=frame)
        value = pitch_trim.mix(s,amount(s["channel"],frame),pitch_trim.demo((frame-1)/180))
        angle = s["angle"]*travel(s,value)
        if civil and s["id"] in civil_poses["demo"]:
            angle=civil_poses["demo"][s["id"]][min(frame-1,120)]
        if "travel" in s:
            pivot.location=base_position+metres(s["travel"])*travel(s,value)
            if civil and s["id"] in civil_poses["moves"]:
                pivot.location=base_position+metres(civil_poses["moves"][s["id"]][min(frame-1,120)])
            pivot.keyframe_insert(data_path="location",frame=frame)
        if s.get("rpm"):
            if civil and model_id=='emb203':
                phase += math.tau*s["rpm"]/60/scene.render.fps*civil_poses["drive"]["rpm"][frame-1]
            elif 1 < frame <= 81 and not (s.get("brakeChannel") and amount(s["brakeChannel"],frame)):
                phase += math.tau*s["rpm"]/60/scene.render.fps
            angle = phase
        pivot.rotation_axis_angle = (angle,*axis)
        pivot.keyframe_insert(data_path="rotation_axis_angle",frame=frame)
    for entry in s["e"]: mesh(entry,s["part"],pivot,s)

scene.frame_set(1)
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/f"models/blender/{model_id}.blend"),compress=True)
export()
