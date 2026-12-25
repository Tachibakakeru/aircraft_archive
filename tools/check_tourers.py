"""Test the quantized piston models in addition to the Blender/GLB demo."""
import sys,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from check_transport_motion import *
import check_glider
from tourer_parts import QA,bpy,track

def imported_timing(scene,m,source=False):
    clock=track
    if m['meta']['model']=='da50':
        from da50_frame import rg_track
        clock=rg_track
    if m['meta']['model'] in ('m700','tbm910','tbm960','denali','pc12pro'):
        from turbine_single import turbine_track
        clock=turbine_track
    check_glider.imported_timing(scene,m,source,clock)

def mating(k,a,b,t):
    if k.startswith('piston_') and b=='stay_'+k[-1] and a=='Gas piston' and t in ('Gas tube','Gland'):return True
    if k.startswith('stay_') and (a,b,t)==('Gas tube','hull','Body pivot'):return True
    if k=='freight' and b.startswith('piston_') and (a,t)==('Hatch pivot','Gas piston'):return True
    if k=='stabilizer' and a=='Stabilizer' and t=='Trim shaft' and b=='hull':return True
    if k=='airstair' and b in ('hand0','hand1') and (a,t)==('Rail pin','Folding rail'):return True
    if k in ('hand0','hand1') and b=='rail_cap' and (a,t)==('Grip pin','Handgrip'):return True
    if (k,a,b,t)==('balance_L','Control link','roll_tab','Balance tab'):return True
    if (k,a,b,t)==('elevator','Control link','stabilizer','Control shaft'):return True
    if (k,a,b,t)==('pilot_step','Post','sill_step','Step pin'):return True
    if k.startswith(('bonnet_','outer_')) and (a,t)==('Cowl ear','Cowl pin'):return True
    if k in ('airstair','freight','entry','pilot_L') and (a,t)==('Hatch lug','Hatch pin'):return True
    if k=='ladder' and (a,t)==('Step cheek','Step pin'):return True
    if k=='ladder' and b.startswith('tread_') and a in ('Step cheek','Riser') and t=='Step spindle':return True
    if a=='Control link' and t=='Control shaft' and b=='hull':return True
    if a=='Control shaft' and t=='Control link' and (k,b) in (
            ('elevator','trim_tab'),('elevator','tab_L'),('elevator','tab_R'),('aileron_L','roll_tab')):return True
    if (k,b) in (('aileron_L','balance_L'),('aileron_R','balance_R'),('stabilizer','elevator')) and (a,t)==('Control shaft','Control link'):return True
    if k.startswith('leg_') and a in ('Fork brace','Upper link') and t=='Trunnion':return True
    if k in ('pilot_L','pilot_R','pax_L') and (a,t)==('Door lug','Gullwing pin'):return True
    if k.startswith('nose_leaf_') and (a,t)==('Door tang','Door pin'):return True
    if (k,b) in (('rudder','ruddertrim'),('elevator','elevtrim')) and (a,t)==('Control shaft','Control link'):return True
    if k.startswith('flap_') and (a,t)==('Push rod','Fairing pin'):return True
    if k=='fork' and b=='twist' and (a,t)==('Kingpin','Ram'):return True
    if k=='leg_N' and b=='twist' and (a,t)==('Seal','Ram'):return True
    if k=='fork' and b=='leg_N' and (a,t)==('Kingpin','Ram'):return True
    if k.startswith('leg_') and a=='Cylinder' and t=='Trunnion':return True
    if k in ('leg_L','leg_R') and b=='wheel_'+k[-1] and a=='Stub axle' and t in ('Fastener','Wheel axle'):return True
    if k in ('upper_L','lower_L') and a=='Hatch lug' and t=='Hatch pin':return True
    if k=='lower_L' and a=='Step pin' and t=='Step cheek' and b.startswith('step_'):return True
    if k in ('prop_PT6','prop_Catalyst'):
        if b=='hull':return a=='Backplate' and t=='Drive'
        return t=='Twisted blade' and b.startswith(k+'_') and a in ('Spinner','Backplate')
    if k.startswith(('beta_prop_PT6_','beta_prop_Catalyst_')) and a=='Pitch bearing':
        return (b==k[5:].rsplit('_',1)[0] and t in ('Spinner','Backplate') or
                b==k[5:] and t=='Twisted blade')
    if k.startswith('brake_'):return check_glider.mating(k,a,b,t)
    if k.startswith('blade_') and b=='propeller':
        return a=='Prop blade' and t in ('Grip','Spinner')
    if k=='propeller' and b=='hull':return a in ('Backplate','Spinner','Extended boss','Flange') and t=='Prop bearing' or a=='Extended boss' and t=='Bulkhead'
    if k=='elevator':return a=='Elevator spindle' and t=='Fin'
    if k=='fork' and b=='wheel_N':return a=='Axle spindle' and t in ('Fastener','Wheel axle')
    if k=='fork' and b=='hull':return a=='Plunger' and t=='Oleo'
    if k in ('wheel_L','wheel_R'):return a in ('Wheel axle','Fastener') and t=='Inner spindle'
    if k.startswith('entry_'):return (a,t) in [('Hinge tang','Hinge pin'),('Door tang','Door pin')]
    if k=='luggage':return a=='Hatch tang' and t=='Hatch pin'
    if k.startswith(('flap_','aileron_')):return a=='Hinge link' and t=='Hinge shaft'
    if k=='bubble':return a in ('Roller','Runner') and t=='Guide'
    return False

