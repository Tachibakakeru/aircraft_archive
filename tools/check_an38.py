"""Sweep exported An-38-100 panels, gear and high-lift devices in world space."""
import sys,json
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
import an38_frame as g
from check_transport_motion import Rig,ROOT,pose,geometry,bound,decode
S=g.L/12
def mating(k,a,b,t):
    if k.startswith('beta_') and b=='pitch_'+k[5:] and (a,t)==('Pitch cuff','Hartzell blade'):return True
    if a=='Pivot' and t in ('Elevator clevis','Fin socket','Wing socket','Bracket') and b=='hull':return True
    if k.startswith('vane_') and a=='Vane lever' and t=='Vane shaft' and b=='vane_slide_'+k[5:]:return True
    if k.startswith('flap_') and b=='runner_'+k[5:] and a=='Flap bracket' and t in ('Flap carriage','Trunnion'):return True
    if a=='Aileron horn' and t=='Pivot' and b=='droop_'+k[-1]:return True
    if k in ('crew','pax') and b=='hull' and (a,t)==('Hinge barrel','Hinge heel'):return True
    if k=='shuttle' and b=='hull' and (a,t)==('Cargo trolley','Shuttle rail'):return True
    if k=='lower' and b=='shuttle' and a in ('Foot channel','Trolley link') and t=='Cargo trolley':return True
    if k=='freight' and b=='lower' and t in ('Trolley link','Roller shaft') and a in ('Door eye','Cargo door'):return True
    return (a,t)==('Pivot','Hinge cheek')

def check_structure(m):
    entries=sum(m['parts'].values(),[])+sum((x['e'] for x in m['surfaces']),[])
    pts,f=geometry(entries)
    pts*=S
    print('An38',len(entries),len(f),np.ptp(pts,axis=0),flush=True)
    issues=set()
    a,b,c=pts[f.T]
    flat=np.linalg.norm(np.cross(b-a,c-a),axis=1)<1e-11
    if flat.any():issues.add('collapsed '+str(flat.sum()))
    def subs(names):return bound(*decode([e for e in entries if e['name'].split('.')[0] in names])[:3])
    chairs=subs({'Seat cushion','Seat back','Headrest','Armrest','Armrest stay','Pilot panel','Cockpit brow',
                 'Cockpit deck','Pedestal foot','Control wheel','Aisle','Cabin partition','Side lining','Seat legs','Luggage rail','Inner reveal','Inner light'})
    shell=subs({'Lower longeron','Pod skin','Pressed surround'})
    issues.update(str(chairs[3][i])+' / '+str(shell[3][j]) for i,j in chairs[0].overlap(shell[0]))
    assert np.isfinite(pts).all() and f.min()>=0 and f.max()<len(pts)
    if '--pod' in sys.argv:return issues
    assert np.allclose(np.ptp(pts,axis=0),[g.L,g.H,g.B],atol=.0002)
    assert abs(pts[:,1].min())<.0001
    assert len(set(x['id'] for x in m['surfaces']))==len(m['surfaces'])==78
    assert set(m['parts'])==set(m['anchors'])
    names=[x['name'].split('.')[0] for x in entries]
    for label,n in [('Leading slat',4),('Trailing flap',4),('Slot vane',4),('Runner',8),
            ('Door slab',4),('Lift strut',2),('Cabin light pane',16),
            ('Interceptor',6),('Rudder tab',2),('Seat cushion',28),('Cargo door',1),('Hartzell blade',30),
            ('Twin fin',2),('Elevator',6),('Rudder',6)]:
        assert names.count(label)==n,(label,names.count(label))
    from check_engine_access import tree
    fixed={k:tree(*geometry(arr)) for k,arr in m['parts'].items()}
    for x,y in [('wing','engine'),('wing','fuselage'),('wing','gear'),('gear','fuselage'),
                ('vstab','hstab'),('hstab','fuselage'),('cockpit','fuselage')]:
        if not fixed[x].overlap(fixed[y]):issues.add(x+' detached from '+y)
    nodes={r['id']:r for r in m['surfaces']}
    for t in 'LR':
        p=nodes['hc5_'+t]['pv']
        vv=geometry(sum([x['e'] for x in nodes.values() if x['id'].startswith('pitch_'+t)],[]))[0]
        disc=2*S*np.linalg.norm((vv-p)[:,1:],axis=1).max()
        assert abs(disc-2.85)<.002
        for i in '01234':
            a=nodes['pitch_'+t+i]
            b=nodes['beta_'+t+i]
            assert a['parent']==b['id'] and b['parent']=='hc5_'+t
            assert abs(np.degrees(a['angle'])+75)<.001 and abs(np.degrees(b['angle'])-22)<.001
        for i in '01':
            k=t+i
            assert nodes['flap_'+k]['parent']=='runner_'+k
            assert nodes['vane_'+k]['parent']=='vane_slide_'+k
            assert nodes['slat_'+k]['parent']=='shoe_'+k
        assert nodes['aileron_'+t]['parent']=='droop_'+t
        assert abs(nodes['elev_'+t]['ax'][1])<.01
    for t in 'LRN':
        assert abs(nodes['wheel_'+t]['pv'][1]*S-(g.NR if t=='N' else g.R))<.0001
    return issues

