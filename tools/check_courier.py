"""Sweep exported Cessna 408 SkyCourier panels, gear and high-lift devices in world space."""
import sys,json
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
import courier_frame as g
from check_transport_motion import Rig,ROOT,pose,geometry,bound,decode
S=g.L/12
def mating(k,a,b,t):
    if k.startswith('beta_') and b=='pitch_'+k[5:] and (a,t)==('Pitch cuff','McCauley blade'):return True
    if k.startswith('access_') and (a,t)==('Cowl pivot','Cowl bracket'):return True
    if k.startswith('pilot') and (a,t)==('Jamb hinge','Fixed plate'):return True
    if k=='freight' and (a,t)==('Top hinge','Frame lug'):return True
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

def check_structure(m):
    entries=sum(m['parts'].values(),[])+sum((x['e'] for x in m['surfaces']),[])
    pts,f=geometry(entries)
    pts*=S
    print('C408',len(entries),len(f),np.ptp(pts,axis=0),flush=True)
    issues=set()
    a,b,c=pts[f.T]
    flat=np.linalg.norm(np.cross(b-a,c-a),axis=1)<1e-11
    if flat.any():issues.add('collapsed '+str(flat.sum()))
    def subs(names):return bound(*decode([e for e in entries if e['name'].split('.')[0] in names])[:3])
    chairs=subs({'Track','Liner','Roller angle','Deck roller','Restraint','Tie seat','Load strap','Load retainer','Flight deck','Seat cushion','Backrest','Headrest','Armrest','Panel top','Panel','Pedestal','Floor','Bulkhead','Sill','Threshold','Frame','Door bridge'})
    shell=subs({'Body skin','Reveal'})
    issues.update(str(chairs[3][i])+' / '+str(shell[3][j]) for i,j in chairs[0].overlap(shell[0]))
    assert np.isfinite(pts).all() and f.min()>=0 and f.max()<len(pts)
    if '--pod' in sys.argv:return issues
    assert np.allclose(np.ptp(pts,axis=0),[g.L,g.H,g.B],atol=.0002)
    assert abs(pts[:,1].min())<.0001
    nodes={r['id']:r for r in m['surfaces']}
    assert len(nodes)==len(m['surfaces'])==40
    assert set(m['parts'])==set(m['anchors'])
    names=[x['name'].split('.')[0] for x in entries]
    for label,n in [('Trailing flap',2),('Lift strut',2),('Door shell',3),
            ('Rudder tab',1),('Deck roller',152),('Seat cushion',2),('McCauley blade',32),
            ('Elevator tab',2),('Vertical fin',2),('Fence',2)]:
        assert names.count(label)==n,(label,names.count(label))
    assert not set(['gear','slats','spoilers'])&set(r['id'] for r in m['controls'])
    from check_engine_access import tree
    fixed={k:tree(*geometry(arr)) for k,arr in m['parts'].items()}
    for x,y in [('wing','engine'),('wing','fuselage'),('wing','gear'),('gear','fuselage'),
                ('vstab','hstab'),('vstab','fuselage'),('cockpit','fuselage')]:
        if not fixed[x].overlap(fixed[y]):issues.add(x+' detached from '+y)
    for t in 'LR':
        p=nodes['mc4_'+t]['pv']
        vv=geometry(sum([x['e'] for x in nodes.values() if x['id'].startswith('pitch_'+t)],[]))[0]
        disc=2*S*np.linalg.norm((vv-p)[:,1:],axis=1).max()
        assert abs(disc-2.794)<.002
        for i in '0123':
            a=nodes['pitch_'+t+i]
            b=nodes['beta_'+t+i]
            assert a['parent']==b['id'] and b['parent']=='mc4_'+t
            assert abs(np.degrees(a['angle'])+73)<.001 and abs(np.degrees(b['angle'])-24)<.001
        assert abs(nodes['mc4_'+t]['pv'][1]*S-disc/2-1.513)<.001
        assert nodes['trim_'+t]['parent']=='elev_'+t
    assert abs((nodes['wheel_N']['pv'][0]-nodes['wheel_L']['pv'][0])*S-6.07)<.0001
    assert abs((nodes['wheel_R']['pv'][2]-nodes['wheel_L']['pv'][2])*S-3.76)<.0001
    for t in 'LRN':
        assert abs(nodes['wheel_'+t]['pv'][1]*S-(g.NR if t=='N' else g.R))<.0001
    return issues

