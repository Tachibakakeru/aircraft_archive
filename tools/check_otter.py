"""Sweep exported DHC-6-400 panels, gear and high-lift devices in world space."""
import sys,json
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
import otter_frame as g
from check_transport_motion import Rig,ROOT,pose,geometry,bound,decode
S=g.L/12
def mating(k,a,b,t):
    if k.startswith('beta_') and b=='pitch_'+k[5:] and (a,t)==('Pitch cuff','Hartzell blade'):return True
    if k.startswith('access_lower_') and (a,t)==('Cowl pivot','Cowl bracket'):return True
    if (a,t)==('Jamb hinge','Fixed plate'):return True
    if {a,t}=={'Post','Post hinge'} and ('ladder' in (b,k)):return True
    if a=='Pivot' and t in ('Brace','Bracket'):
        if k.startswith(('droop_','fore_')):return b=='hull'
        if k.startswith('aileron_'):return b=='droop_'+k[-1]
        if k.startswith('flap_'):return b=='fore_'+k[-1]
    if k.startswith('aileron_') and b in ('aileron_geared_'+k[-1],'roll_tab') and (a,t)==('Tab lug','Roll pin'):return True
    if k.startswith('elev_'):
        if b=='hull' and (a,t)==('Elevator pin','Elevator clevis'):return True
        if b=='trim_'+k[-1] and (a,t)==('Trim socket','Trim pin'):return True
    if k=='rudder':
        if b=='hull' and (a,t)==('Rudder pin','Fin socket'):return True
        if b in ('yaw_link','yaw_tab') and (a,t)==('Yaw lug','Yaw pin'):return True
    return False

