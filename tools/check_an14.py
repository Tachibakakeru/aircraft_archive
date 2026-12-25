"""Sweep exported An-14A panels, gear and high-lift devices in world space."""
import sys,json
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
import an14_frame as g
from check_transport_motion import Rig,ROOT,pose,geometry,bound,decode
S=g.L/12
def mating(k,a,b,t):
    if a=='Pivot' and t in ('Elevator clevis','Fin socket','Wing socket') and b=='hull':return True
    if k.startswith('vane_') and a=='Vane lever' and t=='Vane shaft' and b=='vane_slide_'+k[5:]:return True
    if k.startswith('flap_') and b=='runner_'+k[5:] and a=='Flap bracket' and t in ('Flap carriage','Trunnion'):return True
    if a=='Aileron horn' and t=='Pivot' and b=='droop_'+k[-1]:return True
    return (a,t) in {('Pivot pin','Fixed leaf'),('Pivot','Hinge cheek')}

def check_structure(m):
    entries=sum(m['parts'].values(),[])+sum((x['e'] for x in m['surfaces']),[])
    pts,f=geometry(entries)
    pts*=S
    print('An14',len(entries),len(f),np.ptp(pts,axis=0),flush=True)
    issues=set()
    a,b,c=pts[f.T]
    flat=np.linalg.norm(np.cross(b-a,c-a),axis=1)<1e-11
    if flat.any():issues.add('collapsed '+str(flat.sum()))
    def subs(names):return bound(*decode([e for e in entries if e['name'].split('.')[0] in names])[:3])
    chairs=subs({'Seat cushion','Seat back','Headrest','Armrest','Armrest stay','Pilot panel','Cockpit brow',
                 'Cockpit deck','Pedestal foot','Control wheel','Aisle','Cabin partition','Side lining','Seat legs','Luggage rail','Inner reveal','Inner light'})
    shell=subs({'Lower longeron','Pod skin'})
    issues.update(str(chairs[3][i])+' / '+str(shell[3][j]) for i,j in chairs[0].overlap(shell[0]))
    assert np.isfinite(pts).all() and f.min()>=0 and f.max()<len(pts)
    assert np.allclose(np.ptp(pts,axis=0),[11.36,4.632,21.99],atol=.0002)
    assert abs(pts[:,1].min())<.0001
    assert len(set(x['id'] for x in m['surfaces']))==len(m['surfaces'])==52
    assert set(m['parts'])==set(m['anchors'])
    names=[x['name'].split('.')[0] for x in entries]
    for label,n in [('Leading slat',4),('Trailing flap',4),('Slot vane',4),('Runner',8),
            ('Entry shell',2),('Lift strut',2),('Cabin light pane',6),
            ('Seat cushion',8),('Powerplant Cylinder',18),('AV14 blade',12),
            ('Twin fin',2),('Elevator',6),('Rudder',6)]:
        assert names.count(label)==n,(label,names.count(label))
    from check_engine_access import tree
    fixed={k:tree(*geometry(arr)) for k,arr in m['parts'].items()}
    for x,y in [('wing','engine'),('wing','fuselage'),('wing','gear'),('gear','fuselage'),
                ('vstab','hstab'),('hstab','fuselage'),('cockpit','fuselage')]:
        if not fixed[x].overlap(fixed[y]):issues.add(x+' detached from '+y)
    nodes={r['id']:r for r in m['surfaces']}
    for t in 'LR':
        p=nodes['av14_'+t]['pv']
        vv=geometry(sum([x['e'] for x in nodes.values() if x.get('parent')=='av14_'+t],[]))[0]
        disc=2*S*np.linalg.norm((vv-p)[:,1:],axis=1).max()
        assert abs(disc-2.9)<.001
        for i in '01':
            k=t+i
            assert nodes['flap_'+k]['parent']=='runner_'+k
            assert nodes['vane_'+k]['parent']=='vane_slide_'+k
            assert nodes['slat_'+k]['parent']=='shoe_'+k
        assert nodes['aileron_'+t]['parent']=='droop_'+t
        assert abs(nodes['elev_'+t]['ax'][1])>.15
    for t in 'LRN':
        assert abs(nodes['wheel_'+t]['pv'][1]*S-g.R)<.0001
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
    for t in np.linspace(0,1,steps+1):
        sig=2*t-1
        for sign in (-1,1):
            rig.sample(dict(flaps=t,slats=1-t,ailerons=sign),'roll limit',t,
                [k for k in rig.s if k.startswith(('flap_','runner_','aileron_','slat_','vane_','droop_','shoe_'))])
            rig.sample(dict(elevators=sig,trim=sign,rudder=sign*sig),'elevator trim',t,
                [k for k in rig.s if k.startswith(('trim_','elev_','rudder_'))])
        rig.sample(dict(steer=sig,wheels=t),'steering',t,['fork','wheel_N'])
        assert abs(rig.at('wheel_N',dict(steer=sig,wheels=t))[0][:,1].min())*S<.0004
        rig.sample(dict(pitch=t,spin=t*1.654,engine_access=1-t),'prop and panel paths',t,
            [k for k in rig.s if k.startswith(('av14_','pitch_','access_'))])
        for k in ('entry_L','entry_R'):
            assert rig.at(k,dict(cargo_aft=t))[0][:,1].min()*S>.39
    # Clear path through the centre of the opening into the aisle when fully open.
    for k in ('entry_L','entry_R'):
        assert np.abs(rig.at(k,dict(cargo_aft=1))[0][:,2]).min()*S>.35

