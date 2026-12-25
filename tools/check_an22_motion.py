"""Blender -b -P tools/check_an22_motion.py -- [subdivisions]

Exercise exported parts, including all seven pairs of retraction stays.
The model is an interpretation of UR-09307, not a maintenance reference.
"""
import itertools
import sys
import json
from pathlib import Path

import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
from check_transport_motion import Rig, geometry, tree, pose, ROOT
from check_fleet44_motion import attachment_issues
from fleet44 import TYPES

L,B,H=TYPES['an22'].size
SCALE=L/12
AXLES=('N','L0','L1','L2','R0','R1','R2')


def check_structure(m):
    s={r['id']:r for r in m['surfaces']}
    assert len(s)==len(m['surfaces']) and all(i['e'] for i in s.values())
    assert set(m['anchors'])==set(m['parts']) and all(m['parts'].values())
    fixed=[e for group in m['parts'].values() for e in group]
    v,f=geometry(fixed+[e for r in s.values() for e in r['e']])
    dims=np.ptp(v,axis=0)*SCALE
    print('SIZE',dims,len(f),'triangles',len(s),'pivots',flush=True)
    assert np.isfinite(v).all() and f.min()>=0 and f.max()<len(v)
    issues=attachment_issues(m['parts'])
    if abs(v[:,1].min())>.001:issues.add('Ground')
    if not np.allclose(dims,[L,H,B],atol=.004):issues.add('Dimensions')
    if not (np.linalg.norm(np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]),axis=1)>0).all():
        issues.add('Null face')
    def solid(*names):
        group=[e for e in fixed if e['name'].split('.')[0] in names]
        assert {e['name'].split('.')[0] for e in group}==set(names)
        return tree(*geometry(group))
    body=solid('Pressure shell','Keel')
    floor=geometry([e for e in fixed if e['name'].split('.')[0]=='Hold deck'])[0]*SCALE
    assert np.allclose(np.ptp(floor,axis=0),[26.4,.064,4.4],atol=.001)
    assert abs(floor[:,1].max()-2.12)<.001
    assert not solid('Nose roof','Bay head').overlap(solid('Forward bulkhead','Hold deck'))
    for part in ('Hold deck','Forward bulkhead','Frame rib','Tie rail','Dial','Inner lining',
                 'Monorail','Hold light','Flight deck','Nose roof','Flight seat','Divider','Flight backrest'):
        if body.overlap(solid(part)):issues.add('Protrudes '+part)
    for p1,p2 in [('Pod crown','Pressure shell'),('Chin pod','Pressure shell'),
                  ('Approach light','Pod crown'),('Bleed vent','Pod crown'),
                  ('Lower tip','Twin fin'),('Endplate upper cap','Twin fin')]:
        if not solid(p1).overlap(solid(p2)):issues.add('Detached '+p1+' from '+p2)
    assert {r['channel'] for r in s.values() if 'rpm' not in r}=={x['id'] for x in m['controls']}
    assert sum('rpm' in r for r in s.values())==8
    assert sum(r['channel']=='wheels' for r in s.values())==len(AXLES)
    assert sum(r['channel']=='flaps' for r in s.values())==12
    for key in ('steer','caster_L0','caster_R0'):
        assert abs(abs(np.degrees(s[key]['angle']))-(35 if key=='steer' else 7.5))<.01
    mains=np.array([s['wheel_'+k]['pv'] for k in AXLES[1:]])*SCALE
    assert np.allclose(2*abs(mains[:,2]),6.70,atol=.001)
    assert abs(s['wheel_N']['pv'][0]*SCALE-mains[:,0].mean()-17.27)<.001
    for tag in AXLES:
        wheel='wheel_'+tag
        assert 'visibleFrom' not in s[wheel] and 'travel' not in s['gear_'+tag]
        p=[(pose(s,wheel,dict(gear=t))@np.r_[s[wheel]['pv'],1])[:3]*SCALE for t in (0,.5,1)]
        if np.linalg.norm(p[1]-(p[0]+p[2])*.5)<.46 or (p[2][0]-p[0][0])*(1 if tag=='N' else -1)<1.6:
            issues.add('Arc '+wheel)
        tyres=[e for e in s[wheel]['e'] if 'tyre' in e['name']]
        assert len(tyres)==2
        for entry in tyres:
            pts=geometry([entry])[0]*SCALE
            if abs(np.ptp(pts[:,1])-(1.45 if tag=='N' else 1.75))>.003:issues.add('Tyre diameter '+wheel)
            if abs(np.ptp(pts[:,2])-(.58 if tag=='N' else .73))>.003:issues.add('Tyre width '+wheel)
    # Look for daylight through the neutral Fowler slots, rounded aileron
    # noses and tab hinge lines. Check both wings at two millimetre pitch.
    skin=tree(*geometry(m['parts']['wing']+[e for r in s.values()
                     if r['channel'] in ('flaps','ailerons','roll_trim') for e in r['e']]))
    worst=0
    for side,y in itertools.product((-1,1),(4.75,7.59,9.9,11.8,14.97,17.5,19.58,21.6,24.5,26.35,28.6,30.68)):
        lead=21.26+(y-3.715)*.106
        chord=29.437-(y-3.715)*.097-lead
        gap=0
        for x in np.arange(lead+.65*chord,lead+.974*chord,.002):
            if skin.ray_cast(((L/2-x)/SCALE,H/SCALE,side*y/SCALE),(0,-1,0))[2] is None:
                gap+=2
                worst=max(worst,gap)
            else:gap=0
    if worst>17:issues.add('Open wing slot at neutral')
    print('Largest neutral chord gap',worst,'mm at 2 mm resolution',flush=True)
    for key in ('L0','L1','R0','R1'):
        a,b=[s['prop_'+key+row] for row in 'ab']
        assert np.dot(a['ax'],b['ax'])<-.9999
        for prop in (a,b):
            blades=[e for r in s.values() if r.get('parent')==prop['id'] for e in r['e'] if e['name'].startswith('Airfoil')]
            assert len(blades)==4
            tips=[e for r in s.values() if r.get('parent')==prop['id'] for e in r['e'] if e['name'].startswith('Tip paint')]
            radius=geometry(tips)[0]-prop['pv']
            diameter=np.linalg.norm(radius[:,1:],axis=1).max()*2*SCALE
            if abs(diameter-6.2)>.002:issues.add(f'Disc {key}: {diameter}')
    for issue in sorted(issues):print(issue,flush=True)
    return issues


