"""An-8 transport. Exercise exported triangles and the full gear linkage."""
import sys,json,itertools
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
from check_transport_motion import Rig,geometry,pose,ROOT,bound,tree
SCALE=30.74/12

def check_structure(m):
    s={i['id']:i for i in m['surfaces']}
    assert len(s)==len(m['surfaces']) and all(i['e'] for i in s.values())
    v,f=geometry([e for part in m['parts'].values() for e in part]+[e for r in s.values() for e in r['e']])
    dims=np.ptp(v,axis=0)*SCALE
    print('SIZE',dims,len(f),'triangles',flush=True)
    assert np.isfinite(v).all() and f.min()>=0 and f.max()<len(v)
    issues=set()
    if abs(v[:,1].min())>.001:issues.add('Ground')
    if not np.allclose(dims,[30.74,10.05,37],atol=.004):issues.add('Dimensions')
    if not (np.linalg.norm(np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]),axis=1)>0).all():issues.add('Null face')
    assert set(m['anchors'])==set(m['parts']) and all(m['parts'].values())
    # Openings in the belly allow the doors and wheels through. The fixed
    # internals must stay inboard, even with the gear fully extended.
    fixed=[e for group in m['parts'].values() for e in group]
    def shell(*names):
        group=[e for e in fixed if e['name'].split('.')[0] in names]
        assert {e['name'].split('.')[0] for e in group}==set(names)
        return tree(*geometry(group))
    body=shell('Pressure shell','Entry sill','Tunnel skin','Tunnel return')
    pod=shell('Sponson')
    for part in ('Arch','Ceiling','Bearing','Body frame','Freight deck','Deck rail','End threshold','Sill post'):
        inner=shell(part)
        if body.overlap(inner) or pod.overlap(inner):issues.add('Internal structure protrudes: '+part)
    if pod.overlap(shell('Gear liner')):issues.add('Well liner through fairing')
    assert {i['channel'] for i in s.values() if 'rpm' not in i}=={x['id'] for x in m['controls']}
    assert len([i for i in s.values() if 'rpm' in i])==2
    wheels=[k for k in s if s[k]['channel']=='wheels']
    assert len(wheels)==5
    for k in wheels:
        assert 'visibleFrom' not in s[k] and 'travel' not in s['gear_'+k[6]]
        front=k=='wheel_N'
        p=[(pose(s,k,dict(gear=t))@np.r_[s[k]['pv'],1])[:3]*SCALE for t in (0,.5,1)]
        if np.linalg.norm(p[1]-(p[0]+p[2])*.5)<.25 or p[0][0]-p[2][0]<1.2:issues.add('arc '+k)
        tyres=[e for e in s[k]['e'] if 'tyre' in e['name']]
        assert len(tyres)==2
        for entry in tyres:
            pts=geometry([entry])[0]*SCALE
            if abs(np.ptp(pts[:,1])-(.90 if front else .95))>.003:issues.add('diameter '+k)
    return issues

def coupling(a,pa,b,pb):
    if pa=='Axle' and b.startswith('wheel_') and (pb.endswith(' hub') or pb in ('Axle cap','Flange')):return True
    if pa=='Door pin':return pb in ('Sponson','Gear liner','Tunnel return','Pressure shell','Nose liner')
    if pa=='Cargo hinge':return pb in ('Pressure shell','Cobalt band')
    return (pa,pb) in [('Walking pin','Shock piston'),('Upper barrel','Trunnion'),('Yoke','Trunnion'),
                       ('Ram','Fork'),('AV spinner','Prop ferrule'),('Cowl pin','Lower shell')]

def check(steps=40,folder=ROOT):
    m=json.loads((folder/'an8.json').read_bytes())
    issues=check_structure(m)
    rig=Rig(m)
    rig.sweep(steps)
    for tag in 'LR':
        for t in np.linspace(0,1,steps+1):
            p=pose(rig.s,'bogie_'+tag,dict(gear=t))
            assert np.allclose(p[:3,:3],np.eye(3),atol=.0001)
        k='prop_'+tag
        blades=[rig.at(k+'_'+str(i),{})[0] for i in range(4)]
        diameter=2*np.linalg.norm((np.vstack(blades)-rig.s[k]['pv'])[:,1:],axis=1).max()*SCALE
        assert abs(diameter-5)<.001
    for a,b in [('rudder','yaw_trim'),('elevators','trim'),('rudder','elevators'),
                ('gear','wheels'),('gear','cabin_doors'),('gear','cargo_aft'),('flaps','ailerons'),
                ('flaps','engine_access'),('spin','pitch'),('flaps','cabin_doors')]:
        group=[k for k in rig.s if rig.follows(k,a) or rig.follows(k,b)]
        for t in np.linspace(rig.channels[a],1,max(8,steps//4)+1):
            for end in ([1] if not rig.channels[b] else [-1,1]):
                rig.sample({a:t,b:end},a+'+'+b,t,group)
    issues|=rig.report(coupling)
    closed=rig.enclosure([k for k in rig.s if 'door_' in k],dict(gear=1))
    for k,r in rig.s.items():
        if r['channel']!='wheels':continue
        n=rig.exposed(k,closed,dict(gear=1),[v for v in itertools.product((-1,0,1),repeat=3) if any(v)])
        print(k,n)
        if any(n):issues.add('Exposed '+k)
    for line in sorted(issues):print(line,flush=True)
    return issues

if __name__=='__main__':
    steps=int(sys.argv[sys.argv.index('--')+1])
    if check(steps):raise RuntimeError('An-8 collision')
