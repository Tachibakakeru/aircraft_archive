"""Checks on the actual v2 output (metres), including parented parts.
blender -b --python-exit-code 1 -P tools/check_classic_motion.py -- 100 a318 a319 a320
"""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from check_transport_motion import Rig,ROOT,json,geometry,np

SIZES={'a318':(31.45,12.56,34.10,10.25),'a319':(33.84,11.76,34.1,11.04),'a320':(37.57,11.76,35.8,12.64)}
SIZES['beluga']=(56.15,17.24,44.84,18.60,9.60)
SIZES['b748']=(76.25,19.35,68.4,28.12,11)
SIZES['dc9']=(36.37,8.46,28.44,16.22,5.)
SIZES['md80']=(45.06,9.108,32.85,22.05,5.08)
SIZES['b717']=(37.80,8.916,28.448,17.6,4.90)
SIZES['b727']=(46.68,10.36,32.92,19.28,5.72)
SIZES['dc10']=(55.35,17.55,50.39,22.06,10.67)
SIZES['md11']=(61.62,17.60,51.97,24.61,10.67)
SIZES['q400']=(32.83,8.34,28.42,13.99,8.80)
SIZES['bae146']=(28.55,8.61,26.34,11.20,4.72)
SIZES['b707']=(46.61,12.80,44.42,17.98,6.73)
SIZES['b753']=(54.43,13.56,38.06,22.35,7.32)
SIZES['a333']=(63.67,16.83,60.30,25.38,10.68)
def coupled(k,p,l,q):
    if k=='elevator_'+l[-1] and l.startswith('trim_') and q=='Trim torque link' and p==k:return True
    if k.startswith('trim_') and p in ('End fairing','Stabilizer '+k[-1]) and l=='hull' and q in ('Whale back','Pressure shell'):return True
    # Physical interfaces at each spindle, steering sleeve and beam pivot.
    if k.startswith('aileron_') and l=='droop_'+k.split('_')[1] and q=='Droop hinge':return True
    if k.startswith('bogie_') and p.startswith('Truck beam ') and l=='gear_'+k[-1] and q in ('Piston '+k[-1],'Pitch trim piston'):return True
    if k.startswith('trim_') and p=='Horizontal stabilizer '+k[-1] and l=='hull' and q in ('Pressure shell','Tail ribbon'):return True
    if k=='gear_nose' and p in ('Lamp bracket','Upper oleo nose') and l=='steer_nose' and q=='Piston nose':return True
    if k.startswith('body_level_') and p=='Body knuckle' and q in ('Body beam','Sliding leg'):return True
    if k.startswith('body_steer_') and p=='Body beam' and q=='Sliding leg':return True
    if p=='Sliding leg' and q in ('Body torque collar','Body upper barrel'):return True
    if p.startswith('Axle') and l.startswith('wheel_') and (q=='Flange' or q.endswith(' hub')):return True
    if l==k+'_arm' and p in ('Door seal','Door skin') and q=='Door crank':return True
    if p=='Stabilizer root sleeve' and q in ('Pressure shell','Tail sweep','Tail ribbon'):return True
    if p.startswith('Horizontal stabilizer ') and q=='Trim spindle':return True
    if p=='Polished piston' and l=='steer_nose' and q=='Axle':return True
    if k.startswith('leading_edge_tracks_'):
        _,_,side,i=p.split()
        return (l=='hull' and q=='Wing torsion box '+side) or l==q==f'slat_{side}_{i}'
    if p=='Axle' and l.startswith('wheel_') and (q.endswith(' hub') or q in ('Axle cap','Flange')):return True
    if p=='AV hub' and q=='Blade cuff' and l.startswith(k+'_'):return True
    if p=='Blade cuff' and q=='Pitch bearing' and l==k[:-1]+'beta_'+k[-1]:return True
    if p=='Handrail elbow' and q=='Handrail' and l=='handrail_'+k.split('_')[1]:return True
    if p in ('Bogie yoke','Pivot pin') and q=='Wheel lever' and l=='lever_'+k[-1]:return True
    if k.startswith('actuator_') and l=='airbrake_'+k[-1]:
        return p in ('Brake cylinder','Chrome piston') and q in ('Brake clevis','Brake bracket')
    if p=='Moving flap track fairing tail' and q=='Flap carriage rail':return True
    return False

def attachments(m):
    """A collision-free sweep alone will not catch a floating engine or T-tail."""
    from check_fleet44_motion import tree
    parts=m['parts']
    def moving(part):
        return [e for r in m['surfaces'] if r['part']==part for e in r['e']]
    def group(es):return tree(*geometry(es)) if es else None
    def touch(a,b):return bool(a and b and a.overlap(b))
    # A stationary wheel well can poke through the radome even when
    # every moving wheel clears it. Test the finished, quantized shell.
    from mathutils import Vector
    shell=group([e for e in parts['fuselage'] if e['name'].startswith('Pressure shell')])
    if shell:
        for e in parts['gear']:
            if e['name'].startswith(('Gear vestibule','Wheel bulkhead')):
                for x,y,z in geometry([e])[0]:
                    if x>4.5 and abs(z)>.0001:
                        assert shell.ray_cast(Vector((x,y,z)),Vector((0,1,0)))[2] is not None,(e['name'],x,y,z)
    body=group(parts['fuselage'])
    wing=group(parts['wing'])
    tail=group(parts['hstab']+moving('hstab'))
    fin=group(parts['vstab'])
    assert touch(body,fin) and (touch(body,tail) or touch(tail,fin)),'empennage attachment'
    engine=parts['engine']
    if m['meta'].get('propellerBlades'):
        assert touch(wing,group(engine))
        return
    mounts=[e for e in engine if e['name'].startswith(('Engine pylon','Pylon.','Trent pylon','CF6 pylon',
        'Strut fairing','Rear pylon')) or e['name']=='Pylon']
    turbines=group([e for e in engine if e not in mounts])
    for e in mounts:
        support=group([e])
        assert touch(support,turbines) and (touch(support,wing) or touch(support,body)),e['name']
    if m['meta']['engines']==3:
        assert touch(fin,turbines),'centre engine'
    assert len(mounts)+(m['meta']['engines']==3)==m['meta']['engines'],(len(mounts),m['meta']['engines'])

