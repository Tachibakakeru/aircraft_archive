"""Blender clearance scan of E-Jets, 737 MAX, C919, A330neo and A350-1000 wheel bays, high-lift devices and fan ducts."""
import bpy
import math
from mathutils import Vector
from mathutils.bvhtree import BVHTree

scene=bpy.context.scene
max_series="krueger_L_0" in scene.objects
e175="e175" in bpy.data.filepath
neo=any(m in bpy.data.filepath for m in ('a338','a339'))
short='a338' in bpy.data.filepath
wide=neo or 'a35k' in bpy.data.filepath
comac='c919' in bpy.data.filepath
twins=wide or comac
from pathlib import Path
fleet_id=Path(bpy.data.filepath).stem
business=fleet_id in ("cl3500","global8000","g400","g800","g500","g600","g700","global5500","global6500","global7500","cl650")
if fleet_id=='c909f':fleet_id='c909'
new=fleet_id in ('b78x','b779','b77f','b763f','c909')
if new:wide=fleet_id!='c909'
meshes=[o for o in scene.objects if o.type=='MESH']
def named(prefix):
    return [o for o in meshes if o.name.startswith(prefix)]
def tree(o):
    return BVHTree.FromPolygons([o.matrix_world@v.co for v in o.data.vertices],
                                [p.vertices[:] for p in o.data.polygons])

# Check the actual glass, including left/right parity and clearance from the solid nose.
skin=tree(scene.objects['Pressure shell'])
for pane in (('Front windshield','Sliding side window','Aft quarter window') if (wide and fleet_id!='b78x') or fleet_id=='c909' or fleet_id=='cl650' else ('Front windshield','Sliding side window')):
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
            assert max(p.z for p in points)-min(p.z for p in points)>(.38 if business else .5 if max_series else .55)
            assert max(p.x for p in points)-min(p.x for p in points)>(.45 if business else .60 if max_series or wide or new else 1.2)

if fleet_id in ('b77f','b779'):
    # Six discrete surrounds. Check the complete assembly at both cheeks.
    assert len(named('Surround '))==6
    for ob in named(('Surround ','Wiper blade','Wiper arm')):
        assert not skin.overlap(tree(ob)),ob.name
    for side in (-1,1):
        panes=[]
        for prefix in ('Front windshield','Sliding side window','Aft quarter window'):
            pane,=[o for o in named(prefix) if 'seal' not in o.name and side*o.data.vertices[0].co.y>0]
            panes.append(tree(pane))
        assert not any(a.overlap(b) for j,a in enumerate(panes) for b in panes[:j])

if fleet_id in ('e175','e190e2','e195e2'):
    half=5 if e175 else 4.92
    for tag in 'LR':
        verts=[v.co for obj in meshes if obj.name in ('Horizontal stabilizer '+tag,'Stabilizer tip '+tag,'Stabilizer inboard '+tag) for v in obj.data.vertices]
        def chord(y):
            xs=[v.x for v in verts if abs(abs(v.y)-y)<1e-4]
            return max(xs)-min(xs)
        assert abs(max(abs(v.y) for v in verts)-half)<1e-4
        root=chord(.34)+.34*(chord(.34)-chord(half))/(half-.34)
        assert abs(half*(root+chord(half))-23.25)<.002

