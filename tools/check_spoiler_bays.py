'''Validate deployed and stowed spoiler hardware directly on the encoded website models.
Run with Blender -b -P tools/check_spoiler_bays.py from the repository.
'''
import json
import struct
from pathlib import Path

import numpy as np
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from add_ground_access import decode

ROOT=Path(__file__).resolve().parents[1]/'models'
NAMES={'a321':'a321_gear','a319n':'a319neo','a320n':'a320neo','a321n':'a321neo'}


def motion(s,t):
    curve=s.get('motion')
    if curve:
        x,y=zip(*curve)
        t=float(np.interp(t,x,y))
    p=Vector(s['pv'])
    return Matrix.Translation(p)@Matrix.Rotation(t*s['angle'],4,Vector(s['ax']))@Matrix.Translation(-p)


def points(e):
    return [Vector(v[:3]) for v in decode(e,1).reshape(-1,5)]


def tree(v):
    return BVHTree.FromPolygons(v,[(i,i+1,i+2) for i in range(0,len(v),3)],all_triangles=True)


def check(path):
    m=json.loads(path.read_bytes())
    spec=m.get('surfaces',[])
    panels=[s for s in spec if s.get('channel')=='spoilers' or s.get('id','').startswith('spoiler-')]
    if not panels:
        return 0
    name=path.stem
    stem=NAMES.get(name,name)
    assert (ROOT/'blender'/(stem+'.blend')).exists()
    buf=(ROOT/'glb'/(stem+'.glb')).read_bytes()
    glb=json.loads(buf[20:20+struct.unpack_from('<I',buf,12)[0]])
    assert glb['animations'] and any('Hydraulic barrel' in n['name'] for n in glb['nodes'])
    assert all(not a.get('uri') or a['uri'].startswith('data:') for k in ('images','buffers') for a in glb.get(k,[]))
    # An-225's local wing frame moves together with the kneeling pivot.
    fixed=m['parts']['wing']+[e for s in spec if s['id']=='kneel-wing' for e in s['e']]
    legacy=m['meta'].get('spoilerBays')
    if legacy:
        hardware=[e for e in fixed if e.get('name') in ('Spoiler ribs','Hydraulic barrels','Hinge pins')]
        assert len(hardware)==3
    else:
        hardware=[e for e in fixed if np.allclose(e['c'][:3],(.34,.4,.30),atol=.001)]
        assert len(hardware)==len(panels),(name,len(hardware))
    fixtures=tree([v for e in hardware for v in points(e)])
    for panel in panels:
        verts=points(panel['e'][0])
        # ATR roll spoilers follow opposite signs of the aileron command.
        end=max(panel.get('motion',[(1,1)]),key=lambda point:abs(point[1]))[0]
        lift=motion(panel,end)
        assert max(((lift@p)-p).y for p in verts)>.01,(name,panel['id'])
        for step in range(101):
            mat=motion(panel,end*step/100)
            assert not fixtures.overlap(tree([mat@p for p in verts])),(name,panel['id'],step)
    # Do not let a transverse rectangular panel hang behind the deployed tyres.
    rig={s['id']:s for s in spec}
    if 'main_door_leg_L' in rig:
        for tag in 'LR':
            lid=rig['main_door_leg_'+tag]
            assert abs(lid['ax'][0])>.99
            mask=motion(lid,0)
            leg=[mask@v for v in points(lid['e'][0])]
            wheel=points(rig['wheel_'+tag+('' if 'wheel_'+tag in rig else '_aft')]['e'][0])
            assert min(v.y for v in leg)>np.mean([v.y for v in wheel])
            rim=rig[('main_door_inner_' if 'main_door_inner_'+tag in rig else 'well_arc_')+tag]
            assert rim['motion'][0][1]==rim['motion'][-1][1]==0
    print(name,legacy or len(panels),'panels, 101 settings, portable assets OK')
    return 1


if __name__=='__main__':
    print('Models checked:',sum(check(p) for p in sorted(ROOT.glob('*.json'))))
