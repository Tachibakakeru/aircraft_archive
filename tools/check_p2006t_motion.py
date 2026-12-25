"""P2006T NG hinge, tyre enclosure, door and propeller sweep tests."""
import sys,json
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
from check_transport_motion import Rig,geometry,pose,ROOT,bound,tree

def check_structure(m):
    s={i['id']:i for i in m['surfaces']}
    assert len(s)==len(m['surfaces']) and all(i['e'] for i in s.values())
    assert set(m['parts'])==set(m['anchors']) and all(m['parts'].values())
    assert {c['id'] for c in m['controls']}=={r['channel'] for r in s.values() if 'rpm' not in r}
    assert sum('rpm' in i for i in s.values())==2
    assert all(any(e['c'][3]<.8 for e in s[k]['e']) for k in ('crew','instructor','passengers'))
    v,f=geometry([e for part in m['parts'].values() for e in part]+[e for r in s.values() for e in r['e']])
    scale=8.7/12
    dims=np.ptp(v,axis=0)*scale
    print('SIZE',dims,len(f),'triangles',flush=True)
    assert np.isfinite(v).all() and f.min()>=0 and f.max()<len(v)
    issues=set()
    if abs(v[:,1].min())>.001:issues.add('Ground')
    if not np.allclose(dims,[8.7,2.85,11.4],atol=.003):issues.add('Dimensions')
    if not (np.linalg.norm(np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]),axis=1)>0).all():issues.add('Null face')
    body=tree(*geometry([e for e in m['parts']['fuselage'] if e['name'].startswith('Aluminium skin')]))
    wing=tree(*geometry(m['parts']['wing']))
    for k in ('wing','hstab','vstab','engine','wingtip'):
        if not (wing if k in ('engine','wingtip') else body).overlap(tree(*geometry(m['parts'][k]))):issues.add(k+' detached')
    for tag in 'LRN':
        k='wheel_'+tag
        assert 'visibleFrom' not in s[k] and 'travel' not in s['gear_'+tag]
        p=[(pose(s,k,dict(gear=t))@np.r_[s[k]['pv'],1])[:3]*scale for t in (0,.5,1)]
        if np.linalg.norm(p[1]-(p[0]+p[2])*.5)<.107:issues.add('arc '+tag)
        if tag=='N':assert p[2][0]-p[0][0]>.45
        else:assert np.allclose([abs(p[2][2]),p[2][1]],[.861-(.653-.219),.653-(1-.861)],atol=.002)
    # Physical bore radius 15 mm, 14 mm at the gland; piston radius 12 mm.
    # Track the two independent hinge axes and insertion depth continuously.
    for tag in 'LR':
        a,b='barrel_'+tag,'piston_'+tag
        p=np.r_[s[a]['pv'],1]
        q=np.r_[s[b]['pv'],1]
        axis=q[:3]-p[:3]
        axis/=np.linalg.norm(axis)
        for t in np.linspace(0,1,481):
            u=pose(s,a,dict(gear=t))
            w=pose(s,b,dict(gear=t))
            r=((w@q)-(u@p))[:3]*scale
            assert .39<np.linalg.norm(r)<.740
            for x in (u,w):
                assert np.linalg.norm(np.cross(r,x[:3,:3]@axis))<.001,('off-axis ram',a,t)
    return issues

