"""Inspect Diamond control excursions and the actual mesh throughout retraction."""
import sys,json
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
from check_transport_motion import Rig,geometry,pose,ROOT,bound
from check_fleet44_motion import attachment_issues

def check_structure(m):
    six=m['meta']['model']=='da62'
    length=9.19 if six else 8.56
    scale=length/12
    s={i['id']:i for i in m['surfaces']}
    assert len(s)==len(m['surfaces']) and all(r['e'] for r in s.values())
    assert set(m['parts'])==set(m['anchors']) and all(m['parts'].values())
    assert {c['id'] for c in m['controls']}=={r['channel'] for r in s.values() if 'rpm' not in r}
    for k,n in dict(flaps=4,pitch=6,ailerons=2,wheels=3,engine_access=2,cabin_doors=1,
                    canopy=int(not six),crew_door=int(six),service_door=int(six),nose_hatch=1,cargo_fwd=1).items():
        assert sum(r['channel']==k for r in s.values())==n
    assert len([r for r in s.values() if 'rpm' in r])==2
    rows=[e for g in m['parts'].values() for e in g]+[e for r in s.values() for e in r['e']]
    v,f=geometry(rows)
    actual=np.ptp(v,axis=0)*scale
    print('SIZE',m['meta']['model'],actual,len(f),'triangles',flush=True)
    assert np.isfinite(v).all() and f.min()>=0 and f.max()<len(v) and abs(v[:,1].min())<.0001
    assert (np.linalg.norm(np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]),axis=1)>0).all()
    issues=attachment_issues(m['parts'])
    if not np.allclose(actual,([9.19,2.82,14.55] if six else [8.56,2.49,13.55]),atol=.003):issues.add('DIMENSIONS')
    for n in 'LRN':
        k='wheel_'+n
        r=s[k]
        assert 'visibleFrom' not in r and 'travel' not in s['gear_'+n]
        p=[(pose(s,k,dict(gear=t))@np.r_[r['pv'],1])[:3]*scale for t in (0,.5,1)]
        assert np.linalg.norm(p[1]-(p[0]+p[2])*.5)>.152
        if n=='N':assert p[2][0]-p[0][0]>.61
        else:
            assert abs(p[2][2])<.93 and .798<p[2][1]<.943
            v=geometry([e for e in r['e'] if 'tyre' in e['name']])[0]
            stowed=pose(s,k,{'gear':1})
            low=(v @ stowed[1,:3]+stowed[1,3]).min()*scale
            assert .736<low<.86,(n,low)
    l,r,n=[np.array(s['wheel_'+tag]['pv'])*scale for tag in 'LRN']
    assert np.allclose([abs(l[2]-r[2]),n[0]-l[0]],[2.95,1.91 if six else 1.735])
    for tag in 'LR':
        assert s['prop_'+tag]['ax'][0]>.999
        assert s['trim_'+tag]['parent']=='elevator_'+tag
        for k,positive,negative in [('aileron_'+tag,25 if tag=='L' else -15,-15 if tag=='L' else 25),
                                     ('elevator_'+tag,18 if six else 15.5,-15 if six else -13)]:
            for direction,expected in ((1,positive),(-1,negative)):
                r=pose(s,k,{s[k]['channel']:direction})
                delta=r[:3,:3]@[-1,0,0]
                assert np.sign(delta[1])==np.sign(expected)
                assert np.isclose(np.degrees(np.arccos(np.clip((np.trace(r[:3,:3])-1)/2,-1,1))),abs(expected),atol=.002)
        if six:
            assert any(e['c'][3]<.8 for e in s['front_'+tag]['e'])
        else:assert any(e['c'][3]<.8 for e in s['canopy']['e'])
    return issues

def coupling(a,pa,b,pb):
    if pa=='Axle' and b.startswith('wheel_') and (pb.endswith(' hub') or pb in ('Axle cap','Flange')):return True
    return (pa,pb) in [('Barrel','Trunnion'),('Upper ram','Nose pin'),('Lower ram','Crown'),
                      ('Knuckle','Door pin'),('Knuckle','Anchor'),('Panel arm','Panel pin'),
                      ('Lid link','Lid pin'),('Door knuckle','Roof pin'),('Door knuckle','Hinge foot'),('Hood arm','Canopy pin'),
                      ('Pitch lug','Pitch bearing'),('Aileron hinge','Roll bearing'),('Flap horn','Hinge mount'),('Flap horn','Flap spindle'),
                      ('Rudder','Rudder post'),('Prop drive','Reduction gear'),('Spinner','Pitch collar')]

def check(model,steps=100,folder=ROOT):
    m=json.loads((folder/(model+'.json')).read_bytes())
    issues=set(check_structure(m))
    rig=Rig(m)
    rig.sweep(steps)
    for a,b in [('gear','flaps'),('elevators','trim'),('rudder','yaw_trim'),('cabin_doors','engine_access'),
                ('cargo_fwd','nose_hatch'),('spin','pitch'),('elevators','rudder'),('flaps','ailerons'),
                ('canopy','cabin_doors'),('canopy','cargo_fwd'),('canopy','nose_hatch'),('crew_door','service_door'),
                ('crew_door','cabin_doors'),('crew_door','engine_access'),('service_door','engine_access')]:
        if a not in rig.channels or b not in rig.channels:continue
        group=[k for k in rig.s if any(rig.follows(k,ch) for ch in (a,b))]
        for t in np.linspace(rig.channels[a],1,max(7,steps//4)):
            for end in ([1] if not rig.channels[b] else [-1,1]):
                rig.sample({a:t,b:end},a+'+'+b,t,group)
    for tag in 'LR':
        blades=[f'prop_{tag}_{i}' for i in range(3)]
        for t in np.linspace(0,1,max(7,steps//11)):
            for f in np.linspace(0,1,max(21,steps//2),endpoint=False):
                for k in blades:
                    rig.pair(k,bound(*rig.at(k,dict(spin=f,pitch=t))),'hull',rig.hull,t,'feather')
                    rig.count+=1
    issues|=rig.report(coupling)
    closed=rig.enclosure([k for k in rig.s if k.startswith(('shield_','nose_panel_','gear_','locker_'))],dict(gear=1))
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
    steps,*ids=sys.argv[sys.argv.index('--')+1:]
    failures=[k for k in ids if check(k,int(steps))]
    if failures:raise RuntimeError(failures)
