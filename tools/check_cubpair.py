"""Sweep exported CubCrafters panels, gear and high-lift devices in world space."""
import sys,json
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
import cubpair_frame as g
from check_transport_motion import Rig,ROOT,pose,geometry,bound,decode
def mating(k,a,b,t):
    return (a,t) in {("Pivot","Bracket"),("Tube pivot","Stabilizer clip"),
        ("Stay lug","Stay"),("Trim pin","Tail beam"),("Hinge ear","Pivot socket"),
        ("Rudder pivot","Pivot socket"),("Pitch cuff","Pitch socket"),("Hub","Axle"),("Fork race","Kingpin"),("Door pivot","Frame wing"),("Door wing","Frame wing"),
        ("Sash hinge","Upper lug"),("Locking lug","Hatch sill")}

def check_structure(m,ss):
    global S
    cfg=g.TYPES["carboncub" if ss else "xcub"]
    S=cfg.L/12
    entries=sum(m['parts'].values(),[])+sum((x['e'] for x in m['surfaces']),[])
    pts,f=geometry(entries)
    pts*=S
    print('CubCrafters',len(entries),len(f),np.ptp(pts,axis=0),flush=True)
    issues=set()
    a,b,c=pts[f.T]
    flat=np.linalg.norm(np.cross(b-a,c-a),axis=1)<1e-11
    if flat.any():issues.add('collapsed '+str(flat.sum()))
    def subs(names):return bound(*decode([e for e in entries if e['name'].split('.')[0] in names])[:3])
    chairs=subs({'Seat base','Locker shelf','V brace','Chair mount','Floor tube','Wing anchor','Cushion','Backrest','Headrest','Armrest','Panel top','Panel','Pedestal','Floor','Bulkhead','Sill','Threshold','Frame','Door bridge'})
    shell=subs({'Body skin','Reveal'})
    issues.update(str(chairs[3][i])+' / '+str(shell[3][j]) for i,j in chairs[0].overlap(shell[0]))
    assert np.isfinite(pts).all() and f.min()>=0 and f.max()<len(pts)
    if '--pod' in sys.argv or '--power' in sys.argv:return issues
    cs,sn=np.cos(cfg.att),np.sin(cfg.att)
    level=np.array([[cs,-sn,0],[sn,cs,0],[0,0,1]])
    dims=np.ptp(pts@level,axis=0)
    print('Level dimensions',dims,flush=True)
    assert np.allclose(dims,[cfg.L,cfg.H,cfg.B],atol=.0008),dims
    assert abs(pts[:,1].min())<.0001
    nodes={r['id']:r for r in m['surfaces']}
    assert len(nodes)==len(m['surfaces'])==(19 if ss else 21)
    assert len(nodes['prop']['e'])>0
    assert set(m['parts'])==set(m['anchors'])
    names=[x['name'].split('.')[0] for x in entries]
    for label,n in [('Trailing flap',2),('Lift strut',4),('Lower door',1),
            ('Stabilizer',2),('Baggage door',1),('Cushion',2),('Opening pane',4 if ss else 2),
            ('Catto' if ss else 'Hartzell',8),('Powerplant Cylinder',4),
            ('Tripod' if ss else 'Forged spring',4 if ss else 2),('Fin',1)]:
        assert names.count(label)==n,(label,names.count(label))
    assert not {'gear','slats','spoilers','reverse'}&set(r['id'] for r in m['controls'])
    from check_engine_access import tree
    fixed={k:tree(*geometry(arr)) for k,arr in m['parts'].items()}
    for x,y in [('engine','fuselage'),('wing','fuselage'),('wing','wingtip'),('gear','fuselage'),
                ('hstab','fuselage'),('vstab','fuselage'),('cockpit','fuselage'),('windshield','cockpit')]:
        if not fixed[x].overlap(fixed[y]):issues.add(x+' detached from '+y)
    from cubpair_surfaces import plan
    root,last,split=plan(cfg)
    assert abs(root*(2*last+np.pi/2*(cfg.B/2-last))-(179 if ss else 174.8)*.09290304)<1e-7
    def check_angle(key,q,expected):
        node=nodes[key]
        motion=node.get('motion')
        angle=np.degrees(node['angle'])*(np.interp(q,*zip(*motion)) if motion else q)
        assert abs(angle-expected)<.001,(key,q,angle,expected)
    for sign in (-1,1):
        check_angle('rudder',sign,25 if sign>0 else -25 if ss else -22.5)
    assert nodes['prop']['rpm']*nodes['prop']['ax'][0]>0
    for t in 'LR':
        flap='flap_'+t
        check_angle(flap,1,-50 if ss else -46)
        check_angle(flap,m['meta']['takeoffFlaps'],-15 if ss else -16)
        for sign in (-1,1):
            check_angle('aileron_'+t,sign,(18 if ss else 20) if (t=='L')==(sign<0) else (-18 if ss else -14))
            check_angle('elev_'+t,sign,25 if sign>0 else -15)
            check_angle('trim_'+t,sign,((-2.5 if ss else -4.9) if sign>0 else (4 if ss else 2.5)))
        assert nodes['elev_'+t]['parent']=='trim_'+t
    p=nodes['prop']['pv']
    vv=geometry([e for e in entries if e['name'].startswith(('Catto','Hartzell'))])[0]
    disc=2*S*np.linalg.norm(((vv-p)@level)[:,1:],axis=1).max()
    assert abs(disc-cfg.prop)<.001,(disc,cfg.prop)
    assert sum(r.get('parent')=='prop' for r in nodes.values())==(0 if ss else 2)
    assert abs((nodes['wheel_L']['pv'][0]-nodes['wheel_N']['pv'][0])*S-cfg.axle)<.0001
    assert abs((nodes['wheel_R']['pv'][2]-nodes['wheel_L']['pv'][2])*S-cfg.track*2)<.0001
    for t in 'LRN':
        assert abs(nodes['wheel_'+t]['pv'][1]*S-(.10 if t=='N' else cfg.radius))<.0001
    return issues

