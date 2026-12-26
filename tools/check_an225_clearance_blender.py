"""Check clearance of all door skins against every tyre. Run with Blender in background."""
import json
import sys
from array import array
from base64 import b64decode
from pathlib import Path
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

model_id = sys.argv[sys.argv.index("--")+1] if "--" in sys.argv else "an225"
model = json.loads(Path(f"models/{model_id}.json").read_text(encoding="utf8"))
rig = model["surfaces"]
meshes = []
for s in rig:
    for index,e in enumerate(s["e"]):
        name = e.get("name","")
        if model_id=="a359":
            if "tyre" in name.lower(): name=f'{s["id"]}-{index}-Tyre'
            elif "door" in s["id"]: name=f'{s["id"]}-{index}-Door'
        if model_id=="an225" and name.endswith("MG-WheelWell"): name+="-liner"
        if not name.endswith(("Door","Tyre","-liner")): continue
        q,idx = array("H"),array("H")
        q.frombytes(b64decode(e["q"]))
        idx.frombytes(b64decode(e["i"]))
        verts = [Vector([q[i+j]*e["qs"][j]+e["qo"][j] for j in range(3)]) for i in range(0,len(q),3)]
        faces = [idx[i:i+3] for i in range(0,len(idx),3)]
        meshes.append((name,s["id"],verts,faces))
doors = [n for n,*_ in meshes if n.endswith(("Door","-liner"))]
if model_id=="an225": assert sum(n.endswith("-liner") for n in doors)==2
tyres = [n for n,*_ in meshes if n.endswith("Tyre")]
assert doors and tyres and len(set(doors+tyres))==len(meshes)
if model_id=="a359": assert len(tyres)==10
hits = {}
fixed = {}
if model_id=="a359":
    for part in ("fuselage","gear","wing"):
        for i,e in enumerate(model["parts"][part]):
            q,idx=array("H"),array("H" if e["iw"]==2 else "I")
            q.frombytes(b64decode(e["q"])); idx.frombytes(b64decode(e["i"]))
            verts=[tuple(q[n+j]*e["qs"][j]+e["qo"][j] for j in range(3)) for n in range(0,len(q),3)]
            fixed[f"{part}-{i}"]=BVHTree.FromPolygons(verts,[idx[n:n+3] for n in range(0,len(idx),3)],all_triangles=True)
steps=400 if model_id=='an225' else 100
for step in range(steps+1):
    transforms = {}
    for s in rig:
        t=step/steps if s["channel"]=="gear" else 0
        for (a,y),(b,z) in zip(s.get("motion",[]),s.get("motion",[])[1:]):
            if a<=t<=b:
                t=y+(z-y)*(t-a)/(b-a)
                break
        p = Vector(s["pv"])
        local = Matrix.Translation(p)@Matrix.Rotation(s["angle"]*t,4,Vector(s["ax"]))@Matrix.Translation(-p)
        if 'travel' in s: local = Matrix.Translation(Vector(s["travel"])*t)@local
        transforms[s["id"]] = transforms[s["parent"]]@local if "parent" in s else local
    trees = {n:BVHTree.FromPolygons([transforms[k]@v for v in vs],fs,all_triangles=True) for n,k,vs,fs in meshes}
    trees.update(fixed)
    for d in [*doors,*fixed]:
        for w in tyres:
            if trees[d].overlap(trees[w]):
                hits.setdefault((d,w),[]).append(step)
for k,v in hits.items():
    print(k,min(v),max(v))
print("Overlapping pairs:",len(hits))
assert not hits
