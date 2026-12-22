"""Collision and motion regression for single-engine GA. Run inside each saved blend."""
import bpy, json, math
from pathlib import Path
from mathutils.bvhtree import BVHTree
from mathutils import Vector

scene=bpy.context.scene
path=Path(bpy.data.filepath)
model=json.loads((path.parents[1]/(path.stem+'.json')).read_bytes())
assert model['anchors']['vstab'][0] < -3 and all(abs(v[0])<=6 for v in model['anchors'].values())
rig=model['surfaces']
assert model['meta']['fixedGear'] and not any(s['channel']=='gear' for s in rig)
assert len([s for s in rig if s['channel']=='wheels'])==3
objs=[o for o in scene.objects if o.type=='MESH']
def find(*names):return [o for o in objs if o.name.startswith(names)]
assert len(find('Twisted blade'))==model['meta']['propellerBlades']
for o in objs:
    assert all(math.isfinite(k) for v in o.data.vertices for k in v.co),o.name
    assert not o.data.validate(verbose=False),o.name
scene.frame_set(1)
def bounds(o):
    pts=[o.matrix_world@Vector(v) for v in o.bound_box]
    return tuple((min(p[k] for p in pts),max(p[k] for p in pts)) for k in range(3))
def tree(o):
    return BVHTree.FromPolygons([o.matrix_world@v.co for v in o.data.vertices],[f.vertices[:] for f in o.data.polygons])
pairs=set()
def check(xs,ys):
    for x in xs:
        for y in ys:
            if x!=y and x.get('joint')!=y.get('joint'):pairs.add((x,y))
check(find('Trailing flap'),find('Fixed flap','Moving flap','Track ','Cabin','Door skin','Spoiler','Roll spoiler','Aileron','Front spar','Outboard box','Wing root','Lift strut','Inboard box','Rear post','Keel'))
check(find('Track nose','Fixed flap'),find('Moving flap','Track tail'))
check(find('Roll spoiler'),find('Front spar','Inboard box','Outboard box','Spoiler well'))
check(find('Aileron'),find('Tip cap','Outboard box','Front spar'))
check(find('Rudder'),find('Elevator','Stabilator','Anti-servo','Stabilizer'))
check(find('Elevator'),find('Stabilizer','Dorsal fin'))
check(find('Tyre'),find('Wheel pant','Spat cheek','Spat flash','Nose fork','Oleo','Keel','Wing root'))
check(find('Door skin','Canopy glazing'),find('Lift strut','Spring leg','Wing root','Front spar','Door skin','Windshield seal','Windscreen','Oil inspection','Cowl','Canopy glazing','Wing root','Rear post','Trailing flap','Jury strut','Wheel pant'))
check(find('Oil inspection'),find('Windscreen','Cooling inlet','Exhaust','Lower air scoop'))
check(find('Blade tip','Twisted blade','Blade marking'),find('Cowl','Cooling inlet','Induction opening','Intake bezel','Lower air scoop','Oil inspection'))
fixed={o for p in pairs for o in p if 'joint' not in o}
bb={o:bounds(o) for o in fixed}
geo={o:tree(o) for o in fixed}
# Explicitly sample simultaneous motion, both control directions, plus
# the opposite flap/door sequence for the interlocked Stationair.
def pose(s,x):
    if s.get('motion'):
        for (u,b),(v,t) in zip(s['motion'],s['motion'][1:]):
            if x<=v:return b+(t-b)*(x-u)/(v-u)
    return x
for r in rig:scene.objects[r['id']].animation_data_clear()
issues={}
for n in range(301):
    t=(n%101)/100
    if n>=202:t=(n-202)/98
    for r in rig:
        ch=r['channel']
        v=t
        if ch in ('rudder','ailerons','elevators','steer','trim'):v=2*t-1
        if n>=101 and ch in ('elevators','rudder','trim') and (ch=='rudder')==(n>=202):v=-v
        if ch in ('cabin_doors','service_door','crew_door','cargo_aft'):v=(t if n<101 else 1-t if n<202 else 0)
        if model['meta']['flapDoorLock'] and ch=='flaps' and n<202:v=0
        if ch=='reverse' and n<101 or ch=='pitch' and n>=101:v=0
        ob=scene.objects[r['id']]
        ob.rotation_axis_angle[0]=math.tau*t if r.get('rpm') else r['angle']*pose(r,v)
    bpy.context.view_layer.update()
    b=bb.copy();g=geo.copy()
    for o in find('Blade tip','Tyre'):
        assert min((o.matrix_world@v.co).z for v in o.data.vertices)> (-.002 if o.name.startswith('Tyre') else .055),(o.name,n,bounds(o))
    for x,y in pairs:
        if (x,y) in issues:continue
        for o in (x,y):
            if o not in b:b[o]=bounds(o)
        if any(m[0]>p[1] or p[0]>m[1] for m,p in zip(b[x],b[y])):continue
        for o in (x,y):
            if o not in g:g[o]=tree(o)
        if g[x].overlap(g[y]):issues[x,y]=n
for (x,y),n in issues.items():print('HIT',x.name,y.name,n)
assert not issues,len(issues)
print(path.stem,'301 poses clear',len(pairs),'pairs per pose')
