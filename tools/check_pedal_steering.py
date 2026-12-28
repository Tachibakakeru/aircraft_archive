"""Blender -b -P tools/check_pedal_steering.py from the repository root.

Sweep full fork travel on updated and extended steering rigs.
Allow only existing attachment contacts at the pivot. The King Air's
inclined pivot is checked by mesh pair rather than by triangle index.
"""
from pathlib import Path
from base64 import b64decode
import sys, math, json
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
from check_fleet44_motion import pose,geometry,tree,ROOT
def face_names(entries):
    # BVH face indices follow geometry()'s concatenated triangle order.
    return np.repeat([e.get('name', '') for e in entries],
                     [len(b64decode(e['i']))//(3*e['iw']) for e in entries])

ranges = dict(tbm910=28, tbm960=28, kodiak100=55, c182t=35, m700=30,
              archerlx=20, archerdx=20, kingair360=12, kingair360er=12, p2012stol=30)
for k,angle in ranges.items():
    m=json.loads((ROOT/(k+'.json')).read_bytes())
    rig={s['id']:s for s in m['surfaces']}
    key=next(s['id'] for s in rig.values() if s['channel']=='steer')
    fork=rig[key]
    if k=='c182t':
        names=[e['name'] for e in fork['e']]
        assert 'Steering collar' in names and 'Oleo' in names
        assert sum(n.startswith('Torque scissors') for n in names)==4
    fork['angle']=math.copysign(math.radians(angle),fork['angle'])
    fixed=sum(m['parts'].values(),[])+[e for s in rig.values() if s['id'] not in (key,'wheel_N') for e in s['e']]
    v,f=geometry(fixed)
    bvh=tree(v,f)
    for part in [key,'wheel_N']:
        hits={};levels=[]
        inclined=k in ('kingair360','kingair360er') and part==key
        if inclined:
            moving,static=face_names(rig[part]['e']),face_names(fixed)
        v,f=geometry(rig[part]['e'])
        for i in range(-100,101):
            t=pose(rig,part,{'steer':i/100})
            pos=v@t[:3,:3].T+t[:3,3]
            h=tree(pos,f).overlap(bvh)
            if inclined:
                hits[i]={(moving[a],static[b]) for a,b in h}
                assert hits[i]<={('Oleo','Hydraulic ram')}, (k,part,i,hits[i])
            else:
                hits[i]={j for _,j in h}
            levels.append(pos[:,1].min())
        if part=='wheel_N':
            assert not any(hits.values()), (k,part,'tyre contacts fixed geometry')
            assert np.ptp(levels)<.002, (k,part,'vertical motion')
        else:
            assert not (set.union(*hits.values())-hits[0]), (k,part,'new contact')
        print(k,part,'floor delta', round(np.ptp(levels),5),'fixed overlaps neutral',len(hits[0]),'max',max(map(len,hits.values())),'new',len(set.union(*hits.values())-hits[0]),flush=True)