def coupling(a,pa,b,pb):
    if pa=='Axle' and b.startswith('wheel_') and (pb.endswith(' hub') or pb in ('Axle cap','Flange')):return True
    # Main cylinder pin, its support and the pin on the strut. Neither
    # piston/gland nor wheel/brace contacts are permitted.
    if a.startswith('barrel_') and b=='hull' and pa=='Lift cylinder':
        return pb in ('Frame pin','Frame stay')
    if a.startswith('gear_') and b=='piston_'+a[-1] and pa=='Collar bearing' and pb=='Lift shaft':
        return True
    return (pa,pb) in [('Barrel','Trunnion'),('Ram','Pin'),('Damper','Fork crown'),
        ('Apron cheek','Apron pin'),('Apron cheek','Forward stop'),('Leaf arm','Leaf pin'),('Leaf arm','Hinge foot'),('Bracket','Door pin'),
        ('Hinge','Vertical pin'),('Hinge','Foot'),('Anti-servo link','Tab arm'),
        ('Roll spindle','Hinge bearing'),('Arm','Fixed shoe'),('Arm','Flap pin'),
        ('Rudder','Rudder kingpin'),('Propeller shaft','Gearbox'),('Spinner','Collar'),
        ('Stabilator','Tail shaft')]

def check(steps=62,folder=ROOT):
    m=json.loads((folder/'p2006t.json').read_bytes())
    issues=check_structure(m)
    rig=Rig(m)
    rig.sweep(steps)
    for a,b in [('gear','flaps'),('elevators','trim'),('rudder','yaw_trim'),('cabin_doors','cargo_aft'),
                ('spin','pitch'),('elevators','rudder'),('flaps','ailerons'),('cabin_doors','service_door'),
                ('crew_door','engine_access'),('service_door','engine_access'),('cabin_doors','gear')]:
        group=[k for k in rig.s if any(rig.follows(k,ch) for ch in (a,b))]
        for t in np.linspace(rig.channels[a],1,max(9,steps//4)):
            for end in ([1] if not rig.channels[b] else [-1,1]):
                rig.sample({a:t,b:end},a+'+'+b,t,group)
    # Confirm the interlock is required. For an unparked prop the forward
    # leaf MUST intersect its disc. Test the legal envelope separately,
    # including the other possible vertical stop and all feather angles.
    assert m['meta']['parkPropsForEntry']
    for tag,door in [('L','crew'),('R','instructor')]:
        conflict=False
        for t in np.linspace(0,1,max(17,steps//2)):
            panel=bound(*rig.at(door,{rig.s[door]['channel']:t}))
            for i in (0,1):
                k=f'prop_{tag}_{i}'
                for pitch in (0,.5,1):
                    for phase in [0,.5]:
                        parked=bound(*rig.at(k,dict(spin=phase,pitch=pitch)))
                        rig.pair(k,parked,door,panel,t,'parked')
                        rig.count+=1
            if not conflict:
                for f in np.linspace(0,1,35,endpoint=False):
                    swept=bound(*rig.at('prop_'+tag+'_0',dict(spin=f,pitch=0)))
                    if swept[0].overlap(panel[0]):
                        conflict=True
                        break
        assert conflict,door
        for t in np.linspace(0,1,max(6,steps//15)):
            for f in np.linspace(0,1,max(25,steps//2),endpoint=False):
                k='prop_'+tag+'_0'
                swept=bound(*rig.at(k,dict(spin=f,pitch=t)))
                rig.pair(k,swept,'hull',rig.hull,f,'spin')
                rig.pair(k,swept,door,rig.rest[door],f,'spin-closed')
                rig.count+=2
    issues|=rig.report(coupling)
    closed=rig.enclosure([k for k in rig.s if k.startswith(('shield_','nose_apron','nose_door_','gear_','crew','instructor','bag','passengers'))],dict(gear=1))
    for k in ('wheel_L','wheel_R','wheel_N'):
        n=rig.exposed(k,closed,dict(gear=1),[(1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1),
            (1,-1,1),(1,-1,-1),(-1,-1,1),(-1,-1,-1)])
        if k=='wheel_N':
            if any(n):issues.add('Exposed nose '+str(n))
        elif n[2] or not n[3]:issues.add('Check main wheel '+k+' '+str(n))
    print('ENCLOSURE L/R/N x10',flush=True)
    for line in sorted(issues):print(line,flush=True)
    return issues

if __name__=='__main__':
    steps=int(sys.argv[sys.argv.index('--')+1])
    if check(steps):raise RuntimeError('P2006T NG collision')