def coupling(a,pa,b,pb):
    # Only hinge hardware is mated. Do not exempt a tyre, rim, cover or leaf.
    if pa=='Axle' and b.startswith('wheel_') and pb in ('Axle cap','Flange','L hub','R hub'):return True
    if pa=='Spinner' and pb=='Cuff' and b.startswith(a+'_'):return True
    if a.startswith('brace_'):
        if b.startswith('brace_') and a[:-1]==b[:-1]:
            return (pa,pb) in [('Knee','Side stay'),('Side stay','Side stay')]
        if b=='hull':return pa in ('Side stay','Link bush') and pb=='Stay mount'
        if b=='gear_'+a[6:-1]:return pa in ('Side stay','Link bush') and pb=='Side lug'
    if pa=='Upper barrel' and pb in ('Bearing','Bearing web'):return b=='hull'
    if a.startswith('ladder_') and b=='tray_'+a[-1]:
        return (pa,pb)==('Ladder rail','Ladder pin')
    if a=='ramp' and b in ('toe_L','toe_R'):return (pa,pb)==('Toe bracket','Toe shaft')
    return 'Chrome slider' in (pa,pb) and bool({pa,pb}&{'Fork head','Trailing fork'})


def check(steps=120,folder=ROOT):
    m=json.loads((folder/'an22.json').read_bytes())
    issues=check_structure(m)
    rig=Rig(m)
    rig.sweep(steps)
    for a,b in [('rudder','elevators'),('gear','wheels'),('gear','cargo_aft'),('gear','cabin_doors'),
                ('flaps','ailerons'),('ailerons','roll_trim'),('flaps','engine_access'),
                ('spin','pitch'),('pitch','engine_access'),('spin','engine_access')]:
        group=[k for k in rig.s if rig.follows(k,a) or rig.follows(k,b)]
        for t in np.linspace(rig.channels[a],1,max(8,steps//4)+1):
            for end in ([1] if not rig.channels[b] else [-1,1]):
                rig.sample({a:t,b:end},a+'+'+b,t,group)
    issues|=rig.report(coupling)
    peak=0
    for tag in AXLES:
        k='brace_'+tag
        pt=geometry([e for e in rig.s[k+'0']['e'] if e['name'].startswith('Knee')])[0].mean(0)
        for t in np.linspace(0,1,241):
            offset=(pose(rig.s,k+'0',dict(gear=t))-pose(rig.s,k+'1',dict(gear=t)))@np.r_[pt,1]
            peak=max(peak,float(np.linalg.norm(offset))*SCALE)
    print('Peak joint split',round(peak*1000,3),'mm')
    if peak>.003:issues.add('Linkage')
    for key in ['toe_L','toe_R']:
        gap=min(np.min(rig.at(key,dict(cargo_aft=t))[0][:,1])*SCALE for t in np.linspace(.65,1,161))
        print('Ramp gap',key,round(gap*1000,3),'mm')
        if not -.0001<=gap<=.002:issues.add(key+' ground')
    # Reach the hold from either pod, and demonstrate that both hatches
    # actually close. Trace the clear corridor, separately from the steps.
    from mathutils import Vector
    for open_state in [0,1]:
        q={'cabin_doors':open_state}
        volume=rig.enclosure([k for k in rig.s if rig.follows(k,'cabin_doors')],q)
        for z in (2.45,2.822,3.363):
            for x in (19.743,20.081,20.39):
                pt=Vector((L/2-x,z,-6.1))/SCALE
                blocked=volume.ray_cast(pt,Vector((0,0,1)))[0] is not None
                if blocked==bool(open_state):issues.add(f'Passage {x} {z} open={open_state}')
        if open_state:
            for key in ('ladder_L','ladder_R'):
                gap=min(rig.at(key,q)[0][:,1])*SCALE
                if not 0<=gap<=.002:issues.add(f'Ladder ground {gap}')
    closed=rig.enclosure([k for k in rig.s if k.startswith('cover_')],dict(gear=1))
    dirs=[v for v in itertools.product((-1,0,1),repeat=3) if any(v)]
    for tag in AXLES:
        key='wheel_'+tag
        rays=rig.exposed(key,closed,dict(gear=1),dirs)
        if any(rays):issues.add(key+' exposed '+str([(d,n) for d,n in zip(dirs,rays) if n]))
    for issue in sorted(issues):print(issue,flush=True)
    return issues


if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    if check(int(args[0]) if args else 120):raise RuntimeError('An-22')
