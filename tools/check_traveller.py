"""Sweep exported Tecnam P2012 panels, gear and high-lift devices in world space."""
import sys,json
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
import traveller_frame as g
from check_transport_motion import Rig,ROOT,pose,geometry,bound,decode
S=g.L/12
def mating(k,a,b,t):
    if k.startswith('mt_') and b.startswith('pitch_') and (a,t)==('Pitch socket','Pitch cuff'):return True
    if k.startswith('access_') and (a,t)==('Cowl pivot','Cowl bracket'):return True
    if (k.startswith('pilot') or k=='baggage') and (a,t)==('Jamb hinge','Fixed plate'):return True
    if k in ('top','stairs','locker','escape') and (a,t)==('Top hinge','Frame lug'):return True
    if a=='Pivot' and t=='Bracket':
        if k.startswith(('flap_','aileron_')):return b=='hull'
    if k.startswith('aileron_') and b=='roll_tab' and (a,t)==('Tab lug','Roll pin'):return True
    if k.startswith('elev_'):
        if b=='hull' and (a,t)==('Elevator pin','Elevator clevis'):return True
        if b=='trim_'+k[-1] and (a,t)==('Trim socket','Trim pin'):return True
    if k=='rudder':
        if b=='hull' and (a,t)==('Rudder pin','Fin socket'):return True
        if b=='yaw_tab' and (a,t)==('Yaw lug','Yaw pin'):return True
    return False

def check_structure(m,stol):
    B=16.60 if stol else 14.0
    entries=sum(m['parts'].values(),[])+sum((x['e'] for x in m['surfaces']),[])
    pts,f=geometry(entries)
    pts*=S
    print('P2012',len(entries),len(f),np.ptp(pts,axis=0),flush=True)
    issues=set()
    a,b,c=pts[f.T]
    flat=np.linalg.norm(np.cross(b-a,c-a),axis=1)<1e-11
    if flat.any():issues.add('collapsed '+str(flat.sum()))
    def subs(names):return bound(*decode([e for e in entries if e['name'].split('.')[0] in names])[:3])
    chairs=subs({'Track','Liner','Roller angle','Deck roller','Restraint','Tie seat','Load strap','Load retainer','Flight deck','Cushion','Backrest','Headrest','Armrest','Panel top','Panel','Pedestal','Floor','Bulkhead','Sill','Threshold','Frame','Door bridge'})
    shell=subs({'Body skin','Reveal'})
    issues.update(str(chairs[3][i])+' / '+str(shell[3][j]) for i,j in chairs[0].overlap(shell[0]))
    assert np.isfinite(pts).all() and f.min()>=0 and f.max()<len(pts)
    if '--pod' in sys.argv or '--power' in sys.argv:return issues
    assert np.allclose(np.ptp(pts,axis=0),[g.L,g.H,B],atol=.0002)
    assert abs(pts[:,1].min())<.0001
    nodes={r['id']:r for r in m['surfaces']}
    assert len(nodes)==len(m['surfaces'])==(38 if stol else 40)
    assert set(m['parts'])==set(m['anchors'])
    names=[x['name'].split('.')[0] for x in entries]
    for label,n in [('Trailing flap',6),('Lift strut',0),('Door shell',7),
            ('Rudder tab',1),('Tread',2),('Cushion',11),('Cabin light pane',12),
            ('MT blade',18 if stol else 24),('Powerplant Cylinder',12),
            ('Elevator tab',2),('Vertical fin',2)]:
        assert names.count(label)==n,(label,names.count(label))
    assert not set(['gear','slats','spoilers','reverse'])&set(r['id'] for r in m['controls'])
    from check_engine_access import tree
    fixed={k:tree(*geometry(arr)) for k,arr in m['parts'].items()}
    for x,y in [('wing','engine'),('wing','fuselage'),('wing','wingtip'),('gear','fuselage'),
                ('hstab','fuselage'),('vstab','fuselage'),('cockpit','fuselage')]:
        if not fixed[x].overlap(fixed[y]):issues.add(x+' detached from '+y)
    power=tree(*geometry([e for e in m['parts']['engine'] if e['name'].startswith('Powerplant ')]))
    if fixed['wing'].overlap(power):issues.add('Wing spar intersects engine')
    from traveller_surfaces import plan
    end,brk,_,_,root,tip=plan(stol)
    assert abs(root*(end+brk)+tip*(end-brk)-(30.6 if stol else 25.4))<1e-7
    assert nodes['roll_tab']['parent']=='aileron_L'
    def check_angle(key,q,expected):
        node=nodes[key]
        motion=node.get('motion')
        angle=np.degrees(node['angle'])*(np.interp(q,*zip(*motion)) if motion else q)
        assert abs(angle-expected)<.001,(key,q,angle,expected)
    for sign in (-1,1):
        check_angle('roll_tab',sign,30 if sign>0 else -28)
        check_angle('rudder',sign,sign*(26 if stol else 22))
        check_angle('yaw_tab',sign,sign*6)
    for t in 'LR':
        assert nodes['mt_'+t]['rpm']*nodes['mt_'+t]['ax'][0]>0
        for i in range(3):
            flap='flap_'+str(i)+'_'+t
            check_angle(flap,1,-35 if stol else -30)
            check_angle(flap,m['meta']['takeoffFlaps'],-30 if stol else -15)
        for sign in (-1,1):
            check_angle('aileron_'+t,sign,20 if (t=='L')==(sign<0) else -15)
            check_angle('elev_'+t,sign,((24 if stol else 23) if sign>0 else (-11 if stol else -13)))
            check_angle('trim_'+t,sign,((2 if stol else 8) if sign>0 else (-38 if stol else -21)))
        p=nodes['mt_'+t]['pv']
        vv=geometry(sum([x['e'] for x in nodes.values() if x['id'].startswith('pitch_'+t)],[]))[0]
        disc=2*S*np.linalg.norm((vv-p)[:,1:],axis=1).max()
        assert abs(disc-(2.26 if stol else 1.95))<.002
        for i in range(3 if stol else 4):
            a=nodes['pitch_'+t+str(i)]
            assert a['parent']=='mt_'+t
        assert nodes['trim_'+t]['parent']=='elev_'+t
    assert abs((nodes['wheel_N']['pv'][0]-nodes['wheel_L']['pv'][0])*S-4.8)<.0001
    assert abs((nodes['wheel_R']['pv'][2]-nodes['wheel_L']['pv'][2])*S-2.5)<.0001
    for t in 'LRN':
        assert abs(nodes['wheel_'+t]['pv'][1]*S-(g.NR if t=='N' else g.R))<.0001
    return issues