gear=named(('nose tyre','R tyre','L tyre','nose hub','L hub','R hub','Upper oleo','Piston','Axle','Drag brace','Trailing link'))
doors=named(('main_door','nose_door','Cheek '))
hull=named(('Pressure shell','Wing body','Wing torsion','Root trailing','Wheel bay shoulder'))
flaps=named('flap_')
tracks=named(('Moving flap track','Fixed flap track'))
pairs=[(g,o) for g in gear for o in doors+hull]
pairs += [(a,b) for a in flaps for b in tracks+named(('Rear spar','Wing torsion','aileron_','spoiler_','Engine pylon'))]
pairs += [(a,b) for a in flaps for b in doors+gear+named('Wheel bay shoulder')]
pairs += [(a,b) for a in named('Fixed flap track') for b in named('Moving flap track')]
pairs += [(a,b) for a in named('Swept fan') for b in named(('Fan duct','PW1900G inlet','CF34 inlet','Fan casing'))]
leaves=named(('Door skin','Handle '))
pairs += [(a,b) for a in leaves for b in named(('Pressure shell','Inner liner','Exit seal','Passenger window','Engine pylon'))]
pairs += [(a,b) for a in named('slat_') for b in named(('Wing torsion','Root nose','Pylon leading edge','Engine pylon','Swept raked tip'))]
pairs += [(a,b) for a in doors for b in doors if a.name<b.name]
pairs += [(a,b) for a in named('aileron_') for b in named(('Wing torsion','flap_','Swept raked tip'))]
pairs += [(a,b) for a in named('rudder') for b in named(('Vertical fin','Horizontal stabilizer','elevator_'))]
pairs += [(a,b) for a in named('elevator_') for b in named(('Horizontal stabilizer','Vertical fin','Stabilizer tip ','Stabilizer inboard '))]
pairs += [(a,b) for a in named('spoiler_') for b in named(('Wing torsion','flap_','aileron_'))]
pairs += [(a,b) for a in named('Fan cowl ') for b in named(('Stationary cowl ring','Nacelle spine','Fan casing','PW1900G inlet','Engine pylon','Translating sleeve','Wing torsion','slat_'))]
pairs += [(a,b) for a in named('Fan cowl ') for b in named('Fan cowl ') if a.name<b.name]
pairs += [(a,b) for a in named('Translating sleeve') for b in named(('Engine pylon','Reverser cascade','Core and exhaust','Fan casing'))]
if e175 or max_series:
    pairs += [(a,b) for a in gear+doors for b in named('Wheel rim')]
    pairs += [(a,b) for a in named('Wheel rim outer') for b in flaps+tracks]
if max_series:
    assert len(named('krueger_'))==4 and len(flaps)==8
    assert len(named('Moving flap track'))==8
    pairs += [(a,b) for a in named('krueger_') for b in named(('Root nose','Fan cowl ','Engine pylon','Wing torsion'))]
    pairs += [(a,b) for a in named('slat_')+named('aileron_') for b in named(('Upper winglet','Lower foil'))]
    pairs += [(a,b) for a in named('Swept fan') for b in named('LEAP-1B inlet')]
    pairs += [(a,b) for a in flaps if '_aft' in a.name for b in flaps if '_aft' not in b.name]
if business:
    # Both ends of each pylon must engage fixed geometry. Moving fan covers
    # and sleeves cannot act as the engine support at any setting.
    for tag in 'LR':
        mount=tree(scene.objects['Engine pylon '+tag])
        assert mount.overlap(skin),('detached pylon',tag)
        host='Exhaust cone ' if fleet_id=='cl650' else 'Bypass duct '
        assert mount.overlap(tree(scene.objects[host+tag])),('detached engine',tag)
    if fleet_id!='cl650':
        assert len(named('Cabin window'))==4*dict(g400=5,g800=8,global8000=14,cl3500=6,g500=7,g600=7,g700=10,global5500=11,global6500=13,global7500=15)[fleet_id]
        assert len(named('Aft quarter window'))==0
        pairs += [(a,b) for a in named('Door skin') for b in named(('Cabin window','Exit outline','Dorsal radome','Fan cowl '))]
        pairs += [(a,b) for a in named('Fan cowl ') for b in named(('Pressure shell','Vertical fin','Dorsal radome'))]
        pairs += [(a,b) for a in named('rudder') for b in named(('Rudder cap','Rudder heel','T tail fairing'))]
    assert len(named(('L tyre','R tyre','nose tyre')))==6
    assert not named('Truck beam') and len(tracks)==12
    if fleet_id.startswith('global'):
        assert len(named('Trailing link'))==4
        assert len(named('spoiler_'))==(10 if fleet_id in ('global7500','global8000') else 12)
        assert len(named('slat_'))==(8 if fleet_id in ('global7500','global8000') else 10)
    else:
        assert len(named('spoiler_'))==(6 if fleet_id=='cl650' else 8)
    assert len(named('Target door'))==(0 if fleet_id=='cl650' else 4)
    pairs += [(a,b) for a in named('Target door') for b in named(('Target door','Tailpipe','Bypass duct','Engine pylon')) if a!=b]
    pairs += [(a,b) for a in named('Airstair tread') for b in hull+gear]
