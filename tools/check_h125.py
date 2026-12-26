"""Exercise the actual packed pivots and opening skins of the H125."""
import sys,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from check_transport_motion import *
from h125_frame import QA,bpy
def mating(k,a,b,t):
    # Only the paired metal bearing surfaces are intended to touch.
    if k.startswith('leg_'):
        if b=='wheel_'+k[-1]:return a=='Stub axle' and t in ('Wheel hub','Wheel axle')
        if b=='hull':return a=='Trunnion' and t=='Socket'
    if k=='mainshaft' and b=='hull':
        return (a,t) in (('Rotating mast','Gearbox'),('Swashplate','Servo shaft'))
    if k=='mainshaft' and b.startswith('mainshaft_'):
        return a=='Pitch bearing' and t in ('Clevis','Grip root')
    if k=='tailshaft' and b.startswith('tailshaft_'):
        return t=='Tail root' and a in ('Pitch fork','Tail pitch link')
    return k=='tailshaft' and a=='Tail spindle' and b=='hull' and t in ('Output shaft','Fenestron drive')
def imported_timing(scene,m,source=False):
    S=m['meta']['overall']/12
    # Compare every node at each 60 Hz sample, including nested translations.
    from mathutils import Vector
    rate=scene.render.fps/scene.render.fps_base
    pivots={r['id']:dict(r) for r in m['surfaces']}
    for r in pivots.values():
        if r.get('channel')=='ailerons' and 'rollTravel' in m['meta']:r['rollTravel']=m['meta']['rollTravel']
        if 'rpm' in r:r.update(channel='spin',angle=np.pi*2*r['rpm']/60)
    peak=(0,None)
    count=0
    for frame in range(361):
        t=frame/60
        f=(frame+1)*(1 if source else rate/60)
        scene.frame_set(int(f),subframe=f-int(f))
        def blend(times,values):return np.interp(t,times,values)
        cmd=dict(spin=min(2.8,t),
                 collective=blend([0,.84,1.76,2.79],[0,1,.5,0]),
                 yaw=blend([0,.84,1.76,2.79],[0,1,-1,0]))
        cmd['elevators']=cmd['yaw']
        if 'pitchTrim' in m['meta']:
            from pitch_trim import demo
            cmd['trim']=demo(frame/360)
        cmd['gear']=cmd['wheels']=np.clip(min(t-.27,2.68-t)/.91,0,1)
        for ch,start in [('crew_door',2.94),('cabin_doors',2.94),('cargo_aft',4.58),('engine_access',4.58)]:
            cmd[ch]=np.clip(min(t-start,start+1.408-t)/.66,0,1)
        for k,r in pivots.items():
            ref=pose(pivots,k,cmd)
            matrix=scene.objects[k].matrix_world
            for point in (np.zeros(3),np.array([.289,.22,-.147])):
                p=ref@np.r_[r['pv']+point/S,1.]
                x,y,z=matrix@Vector((point[0],-point[2],point[1]))
                error=np.linalg.norm(p[:3]*S-[x,z,-y])
                if error>peak[0]:peak=error,(k,frame)
                count+=1
    print('BLEND' if source else 'GLB',count,'probes, max mm',peak[0]*1000,peak[1],flush=True)
    assert peak[0]<.0005

def stretcher(m,rig):
    # Move the loaded carriage straight aft on the aircraft's longitudinal
    # axis. First cross the *closed* doors as a positive control.
    bed={'Stretcher','Stretcher rail','Head pad','Frame','Roller','Strap','Buckle'}
    body=[e for part in m['parts'].values() for e in part]
    cart=[e for e in m['parts']['fuselage'] if e['name'].split('.')[0] in bed]
    v,f=geometry(cart)
    others=decode([e for e in body if e not in cart])
    fixed=tree(*others[:2])
    def gates(q):
        return [tree(*rig.at(k,{'cargo_aft':q})[:2]) for k in rig.s if k.startswith('shell_')]
    opened=gates(1)
    closed=gates(0)
    blocked=0
    contacts=set()
    for i in range(101):
        b=tree(v-np.array([i*.036*12/m['meta']['overall'],0,0]),f)
        if any(b.overlap(g) for g in closed):blocked+=1
        if any(b.overlap(g) for g in opened):contacts.add('Open doors')
        for _,face in b.overlap(fixed):contacts.add(others[2][face])
    print('Carriage 101 positions, blocked with doors closed',blocked,'contacts with doors open',contacts,flush=True)
    assert blocked and not contacts