def wheel_metrics(r,scale,track,base,closed=False):
    def tyre(k,t):
        v,f,labels=r.at('wheel_'+k,dict(gear=t))
        return v[np.unique(f[labels=='Tyre'])]
    p={k:tyre(k,0).mean(0)*scale for k in 'LRN'}
    assert abs(p['L'][2]-p['R'][2]+track)<.001
    assert abs(p['N'][0]-p['L'][0]-base)<.001
    # Three hydraulic legs. Nosewheel rotates aft, mains swing inboard.
    # DA50 and M700 leave the mains visible from below. TBMs close all three.
    keys=[k for k in r.s if k.startswith(('nose_leaf','outer_','cover_')) or k in ('leg_L','leg_R')]
    cover=r.enclosure(keys,dict(gear=1))
    for k in 'LRN':
        assert abs(tyre(k,0)[:,1].min())<.001
        w=tyre(k,1)
        centre=w.mean(0)*scale
        if k=='N':assert centre[0]<p[k][0]-.63
        else:assert abs(centre[2])<track/2-.50
        rays=[(0,1,0),(0,-1,0),(1,0,0),(-1,0,0),(0,0,1),(0,0,-1)]
        visible=[sum(cover.ray_cast(Vector(v),Vector(dir))[2] is None for v in w) for dir in rays]
        print(k,'stowed centre',centre.round(4),'visible samples',visible,flush=True)
        assert visible[0]==0
        if k=='N' or closed:assert not any(visible),(k,visible)
        else:assert visible[1]>0
    if closed:return  # Separate moving nodes covered by the pair sweep.
    # The panel and strut share one pivot. Compare these meshes explicitly
    # since the inter-node sweep does not catch a leg piercing its own lid.
    for tag in 'LR':
        v,f,label=r.at('leg_'+tag,dict(gear=1))
        shield=tree(v,f[label=='Shin fairing'])
        for name in ['Cylinder','Seal','Ram','Torque link','Hydraulic line','Brake hose','Light housing','Sealed beam']:
            if not np.any(label==name):continue
            assert not shield.overlap(tree(v,f[label==name])),(tag,name)