if new:
    assert len(named('spoiler_'))==dict(b779=14,b77f=14,b78x=14,b763f=12,c909=8)[fleet_id]
    assert len(tracks)==(12 if not wide else 16)
    assert len(named(('L tyre','R tyre','nose tyre')))==dict(b779=14,b77f=14,b78x=10,b763f=10,c909=6)[fleet_id]
    assert len(named('Spinner spiral '))==(0 if fleet_id=='c909' else 2)
    assert all(o.parent.name.startswith('fan_') for o in named('Spinner spiral '))
    if fleet_id=='b779':
        scene.frame_set(151)
        span=2*max(abs((o.matrix_world@v.co).y) for o in named('Swept raked tip') for v in o.data.vertices)
        print('Folded wingspan',span)
        assert abs(span-64.85)<.003,span
        scene.frame_set(1)
if business or new:
    pairs += [(a,b) for a in gear+named(('Truck beam','Brake cap ')) for b in doors+hull+named(('Keel','Rear spar','Fixed flap track'))]
    pairs += [(a,b) for a in leaves for b in named(('Door skin','Wing body','Wing torsion','Fan cowl ')) if a.get('joint')!=b.get('joint')]
    pairs += [(a,b) for a in named('Swept raked tip') for b in named(('Wing torsion','slat_','aileron_'))]
    pairs += [(a,b) for a in named('Fan cowl ') for b in named(('Pressure shell','Horizontal stabilizer','Swept fan','Pylon leading edge'))]
    pairs += [(a,b) for a in named('aileron_') for b in named('Rear spar')]
    pairs=list(dict.fromkeys(pairs))
if twins:
    assert len(named('spoiler_'))==(12 if neo else 14 if wide else 10)
    assert len(named('slat_'))==(14 if neo else 12 if wide else 10)
    assert len(named('Moving flap track'))==len(named('Fixed flap track'))==(8 if neo else 6)
    assert len(named(('L tyre','R tyre','nose tyre')))==(10 if neo else 14 if wide else 6)
    assert len(named(('main_door_inner_','main_door_leg_','main_door_hinge_')))==6 and len(named('nose_door_'))==4
    pairs+=[(a,b) for a in named(('Brake cap','Hub recess','Truck beam')) for b in doors+hull]
    pairs+=[(a,b) for a in gear for b in named(('Keel','Rear spar','Fixed flap track'))]
    pairs+=[(a,b) for a in named('droop_') for b in named(('Wing torsion','slat_','Engine pylon','Root nose'))]
    pairs+=[(a,b) for a in named('aileron_') for b in named('aileron_') if a.name<b.name]
    pairs+=[(a,b) for a in named(('Swept fan','Fan cowl ')) for b in named(('LEAP-1C inlet','Trent XWB-97 inlet','Trent 7000 inlet'))]
    pairs+=[(a,b) for a in leaves for b in named(('Door skin','Wing body','Wing torsion')) if a.get('joint')!=b.get('joint')]
    # Wing-root roof must not cut through the upper rear spar. Trace the
    # fixed skin itself, excluding the visual liner inside the wheel bay.
    root_skin=[tree(o) for o in named(('Rear spar','Wing torsion','Root trailing'))]
    for tag in 'LR':
        sign=1 if tag=='L' else -1
        for y in ((3.62,4.5,5.45) if wide else (2.31,3.05,3.8)):
            for dx in (-.22,.16):
                origin=Vector(((.56 if short else -.215 if neo else -.219 if wide else .7015)+dx,y*sign,12))
                hits=[p.z for t in root_skin if (p:=t.ray_cast(origin,Vector((0,0,-1)))[0])]
                assert hits and max(hits)>(4.75 if neo else 4.9 if wide else 3.18),(tag,origin,hits)
        centre=scene.objects[('Truck beam ' if neo else 'Axle ')+tag]
        def midpoint(ob):
            return sum((v.co for v in ob.data.vertices),Vector())/len(ob.data.vertices)
        assert abs(midpoint(scene.objects['Axle nose']).x-midpoint(centre).x-(22.18 if short else 25.375 if neo else 32.484 if wide else 13.4685))<.001
        assert abs(abs(midpoint(centre).y)-(5.342 if neo else 5.367 if wide else 3.81))<.001
