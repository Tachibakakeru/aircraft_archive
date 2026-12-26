"""Scan the exported ground-service leaves against adjacent structure, using the viewer's hinge math."""
import json
import sys
import struct
from pathlib import Path
from collections import defaultdict
import numpy as np
import bpy
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

sys.path.insert(0,str(Path(__file__).resolve().parent))
from add_ground_access import LENGTH, ROOT, decode


def pose(rig, s, amount, scale):
    pivot=Vector(s["pv"])/scale
    mat=Matrix.Translation(pivot)@Matrix.Rotation(s["angle"]*amount,4,Vector(s["ax"]))@Matrix.Translation(-pivot)
    if "travel" in s: mat=Matrix.Translation(Vector(s["travel"])*amount/scale)@mat
    if s.get("parent","").startswith("access-"):
        mat=pose(rig,rig[s["parent"]],amount,scale)@mat
    return mat


def check_running_gear(scene,rig,start,scale,stem,fmt):
    wheels=[s for s in rig.values() if s["id"].startswith("taxi-") and s["channel"]=="wheels"]
    if not wheels: return
    assert len(wheels)==dict(a321_gear=3,a321neo=3,a320neo=3,a319neo=3,a321xlr=3,dreamlifter=9,concorde=5)[stem]
    for frame,turn in ((1,0),(61,0),(start+12,-1),(start+36,1),(start+54,0)):
        scene.frame_set(frame)
        for wheel in wheels:
            ob=scene.objects[wheel["id"]]
            axis=ob.matrix_world.to_3x3()@Vector((0,1,0))
            parent=rig[wheel["parent"]]
            expected=Vector(wheel["pv"])/scale
            if frame==61 and "slide" in wheel: expected+=Vector(wheel["slide"])/scale
            if parent["channel"]=="steer":
                expected_axis=Matrix.Rotation(parent["angle"]*turn,3,'Z')@Vector((0,1,0))
                if frame!=61: assert (axis.normalized()-expected_axis).length<.002,(fmt,stem,frame,axis)
                parent=rig[parent["parent"]]
            if frame==61:
                while parent:
                    expected=pose(rig,parent,1,scale)@expected
                    parent=rig.get(parent.get("parent"))
            target=Vector((expected.x,-expected.z,expected.y))
            assert (ob.matrix_world.translation-target).length<.004,(fmt,stem,frame,ob.name,ob.matrix_world.translation,target)
    scene.frame_set(start+27)
    for wheel in wheels:
        ob=scene.objects[wheel["id"]]
        up=ob.matrix_world.to_3x3()@Vector((0,0,1))
        assert up.normalized().z<-.99,(fmt,stem,ob.name,up)


def check_tracks(scene,stem):
    if stem not in ("dreamlifter","a321_gear"): return
    meshes=[ob for ob in scene.objects if ob.type=="MESH"]
    fixed=[ob for ob in meshes if ob.name.startswith(("Track fixed","Flap track fairing ","Fixed flap track fairing"))
           and "tail" not in ob.name]
    aft=[ob for ob in meshes if ob.name.startswith(("Track aft","Flap track fairing tail ","Moving flap track fairing tail"))]
    panels=[ob for ob in meshes if ob.name.startswith("flap_") or (ob.parent and ob.parent.name.startswith(("flap_","tab_")) and "flap" in ob.name.lower() and "track" not in ob.name.lower() and "rail" not in ob.name.lower()) or
            (ob.name.startswith("control_surface_") and ob.parent.name.startswith("flap hinge"))]
    assert len(fixed)==len(aft)==(6 if stem=="a321_gear" else 8) and panels
    faces={o:[tuple(p.vertices) for p in o.data.polygons] for o in fixed+aft+panels}
    hits=defaultdict(list)
    for i in range(101):
        frame=1+60*i/100
        scene.frame_set(int(frame),subframe=frame-int(frame))
        trees={o:BVHTree.FromPolygons([o.matrix_world@v.co for v in o.data.vertices],f)
               for o,f in faces.items()}
        for ob in fixed+aft:
            for other in panels+(fixed if ob in aft else []):
                if trees[ob].overlap(trees[other]): hits[ob.name,other.name].append(i)
    for pair,steps in hits.items(): print("TRACK",pair,min(steps),max(steps))
    assert not hits,(stem,len(hits))
    print(stem,len(fixed),"track pairs clear of",len(panels),"flaps")


