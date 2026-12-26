"""Blender -b -P tools/check_ga_steering.py. Check the packed nose gear rigs."""
from pathlib import Path
import sys, json
from math import atan2, degrees
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
from check_fleet44_motion import pose, geometry, ROOT

def check(k):
    m=json.loads((ROOT/(k+'.json')).read_bytes())
    rig={r['id']:r for r in m['surfaces']}
    linked=k in ('slingtsi','velise','kodiak900')
    assert bool(m['meta'].get('pedalSteering'))==linked
    assert rig['wheel_N']['parent']=='fork'
    assert all('parent' not in rig['wheel_'+side] for side in 'LR')
    fork,tyre=rig['fork'],rig['wheel_N']
    pivot=np.array(fork['pv'])
    axle=np.r_[tyre['pv'],1.]
    main=np.array(rig['wheel_L']['pv'])
    wheel=geometry(tyre['e'])[0]
    span=np.ptp(geometry(m['parts']['wing']+m['parts']['wingtip'])[0][:,2])
    arc=[]
    for i in range(-100,101):
        q={'steer':i/100,'rudder':-i/100 if linked else 0,'wheels':.37}
        mat=pose(rig,'wheel_N',q)
        centre=(mat@axle)[:3]
        axis=mat[:3,:3]@np.array(tyre['ax'])
        angle=degrees(atan2(-axis[0],-axis[2]))
        arc.append(angle)
        # Axle stays horizontal, at constant height, trailing the fork pivot.
        assert abs(axis[1])<1e-6 and abs(centre[1]-axle[1])<1e-6
        assert abs((centre-pivot)@axis)<1e-6 and abs(np.linalg.norm(centre-pivot)-np.linalg.norm(axle[:3]-pivot))<1e-6
        assert abs((wheel@mat[1,:3]+mat[1,3]).min())<.002
        if linked and i:
            # Positive fork turns left (-Z), trailing edge points left too.
            assert pose(rig,'rudder',q)[2,0]*i>0
        if abs(i)==100:
            if k in ('da40','kodiak900'):
                assert abs(abs(angle)-dict(da40=30,kodiak900=17)[k])<.001
            else:
                # Infer the instantaneous turn centre from the actual wheel axis.
                z=centre[2]+(main[0]-centre[0])*axis[2]/axis[0]
                expect=abs(main[2]) if k.startswith('rv') else span/2
                assert abs(z + i/100*expect)<.003,(k,z,expect)
    assert arc[100]==0 and np.min(np.diff(arc))>0 and abs(arc[0]+arc[-1])<.00001
    print('PASS',k,'201 poses',round(arc[-1],3),'deg')

if __name__=='__main__':
    for k in ('da40','kodiak900','rv10','rv14','slingtsi','velise'):check(k)