if neo:
    assert len(named('Spinner spiral '))==2
    assert all(o.parent.name.startswith('fan_') for o in named('Spinner spiral '))
    assert max(abs(v.co.y) for o in named('Swept raked tip') for v in o.data.vertices)==32
    for step in (0,.065,.145,1):
        scene.frame_set(int(1+60*step),subframe=(60*step)%1)
        for tag in 'LR':
            truck=scene.objects['bogie_'+tag]
            assert abs(math.degrees(truck.rotation_axis_angle[0])-(14 if step==.065 else 0))<.01
            if step==.065:
                assert scene.objects['wheel_'+tag+'_front'].matrix_world.translation.z > scene.objects['wheel_'+tag+'_aft'].matrix_world.translation.z
    scene.frame_set(1)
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

guides=[]
for rod in named('Slat guide '):
    _,_,side,idx=rod.name.split('.')[0].split()
    slat,=named(f'slat_{side}_{idx}')
    box,=named('Wing torsion box '+side)
    guides.append((rod,slat,box))
if max_series or 'e190e2' in bpy.data.filepath or e175:
    assert len(guides)==16
for i in range(101):
    trees=scan(1+i*.6)
    for rod,slat,box in guides:
        for end,host in [(0,slat),(10,box)]:
            centre=sum((v.co for v in rod.data.vertices[end:end+10]),Vector())/10
            pos=rod.matrix_world@centre
            if any(trees[host].ray_cast(pos,Vector((0,0,z)))[0] is None for z in (-1,1)):
                fail.setdefault((rod.name,host.name),[]).append(i)
    for ob in doors+named('Wheel rim outer'):
        if min((ob.matrix_world@v.co).z for v in ob.data.vertices)<.04:
            fail.setdefault(('Ground',ob.name),[]).append(i)
for wheel in named(('nose tyre','R tyre','L tyre')):
    for v in wheel.data.vertices:
        pos=wheel.matrix_world@v.co
        if (max_series or e175) and not wheel.name.startswith('nose'):
            # E175 and 737 main tyres form part of the underside when stowed.
            assert 1.19<pos.z<2.15 and abs(pos.y)<(1 if e175 else 1.60),(wheel.name,pos)
            continue
        for direction in ((0,0,-1),(0,0,1),(0,1,0),(0,-1,0),(1,0,0),(-1,0,0)):
            if not any(trees[o].ray_cast(pos,Vector(direction))[0] is not None for o in hull+doors+named('Keel')):
                fail.setdefault(('Visible wheel',wheel.name),[]).append((pos,direction))
if new or business:
    sleeve=named(('Translating sleeve','Target door'))
    components=[pair for pair in pairs if pair[0] in sleeve]
    for i in range(101):
        frame=229+18*i/100
        scene.frame_set(int(frame),subframe=frame%1)
        scan_pose(frame,components,sleeve)
    for pose in (229,247,283,301):
        scene.frame_set(pose)
        for panel in named('Translating sleeve'):
            assert abs(panel.location.length-(0 if pose in (229,301) else abs(panel['slide'][0])))<.001
for i in range(1,201):
    scan(61+i*.6)
if 'shrink_link_L' in scene.objects or 'e175' in bpy.data.filepath:
    scene.frame_set(1)
    def axle(tag):
        ob=scene.objects['Axle '+tag]
        return sum((ob.matrix_world@v.co for v in ob.data.vertices),Vector())/len(ob.data.vertices)
    wheelbase,track=(18.34,5.72) if max_series else (11.40,5.20)
    assert abs(axle('nose').x-axle('L').x-wheelbase)<.001
    assert abs(axle('L').y-axle('R').y-track)<.001
    for tag in ('nose','L','R'):
        assert abs(min((ob.matrix_world@v.co).z for ob in named(tag+' tyre') for v in ob.data.vertices))<.003
        assert abs(scene.objects['wheel_'+tag].rotation_axis_angle[0])<.001
    scene.frame_set(61)
    assert abs(scene.objects['wheel_L'].rotation_axis_angle[0]-math.tau)<.001
