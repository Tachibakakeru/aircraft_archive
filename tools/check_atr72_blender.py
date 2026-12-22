"""Test the exported ATR meshes and their viewer hinge curves in Blender background mode."""
from array import array
from base64 import b64decode
import json
import sys
from pathlib import Path

from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

model_id="atr72f" if sys.argv[-1]=="atr72f" else "atr72"
model=json.loads((Path(__file__).resolve().parents[1]/f"models/{model_id}.json").read_bytes())
rig=model["surfaces"]
assert sum("rpm" in s for s in rig)==2 and sum(s["channel"]=="pitch" for s in rig)==12
components=[]


def collect(entry,hinge):
    q,idx=array("H"),array("H")
    q.frombytes(b64decode(entry["q"]))
    idx.frombytes(b64decode(entry["i"]))
    verts=[Vector([q[i+j]*entry["qs"][j]+entry["qo"][j] for j in range(3)]) for i in range(0,len(q),3)]
    faces=[idx[i:i+3] for i in range(0,len(idx),3)]
    components.append((entry["name"],hinge,verts,faces))


for group in model["parts"].values():
    for e in group: collect(e,None)
for s in rig:
    for e in s["e"]: collect(e,s["id"])


def tree(v,f):
    return BVHTree.FromPolygons(v,f,all_triangles=True)


def transform(s,t):
    for (a,y),(b,z) in zip(s.get("motion",[]),s.get("motion",[])[1:]):
        if a<=t<=b:
            t=y+(t-a)*(z-y)/(b-a)
            break
    p=Vector(s["pv"])
    return Matrix.Translation(p)@Matrix.Rotation(s["angle"]*t,4,Vector(s["ax"]))@Matrix.Translation(-p)


points=[v for _,_,verts,_ in components for v in verts]
for axis,metres in enumerate((27.166,7.65,27.05)):
    extent=max(p[axis] for p in points)-min(p[axis] for p in points)
    assert abs(extent*27.166/12-metres)<.001
assert abs(min(p.y for p in points))<.0001
assert model["meta"]["takeoffFlaps"]==15/33
fixed={f"{n}-{i}":tree(v,f) for i,(n,h,v,f) in enumerate(components) if not h and
       (n.startswith("track-") or n.endswith((" bay end"," bay roof"," bay shoulder"," fixed keel")) or n in ("fuselage/fuselage","fuselage/bellyfairing"))}

hits={}
for step in range(101):
    matrices={}
    tyres,doors,flaps,aft,main_struts={},{},{},{},{}
    for s in rig:
        t=step/100 if s["channel"] in ("gear","flaps") else 0
        m=transform(s,t)
        matrices[s["id"]]=matrices[s["parent"]]@m if "parent" in s else m
    for i,(n,h,v,f) in enumerate(components):
        if not h: continue
        if n.endswith(".wheels"): target=tyres
        elif h in ("lgear","rgear"): target=main_struts
        elif "geardoor" in n or "ngeardr" in n: target=doors
        elif n.startswith("track-"): target=aft
        elif "/flap." in n: target=flaps
        else: continue
        target[n+str(i)]=tree([matrices[h]@p for p in v],f)
    assert len(tyres)==3 and len(doors)>=6 and len(flaps)==4 and len(aft)==8
    gear_obstacles={n:b for n,b in fixed.items() if not n.startswith("track")}
    for first,second in [(tyres,doors),(tyres,gear_obstacles),(main_struts,doors),(main_struts,gear_obstacles),
                         (flaps,aft),(flaps,{n:b for n,b in fixed.items() if n.startswith("track")}),
                         (aft,{n:b for n,b in fixed.items() if n.startswith("track")})]:
        for a,ta in first.items():
            for b,tb in second.items():
                if ta.overlap(tb):
                    hits.setdefault((a,b),[]).append(step)
for pair,steps in hits.items(): print(*pair,min(steps),max(steps))
assert not hits, f"{len(hits)} interfering pairs"
print("101 poses clear: three wheelsets, gear doors and hull, four flaps and eight split fairings.")

# From the side opposite the cargo opening, the pressure shell must occlude
# the entire liner. Collision tests alone miss a shelf protruding outside it.
hull=next(tree(v,f) for n,h,v,f in components if n=="fuselage/fuselage")
liner=[p for n,h,v,f in components if n.startswith("Baggage hold") for p in v]
for p in liner:
    eye=Vector((p.x,p.y,4))
    _,_,face,depth=hull.ray_cast(eye,Vector((0,0,-1)))
    assert face is not None and depth<(eye-p).length,("exposed cargo liner",p)
print("Main struts and axles clear throughout retraction; cargo liner occluded by the starboard skin.")

# With the gear up, a hole can expose the wheels even when no triangles clash.
# Cast towards the stowed parts from both sides, above, below and obliquely.
skin_vertices,skin_faces,stowed=[],[],[]
for name,h,v,f in components:
    posed=[matrices[h]@p for p in v] if h else v  # final sample of gear travel
    if h in ("lgear","rgear") or name.endswith(".wheels"):
        stowed.append((name,posed))
    elif not h or "geardoor" in name or "ngeardr" in name:
        offset=len(skin_vertices)
        skin_vertices.extend(posed)
        skin_faces.extend([[offset+i for i in face] for face in f])
closed_skin=tree(skin_vertices,skin_faces)
for direction in ((0,0,1),(0,0,-1),(0,1,0),(0,-1,0),(.3,.35,-1),(-.3,-.35,1)):
    ray=Vector(direction).normalized()
    for name,verts in stowed:
        for p in verts:
            depth=closed_skin.ray_cast(p+ray*5,-ray)[3]
            assert depth is not None and depth<5.00005,("visible gear",name,p,direction)
