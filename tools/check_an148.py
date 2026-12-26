"""An-148-100 exported assembly inspection. Run in Blender background mode."""
import sys,json
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
import an148_gear as g
from check_transport_motion import Rig,ROOT,pose,geometry
from check_coaler_gear import mating
S=g.L/12
def contact(k,p,b,t):
    if mating(k,p,b,t):return True
    if k.startswith('stair_stay') and (p,b,t)==('Jamb pin','hull','Stay shoe'):return True
    if k=='entry' and p=='Step eye' and b.startswith('stair_stay') and t=='Toe pin':return True
    if k.startswith('barrel_') and p=='Cylinder eye' and (b,t)==('hull','Cylinder shoe'):return True
    if k in ('fore_hold','rear_hold') and p=='Lift fork' and b.startswith('piston_'+k) and t=='Hatch bearing':return True
    if b=='rear_hold' and t=='Lift fork' and k.startswith('piston_rear_hold') and p=='Hatch bearing':return True
    if k.startswith('flap_') and (p,b,t)==('Fairing pin','hull','Bearing cheek'):return True
    if k.startswith('flap_') and (p,b,t)==('Fairing pin','hull','Fairing rod'):return True
    if k.startswith('piston_') and (p,b,t)==('Actuator pin','spoiler_'+k[-2:],'Upper fork'):return True
    if k.startswith('ram_') and (p,b,t)==('Actuator pin','hull','Lower fork'):return True
    if k.startswith('spoiler_') and (p,b,t)==('Plate hinge','hull','Spar lug'):return True
    if k.startswith('slat_') and (p,b,t)==('Slat monorail','hull','Roller guide'):return True
    if k.startswith('carrier_') and p=='Torque arm' and (b,t) in [('hull','Frame knuckle'),(k[8:],'Handle knuckle')]:return True
    if k=='stair_link' and (p,b,t)==('Sill rod','hull','Slide guide'):return True
    if k=='entry' and b=='toe' and (p,t) in [('Toe sleeve','Toe slide'),('Toe strut','Toe slide')]:return True
    if k=='step6' and (p,b,t)==('Step','toe','Moving step pin'):return True
    if k=='entry':
        if (p,b,t)==('Sill link','stair_link','Sill hinge') or (p,b,t)==('Sill link','stair_link','Threshold pivot'):return True
        if p in ('Rail elbow','Rail support') and b.startswith('handpost') and t=='Rail post':return True
        if p=='Moving step pin' and b.startswith('step') and t=='Step':return True
    if k.startswith('handpost') and (p,b,t)==('Rail pin','toprail','Handrail'):return True
    if k=='bulk_slide' and p=='Track carriage' and (b,t)==('hull','Guide track'):return True
    if k=='bulk' and p=='Cargo roller' and (b,t)==('bulk_slide','Track carriage'):return True
    if k in ('cover_L','cover_R') and (b,t)==('hull','Door spindle') and p in ('Door hinge','Leaf bracket'):return True
    if k in ('gear_L','gear_R'):
        if b=='hull' and t=='Main trunnion' and p in ('Trailing eye','Oleo','Shield stay','Rear brace'):return True
        if b=='wheel_'+k[-1] and (p,t)==('Stub axle','Hub'):return True
    if k=='gear_N':
        if (p,b,t) in (('Chrome tube','steer_N','Plunger'),('Front crank','hull','Front bearing')):return True
    return False

def wheels(m,rig,S,extension):
    tyres=[]
    for s in rig.s.values():
        if s['channel']!='wheels':continue
        front=s['id']=='wheel_N'
        for e in s['e']:
            if 'tyre' not in e['name']:continue
            v=geometry([e])[0]*S
            r=(.589,.589,.183) if front else (.965,.965,.305)
            assert np.allclose(np.ptp(v,axis=0),r,atol=.0001) and abs(v[:,1].min())<.0001
            tyres.append(v.mean(axis=0))
    assert len(tyres)==6
    assert abs(np.ptp(tyres,axis=0)[0]-10.517-extension)<.0001
    assert abs(np.ptp(tyres,axis=0)[2]-4.58)<.0001
    for k in ('wheel_N','wheel_L','wheel_R'):
        p=rig.at(k,dict(gear=1))[0]*S
        print(k,'up',p.min(0),p.max(0),flush=True)
        if k=='wheel_N':
            assert p[:,1].min()>.997 and abs(p[:,2]).max()<g.NW
        else:
            assert p[:,1].max()<g.TOP and p[:,1].min()>.751 and abs(p[:,2]).min()>g.IN

