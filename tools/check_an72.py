"""Production An-72 contact checks on the encoded, assembled aircraft."""
import sys,json
from contextlib import contextmanager
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
import check_coaler_gear as check
import check_coaler_wing as wing
import check_coaler_d36 as jet
import build_an72 as a
from check_coaler_tail import joint_contact
from check_transport_motion import Rig,pose,geometry

@contextmanager
def dimensions(model):
    """Each fuselage uses its own nose datum and normalization."""
    old=a.g.L,check.S
    try:
        a.g.L=a.g.TYPES[model].size[0]
        check.S=a.g.L/12
        if model=='an71':
            from build_an71 import stations
            with stations():yield
        else:yield
    finally:a.g.L,check.S=old

def intended(k,p,b,t):
    if check.mating(k,p,b,t) or joint_contact(k,p,b,t) or wing.joint_contact(k,p,b,t) or jet.joint_contact(k,p,b,t):return True
    if k=='fairing' and p in ('Slide foot','Slider pin') and b in ('roller_L','roller_R') and t=='Roller arm':return True
    if (k,p,b)==('lift','Sill shaft','ramp') and t in ('Ramp pin','Bearing cleat'):return True
    if (k,p,t)==('lift','Top pin','Top arm') and b.startswith('link_high_'):return True
    if (k,p,t)==('carrier','Carriage fork','Bottom arm') and b.startswith('link_low_'):return True
    if k.startswith('link_high_') and b=='link_low_'+k[-1] and (p,t)==('Top arm','Scissor pin'):return True
    if k=='arms_L' and p=='Door hinge' and b=='hull' and t in ('Door standoff','Door bearing'):return True
    if k=='arms_L' and p in ('Wrist','Door hinge') and (b,t)==('entry_L','Wrist lug'):return True
    if k in ('keel_L','keel_R') and (p,b,t)==('Sill bearing','hull','Central keel'):return True
    return False

def check_inside(m):
    from check_transport_motion import decode,bound
    def readable(o):return o['name'].split('.')[0]
    hull={'Chin','Jaw','Radar dome','Windshield sill','Aft post','Eyebrow','Spine','Flight glass','Wind post','Wind rail','Front roof','Observer skin','Observer skin annulus'}
    def test(o):
        n=readable(o)
        if n in ('Bubble frame','Flange screw','Bubble glazing','Bubble crown','Observer return','Brow stripe'):return False
        return n in ('Cargo decking','Liner','Steps','Ceiling panel','Hold light','Roller channel','Roller','Entrance tread',
                  'Survey liner','Survey liner annulus','Observer bench','Observer seat','Ice survey console','Desk support',
                  'Decking','Longitudinal grip','Squab hinge','Bracket','Folded seat','Crane runway','Cabin rib',
                  'Folding back','Pipe','Inside window','Inner glass','Cargo roller','Door lintel','Threshold grip',
                  'Return','Tie strap','Compartment door','Access light') or o in m['parts']['cockpit'] and n not in hull
    obs=sum(m['parts'].values(),[])
    a=bound(*decode([o for o in obs if readable(o) in hull])[:3])
    b=bound(*decode([o for o in obs if test(o)])[:3])
    hits={str(a[-1][i])+' / '+str(b[-1][j]) for i,j in a[0].overlap(b[0])}
    print('Interiors vs shell',sorted(hits),flush=True)
    return hits|liner_clearance(m)

def loading(rig):
    from mathutils import Vector
    from itertools import product
    s=check.S
    # Tightest longitudinal envelope and the bridge-to-ground contact.
    low=999
    worst=0
    for u in np.linspace(-1,1,481):
        q={'cargo_aft':u}
        v=rig.at('ramp',q)[0]*s
        low=min(low,v[:,1].min())
        for j,t in a.SIDES:
            p=np.r_[np.array([a.X(a.REAR-.025),a.FLOOR,-.044*j])/s,1.0]
            gap=np.linalg.norm((pose(rig.s,'link_high_'+t,q)-pose(rig.s,'lift',q))@p)*s
            worst=max(worst,gap)
    v=rig.at('ramp',{'cargo_aft':-1})[0]*s
    print('Ramp minimum, folded linkage peak mm',round(low*1000,3),round(worst*1000,3),
        'tucked under',round(a.g.L/2-v[:,0].max(),3),round(a.g.L/2-v[:,0].min(),3),
        'roof',round(v[:,1].max(),3),flush=True)
    failures=[]
    for t in (1,-1):
        q={'cargo_aft':t}
        hull=rig.enclosure([k for k in rig.s if rig.follows(k,'cargo_aft')],q)
        # A rectangular section well inside the rounded cargo profile.
        blocked=[]
        for y,z in product(np.linspace(-.984,.984,35),np.linspace(1.256,3.016,31)):
            p=Vector((a.X(a.REAR-.135),z,y))/s
            d=hull.ray_cast(p,Vector((-1,0,0)))[2]
            if d is not None:blocked.append((y,z))
        print('Access rays',t,len(blocked),'blocked of',35*31,blocked[:1],flush=True)
        if blocked:failures.append(t)
    return not failures and low>=0 and low<.005 and worst<.005 and v[:,1].max()<.51

