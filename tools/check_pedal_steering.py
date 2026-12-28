"""Blender -b -P tools/check_pedal_steering.py from the repository root.

Sweep the ranges that exceed the stock fork travel. Static attachment
contacts at the pivot are allowed, new contact faces are not.
"""
from pathlib import Path
import sys, math, json
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
from check_fleet44_motion import pose,geometry,tree,ROOT
for k,angle in [('tbm910',28),('tbm960',28),('kodiak100',55)]:
    m=json.loads((ROOT/(k+'.json')).read_bytes())
    rig={s['id']:s for s in m['surfaces']}
    fork=rig['fork']; fork['angle']=math.copysign(math.radians(angle),fork['angle'])
    fixed=sum(m['parts'].values(),[])+[e for s in rig.values() if s['id'] not in ('fork','wheel_N') for e in s['e']]
    v,f=geometry(fixed)
    bvh=tree(v,f)
    for part in ['fork','wheel_N']:
        hits={};levels=[]
        v,f=geometry(rig[part]['e'])
        for i in range(-100,101):
            t=pose(rig,part,{'steer':i/100})
            pos=v@t[:3,:3].T+t[:3,3]
            h=tree(pos,f).overlap(bvh)
            hits[i]=set(j for _,j in h)
            levels.append(pos[:,1].min())
        if part=='wheel_N':
            assert not any(hits.values()), (k,part,'tyre contacts fixed geometry')
            assert np.ptp(levels)<.002, (k,part,'vertical motion')
        else:
            assert not (set.union(*hits.values())-hits[0]), (k,part,'new contact')
        print(k,part,'floor delta', round(np.ptp(levels),5),'fixed overlaps neutral',len(hits[0]),'max',max(map(len,hits.values())),'new',len(set.union(*hits.values())-hits[0]),flush=True)