def turbine_metrics(id,r,scale):
    if id=='m700':
        from m700_frame import Fury
        g=Fury.__new__(Fury)
        wheel_metrics(r,scale,4.14,2.49)
        v,f,label=r.at('wheel_N',dict(gear=1))
        # Cotter and fork swivel into the low, flat bay behind the engine.
        assert np.ptp(v[np.unique(f[label=='Tyre'])],axis=0)[1]*scale<.141
        angles=dict(aileron_L=(-20,24.7),aileron_R=(24.7,-20),flap_L=(0,-35),flap_R=(0,-35),
                    elevator=(-14,13),tab_L=(-16,19),rudder=(-20,30),ruddertrim=(-25,13),
                    fork=(20,-30),twist=(0,90),prop_PT6_0=(0,-65.5),beta_prop_PT6_0=(0,28.7))
        area=sum(g.section_at((i+.5)*.001)[1] for i in range(round(g.span*500)))*.002
    elif id=='denali':
        from denali_frame import Denali
        g=Denali.__new__(Denali)
        wheel_metrics(r,scale,4.946,4.517)
        angles=dict(aileron_L=(-15,24),aileron_R=(24,-15),roll_tab=(-12,12),
               flap_L=(0,-38),flap_R=(0,-38),rudder=(-27,27),ruddertrim=(-14,14),
               elevator=(-16.261,23),tab_L=(-15,15),tab_R=(-15,15),fork=(-17,17),
               prop_Catalyst_0=(0,-68),beta_prop_Catalyst_0=(0,29))
        area=sum(g.section_at((i+.5)*.001)[1] for i in range(7870))*.002
        assert r.s['tab_R']['parent']==r.s['tab_L']['parent']=='elevator'
        # Eye positions are taken from the exported mesh, not the source curves.
        peak=0.
        for i in (0,1):
            key='piston_'+str(i)
            v,f,label=r.at(key,{})
            xyz=v[np.unique(f[label=='Gas piston'])]
            away=xyz-np.array(r.s['stay_'+str(i)]['pv'])
            end=xyz[np.linalg.norm(away,axis=1)>np.linalg.norm(away,axis=1).max()-.001].mean(axis=0)
            for t in np.linspace(0,1,401):
                cfg={'cargo_aft':t}
                delta=(pose(r.s,key,cfg)-pose(r.s,'freight',cfg))@np.r_[end,1.]
                peak=max(peak,np.linalg.norm(delta)*scale)
        print('Maximum cargo stay error mm',peak*1000,flush=True)
        assert peak<.0005
    elif id=='pc12pro':
        from pc12pro_frame import Pro
        g=Pro.__new__(Pro)
        wheel_metrics(r,scale,4.53,3.746)
        angles=dict(aileron_L=(-15.162,21),aileron_R=(21,-15.162),
                balance_L=(9,-9),balance_R=(-9,9),roll_tab=(-12,12),
                flap_L=(0,-40),flap_R=(0,-40),stabilizer=(-5,5),
                rudder=(-26,26),ruddertrim=(-15,15),fork=(-12,12),
                prop_PT6_0=(0,-65.3),beta_prop_PT6_0=(0,32.2))
        area=sum(g.section_at((i+.5)*.001)[1] for i in range(7740))*.002+.4*(.94+.36)
        assert r.s['elevator']['parent']=='stabilizer'
        for side in 'LR':
            assert r.s['balance_'+side]['parent']=='aileron_'+side
            assert sum(e['name'].startswith('Track aft') for e in r.s['flap_'+side]['e'])==3
    elif id in ('tbm910','tbm960'):
        from tbm_frame import TBM
        g=TBM.__new__(TBM)
        wheel_metrics(r,scale,3.874,2.914,closed=True)
        d=id=='tbm960'
        angles=dict(aileron_L=(-20,15),aileron_R=(15,-20),flap_L=(0,-34),flap_R=(0,-34),
                spoiler_L=(0,58),spoiler_R=(58,0),roll_tab=(-14,14),elevator=(-10,30),
                tab_L=(-20,15),rudder=(-26,35),ruddertrim=(-13.5,9.5),fork=(-20,20),
                prop_PT6_0=(0,-66.6 if d else -65.5),beta_prop_PT6_0=(0,28.8 if d else 28.5))
        for k in 'LR':
            assert r.s['cover_'+k]['parent']=='leg_'+k
            assert r.s['spoiler_'+k]['channel']=='ailerons'
        area=sum(g.section_at((i+.5)*.001)[1] for i in range(6155))*.002
        area+=(g.section_at(6.155)[1]+.32)*.2615
    else: raise ValueError(id)
    print('Projected area',area,flush=True)
    assert abs(area-g.area)<.001
    for key,(neg,pos) in angles.items():
        h=r.s[key]
        for val,angle in zip([r.channels[h['channel']],1],(neg,pos)):
            t=np.interp(val,*zip(*h['motion'])) if h.get('motion') else val
            assert abs(np.degrees(h['angle']*t)-angle)<.001,(key,t,angle)

def diamond_metrics(r,g,scale):
    area=sum(g.section_at((i+.5)*.001)[1] for i in range(6705))*.002
    print('Projected area',area,flush=True)
    assert abs(area-g.area)<.001
    wheel_metrics(r,scale,2.87,2.77)
    for key,(neg,pos) in dict(aileron_L=(-15,25),aileron_R=(25,-15),
            elevator=(-15,18.5),elevtrim=(25,-28),rudder=(-20,25),ruddertrim=(13,-35),
            fork=(-42,42),flap_L0=(0,-38),flap_R1=(0,-38)).items():
        h=r.s[key]
        for val,angle in zip([r.channels[h['channel']],1],(neg,pos)):
            t=np.interp(val,*zip(*h['motion'])) if h.get('motion') else val
            assert abs(np.degrees(h['angle']*t)-angle)<.001
    assert len([h for h in r.s.values() if h['channel']=='flaps'])==4