def verify_assembly(m,rig):
    # Blender uses a composite five-second clip, v2 separates its axes.
    # Read back the saved file and compare both the hinge and lever tip.
    import bpy
    bpy.ops.wm.open_mainfile(filepath=str(a.QA/'models/blender'/(m['meta']['model']+'.blend')))
    scene=bpy.context.scene
    peak=(0,None)
    count=0
    for t in np.linspace(0,1,61):
        for ch,seconds,f in [('gear',t,t),('gear',2.26-t,t),('cabin_doors',3.24+.74*t,t),
                     ('cargo_aft',2.45+.46*t,t),('cargo_aft',3.58+.64*t,-t),('radome',5*t,t)]:
            frame=1+seconds*60
            scene.frame_set(int(frame),subframe=float(frame-int(frame)))
            for k,r in rig.s.items():
                if not rig.follows(k,ch):continue
                M=bpy.data.objects[k].matrix_world
                wheels=np.interp(seconds,[0,.76,2.26],[0,.68,1])
                x=pose(rig.s,k,{ch:f,'wheels':wheels})
                for d in ((0.,0.,0.),(.1,.22,-.12)):
                    pt=np.array(d)
                    p=x@np.r_[np.array(r['pv'])+pt/check.S,1.]
                    u=M@a.Vector((d[0],-d[2],d[1]))
                    err=np.linalg.norm(p[:3]*check.S-[u.x,u.z,-u.y])
                    if err>peak[0]:peak=err,(ch,f,k)
                    count+=1
    print('Saved vs native probes',count,'peak mm',peak[0]*1000,peak[1],flush=True)
    assert peak[0]<.001

def imported_timing(scene,rows,model='an72'):
    with dimensions(model):_verify_glb(scene,rows)

def _verify_glb(scene,rows):
    """Read every baked sample back at the source 60 Hz clock. Compare
    both a pivot and an offset on each moving part in world coordinates."""
    rate=scene.render.fps/scene.render.fps_base
    surfaces={s['id']:s for s in rows}
    peak=(0,None)
    n=0
    for i in [*range(137),*range(147,301)]:
        t=i/60
        f=(i+1)*rate/60
        scene.frame_set(int(f),subframe=f-int(f))
        cargo=np.clip(min(t-2.45,3.45-t)/.46,0,1)-np.clip(min(t-3.58,5-t)/.64,0,1)
        cmd=dict(radome=t/5,gear=np.clip(min(t,2.26-t),0,1),cargo_aft=cargo,
                 cabin_doors=np.clip(min(t-3.24,5-t)/.74,0,1))
        for k,s in surfaces.items():
            if s['channel']!='radome' and s['channel'] not in (('gear',) if i<=136 else ('cargo_aft','cabin_doors')):continue
            mat=scene.objects[k].matrix_world
            ref=pose(surfaces,k,cmd)
            for d in (np.zeros(3),np.array([.16,.09,-.23])):
                expected=ref@np.r_[s['pv']+d/check.S,1.]
                x,y,z=mat@a.Vector((d[0],-d[2],d[1]))
                error=np.linalg.norm(expected[:3]*check.S-[x,z,-y])
                n+=1
                if error>peak[0]:peak=error,(k,i)
    print('Coaler GLB/world probes',n,'peak mm',peak[0]*1000,peak[1],flush=True)
    assert peak[0]<.0005

def outer_skins(m):
    # The rolled edge once clipped the return only around 88% travel.
    # Sweep each full arc continuously in angular order, including the
    # partial leading/trailing covers which start at a different pose.
    from check_transport_motion import tree
    arch=tree(*geometry([o for o in m['parts']['gear'] if o['name'].startswith('Bay arch')]))
    count=0
    for s in m['surfaces']:
        if not s['id'].startswith('hood_'):continue
        v,f=geometry(s['e'])
        node=dict(s,motion=[])
        for fraction in np.linspace(0,1,1201):
            x=pose({s['id']:node},s['id'],dict(gear=fraction))
            panel=tree(v@x[:3,:3].T+x[:3,3],f)
            assert not panel.overlap(arch),(s['id'],fraction)
            count+=1
    assert count==8*1201
    print('Arc probes',count,'covers clear',flush=True)