def check_export_poses(stem,rig,leaves,reversers,scale):
    """Compare the actual meshes after reopening both deliverables with the viewer's metre bounds."""
    bpy.ops.wm.open_mainfile(filepath=str(ROOT/f"models/blender/{stem}.blend"))
    scene=bpy.context.scene
    check_tracks(scene,stem)
    if stem=='an225':
        # The Mriya clip operates on its knees. A level-metre bounds
        # comparison misses the parent transform and the sliding ramp.
        from check_transport_motion import Rig
        rig225=Rig(json.loads((ROOT/'models/an225.json').read_bytes()))
        fps=scene.render.fps
        for fmt in ('blend','glb'):
            if fmt=='glb':
                bpy.ops.wm.read_factory_settings(use_empty=True)
                scene=bpy.context.scene
                scene.render.fps=fps
                bpy.ops.import_scene.gltf(filepath=str(ROOT/'models/glb/an225.glb'))
            for frame in (1,21,41,81,85,100,112,123,139,146,156,167,178,181):
                scene.frame_set(frame)
                access=max(0,min(1,(frame-100)/23,(178-frame)/22))
                flight=max(0,min(1,(frame-1)/40,(81-frame)/30))
                q=dict(crew_door=access,fan_cowl=access,loading=max(0,min(1,(frame-91)/55,(181-frame)/25)),
                       reverse=max(0,min(1,(frame-81)/4,(91-frame)/5)),slats=flight,spoilers=flight,gear=flight)
                for key in rig225.data:
                    if rig225.s[key]['channel'] not in q:continue
                    points,faces,_=rig225.at(key,q)
                    p=points[np.unique(faces)]*7
                    pts=[]
                    for mesh in scene.objects[key].children:
                        if mesh.type=='MESH':
                            used={idx for poly in mesh.data.polygons for idx in poly.vertices}
                            pts.extend(mesh.matrix_world@mesh.data.vertices[i].co for i in used)
                    v=np.asarray(pts)[:,[0,2,1]]
                    v[:,2]*=-1
                    err=max(abs(p.min(0)-v.min(0)).max(),abs(p.max(0)-v.max(0)).max())
                    assert err<.003,(key,frame,fmt,err)
        print(stem,'14 poses per format, including tilt and ramp')
        return
    start=scene.timeline_markers["Ground access"].frame
    fps=scene.render.fps
    reference={s["id"]:np.concatenate([decode(e,scale)[:,:,:3].reshape(-1,3) for e in s["e"]]) for s in leaves+reversers}
    for fmt in ("blend","glb"):
        if fmt=="glb":
            bpy.ops.wm.read_factory_settings(use_empty=True)
            scene=bpy.context.scene
            scene.render.fps=fps
            bpy.ops.import_scene.gltf(filepath=str(ROOT/f"models/glb/{stem}.glb"))
        check_running_gear(scene,rig,start,scale,stem,fmt)
        poses=[(start,0,leaves),(start+12,.5,leaves),(start+24,1,leaves),
               (start+54,.5,leaves),(start+66,0,leaves),(1,0,reversers),(start+87 if stem=="concorde" else 43,1,reversers)]
        if stem=="concorde":
            poses.extend([(start+66,0,reversers),(start+108,0,reversers)])
        for frame,u,group in poses:
            scene.frame_set(frame)
            for s in group:
                key=s["id"]
                mat=np.array(pose(rig,s,u,scale))
                p=reference[key]@mat[:3,:3].T+mat[:3,3]
                world=[]
                for ob in scene.objects[key].children:
                    if ob.type=="MESH":
                        world.extend(ob.matrix_world@v.co for v in ob.data.vertices)
                p2=np.asarray(world)[:,[0,2,1]]
                p2[:,2]*=-1
                error=np.abs(np.array([p.min(0)-p2.min(0),p.max(0)-p2.max(0)])).max()
                assert error<.003,(stem,fmt,key,frame,error)


