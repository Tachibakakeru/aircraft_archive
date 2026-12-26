"""An-140-100 v2 assembly inspection. Run via Blender -b."""
import sys,json
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
import regional_gear as g
from check_transport_motion import Rig,pose,geometry,ROOT
from check_coaler_gear import mating
def contact(k,p,b,t):
    if mating(k,p,b,t):return True
    if k.startswith('beta_prop_'):
        if b==k[5:] and t=='AV scimitar' and p in ('Pitch bearing','Pitch collar'):return True
        if b==k[5:-2] and p=='Pitch bearing' and t=='AV spinner':return True
    if k in ('gear_L','gear_R'):
        if b=='hull' and t=='Main trunnion' and p in ('Trailing eye','Oleo'):return True
        if b=='wheel_'+k[-1] and (p,t)==('Stub axle','Hub'):return True
    if k=='gear_N':
        if (p,b,t) in (('Chrome tube','steer_N','Plunger'),('Front crank','hull','Front bearing')):return True
    if k.startswith('arm') and ((p,b,t)==('Baluster','entry','Rail pivot') or
        (p,b,t)==('Rail link pin','rail'+k[3],'Handrail')):return True
    if k=='entry' and ((p,b,t)==('Roller axle','roller_arm','Roller support') or
        (p,t)==('Step pin','Step') and b.startswith('tread')):return True
    if k.startswith('elbow_') and p=='Gate link':
        return (b,t) in [('hull','Bay bearing'),(k[6:],'Gate attachment')]
    if (k,p,b,t)==('entry','Roller tube','roller_arm','Roller support'):return True
    if k.startswith('flap_') and b=='hull' and p=='Flap horn' and t in ('Flap spindle','Support'):return True
    if k.startswith('interceptor_cylinder_') and p=='Interceptor ram':
        return (b,t) in [('hull','Actuator mount'),('interceptor_rod_'+k[-1],'Moving piston')]
    if k.startswith('interceptor_rod_') and p=='Moving piston' and b=='spoiler_'+k[-1]:
        return t in ('Servo pin','Interceptor bracket')
    if k.startswith('spoiler_') and p in ('Interceptor pivot','Interceptor') and (b,t)==('hull','Lug'):return True
    return False
def check_motion(m,steps):
    rig=Rig(m)
    rig.sweep(steps)
    return rig.report(contact)
S=g.L/12

def named(e):
    return e['name'].split('.')[0]

def check_structure(m):
    from check_transport_motion import tree
    parts=m['parts']
    joints=m['surfaces']
    ids=set()
    for r in joints:
        assert r['id'] not in ids and r['e'] and ('parent' not in r or r['parent'] in ids)
        ids.add(r['id'])
        if 'motion' in r:assert all(a[0]<b[0] for a,b in zip(r['motion'],r['motion'][1:]))
    assert len(ids)==95 and set(parts)==set(m['anchors'])
    assert {r['id'] for r in m['controls']}=={r['channel'] for r in joints if 'rpm' not in r}
    vertices,faces=geometry(sum(parts.values(),[])+sum((r['e'] for r in joints),[]))
    totals=np.ptp(vertices,axis=0)*S
    assert np.isfinite(vertices).all() and faces.min()>=0 and faces.max()<len(vertices)
    assert np.allclose(totals,(g.L,g.H,g.B),atol=.001) and abs(vertices[:,1].min())<.0002,totals
    a,b,c=vertices[faces.T]
    assert (np.linalg.norm(np.cross(b-a,c-a),axis=1)>0).all()
    print('Dimensions',totals,'meshes',sum(map(len,parts.values()))+sum(len(r['e']) for r in joints),
          'triangles',len(faces),flush=True)
    assert sum(named(e)=='Seat bottom' for e in parts['fuselage'])==54
    assert sum(named(e)=='Windscreen' for e in parts['windshield'])==6
    bodies={k:tree(*geometry(v)) for k,v in parts.items()}
    issues=set()
    for x,y in [('engine','wing'),('wing','fuselage'),('vstab','fuselage'),('hstab','fuselage'),('gear','fuselage'),('cockpit','fuselage')]:
        if not bodies[x].overlap(bodies[y]):issues.add(x+' detached from '+y)
    for wheel in (s for s in joints if s['channel']=='wheels'):
        tyres=[o for o in wheel['e'] if 'tyre' in o['name']]
        assert len(tyres)==2
        for e in tyres:
            pts=geometry([e])[0]*S
            dims=(.6,.6,.22) if wheel['id']=='wheel_N' else (.81,.81,.32)
            assert np.allclose(np.ptp(pts,axis=0),dims,atol=.0002) and abs(pts[:,1].min())<.0002
    for t in ('L','R'):
        p=next(r for r in joints if r['id']=='prop_'+t)
        blades=[r for r in joints if r['channel']=='pitch' and r['id'].startswith(p['id']+'_')]
        assert len(blades)==6
        for r in blades:
            pts=geometry(r['e'])[0]-np.array(p['pv'])
            assert abs(np.linalg.norm(pts[:,1:],axis=1).max()*S-1.86)<.0001
    # Test the visible interior of the intakes and exhausts in the
    # finished static skin, which is not part of the moving-pair test.
    from check_transport_motion import bound,decode
    engine=parts['engine']
    skins={'Aft case','Chin return','Intake cowling','Nacelle keel','Nacelle crown','Reduction casing'}
    skin=bound(*decode([e for e in engine if named(e) in skins])[:3])
    liners=bound(*decode([e for e in engine if named(e) in ('Oil cooler','Oil cooler rib','Intake lip','Intake lip rib','Lower exhaust rib')])[:3])
    for i,j in skin[0].overlap(liners[0]):
        # The chin and intake lip share their front rim.
        if skin[-1][i]=='Chin return' and liners[-1][j]=='Intake lip':continue
        issues.add('Duct obstructed: '+str(skin[-1][i])+' / '+str(liners[-1][j]))
    return issues