def combined(rig,steps):
    grid=np.linspace(-1,1,steps+1)
    ramp=np.linspace(0,1,steps+1)
    # Elevator and trim are concentric, so check the full combined extrema as well.
    for t in 'LR':
        v,h='rudder','elev_'+t
        fins=[bound(*rig.at(v,dict(rudder=q))) for q in grid]
        for trim in (-1,1):
            for el in grid:
                row=bound(*rig.at(h,dict(elevators=el,trim=trim)))
                for r,f in zip(grid,fins):rig.pair(h,row,v,f,r,'empennage')
        k='vent_'+t
        flap='flap_'+t
        flaps=[bound(*rig.at(flap,dict(flaps=q))) for q in ramp]
        for u in ramp:
            row=bound(*rig.at(k,dict(cabin_doors=.49*u,service_door=u)))
            for r,f in zip(ramp,flaps):rig.pair(k,row,flap,f,r,'window and flap')
    print('Tail grid',4*len(grid)**2,'window and flap grid',2*len(ramp)**2,flush=True)
    for u in ramp:
        sig=2*u-1
        for sign in (-1,1):
            rig.sample(dict(flaps=u,ailerons=sign),'roll limit',u,
                [k for k in rig.s if k.startswith(('flap_','aileron_'))])
            rig.sample(dict(elevators=sig,trim=sign,rudder=sign*sig),'elevator trim',u,
                [k for k in rig.s if k.startswith(('trim_','elev_','rudder'))])
        rig.sample(dict(cargo_aft=u,flaps=u,service_door=u,cabin_doors=u),'access',u,
            ['entry','vent_R','vent_L','baggage','flap_R','flap_L'])
        rig.sample(dict(steer=sig,wheels=u),'steering',u,['fork','wheel_N'])
        assert abs(rig.at('wheel_N',dict(steer=sig,wheels=u))[0][:,1].min())*S<.0004
        rig.sample(dict(pitch=u,spin=u*1.654,engine_access=1-u),'prop and panel paths',u,
            [k for k in rig.s if k.startswith(('prop','pitch_','top_cover'))])
    for key,channel in [('entry','cabin_doors'),('vent_R','cabin_doors'),('vent_L','service_door'),('baggage','cargo_aft')]:
        p=rig.at(key,{channel:1})[0]*S
        assert np.abs(p[:,2]).max()>.639 and p[:,1].min()>0,key

def imported_timing(scene,m,source=False):
    from check_an28 import imported_timing as compare
    compare(scene,m,source,g.TYPES[m['meta']['model']].L/12,belly_slide=True)

def check(steps,folder,id):
    ss=id=='carboncub'
    m=json.loads((folder/(id+'.json')).read_bytes())
    rig=Rig(m)
    if '--test' in sys.argv:
        channels=sys.argv[sys.argv.index('--test')+1].split(',')
        rig.channels={k:v for k,v in rig.channels.items() if k in channels}
        assert rig.channels
    issues=check_structure(m,ss)
    if '--engine' in sys.argv:
        import check_engine_access as ca
        assert ca.inspect(folder/(id+'.json'),m)==1 and not ca.errors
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
    ids=[id for id in sys.argv if id in ('xcub','carboncub')]
    issues=set()
    for key in ids or ['xcub','carboncub']:
        print(key,flush=True)
        issues.update(check(int(sys.argv[sys.argv.index('--')+1]),ROOT if '--site' in sys.argv else g.QA/'models',key))
    assert not issues,len(issues)
