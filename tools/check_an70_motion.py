"""Blender -b -P tools/check_an70_motion.py -- [subdivisions]

Exercise exported parts, including all seven pairs of retraction stays.
The model is an interpretation of UR-NTK, not a maintenance reference.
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

L,B,H=TYPES['an70'].size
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
    verify_tracks(s,fixed)
    body=solid('Pressure shell','Keel')
    floor=geometry([e for e in fixed if e['name'].split('.')[0]=='Hold deck'])[0]*SCALE
    assert np.allclose(np.ptp(floor,axis=0),[18.6,.064,4.],atol=.001)
    assert abs(floor[:,1].max()-1.684)<.001
    for part in ('Hold deck','Forward bulkhead','Frame rib','Tie rail','Display',
                 'Monorail','Hold light','Flight deck','Nose roof','Flight seat','Divider','Flight backrest'):
        if body.overlap(solid(part)):issues.add('Protrudes '+part)
    channels={r['channel'] for r in s.values() if 'rpm' not in r}
    if any(r.get('pitchBias') for r in s.values()):channels.add('trim')
    assert channels=={x['id'] for x in m['controls']}
    assert sum('rpm' in r for r in s.values())==8
    for name,count in [('gear',25),('wheels',7),('steer',1),('pitch',56),('reverse',56),
                       ('cabin_doors',7),('cargo_aft',4),('spoilers',6),('slats',14),('flaps',20)]:
        assert sum(r['channel']==name for r in s.values())==count, name
    assert abs(abs(np.degrees(s['steer']['angle']))-55)<.01
    for tag in ('L0','L1','R0','R1'):
        key='flap_'+tag
        rear=key+'_aft'
        assert s[rear]['parent']==key
        assert abs(abs(np.degrees(s[key]['angle']))-60)<.01
        assert abs(abs(np.degrees(s[key]['angle']+s[rear]['angle']))-80)<.01
        assert (pose(s,rear,dict(flaps=1))@[-1.,0.,0.,0])[1]<-.944
    mains=np.array([s['wheel_'+k]['pv'] for k in AXLES[1:]])*SCALE
    assert np.allclose(2*abs(mains[:,2]),5.21,atol=.001)
    assert abs(s['wheel_N']['pv'][0]*SCALE-mains[:,0].mean()-13.98)<.001
    for tag in AXLES:
        wheel='wheel_'+tag
        assert 'visibleFrom' not in s[wheel] and 'travel' not in s['gear_'+tag]
        p=[(pose(s,wheel,dict(gear=t))@np.r_[s[wheel]['pv'],1])[:3]*SCALE for t in (0,.5,1)]
        if np.linalg.norm(p[1]-(p[0]+p[2])*.5)<.21 or p[0][0]-p[2][0]<.677 or p[2][1]-p[0][1]<1.18:
            issues.add('Arc '+wheel)
        tyres=[e for e in s[wheel]['e'] if 'tyre' in e['name']]
        assert len(tyres)==2
        for entry in tyres:
            pts=geometry([entry])[0]*SCALE
            if abs(np.ptp(pts[:,1])-1.12)>.003:issues.add('Tyre diameter '+wheel)
            if abs(np.ptp(pts[:,2])-.45)>.003:issues.add('Tyre width '+wheel)
        assert np.isclose(abs(np.diff([geometry([e])[0][:,2].mean()*SCALE for e in tyres])[0]),.72,atol=.001)
    assert np.allclose(s['wheel_N']['pv'][0]*SCALE-mains[:,0],[12.48,13.98,15.48]*2,atol=.001)
    from check_fleet94_wings import inspect
    slots=inspect('an70',B)
    print('Neutral wing',slots['medianMm'],slots['maximumMm'],'mm',flush=True)
    if slots['maximumMm']>14:issues.add('Neutral slot')
    for key in ('L0','L1','R0','R1'):
        a,b=[s['prop_'+key+row] for row in 'ab']
        assert np.dot(a['ax'],b['ax'])<-.9999
        for prop,num in [(a,8),(b,6)]:
            blades=[e for r in s.values() if r['id'].startswith(prop['id']+'_') for e in r['e'] if e['name'].startswith('Airfoil')]
            assert len(blades)==num
            tips=[e for r in s.values() if r['id'].startswith(prop['id']+'_') for e in r['e'] if e['name'].startswith('Tip paint')]
            radius=geometry(tips)[0]-prop['pv']
            diameter=np.linalg.norm(radius[:,1:],axis=1).max()*2*SCALE
            if abs(diameter-4.5)>.002:issues.add(f'Disc {key}: {diameter}')
    for issue in sorted(issues):print(issue,flush=True)
    return issues


def verify_tracks(s,fixed):
    # Use actual packed vertices. At each setting the pin must remain on
    # the rotating panel axis. Its guide must stay in the spar. For the
    # two-stage tracks check cylinder engagement *and* radial clearance.
    worst=0.
    least=1.
    total=0
    def groups(k,name):
        return [geometry([e])[0] for e in s[k]['e'] if e['name'].split('.')[0]==name]
    def transform(v,m):return (v@m[:3,:3].T+m[:3,3])*SCALE
    def faces(items,ends):
        v,f=geometry(items)
        x,y,z=(v*SCALE).T
        span=np.abs(z)-2.7
        u=(L/2-x-(13.467+.319*span))/(6.425-.223*span)
        # Only the closing faces where the track goes into the spar are
        # sockets. Neither the top nor the bottom skin is a bearing.
        use=np.ones(len(f),dtype=bool)
        for end in ends:use &= np.max(np.abs(u[f]-end),axis=1)>.00018
        return tree(v,f[use])
    boxes=faces([e for e in fixed if e['name'].split('.')[0] in
                ('Inboard box','Outboard box','Tip box')],[.652,.139])
    for name,r in s.items():
        if not name.startswith('rail_'):continue
        panel=name[5:]
        long='sleeve_'+panel in s
        pins=groups(name,'Track pin')
        pistons=groups(name,'Track piston')
        assert len(pins)==len(pistons)==2
        if long:
            tubes=groups('sleeve_'+panel,'Track sleeve')
            assert len(tubes)==2
        part=[e for e in s[panel]['e'] if e['name'].split('.')[0] in
              ('Main Fowler','Rear Fowler','Slat','Droop nose')]
        fixedend=.1376 if panel.startswith('slat_') else .6534 if long else .8578
        skin=faces(part,[fixedend])
        support=boxes if not r.get('parent') else faces([e for e in s[r['parent']]['e']
              if e['name'].startswith('Main Fowler')],[.856])
        def aligned(t):
            v,f=geometry(r['e'])
            if long:
                a,b=geometry(s['sleeve_'+panel]['e'])
                f=np.vstack([f,b+len(v)])
                v=np.vstack([v,a-.5*np.array(r['travel'])*t])
            return v,f
        n=np.array(r['travel'])
        n/=np.linalg.norm(n)
        for t in np.linspace(0,1,121):
            q={r['channel']:t}
            rail=pose(s,name,q)
            hinge=pose(s,panel,q)
            offset=pose(s,r['parent'],q) if r.get('parent') else np.eye(4)
            v,f=aligned(t)
            for body,ref in [(support,offset),(skin,hinge)]:
                rel=np.linalg.inv(ref)@rail
                hit=body.overlap(tree(v@rel[:3,:3].T+rel[:3,3],f))
                assert not hit,(name,t,'outer skin',body is support)
            for i,pin in enumerate(pins):
                total+=1
                pin0=pin.mean(axis=0)
                tip=transform(pin0,rail)
                axis=transform(pin0,hinge)
                worst=max(worst,np.linalg.norm(tip-axis))
                origin=transform(pin0,offset)
                shaft=transform(pistons[i],rail)
                direction=offset[:3,:3]@n
                anchored=shaft
                if long:
                    tube=transform(tubes[i],pose(s,'sleeve_'+panel,q))
                    anchored=tube
                    along=(tube-tip)@direction
                    overlap=along.max()-((shaft-tip)@direction).min()
                    least=min(least,overlap)
                    # Bore and rod are coaxial throughout translation.
                    center=shaft.mean(axis=0)
                    outer=np.linalg.norm(np.cross(shaft-center,direction),axis=1).max()
                    inner=np.linalg.norm(np.cross(tube-center,direction),axis=1).min()
                    assert inner-outer>.003,(panel,t,inner,outer)
                assert ((anchored-origin)@direction).min()<-.025,(panel,t)
    print('Track positions',total,'max pin offset',round(worst*1000,3),'mm, minimum engagement',round(least*1000,3),'mm',flush=True)
    assert total==28*121 and worst<.0003 and least>.04


def coupling(a,pa,b,pb):
    # verify_tracks separately tests all wing skins except the spar ports.
    if a.startswith(('rail_','sleeve_')) and b=='hull':
        return pa.startswith('Track ') and pb in ('Inboard box','Outboard box','Tip box')
    if a.startswith('flap_') and b in ('rail_'+a,'rail_'+a+'_aft'):
        return pa in ('Main Fowler','Rear Fowler') and pb in ('Track pin','Track piston','Track bracket')
    if a.startswith('rail_slat_') and b==a[5:]:
        return pa in ('Track pin','Track piston') and pb in ('Droop nose','Slat')

    # Only hinge hardware is mated. Do not exempt a tyre, rim, cover or leaf.
    if pa=='Axle' and b.startswith('wheel_') and pb in ('Axle cap','Flange','L hub','R hub'):return True
    if a.startswith('beta_') and pa=='Cuff':
        return (a[5:]==b and pb=='Airfoil') or (a[5:].startswith(b+'_') and pb=='Spinner')
    if a.startswith('brace_'):
        if b.startswith('brace_') and a[:-1]==b[:-1]:
            return (pa,pb) in [('Knee','Side stay'),('Side stay','Side stay')]
        if b=='hull':return pa in ('Side stay','Link bush') and pb=='Stay mount'
        if b=='gear_'+a[6:-1]:return pa in ('Side stay','Link bush') and pb=='Side lug'
    if pa=='Upper barrel' and pb in ('Bearing','Bearing web'):return b=='hull'
    return (a,pa,b,pb)==('gear_N','Upper barrel','steer','Fork')

def check(steps=120,folder=ROOT):
    m=json.loads((folder/'an70.json').read_bytes())
    issues=check_structure(m)
    rig=Rig(m)
    rig.sweep(steps)
    print('Individual sweeps',rig.count,flush=True)
    for a,b in [('rudder','elevators'),('gear','wheels'),('gear','cargo_aft'),('gear','cabin_doors'),
                ('flaps','ailerons'),('slats','flaps'),('slats','engine_access'),('slats','spoilers'),('flaps','spoilers'),('flaps','engine_access'),
                ('spin','pitch'),('spin','reverse'),('pitch','engine_access'),('spin','engine_access')]:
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
    gap=min(rig.at("ramp",dict(cargo_aft=t))[0][:,1].min()*SCALE for t in np.linspace(0,1,155))
    print('Ramp lowest',round(gap*1000,3),'mm')
    if not 0<=gap<=.002:issues.add('Ramp contact')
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
    if check(int(args[0]) if args else 120):raise RuntimeError('An-70')
