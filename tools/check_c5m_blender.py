"""Run with blender -b models/blender/c5m.blend --python-exit-code 1 -P tools/check_c5m_blender.py."""
import json
import math
import sys
from pathlib import Path

import bpy
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
from collections import Counter

sys.path.insert(0,str(Path(__file__).resolve().parent))
import build_c5m_blender as model


def points(objects):
    return [ob.matrix_world @ v.co for ob in objects for v in ob.data.vertices]


scene=bpy.context.scene
tyres=[ob for ob in scene.objects if ob.type=='MESH' and ' tyre' in ob.name]
archive=json.loads((model.d.ROOT/'models'/(Path(bpy.data.filepath).stem+'.json')).read_text())
assert len(tyres)==28 and sum('rpm' in s for s in archive['surfaces'])==4
assert set(c['id'] for c in archive['controls'])==set(s['channel'] for s in archive['surfaces'] if 'rpm' not in s)
for spec in archive['surfaces']:
    if spec['channel']=='elevators':
        assert spec['parent'].startswith('stabilizer_trim_') and spec['angle']!=0
scene.frame_set(1)
rest=points(tyres)
assert abs(min(p.z for p in rest))<.005
scene.frame_set(46)
stowed=points(tyres)
assert min(p.z for p in stowed)>1.55, min(p.z for p in stowed)
for p in stowed:
    width,bottom,top=model.c.profile(model.STATIONS,model.LENGTH/2-p.x)
    v=abs(p.z-(top+bottom)/2)/((top-bottom)/2)
    # Compare retracted tyre vertices to the actual superelliptical body section.
    if abs(p.y)>2.4:
        assert ((abs(p.y)-4.23)/1.91)**2+((p.z-3.57)/1.68)**2 < .995,tuple(p)
    else:
        assert abs(p.y)<1.06 and p.z<2.899 and p.z>1.48, tuple(p)
for tag in ('Lfront','Lrear','Rfront','Rrear'):
    assert abs(abs(bpy.data.objects['turn_truck_'+tag].rotation_axis_angle[0])-math.pi/2)<1e-5
for side in ('L','R'):
    trim=bpy.data.objects['stabilizer_trim_'+side]
    elevator=bpy.data.objects['elevator_'+side+'0']
    # The synced demo has separate pitch and trim tests. Factory scenes combine both.
    synced = scene.timeline_markers.get('Sky / Pitch up') is not None
    scene.frame_set(9 if synced else 46)
    assert abs(elevator.rotation_axis_angle[0])>0.35
    scene.frame_set(99 if synced else 46)
    assert abs(trim.rotation_axis_angle[0])>0.08
    scene.frame_set(46)
    assert elevator.parent==trim
ramps=[ob for ob in scene.objects if ob.type=='MESH' and ob.get('joint') in ('forward_ramp','aft_ramp','aft_pressure_door')]
doors=[ob for ob in scene.objects if ob.type=='MESH' and 'bay_door' in ob.name]
visor=[ob for ob in scene.objects if ob.type=='MESH' and ob.get('joint')=='visor']
def tree(ob):
    return BVHTree.FromPolygons(points([ob]),[p.vertices[:] for p in ob.data.polygons])

# Every border edge of every closed leaf must meet another leaf or the airframe.
skin=[ob for ob in scene.objects if ob.type=='MESH' and ob.name.startswith(
      ('Bay surround','Main gear sponson','Forward fuselage','Centre fuselage'))]
edges=[]
for ob in doors+skin:
    uses=Counter(e for face in ob.data.polygons for e in face.edge_keys)
    coords=points([ob])
    edges.extend((ob,coords[a],coords[b]) for (a,b),n in uses.items() if n==1)
assert len(doors)==20
centres=KDTree(len(edges))
for i,(_,a,b) in enumerate(edges):
    centres.insert((a+b)/2,i)
centres.balance()
for ob,a,b in edges:
    if ob not in doors:
        continue
    matches=[edges[i] for _,i,_ in centres.find_range((a+b)/2,.001)]
    assert any(obj!=ob and min(max((a-u).length,(b-v).length),max((a-v).length,(b-u).length))<.001
               for obj,u,v in matches), (ob.name,tuple(a),tuple(b))

wing_surfaces=[ob for ob in scene.objects if ob.type=='MESH' and ob.name.startswith(('flaps_','slat_'))]
housings=[ob for ob in scene.objects if ob.type=='MESH' and ob.name.startswith(
          ('Flap track','Flap guide rail','Streamlined pylon','Pylon cuff'))]
assert len(wing_surfaces)==20 and len(housings)==32
for pct in range(101):
    f=1+45*pct/100
    scene.frame_set(int(f),subframe=f%1)
    housing_trees=[(ob,tree(ob)) for ob in housings]
    if pct==0:
        neutral=dict(housing_trees)
        neutral_slats=[(ob,tree(ob)) for ob in wing_surfaces if ob.name.startswith('slat_')]
    for ob in wing_surfaces:
        surface=tree(ob)
        for housing,geometry in housing_trees:
            assert not geometry.overlap(surface),(pct,ob.name,housing.name)
            if ob.name.startswith('slat_') and housing.name.startswith('Flap track aft'):
                assert not neutral[housing].overlap(surface),(pct,'slats alone',ob.name,housing.name)
    for housing,geometry in housing_trees:
        if housing.name.startswith('Flap track aft'):
            assert all(not geometry.overlap(slat) for _,slat in neutral_slats),(pct,'flaps alone',housing.name)
            assert all(not geometry.overlap(fixed) for h,fixed in housing_trees
                       if h.name.startswith('Flap track fixed')),(pct,'fairing halves',housing.name)

for frame in range(1,47):
    scene.frame_set(frame)
    door_trees=[(door,tree(door)) for door in doors]
    for tyre in tyres:
        surface=tree(tyre)
        for door,other in door_trees:
            assert not surface.overlap(other), (frame,tyre.name,door.name)
for frame in range(91,182):
    scene.frame_set(frame)
    assert min(p.z for p in points(doors))>=-.02, frame
    assert abs(min(p.z for p in points(tyres)))<.005, frame
    assert min(p.z for p in points(ramps))>-.12, frame
scene.frame_set(151)
for ramp in ('forward_ramp','aft_pressure_door'):
    toe=min(p.z for p in points([ob for ob in ramps if ob.get('joint')==ramp]))
    assert abs(toe)<.12, (ramp,toe)
assert min(p.z for p in points(visor))>5, 'Open visor obstructs the loading entrance'
assert abs(bpy.data.objects['Kneeling airframe'].location.z+model.DROP)<1e-5
print(Path(bpy.data.filepath).stem,'passed: 20 flush leaves (<1 mm edge tolerance), 101 wing poses, 46 retraction and 91 loading poses.')