def liner_clearance(m):
    # The inner faces of the wheel fairings must never reach the cabin.
    from check_transport_motion import decode,tree
    shell=[o for o in m['parts']['gear'] if o['name'].startswith(('Pod ','Light bezel','Lamp reflector'))]
    shell.extend(o for o in m['parts']['fuselage'] if o['name'].split('.')[0]=='Skirt')
    hold=[o for o in m['parts']['fuselage'] if o['name'].startswith(('Liner','Survey liner','Cargo decking','Desk support','Cabin rib','Folded seat','Bracket'))]
    v,f,n,_=decode(shell)
    p,q,r,_=decode(hold)
    hits=tree(v,f).overlap(tree(p,q))
    bad={}
    for i,j in hits:
        s=a.g.L/2-v[f[i],0].mean()*check.S
        bad.setdefault((str(n[i]),str(r[j])),[]).append(float(s))
    print('Sponson vs cargo lining',[(key,round(min(stations),3),round(max(stations),3)) for key,stations in bad.items()],flush=True)
    return set(bad)

def polar_windows(m):
    """Shoot through both pressure-shell and inner-liner openings."""
    from mathutils import Vector
    from check_transport_motion import decode,tree
    from build_an74 import NAV,ICE
    items=sum(m['parts'].values(),[])
    glass=[o for o in items if o['name'].startswith(('Bubble glazing','Bubble crown'))]
    assert len(glass)==4
    vv,ff,names,_=decode([o for o in items if o not in glass])
    wall=tree(vv,ff)
    blister=tree(*geometry(glass))
    checked=0
    for s,z,rx,rz,_ in (NAV,ICE):
        for u in np.linspace(-.70,.70,17):
            for v in np.linspace(-.70,.70,17):
                if np.hypot(u,v)>.701:continue
                origin=Vector((a.X(s+u*rx),z+v*rz,-1.05))/check.S
                outward=Vector((0,0,-1))
                face=wall.ray_cast(origin,outward,.90/check.S)[2]
                assert face is None,(s,u,v,names[face])
                hit=blister.ray_cast(origin,outward,.90/check.S)[0]
                assert hit is not None,(s,u,v,'missing glazing')
                checked+=1
    stripes={s['id'] for s in m['surfaces'] if any(o['name'].startswith(('Nacelle flash','Door flash')) for o in s['e'])}
    assert stripes=={'entry_L','bonnet_L_in','bonnet_L_out','bonnet_R_in','bonnet_R_out'},stripes
    print('Clear sight lines through two glazed ports',checked,'painted hinges',len(stripes),flush=True)

def check_madcap(m):
    from build_an71 import L,B,H,DISC,RADIUS,DISH,MAIN,NOSE
    axes={s['id']:s for s in m['surfaces']}
    assert 'rotodome' in axes and 'ramp' not in axes and not any(k.startswith('foot_') for k in axes)
    assert all(k in axes for k in ('d436k_L','d436k_R','pitch_L','pitch_R','rudder_lower','rudder_upper'))
    disc=axes['rotodome']
    assert np.isclose(disc['angle'],2*np.pi) and np.allclose(np.array(disc['pv'])*check.S,[L/2-DISC,DISH,0],atol=.001)
    v,f=geometry(disc['e'])
    assert np.allclose(np.ptp(v*check.S,axis=0),[RADIUS*2,.84,RADIUS*2],atol=.006)
    def station(k):return L/2-axes[k]['pv'][0]*check.S
    assert abs(station('wheel_N')-NOSE)<.002 and abs((station('wheel_L0')+station('wheel_L1'))/2-MAIN)<.002
    from check_transport_motion import tree, Vector
    shell=tree(*geometry(m['parts']['fuselage']+m['parts']['gear']))
    ring=tree(*geometry([e for e in m['parts']['engine'] if e['name'].startswith(('Nozzle lip','Booster duct','Jet cone','Exit vanes'))]))
    assert not ring.overlap(shell),'Aft body fouls the booster outlet'
    rays=0
    for r in (.04,.11,.163,.224,.252):
        for theta in np.arange(96)*np.pi/48:
            for rise in (.056,.173,.32):
                p=Vector((L/2-17.814,2.038+r*np.cos(theta),r*np.sin(theta)))/check.S
                assert shell.ray_cast(p,Vector((-1,-rise,0)))[2] is None,(p,rise)
                rays+=1
    print('Aft booster visibility',rays,'rays clear',flush=True)
    print('Madcap rotodome', np.ptp(v*check.S,axis=0),len(axes),'axes',flush=True)

