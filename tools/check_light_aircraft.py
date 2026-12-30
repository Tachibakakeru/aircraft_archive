"""Blender -b models/blender/<id>.blend -P tools/check_light_aircraft.py"""

import json, sys
from pathlib import Path
import bpy
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
from light_specs import TYPES, LINES

from build_bizjets import JETS
id = Path(bpy.data.filepath).stem
if id in JETS:
    from check_bizjets import check
    check(id,100)
    raise SystemExit(0)
if id in ('da50','m700','tbm910','tbm960','denali','pc12pro'):
    from check_tourers import check
    check(id,100)
    raise SystemExit(0)
spec = TYPES[id]
model = json.loads((Path(bpy.data.filepath).parents[1] / (id + ".json")).read_text("utf8"))
rig = {s["id"]: s for s in model["surfaces"]}
assert len(rig) == len(model["surfaces"])
assert sum(s["channel"] == "wheels" for s in rig.values()) == 3
assert sum("rpm" in s for s in rig.values()) == (3 if id in ("f900lx","f8x") else 2 if spec.turbine else 1)
assert sum(s["channel"] == "flaps" for s in rig.values()) == spec.flaps * 2
assert ("leg_N" in rig) == (id != "pilot100i")


def local(v, scale=1):
    return Vector((v[0], -v[2], v[1])) * scale


def pose(t, steer=0):
    result = {None: Matrix.Identity(4)}
    for k, s in rig.items():
        f = t
        for (l, u), (r, v) in zip(s.get("motion", []), s.get("motion", [])[1:]):
            if l <= t <= r:
                f = u + (v - u) * (t - l) / (r - l)
                break
        if id in LINES and s["channel"] in ("elevators","rudder","ailerons","trim"):
            f=2*t-1
        if s["channel"] in ("steer", "wheels"):
            f = steer if s["channel"] == "steer" else 0
        p = local(s["pv"], spec.size[0] / 12)
        transform = (
            result[s.get("parent")]
            # viewer.js and the keyed Blender object both translate the pivot
            # in its parent frame. Per-mesh slides below remain local.
            @ Matrix.Translation(p+local(s.get('travel',(0,0,0)),spec.size[0]/12)*f)
            @ Matrix.Rotation(s["angle"] * f, 4, local(s["ax"]))
            @ Matrix.Translation(-p)
        )
        slides = {(tuple(e["slide"]), e["slideEnd"]) for e in s["e"] if "slide" in e}
        if slides:
            assert len(slides) == 1 and all("slide" in e for e in s["e"])
            delta, end = slides.pop()
            transform @= Matrix.Translation(local(delta, spec.size[0] / 12) * min(1, t / end))
        result[k] = transform
    return result


scene = bpy.context.scene
scene.frame_set(1)
objs = [o for o in scene.objects if o.type == "MESH"]


def group(*names):
    return [o for o in objs if o.name.startswith(names)]


assert len(group("Tyre")) == (5 if id=='pc24' else 6 if id in ("c750","c750p","citationlat","citationlong","praetor500e","praetor600e","f900lx","f8x","f10x","f2000lxs","f6x") else 3)
for loc, width, orient, role in spec.doors:
    tag = 'L' if orient > 0 else 'R'
    expected = role + tag
    if loc < (spec.glass[1]+spec.glass[-1])/2 < loc+width:
        glass = group('Cockpit side '+tag)
        assert len(glass)==4 and all(ob.get('joint')==expected for ob in glass), id
    if role != 'cabin_doors' or id not in ('m350','m500','m700','tbm910','tbm960'):
        count = sum(loc<s<loc+width for s,_ in spec.windows)
        panes = [ob for ob in group('Cabin window '+tag) if ob.get('joint')==expected]
        assert len(panes)==4*count, (id, expected, count)


def baked(obs):
    by = {}
    for o in obs:
        vs, fs = by.setdefault(o.get("joint"), ([], []))
        i = len(vs)
        vs.extend(v.co.copy() for v in o.data.vertices)
        fs.extend(tuple(i + n for n in p.vertices) for p in o.data.polygons)
    return by


def tree(data, matrices):
    verts = []
    faces = []
    for k, (v, f) in data.items():
        i = len(verts)
        m = matrices[k]
        verts.extend(m @ pt for pt in v)
        faces.extend([tuple(i + x for x in face) for face in f] if i else f)
    return BVHTree.FromPolygons(verts, faces)