def check(k,steps):
    m=json.loads((ROOT/(k+'.json')).read_bytes())
    size=SIZES[k]
    scale=size[0]/12
    s={x['id']:x for x in m['surfaces']}
    groups=m['parts']
    assert len(s)==len(m['surfaces']) and all(r['e'] for r in s.values())
    assert set(m['anchors'])==set(groups)
    assert {c['id'] for c in m['controls']}=={r['channel'] for r in s.values() if 'rpm' not in r}
    flat=[e for part in groups.values() for e in part]+[e for r in s.values() for e in r['e']]
    v,f=geometry(flat)
    extent=np.ptp(v,axis=0)*scale
    print('SIZE',k,extent,len(f),'triangles',flush=True)
    assert np.isfinite(v).all() and f.min()>=0 and f.max()<len(v)
    assert (np.linalg.norm(np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]),axis=1)>0).all()
    issues=set()
    attachments(m)
    rig=Rig(m)
    if k=='beluga':
        from check_fleet44_motion import tree
        hood=s['nose_hatch']['e']
        skins=tree(*geometry([e for e in hood if e['name'].startswith('Upper cargo hood')]))
        for e in hood:
            if e['name'].startswith(('Hatch hoop','Hatch stringer','Cargo lining')):
                assert not skins.overlap(tree(*geometry([e]))),e['name']
    if k in ('a320','a333'):
        leaf=s['lower_hold']
        assert leaf['angle']>0
        door=rig.at('lower_hold',dict(lower_hold=1))[0]
        shut=rig.at('lower_hold',{})[0]
        assert door[:,1].min()>shut[:,1].min()+.32/scale and abs(door[:,2].mean())<abs(shut[:,2].mean())
    if not np.allclose(extent,size[:3],atol=.016) or abs(v[:,1].min())>.0001:issues.add('dimensions or contact')
    track=size[4] if len(size)>4 else 7.59
    l,r,n=[np.array(s[key]['pv'])*scale for key in ('bogie_L','bogie_R','wheel_nose') if key in s] if 'bogie_L' in s else [np.array(s['wheel_'+tag]['pv'])*scale for tag in ('L','R','nose')]
    assert np.allclose([abs(l[2]-r[2]),n[0]-l[0]],[track,size[3]])
    if k=='bae146':
        for t in np.linspace(0,1,steps+1):
            # The piston and cylinder must stay coaxial with positive
            # overlap throughout the full 0–60 degree clamshell sweep.
            halves=[rig.at('actuator_'+side,dict(airbrake=t))[0]*scale for side in 'LR']
            assert np.allclose(*[v[:,0:2].mean(0) for v in halves],atol=.001)
            assert min(v[:,2].max() for v in halves)-max(v[:,2].min() for v in halves)>.048
            for key in rig.dependencies['gear']:
                z=rig.at(key,dict(gear=t))[0][:,1].min()*scale
                assert z>=-.0001,(key,t,z)
    rig.sweep(steps)
    for a,b in [('slats','reverse'),('slats','fan_cowl'),('flaps','ailerons'),('flaps','spoilers'),
                ('gear','flaps'),('elevators','rudder'),('trim','elevators'),('trim','rudder'),('cabin_doors','cargo_bulk'),('pitch','spin'),('flaps','engine_access')]:
        if not {a,b}<=set(rig.channels):continue
        ids=rig.dependencies[a]|rig.dependencies[b]
        for t in np.linspace(rig.channels[a],1,max(6,steps//5)):
            for end in ([1] if not rig.channels[b] else [-1,1]):
                rig.sample({a:t,b:end},a+'+'+b,t,sorted(ids))
    for ch in ('cargo_fwd','cargo_mid','cargo_aft','cargo_bulk','lower_hold'):
        if ch in rig.channels:
            for t in np.linspace(0,.08,steps+1):rig.sample({ch:t},ch,t,rig.dependencies[ch])
    if 'bogie_L' in s:
        from check_belugaxl_motion import coupling
        issues|=rig.report(lambda *t:coupling(t) or coupled(*t))
    else:issues|=rig.report(coupled)
    closed=rig.enclosure([i for i in rig.s if '_door_' in i or i.startswith('bay_flank_') or i in ('gear_L','gear_R','gear_nose')],dict(gear=1))
    for name in sorted(rig.dependencies['wheels']):
        misses=rig.exposed(name,closed,dict(gear=1),[(1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1)])
        if any(misses):issues.add(name+' gaps '+str(misses))
    for line in sorted(issues):print(line,flush=True)
    if not issues:print('PASS',k,flush=True)
    return issues

if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:]
    failed=[k for k in args[1:] if check(k,int(args[0]))]
    assert not failed,failed
