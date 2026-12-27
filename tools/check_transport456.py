"""Blender -b -P tools/check_transport456.py -- dreamlifter a321n
Check final site meshes incl. cross-channel poses; flag new interfaces.
"""
import json, sys, csv
from pathlib import Path
from collections import Counter
import numpy as np
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from check_transport_motion import Rig, ROOT, geometry
from check_legacy_interfaces import LENGTH

def check(k):
    model = json.loads((ROOT/(k+'.json')).read_bytes())
    rig = Rig(model)
    scale = LENGTH[k]/12
    labels = Counter(e['name'].split('.')[0] for group in
                     [*model['parts'].values(), *(s['e'] for s in rig.s.values())] for e in group)
    assert model['meta']['revision'] == 456
    vertices = np.vstack([rig.static[0], *(v[0] for v in rig.data.values())])*scale
    span = np.ptp(vertices, axis=0)
    print(k,'envelope', span, 'ground',vertices[:,1].min(),flush=True)
    assert np.allclose(span, (71.68,21.54,64.4) if k=='dreamlifter' else (44.51,11.76,35.8),atol=.025)
    assert abs(vertices[:,1].min())<.003
    if k=='dreamlifter':
        assert labels['LCF lock pin']==21 and labels['Lock eye']==42
        assert labels['PW4062 blade']==152 and labels['Main flap']==labels['Aft flap']==4
        assert model['meta']['groundAccess']
        for a in (.13,.16,1):
            q={'swingtail':a}
            shift=rig.at('latch_pins',q)[0]-rig.data['latch_pins'][0]
            assert np.allclose(shift*scale,[.205,0,0],atol=.0002)
            if a<1:
                assert np.allclose(rig.at('swing_fuselage',q)[0],rig.data['swing_fuselage'][0])
        # Verify the four fixed upper shrouds cover the closed gap at
        # several stations on either side. A missing panel gives no collision.
        wing = rig.enclosure([name for name in rig.data if rig.s[name]['part']=='wing'], {})
        for side in (-1,1):
            for y in (6,9,14,16,19,21):
                le = 21.819-2.52+.873*y
                te = 40.692-2.52+.047*y+.524*max(0,y-11.39)
                hinge = .861 if y<11 else .788
                for u in np.linspace(.004,.035,14):
                    x=71.68/2-(le+(te-le)*(hinge-u))
                    origin=Vector((x,14,side*y))/scale
                    hit=wing.ray_cast(origin,Vector((0,-1,0)),10/scale)
                    assert hit[2] is not None,('uncovered flap slot',side,y,u)
        # A lip sealed by a polygon across the fuselage can pass ordinary collision checks.
        shell=rig.enclosure([], {})
        for y in (-1.,0.,1.):
            for z in (6.5,8.,9.5):
                hit=shell.ray_cast(Vector((71.68/2-50,z,-y))/scale, Vector((1,0,0)),30/scale)
                assert hit[2] is None,('blocked cargo loading path',hit)
    else:
        assert labels['Seat back']==labels['Tray table']==210
        assert labels['Inboard chine']==2
        # The centre aisle is clear above the floor all the way to the divider.
        for z in (3.422,3.74,4.20,4.80):
            hit=rig.hull[0].ray_cast(Vector((22.255-5.75,z,0))/scale,Vector((-1,0,0)),29.93/scale)
            assert hit[2] is None,('blocked passenger aisle',hit)
    # Static surfaces get no BVH checks against each other in Rig.sweep().
    # Separate the structural root from the floor before motion checks.
    for items in model['parts'].values():
        for e in items:
            if not e['name'].startswith(('Wing torsion box','Belly fillet')):continue
            xyz=geometry([e])[0]*scale
            half_width,level=(3.03,5.07) if k=='dreamlifter' else (1.73,3.345)
            assert not np.any((abs(xyz[:,2])<half_width)&(xyz[:,1]>level)),e['name']
    # Ray-cast from the stowed tyres, excluding the entire wheel assembly.
    # Otherwise a wheel could occlude itself after emerging through a door.
    wheels={name for name in rig.data if any('tyre' in e['name'].lower() for e in rig.s[name]['e'])}
    assert len(wheels)==(9 if k=='dreamlifter' else 3)
    stowed={'gear':1}
    solid=rig.enclosure(rig.data.keys()-wheels,stowed)
    for name in sorted(wheels):
        pts,faces,labels=rig.at(name,stowed)
        tyres=pts[np.unique(faces[['tyre' in n.lower() for n in labels]])]
        for direction in ((0,-1,0),(0,1,0),(0,0,-1),(0,0,1)):
            misses=sum(solid.ray_cast(Vector(p),Vector(direction))[2] is None for p in tyres)
            assert not misses,(name,direction,misses)
    print(k,len(wheels)*2,'tyres enclosed in four directions',flush=True)
    if '--geometry' in sys.argv:return
    rig.sweep(100)
    # Other controls are deliberately kept away from zero during these sweeps.
    combinations=[('flaps',dict(slats=1,spoilers=1,ailerons=-1)),
                  ('flaps',dict(slats=1,spoilers=.5,ailerons=1)),
                  ('gear',dict(flaps=1,slats=1)), ('fan_cowl',dict(reverse=1)),
                  ('trim',dict(elevators=1,rudder=-1)),('trim',dict(elevators=-1,rudder=1))]
    if k=='dreamlifter':
        combinations.extend([('swingtail',dict(trim=u,rudder=u,elevators=-u,cargo_aft=1)) for u in (-1,1)])
    for ch, fixed in combinations:
        for t in np.linspace(rig.channels[ch],1,51):
            rig.sample({**fixed,ch:t},ch+' combined',t,rig.dependencies[ch])
    table=ROOT/'blender/transport456-contacts.csv'
    if '--report' in sys.argv:
        print(*sorted(rig.report(lambda *pair: False)),sep='\n')
        return
    with table.open(encoding='utf8') as stream:
        allowed={tuple(row[1:5]) for row in csv.reader(stream) if row[0]==k and row[5]}
    unexpected=rig.report(lambda *pair: pair in allowed)
    assert not unexpected,sorted(unexpected)
    assert not allowed-rig.contacts.keys(), ('stale contacts',allowed-rig.contacts.keys())

if __name__=='__main__':
    for key in sys.argv[sys.argv.index('--')+1:]:
        if not key.startswith('--'):check(key)