def compartments(m,rig):
    from check_transport_motion import decode,bound
    from mathutils import Vector
    issues=set()
    entries=sum(m['parts'].values(),[])
    inside={'Seat bottom','Seat back','Seat leg','Headrest','Arm rest','Galley','Deck','Hat rack','Cabin floor','Aft partition',
        'Front bulkhead','Main panel','Throttle quadrant','Instrument hood','Wheel rim','Yoke stem','Flight deck door'}
    outside={'Pressure shell','Cabin glazing','Cabin crown','Tail cone','Spandrel','Sill','Nose cheek','Eyebrow',
             'Frame','Forward cabin','Wind post','Windscreen','Wing root belly','Lower lobe','Chin','Radome'}
    def collect(names):return bound(*decode([e for e in entries if named(e) in names])[:3])
    a,b=collect(inside),collect(outside)
    issues.update('Interior '+str(a[3][i])+' / '+str(b[3][j]) for i,j in a[0].overlap(b[0]))
    # Downward projections: under the nose the tyre must be hidden.
    # The main-gear opening is intentional. The actual cover must turn
    # with the axle to face down and be visible through its own opening.
    q=dict(gear=1)
    body=rig.enclosure([k for k in rig.s if k.startswith('cover_')],q)
    leaks=rig.exposed('wheel_N',body,q,[(0,-1,0),(0,-1,-.5),(0,-1,.5)])
    if any(leaks):issues.add('Nose leaks '+str(leaks))
    for j,t in g.SIDES:
        k='wheel_'+t
        r=rig.s[k]
        pts=geometry([e for e in r['e'] if named(e)=='Wheel cover'])[0]
        tr=pose(rig.s,k,q)
        mid=(tr@np.r_[pts.mean(0),1])[:3]
        if body.ray_cast(Vector(mid),Vector((0,-1,0)))[2]!=None:issues.add('Blocked cap '+t)
        # Project the measured hub face onto the circular cutout in the skin.
        if abs(mid[2]*S+j*.818)+.187>.432 or abs(mid[1]*S-g.BOTTOM)>.04:issues.add('Cap displaced '+t+str(mid*S))
    for i in range(6):
        k='tread'+str(i)
        verts=rig.at(k,dict(cabin_doors=1))[0]*S
        if np.ptp(verts[:,1])>.035:issues.add('Tread not level '+str(i))
    low=min((rig.at('roller_arm',dict(cabin_doors=t))[0][:,1]*S).min() for t in np.linspace(0,1,201))
    print('Nose leaks',leaks,'stair wheel min mm',round(1000*low,3),flush=True)
    if abs(low)>.002:issues.add('Stair clearance')
    return issues

