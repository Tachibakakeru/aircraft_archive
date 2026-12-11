"""Blender clearance scan of E195-E2 wheel bays, high-lift devices and fan ducts."""
import bpy
import math
from mathutils import Vector
from mathutils.bvhtree import BVHTree

scene=bpy.context.scene
meshes=[o for o in scene.objects if o.type=='MESH']
def named(prefix):
    return [o for o in meshes if o.name.startswith(prefix)]
def tree(o):
    return BVHTree.FromPolygons([o.matrix_world@v.co for v in o.data.vertices],
                                [p.vertices[:] for p in o.data.polygons])

# Check the actual glass, including left/right parity and clearance from the solid nose.
skin=tree(scene.objects['Pressure shell'])
for pane in ('Front windshield','Sliding side window'):
    left,right=[o for o in named(pane) if 'seal' not in o.name]
    def reflected_points(obj):
        return sorted((round(v.co.x,5),round(abs(v.co.y),5),round(v.co.z,5)) for v in obj.data.vertices)
    assert reflected_points(left)==reflected_points(right), pane
    for obj in (left,right):
        assert not skin.overlap(tree(obj)), obj.name
        for v in obj.data.vertices:
            hit,normal,_,distance=skin.find_nearest(v.co)
            assert (v.co-hit).dot(normal)>0 and distance<.025, obj.name
        if pane=='Sliding side window':
            points=[v.co for v in obj.data.vertices]
            assert max(p.z for p in points)-min(p.z for p in points)>.55
            assert max(p.x for p in points)-min(p.x for p in points)>1.2

gear=named(('nose tyre','R tyre','L tyre','nose hub','L hub','R hub','Upper oleo','Piston','Axle','Drag brace','Trailing link'))
doors=named(('main_door','nose_door'))
hull=named(('Pressure shell','Wing body','Wing torsion','Root trailing','Wheel bay shoulder'))
flaps=named('flap_')
tracks=named(('Moving flap track','Fixed flap track'))
pairs=[(g,o) for g in gear for o in doors+hull]
pairs += [(a,b) for a in flaps for b in tracks+named(('Rear spar','Wing torsion','aileron_','spoiler_','Engine pylon'))]
pairs += [(a,b) for a in flaps for b in doors+gear+named('Wheel bay shoulder')]
pairs += [(a,b) for a in named('Fixed flap track') for b in named('Moving flap track')]
pairs += [(a,b) for a in named('Swept fan') for b in named(('Fan duct','PW1900G inlet','Fan casing'))]
leaves=named(('Door skin','Handle '))
pairs += [(a,b) for a in leaves for b in named(('Pressure shell','Inner liner','Exit seal','Passenger window','Engine pylon'))]
pairs += [(a,b) for a in named('slat_') for b in named(('Wing torsion','Root nose','Pylon leading edge','Engine pylon','Swept raked tip'))]
pairs += [(a,b) for a in doors for b in doors if a.name<b.name]
pairs += [(a,b) for a in named('aileron_') for b in named(('Wing torsion','flap_','Swept raked tip'))]
pairs += [(a,b) for a in named('rudder') for b in named(('Vertical fin','Horizontal stabilizer','elevator_'))]
pairs += [(a,b) for a in named('elevator_') for b in named(('Horizontal stabilizer','Vertical fin'))]
pairs += [(a,b) for a in named('spoiler_') for b in named(('Wing torsion','flap_','aileron_'))]
pairs += [(a,b) for a in named('Fan cowl ') for b in named(('Nacelle spine','Fan casing','PW1900G inlet','Engine pylon','Translating sleeve','Wing torsion','slat_'))]
pairs += [(a,b) for a in named('Fan cowl ') for b in named('Fan cowl ') if a.name<b.name]
pairs += [(a,b) for a in named('Translating sleeve') for b in named(('Engine pylon','Reverser cascade','Core and exhaust','Fan casing'))]
objects={o for pair in pairs for o in pair}
fixed={o:tree(o) for o in objects if not o.get('joint')}
fail={}
def scan(frame):
    scene.frame_set(int(frame),subframe=frame%1)
    return scan_pose(frame)

def scan_pose(frame,check_pairs=pairs,posed=objects-fixed.keys()):
    trees=fixed|{o:tree(o) for o in posed}
    for a,b in check_pairs:
        if trees[a].overlap(trees[b]):
            fail.setdefault((a.name,b.name),[]).append(frame)
    return trees

for i in range(101):
    trees=scan(1+i*.6)
for wheel in named(('nose tyre','R tyre','L tyre')):
    for v in wheel.data.vertices:
        pos=wheel.matrix_world@v.co
        for direction in ((0,0,-1),(0,0,1),(0,1,0),(0,-1,0),(1,0,0),(-1,0,0)):
            assert any(trees[o].ray_cast(pos,Vector(direction))[0] is not None for o in hull+doors),('Visible wheel',wheel.name,pos,direction)
for i in range(1,201):
    scan(61+i*.6)
# The viewer also permits moving these controls separately, unlike the demonstration timeline.
def sweeps(group,first,last):
    samples=[]
    for step in range(21):
        frame=first+(last-first)*step/20
        scene.frame_set(int(frame),subframe=frame%1)
        samples.append([(o,tree(o)) for o in group])
    return samples

for group_a,group_b,travel_b in [
    (flaps,doors+gear+named('spoiler_'),(1,61)),
    (named('slat_')+named('Translating sleeve'),named('Fan cowl '),(121,142))
]:
    target=sweeps(group_b,*travel_b)
    for i,left in enumerate(sweeps(group_a,1,61)):
        for j,right in enumerate(target):
            for a,ta in left:
                for b,tb in right:
                    if ta.overlap(tb): fail.setdefault((a.name,b.name),[]).append((i,j))
steer=scene.objects['steer_nose']
for frame,degrees in [(61,0),(136,-76),(166,76),(181,0)]:
    scene.frame_set(frame)
    assert abs(math.degrees(steer.rotation_axis_angle[0])-degrees)<.01
# Independently sweep signed controls with their adjacent controls neutral and deployed.
# Record the true rig axis (mirrored surfaces rotate in opposite directions).
scene.frame_set(61)
signed=[(o,tuple(o.rotation_axis_angle)) for o in scene.objects if o.type=='EMPTY'
        and o.name.startswith(('aileron_','elevator_','rudder','trim_'))]
assert len(signed)==7
for frame in (1,61):
    for joint,(angle,*axis) in signed:
        scene.frame_set(frame)
        moving=set(joint.children_recursive)
        subset=[(a,b) for a,b in pairs if a in moving or b in moving]
        posed={o for pair in subset for o in pair if o not in fixed}
        for step in range(-50,51):
            joint.rotation_axis_angle=(angle*step/50,*axis)
            bpy.context.view_layer.update()
            scan_pose((frame,joint.name,step),subset,posed)
for names,steps in fail.items():
    print('HIT',*names,steps[0],steps[-1])
assert not fail, 'Overlapping parts'
print('Gear enclosure, nose steering and 301 poses clear;',len(pairs),'mesh pairs per pose')
