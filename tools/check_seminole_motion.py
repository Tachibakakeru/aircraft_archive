"""Piper PA-44-180: geometry sampled from the actual viewer file using Blender BVHs."""
import sys,json
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
from check_transport_motion import Rig,geometry,pose,ROOT
from check_fleet44_motion import attachment_issues

SCALE=8.412/12
def check_structure(m):
    s={i['id']:i for i in m['surfaces']}
    assert len(s)==len(m['surfaces']) and all(r['e'] for r in s.values())
    assert set(m['parts'])==set(m['anchors']) and all(m['parts'].values())
    assert {c['id'] for c in m['controls']}=={r['channel'] for r in s.values() if 'rpm' not in r}
    for k,n in {'flaps':2,'pitch':4,'ailerons':2,'wheels':3,'engine_access':2,'cargo_aft':1,'cooling_L':1,'cooling_R':1}.items():
        assert sum(r['channel']==k for r in s.values())==n
    assert len([r for r in s.values() if 'rpm' in r])==2
    rows=[e for g in m['parts'].values() for e in g]+[e for r in s.values() for e in r['e']]
    v,f=geometry(rows)
    print('SIZE',np.ptp(v,axis=0)*SCALE,len(f),'triangles',flush=True)
    assert np.isfinite(v).all() and f.min()>=0 and f.max()<len(v) and abs(v[:,1].min())<.0001
    assert (np.linalg.norm(np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]),axis=1)>0).all()
    assert np.allclose(np.ptp(v,axis=0)*SCALE,[8.412,2.591,11.75],atol=.005)
    for n in 'LRN':
        key='wheel_'+n
        r=s[key]
        assert not r.get('visibleFrom') and not s['gear_'+n].get('travel')
        p=[(pose(s,key,dict(gear=t))@np.r_[r['pv'],1])[:3]*SCALE for t in (0,.5,1)]
        assert np.linalg.norm(p[1]-(p[0]+p[2])*.5)>.155
        assert p[2][0]-p[0][0]<-.652 if n=='N' else np.allclose([abs(p[2][2]),p[2][1]],[.919,.749],atol=.002)
    assert np.allclose(s['prop_L']['ax'], -np.array(s['prop_R']['ax']))
    for tag in 'LR':
        assert s['trim_'+tag]['parent']=='pitch_link_'+tag
        assert s['pitch_link_'+tag]['parent']=='stabilator_'+tag
        assert s['shield_'+tag]['motion'][0][1]==1
    l,r,n=[np.array(s['wheel_'+tag]['pv'])*SCALE for tag in 'LRN']
    assert np.allclose([abs(l[2]-r[2]),n[0]-l[0]],[3.212,2.56])
    assert any('glazing' in e['name'] for e in s['pilot']['e'])
    assert s['prop_L']['ax'][0]>.999
    for tag in 'LR':
        # Probe the actual stowed sidewalls, not just the wheel pivots.
        key='wheel_'+tag
        tyre=geometry([e for e in s[key]['e'] if 'tyre' in e['name']])[0]
        stowed=pose(s,key,{'gear':1})
        low=(tyre @ stowed[1,:3]+stowed[1,3]).min()*SCALE
        assert .661<low<.688, (tag,low)
        assert s['outlet_'+tag]['angle']<0
        assert s['prop_'+tag+'_0']['angle']*s['prop_'+tag]['ax'][0]>0
    return list(attachment_issues(m['parts']))

def coupling(a,pa,b,pb):
    if pa=='Axle' and b.startswith('wheel_') and (pb.endswith(' hub') or pb in ('Axle cap','Flange')):return True
    return (pa,pb) in [('Socket','Spar pin'),('Nose barrel','Nose trunnion'),('Nose barrel','Piston'),
                      ('Knuckle arm','Keeper'),('Nose knuckle','Hinge foot'),('Nose knuckle','Keeper'),
                      ('Aileron bearing','Pivot tube'),('Flap hinge','Flap support'),('Shield arm','Shield hinge'),
                      ('Drive shaft','IO360 case'),('Polished spinner','Pitch collar'),('Pitch sleeve','Pitch spindle'),
                      ('Stabilator','Pitch spindle'),('Tab shaft','Arm'),('Rudder','Rudder shaft'),
                      ('Main piston','Axle cap'),('Outlet spindle','Exit hinge')]

def check(steps=100,folder=ROOT):
    m=json.loads((folder/'seminole.json').read_bytes())
    issues=set(check_structure(m))
    rig=Rig(m)
    rig.sweep(steps)
    for a,b in [('gear','flaps'),('elevators','trim'),('rudder','yaw_trim'),('cargo_aft','flaps'),('cabin_doors','engine_access'),
                ('cargo_aft','engine_access'),('spin','pitch'),('engine_access','cooling_L'),('engine_access','cooling_R'),('elevators','rudder'),('flaps','ailerons')]:
        group=[k for k in rig.s if any(rig.follows(k,ch) for ch in (a,b))]
        for t in np.linspace(rig.channels[a],1,max(7,steps//4)):
            for end in ([1] if not rig.channels[b] else [-1,1]):
                rig.sample({a:t,b:end},a+'+'+b,t,group)
    gear=[k for k in rig.s if rig.follows(k,'gear')]
    for t in np.linspace(.79,1,max(24,steps)):
        rig.sample(dict(gear=t),'gear close',t,gear)
    # A propeller at feather can graze the inlet only at a particular
    # clock position. Sample a full spin at each intermediate pitch.
    from check_transport_motion import bound
    for tag in 'LR':
        blades=[f'prop_{tag}_{i}' for i in range(2)]
        for t in np.linspace(0,1,max(7,steps//11)):
            for f in np.linspace(0,1,max(21,steps//2),endpoint=False):
                for k in blades:
                    rig.pair(k,bound(*rig.at(k,dict(spin=f,pitch=t))),'hull',rig.hull,t,'feather')
                    rig.count+=1
    issues|=rig.report(coupling)
    closed=rig.enclosure([k for k in rig.s if k.startswith(('shield_','fore_door_','gear_'))],dict(gear=1))
    for k in ('wheel_L','wheel_R','wheel_N'):
        n=rig.exposed(k,closed,dict(gear=1),[(1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1),
            (1,-1,1),(1,-1,-1),(-1,-1,1),(-1,-1,-1)])
        if k=='wheel_N':
            if any(n):issues.add('Exposed nose '+str(n))
        elif n[2] or not n[3]:issues.add('Check main wheel '+k+' '+str(n))
    print('ENCLOSURE tested L/R/N x10',flush=True)
    for line in sorted(issues):print(line,flush=True)
    return issues
if __name__=='__main__':assert not check(int(sys.argv[-1]) if '--' in sys.argv else 100)
