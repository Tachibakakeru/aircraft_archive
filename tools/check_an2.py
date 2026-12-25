"""Validate An-2 packed geometry, including both travel directions."""
import sys,json
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
import an2_frame as g
from check_transport_motion import Rig,ROOT,pose,geometry,bound,decode
S=g.L/12
def mating(k,a,b,t):
    if a=='Pin' and b=='hull' and t in ('Clevis','Hanger','Hanger web','Slat bracket','Elevator fitting','Fin hinge'):return True
    if k.startswith('aileron_') and b=='droop_'+k[-1] and t=='Pin' and a in ('Roll spindle','Aileron bearing'):return True
    return (a,t) in {('Lift pin','Hinge socket'),('Lift pin','Header plate'),
                      ('Entry pin','Entry knuckle'),('Entry pin','Fixed arm'),('Fork swivel','Tail oleo')}
def check_structure(m):
    from check_engine_access import tree
    entries=sum(m['parts'].values(),[])+sum((x['e'] for x in m['surfaces']),[])
    v,f=geometry(entries)
    v*=S
    a,b,c=v[f.T]
    assert np.isfinite(v).all() and f.min()>=0 and f.max()<len(v)
    assert len(set(r['id'] for r in m['surfaces']))==len(m['surfaces'])==46
    assert set(m['parts'])==set(m['anchors'])
    names=[x['name'].split('.')[0] for x in entries]
    for label,n in [('Exit flap',12),('Automatic slat',4),('Slotted flap',6),('Seat sling',12),
                  ('Cabin glass',11),('Interplane strut',2),('Powerplant Cylinder head',9),('AV2 blade',8)]:
        assert names.count(label)==n,(label,names.count(label))
    cs,sn=np.cos(g.ATT),np.sin(g.ATT)
    flat=np.array([[cs,-sn,0],[sn,cs,0],[0,0,1]])
    dims=np.ptp(v@flat,axis=0)
    print('An-2',len(entries),'meshes',len(f),'triangles. Flight',dims,'parked',np.ptp(v,axis=0),flush=True)
    assert np.allclose(dims,[12.735,6.027,18.176],atol=.002)
    assert abs(v[:,1].min())<.0001
    nodes={r['id']:r for r in m['surfaces']}
    hub=nodes['av2']
    assert abs(hub['pv'][0]*S-v[:,0].min()-12.4)<.029
    for k in ['wheel_L','wheel_R','wheel_N']:
        r=.235 if k=='wheel_N' else .4
        assert abs(nodes[k]['pv'][1]*S-r)<.0001
    assert abs((nodes['wheel_L']['pv'][0]-nodes['wheel_N']['pv'][0])*S-8.23)<.0001
    assert abs((nodes['wheel_R']['pv'][2]-nodes['wheel_L']['pv'][2])*S-3.4)<.0001
    x=geometry([e for e in m['parts']['wingtip'] if e['name'].startswith('Tip bow')])[0]*S@flat
    assert abs(np.ptp(x[x[:,1]<2.2,2])-14.236)<.001
    issues=set()
    degenerate=np.linalg.norm(np.cross(b-a,c-a),axis=1)<1e-11
    if degenerate.any():issues.add(f'{degenerate.sum()} collapsed faces')
    bodies={k:tree(*geometry(group)) for k,group in m['parts'].items()}
    for x,y in [('engine','fuselage'),('wing','fuselage'),('hstab','vstab'),('vstab','fuselage'),
                ('gear','fuselage'),('cockpit','fuselage'),('windshield','cockpit')]:
        if not bodies[x].overlap(bodies[y]):issues.add(x+' detached from '+y)
    def subset(names):return bound(*decode([e for e in entries if e['name'].split('.')[0] in names])[:3])
    a=subset({'Seat sling','Backrest','Stanchion','Frame','Steering column','Cockpit partition',
              'Crew back','Crew seat','Instrument panel','Deck','Walkway','Stringer','Bulkhead'})
    b=subset({'Forebody','Window band','Lower shell','Crown','Faceted windshield','Canopy sill','Tapered stripe'})
    issues.update(str(a[3][i])+' / '+str(b[3][j]) for i,j in a[0].overlap(b[0]))
    return issues

