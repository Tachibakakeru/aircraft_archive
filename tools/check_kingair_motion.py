"""Check all animated exterior King Air meshes after v2 packing."""
import sys,json
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
from check_transport_motion import Rig,geometry,pose,ROOT,bound
from check_fleet44_motion import attachment_issues

def check_structure(m):
    model=m['meta']['model']
    short=model=='kingair260'
    er=model=='kingair360er'
    length=13.36 if short else 14.22
    scale=length/12
    s={i['id']:i for i in m['surfaces']}
    assert len(s)==len(m['surfaces']) and all(r['e'] for r in s.values())
    assert set(m['parts'])==set(m['anchors']) and all(m['parts'].values())
    assert {c['id'] for c in m['controls']}=={r['channel'] for r in s.values() if 'rpm' not in r}
    assert sum(r['channel']=='cargo_aft' for r in s.values())==(0 if er else 2)
    assert ('freight' in s)==er and (s['stair'].get('parent')=='freight')==er
    for k,n in {'flaps':4,'pitch':8,'reverse':8,'ailerons':2,'wheels':3,'engine_access':4,'gear':9}.items():
        assert sum(r['channel']==k for r in s.values())==n
    assert len([r for r in s.values() if 'rpm' in r])==2
    rows=[e for g in m['parts'].values() for e in g]+[e for r in s.values() for e in r['e']]
    v,f=geometry(rows)
    print('SIZE',model,np.ptp(v,axis=0)*scale,len(f),'triangles',flush=True)
    assert np.isfinite(v).all() and f.min()>=0 and f.max()<len(v) and abs(v[:,1].min())<.0001
    assert (np.linalg.norm(np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]),axis=1)>0).all()
    assert np.allclose(np.ptp(v,axis=0)*scale,[length,4.57 if short else 4.37,17.65],atol=.005)
    assert len([e for e in rows if 'tyre' in e['name']])==5
    for n in 'LRN':
        key='wheel_'+n
        r=s[key]
        assert not r.get('visibleFrom') and not s['gear_'+n].get('travel')
        p=[(pose(s,key,dict(gear=t))@np.r_[r['pv'],1])[:3]*scale for t in (0,.5,1)]
        assert np.linalg.norm(p[1]-(p[0]+p[2])*.5)>.19
        assert p[2][0]-p[0][0]<-1 if n=='N' else p[2][0]-p[0][0]>.79
        for side in 'LR':
            a=s['bay_'+n+side]['motion']
            assert a[0][1]==1 and a[-1][1]==0
    l,r,n=[np.array(s['wheel_'+tag]['pv'])*scale for tag in 'LRN']
    assert np.allclose([abs(l[2]-r[2]),n[0]-l[0]],[5.23,4.55 if short else 4.95])
    return list(attachment_issues(m['parts']))

def coupling(a,pa,b,pb):
    if pa=='Axle' and b.startswith('wheel_') and (pb.endswith(' hub') or pb in ('Axle cap','Flange')):return True
    return (pa,pb) in [('Aileron bearing','Pivot tube'),('Hydraulic ram','Trunnion'),('Drag link','Trunnion'),
        ('Hydraulic ram','Oleo'),('Locker arm','Locker pin'),('Locker sleeve','Locker pin'),('Door pin','Bearing'),('Door pin','Root mount'),('Leaf arm','Bearing'),
        ('Spinner','Pitch collar'),('Pitch collar','Spinner'),('Pitch collar','Scimitar'),('Pitch collar','Hartzell'),
        ('Shaft','PT6 gearbox'),('Shaft','Chin'),('Disc','Axle cap'),('Fork','Axle cap'),('Flap hinge','Knuckle'),('Flap hinge','Flap support')]

def check(model,steps=100,folder=ROOT):
    m=json.loads((folder/(model+'.json')).read_bytes())
    issues=set(check_structure(m))
    rig=Rig(m)
    rig.sweep(steps)
    pairs=[('gear','flaps'),('gear','steer'),('cabin_doors','flaps'),('spin','pitch'),('spin','reverse'),
                ('spin','engine_access'),('elevators','rudder'),('flaps','ailerons')]
    if 'cargo_aft' in rig.channels:pairs.extend([('cargo_aft','flaps'),('cargo_aft','engine_access')])
    if 'main_cargo' in rig.channels:pairs.append(('main_cargo','flaps'))
    for a,b in pairs:
        group=[k for k in rig.s if any(rig.follows(k,ch) for ch in (a,b))]
        for t in np.linspace(rig.channels[a],1,max(7,steps//5)):
            for end in ([1] if not rig.channels[b] else [-1,1]):
                rig.sample({a:t,b:end},a+'+'+b,t,group)
    gear=[k for k in rig.s if rig.follows(k,'gear')]
    for t in np.linspace(.69,1,max(17,steps)):
        rig.sample(dict(gear=t),'gear close',t,gear)
    for ch in ('pitch','reverse'):
        for tag in 'LR':
            blades=[f'prop_{tag}_{i}' for i in range(4)]
            for t in np.linspace(0,1,max(4,steps//14)):
                for f in np.linspace(0,1,max(13,steps//3),endpoint=False):
                    for k in blades:
                        rig.pair(k,bound(*rig.at(k,{ch:t,'spin':f})),'hull',rig.hull,t,ch)
                        rig.count+=1
    issues|=rig.report(coupling)
    closed=rig.enclosure([k for k in rig.s if k.startswith(('bay_','gear_'))],dict(gear=1))
    for k in ('wheel_L','wheel_R','wheel_N'):
        n=rig.exposed(k,closed,dict(gear=1),[(1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1),
            (1,-1,1),(1,-1,-1),(-1,-1,1),(-1,-1,-1)])
        if any(n):issues.add('Exposed '+k+' '+str(n))
    print('STOWED rays tested x10 on all three axles',flush=True)
    for line in sorted(issues):print(line,flush=True)
    return issues
if __name__=='__main__':
    steps,*ids=sys.argv[sys.argv.index('--')+1:]
    failures=[k for k in ids if check(k,int(steps))]
    if failures:raise RuntimeError(failures)
