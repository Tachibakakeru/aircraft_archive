"""Measure the An-225 main door interfaces in the packed viewer model (metres)."""
from pathlib import Path
import json, sys
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
from check_fleet44_motion import pose, geometry, tree

def check():
    model=json.loads(Path('models/an225.json').read_bytes())
    ss={s['id']:s for s in model['surfaces']}
    doors=[(s['id'],e) for s in ss.values() for e in s['e']
           if '-MG-' in e.get('name','') and e['name'].endswith('Door')]
    assert len(doors)==28
    targets={}
    for e in ss['kneel-fuselage']['e']:
        if e['name'] not in ('UC-Blister','Fuselage'):continue
        v,f=geometry([e])
        targets[e['name']]=tree(v*7,f)
    assert len(targets)==2
    for e in ss['kneel-gear']['e']:
        if 'MG-WheelWell' not in e['name']:continue
        v,f=geometry([e])
        targets[e['name']]=tree(v*7,f)
    assert len(targets)==4
    # Front three legs are rigid, aft four have a steering parent.
    # A tyre-only sweep cannot detect stays entering the inner lining.
    legs={s['id']:[e for e in s['e'] if e['name'].startswith(('Strut L-MG','Strut R-MG'))]
          for s in ss.values()}
    legs={k:g for k,g in legs.items() if g}
    assert len(legs)==14
    for key,group in legs.items():
        v,f=geometry(group)
        for i in range(401):
            m=pose(ss,key,{'gear':i/400})
            b=tree((v@m[:3,:3].T+m[:3,3])*7,f)
            for name,t in targets.items():
                assert not t.overlap(b),(key,i,name)
    print('PASS: 14 main legs x 401 poses clear of liners and shell')
    panels={}
    residuals=[]
    for key,e in doors:
        v,f=geometry([e])
        panels[e['name']]=[]
        for i in range(401):
            q={'gear':i/400}
            m=pose(ss,key,q)
            points=(v@m[:3,:3].T+m[:3,3])*7
            b=tree(points,f)
            for n,t in targets.items():
                assert not t.overlap(b),(e['name'],i,n)
            panels[e['name']].append(points)
        # Measure the landing edge against the actual packed fairing.
        upper=e['name'].endswith('UDoor')
        for a in points[2 if upper else 0::3]:
            gap=targets['UC-Blister'].find_nearest(a)[3]
            assert .0003<gap<.0025,(key,'rim gap',gap)
            residuals.append(gap)
    # The two leaves move together along a shared fold. Their profiles
    # are extruded along X. Check both the fold gap and every adjacent bay.
    for side in 'LR':
        prev=None
        for n in range(1,8):
            u,l=(np.array(panels[f'{side}-MG-{n}-{suffix}Door']) for suffix in 'UL')
            gap=np.linalg.norm(u[:,0]-l[:,2],axis=1)
            assert gap.min()>.0007 and gap.max()<.002,(side,n,gap.min(),gap.max())
            if prev is not None:
                seam=prev-np.maximum(u[:,:,0].max(1),l[:,:,0].max(1))
                assert seam.min()>.001 and seam.max()<.004,(side,n,seam.min(),seam.max())
            prev=np.minimum(u[:,:,0].min(1),l[:,:,0].min(1))
    print('PASS: 28 leaves x 401 poses, closed landing edges %.3f to %.3f mm'
          %(min(residuals)*1000,max(residuals)*1000))
if __name__=='__main__':check()