def check(id,n):
    folder=QA/'models' if '--stage' in sys.argv else ROOT
    m=json.loads((folder/(id+'.json')).read_bytes())
    r=Rig(m)
    scale=m['meta']['overall']/12
    if id in ('m700','tbm910','tbm960','denali','pc12pro'):turbine_metrics(id,r,scale)
    if id=='da50':
        from da50_frame import DA50
        diamond_metrics(r,DA50.__new__(DA50),scale)
    if id=='kodiak100':
        from kodiak100_frame import Kodiak
        g=Kodiak.__new__(Kodiak)
        area=sum(g.section_at((i+.5)*.001)[1] for i in range(6860))*.002
        print('wing area',area,flush=True)
        assert abs(area-g.area)<.001
        assert abs(g.section_at(4.279)[0]-g.section_at(4.293)[0]-.129)<.002
        w=[np.array(r.s['wheel_'+k]['pv'])*scale for k in 'LRN']
        assert abs(w[1][2]-w[0][2]-3.48)<1e-4 and abs(w[2][0]-w[1][0]-3.33)<1e-4
        assert sum(label=='Guide cheek' for part in m['parts'].values()
                   for e in part for label in [e['name'].split('.')[0]])==48
        for i in range(2):
            v,f,names=r.at('step_'+str(i),{'cargo_aft':1})
            assert np.ptp(v[f[names=='Step'],1])*scale<.027
            assert r.s['tab_'+'LR'[i]]['parent']=='elevator'
        assert r.s['roll_tab']['parent']=='aileron_L'
        for key,(negative,positive) in dict(roll_tab=(-30,30),tab_L=(-12,15),tab_R=(-12,15),
                elevator=(-22,30),rudder=(-26,26),flap_L=(0,-35),flap_R=(0,-35),
                aileron_L=(-15,28),aileron_R=(28,-15)).items():
            h=r.s[key]
            for val,angle in zip([r.channels[h['channel']],1],(negative,positive)):
                t=np.interp(val,*zip(*h['motion'])) if h.get('motion') else val
                assert abs(np.degrees(h['angle']*t)-angle)<.001
        for tag in 'LR':
            assert sum(e['name'].startswith('Roller spindle') for e in r.s['flap_'+tag]['e'])==6
            assert r.s['flap_'+tag]['travel'][0]<-.2
    if id=='explorer':
        from explorer_frame import Explorer
        g=Explorer.__new__(Explorer)
        area=sum(g.section_at((i+.5)*.001)[1] for i in range(5350))*.002
        print('wing area',area,flush=True)
        assert abs(area-g.area)<.001
        w=[np.array(r.s['wheel_'+k]['pv'])*scale for k in 'LRN']
        assert abs(w[1][2]-w[0][2]-1.6)<1e-4 and abs(w[2][0]-w[1][0]-1.58)<1e-4
        for tag in 'LR':
            assert r.s['roll_'+tag+'0']['parent']=='camber_'+tag+'0'
    if id=='sling2':
        from sling2_frame import Sling
        g=Sling.__new__(Sling)
        area=sum(g.section_at((i+.5)*.0005)[1] for i in range(9165))*.001
        print('wing area',area,flush=True)
        assert abs(area-g.area)<.001
        w=[np.array(r.s['wheel_'+k]['pv'])*scale for k in 'LRN']
        assert abs(w[1][2]-w[0][2]-1.95)<1e-4 and abs(w[2][0]-w[1][0]-1.41)<1e-4
        assert 'pitch' not in r.channels and r.s['trim_tab']['parent']=='elevator'
        for k,values in dict(trim_tab=(5,-25),elevator=(-20,28),rudder=(-25,25),
                 flap_L=(0,-30),flap_R=(0,-30),aileron_L=(-22,22),aileron_R=(22,-22)).items():
            h=r.s[k]
            for val,angle in zip([r.channels[h['channel']],1],values):
                rel=pose(r.s,k,{h['channel']:val})
                assert abs(np.degrees(np.arccos(np.clip((np.trace(rel[:3,:3])-1)/2,-1,1)))-abs(angle))<.001
    solids={part:tree(*geometry(m['parts'][part])) for part in ('fuselage','wing','vstab','hstab','gear')}
    for a,b in [('fuselage','wing'),('fuselage','gear'),('fuselage','vstab'),
                ('vstab' if id in ('explorer','da50','denali','pc12pro') else 'fuselage','hstab')]:
        assert solids[a].overlap(solids[b]),('detached',a,b)
    print('cabin',check_glider.shell_check(m),flush=True)
    assert not check_glider.shell_check(m)
    r.sweep(n)
    def group(ch):return [k for k in r.s if r.follows(k,ch)]
    if id in ('pc12pro','denali'):
        for t in np.linspace(.72,1,7*n+1):
            r.sample({'gear':t},'shin closure',t,group('gear'))
    for x in (-1,1):
        for y in np.linspace(0,1,n+1):
            q=dict(flaps=2*y-1 if id=='explorer' else y,ailerons=x)
            r.sample(q,'flaps + roll '+str(x),y,list(dict.fromkeys(group('flaps')+group('ailerons'))))
            if 'roll_trim' in r.channels:
                r.sample(dict(roll_trim=x,ailerons=2*y-1,flaps=y),'tab and roll '+str(x),y,group('ailerons'))
            r.sample(dict(rudder=x,elevators=2*y-1,trim=x),'tail '+str(x),y,group('elevators'))
    for t in np.linspace(0,1,n+1):
        if 'reverse' in r.channels:
            r.sample(dict(spin=t,reverse=1),'reverse pitch spin',t,group('spin'))
            r.sample(dict(cargo_aft=1,flaps=t),'flap above loading door',t,group('flaps'))
        if id=='kodiak100':
            for angle in (.4,.52,.6,.7,.8,1):
                r.sample(dict(cargo_aft=t,flaps=angle),'cargo under flap '+str(angle),t,group('cargo_aft'))
            for height in (.29,.34,.39,.425,.47,.49,.50):
                r.sample(dict(cargo_aft=height,flaps=t),'partial door '+str(height),t,group('flaps'))
        if 'pitch' in r.channels:r.sample(dict(spin=t,pitch=1),'high pitch spin',t,group('spin'))
        r.sample(dict(cargo_aft=1,cabin_doors=t),'adjacent doors',t,group('cabin_doors'))
    if id in ('da50','m700','tbm910','tbm960','denali','pc12pro'):
        # Flap detents crossed with the entire leg stroke and vice versa.
        for t in np.linspace(0,1,n+1):
            if id in ('pc12pro','denali'):
                for limit in (-1,1):
                    r.sample(dict(trim=2*t-1,elevators=limit,rudder=limit),
                             'stabilizer '+str(limit),t,group('trim'))
                r.sample(dict(service_door=t,cabin_doors=1,cargo_aft=1,flaps=1),
                         'passenger access',t,group('service_door'))
            if id in ('tbm910','tbm960'):
                for ch in ('crew_door','cargo_fwd','engine_access'):
                    config=dict(crew_door=1,cargo_fwd=1,engine_access=1)
                    config[ch]=t
                    r.sample(config,'front hatches '+ch,t,group(ch))
            for f in (m['meta']['takeoffFlaps'],1):
                r.sample(dict(flaps=f,gear=t),'fixed flap '+str(f),t,group('gear'))
                r.sample(dict(flaps=t,gear=f),'fixed gear '+str(f),t,group('flaps'))
            r.sample(dict(cabin_doors=1,service_door=t,crew_door=t),'doors',t,
                group('service_door')+group('crew_door'))
            r.sample(dict(cabin_doors=t,service_door=1,crew_door=1),'pilot doors',t,group('cabin_doors'))
            for side in (-1,1):
                r.sample(dict(yaw_trim=side,rudder=2*t-1,elevators=side),
                         'rudder trim'+str(side),t,group('rudder'))
    if '--source' in sys.argv:
        bpy.ops.wm.open_mainfile(filepath=str(folder/'blender'/(id+'.blend')))
        imported_timing(bpy.context.scene,m,True)
    issues=r.report(mating)
    print(*sorted(issues),sep='\n',flush=True)
    assert not issues,len(issues)

if __name__=='__main__':check(sys.argv[-1],int(sys.argv[-2]))