def check_structure(m,model='an148'):
    long=model=='an158'
    length=31.63 if long else 29.13
    S=length/12
    from check_transport_motion import tree
    parts=m['parts']
    joints=m['surfaces']
    ids=set()
    for s in joints:
        assert s['id'] not in ids and s['e'] and ('parent' not in s or s['parent'] in ids)
        ids.add(s['id'])
        seq=s.get('motion',[])
        assert all(b[0]>a[0] for a,b in zip(seq,seq[1:]))
    assert set(m['anchors'])==set(parts)
    assert {x['id'] for x in m['controls']}==({s['channel'] for s in joints if 'rpm' not in s} | ({'trim'} if any(s.get('pitchBias') for s in joints) else set()))
    entries=sum(parts.values(),[])+sum((s['e'] for s in joints),[])
    v,f=geometry(entries)
    dim=np.ptp(v,axis=0)*S
    assert np.isfinite(v).all() and f.min()>=0 and f.max()<len(v)
    assert np.allclose(dim,(length,8.20 if long else 8.19,28.91),atol=.001) and abs(v[:,1].min())<.0001,dim
    a,b,c=v[f.T]
    assert np.all(np.linalg.norm(np.cross(b-a,c-a),axis=1)>0)
    print(model.upper(),len(entries),'meshes',len(joints),'joints',len(f),'triangles',dim,flush=True)
    def named(name):return [e for e in entries if e['name'].split('.')[0]==name]
    for key,n in [('Seat pan',101 if long else 77),('Display',5),('Windscreen',6),('Cabin glazing',53 if long else 50),('Slat',6),
                  ('Fixed deflector',4),('Double slot main',4),('Fixed track fairing',8),
                  ('Mobile track fairing',8),('Blocker door',24),('Interceptor',10),('Fan edge',2)]:
        assert len(named(key))==n,key
    if long:
        for k in ('Upper wing fence','Lower wing fence','Identity UR-NTN'):
            assert len(named(k))==2,k
        assert not named('Track carriage') and 'bulk_slide' not in ids
        yaw=next(x for x in joints if x['id']=='yaw')
        assert all(any(e['name'].startswith('Tail ribbon '+col) for e in yaw['e'])
                   for col in ('sun','cobalt'))
        seats=sorted((np.mean(geometry([e])[0][:,0])*S for e in named('Seat pan')),reverse=True)
        rows=np.asarray(seats[2:])
        assert np.max(np.abs(np.diff(rows[::5])+.762))<.001
        assert len(rows[-4:])==4 and np.ptp(rows[-4:])<.001
    bodies={k:tree(*geometry(group)) for k,group in parts.items()}
    issues=set()
    for x,y in [('engine','wing'),('wing','fuselage'),('hstab','vstab'),('vstab','fuselage'),
                ('gear','fuselage'),('cockpit','fuselage')]:
        if not bodies[x].overlap(bodies[y]):issues.add(x+' detached from '+y)
    assert abs(np.ptp(geometry(named('Horizontal cap'))[0][:,2])*S-9.4)<.0001
    rotors=[s for s in joints if 'rpm' in s]
    assert len(rotors)==2
    assert abs(np.ptp([s['pv'][2] for s in rotors])*S-8.38)<.0001
    return issues

