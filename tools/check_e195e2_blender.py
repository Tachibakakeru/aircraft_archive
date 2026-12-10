"""Blender clearance scan of E195-E2 wheel bays, high-lift devices and fan ducts."""
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

scene=bpy.context.scene
meshes=[o for o in scene.objects if o.type=='MESH']
def named(prefix):
    return [o for o in meshes if o.name.startswith(prefix)]
def tree(o):
    return BVHTree.FromPolygons([o.matrix_world@v.co for v in o.data.vertices],
                                [p.vertices[:] for p in o.data.polygons])

gear=named(('nose tyre','R tyre','L tyre','nose hub','L hub','R hub','Upper oleo','Piston','Axle','Drag brace'))
doors=named(('main_door','nose_door'))
hull=named(('Pressure shell','Wing body','Wing torsion','Root trailing','Wheel bay shoulder'))
flaps=named('flap_')
tracks=named(('Moving flap track','Fixed flap track'))
pairs=[(g,o) for g in gear for o in doors+hull]
pairs += [(a,b) for a in flaps for b in tracks+named(('Wing torsion','aileron_','spoiler_','Engine pylon'))]
pairs += [(a,b) for a in named('Fixed flap track') for b in named('Moving flap track')]
pairs += [(a,b) for a in named('Swept fan') for b in named(('Fan duct','PW1900G inlet','Fan casing'))]
objects={o for pair in pairs for o in pair}
fixed={o:tree(o) for o in objects if not o.get('joint')}
fail={}
for i in range(101):
    frame=1+i*.6
    scene.frame_set(int(frame),subframe=frame%1)
    trees=fixed|{o:tree(o) for o in objects-fixed.keys()}
    for a,b in pairs:
        if trees[a].overlap(trees[b]):
            fail.setdefault((a.name,b.name),[]).append(i)
for names,steps in fail.items():
    print('HIT',*names,min(steps),max(steps))
assert not fail, 'Overlapping parts'
for wheel in named(('nose tyre','R tyre','L tyre')):
    for v in wheel.data.vertices:
        pos=wheel.matrix_world@v.co
        assert any(trees[o].ray_cast(pos,Vector((0,0,-1)))[0] is not None for o in hull+doors),('Visible wheel',wheel.name,pos)
print('Gear enclosure and 101 poses clear;',len(pairs),'mesh pairs per pose')