if 'shrink_link_L' in scene.objects:
    for side in ('L','R'):
        axle=scene.objects['Axle '+side]
        def centre(frame):
            scene.frame_set(frame)
            return sum((axle.matrix_world@v.co for v in axle.data.vertices),Vector())/len(axle.data.vertices)
        rest=centre(1)
        extension=rest.z-centre(6).z
        assert abs(extension-.229)<.004 and (centre(10)-rest).length<.001,extension
        assert (centre(116)-centre(6)).length<.001
        print('MAX 10 semi-lever extension (m)',side,round(extension,4))
if max_series:
    # Physical opening, independent of the slider: the door must clear the
    # loading path, with its upper edge anchored and the lower edge inboard.
    for key,nominal in [('cargo_fwd',.89),('cargo_aft',.84)]:
        leaf=scene.objects['Door skin '+key]
        grip=scene.objects['Handle '+key]
        def points(ob):
            return [ob.matrix_world@v.co for v in ob.data.vertices]
        scene.frame_set(121)
        closed=points(leaf)
        upper=max(closed,key=lambda p:p.z)
        bottom=min(closed,key=lambda p:p.z)
        sill=bottom.z-.012
        last=bottom.y
        for i in range(101):
            frame=121+.21*i
            scene.frame_set(int(frame),subframe=frame%1)
            panel=points(leaf)
            assert (panel[closed.index(upper)]-upper).length < .022,(key,i,'upper edge')
            y=panel[closed.index(bottom)].y
            assert y>=last-.0001,(key,i,'outward motion')
            last=y
        clearance=min(p.z for p in panel+points(grip))-sill
        assert abs(clearance-nominal)<.004,(key,clearance)
        assert abs(panel[closed.index(bottom)].z-panel[closed.index(upper)].z)<.004,key
        assert last-bottom.y>.40,key
        print(key,'usable height (m)',round(clearance,4))
# The viewer also permits moving these controls separately, unlike the demonstration timeline.
def sweeps(group,first,last):
    samples=[]
    for step in range(21):
        frame=first+(last-first)*step/20
        scene.frame_set(int(frame),subframe=frame%1)
        samples.append([(o,tree(o)) for o in group])
    return samples

for group_a,group_b,travel_b in [
    (flaps,doors+gear+named(('spoiler_','Wheel rim outer')),(1,61)),
    (named('slat_')+named('krueger_')+named('Translating sleeve'),named('Fan cowl '),(121,142))
]:
    target=sweeps(group_b,*travel_b)
    for i,left in enumerate(sweeps(group_a,1,61)+(sweeps(named('Translating sleeve'),229,247) if (new or business) and group_a!=flaps else [])):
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
assert len(signed)==(9 if wide or fleet_id in ('global7500','global8000') else 7)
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
if fleet_id in ('e175','e190e2','e195e2'):
    scene.frame_set(61)
    # Coupled pitch travel: the elevator axis follows the tilting tailplane.
    for trim in range(-5,6):
        for elevator in range(-23,24):
            for joint,(_, *axis) in signed:
                if joint.name.startswith(('elevator_', 'trim_')):
                    deg=elevator if joint.name.startswith('elevator_') else trim
                    joint.rotation_axis_angle=(math.radians(deg),*axis)
            bpy.context.view_layer.update()
            for leaf in named('elevator_'):
                assert not skin.overlap(tree(leaf)),(leaf.name,trim,elevator)
    print('517 combined trim and elevator settings clear of the pressure shell')
for names,steps in fail.items():
    print('HIT',*names,steps[0],steps[-1])
assert not fail, 'Overlapping parts'
print('Gear enclosure, nose steering and 301 poses clear;',len(pairs),'mesh pairs per pose')