def combined(rig,steps):
    grid=np.linspace(-1,1,steps+1)
    for t in 'LR':
        v,h='rudder_'+t,'elev_'+t
        fins=[bound(*rig.at(v,dict(rudder=q))) for q in grid]
        for el in grid:
            row=bound(*rig.at(h,dict(elevators=el)))
            for r,f in zip(grid,fins):rig.pair(h,row,v,f,r,'empennage')
    print('Tail grid',len(grid)**2,'each side',flush=True)
    for t in sorted(set(np.linspace(0,1,steps+1))|{.50,25/30}):
        sig=2*t-1
        for sign in (-1,1):
            rig.sample(dict(flaps=t,slats=1-t,ailerons=sign,roll_trim=-sign,spoilers=t),'roll limit',t,
                [k for k in rig.s if k.startswith(('roll_tab','interceptor_','flap_','runner_','aileron_','slat_','vane_','droop_','shoe_'))])
            rig.sample(dict(elevators=sig,trim=sign,rudder=sign*sig,yaw_trim=-sign),'elevator trim',t,
                [k for k in rig.s if k.startswith(('trim_','elev_','rudder_','yaw_tab_'))])
        rig.sample(dict(steer=sig,wheels=t),'steering',t,['fork','wheel_N'])
        assert abs(rig.at('wheel_N',dict(steer=sig,wheels=t))[0][:,1].min())*S<.0004
        rig.sample(dict(pitch=t,spin=t*1.654,engine_access=1-t),'prop and panel paths',t,
            [k for k in rig.s if k.startswith(('hc5_','pitch_','beta_','access_'))])

        rig.sample(dict(reverse=t,spin=1.31*t),'reverse',t,
            [k for k in rig.s if k.startswith(('hc5_','pitch_','beta_'))])

    for ch,k,side in [('cabin_doors','pax',1),('service_door','crew',-1)]:
        closed=rig.at(k,{ch:0})[0]*S
        opened=rig.at(k,{ch:1})[0]*S
        assert (-side*opened[:,2]).max()>1.55 and (opened[:,0].mean()-closed[:,0].mean())*side>.28
    hatch=rig.at('freight',dict(cargo_aft=1))[0]*S
    assert hatch[:,1].max()<.688 and hatch[:,1].min()>.52 and hatch[:,0].min()>g.L/2-g.A

def imported_timing(scene,m,source=False):
    from check_an28 import imported_timing as compare
    compare(scene,m,source,S,belly_slide=True)

def check(steps,folder):
    m=json.loads((folder/'an38.json').read_bytes())
    for r in m['surfaces']:
        if r.get('channel')=='ailerons' and 'rollTravel' in m['meta']:r['rollTravel']=m['meta']['rollTravel']
    rig=Rig(m)
    if '--test' in sys.argv:
        channels=sys.argv[sys.argv.index('--test')+1].split(',')
        rig.channels={k:v for k,v in rig.channels.items() if k in channels}
        assert rig.channels
    issues=check_structure(m)
    if '--engine' in sys.argv:
        import check_engine_access as ca
        assert ca.inspect(folder/'an38.json',m)==4 and not ca.errors
    if steps:
        rig.sweep(steps)
        if '--test' not in sys.argv and '--pod' not in sys.argv:combined(rig,steps)
    issues.update(rig.report(mating))
    if issues:print(*sorted(issues),sep='\n',flush=True)
    if '--source' in sys.argv:
        g.bpy.ops.wm.open_mainfile(filepath=str(folder/'blender'/'an38.blend'))
        imported_timing(g.bpy.context.scene,m,True)
    return issues
if __name__=='__main__':
    failed=check(int(sys.argv[sys.argv.index('--')+1]),ROOT if '--site' in sys.argv else g.QA/'models')
    assert not failed,len(failed)