def imported_timing(scene,m,source=False):
    # Compare every node at each 60 Hz sample, including nested translations.
    from mathutils import Vector
    rate=scene.render.fps/scene.render.fps_base
    pivots={r['id']:dict(r) for r in m['surfaces']}
    for r in pivots.values():
        if 'rpm' in r:r.update(channel='spin',angle=np.pi*2*r['rpm']/60)
    peak=(0,None)
    count=0
    for frame in range(301):
        t=frame/60
        f=(frame+1)*(1 if source else rate/60)
        scene.frame_set(int(f),subframe=f-int(f))
        def blend(times,values):return np.interp(t,times,values)
        scalar=blend([0,.82,1.6,2.24],[0,1,.61,0])
        signed=blend([0,.78,.9,1.2,1.54,1.69,2.24],[0,1,1,0,-1,-1,0])
        cmd=dict(steer=blend([2.30,2.63,3.04,3.43],[0,.85,-.85,0]),
              wheels=blend([0,.76,2.26],[0,.68,1]),spin=blend([0,.36,1.82,2.3],[0,.14,1.6,1.76]),
              pitch=scalar,flaps=scalar,slats=scalar,engine_access=np.clip(min(t-3.24,5-t)/.74,0,1),
              rudder=blend([0,.82,1.6,2.24],[0,1,-1,0]),ailerons=signed,trim=signed,elevators=signed,
              cargo_aft=np.clip(min(t-3.24,5-t)/.74,0,1))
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

def check(steps,folder):
    m=json.loads((folder/'an14.json').read_bytes())
    rig=Rig(m)
    if '--test' in sys.argv:
        channels=sys.argv[sys.argv.index('--test')+1].split(',')
        rig.channels={k:v for k,v in rig.channels.items() if k in channels}
        assert rig.channels
    issues=check_structure(m)
    if '--engine' in sys.argv:
        import check_engine_access as ca
        assert ca.inspect(folder/'an14.json',m)==4 and not ca.errors
    if steps:
        rig.sweep(steps)
        if '--test' not in sys.argv:combined(rig,steps)
    issues.update(rig.report(mating))
    if issues:print(*sorted(issues),sep='\n',flush=True)
    if '--source' in sys.argv:
        g.bpy.ops.wm.open_mainfile(filepath=str(folder/'blender'/'an14.blend'))
        imported_timing(g.bpy.context.scene,m,True)
    return issues
if __name__=='__main__':
    failed=check(int(sys.argv[sys.argv.index('--')+1]),ROOT if '--site' in sys.argv else g.QA/'models')
    assert not failed,len(failed)