def combined(rig,steps,S,extension,*,transport=False):
    groups=[([k for k,s in rig.s.items() if s['part']=='wing'],'high lift'),
            ([k for k,s in rig.s.items() if s['part']=='fuselage'],'access'),
            (['yaw','pitch_L','pitch_R'],'tail')]
    if transport:groups=[g for g in groups if g[1]!='access']
    for t in np.linspace(0,1,steps+1):
        for keys,label in groups:
            if label=='high lift':
                vals=[dict(slats=t,flaps=t,spoilers=t,ailerons=2*t-1),
                      dict(slats=1,flaps=1-t,spoilers=t,ailerons=1-2*t)]
            elif label=='tail':
                vals=[dict(rudder=2*t-1,elevators=j*(2*t-1)) for j in (-1,1)]
            else:
                vals=[{rig.s[k]['channel']:t for k in keys}]
            for state in vals:rig.sample(state,label,t,keys)
    # Sample both axes independently. A diagonal alone can miss
    # a collision at partial elevator and maximum rudder travel.
    from check_transport_motion import bound
    axis=np.linspace(-1,1,steps+1)
    rudders=[bound(*rig.at('yaw',dict(rudder=t))) for t in axis]
    for key in ('pitch_L','pitch_R'):
        for e in axis:
            elevator=bound(*rig.at(key,dict(elevators=e)))
            for t,rudder in zip(axis,rudders):
                rig.pair('yaw',rudder,key,elevator,t,'grid')
    print('Tail states',len(axis)**2,flush=True)
    closed=dict(gear=1)
    solid=rig.enclosure([k for k in rig.s if k.startswith('cover_')],closed)
    leaks=rig.exposed('wheel_N',solid,closed,[(0,-1,0),(0,-1,-.5),(0,-1,.5)])
    assert not any(leaks),leaks
    for k in ([] if transport else ['wheel_L','wheel_R']):
        v,f,n=rig.at(k,closed)
        p=v*S
        cap=p[np.unique(f[n=='Wheel cover'])]
        assert abs(cap[:,1].min()-g.BOTTOM)<.01
        from mathutils import Vector
        for v0 in cap[::8]:
            assert solid.ray_cast(Vector(v0/S),Vector((0,-1,0)))[2] is None,k
        assert np.hypot(p[:,0]-(6*S-g.MAIN-extension),abs(p[:,2])-g.CY).max()<.504
    levels=[]
    for k in ['step0','entry','step6']:
        v,f,n=rig.at(k,dict(cabin_doors=1))
        z=v[f[n=='Step'].ravel(),1]*S
        levels+=list(np.unique(np.round(z,4)))
    levels=np.asarray(sorted(set(levels)))
    assert len(levels)==14 and .17<min(levels)<.28,levels
    assert abs(np.diff(levels)[::2]-.028).max()<.0002
    assert np.diff(levels[::2]).max()<.30
    print('Nose leaks',leaks,'Step levels',levels[1::2],flush=True)

def imported_timing(scene,rows,source=False,model='an148'):
    import check_an140 as flight
    flight.imported_timing(scene,rows,source,scale=31.63/12 if model=='an158' else S,jet=True)

def check(steps,folder,model='an148'):
    assert model in ('an148','an158')
    length,extension=(31.63,1.15) if model=='an158' else (29.13,0)
    m=json.loads((folder/(model+'.json')).read_bytes())
    structural=check_structure(m,model) if folder==ROOT else set()
    rig=Rig(m)
    if '--test' in sys.argv:
        channels=sys.argv[sys.argv.index('--test')+1].split(',')
        rig.channels={k:v for k,v in rig.channels.items() if k in channels}
        assert rig.channels
        rig.sweep(steps)
    elif '--doors' in sys.argv:
        group=[k for k,r in rig.s.items() if r['part']=='fuselage']
        for t in np.linspace(0,1,steps+1):
            rig.sample({rig.s[k]['channel']:t for k in group},'doors',t,group)
    elif '--quick' not in sys.argv:
        rig.sweep(steps)
        combined(rig,steps,length/12,extension)
    errors=rig.report(contact)|structural
    if errors:print(*sorted(errors),sep='\n',flush=True)
    wheels(m,rig,length/12,extension)
    from check_transport_motion import decode,bound
    entries=sum(m['parts'].values(),[])
    def pieces(names):
        return bound(*decode([e for e in entries if e['name'].split('.')[0] in names])[:3])
    a=pieces({'Seat pan','Seat back','Head cover','Arm rest','Aisle','Mount','Seat rail','Deck','Cabin floor',
              'Aft divider','Galley','Hold wall','Overhead bin','Instrument hood','Overhead panel','Instrument panel','Side console','Flight deck bulkhead'})
    b=pieces({'Cabin skin','Crown','Aft skin','Sill cowl','Quarter pillar','Windscreen','Deck arch','Door jamb','Chin','Lower lobe',
              'Belly fairing','Well ceiling','Nose ceiling','Door spindle','Cargo bulkhead','Keel barrel','Hold lining'})
    inside={str(a[3][i])+' / '+str(b[3][j]) for i,j in a[0].overlap(b[0])}
    if inside:print('COMPARTMENTS',sorted(inside))
    errors.update(inside)
    if '--source' in sys.argv:
        g.bpy.ops.wm.open_mainfile(filepath=str(folder/'blender'/(model+'.blend')))
        imported_timing(g.bpy.context.scene,m['surfaces'],True,model)
    return errors
if __name__=='__main__':
    long='--an158' in sys.argv
    stage=g.QA.parent/'stretch' if long else g.QA
    failed=check(int(sys.argv[sys.argv.index('--')+1]),ROOT if '--site' in sys.argv else stage/'models','an158' if long else 'an148')
    assert not failed,len(failed)
