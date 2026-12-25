"""ACJ TwoTwenty / BD-500-1A10. Actual exported mesh and rig tests."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from check_transport_motion import Rig,np,ROOT,pose,geometry,json,Vector

SIZES={'acj220':(34.9758,11.749,13.0988),'cs100':(34.9758,11.749,13.0988),
       'cs300':(38.6893,11.716,15.2324)}

def check_structure(m,key='acj220'):
    length,height,wb=SIZES[key]
    SCALE=length/12
    s={i['id']:i for i in m['surfaces']}
    assert len(s)==len(m['surfaces']) and all(r['e'] for r in s.values())
    assert set(m['parts'])==set(m['anchors']) and all(es or any(r['part']==p for r in s.values()) for p,es in m['parts'].items())
    assert {c['id'] for c in m['controls']}=={r['channel'] for r in s.values() if 'rpm' not in r}
    for k,n in {'flaps':4,'spoilers':10,'ailerons':2,'wheels':3,'reverse':2,'fan_cowl':4}.items():
        assert sum(r['channel']==k for r in s.values())==n
    assert sum(k.startswith('slat_') for k in s)==8
    assert sum(k.startswith(('nose_fore_','nose_aft_')) for k in s)==4
    assert len([r for r in s.values() if 'rpm' in r])==2
    rows=[e for g in m['parts'].values() for e in g]+[e for r in s.values() for e in r['e']]
    v,f=geometry(rows)
    print('SIZE',np.ptp(v,axis=0)*SCALE,len(f),'triangles',flush=True)
    assert np.isfinite(v).all() and f.min()>=0 and f.max()<len(v) and abs(v[:,1].min())<.0001
    assert (np.linalg.norm(np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]),axis=1)>0).all()
    assert np.allclose(np.ptp(v,axis=0)*SCALE,[length,height,35.0855],atol=.015)
    for n in 'LRN':
        key='wheel_'+n
        r=s[key]
        assert not r.get('visibleFrom') and not s['gear_'+n].get('travel')
        p=[(pose(s,key,dict(gear=t))@np.r_[r['pv'],1])[:3]*SCALE for t in (0,.5,1)]
        assert np.linalg.norm(p[1]-(p[0]+p[2])*.5)>.33
        assert p[2][0]-p[0][0]>1. if n=='N' else abs(p[2][2])<1.92
        wheels=[geometry([e])[0][:,2].mean()*SCALE for e in r['e'] if ' tyre' in e['name']]
        assert len(wheels)==2 and abs(abs(wheels[0]-wheels[1])-(.4717 if n=='N' else .889))<.002
    l,r,n=[np.array(s['wheel_'+tag]['pv'])*SCALE for tag in 'LRN']
    assert np.allclose([abs(l[2]-r[2]),n[0]-l[0]],[6.731,wb])
    return []

def coupling(a,pa,b,pb):
    # The stabilizer root enters the tailcone through the painted fairing.
    if a.startswith('trim_') and pa in ('Stabilizer '+a[-1],'Tail root '+a[-1]) and b=='hull' and pb in ('Pressure shell','Aft livery','Tail sweep'):return True
    if pa in ('Nose axle','Main axle') and b.startswith('wheel_') and (pb.endswith(' hub') or pb in ('Axle cap','Flange')):return True
    if (pa,pb) in [('Nose piston','Nose fork'),('Main sleeve','Main trunnion'),
                   ('Pin strap','Nose hinge pin'),('Nose cylinder','Nose trunnion'),
                   ('Drag stay','Nose trunnion'),('Moving flap track fairing tail','Flap carriage rail')]:return True
    if a.startswith('leading_edge_tracks_'):
        _,_,f,i=pa.split(' ')
        return (b=='hull' and pb=='Wing torsion box '+f) or b==pb==f'slat_{f}_{i}'
    if b==a+'_arm' and pa in ('Door seal','Door skin') and pb=='Door crank':return True
    return False

def check(steps=100,folder=ROOT,model='acj220'):
    m=json.loads((folder/(model+'.json')).read_bytes())
    issues=set(check_structure(m,model))
    rig=Rig(m)
    rig.sweep(steps)
    for ch in ['cargo_fwd','cargo_aft']:
        for t in np.linspace(0,.04,81):rig.sample({ch:t},ch,t,[ch])
    # Push paired flight controls past neighbouring panels. Include
    # engine idle/reverse with the high-lift system independently cycled.
    for a,b in [('slats','reverse'),('slats','fan_cowl'),('flaps','ailerons'),('flaps','spoilers'),
                ('gear','flaps'),('elevators','rudder'),('trim','elevators'),('trim','rudder')]:
        group=[k for k in rig.s if any(rig.follows(k,ch) for ch in (a,b))]
        for t in np.linspace(rig.channels[a],1,max(7,steps//4)):
            for end in ([1] if not rig.channels[b] else [-1,1]):
                rig.sample({a:t,b:end},a+'+'+b,t,group)
    # Independent intermediate sleeve and cowl settings against every
    # slat. Do not assume the closest approach is at a mechanical stop.
    for ch in ['fan_cowl','reverse']:
        for f in ('L','R'):
            slats=[k for k in rig.s if k.startswith('slat_'+f)]
            panels=[k for k in rig.s if rig.s[k]['channel']==ch and ('_'+f) in k]
            from check_transport_motion import bound
            grid=np.linspace(0,1,max(12,steps//3))
            moved=[(k,bound(*rig.at(k,{ch:u}))) for u in grid for k in panels]
            for t in grid:
                for k in slats:
                    a=bound(*rig.at(k,{'slats':t}))
                    for n,b in moved:
                        rig.pair(k,a,n,b,t,'slats+'+ch)
                    rig.count+=1
    # Runs when steering is released and the retraction slider is moved at once.
    group=[k for k in rig.s if rig.follows(k,'gear')]
    for t in np.linspace(0,.15,max(9,steps//4)):
        for sign in (-1,1):
            rig.sample({'gear':t,'steer':sign*(1-t/.15)},'steer+gear',t,group)
    from check_fleet44_motion import attachment_issues
    issues.update(attachment_issues(dict(m['parts'],hstab=[e for r in rig.s.values() if r['part']=='hstab' for e in r['e']])))
    issues|=rig.report(coupling)
    closed=rig.enclosure([k for k in rig.s if k.startswith(('nose_fore_','nose_aft_'))],dict(gear=1))
    misses=rig.exposed('wheel_N',closed,dict(gear=1),[(1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1),
        (1,-1,1),(1,-1,-1),(-1,-1,1),(-1,-1,-1)])
    if any(misses):issues.add('Nose gaps '+str(misses))
    # A closed leg fairing should cover the retraction mechanism but leave
    # the outer tyre face exposed. Probe the shoulder and both corners of
    # the former rectangular cut, not just the wheel vertices.
    shelter=rig.enclosure(['gear_L','gear_R'],dict(gear=1))
    scale=SIZES[model][0]/12
    for k in ('wheel_L','wheel_R'):
        x=rig.s[k]['pv'][0]
        sign=np.sign(rig.s[k]['pv'][2])
        for dx in (-.605,-.46,0,.46,.605):
            for width in (2.28,2.55,2.89,3.15,3.31,3.48):
                hit=shelter.ray_cast(Vector((x+dx/scale,0,sign*width/scale)),Vector((0,1,0)))[0]
                if hit is None or hit.y*scale>2.30:issues.add(f'Open shroud {k} {dx} {width}')
        n=rig.exposed(k,closed,dict(gear=1),[(0,1,0),(0,-1,0)])
        if n[0] or not n[1]:issues.add('Wheel recess '+k+' '+str(n))
    for line in sorted(issues):print(line,flush=True)
    return issues

if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    for model in args[1:] or ['acj220']:
        assert not check(int(args[0]) if args else 100,model=model)
        print('PASS',model,flush=True)
