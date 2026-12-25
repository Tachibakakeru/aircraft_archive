"""SF50 exported-mesh checks. An open main wheel well is required, not a defect."""
from pathlib import Path
import sys,json,itertools
import numpy as np
from mathutils import Vector
sys.path.insert(0,str(Path(__file__).resolve().parent))
from check_fleet44_motion import pose,geometry,tree,ROOT,attachment_issues

SCALE=30.7*.3048/12

def check_structure(m):
    s={r['id']:r for r in m['surfaces']}
    parts=m['parts']
    assert all(parts.values()) and set(parts)==set(m['anchors'])
    assert len(s)==len(m['surfaces']) and all(r['e'] for r in s.values())
    assert {c['id'] for c in m['controls']}=={r['channel'] for r in s.values() if 'rpm' not in r}
    for n,r in s.items():
        if 'parent' in r:assert list(s).index(r['parent'])<list(s).index(n)
    v,f=geometry([e for g in parts.values() for e in g]+[e for r in s.values() for e in r['e']])
    print('SIZE',np.ptp(v,axis=0)*SCALE,'TRIANGLES',len(f),flush=True)
    assert np.isfinite(v).all() and f.min()>=0 and f.max()<len(v)
    assert (np.linalg.norm(np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]),axis=1)>0).all()
    assert abs(v[:,1].min())<.00001
    a,b,n=[np.array(s['wheel_'+tag]['pv'])*SCALE for tag in 'LRN']
    assert np.allclose([abs(a[2]-b[2]),n[0]-a[0]],np.array([11.2,11.1])*.3048)
    for tag in 'LRN':
        k='wheel_'+tag
        assert 'travel' not in s['gear_'+tag] and 'visibleFrom' not in s[k]
        p=[(pose(s,k,{'gear':t})@np.r_[s[k]['pv'],1])[:3]*SCALE for t in (0,.47,1)]
        assert np.linalg.norm(p[1]-(p[0]+p[-1])/2)>.14
        assert p[2][0]-p[0][0]>.56 if tag=='N' else abs(p[2][2])<1.1
    issues=list(attachment_issues(parts))
    if not np.allclose(np.ptp(v,axis=0)*SCALE,np.array([30.7,10.9,38.7])*.3048,atol=.005):
        issues.append('extent mismatch')
    for tag in 'LR':
        assert s['elevator_'+tag]['parent']=='yaw_'+tag
        assert s['trim_'+tag]['parent']=='elevator_'+tag
        assert np.allclose(np.degrees(abs(s['flap_'+tag]['angle']))*np.array(s['flap_'+tag]['motion'])[:,1],[0,15,39])
    return issues

def check(steps=100,folder=ROOT):
    m=json.loads((folder/'visionjet.json').read_bytes())
    issues=set(check_structure(m))
    s={r['id']:r for r in m['surfaces']}
    def unpack(g):
        v,f=geometry(g)
        return v,f,np.repeat([e['name'].split('.')[0] for e in g],[len(geometry([e])[1]) for e in g])
    data={k:unpack(r['e']) for k,r in s.items()}
    static=[e for g in m['parts'].values() for e in g]
    def body(v,f,n):return tree(v,f),v.min(axis=0),v.max(axis=0),n
    def at(k,q):
        v,f,n=data[k]
        t=pose(s,k,q)
        return v@t[:3,:3].T+t[:3,3],f,n
    hull=body(*unpack(static))
    neutral={k:body(*at(k,{})) for k in s}
    hits={}
    def test(k,a,n,b,t):
        if (a[1]>b[2]).any() or (a[2]<b[1]).any():return
        for i,j in a[0].overlap(b[0]):
            hits.setdefault((k,str(a[3][i]),n,str(b[3][j])),[t,t])[1]=t
    def desc(k,ch):
        r=s[k]
        return r['channel']==ch or ('parent' in r and desc(r['parent'],ch))
    count=0
    s['rotor_C'].update(channel='spin',angle=2*np.pi)
    for ctl in m['controls']+[dict(id='spin',min=0)]:
        ch=ctl['id']
        if ch=='wheels':continue
        group=[k for k in s if desc(k,ch)]
        grid=set(i/steps for i in range(ctl['min']*steps,steps+1))
        for k in group:grid.update(t for t,_ in s[k].get('motion',[]))
        for t in sorted(grid):
            moved={k:body(*at(k,{ch:t})) for k in group}
            for i,k in enumerate(group):
                count+=1
                a=moved[k]
                test(k,a,'hull',hull,t)
                for n in group[i+1:]:test(k,a,n,moved[n],t)
                for n,b in neutral.items():
                    if n not in group:test(k,a,n,b,t)
    # Combine both mixer inputs and check the tab through the full trim range.
    for yaw in (-1,1):
        for trim in (-1,1):
            for e in np.linspace(-1,1,2*steps+1):
                for tag in 'LR':
                    q=dict(rudder=yaw,elevators=e,trim=trim)
                    for k in ('elevator_'+tag,'trim_'+tag):
                        test(k,body(*at(k,q)),'hull',hull,e)
                        count+=1
    for (a,pa,b,pb),(lo,hi) in sorted(hits.items()):
        if pa in ('Hinge sleeve','Nose hinge clevis') and pb=='Sill pin':continue
        if (pa,pb) in (('Trunnion housing','Wing pivot'),('Nose oleo','Nose trunnion'),
                       ('Drag brace','Nose trunnion'),('Flap horn','Flap support'),('Step link','Tread')):continue
        if {pa,pb} in ({'Ruddervator','Mixer shaft'},{'Polished rod','Fork crown'}):continue
        if pa in ('Axle','Castor axle') and b.startswith('wheel_') and (pb.endswith(' hub') or pb in ('Axle cap','Flange')):continue
        issues.add(f'{a} {pa} / {b} {pb} at {lo:.3f}–{hi:.3f}')
    for tag in 'LR':
        for fitting in ('Hinge sleeve','Nose hinge clevis'):
            assert ('nose_leaf_'+tag,fitting,'hull','Sill pin') in hits
    closed=tree(*geometry(static+[e for n in ('nose_leaf_L','nose_leaf_R') for e in s[n]['e']]))
    for tag in 'LRN':
        k='wheel_'+tag
        pts=at(k,{'gear':1})[0]
        print('STOWED',tag,pts.min(0)*SCALE,pts.max(0)*SCALE,flush=True)
        if tag=='N':
            for v in [v for v in itertools.product((-1,0,1),repeat=3) if any(v)]+[(.7,-1,-1),(-.7,-1,-1),(.7,-1,1),(-.7,-1,1)]:
                n=sum(closed.ray_cast(Vector(p),Vector(v))[2] is None for p in pts)
                if n:issues.add(f'Exposed nose tyre {v} {n}')
        else:
            if pts[:,1].min()*SCALE<.74:issues.add('wheel below recess')
            assert closed.ray_cast(Vector(pts.mean(0)),Vector((0,-1,0)))[2] is None
            if any(closed.ray_cast(Vector(p),Vector((0,1,0)))[2] is None for p in pts):
                issues.add('Open wing roof')
    print('SWEEPS',count,'CONTACT PAIRS',len(hits),flush=True)
    for issue in sorted(issues):print(issue,flush=True)
    return issues

if __name__=='__main__':
    assert not check(int(sys.argv[-1]) if '--' in sys.argv else 100)