def check_structure(m):
    with dimensions(m['meta']['model']):return structure(m)

def structure(m):
    from check_transport_motion import tree
    rows,parts=m['surfaces'],m['parts']
    known=set()
    for s in rows:
        assert s['id'] not in known and s['e'] and (not s.get('parent') or s['parent'] in known),s['id']
        known.add(s['id'])
    sentry=m['meta']['model']=='an71'
    if sentry:check_madcap(m)
    else:assert len(known)==169
    assert set(m['anchors'])==set(parts)
    if m['meta']['model']=='an74':polar_windows(m)
    outer_skins(m)
    assert {r['id'] for r in m['controls']}=={s['channel'] for s in rows if not s.get('rpm')}
    v,f=geometry(sum(parts.values(),[])+sum((s['e'] for s in rows),[]))
    size=np.ptp(v,axis=0)*check.S
    print(m['meta']['model'],size,len(f),'triangles',len(rows),'hinges',flush=True)
    assert np.isfinite(v).all() and f.min()>=0 and f.max()<len(v)
    assert np.allclose(size,[a.g.L,a.g.TYPES[m["meta"]["model"]].size[2],a.B],atol=.002) and abs(v[:,1].min())<.0001
    p,q,r=v[f.T]
    assert (np.linalg.norm(np.cross(q-p,r-p),axis=1)>0).all()
    bodies={k:tree(*geometry(parts[k])) for k in parts}
    issues=set()
    for k,host in [('wing','fuselage'),('engine','wing'),('vstab','fuselage'),
                   ('hstab','vstab'),('gear','fuselage'),('cockpit','fuselage')]:
        if not bodies[host].overlap(bodies[k]):issues.add(k+' detached')
    for k in ('fuselage','cockpit'):
        if (tree(*geometry([e for e in parts['engine'] if not e['name'].startswith(('Auxiliary','Booster','Intake ','Inlet side'))])) if sentry else bodies['engine']).overlap(bodies[k]):issues.add('engine intrudes into '+k)
    print('Fixed joints',sorted(issues),flush=True)
    return issues

def check_site(steps,folder,model='an72'):
    m=json.loads((folder/(model+'.json')).read_bytes())
    with dimensions(model):return check_motion(m,steps)

def check_motion(m,steps):
    issues=check_structure(m)|check_inside(m)
    rig=Rig(m)
    check.fit(rig)
    if "ramp" in rig.s:assert loading(rig)
    check.combined(rig)
    rig.sweep(steps)
    hits=rig.report(intended)
    if steps>=72:assert not check.cover(rig)
    return issues|hits

def run():
    args=sys.argv[sys.argv.index('--')+1:]
    model=next((k for k in ('an71','an74') if k in args),'an72')
    if model=='an71':a.QA=a.g.QA/'madcap'
    if model=='an74':a.QA=a.g.QA/'polar'
    if '--site' in args:a.QA=Path(__file__).resolve().parents[1]
    m=json.loads((a.QA/'models'/(model+'.json')).read_bytes())
    assert m['meta']['model']==model
    with dimensions(model):inspect(args,m)

def inspect(args,m):
    if '--site' in args or m['meta']['model']=='an71':issues=check_structure(m)
    else:issues=set()
    if '--site' not in args and m['meta']['model']=='an74':polar_windows(m)
    inside=check_inside(m)
    rig=Rig(m)
    check.fit(rig)
    ok=loading(rig) if 'ramp' in rig.s else True
    if '--blend' in args:
        assert check.links(rig)<.6
        verify_assembly(m,rig)
        if '--only' in args:return
    if int(args[0])<=8:
        group=[k for k in rig.s if rig.follows(k,'cargo_aft')]
        for t in np.linspace(-1,1,121):rig.sample({'cargo_aft':t},'cargo_aft',t,group)
    else:
        check.combined(rig)
        rig.sweep(int(args[0]))
    hits=rig.report(intended)
    for p in sorted(hits):print(p,flush=True)
    if int(args[0])>=72:assert not check.cover(rig)
    assert not hits and not inside and ok and not issues
if __name__=='__main__':run()
