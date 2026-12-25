"""An-10 and An-12. Exercise exported triangles and the full gear linkage."""
import sys,json,itertools
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
from check_transport_motion import Rig,geometry,pose,ROOT,tree
from fleet44 import TYPES
from check_fleet44_motion import attachment_issues

def check_structure(id,m):
    L,B,H=TYPES[id].size
    SCALE=L/12
    s={i['id']:i for i in m['surfaces']}
    assert len(s)==len(m['surfaces']) and all(i['e'] for i in s.values())
    v,f=geometry([e for part in m['parts'].values() for e in part]+[e for r in s.values() for e in r['e']])
    dims=np.ptp(v,axis=0)*SCALE
    print('SIZE',dims,len(f),'triangles',flush=True)
    assert np.isfinite(v).all() and f.min()>=0 and f.max()<len(v)
    issues=set()
    if abs(v[:,1].min())>.001:issues.add('Ground')
    if not np.allclose(dims,[L,H,B],atol=.004):issues.add('Dimensions')
    if not (np.linalg.norm(np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]),axis=1)>0).all():issues.add('Null face')
    assert set(m['anchors'])==set(m['parts']) and all(m['parts'].values())
    # Openings in the belly allow the doors and wheels through. The fixed
    # internals must stay inboard, even with the gear fully extended.
    fixed=[e for group in m['parts'].values() for e in group]
    def shell(*names):
        group=[e for e in fixed if e['name'].split('.')[0] in names]
        assert {e['name'].split('.')[0] for e in group}==set(names)
        return tree(*geometry(group))

    body=shell('Pressure shell')
    issues.update(attachment_issues(m['parts']))
    for part in ['Cabin floor','Body rib','Well roof','Bearing','Dial','Skid roof','Seat','Overhead rack',
                 'Freight rail','Tie down','Skid pocket','Ceiling light','Nose roof','Aisle edge']:
        if any(e['name'].split('.')[0]==part for e in fixed):
            if body.overlap(shell(part)):issues.add('Internal structure protrudes: '+part)
    if id=='an10':
        assert 'skid' in s and 'entry_aft' in s and 'freight' in s
        assert not shell('Seat').overlap(shell('Pod crown'))
    else:
        assert {'clam_L','clam_R','upper_hatch'}<=set(s)
        assert 'entry_aft' not in s
    mains=np.array([s['wheel_'+k]['pv'] for k in ('L0','L1','R0','R1')])*SCALE
    assert abs(2*np.mean(abs(mains[:,2]))-4.92)<.001
    assert abs(s['wheel_N']['pv'][0]*SCALE-mains[:,0].mean()-9.58)<.001
    assert {i['channel'] for i in s.values() if 'rpm' not in i}=={x['id'] for x in m['controls']}
    assert len([i for i in s.values() if 'rpm' in i])==4
    wheels=[k for k in s if s[k]['channel']=='wheels']
    assert len(wheels)==5
    for k in wheels:
        assert 'visibleFrom' not in s[k] and 'travel' not in s['gear_'+k[6]]
        front=k=='wheel_N'
        p=[(pose(s,k,dict(gear=t))@np.r_[s[k]['pv'],1])[:3]*SCALE for t in (0,.5,1)]
        if np.linalg.norm(p[1]-(p[0]+p[2])*.5)<.25 or (p[0][0]-p[2][0] if front else abs(p[0][2])-abs(p[2][2]))<1.2:issues.add('arc '+k)
        tyres=[e for e in s[k]['e'] if 'tyre' in e['name']]
        assert len(tyres)==2
        for entry in tyres:
            pts=geometry([entry])[0]*SCALE
            if abs(np.ptp(pts[:,1])-(.90 if front else 1.05))>.003:issues.add('diameter '+k)
    return issues


def coupling(a,pa,b,pb):
    if pa=='Axle' and b.startswith('wheel_') and (pb.endswith(' hub') or pb in ('Axle cap','Flange')):return True
    # Mating hardware only. The moving skins, brackets, rims, tyres
    # and the static bearings are still checked throughout travel.
    if pa=='Door pin':
        return pb in ('Lower skin','Nose liner','Pressure shell') if a.startswith('nose_door_') else pb=='Pod crown'
    if pb=='Trunnion':return pa in ('Yoke','Stay','Barrel')
    if pb=='Main trunnion':return pa in ('Stay','Barrel','Main fork')
    return (pa,pb) in [('AV hub','Blade cuff'),('Truck','Slide rail'),('Ram','Fork'),
                       ('Door lug','Door spindle'),('Cowl pin','Lower case')]

def check(id,steps=40,folder=ROOT):
    m=json.loads((folder/(id+'.json')).read_bytes())
    issues=check_structure(id,m)
    rig=Rig(m)
    rig.sweep(steps)
    SCALE=TYPES[id].size[0]/12
    for tag in 'LR':
        for key,deg in [('aileron_'+tag+'0_tab',6),('elevator_'+tag+'_tab',12),('rudder_tab',15)]:
            assert abs(abs(np.degrees(rig.s[key]['angle']))-deg)<.002
        leg='fair_door_'+tag
        shield=rig.at(leg,dict(gear=0))[0]*SCALE
        assert shield[:,1].min()>1.05 and np.ptp(shield[:,0])<1.54
        for sign in (-1,1):
            k='interceptor_'+tag
            amount=pose(rig.s,k,dict(ailerons=sign))[1,3]*SCALE
            assert abs(amount-(.124 if (sign==1)==(tag=='L') else 0))<.001
        for i in range(2):
            k='prop_'+tag+str(i)
            blades=[rig.at(k+'_'+str(n),{})[0] for n in range(4)]
            diameter=2*np.linalg.norm((np.vstack(blades)-rig.s[k]['pv'])[:,1:],axis=1).max()*SCALE
            if abs(diameter-4.5)>.002:issues.add(f'Disc {k}: {diameter}')
    for a,b in [('rudder','yaw_trim'),('elevators','trim'),('rudder','elevators'),
                ('gear','wheels'),('gear','cabin_doors'),('gear','cargo_aft'),('flaps','ailerons'),
                ('ailerons','roll_trim'),('flaps','engine_access'),('spin','pitch'),('flaps','cabin_doors'),('cargo_aft','cabin_doors'),
                ('pitch','engine_access'),('spin','engine_access')]:
        group=[k for k in rig.s if rig.follows(k,a) or rig.follows(k,b)]
        for t in np.linspace(rig.channels[a],1,max(8,steps//4)+1):
            for end in ([1] if not rig.channels[b] else [-1,1]):
                rig.sample({a:t,b:end},a+'+'+b,t,group)
    issues|=rig.report(coupling)
    closed=rig.enclosure([k for k in rig.s if 'door_' in k],dict(gear=1))
    for k,r in rig.s.items():
        if r['channel']!='wheels':continue
        directions=[v for v in itertools.product((-1,0,1),repeat=3) if any(v)]
        n=rig.exposed(k,closed,dict(gear=1),directions)
        print(k,len(directions),'directions',[(v,num) for v,num in zip(directions,n) if num])
        if any(n):issues.add('Exposed '+k)
    for line in sorted(issues):print(line,flush=True)
    return issues


if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:]
    failed=[k for k in args[1:] or ['an10','an12'] if check(k,int(args[0]))]
    if failed:raise RuntimeError(failed)