groups = {
    "flap": group("Flap panel"),
    "rail": group("Fixed rail"),
    "canoe": group("Moving canoe"),
    "spar": group("Rear spar"),
    "brake": group("Brake leaf"),
    "ram": group("Actuator"),
    "wheel": group("Tyre", "Hub", "Fork", "Shock body", "Scissors", "Oleo"),
    "door": group("Nose bay leaf", "Sequenced inner door", "Leg shield", "Sliding shield"),
    "rudder": group("Rudder"),
    "elevator": group("Elevator", "Anti-servo tab"),
    "wing": [o for o in objs if o.get("partId") == "wing" and not o.get("joint")],
    "prop": group("Twisted blade"),
    "cover": group("Inspection hatch", "Cowl fastener"),
    "hatch": [o for o in objs if o.get("joint", "").startswith("cabin_doors")],
    "upper": [o for o in objs if o.get("joint", "").startswith("service_door")],
    "fan": group("Fan cowl"),
    "case": group("Fan casing"),
    "pylon": group("Engine pylon"),
    "hold": [o for o in objs if o.get("joint", "").startswith("cargo_aft")],
    "engine": [o for o in objs if o.get("partId") == "engine"],
}
pairs = [
    ("flap", "rail"),
    ("flap", "canoe"),
    ("canoe", "rail"),
    ("flap", "spar"),
    ("brake", "ram"),
    ("wheel", "door"),
    ("rudder", "elevator"),
    ("prop", "cover"),
    ("fan", "pylon"),
    ("fan", "case"),
    ("upper", "hatch"),
    ("flap", "hatch"), ("hold","wing"), ("hatch","wing"), ("hold","flap"),
    ("brake", "flap"),
]
if id in ("citationlong", "citationlat"):
    for name in ("Luggage jamb", "Luggage sill", "Luggage lining", "Luggage webbing",
                 "Luggage runner", "Wing belly fairing", "Cabin loft"):
        groups[name] = group(name)
        assert groups[name], name
        pairs.append(("hold", name))
    pairs.extend([("hold", "wing"), ("hold", "flap"), ("hold", "brake")])
if spec.turbine:
    pairs.append(("hold", "engine"))
else:
    groups["equipment"] = group("Powerplant ")
    groups["edge"] = group("Access rim", "Access jamb")
    groups["cowling"] = [o for o in group("Cabin loft") if o["partId"] == "engine"]
    assert groups["equipment"] and groups["edge"] and groups["cowling"]
    pairs.extend([("cover", "edge"), ("cover", "cowling"), ("cover", "equipment"),
                  ("cover", "hold"), ("wheel", "equipment"), ("door", "equipment")])
if id in LINES:
    groups.update(tyres=group("Tyre","Hub"), bays=group("Nose well roof","Well side","Bulkhead",
                  "Main wheel pocket","Wheel arch","Firewall","Cabin loft","Wing belly fairing"))
    pairs.extend([('tyres','bays'),('tyres','wing'),('tyres','flap'),('tyres','canoe')])
    groups.update(mguard=group('Leg shield','Sliding shield'), inboard=group('Sequenced inner door'),
                  pocket=group('Main wheel pocket','Wheel arch'),strut=group('Shock body','Oleo','Fork'))
    pairs.extend([('mguard','wing'),('mguard','pocket'),('inboard','wing'),('inboard','pocket'),
                  ('inboard','mguard'),('strut','wing'),('strut','pocket')])
    groups.update(fin=group('Fin'), plane=group('Tailplane'),ail=group('Aileron'),
                  tips=group('Tip fairing'),windscreen=group('Windshield '),
                  pilot=[o for o in objs if o.get("joint", "").startswith("crew_door")])
    pairs.extend([('rudder','fin'),('elevator','plane'),('ail','tips'),('ail','flap'),
                  ('pilot','windscreen'),('hold','brake'),('hatch','brake')])
if id in ("cj1","cj2","cj3","cj4"):
    groups.update(aft_shell=group("Cabin loft"),link_pin=group("Drag link"),hinge=group("Fin hinge"))
    pairs.extend([("rudder","aft_shell"),("link_pin","pocket"),("link_pin","wing"),
                  ("link_pin","mguard"),("rudder","hinge")])
pairs = [(x, y) for x, y in pairs if groups[x] and groups[y]]
tables = {k: baked(groups[k]) for pair in pairs for k in pair}
static = {k: tree(data, pose(0)) for k, data in tables.items() if set(data) == {None}}
if id == 'citationlat':
    angles = model['meta']['noseSteering']
    assert angles == dict(tiller=81, pedals=7, limit=85)
    assert abs(rig['steer']['angle'] * 180 / 3.141592653589793 - angles['tiller']) < .001
    assert rig['leg_N']['motion'][1][0] >= .15  # Steering is neutral before folding.
    axle = baked([o for o in objs if o.get('joint') in ('steer', 'wheel_N')])
    obstacles = baked(group('Nose bay leaf', 'Cabin loft', 'Nose bay wall'))
    assert set(axle) == {'steer','wheel_N'} and group('Nose bay leaf') and group('Cabin loft')
    fixed = tree(obstacles, pose(0))
    for degree in range(-angles['limit'], angles['limit'] + 1):
        assert not fixed.overlap(tree(axle, pose(0, degree / angles['tiller']))), (id, degree)
    print('PASS nose steering, -85 to +85 degrees')

errors = {}
for n in range(101):
    m = pose(n / 100)
    trees = {k: static.get(k) or tree(v, m) for k, v in tables.items()}
    for x, y in pairs:
        if trees[x].overlap(trees[y]):
            if '--detail' in sys.argv and (x,y) not in errors:
                for u in groups[x]:
                    tu=tree(baked([u]),m)
                    for v in groups[y]:
                        if tu.overlap(tree(baked([v]),m)):
                            print('PAIR',u.name,v.name,n,flush=True)
            errors.setdefault((x, y), []).append(n)
for pair, t in errors.items():
    print("Contact", pair, min(t), max(t), len(t))
assert not errors, id
print("PASS", id, len(pairs), "pairs x 101 poses")