def check(steps):
    folder=ROOT if '--site' in sys.argv else QA/'models'
    id=next((n for n in sys.argv if n in ('h130','h135','h140','h145','h160','h175','h215','h225','bell505','bell407','bell429','bell412','bell525','aw109','aw119','aw169','aw189','heli','aw09','r22','r44','r44cadet','r66','md500e','md530f','s92')),'h125')
    m=json.loads((folder/(id+'.json')).read_bytes())
    ec=id=='h130'
    D={'h125':12.94,'h130':12.64,'h135':12.26,'h140':13.3,'h145':13.54,'h160':15.70,'h175':18.06,'h215':18.70,'h225':19.50,'bell505':12.95,'bell407':12.61,'bell429':13.11,'bell412':17.13,'bell525':19.75,'aw109':12.96,'aw119':12.92,'aw169':14.65,'heli':16.66,'aw189':17.57,'aw09':13.10,'r22':8.76,'r44':11.66,'r44cadet':11.66,'r66':11.66,'md500e':9.39,'md530f':9.8,'s92':20.88}[id]
    rig=Rig(m)
    assert abs(m['meta']['overall']-D)<.0001
    if id in ('h135','h140'):stretcher(m,rig)
    rig.sweep(steps)
    for i in range(steps+1):
        f=i/steps
        for key,other in (('crew_door','cabin_doors'),('cargo_aft','engine_access')):
            rig.sample({key:f,other:f},key+' pair',f,[k for k,r in rig.s.items() if r['channel'] in (key,other)])
    if "--pod" in sys.argv:
        issues=rig.report(mating)
        print(*sorted(issues),sep="\n")
        assert not issues,len(issues)
        return
    for i in range(121):
        fraction=i/120
        for pitch,yaw in ((1,-1),(0,1),(1,1)):
            rig.sample(dict(spin=fraction,collective=pitch,yaw=yaw),'disc',fraction,
                       [k for k in rig.s if rig.follows(k,'spin')])
    bell=id in ('bell505','bell407')
    robin=id in ('r22','r44','r44cadet','r66')
    md=id in ('md500e','md530f')
    if id=='s92':
        assert all('travel' in rig.s[k] for k in ('pilot_L','pilot_R','exit_L','rear_L','rear_R'))
        assert all(k in rig.s for k in ('stair','entry','upper','ramp'))
        for f in np.linspace(0,1,101):
            assert rig.at('ramp',dict(cargo_aft=f))[0][:,1].min()*D/12>.099
    elif md:
        for side in 'LR':
            for kind in ('pilot_', 'passenger_', 'cowl_'):
                assert abs(rig.s[kind+side]['angle'])>1
    elif robin:
        for side in 'LR':
            assert abs(rig.s['pilot_'+side]['angle'])>1
            assert ('passenger_'+side in rig.s)==(id!='r22')
        assert ('hold_R' in rig.s)==(id=='r66')
    elif bell:
        expected_doors={'pilot_L','pilot_R','passenger_L'}
        expected_doors.update({'hold_R'} if id=='bell505' else {'passenger_R','leaf_L','hold_L'})
        assert {k for k,row in rig.s.items() if row['channel'] in ('crew_door','cabin_doors','cargo_aft')}==expected_doors
        for k in expected_doors:assert abs(rig.s[k]['angle'])>1
    else:
        assert rig.s['passenger_L']['parent']=='runner_L'
        if id!='h125':assert rig.s['passenger_R']['parent']=='runner_R'
        else:assert abs(rig.s['passenger_R']['angle'])>1
    assert m['meta']['rotorcraft'] and m['meta']['baggageSliderLock']
    main=('mainshaft',4,5.2) if id=='h135' else ('mainshaft',3,5.345)
    twin=id in ('h140','h145')
    if twin:main=('mainshaft',5,5.4)
    if id=='h160':main=('mainshaft',5,6.7)
    tail=('tailshaft',10,{'h140':.545,'h145':.575,'h160':.60}.get(id,.5)) if id!='h125' else ('tailshaft',2,.93)
    if id=='h175':main,tail=('mainshaft',5,7.4),('tailshaft',3,1.6)
    puma=id in ('h215','h225')
    if puma:
        main,tail=(('mainshaft',4,7.8),('tailshaft',5,1.525)) if id=='h215' else (('mainshaft',5,8.1),('tailshaft',4,1.575))
    if bell:
        main=('mainshaft',2,5.64) if id=='bell505' else ('mainshaft',4,5.335)
        tail=('tailshaft',2,.825)
    utility=id in ('bell429','bell412')
    if utility:
        main=('mainshaft',4,5.485 if id=='bell429' else 7.01)
        tail=('tailshaft',4,.825) if id=='bell429' else ('tailshaft',2,1.305)
        assert (rig.s['tailshaft']['pv'][2]<0)==(id=='bell429')
        assert all('leaf_'+side in rig.s for side in 'LR')
        if id=='bell412':assert len([k for k in rig.s if rig.s[k]['channel']=='elevators'])==2
    if id=='bell525':main,tail=('mainshaft',5,8.31),('tailshaft',4,1.525)
    agusta=id in ('aw109','aw119')
    if agusta:main,tail=('mainshaft',4,5.415),('tailshaft',2,.97)
    medium=id in ('aw169','aw189','heli')
    if medium:
        main=('mainshaft',5,6.06 if id=='aw169' else 6.90 if id=='heli' else 7.30)
        tail=('tailshaft',3,1.20) if id=='aw169' else ('tailshaft',4,1.35 if id=='heli' else 1.45)
    if id=='aw09':main,tail=('mainshaft',5,5.48),('tailshaft',10,.605)
    if robin:
        main=('mainshaft',2,3.835 if id=='r22' else 5.03)
        tail=('tailshaft',2,{'r22':.535,'r66':.76}.get(id,.735))
        assert rig.s['tailshaft']['pv'][2]<0
    if md:
        main=('mainshaft',5,4.025 if id=='md500e' else 4.19)
        tail=('tailshaft',2,.7 if id=='md500e' else .775)
        assert rig.s['tailshaft']['pv'][2]<0
    if id=='s92':main,tail=('mainshaft',4,8.585),('tailshaft',4,1.675)
    for k,n,radius in (main,tail):
        hub=rig.s[k]
        grips=[key for key,row in rig.s.items() if row.get('parent')==k]
        assert len(grips)==n
        for key in grips:
            offset=rig.at(key,{})[0]-hub['pv']
            axis=np.asarray(hub['ax'])
            radial=offset-np.outer(offset@axis,axis)
            assert abs(np.linalg.norm(radial,axis=1).max()*D/12-radius)<.009,(key,np.linalg.norm(radial,axis=1).max()*D/12,radius)
    plane,_,parts,_=rig.static
    bounds=np.ptp(plane,axis=0)*D/12
    if id in ('h160','h175','h215','h225','bell525','aw169','aw189','heli','s92'):
        # Ground datum is on the extended tyres, not on the belly fairing.
        ground=min(rig.at(k,{})[0][:,1].min() for k in rig.s if k.startswith('wheel_'))
        assert abs(ground)<.0001
        bounds[1]=(plane[:,1].max()-ground)*D/12
        if id=='s92':
            n,l,r=[np.array(rig.s['wheel_'+k]['pv'])*D/12 for k in 'NLR']
            assert abs(n[0]-l[0]-6.20)<.001 and abs(r[2]-l[2]-3.18)<.001
            t=rig.s['tailshaft']
            assert abs(np.degrees(np.arcsin(t['ax'][1]))-20)<.002 and t['pv'][2]>0
            bounds[0]=main[2]+tail[2]+(rig.s['mainshaft']['pv'][0]-t['pv'][0])*D/12
            bounds[1]=t['pv'][1]*D/12+tail[2]*np.cos(np.radians(20))
            bounds[2]=np.ptp(geometry([e for e in m['parts']['gear'] if e['name'].split('.')[0]=='Sponson'])[0][:,2])*D/12
        elif puma:
            n,l,r=[np.array(rig.s['wheel_'+k]['pv'])*D/12 for k in 'NLR']
            assert abs(n[0]-l[0]-(5.25 if id=='h215' else 5.28))<.001 and abs(r[2]-l[2]-3)<.001
            assert rig.s['tailshaft']['pv'][2]>0 and rig.s['passenger_L']['travel'][0]>0
            assert geometry(m['parts']['hstab'])[0][:,2].max()<.001
            s=[e for e in m['parts']['gear'] if e['name'].split('.')[0]=='Sponson']
            # Width over the side tanks excludes the emergency floats
            # and the port-only tailplane. Use the full swept tail disc.
            bounds[0]=plane[:,0].max()*D/12-rig.s['tailshaft']['pv'][0]*D/12+tail[2]
            bounds[1]=rig.s['tailshaft']['pv'][1]*D/12+tail[2]
            bounds[2]=np.ptp(geometry(s)[0][:,2])*D/12
        elif id=='bell525':
            assert abs(np.ptp(geometry(m['parts']['hstab'])[0][:,2])*D/12-3.58)<.005
            n,l,r=[np.array(rig.s['wheel_'+k]['pv'])*D/12 for k in 'NLR']
            assert abs(n[0]-l[0]-5.72)<.001 and abs(r[2]-l[2]-3.542)<.001
            t=rig.s['tailshaft']
            assert t['pv'][2]<0 and rig.s['mainshaft']['rpm']>0
            assert abs(np.degrees(np.arcsin(rig.s['mainshaft']['ax'][0]))-5)<.002
            assert all('entry_'+side in rig.s and 'hold_'+side in rig.s for side in 'LR')
            bounds[0]=(plane[:,0].max()-t['pv'][0])*D/12+tail[2]
            bounds[1]=t['pv'][1]*D/12+tail[2]*np.sqrt(1-t['ax'][1]**2)
            tube=[e for e in m['parts']['gear'] if e['name'].split('.')[0]=='Sponson']
            bounds[2]=np.ptp(geometry(tube)[0][:,2])*D/12
        elif medium:
            n,l,r=[np.array(rig.s['wheel_'+k]['pv'])*D/12 for k in 'NLR']
            body=np.ptp(plane[:,0])*D/12
            assert abs(body-(12.19 if id=='aw169' else 13.73 if id=='heli' else 14.60))<.003,body
            assert abs(bounds[1]-(3.88 if id=='aw169' else 3.906 if id=='heli' else 4.04))<.004,bounds
            panels=[e for e in m['parts']['gear'] if e['name'].split('.')[0]=='Fairing']
            pod_width=np.ptp(geometry(panels)[0][:,2])*D/12
            assert abs(pod_width-(2.53 if id=='aw169' else 3.04 if id=='heli' else 3.02))<.001,pod_width
            base,track=(4.23,2.332) if id=='aw169' else (4.34,2.82) if id=='heli' else (4.79,2.8)
            assert abs(n[0]-l[0]-base)<.001 and abs(r[2]-l[2]-track)<.001
            t=rig.s['tailshaft']
            assert t['pv'][2]>0 and rig.s['mainshaft']['rpm']>0
            assert 'hold_L' in rig.s and 'hold_R' not in rig.s
            bounds[0]=main[2]+tail[2]+(rig.s['mainshaft']['pv'][0]-t['pv'][0])*D/12
            bounds[1]=t['pv'][1]*D/12+tail[2]
            bounds[2]=np.ptp(geometry(m['parts']['hstab'])[0][:,2])*D/12
        elif id=='h175':
            bounds[1]=max(plane[:,1].max(),rig.at('mainshaft',{})[0][:,1].max())*D/12
            assert np.isclose(rig.s['tailshaft']['pv'][0]*D/12, D/2-7.4+5.02-14.08,atol=.005)
            assert rig.s['tailshaft']['pv'][2]<0
            n,l,r=[np.array(rig.s['wheel_'+k]['pv'])*D/12 for k in 'NLR']
            assert abs(n[0]-l[0]-4)<.001 and abs(r[2]-l[2]-2.85)<.001
            assert np.isclose(rig.s['tailshaft']['pv'][1]*D/12+1.60,5.34,atol=.001)
        else:assert abs(np.degrees(np.arcsin(rig.s['tailshaft']['ax'][1]))-12)<.01
    if bell:
        assert rig.s['tailshaft']['pv'][2]<0 and rig.s['mainshaft']['rpm']>0
        assert abs(np.degrees(np.arcsin(rig.s['mainshaft']['ax'][0]))-(3.5 if id=='bell505' else 5))<.002
        bounds[0]=(plane[:,0].max()-rig.s['tailshaft']['pv'][0])*D/12+tail[2]
        bounds[1]=max(plane[:,1].max(),rig.at('mainshaft',{})[0][:,1].max())*D/12
        tube=[e for e in m['parts']['gear'] if e['name'].split('.')[0]=='Runner']
        bounds[2]=np.ptp(geometry(tube)[0][:,2])*D/12
    if utility:
        t=rig.s['tailshaft']
        assert abs(D/2+t['pv'][0]*D/12-tail[2])<.006
        bounds[0]=(4.105 if id=='bell429' else 4.033)+(rig.s['mainshaft']['pv'][0]-t['pv'][0])*D/12+tail[2]
        bounds[1]=max(plane[:,1].max()*D/12,t['pv'][1]*D/12+tail[2])
        tube=[e for e in m['parts']['gear'] if e['name'].split('.')[0]=='Runner']
        bounds[2]=np.ptp(geometry(tube)[0][:,2])*D/12
    if agusta:
        t=rig.s['tailshaft']
        assert t['pv'][2]<0 and rig.s['mainshaft']['rpm']>0
        assert 'hold_L' in rig.s and 'hold_R' not in rig.s
        bounds[0]=main[2]+tail[2]+(rig.s['mainshaft']['pv'][0]-t['pv'][0])*D/12
        assert abs(np.ptp(geometry(m['parts']['hstab'])[0][:,2])*D/12-(3.294 if id=='aw109' else 2.88))<.005
        tube=[e for e in m['parts']['gear'] if e['name'].split('.')[0]=='Runner']
        limits=geometry(tube)[0][:,2]
        bounds[2]=np.ptp(limits)*D/12-2*.046
    if id=='aw09':
        assert 'shell_R' in rig.s and 'shell_L' in rig.s
        for side in 'LR':
            for key,theta in [('shell_',140),('pilot_',70)]:
                assert abs(abs(np.degrees(rig.s[key+side]['angle']))-theta)<.001
            assert min(rig.at('shell_'+side,{'cargo_aft':t*.01})[0][:,1].min() for t in range(101))>0
        assert abs(np.ptp(geometry(m['parts']['gear'])[0][:,2])*D/12-2.33)<.005
        assert abs((plane[:,0].min()-rig.s['mainshaft']['pv'][0])*D/12+13.10-5.48)<.006
        bounds[1]=rig.at('mainshaft',{})[0][:,1].max()*D/12
    if robin:
        bounds[0]=(plane[:,0].max()-rig.s['tailshaft']['pv'][0])*D/12+tail[2]
        bounds[1]=rig.at('mainshaft',{})[0][:,1].max()*D/12
        bounds[2]=np.ptp(geometry(m['parts']['gear'])[0][:,2])*D/12
        assert abs((rig.s['mainshaft']['pv'][0]-rig.s['tailshaft']['pv'][0])*D/12+main[2]+tail[2]-D)<.005
    if md:
        bounds[0]=main[2]+tail[2]+(rig.s['mainshaft']['pv'][0]-rig.s['tailshaft']['pv'][0])*D/12
        bounds[1]=plane[:,1].max()*D/12
        bounds[2]=np.ptp(geometry(m['parts']['gear'])[0][:,2])*D/12
        assert abs(np.ptp(geometry(m['parts']['hstab'])[0][:,2])*D/12-1.66)<.005
        assert abs(rig.s['mainshaft']['pv'][1]*D/12-(2.75 if id=='md500e' else 2.65))<.005
    print('Fixed span',bounds,flush=True)
    expected={'s92':[20.88,5.47,5.26],'md500e':[9.39,2.947,1.97],'md530f':[9.80,2.86,1.97],'r22':[6.58,2.72,1.93],'r44':[8.97,3.28,2.18],'r44cadet':[8.97,3.28,2.18],'r66':[8.99,3.48,2.29],'aw09':[11.04,3.74,3.12],'aw169':[14.65,4.5,3.21],'heli':[16.66,4.98,4.22],'aw189':[17.57,5.07,4.0],'aw109':[12.96,3.53,2.1],'aw119':[12.92,3.60,2.1],'bell525':[17.24,5.54,3.78],'bell429':[11.73,4.04,2.67],'bell412':[14.15,4.54,2.89],'bell505':[10.53,3.25,1.98],'bell407':[10.57,3.30,2.64],'h135':[10.25,3.9,3.13], 'h130':[10.68,3.61,2.73], 'h125':[10.93,3.02,2.53],
              'h140':[11.685,3.89,3.388],'h145':[11.69,4.,2.71],'h160':[13.96,4.92,3.55],'h175':[14.435,4.84,3.35],
              'h215':[16.29,4.95,3.79],'h225':[16.79,4.97,3.96]}
    assert np.allclose(bounds,expected[id],atol=.006),bounds
    runners=geometry(m['parts']['gear'])[0]
    if id in ('h160','h175','h215','h225','bell525','aw169','aw189','heli','s92'):
        for key in ('wheel_N','wheel_L','wheel_R'):
            for f in (0,.31,.82,1):
                up=rig.at(key,dict(gear=1,wheels=f))[0]*D/12
                down=rig.at(key,dict(gear=0,wheels=f))[0]*D/12
                if id=='s92':
                    assert abs(down[:,1].min())<.002
                    assert up[:,1].min()>(.72 if key=='wheel_N' else .76)
                    assert (up[:,0].mean()>down[:,0].mean())==(key=='wheel_N')
                    continue
                if medium:
                    low=(.57 if id=='aw169' else .544) if key=='wheel_N' else (.50 if id=='aw169' else .40)
                    assert abs(up[:,1].min()-low)<.012 and down[:,1].min()<.002,(key,up.min(0))
                    continue
                if id=='bell525' and key!='wheel_N':
                    assert .51<up[:,1].min()<.55 and down[:,1].min()<.002,(key,up.min(0))
                    continue
                if puma and key!='wheel_N':
                    assert .24<up[:,1].min()<.48 and down[:,1].min()<.002,(key,up.min(0))
                    continue
                assert up[:,1].min()>.55 and down[:,1].min()<.002,(key,up.min(0),down.min(0))
    elif twin:
        tube=[e for e in m['parts']['gear'] if e['name'].split('.')[0]=='Runner']
        assert abs(np.ptp(geometry(tube)[0][:,2])*D/12-(2.25 if id=='h140' else 2.4))<.007
    elif id=='h135':
        assert abs(np.ptp(geometry(m['parts']['fuselage'])[0][:,2])*D/12-1.66)<.031
    elif ec:assert abs(np.ptp(geometry(m['parts']['fuselage'])[0][:,2])*D/12-2.03)<.03
    elif not (bell or utility or agusta or robin or md or id=='aw09'):assert abs(np.ptp(runners[:,2])*D/12-2.17)<.006
    if id not in ('h160','h175','h215','h225','bell525','aw169','aw189','heli','s92'):assert abs(plane[:,1].min())<.001
    assert any(a=='Rotating mast' and t=='Gearbox' for k,a,b,t in rig.contacts)
    if '--source' in sys.argv:
        bpy.ops.wm.open_mainfile(filepath=str(folder/'blender'/(id+'.blend')))
        imported_timing(bpy.context.scene,m,True)
    issues=rig.report(mating)
    print(*sorted(issues),sep='\n',flush=True)
    assert not issues,len(issues)
if __name__=='__main__':check(int(sys.argv[sys.argv.index('--')+1]))