def check(name):
    m=json.loads((ROOT/f"models/{name}.json").read_text(encoding="utf8"))
    scale=12/LENGTH["atr72" if name=="atr72f" else name]
    rig={s["id"]:s for s in m["surfaces"] if s.get("id")}
    leaves=[s for s in rig.values() if s["id"].startswith("access-") and s["e"]]
    reversers=[s for s in rig.values() if s["id"].startswith(("bucket-","sleeve-"))]
    assert leaves and m["meta"]["groundAccess"]
    def component(e):
        tris=decode(e,scale)[:,:,:3]
        v,idx=np.unique(tris.reshape(-1,3).round(6),axis=0,return_inverse=True)
        return v,idx.reshape(-1,3)
    def bv(v,f):
        return BVHTree.FromPolygons(v.tolist(),f.tolist(),all_triangles=True)
    fixed=[]
    moving_ids={s["id"] for s in leaves+reversers}
    for part,group in [*m["parts"].items(),*((s["id"],s["e"]) for s in rig.values() if s["id"] not in moving_ids)]:
        for i,e in enumerate(group):
            v,f=component(e)
            fixed.append((e.get("name",f"{part}/{i}"),v.min(0),v.max(0),bv(v,f)))
    failures=defaultdict(list)
    moving={}
    at_rest=[]
    for other in leaves+reversers:
        for mesh in other["e"]:
            v,f=component(mesh)
            at_rest.append((other["id"],v.min(0),v.max(0),bv(v,f)))
    steps=100
    for leaf in leaves+reversers:
        group=[component(e) for e in leaf["e"]]
        independent=[ob for ob in at_rest if rig[ob[0]]["channel"]!=leaf["channel"]]
        for i in range(steps+1):
            mat=np.array(pose(rig,leaf,i/steps,scale))
            for v,f in group:
                p=v@mat[:3,:3].T+mat[:3,3]
                lo,hi=p.min(0),p.max(0)
                tree=None
                for label,a,b,t in [*fixed,*moving.get(i,[]),*independent]:
                    if label==leaf["id"]: continue
                    if np.any(hi<a) or np.any(lo>b): continue
                    if tree is None: tree=bv(p,f)
                    if tree.overlap(t): failures[leaf["id"],label].append(i)
                if tree is None: tree=bv(p,f)
                moving.setdefault(i,[]).append((leaf["id"],lo,hi,tree))
    stem={"a321":"a321_gear","a321n":"a321neo","a320n":"a320neo","a319n":"a319neo"}.get(name,name)
    blob=(ROOT/f"models/glb/{stem}.glb").read_bytes()
    manifest=json.loads(blob[20:20+struct.unpack_from("<I",blob,12)[0]])
    nodes=manifest["nodes"]
    animated={c["target"]["node"] for a in manifest["animations"] for c in a["channels"]}
    for leaf in leaves+reversers:
        idx=next(i for i,n in enumerate(nodes) if n.get("name")==leaf["id"])
        assert idx in animated and nodes[idx].get("children"),(name,leaf["id"],"GLB rig")
    if not failures:
        check_export_poses(stem,rig,leaves,reversers,scale)
    print(name,len(leaves),"door and link groups;",len(reversers),"new reversers; sampled",steps+1,"positions; hits:",len(failures))
    for k,steps in failures.items(): print("HIT",k,min(steps),max(steps))
    return not failures

if __name__=="__main__":
    assert all([check(n) for n in sys.argv[sys.argv.index("--")+1:]])