def check_cargo_path(rig):
    """Sweep a conservative full rectangular LD3 envelope in and forward.
    79 x 61.5 x 64 in. No credit for the chamfer. Keep a millimetre
    clearance above the bridge on the lateral leg, then above rollers.
    """
    from check_engine_access import tree
    faces=[]
    for d in (1,2,4):
        a,b=[i for i in (1,2,4) if i!=d]
        for o in [0,d]:
            faces.extend([(o,o+a,o+a+b),(o,o+b,o+a+b)])
    fixed=rig.hull
    door=bound(*rig.at('freight',{'cargo_aft':1}))
    def test(s,y,bottom):
        pts=np.array([[g.L/2-s+dx,bottom+dz,y+dy]
            for dx in (-1.0035,1.0035) for dz in (0,1.626) for dy in (-.781,.781)])/S
        cube=tree(pts,np.asarray(faces))
        for nodes in (fixed,door):
            hits=cube.overlap(nodes[0])
            if hits:raise AssertionError((s,y,bottom,set(nodes[3][j] for i,j in hits)))
    for y in np.linspace(-2.26,0,61):test(9.076,y,1.080)
    for s in np.linspace(9.076,4.66,91):test(s,0,1.080)
    for s in (4.66,6.868,9.076):test(s,0,1.080 if s>7 else 1.058)
    print('LD3 loading path: 155 poses clear',flush=True)

def combined(rig,steps):
    grid=np.linspace(-1,1,steps+1)
    for t in 'LR':
        v,h='rudder','elev_'+t
        fins=[bound(*rig.at(v,dict(rudder=q))) for q in grid]
        for el in grid:
            row=bound(*rig.at(h,dict(elevators=el)))
            for r,f in zip(grid,fins):rig.pair(h,row,v,f,r,'empennage')
    print('Tail grid',len(grid)**2,'each side',flush=True)
    for t in sorted(set(np.linspace(0,1,steps+1))|{.50}):
        sig=2*t-1
        for sign in (-1,1):
            rig.sample(dict(flaps=t,ailerons=sign,roll_trim=-sign),'roll limit',t,
                [k for k in rig.s if k.startswith(('roll_tab','flap_','aileron_'))])
            rig.sample(dict(elevators=sig,trim=sign,flaps=t,rudder=sign*sig,yaw_trim=-sign),'elevator trim',t,
                [k for k in rig.s if k.startswith(('trim_','elev_','rudder','yaw_'))])
        rig.sample(dict(crew_door=t,cargo_aft=t,flaps=t),'access',t,list(g.DOORS))
        rig.sample(dict(steer=sig,wheels=t),'steering',t,['fork','wheel_N'])
        assert abs(rig.at('wheel_N',dict(steer=sig,wheels=t))[0][:,1].min())*S<.0004
        rig.sample(dict(pitch=t,spin=t*1.654,engine_access=1-t),'prop and panel paths',t,
            [k for k in rig.s if k.startswith(('mc4_','pitch_','beta_','access_'))])

        rig.sample(dict(reverse=t,spin=1.31*t),'reverse',t,
            [k for k in rig.s if k.startswith(('mc4_','pitch_','beta_'))])

    wide=rig.at('freight',dict(cargo_aft=1))[0]*S
    assert wide[:,1].min()>2.72 and np.abs(wide[:,2]).max()>2.72
    for k in ['pilot_L','pilot_R']:
        assert np.abs(rig.at(k,dict(crew_door=1))[0][:,2]).max()*S>1.62

def imported_timing(scene,m,source=False):
    from check_an28 import imported_timing as compare
    compare(scene,m,source,S,belly_slide=True)

def check(steps,folder):
    m=json.loads((folder/'c408.json').read_bytes())
    rig=Rig(m)
    if '--test' in sys.argv:
        channels=sys.argv[sys.argv.index('--test')+1].split(',')
        rig.channels={k:v for k,v in rig.channels.items() if k in channels}
        assert rig.channels
    issues=check_structure(m)
    if '--pod' not in sys.argv:check_cargo_path(rig)
    if '--engine' in sys.argv:
        import check_engine_access as ca
        assert ca.inspect(folder/'c408.json',m)==4 and not ca.errors
    if steps:
        rig.sweep(steps)
        if '--test' not in sys.argv and '--pod' not in sys.argv:combined(rig,steps)
    issues.update(rig.report(mating))
    if issues:print(*sorted(issues),sep='\n',flush=True)
    if '--source' in sys.argv:
        g.bpy.ops.wm.open_mainfile(filepath=str(folder/'blender'/'c408.blend'))
        imported_timing(g.bpy.context.scene,m,True)
    return issues
if __name__=='__main__':
    failed=check(int(sys.argv[sys.argv.index('--')+1]),ROOT if '--site' in sys.argv else g.QA/'models')
    assert not failed,len(failed)
