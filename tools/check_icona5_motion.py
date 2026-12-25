"""Check interactions in the packed ICON A5 in Blender background mode."""
import sys,json,itertools
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
from check_transport_motion import Rig,geometry,pose,ROOT,bound,tree

def check_structure(m):
    s={i['id']:i for i in m['surfaces']}
    assert len(s)==len(m['surfaces']) and all(i['e'] for i in s.values())
    v,f=geometry([e for part in m['parts'].values() for e in part]+[e for r in s.values() for e in r['e']])
    scale=23*.3048/12
    dims=np.ptp(v,axis=0)*scale
    print('SIZE',dims,len(f),'triangles',flush=True)
    assert np.isfinite(v).all() and f.min()>=0 and f.max()<len(v)
    issues=set()
    if abs(v[:,1].min())>.001:issues.add('Ground')
    if not np.allclose(dims,[7.0104,2.286,10.60704],atol=.003):issues.add('Dimensions')
    if not (np.linalg.norm(np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]),axis=1)>0).all():issues.add('Null face')
    for tag in 'LRN':
        k='wheel_'+tag
        assert 'visibleFrom' not in s[k] and 'travel' not in s['gear_'+tag]
        p=[(pose(s,k,dict(gear=t))@np.r_[s[k]['pv'],1])[:3]*scale for t in (0,.5,1)]
        if np.linalg.norm(p[1]-(p[0]+p[2])*.5)<.062:issues.add('arc '+tag)
    assert set(m['anchors'])==set(m['parts']) and all(m['parts'][k] for k in m['parts'] if k!='wingtip')
    assert all(any(e.get('detailPart')=='wingtip' for e in s['twist_'+side]['e']) for side in 'LR')
    assert all(k in s for k in m['meta']['movingAnchors'].values())
    assert all(p['pv'] and p['e'] for p in s.values())
    assert m['meta']['propellerBlades']==3 and any(e['c'][-1]<.7 for e in s['canopy']['e'])
    front,left,right=[np.array(s['wheel_'+t]['pv'])*scale for t in 'NLR']
    assert np.allclose([front[0]-left[0],right[2]-left[2]],[2.34696,1.76784],atol=.0001)
    return issues

def coupling(a,pa,b,pb):
    if pa=='Axle' and b.startswith('wheel_') and (pb.endswith(' hub') or pb in ('Axle cap','Flange')):return True
    return (pa,pb) in [('Carrier','Trunnion'),('Glass spring','Trunnion'),('Knuckle','Bracket'),
                       ('Wing pin','Collar'),('Wing pin','Wing spar'),('Collar','Wing spar'),
                       ('Rail socket','Fore slide'),('Yoke','Pivot eye'),('Yoke','Wing spar'),('Cast collar','Nose pin'),('Crown','Caster head'),
                       ('Hinge link','Canopy bearing'),('Aft door','Door hinge'),
                       ('Elevator','Fork shoe'),('Tab pin','Tab'),('Prop shaft','Hub flange'),
                       ('Rudder','Post'),('Water yoke','Rudder post'),('Water yoke','Water rudder')]

def check(steps=60,folder=ROOT):
    m=json.loads((folder/'icona5.json').read_bytes())
    issues=check_structure(m)
    rig=Rig(m)
    rig.sweep(steps)
    scale=23*.3048/12
    # Measure folded panels alone: tailplane, Seawing ends remain in place.
    def panels(f):
        pts=[rig.at(k,{'wing_fold':f})[0] for k in rig.s if rig.follows(k,'wing_fold')]
        return np.vstack(pts)*scale
    folded=panels(1)
    span=np.ptp(folded[:,2])
    tipoff=np.ptp(panels(.2)[:,2])
    print('STOW',span,'EXTENSION',(tipoff-10.60704)/2,flush=True)
    assert abs(span-7.8*.3048)<.004 and abs(tipoff-10.60704-1.066)<.002
    assert -folded[:,0].min()<3.508
    for j in [-1,1]:
        latch=np.r_[3.5052-6.469,2.135,j*1.039]
        close=folded[np.abs(folded[:,0]-latch[0])<.017]
        assert np.linalg.norm(close-latch,axis=1).min()<.021
    # Match the prop sweep to the handbook's Ø68" circle and test the boom.
    p=rig.s['pusher']
    offset=(rig.at('pusher',{})[0]-p['pv'])*scale
    r=np.linalg.norm(offset[:,1:],axis=1).max()
    assert abs(2*r-1.7272)<.001 and abs(r+p['pv'][1]*scale-8.3*.3048)<.003
    for t in np.linspace(0,1,steps+1):
        rig.sample(dict(spin=t),'disc',t,['pusher'])
    for a,b in [('rudder','water'),('elevators','trim'),('rudder','elevators'),('gear','wheels'),
                ('flaps','ailerons'),('gear','canopy'),('wing_fold','canopy'),('wing_fold','engine_access')]:
        group=[k for k in rig.s if rig.follows(k,a) or rig.follows(k,b)]
        for t in np.linspace(rig.channels[a],1,max(8,steps//4)+1):
            for end in ([1] if not rig.channels[b] else [-1,1]):
                rig.sample({a:t,b:end},a+'+'+b,t,group)
    issues|=rig.report(coupling)
    closed=rig.enclosure(['apron','aft_L','aft_R','gear_N'],dict(gear=1))
    for k in ('wheel_L','wheel_R','wheel_N'):
        directions=[v for v in itertools.product((-1,0,1),repeat=3) if any(v)] if k=='wheel_N' else [(0,1,0),(0,-1,0)]
        n=rig.exposed(k,closed,dict(gear=1),directions)
        print(k,n)
        if k=='wheel_N':
            if any(n):issues.add('Exposed nose '+str(n))
        elif n[0] or not n[1]:issues.add('Check main wheel '+k+' '+str(n))
    for line in sorted(issues):print(line,flush=True)
    return issues

if __name__=='__main__':
    steps=int(sys.argv[sys.argv.index('--')+1])
    if check(steps):raise RuntimeError('A5 collision')