def combined(rig,steps):
    grid=np.linspace(-1,1,steps+1)
    rudders=[bound(*rig.at('rudder',dict(rudder=u))) for u in grid]
    for k in ('elev_L','elev_R'):
        for t in grid:
            el=bound(*rig.at(k,dict(elevators=t)))
            for u,r in zip(grid,rudders):rig.pair(k,el,'rudder',r,u,'tail')
    print('Tail states',len(grid)**2,flush=True)
    for i,t in enumerate(np.linspace(0,1,steps+1)):
        z=2*t-1
        for sign in (-1,1):
            # Both differential stops, and opposing intermediate phases.
            x=sign*(1-t/15)
            rig.sample(dict(flaps=t,slats=1-t,ailerons=sign,roll_trim=z),'flap roll',t,
                [k for k in rig.s if k.startswith(('flap_','ail','slat_','droop_'))])
            for side,j in [('L',-1),('R',1)]:
                cmd=x if j==sign else sign
                rig.sample(dict(flaps=t,ailerons=cmd,roll_trim=sign),'roll limit',t,
                   ['aileron_'+side]+(['ail_tab'] if j<0 else []))
            rig.sample(dict(rudder=z,elevators=z*sign,trim=sign,yaw_trim=sign),'empennage',t,
                   ['rudder','yaw_tab','elev_L','elev_R','pitch_tab_L','pitch_tab_R'])
        rig.sample(dict(pitch=t,spin=t*1.73,engine_access=t,cooling_L=1-t),'maintenance',t,
            [k for k in rig.s if k.startswith(('pitch','access_','gill_','av2'))])
        rig.sample(dict(steer=z,wheels=t),'taxi',t,['fork','wheel_N'])
        assert abs(rig.at('wheel_N',dict(steer=z,wheels=t))[0][:,1].min())*S<.0004
    # The lowest point of the entire rotating 3.6 m disc, over the
    # complete tail rise and nose-up rotation relative to the main wheels.
    low=10
    for a in np.linspace(-g.ATT,0,301):
        sine,cosine=np.sin(a),np.cos(a)
        centre=np.array(rig.s['av2']['pv'])*S
        axle=np.array(rig.s['wheel_L']['pv'])*S
        h=.4+sine*(centre[0]-axle[0])+cosine*(centre[1]-axle[1])
        low=min(low,h-1.8*np.cos(g.ATT+a)-.137*abs(np.sin(g.ATT+a)))
    assert low>.46,low
    print('Conservative propeller clearance on tail rise',low,flush=True)

def imported_timing(scene,m,source=False):
    # Reconstruct the ground demo against the site's encoded pivots. Differential
    # roll is keyed every frame on the source to track nonlinear flap droop.
    from mathutils import Vector
    rate=scene.render.fps/scene.render.fps_base
    pivots={r['id']:dict(r) for r in m['surfaces']}
    pivots['av2'].update(channel='spin',angle=np.pi*2*pivots['av2']['rpm']/60)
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
              pitch=scalar,flaps=scalar,slats=scalar,cooling_L=scalar,engine_access=np.clip(min(t-3.24,5-t)/.74,0,1),
              rudder=blend([0,.82,1.6,2.24],[0,1,-1,0]),ailerons=signed,trim=signed,elevators=signed,
              roll_trim=signed,yaw_trim=signed,cargo_aft=blend([2.45,2.91,2.99,3.45,3.58,4.22,4.36,5],[0,1,1,0,0,-1,-1,0]))
        for k,r in pivots.items():
            q=cmd.copy()
            if (k in ('aileron_L','ail_tab') and signed<0) or (k=='aileron_R' and signed>0):
                q['ailerons']*=1-scalar/15
            ref=pose(pivots,k,q)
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
    m=json.loads((folder/'an2.json').read_bytes())
    rig=Rig(m)
    if '--test' in sys.argv:
        channels=sys.argv[sys.argv.index('--test')+1].split(',')
        rig.channels={k:v for k,v in rig.channels.items() if k in channels}
        assert rig.channels
    structural=check_structure(m)
    if '--quick' not in sys.argv:
        rig.sweep(steps)
        if '--test' not in sys.argv:combined(rig,steps)
    errors=rig.report(mating)|structural
    if errors:print(*sorted(errors),sep='\n',flush=True)
    if '--source' in sys.argv:
        g.bpy.ops.wm.open_mainfile(filepath=str(folder/'blender'/'an2.blend'))
        imported_timing(g.bpy.context.scene,m,True)
    return errors

if __name__=='__main__':
    failed=check(int(sys.argv[sys.argv.index('--')+1]),ROOT if '--site' in sys.argv else g.QA/'models')
    assert not failed,len(failed)
