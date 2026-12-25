"""L 410 NG metric regression and combined-control BVH sweeps of the v2 export."""
import json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from check_fleet44_motion import geometry, tree, pose, ROOT, attachment_issues
import numpy as np
from mathutils import Vector

SCALE=15.10/12

def check_structure(model):
    parts=model['parts']
    rig={s['id']:s for s in model['surfaces']}
    assert all(parts.values()) and set(model['anchors'])==set(parts)
    assert len(rig)==len(model['surfaces']) and all(r['e'] for r in rig.values())
    assert {c['id'] for c in model['controls']}=={r['channel'] for r in rig.values() if 'rpm' not in r}
    for n,r in rig.items():
        if 'parent' in r:assert list(rig).index(r['parent'])<list(rig).index(n)
    v,f=geometry([e for g in parts.values() for e in g]+[e for r in rig.values() for e in r['e']])
    assert f.min()>=0 and f.max()<len(v) and np.isfinite(v).all()
    assert (np.linalg.norm(np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]),axis=1)>0).all()
    print('Dimensions',np.ptp(v,axis=0)*SCALE,'triangles',len(f),flush=True)
    assert np.allclose(np.ptp(v,axis=0)*SCALE,[15.10,5.97,19.48],atol=.005)
    assert abs(v[:,1].min())<.0001
    a,b,n=[np.array(rig['wheel_'+k]['pv'])*SCALE for k in 'LRN']
    assert np.allclose([abs(a[2]-b[2]),n[0]-a[0]],[3.65,3.67])
    assert abs(abs(rig['prop_L']['pv'][2]-rig['prop_R']['pv'][2])*SCALE-4.82)<1e-5
    assert len([k for k in rig if k.startswith('beta_prop_')])==10
    for tag in 'LRN':
        k='wheel_'+tag
        q=rig[k]
        assert not q.get('visibleFrom') and 'travel' not in rig['gear_'+tag]
        pts=[(pose(rig,k,{'gear':t})@np.r_[q['pv'],1])[:3]*SCALE for t in (0,.45,1)]
        assert np.linalg.norm(pts[1]-(pts[0]+pts[2])/2)>.18
        assert pts[2][0]-pts[0][0]>.8 if tag=='N' else abs(pts[2][2])<1
    return list(attachment_issues(parts))

def check(steps=100,folder=ROOT):
    m=json.loads((folder/'l410ng.json').read_bytes())
    s={r['id']:r for r in m['surfaces']}
    issues=set(check_structure(m))
    def unpack(group):
        v,f=geometry(group)
        labels=np.repeat([e['name'].split('.')[0] for e in group],[len(geometry([e])[1]) for e in group])
        return v,f,labels
    static=[e for p in m['parts'].values() for e in p]
    data={k:unpack(r['e']) for k,r in s.items()}
    fixed=unpack(static)
    def body(v,f,labels):return tree(v,f),v.min(axis=0),v.max(axis=0),labels
    hull=body(*fixed)
    def at(n,values):
        v,f,names=data[n]
        mat=pose(s,n,values)
        return v@mat[:3,:3].T+mat[:3,3],f,names
    contacts={}
    def test(n,a,k,b,t):
        if (a[1]>b[2]).any() or (b[1]>a[2]).any():return
        for i,j in a[0].overlap(b[0]):
            key=(n,str(a[3][i]),k,str(b[3][j]))
            contacts.setdefault(key,[t,t])[1]=t
    neutral={k:body(*at(k,{})) for k in s}
    legs=[k for k in s if k.startswith(('gear_','steer_','wheel_'))]
    covers=[k for k,r in s.items() if r['channel']=='gear' and k not in legs]
    controls={r['id']:r['min'] for r in m['controls']}
    count=0
    for ch,mn in controls.items():
        if ch in ('steer','wheels'):continue
        group=legs+covers if ch=='gear' else [k for k,r in s.items() if r['channel']==ch]
        grid=set(i/steps for i in range(mn*steps,steps+1))
        for k in group:grid.update(t for t,_ in s[k].get('motion',[]))
        for t in sorted(grid):
            meshes={k:body(*at(k,{ch:t})) for k in group}
            for i,k in enumerate(group):
                count+=1
                test(k,meshes[k],'hull',hull,t)
                for j in group[i+1:]:
                    if k in legs and j in legs:continue
                    test(k,meshes[k],j,meshes[j],t)
                if ch in ('reverse','pitch'): continue
                for n,b in neutral.items():
                    if n not in group:test(k,meshes[k],n,b,t)
    # Nose fork steering while extended. In flight the viewer centres the fork.
    for t in np.linspace(-1,1,2*steps+1):
        for k in ('steer_nose','wheel_N'):
            a=body(*at(k,{'steer':t}))
            count+=1
            test(k,a,'hull',hull,t)
            for n in covers:test(k,a,n,neutral[n],t)
    # Prop rotation and blade pitch including the reverse stop. Check against
    # the crew door, the open bonnet and the fixed nacelle at each index.
    for t in np.linspace(0,1,steps+1):
        for k in ('prop_L_0','prop_R_0'):
            p=s[s[s[k]['parent']]['parent']]
            p['angle']=np.pi*2
            p['channel']='spin'
            for pitch in ({'reverse':1},{'pitch':1},{}):
                a=body(*at(k,dict(spin=t,**pitch)))
                count+=1
                test(k,a,'hull',hull,t)
                for n in ('crew_door','cowling_L','cowling_R'):
                    test(k,a,n,body(*at(n,{s[n]['channel']:1})),t)
    for k,(lo,hi) in sorted(contacts.items()):
        a,pa,b,pb=k
        if b=='hull' and pb=='Trunnion pin' and pa in ('Main oleo','Forward jack','Swing brace'):continue
        issues.add(' | '.join(k)+f' at {lo:.3f} to {hi:.3f}')
    enclosure=tree(*geometry(static+[e for n in covers for e in s[n]['e']]))
    misses=0
    for k in legs:
        points=at(k,{'gear':1})[0]
        for v in [(0,-1,0),(0,1,0),(0,0,-1),(0,0,1),(1,0,0),(-1,0,0),(.7,-1,-1),(-.7,-1,-1),(.7,-1,1),(-.7,-1,1)]:
            ray=Vector(v)
            escaped=[p for p in points if enclosure.ray_cast(Vector(p),ray)[2] is None]
            if escaped:
                misses+=len(escaped)
                issues.add(f'Exposed {k} {v} {len(escaped)}/{len(points)} e.g. {np.round(escaped[0]*SCALE,3)}')
    print('SWEEPS',count,'CONTACT PAIRS',len(contacts),'MISSED RAYS',misses,flush=True)
    for issue in sorted(issues):print(issue,flush=True)
    return issues

if __name__=='__main__':
    assert not check(int(sys.argv[-1]) if '--' in sys.argv else 100)