print("Closed gear checked for visibility from six directions.")

# Test individual tabs in their parent coordinate system. A common parent rotation
# cannot change separation, so this covers every combination with the main surface.
by_id={s["id"]:s for s in rig}
for s in rig:
    if s["channel"] not in ("rolltrim","pitchtrim","yawtrim"): continue
    parent_meshes=[tree(v,f) for _,h,v,f in components if h==s["parent"]]
    tab,=[(v,f) for _,h,v,f in components if h==s["id"]]
    v,f=tab
    for step in range(-50,51):
        matrix=transform(s,step/50)
        current=tree([matrix@p for p in v],f)
        assert not any(current.overlap(parent) for parent in parent_meshes),(s["id"],step)

def trailing_edge_dy(s,t):
    verts=[p for _,h,v,_ in components if h==s["id"] for p in v]
    trailing=min(verts,key=lambda p:p.x)
    return (transform(s,t)@trailing).y-trailing.y

for side in ("0","1"):
    aileron=by_id["aileron"+side]
    spoiler=by_id["spoiler-wing.middle"+side]
    elevator=by_id["elevator"+side]
    for t in (-1,1):
        dy=trailing_edge_dy(aileron,t)
        lift=trailing_edge_dy(spoiler,t)
        assert (lift>.01 if dy>0 else abs(lift)<1e-5),(side,t,dy,lift)
        assert t*trailing_edge_dy(elevator,t)<0
        assert abs(trailing_edge_dy(spoiler,t*2.5/14))<1e-5
    assert trailing_edge_dy(by_id["flap.inner"+side],1)<0
print("Four trim tabs clear over 101 settings. Opposed ailerons, spoiler threshold and elevator directions verified.")

# Adjacent fixed skins swept at every 1% from one stop to the other.
neighbors={"ailerons":("wing.outer","wing.middle"),"elevators":("hstab","vstab"),
           "rudder":("vstab","hstab"),"stairs":("fuselage/fuselage","Vestibule"),
           "cargo":("fuselage/fuselage","Baggage hold","Cargo ")}
fixed_skin=[(n,tree(v,f)) for n,h,v,f in components if not h]
for name,h,v,f in components:
    if not h: continue
    spec=by_id[h]
    channel=spec["channel"]
    if channel not in neighbors: continue
    low=0 if channel in ("cargo","stairs") else -1
    near=[(n,b) for n,b in fixed_skin if n.startswith(neighbors[channel])]
    for step in range(101):
        mat=transform(spec,low+(1-low)*step/100)
        moving=tree([mat@p for p in v],f)
        for n,b in near:
            assert not moving.overlap(b),(name,n,step)
print("101 poses clear for flight controls against adjacent fixed wing/tail skins and both doors against their liners.")

# The swept disc is a body of revolution. Compare axial/radial bounds first,
# then check the actual blade triangles at intermediate pitch and azimuth.
from math import tau
for rotor in (by_id["lprop"],by_id["rprop"]):
    pivot=Vector(rotor["pv"])
    axis=Vector(rotor["ax"])
    blades=[(by_id[h],v,f) for n,h,v,f in components if h and by_id[h].get("parent")==rotor["id"]]
    assert len(blades)==6
    at_rest=[p for _,v,_ in blades for p in v]
    radius=max((p-pivot).cross(axis).length for p in at_rest)
    assert abs(2*radius*27.166/12-3.93)<.002
    for step in range(21):
        for blade,v,f in blades:
            move=transform(blade,step/20)
            posed=[move@p for p in v]
            max_radius=max((p-pivot).cross(axis).length for p in posed)
            assert pivot.y-max_radius>0  # all azimuths above ground
            x0,x1=min(p.x for p in posed),max(p.x for p in posed)
            for n,h,fv,ff in components:
                if h or not ("/engine" in n or n=="fuselage/fuselage"): continue
                candidates=[face for face in ff if max(fv[i].x for i in face)>=x0 and min(fv[i].x for i in face)<=x1]
                if not candidates: continue
                # Vertical strip outside the full disc cannot touch a blade at any azimuth.
                candidates=[face for face in candidates if min(fv[i].z for i in face)<=pivot.z+max_radius and
                            max(fv[i].z for i in face)>=pivot.z-max_radius]
                if not candidates: continue
                other=tree(fv,candidates)
                for phase in range(12):
                    spin=Matrix.Rotation(phase*tau/12,3,axis)
                    swept=tree([pivot+spin@(p-pivot) for p in posed],f)
                    assert not swept.overlap(other),(blade["id"],n,step,phase)
print("Twelve blades verified over pitch and azimuth against nacelles, fuselage and ground.")

def sweep_surface(hinge,lo):
    spec=by_id[hinge]
    entries=[(v,f) for _,h,v,f in components if h==hinge]
    verts=[]
    faces=[]
    for v,f in entries:
        offset=len(verts)
        faces.extend([[i+offset for i in face] for face in f])
        verts.extend(v)
    return [tree([mat@p for p in verts],faces) for mat in
            (transform(spec,lo+(1-lo)*i/20) for i in range(21))]

rudder=sweep_surface("rudder",-1)
for side in ("0","1"):
    elevator=sweep_surface("elevator"+side,-1)
    outer=sweep_surface("flap.outer"+side,0)
    aileron=sweep_surface("aileron"+side,-1)
    for i in range(21):
        for j in range(21):
            assert not elevator[i].overlap(rudder[j]),("tail controls",side,i,j)
            assert not outer[i].overlap(aileron[j]),("wing controls",side,i,j)
print("Both tail and outboard wing control pairs clear at 21 x 21 independent settings per side.")