def imported_timing(scene,rows,source=False,*,scale=S,jet=False,loading=None):
    """Compare two points on every hinge, not just a rotation flag."""
    from mathutils import Vector
    rate=scene.render.fps/scene.render.fps_base
    joints={r['id']:dict(r) for r in rows}
    for r in joints.values():
        if 'rpm' in r:r.update(channel='spin',angle=2*np.pi*r['rpm']/60)
    from pitch_trim import demo
    has_bias=any('pitchBias' in r for r in joints.values())
    peak=(0,None)
    count=0
    offsets=(np.zeros(3),np.array([.218,.136,-.34]))
    for i in range(601 if loading else 301):
        t=i/60
        f=(i+1)*(1 if source else rate/60)
        scene.frame_set(int(f),subframe=f-int(f))
        def linear(times,values):return np.interp(t,times,values)
        normal=linear([0,.82,1.6,2.24],[0,1,.61,0])
        signed=linear([0,.78,.9,1.2,1.54,1.69,2.24],[0,1,1,0,-1,-1,0])
        hatch=np.clip(min(t-3.24,5-t)/.74,0,1)
        cmd=dict(gear=np.clip(min(t,2.26-t),0,1),
                 steer=linear([2.30,2.63,3.04,3.43],[0,.85,-.85,0]),
                 wheels=linear([0,.76,2.26],[0,.68,1]),reverse=linear([2.32,2.69,2.84,3.19],[0,1,1,0]),
                 spin=linear([0,.36,1.82,2.3],[0,.14,1.6,1.75]),
                 pitch=normal,flaps=normal,rudder=linear([0,.82,1.6,2.24],[0,1,-1,0]),
                 spoilers=signed,ailerons=signed,elevators=signed,trim=signed,yaw_trim=signed,ail_trim=signed,
                 cabin_doors=hatch,lower_hold=hatch,cargo_fwd=hatch,service_door=hatch,engine_access=hatch)
        if has_bias:
            cmd['trim']=demo(i/(600 if loading else 300))
        if jet:
            cmd.update(spin=linear([0,.36,1.82,2.30],[0,.14,1.6,1.76]),spoilers=normal,slats=normal,
                       ailerons=cmd['rudder'],crew_door=hatch,cargo_aft=hatch)
        if loading:
            pivot=np.array(loading['kneelPivot'])*scale
            cmd['loading']=np.clip(min(t-5,10-t)/2,0,1)
            tilt=-loading['kneelAngle']*np.interp(cmd['loading'],*zip(*loading['tilt']))
            cs,sn=np.cos(tilt),np.sin(tilt)
            R=np.array([[cs,-sn,0],[sn,cs,0],[0,0,1]])
        for k,s in joints.items():
            matrix=scene.objects[k].matrix_world
            ref=pose(joints,k,cmd)
            for d in offsets:
                expected=ref@np.r_[s['pv']+d/scale,1.]
                x,y,z=matrix@Vector((d[0],-d[2],d[1]))
                position=expected[:3]*scale
                if loading:position=pivot+R@(position-pivot)
                error=np.linalg.norm(position-[x,z,-y])
                count+=1
                if error>peak[0]:peak=error,(k,i)
    print('BLEND' if source else 'GLB','world probes',count,'peak mm',peak[0]*1000,peak[1],flush=True)
    assert peak[0]<.0005

def combined(rig,steps):
    # Adjacent independent drives and opposite end-stops, including
    # actuator rod connection and both directions of aileron travel.
    maximum=0
    for i,t in enumerate(np.linspace(0,1,steps+1)):
        sign=1 if i%2 else -1
        for side in ('L','R'):
            u=t if side=='L' else -t
            q=dict(spoilers=u)
            pt=rig.s['spoiler_'+side]
            pin=geometry([e for e in pt['e'] if named(e)=='Servo pin'])[0].mean(0)
            delta=pose(rig.s,'interceptor_rod_'+side,q)-pose(rig.s,pt['id'],q)
            maximum=max(maximum,np.linalg.norm(delta@np.r_[pin,1])*S)
        for ch,cfg in [
            ('wing',dict(flaps=t,spoilers=sign*(1-t),ailerons=sign,ail_trim=-sign)),
            ('wing full',dict(flaps=1-t,spoilers=-sign,ailerons=sign*t,ail_trim=sign*(1-t))),
            ('tail',dict(elevators=sign*t,rudder=-sign*t,trim=-sign,yaw_trim=sign)),
            ('boarding',dict(cabin_doors=t,service_door=1-t,lower_hold=t,cargo_fwd=1-t))]:
            rig.sample(cfg,ch,t,[k for k,s in rig.s.items() if s['channel'] in cfg])
    print('Servo pin max mm',round(maximum*1000,4),flush=True)
    assert maximum<.0002
    # Test both extreme pitches around each shaft, taking account of the
    # sixfold symmetry. Include the collars in their true rotating frame.
    rotating=[k for k in rig.s if rig.follows(k,'spin')]
    for ch in ('reverse','pitch'):
        for t in np.linspace(0,1/6,35):
            rig.sample({ch:1,'spin':t},ch+' sweep',t,rotating)

def check_site(steps,folder,quick=False):
    m=json.loads((folder/'an140.json').read_bytes())
    issues=check_structure(m)
    rig=Rig(m)
    issues.update(compartments(m,rig))
    if not quick:
        rig.sweep(steps)
        combined(rig,steps)
        issues.update(rig.report(contact))
    return issues

if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:]
    folder=ROOT if '--site' in args else g.QA/'models'
    if '--source' in args:
        g.bpy.ops.wm.open_mainfile(filepath=str(folder/'blender/an140.blend'))
        imported_timing(g.bpy.context.scene,json.loads((folder/'an140.json').read_bytes())['surfaces'],True)
    failed=check_site(int(args[0]),folder,'--quick' in args)
    for h in sorted(failed):print(h)
    assert not failed