def check_structure(m):
    entries=sum(m['parts'].values(),[])+sum((x['e'] for x in m['surfaces']),[])
    pts,f=geometry(entries)
    pts*=S
    print('DHC6',len(entries),len(f),np.ptp(pts,axis=0),flush=True)
    issues=set()
    a,b,c=pts[f.T]
    flat=np.linalg.norm(np.cross(b-a,c-a),axis=1)<1e-11
    if flat.any():issues.add('collapsed '+str(flat.sum()))
    def subs(names):return bound(*decode([e for e in entries if e['name'].split('.')[0] in names])[:3])
    chairs=subs({'Seat cushion','Backrest','Headrest','Armrest','Panel top','Panel','Side lining','Inner window','Inner liner','Flight curtain','Duct','Floor','Bulkhead','Luggage rack','Sill','Threshold','Frame','Retainer','Restraint'})
    shell=subs({'Body skin','Reveal'})
    issues.update(str(chairs[3][i])+' / '+str(shell[3][j]) for i,j in chairs[0].overlap(shell[0]))
    assert np.isfinite(pts).all() and f.min()>=0 and f.max()<len(pts)
    if '--pod' in sys.argv:return issues
    assert np.allclose(np.ptp(pts,axis=0),[g.L,g.H,g.B],atol=.0002)
    assert abs(pts[:,1].min())<.0001
    nodes={r['id']:r for r in m['surfaces']}
    assert len(nodes)==len(m['surfaces'])==49
    assert set(m['parts'])==set(m['anchors'])
    names=[x['name'].split('.')[0] for x in entries]
    for label,n in [('Fore flap',4),('Trailing flap',2),('Lift strut',2),('Cabin light pane',17),
            ('Rudder tab',2),('Elevator horn',2),('Seat cushion',21),('Air stair',4),('Hartzell blade',24),
            ('Elevator tab',2),('Elevator',6),('Rudder',6),('Vertical fin',2),('Fence',2)]:
        assert names.count(label)==n,(label,names.count(label))
    assert not set(['gear','slats','spoilers'])&set(r['id'] for r in m['controls'])
    from check_engine_access import tree
    fixed={k:tree(*geometry(arr)) for k,arr in m['parts'].items()}
    for x,y in [('wing','engine'),('wing','fuselage'),('wing','gear'),('gear','fuselage'),
                ('vstab','hstab'),('vstab','fuselage'),('cockpit','fuselage')]:
        if not fixed[x].overlap(fixed[y]):issues.add(x+' detached from '+y)
    for t in 'LR':
        p=nodes['hc3_'+t]['pv']
        vv=geometry(sum([x['e'] for x in nodes.values() if x['id'].startswith('pitch_'+t)],[]))[0]
        disc=2*S*np.linalg.norm((vv-p)[:,1:],axis=1).max()
        assert abs(disc-2.59)<.002
        for i in '012':
            a=nodes['pitch_'+t+i]
            b=nodes['beta_'+t+i]
            assert a['parent']==b['id'] and b['parent']=='hc3_'+t
            assert abs(np.degrees(a['angle'])+70)<.001 and abs(np.degrees(b['angle'])-32)<.001
        assert abs(nodes['hc3_'+t]['pv'][1]*S-disc/2-1.52)<.001
        assert nodes['flap_'+t]['parent']=='fore_'+t
        assert nodes['trim_'+t]['parent']=='elev_'+t
        assert nodes['trim_'+t]['channel']==('trim' if t=='L' else 'flaps')
        assert nodes['aileron_'+t]['parent']=='droop_'+t
        assert abs(nodes['elev_'+t]['ax'][1])<.01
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
    matrices=[]
    for k,ch in [('hold','cargo_aft'),('bi_fold','cargo_fwd')]:
        matrices.append([bound(*rig.at(k,{ch:q})) for q in (grid+1)/2])
    for i in range(len(grid)):
        for a,b in [(matrices[0][i],matrices[1][0]),(matrices[0][0],matrices[1][i])]:
            rig.pair('hold',a,'bi_fold',b,i/steps,'rear doors in sequence')
    print('Tail grid',len(grid)**2,'each side, interlocked rear hatches',flush=True)
    for t in sorted(set(np.linspace(0,1,steps+1))|{.50}):
        sig=2*t-1
        for sign in (-1,1):
            rig.sample(dict(flaps=t,ailerons=sign,roll_trim=-sign),'roll limit',t,
                [k for k in rig.s if k.startswith(('roll_tab','fore_','flap_','aileron_','droop_'))])
            rig.sample(dict(elevators=sig,trim=sign,flaps=t,rudder=sign*sig,yaw_trim=-sign),'elevator trim',t,
                [k for k in rig.s if k.startswith(('trim_','elev_','rudder','yaw_'))])
        for hatch in ('cargo_fwd','cargo_aft'):
            rig.sample(dict.fromkeys(('cabin_doors',hatch,'crew_door','service_door','lower_hold'),t),
                  'access and '+hatch,t,[k for k in rig.s if k in g.DOORS or k.startswith('rail_')])
        rig.sample(dict(steer=sig,wheels=t),'steering',t,['fork','wheel_N'])
        assert abs(rig.at('wheel_N',dict(steer=sig,wheels=t))[0][:,1].min())*S<.0004
        rig.sample(dict(pitch=t,spin=t*1.654,engine_access=1-t),'prop and panel paths',t,
            [k for k in rig.s if k.startswith(('hc3_','pitch_','beta_','access_'))])

        rig.sample(dict(reverse=t,spin=1.31*t),'reverse',t,
            [k for k in rig.s if k.startswith(('hc3_','pitch_','beta_'))])

    # When completely folded, port door should be aft, close to the flank.
    folded=rig.at('bi_fold',dict(cargo_fwd=1))[0]*S
    assert folded[:,0].max()<g.L/2-8.98 and folded[:,0].min()<g.L/2-9.69
    assert np.abs(folded[:,2]).max()<1.32
    down=rig.at('ladder',dict(cabin_doors=1))[0]*S
    assert down[:,1].min()>.03 and down[:,1].min()<.305
    for k,ch in [('pilot_L','crew_door'),('ladder','cabin_doors'),('cabin_R','service_door')]:
        assert np.abs(rig.at(k,{ch:1})[0][:,2]).max()*S>1.32,k

def imported_timing(scene,m,source=False):
    from check_an28 import imported_timing as compare
    compare(scene,m,source,S,belly_slide=True)

def check(steps,folder):
    m=json.loads((folder/'dhc6-400.json').read_bytes())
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
        assert ca.inspect(folder/'dhc6-400.json',m)==4 and not ca.errors
    if steps:
        rig.sweep(steps)
        if '--test' not in sys.argv and '--pod' not in sys.argv:combined(rig,steps)
    issues.update(rig.report(mating))
    if issues:print(*sorted(issues),sep='\n',flush=True)
    if '--source' in sys.argv:
        g.bpy.ops.wm.open_mainfile(filepath=str(folder/'blender'/'dhc6-400.blend'))
        imported_timing(g.bpy.context.scene,m,True)
    return issues
if __name__=='__main__':
    failed=check(int(sys.argv[sys.argv.index('--')+1]),ROOT if '--site' in sys.argv else g.QA/'models')
    assert not failed,len(failed)
