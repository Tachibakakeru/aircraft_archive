"""Sweep actual decoded jet meshes, including relative motion of parent rigs."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from check_tourers import Rig,ROOT,QA,np,json,bpy,check_glider,mating as fittings
from bizjet_parts import jet_clock

def imported_timing(scene,m,source=False):
    check_glider.imported_timing(scene,m,source,jet_clock)

def mating(k,a,b,t):
    if k.startswith('leg_') and b=='wheel_'+k[-1] and a in ('Brake','Axle lug') and t=='Wheel axle':return True
    if k.startswith('leg_') and b=='stayrod_'+k[-1] and (a,t)==('Brace clevis','Stay piston'):return True
    if k.startswith('stay_') and a=='Stay body':
        return (b,t) in [('hull','Brace eye'),('stayrod_'+k[-1],'Stay piston')]
    if k.startswith('leg_') and b=='stayrod_'+k[-1] and (a,t)==('Brace eye','Stay piston'):return True
    if k.startswith('door_rod_') and b in ('leg_'+k[-1],'shield_'+k[-1]) and a=='Pushrod' and t=='Door eye':return True
    if k=='aft_hatch' and (a,b,t)==('Gooseneck','hull','Hinge barrel'):return True
    if k=='fork' and (a,b,t) in [('Kingpin','leg_N','Oleo'),('Axle spindle','wheel_N','Wheel hub')]:return True
    if k.startswith('leg_') and b=='wheel_'+k[-1]+'i' and a=='Stub axle' and t in ('Fastener','Wheel axle'):return True
    if k.startswith('leg_') and (a,t)==('Shock mount','Trunnion'):return True
    if k.startswith('cover_') and (a,b,t)==('Cowl ear','hull','Cowl pin'):return True
    if k.startswith('fan_') and (a,b,t)==('Fan cone','hull','Drive'):return True
    if k.startswith('aileron_') and b=='tab_'+k[-1] and (a,t)==('Control shaft','Control link'):return True
    if k.startswith('brake_'):
        if b==k+'_ram' and t=='Piston' and a in ('Top eye','Clevis'):return True
        if k.endswith('_jack') and a=='Barrel':
            return (b,t) in [('hull','Bottom eye'),(k[:-5]+'_ram','Piston')]
    if k.startswith('scissors_'):
        if (a,b,t)==('First arm','hull','Fixed fork'):return True
        if b==k[:-1]+'1' and a in ('First arm','Elbow') and t=='Second arm':return True
        if b=='vane_'+k[9:-3] and (a,t)==('Second arm','Flap foot'):return True
    if k.startswith('flap_') and b.startswith('scissors_'+k.split('_')[-1]) and a=='Flap foot' and t=='Second arm':return True
    if k.startswith('elevator_') and (a,b,t)==('Control link','stabilizer','Control shaft'):return True
    if k.startswith('shield_') and (a,b,t)==('Link lug','hull','Control shaft'):return True
    if k=='fork' and b=='wheel_N' and a=='Fork pin' and t in ('Fastener','Wheel axle'):return True
    if (k,a,b,t) in {('nose_hatch','Gooseneck','hull','Hinge barrel'),
            ('carrier','Support rod','hull','Runner tube'),('carrier','Runner','slider','Telescopic rail'),('baggage','Linkage','slider','Telescopic rail')}:return True
    if k.startswith('leg_') and b=='wheel_'+k[-1] and a=='Axle spindle' and t in ('Fastener','Wheel axle','Wheel hub'):return True
    if k.startswith(('inner_','outer_','cheek_')) and (a,b,t)==('Door tang','hull','Door pin'):return True
    if k.startswith(('beam_','rocker_')) and a=='Crank':
        if b=='hull' and t in ('Bearing pin','Fixed lug'):return True
        if b=='flap_'+k.split('_')[-1] and t in ('Coupler lug','Drive pin'):return True
    if k.startswith('flap_') and b=='rocker_'+k.split('_')[-1] and t=='Crank' and a in ('Coupler lug','Drive pin'):return True
    if k.startswith('bucket_') and (a,b,t)==('Brake bracket','hull','Brake hinge'):return True
    if (a,t)==('Control shaft','Control link') and ((k,b)==('rudder','yawtab') or
                    (k.startswith('elevator_') and b=='pitchtab_'+k[-1])):return True
    if k=='aft_hatch' and (a,b,t)==('Door link','hull','Barrel'):return True
    if k=='airstair' and b in ('hand0','hand1') and t=='Support' and a in ('Rail pin','Mount'):return True
    if (k,a,b,t)==('airstair','Rail pin','rail_cap','Handgrip'):return True
    return fittings(k,a,b,t)

def metrics(id,r,m):
    from check_transport_motion import tree,geometry,pose
    scale=m['meta']['overall']/12
    pts=np.vstack([r.static[0],*(r.at(k,{})[0] for k in r.s)])*scale
    print('Envelope',np.ptp(pts,axis=0),flush=True)
    hull={part:tree(*geometry(group)) for part,group in m['parts'].items() if group}
    for a,b in [('wing','fuselage'),('engine','wing' if id=='hondajet' else 'fuselage'),('fuselage','vstab'),('vstab','hstab')]:
        assert hull[a].overlap(hull[b]),(a,b)
    if id=='hondajet':
        assert np.allclose(np.ptp(pts,axis=0),[12.99,4.54,12.12],atol=.006)
        assert len(r.dependencies['wheels'])==3
        assert len(r.dependencies['spin'])==2
        assert not hull['engine'].overlap(hull['fuselage'])
        for k in r.dependencies['wheels']:assert abs(r.at(k,{})[0][:,1].min()*scale)<.001
        assert abs((r.s['wheel_R']['pv'][2]-r.s['wheel_L']['pv'][2])*scale-3.244)<.001
        lamps=m['parts']['fuselage']+r.s['exit_R']['e']
        assert sum(e['name'].startswith('Cabin light glass') for e in lamps)==6
        worst=0.
        for side in 'LR':
            k='rocker_'+side
            panel='flap_'+side
            assert len([e for e in r.s['fan_'+side]['e'] if e['name'].startswith('Fan blade')])==16
            assert abs(r.at('wheel_'+side,{'gear':1})[0][:,2].mean()*scale)<1.088
            pins=[]
            for e in r.s[k]['e']:
                v=geometry([e])[0]
                pins.append(np.r_[v[len(v)//2:].mean(0),1])
            assert len(pins)==3
            for t in np.linspace(0,1,401):
                q={'flaps':t}
                err=np.array(pins)@(pose(r.s,k,q)-pose(r.s,panel,q)).T
                worst=max(worst,np.linalg.norm(err,axis=1).max()*scale)
            for t,angle in [(.314,15.7),(1,50)]:
                mtx=pose(r.s,panel,{'flaps':t})[:3,:3]
                assert abs(np.degrees(np.arccos(.5*(mtx.trace()-1)))-angle)<.01
        print('maximum link gap mm',1000*worst,flush=True)
        assert worst<.001
    if id in ('f6x','f8x','f10x'):
        tri=id=='f8x'
        if tri:
            dims,track,base,windows=[24.46,7.94,26.29],4.32,10.30,32
            slats,brakes,flaps=(20,35,35),(50,80,30),(40,40)
            limits=(29,16,25,2,12,25,25)
        elif id=='f6x':
            dims,track,base,windows=[25.546,7.856,25.942],4.156,10.792,28
            slats,brakes,flaps=(30,30,30),(40,35),(48,)
            limits=(33,30,27.5,10.5,3,35,20)
        else:
            dims,track,base,windows=[33.4,8.4,33.6],5.242,13.899,38
            slats,brakes,flaps=(22,28,28,28),(44,44,42,42,36,32),(40,40)
            limits=(31,23,24,4,9,25,18)
        assert np.allclose(np.ptp(pts,axis=0),dims,atol=.006)
        yaw,up,dn,tn,tp,au,ad=limits
        assert len(r.dependencies['wheels'])==3 and len(r.dependencies['spin'])==(3 if tri else 2)
        assert len(r.dependencies['reverse'])==(2 if tri else 4)
        apertures=m['parts']['fuselage']+r.s['exit_R']['e']
        if id=='f10x':apertures+=r.s['exit_L']['e']
        assert sum(e['name'].startswith('Cabin light glass') for e in apertures)==windows
        assert abs((r.s['wheel_R']['pv'][2]-r.s['wheel_L']['pv'][2])*scale-track)<.001
        assert abs((r.s['wheel_N']['pv'][0]-r.s['wheel_L']['pv'][0])*scale-base)<.001
        q={'gear':1}
        solid=r.enclosure(set(r.dependencies['gear'])-set(r.dependencies['wheels']),q)
        for side in 'NLR':
            k='wheel_'+side
            assert abs(r.at(k,{})[0][:,1].min()*scale)<.0016
            assert sum(e['name'].startswith('Tyre') for e in r.s[k]['e'])==2
            hits=r.exposed(k,solid,q,np.vstack((np.eye(3),-np.eye(3))))
            print(side,'rays',hits,flush=True)
            assert sum(hits)==0
        def check_angle(key,ch,val,deg):
            mtx=pose(r.s,key,{ch:val})[:3,:3]
            angle=np.degrees(np.arccos(.5*(mtx.trace()-1)))
            assert abs(angle-deg)<.02,(key,val,deg,angle)
        worst=0.
        for side in 'LR':
            for i,angle in enumerate(flaps,1):
                key='rocker_'+str(i)+side
                flap='flap_'+str(i)+side
                pins=[]
                for e in r.s[key]['e']:
                    v=geometry([e])[0]
                    pins.append(np.r_[v[len(v)//2:].mean(0),1])
                assert len(pins)==i+1
                for t in np.linspace(0,1,201):
                    q={'flaps':t}
                    diff=np.array(pins)@(pose(r.s,key,q)-pose(r.s,flap,q)).T
                    worst=max(worst,np.linalg.norm(diff,axis=1).max()*scale)
                check_angle(flap,'flaps',1,angle)
            for i,angle in enumerate(slats,1):check_angle('slat_'+str(i)+side,'slats',1,angle)
            for i,angle in enumerate(brakes,1):check_angle('brake_'+str(i)+side,'spoilers',1,angle)
            if id=='f6x':
                check_angle('mix_'+side,'ailerons',1,5)
                matrix=pose(r.s,'mix_'+side,{'flaps':1,'ailerons':-1 if side=='L' else 1})
                assert abs(np.degrees(np.arccos(.5*(matrix[:3,:3].trace()-1)))-40)<.01
            for key,ch,a,b in [('rudder','rudder',yaw,yaw),('elevator_'+side,'elevators',up,dn),
                     ('stabilizer','trim',tn,tp),('aileron_'+side,'ailerons',ad if side=='L' else au,au if side=='L' else ad)]:
                check_angle(key,ch,-1,a)
                check_angle(key,ch,1,b)
            rod='stayrod_'+side
            v=geometry(r.s[rod]['e'])[0]
            eye=np.r_[v[len(v)//2:].mean(0),1]
            for t in np.linspace(0,1,201):
                gap=(pose(r.s,rod,{'gear':t})-pose(r.s,'leg_'+side,{'gear':t}))@eye
                worst=max(worst,np.linalg.norm(gap)*scale)
        print('maximum link gap mm',1000*worst,flush=True)
        assert worst<.001

    if id in ('f2000lxs','f900lx'):
        tri=id=='f900lx'
        assert np.allclose(np.ptp(pts,axis=0),[20.21,7.55,21.38] if tri else [20.23,7.11,21.38],atol=.006)
        assert len(r.dependencies['wheels'])==3 and len(r.dependencies['spin'])==(3 if tri else 2)
        assert len(r.dependencies['reverse'])==(2 if tri else 4)
        apertures=m['parts']['fuselage']+r.s['exit_R']['e']
        assert sum(e['name'].startswith('Cabin light glass') for e in apertures)==(24 if tri else 18)
        assert abs((r.s['wheel_R']['pv'][2]-r.s['wheel_L']['pv'][2])*scale-4.45)<.001
        assert abs((r.s['wheel_N']['pv'][0]-r.s['wheel_L']['pv'][0])*scale-(7.90 if tri else 7.39))<.001
        q={'gear':1}
        solid=r.enclosure(set(r.dependencies['gear'])-set(r.dependencies['wheels']),q)
        for side in 'NLR':
            k='wheel_'+side
            assert abs(r.at(k,{})[0][:,1].min()*scale)<.0016
            assert sum(e['name'].startswith('Tyre') for e in r.s[k]['e'])==2
            hits=r.exposed(k,solid,q,np.vstack((np.eye(3),-np.eye(3))))
            print(side,'rays',hits,flush=True)
            assert sum(hits)==0
        def check_angle(key,ch,val,deg):
            mtx=pose(r.s,key,{ch:val})[:3,:3]
            angle=np.degrees(np.arccos(.5*(mtx.trace()-1)))
            assert abs(angle-deg)<.02,(key,val,deg,angle)
        worst=0.
        for side in 'LR':
            for i in (1,2):
                check_angle('flap_'+str(i)+side,'flaps',1,40)
                check_angle('slat_'+str(i)+side,'slats',1,10+10*i)
            for i in (1,2,3):
                check_angle('brake_'+str(i)+side,'spoilers',1,68 if tri else (68,50,37)[i-1])
            for key,ch,a,b in [('rudder','rudder',29,29),('elevator_'+side,'elevators',20,16),('stabilizer','trim',2,10)]:
                check_angle(key,ch,-1,a)
                check_angle(key,ch,1,b)
            rod='stayrod_'+side
            v=geometry(r.s[rod]['e'])[0]
            eye=np.r_[v[len(v)//2:].mean(0),1]
            for t in np.linspace(0,1,201):
                gap=(pose(r.s,rod,{'gear':t})-pose(r.s,'leg_'+side,{'gear':t}))@eye
                worst=max(worst,np.linalg.norm(gap)*scale)
        for k in r.s:
            if not k.startswith('scissors_') or not k.endswith('1'):continue
            target=('flap_' if k[-2]=='A' else 'vane_')+k[9:-3]
            v,f,names=r.at(k,{})
            v=v[np.unique(f[names=='Second arm'])]
            end=np.r_[v[len(v)//2:].mean(0),1.]
            for t in np.linspace(0,1,201):
                q={'flaps':t}
                err=np.linalg.norm((pose(r.s,k,q)-pose(r.s,target,q))@end)
                worst=max(worst,err*scale)
        print('maximum link gap mm',1000*worst,flush=True)
        assert worst<.001
    if id in ('praetor500e','praetor600e'):
        large=id=='praetor600e'
        assert np.allclose(np.ptp(pts,axis=0),[20.74,6.41,21.5] if large else [19.68,6.43,21.5],atol=.006)
        assert len(r.dependencies['wheels'])==3 and len(r.dependencies['spin'])==2
        assert len(r.dependencies['reverse'])==4
        apertures=m['parts']['fuselage']+r.s['exit_R']['e']
        assert sum(e['name'].startswith('Cabin light glass') for e in apertures)==(14 if large else 10)
        for k in r.dependencies['wheels']:
            assert abs(r.at(k,{})[0][:,1].min()*scale)<.0016
            assert sum(e['name'].startswith('Tyre') for e in r.s[k]['e'])==2
        q={'gear':1}
        solid=r.enclosure(set(r.dependencies['gear'])-set(r.dependencies['wheels']),q)
        for side in 'NLR':
            hits=r.exposed('wheel_'+side,solid,q,np.vstack((np.eye(3),-np.eye(3))))
            print(side,'rays',hits,flush=True)
            assert sum(hits)==0
        worst=0.
        def check_angle(key,ch,val,deg):
            mtx=pose(r.s,key,{ch:val})[:3,:3]
            angle=np.degrees(np.arccos(.5*(mtx.trace()-1)))
            assert abs(angle-deg)<.02,(key,val,deg,angle)
        for side in 'LR':
            for i,angles in enumerate(((6.77,20.11,35.72),(6.56,19.72,36.58)),1):
                key='rocker_'+str(i)+side
                flap='flap_'+str(i)+side
                pins=[]
                for e in r.s[key]['e']:
                    v=geometry([e])[0]
                    pins.append(np.r_[v[len(v)//2:].mean(0),1])
                assert len(pins)==i
                for t in np.linspace(0,1,201):
                    q={'flaps':t}
                    diff=np.array(pins)@(pose(r.s,key,q)-pose(r.s,flap,q)).T
                    worst=max(worst,np.linalg.norm(diff,axis=1).max()*scale)
                for ix,angle in enumerate(angles,1):check_angle(flap,'flaps',ix/3,angle)
            for i in (1,2,3):
                for v,a in ((.7,30),(1,43 if i==2 else 40.5)):check_angle('brake_'+str(i)+side,'spoilers',v,a)
            for key,ch,a,b in [('rudder','rudder',30,30),('elevator_'+side,'elevators',25,15),('stabilizer','trim',3,12)]:
                check_angle(key,ch,-1,a)
                check_angle(key,ch,1,b)
            rod='stayrod_'+side
            v=geometry(r.s[rod]['e'])[0]
            eye=np.r_[v[len(v)//2:].mean(0),1]
            for t in np.linspace(0,1,201):
                gap=(pose(r.s,rod,{'gear':t})-pose(r.s,'leg_'+side,{'gear':t}))@eye
                worst=max(worst,np.linalg.norm(gap)*scale)
        print('maximum link gap mm',1000*worst,flush=True)
        assert worst<.001
    if id in ('phenom100ex','phenom300ev'):
        large=id=='phenom300ev'
        assert np.allclose(np.ptp(pts,axis=0),[15.64,5.1,15.91] if large else [12.82,4.35,12.3],atol=.006)
        assert len(r.dependencies['wheels'])==3 and len(r.dependencies['spin'])==2
        apertures=m['parts']['fuselage']+r.s['exit_R']['e']
        assert sum(e['name'].startswith('Cabin light glass') for e in apertures)==(10 if large else 6)
        assert abs((r.s['wheel_R']['pv'][2]-r.s['wheel_L']['pv'][2])*scale-(3.196 if large else 2.672))<.001
        for k in r.dependencies['wheels']:assert abs(r.at(k,{})[0][:,1].min()*scale)<.001
        q={'gear':1}
        solid=r.enclosure(set(r.dependencies['gear'])-set(r.dependencies['wheels']),q)
        for side in 'NLR':
            hits=r.exposed('wheel_'+side,solid,q,np.vstack((np.eye(3),-np.eye(3))))
            print(side,'rays',hits,flush=True)
            if side=='N':assert sum(hits)==0
            else:assert hits[4]>30 and hits[1]==0
        worst=0.
        for side in 'LR':
            for panel in (['1'+side,'2'+side] if large else [side]):
                key='rocker_'+panel
                flap='flap_'+panel
                pins=[]
                for e in r.s[key]['e']:
                    v=geometry([e])[0]
                    pins.append(np.r_[v[len(v)//2:].mean(0),1])
                assert len(pins)==(1 if panel[0]=='1' else 2)
                for t in np.linspace(0,1,201):
                    q={'flaps':t}
                    diff=np.array(pins)@(pose(r.s,key,q)-pose(r.s,flap,q)).T
                    worst=max(worst,np.linalg.norm(diff,axis=1).max()*scale)
                for angle in ([8,26,35] if large else [10,26,36]):
                    mtx=pose(r.s,flap,{'flaps':angle/(35 if large else 36)})[:3,:3]
                    assert abs(np.degrees(np.arccos(.5*(mtx.trace()-1)))-angle)<.01
            rod='door_rod_'+side
            pivot=np.r_[r.s[rod]['pv'],1.]
            eye=pivot+np.array([0,0,(-1 if side=='L' else 1)*.245/scale,0])
            for x in np.linspace(0,1,201):
                q={'gear':x}
                gap=(pose(r.s,rod,q)-pose(r.s,'shield_'+side,q))@eye
                worst=max(worst,np.linalg.norm(gap)*scale)
        print('maximum link gap mm',1000*worst,flush=True)
        assert worst<.001
    if id=='pc24':
        from pc24_frame import PC24
        g=PC24.__new__(PC24)
        assert np.allclose(np.ptp(pts,axis=0),[16.8,5.3,17],atol=.006)
        area=.002*sum(g.section_at((i+.5)*.001)[1] for i in range(8500))
        assert abs(area-30.91)<.001,area
        def lights(part):
            return [e for e in part if e['name'].startswith('Cabin light glass')]
        windows=lights(m['parts']['fuselage'])+lights(r.s['exit_L']['e'])+lights(r.s['exit_R']['e'])
        assert sum(geometry([e])[0][:,2].mean()<0 for e in windows)==6 and len(windows)==13
        assert len(r.dependencies['wheels'])==5
        for k in r.dependencies['wheels']:assert abs(r.at(k,{})[0][:,1].min()*scale)<.001
        assert abs((r.s['wheel_R']['pv'][2]-r.s['wheel_L']['pv'][2])*scale-3.30)<.001
        assert abs((r.s['wheel_N']['pv'][0]-r.s['wheel_L']['pv'][0])*scale-6.946)<.001
        tail=geometry([e for e in r.s['stabilizer']['e'] if e['name'].startswith('Stabilizer')])[0]
        assert abs(np.ptp(tail[:,2])*scale-6.8)<.001
        assert len(r.dependencies['spin'])==2
        assert 'reverse' not in r.channels and abs(m['meta']['takeoffFlaps']-15/33)<.00001
        keys=[k for k in r.dependencies['gear'] if k not in r.dependencies['wheels']]
        q=dict(gear=1)
        covered=r.enclosure(keys,q)
        directions=np.vstack((np.eye(3),-np.eye(3)))
        for side in ('N','L','R'):
            k='wheel_'+side
            visible=r.exposed(k,covered,q,directions)
            print(side,'rays',visible,flush=True)
            if side=='N':
                assert r.at(k,q)[0][:,0].mean()>r.s[k]['pv'][0]+.6
                if sum(visible):
                    from mathutils import Vector
                    v=np.array([p for p in r.at(k,q)[0] if covered.ray_cast(Vector(p),Vector((0,-1,0)))[2] is None])
                    print('leaks',v.min(0)*scale,v.max(0)*scale,flush=True)
                    assert sum(visible)==0
            else:
                assert abs(r.at(k,q)[0][:,2].mean()*scale)<.69
                assert visible[4]>20 and visible[1]==0
        for k,deg in {'flap_L':-33,'flap_R':-33,'fork':16,'brake_L1':35,'brake_R2':35}.items():
            assert abs(np.degrees(r.s[k]['angle'])-deg)<.001
        assert r.s['nose_leaf_L']['motion'][0][1]==r.s['nose_leaf_L']['motion'][-1][1]==0
        # Check moving ends, not just nominal pin overlaps. Even if the
        # links never strike the fairing, a disconnected joint is a failure.
        worst=0
        for k in r.s:
            if not k.startswith('scissors_') or not k.endswith('1'):continue
            target=('flap_' if k[-2]=='A' else 'vane_')+k[9]
            v,f,names=r.at(k,{})
            v=v[np.unique(f[names=='Second arm'])]
            end=np.r_[v[len(v)//2:].mean(0),1.]
            for t in np.linspace(0,1,201):
                q={'flaps':t}
                err=np.linalg.norm((pose(r.s,k,q)-pose(r.s,target,q))@end)
                worst=max(worst,err*scale)
        print('maximum link gap mm',1000*worst,flush=True)
        assert worst<.001

def paired(r,n):
    # Use the gear, not the leg in isolation, while both flap elements are out.
    for x in np.linspace(0,1,n+1):
        def sample(label,ch,**q):
            group=set().union(*(r.dependencies[k] for k in ch.split()))
            r.sample(q,label,x,sorted(group))
        for f in (r.takeoff,1):
            sample('departure'+str(f),'gear',gear=x,wheels=x,flaps=f)
        if 'slats' in r.channels:
            sample('leading edge','slats',slats=x,flaps=x,gear=1-x)
        sample('dump','ground spoilers' if 'ground' in r.channels else 'spoilers',ground=x,spoilers=x,flaps=1)
        sample('airbrake','flaps',flaps=x,spoilers=1,ground=1,ailerons=-1)
        sample('access','fan_cowl',fan_cowl=x,cargo_aft=1,cabin_doors=1)
        for side in (-1,1):
            sample('pitch'+str(side),'elevators',trim=side,elevators=2*x-1,rudder=side)
            sample('yaw'+str(side),'rudder',rudder=2*x-1,yaw_trim=side,trim=-side,elevators=-1)
            sample('bank'+str(side),'ailerons',ailerons=2*x-1,roll_trim=side,flaps=1,spoilers=x)
            sample('turn'+str(side),'wheels',wheels=x,steer=side)

def check(id,n):
    folder=QA/'models' if '--stage' in sys.argv else ROOT
    m=json.loads((folder/(id+'.json')).read_bytes())
    r=Rig(m)
    if '--pod' not in sys.argv:metrics(id,r,m)
    if id=='hondajet' and 'wheel_L' in r.s:
        q={'gear':1}
        solid=r.enclosure(set(r.dependencies['gear'])-set(r.dependencies['wheels']),q)
        for side in 'NLR':
            hits=r.exposed('wheel_'+side,solid,q,np.vstack((np.eye(3),-np.eye(3))))
            print(side,'rays',hits,flush=True)
            if '--pod' not in sys.argv: assert sum(hits)==0
    r.sweep(n)
    if id in ('pc24','hondajet','phenom100ex','phenom300ev','praetor500e','praetor600e','f2000lxs','f900lx','f6x','f8x','f10x') and "--pod" not in sys.argv:
        r.takeoff=m["meta"]["takeoffFlaps"]
        paired(r,n)
    if '--source' in sys.argv:
        bpy.ops.wm.open_mainfile(filepath=str(folder/'blender'/(id+'.blend')))
        imported_timing(bpy.context.scene,m,True)
    issues=r.report(mating)
    print(*sorted(issues),sep='\n',flush=True)
    assert not issues,len(issues)

if __name__=='__main__':check(sys.argv[-1],int(sys.argv[-2]))
