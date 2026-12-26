"""Blender background check of the web model's flap-track clearance across the slider."""
from array import array
from base64 import b64decode
import json
from pathlib import Path

from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

model = json.loads((Path(__file__).resolve().parents[1]/"models/a359.json").read_bytes())


def meshes(entries):
    result = []
    for e in entries:
        q, idx = array("H"), array("H" if e["iw"]==2 else "I")
        q.frombytes(b64decode(e["q"]))
        idx.frombytes(b64decode(e["i"]))
        verts = [Vector([q[i+j]*e["qs"][j]+e["qo"][j] for j in range(3)]) for i in range(0,len(q),3)]
        faces = [idx[i:i+3] for i in range(0,len(idx),3)]
        result.append((verts,faces,Vector(e.get("slide",[0,0,0]))))
    return result


def surface_tree(geometry,t=0,hinge=None):
    transform = Matrix.Identity(4)
    if hinge:
        p = Vector(hinge["pv"])
        transform = Matrix.Translation(p) @ Matrix.Rotation(hinge["angle"]*t,4,Vector(hinge["ax"])) @ Matrix.Translation(-p)
    verts,faces = [],[]
    for points,triangles,slide in geometry:
        offset=len(verts)
        faces.extend(tuple(offset+i for i in tri) for tri in triangles)
        verts.extend(transform @ (p+slide*t) for p in points)
    return BVHTree.FromPolygons(verts,faces,all_triangles=True)


# The native model carries each track tail inside its own flap hinge.
# Separate the panel from the fairing for independent checks at the same pose.
if any(s['id']=='flap_L_0' for s in model['surfaces']):
    fixed={e['name']:surface_tree(meshes([e])) for e in model['parts']['wing']
           if e['name'].startswith('Fixed flap track fairing')}
    aft=[(e['name'],s,meshes([e])) for s in model['surfaces'] for e in s['e']
         if e['name'].startswith('Moving flap track fairing tail')]
    surfaces=[(s,meshes([e for e in s['e'] if not e['name'].startswith('Moving flap')]))
              for s in model['surfaces'] if s['channel'] in ('flaps','slats')
              and s['id'].startswith(('flap_', 'slat_', 'droop_'))]
    assert len(fixed)==len(aft)==6 and len(surfaces)==18
    for j in range(101):
        moving={n:surface_tree(g,j/100,s) for n,s,g in aft}
        for n,b in moving.items():
            for f,a in fixed.items():assert not b.overlap(a),(n,f,j)
        for s,g in surfaces:
            panel=surface_tree(g,j/100,s)
            for n,b in (fixed|moving).items():assert not b.overlap(panel),(n,s['id'],j)
    print("101 positions: 6 fixed, 6 moving, 18 wing panels clear")
    raise SystemExit(0)

fixed = {e["name"]:surface_tree(meshes([e])) for e in model["parts"]["wing"]
         if e.get("name","").startswith("Track fixed ")}
moving = [(s,meshes(s["e"])) for s in model["surfaces"] if s["channel"] in ("flaps","slats")]
assert len(fixed)==6 and sum(s["id"].startswith("track-aft-") for s,_ in moving)==6
assert sum(s["id"].startswith("flap") for s,_ in moving)==4
hits = {}
for step in range(101):
    shells = dict(fixed)
    panels = {}
    for hinge,geometry in moving:
        name = hinge["id"]
        tree = surface_tree(geometry,step/100,hinge)
        (shells if name.startswith("track-aft-") else panels)[name]=tree
    for name,tree in shells.items():
        targets = panels | fixed if name.startswith("track-aft-") else panels
        for target,other in targets.items():
            if tree.overlap(other):
                hits.setdefault((name,target),[]).append(step)
for pair,steps in hits.items():
    print(*pair,min(steps),max(steps))
assert not hits, f"{len(hits)} intersecting pairs"
print("101 positions: both wings, six fixed and six moving fairings clear")
