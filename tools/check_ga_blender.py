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
if path.stem in ('kodiak900','c208','c208b'):
    # Include each pilot window. Both Cessnas have a forward swinging
    # lower cargo panel, distinct from the starboard airstair.
    panes=find('Side window')
    expected=8 if path.stem=='c208b' else 6
    for side in (-1,1):
        assert sum(o.data.vertices[0].co.y*side>0 for o in panes)==expected
    assert sum(o.get('joint')=='upper_L' for o in panes)==2
    lower=next(s for s in rig if s['id']=='lower_L')
    if path.stem!='kodiak900':
        assert abs(lower['angle']+math.pi)<1e-5 and lower['ax'][1]>.999
        assert sum(o.get('joint')=='upper_R' for o in panes)==1
    else:
        assert len(find('Exhaust sleeve'))==2
    assert bool(find('Locker cover'))==(path.stem!='c208')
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
check(find('Trailing flap','Flaperon'),find('Fixed flap','Moving flap','Track ','Cabin','Door skin','Spoiler','Roll spoiler','Aileron','Front spar','Outboard box','Wing root','Lift strut','Inboard box','Rear post','Keel','Tip cap'))
check(find('Track nose','Fixed flap'),find('Moving flap','Track tail'))
check(find('Roll spoiler'),find('Front spar','Inboard box','Outboard box','Spoiler well'))
check(find('Aileron'),find('Tip cap','Outboard box','Front spar'))
check(find('Rudder'),find('Elevator','Stabilator','Anti-servo','Stabilizer'))
check(find('Elevator'),find('Stabilizer','Dorsal fin'))
check(find('Tyre'),find('Wheel pant','Spat cheek','Spat flash','Nose fork','Oleo','Keel','Wing root'))
check(find('Door skin','Baggage door','Canopy glazing','Locker cover'),find('Locker floor','Locker header','Locker partition','Ventral pod','Fixed glazing','Lift strut','Spring leg','Wing root','Front spar','Door skin','Windshield seal','Windscreen','Oil inspection','Cowl','Canopy glazing','Wing root','Rear post','Trailing flap','Jury strut','Wheel pant'))
check(find('Oil inspection'),find('Windscreen','Cooling inlet','Exhaust','Lower air scoop'))
check(find('Locker cover'),find('Spring leg','Leg fillet','Wheel pant','Keel','Lift strut','Locker fairing'))
check(find('Spat end'),find('Tyre','Nose fork','Spring leg'))
check(find('Door skin','Airstair'),find('Side skin','Leg fillet','Locker cover','A pillar','Cantrail','Ventral pod','Floor spar'))
check(find('Blade tip','Twisted blade','Blade marking'),find('Cowl','Cooling inlet','Induction opening','Intake bezel','Lower air scoop','Oil inspection'))
if path.stem=='explorer':
    assert len(find('Brake cover'))==2 and len(find('Wheel pant crown'))==3
    check(find('Brake cover','Lift plate','Airbrake link'),find('Brake well','Inner panel','Outer panel','Rear box','Front spar','Flaperon','Side window','Door skin'))
    check(find('Side window','Door grip'),find('Wing root','Front spar','Flaperon','Rear box'))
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
base={r['id']:scene.objects[r['id']].location.copy() for r in rig}
scale=max(v.co.x for o in objs for v in o.data.vertices)/6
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
        if 'travel' in r:
            x,y,z=r['travel']
            ob.location=base[r['id']]+Vector((x,-z,y))*scale*pose(r,v)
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