def combined(rig,steps):
    grid=np.linspace(-1,1,steps+1)
    for t in 'LR':
        v,h='rudder','elev_'+t
        fins=[bound(*rig.at(v,dict(rudder=q))) for q in grid]
        for el in grid:
            row=bound(*rig.at(h,dict(elevators=el)))
            for r,f in zip(grid,fins):rig.pair(h,row,v,f,r,'empennage')
    print('Tail grid',len(grid)**2,'each side',flush=True)
    ramp=np.linspace(0,1,steps+1)
    cargo=[bound(*rig.at('baggage',dict(cargo_aft=v))) for v in ramp]
    for k in ('stairs','top'):
        for u in ramp:
            part=bound(*rig.at(k,dict(cabin_doors=u)))
            for v,door in zip(ramp,cargo):rig.pair(k,part,'baggage',door,v,'independent doors')
    print('Access grid',len(ramp)**2,'per passenger leaf',flush=True)
    for t in sorted(set(np.linspace(0,1,steps+1))|{.50}):
        sig=2*t-1
        for sign in (-1,1):
            rig.sample(dict(flaps=t,ailerons=sign,roll_trim=-sign),'roll limit',t,
                [k for k in rig.s if k.startswith(('roll_tab','flap_','aileron_'))])
            rig.sample(dict(elevators=sig,trim=sign,flaps=t,rudder=sign*sig,yaw_trim=-sign),'elevator trim',t,
                [k for k in rig.s if k.startswith(('trim_','elev_','rudder','yaw_'))])
        rig.sample(dict(crew_door=t,cargo_aft=t,flaps=t,cargo_fwd=t,service_door=t,cabin_doors=t),'access',t,list(g.DOORS))
        rig.sample(dict(steer=sig,wheels=t),'steering',t,['fork','wheel_N'])
        assert abs(rig.at('wheel_N',dict(steer=sig,wheels=t))[0][:,1].min())*S<.0004
        rig.sample(dict(pitch=t,spin=t*1.654,engine_access=1-t),'prop and panel paths',t,
            [k for k in rig.s if k.startswith(('mt_','pitch_','beta_','access_'))])

    for key,channel in [('pilot_L','crew_door'),('pilot_R','crew_door'),('stairs','cabin_doors'),('top','cabin_doors'),('escape','service_door'),('baggage','cargo_aft')]:
        p=rig.at(key,{channel:1})[0]*S
        assert np.abs(p[:,2]).max()>1.239 and p[:,1].min()>0,key
def imported_timing(scene,m,source=False):
    from check_an28 import imported_timing as compare
    compare(scene,m,source,S,belly_slide=True)

def check(steps,folder,id):
    stol=id=='p2012stol'
    m=json.loads((folder/(id+'.json')).read_bytes())
    rig=Rig(m)
    if '--test' in sys.argv:
        channels=sys.argv[sys.argv.index('--test')+1].split(',')
        rig.channels={k:v for k,v in rig.channels.items() if k in channels}
        assert rig.channels
    issues=check_structure(m,stol)
    if '--engine' in sys.argv:
        import check_engine_access as ca
        assert ca.inspect(folder/(id+'.json'),m)==4 and not ca.errors
    if steps:
        rig.sweep(steps)
        if not set(['--test','--pod','--power']).intersection(sys.argv):combined(rig,steps)
    issues.update(rig.report(mating))
    if issues:print(*sorted(issues),sep='\n',flush=True)
    if '--source' in sys.argv:
        g.bpy.ops.wm.open_mainfile(filepath=str(folder/'blender'/(id+'.blend')))
        imported_timing(g.bpy.context.scene,m,True)
    return issues
if __name__=='__main__':
    ids=[id for id in sys.argv if id in ('p2012','p2012stol')]
    issues=set()
    for key in ids or ['p2012','p2012stol']:
        print(key,flush=True)
        issues.update(check(int(sys.argv[sys.argv.index('--')+1]),ROOT if '--site' in sys.argv else g.QA/'models',key))
    assert not issues,len(issues)
