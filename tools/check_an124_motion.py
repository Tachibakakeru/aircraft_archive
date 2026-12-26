"""Read back the Ruslan assembly; exercise both cargo and flight postures.
Blender background -P tools/check_an124_motion.py -- --stage [--quick] 180
"""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from check_ruslan_gear import (Rig,pose,geometry,np,json,ROOT,SCALE,L,MAIN,ANGLE,
                                coupling,fit,linkage,hidden,blend_timing)
from mathutils import Vector

def verify_tracks(s,fixed):
    from check_transport_motion import tree
    from ruslan_wing import ROOT,KINK,OUT,ROOT_CHORD,KINK_CHORD,TIP_CHORD,SLAT,SPAR
    # Use actual packed vertices. At each setting the pin must remain on
    # the rotating panel axis. Its guide must stay in the spar. For the
    # two-stage tracks check cylinder engagement *and* radial clearance.
    worst=0.
    least=1.
    total=0
    def groups(k,name):
        return [geometry([e])[0] for e in s[k]['e'] if e['name'].split('.')[0]==name]
    def transform(v,m):return (v@m[:3,:3].T+m[:3,3])*SCALE
    def faces(items,ends):
        v,f=geometry(items)
        x,y,z=(v*SCALE).T
        span=np.abs(z)
        chord=np.interp(span,[ROOT,KINK,OUT],[ROOT_CHORD,KINK_CHORD,TIP_CHORD])
        quarter=23.648+np.maximum(span-ROOT,0)*np.tan(np.deg2rad(27.5))
        u=.25+(L/2-x-quarter)/chord
        # Only the closing faces where the track goes into the spar are
        # sockets. Neither the top nor the bottom skin is a bearing.
        use=np.ones(len(f),dtype=bool)
        for end in ends:use &= np.max(np.abs(u[f]-end),axis=1)>.00018
        return tree(v,f[use])
    boxes=faces([e for e in fixed if e['name'].split('.')[0] in
                ('Wing torsion box','Outboard spar')],[SPAR,SLAT])
    for name,r in s.items():
        if not name.startswith('rail_'):continue
        panel=name[5:]
        long='sleeve_'+panel in s
        pins=groups(name,'Track pin')
        pistons=groups(name,'Track piston')
        assert len(pins)==len(pistons)==(3 if panel.startswith('flap_') and panel.endswith('0') else 2)
        if long:
            tubes=groups('sleeve_'+panel,'Track sleeve')
            assert len(tubes)==len(pins)
        part=[e for e in s[panel]['e'] if e['name'].split('.')[0] in
              ('Fowler leaf','Slat')]
        fixedend=SPAR+.0017 if long else SLAT-.0019
        skin=faces(part,[fixedend])
        guide,idx=geometry(r['e'])
        if long:stage,stageidx=geometry(s['sleeve_'+panel]['e'])
        def aligned(t):
            if not long:return guide,idx
            return np.vstack((guide,stage-.5*np.array(r['travel'])*t)),np.vstack((idx,stageidx+len(guide)))
        n=np.array(r['travel'])
        n/=np.linalg.norm(n)
        for t in np.linspace(0,1,121):
            q={r['channel']:t}
            rail=pose(s,name,q)
            hinge=pose(s,panel,q)
            offset=np.eye(4)
            v,f=aligned(t)
            for body,ref in [(boxes,offset),(skin,hinge)]:
                rel=np.linalg.inv(ref)@rail
                hit=body.overlap(tree(v@rel[:3,:3].T+rel[:3,3],f))
                assert not hit,(name,t,'outer skin',body is boxes)
            for i,pin in enumerate(pins):
                total+=1
                pin0=pin.mean(axis=0)
                tip=transform(pin0,rail)
                axis=transform(pin0,hinge)
                worst=max(worst,np.linalg.norm(tip-axis))
                origin=transform(pin0,offset)
                shaft=transform(pistons[i],rail)
                direction=offset[:3,:3]@n
                anchored=shaft
                if long:
                    tube=transform(tubes[i],pose(s,'sleeve_'+panel,q))
                    anchored=tube
                    along=(tube-tip)@direction
                    overlap=along.max()-((shaft-tip)@direction).min()
                    least=min(least,overlap)
                    # Bore and rod are coaxial throughout translation.
                    center=shaft.mean(axis=0)
                    outer=np.linalg.norm(np.cross(shaft-center,direction),axis=1).max()
                    inner=np.linalg.norm(np.cross(tube-center,direction),axis=1).min()
                    assert inner-outer>.003,(panel,t,inner,outer)
                assert ((anchored-origin)@direction).min()<-.025,(panel,t)
    print('Track positions',total,'max pin offset',round(worst*1000,3),'mm, minimum engagement',round(least*1000,3),'mm',flush=True)
    assert total==(38 if 'flap_R1' in s else 19)*121 and worst<.0003 and least>.04


def contact(a,part,b,target):
    # Only bearings and possible spar sockets. verify_tracks additionally
    # rejects any intersection outside the closing face at those sockets.
    if a.startswith(('rail_','sleeve_')) and b=='hull':
        return part.startswith('Track ') and target in ('Wing torsion box','Outboard spar')
    if a.startswith('flap_') and b=='rail_'+a:
        return part=='Fowler leaf' and target in ('Track pin','Track piston','Track bracket')
    if a.startswith('rail_slat_') and b==a[5:]:
        return part in ('Track pin','Track piston') and target=='Slat'

    if coupling(a,part,b,target):return True
    if a in ('hoist_L','hoist_R'):
        return (part,b,target)==('Lift eye','hull','Lift bearing')
    if a in ('hoist_L3','hoist_R3'):
        return (part,b,target)==('Rod end','visor','Lift bearing')
    if a in ('clamshell_L','clamshell_R'):
        return (part,b,target)==('Shell pin','hull','Shell pedestal')
    if a=='rear_lid':
        return (part,b,target)==('Rear spindle','hull','Roof lug')
    return (a,part,b,target)==('visor','Brow pin','hull','Brow socket')

def check_bridge(r,m):
    origin=np.array([L/2-MAIN,.635,0])
    def height(v,t):
        a=ANGLE*np.interp(t,*zip(*m['meta']['tilt']))
        return (v*SCALE-origin)@np.array([-np.sin(a),np.cos(a),0])+.635
    # No local parent-space approximation here. Kneel and then move all four
    # leaves. Check left/right piston eyes against the rotating shell.
    low=(1e6,'',0)
    peak=0
    overlap=1
    for side in 'LR':
        k='hoist_'+side
        tip=k+'3'
        ctr=geometry([e for e in r.s[tip]['e'] if e['name'].startswith('Rod end')])[0].mean(0)
        for t in np.linspace(0,17/60,801):
            q=dict(loading=t)
            delta=(pose(r.s,tip,q)-pose(r.s,'visor',q))@np.r_[ctr,1]
            peak=max(peak,np.linalg.norm(delta[:3])*SCALE)
            axis=pose(r.s,tip,q)@np.r_[ctr,1]-np.r_[r.s[k]['pv'],1]
            axis=axis[:3]/np.linalg.norm(axis[:3])
            last=None
            for j in ('','1','2','3'):
                v,f,labels=r.at(k+j,q)
                ts=v[f[labels=='Lift cylinder'].ravel()]@axis
                if last is not None:overlap=min(overlap,(last-ts.min())*SCALE)
                last=ts.max()
    print('Lift eye residual %.4f mm; minimum telescope overlap %.3f mm'%(peak*1000,overlap*1000),flush=True)
    assert peak<.001 and overlap>.055
    for t in np.linspace(.75,1,401):
        for k in ('platform','middle','tread','toe'):
            v=r.at(k,dict(loading=t))[0]
            low=min(low,(height(v,t).min(),k,t))
    v,f,n=r.at('platform',dict(loading=1))
    deck=height(v[f[n=='Load deck'].ravel()],1)
    tip=height(r.at('toe',dict(loading=1))[0],1).min()
    print('Deck %.4f m, spread %.3f mm, lowest point'%(deck.max(),np.ptp(deck)*1000),low,flush=True)
    assert low[0]>0 and 0<tip<.005 and np.ptp(deck)<.024 and 1.23<deck.max()<1.26
    stair=min((r.at(k,dict(cabin_doors=t))[0][:,1].min()*SCALE,k,t)
               for t in np.linspace(0,1,301) for k in ('crew','extension'))
    print('Lowest ladder point',stair,flush=True)
    assert .001<stair[0]<.01 and stair[1]=='extension'
    # Forward loading throat in aircraft coordinates. Do not demand high
    # clearance in the two rounded shoulders of the opening.
    test=r.enclosure([k for k in r.s if r.follows(k,'loading')],dict(loading=1))
    issues=[]
    rays=0
    for y in np.linspace(-3.08,3.08,39):
        for z in np.linspace(2.786,6.60-.88*max(0,abs(y)-2.3),25):
            p=Vector((L/2-10.24,z,y))/SCALE
            # Above the deployed bridge the world ray is level while the
            # cargo floor falls by 3.5 degrees towards the hinge.
            hit=test.ray_cast(p,Vector((np.cos(ANGLE),np.sin(ANGLE),0)),2.5/SCALE)
            if hit[2] is not None:issues.append((y,z,hit[2]))
            rays+=1
    print('Forward aperture',rays,'rays;',len(issues),'obstructions',issues[:2],flush=True)
    assert not issues

def check_rear(r):
    # The middle leaf is pressure-sealed before stowage. Verify that
    # motion is gated, then check the whole swept surface above the apron.
    moving=[k for k in r.s if r.follows(k,'cargo_aft')]
    assert len(moving)==7
    for k in moving:
        if k in ('pressure','lip'):continue
        if k=='rear_toe':
            assert np.allclose(pose(r.s,k,{'cargo_aft':.2}),pose(r.s,'pressure',{'cargo_aft':.2}))
            continue
        assert np.allclose(pose(r.s,k,{'cargo_aft':.2}),np.eye(4))
    low=min((r.at(k,{'cargo_aft':t})[0][:,1].min()*SCALE,k,t)
              for t in np.linspace(0,1,401) for k in moving)
    print('Lowest rear ramp point',low,flush=True)
    assert .001<low[0]<.006 and low[1]=='rear_toe'
    gate=r.enclosure(moving,dict(cargo_aft=1))
    n=0
    issues=[]
    for y in np.linspace(-1.92,1.92,25):
        for z in np.linspace(2.83,6.34,27):
            ray=Vector((L/2-46.20,z,y))/SCALE
            hit=gate.ray_cast(ray,Vector((-1,0,0)),9.5/SCALE)
            if hit[2] is not None:issues.append((y,z,hit[2]))
            n+=1
    print('Rear opening',n,'rays;',len(issues),'obstructions',issues[:2],flush=True)
    assert not issues

def check_tail(r):
    # Measure the displacement of each trailing edge using its exported
    # mesh and pivot, in particular both signs of the asymmetric stop.
    for ch,prefix,n in [('elevators','elevator_',4),('rudder','rudder_',2)]:
        keys=[k for k in r.s if k.startswith(prefix)]
        assert len(keys)==n
        for k in keys:
            v=r.at(k,{})[0]
            i=np.argmin(v[:,0])
            for sign in (-1,1):
                q={ch:sign}
                deg=np.rad2deg(np.arccos(np.clip((np.trace(pose(r.s,k,q)[:3,:3])-1)/2,-1,1)))
                if ch=='elevators':
                    assert abs(deg-(30 if sign>0 else 20))<.001
                    assert (r.at(k,q)[0][i,1]-v[i,1])*sign*SCALE>.24
                else:assert abs(deg-25)<.001
    # Compare the same section under yaw, pitch and rear-door combinations.
    for t in np.linspace(.965,1,15):
        for a in (-1,0,1):
            q=dict(elevators=t,rudder=a,cargo_aft=t)
            r.sample(q,'tail',t,[k for k,s in r.s.items() if s['channel'] in q])
    assert not [p for p in r.contacts if not contact(*p)],list(r.contacts)
    print('Flight controls: 4 elevators 30 up / 20 down, 2 rudders ±25; 45 combined poses OK',flush=True)

def cargo_timing(r):
    # The .blend file is already open from blend_timing(). Read the
    # actual nested axes, including the extension in pressure-leaf space.
    import bpy
    sc=bpy.context.scene
    keys=[k for k,s in r.s.items() if s['channel'] in ('cabin_doors','cargo_aft')]
    worst=0
    samples=0
    for base,duration in [(3.24,.74),(5,-.74)]:
        for t in np.linspace(0,1,121):
            frame=1+60*(base+duration*t)
            sc.frame_set(int(frame),subframe=frame-int(frame))
            for k in keys:
                w=bpy.data.objects[k].matrix_world
                p=pose(r.s,k,dict(cabin_doors=t,cargo_aft=t))
                xyz=(p@np.r_[r.s[k]['pv'],1.])[:3]*SCALE
                expected=np.array([xyz[0],-xyz[2],xyz[1]])
                x,y,z=w.translation
                worst=max(worst,np.linalg.norm(expected-[x,y,z]))
                R=np.array([[1.,0.,0.],[0.,0.,-1.],[0.,1.,0.]])
                assert np.allclose(R@p[:3,:3]@R.T,np.array(w.to_3x3()),atol=.0001), (k,t)
                samples+=1
    print('Rear door and crew ladder Blender/v2 poses',samples,'max %.3f mm'%(worst*1000),flush=True)
    assert worst<.001

def wing_motion(r,steps):
    # Include the thin interval where the third flap comes closest to
    # the fixed outboard spar. Sweep linked and opposite combinations.
    channels={'flaps','slats','spoilers','ailerons'}
    keys=[k for k,s in r.s.items() if s['channel'] in channels]
    assert len(keys)==58,len(keys)
    for c in sorted(channels):
        group=[k for k in keys if r.s[k]['channel']==c]
        grid=set(np.linspace(r.channels[c],1,(1-r.channels[c])*steps+1))
        if c=='flaps':grid.update(np.linspace(.152,.249,26))
        for t in sorted(grid):r.sample({c:t},c,t,group)
    for t in np.linspace(0,1,min(steps,90)+1):
        r.sample(dict(flaps=t,slats=t,spoilers=t,ailerons=2*t-1),'linked',t,keys)
    for a in [-1,0,1]:
        for b in [0,.21,.75,1]:
            r.sample(dict(flaps=b,slats=1-b,spoilers=1-b,ailerons=a),'cross',b,keys)
    problems=r.report(contact)
    for e in sorted(problems):print(e,flush=True)
    assert not problems

def power_check(r,m):
    from check_transport_motion import tree
    def fixed(prefix,part='engine'):
        return [e for e in m['parts'][part] if e['name'].split('.')[0]==prefix]
    mount=fixed('Swept pylon')
    assert len(mount)==4
    box=tree(*geometry(m['parts']['wing']))
    skin=tree(*geometry(fixed('Fixed pylon saddle')+fixed('Upper reverser beam')))
    for e in mount:
        t=tree(*geometry([e]))
        assert t.overlap(box) and t.overlap(skin),e['name']
    connected=[k for k,s in r.s.items() if s['channel'] in ('fan_cowl','reverse','spin')]
    assert len(connected)==16
    low=np.inf
    for k in connected:
        if k.startswith('d18_'):
            row=r.s[k]
            assert np.isclose(abs(row['pv'][2])*SCALE,9.9 if k[-1]=='0' else 17.7)
            v,f,n=r.at(k,{})
            edges=v[f[n=='D18 fan airfoil'].ravel(),1:]-row['pv'][1:]
            diam=2*SCALE*np.linalg.norm(edges,axis=1).max()
            assert abs(diam-2.33)<.0001,(k,diam)
            assert np.count_nonzero(n=='D18 fan airfoil')==33*(10*18*2+2*16)
        if k.startswith('cowl_'):low=min(low,r.at(k,{})[0][:,1].min()*SCALE)
    assert 1.399<=low<=1.401,low
    print('D-18T x4 / 33 blades / fan diameter %.5f m; low point %.4f m'%(diam,low),flush=True)
    groups=connected+[k for k,s in r.s.items() if s['channel']=='slats']
    for t in np.linspace(0,1,69):
        r.sample(dict(fan_cowl=t,slats=1-t,spin=t,reverse=t),'engine',t,groups)
    errors=r.report(contact)
    assert not errors,sorted(errors)[:5]

def imported_timing(scene,m):
    """Read the Blender-imported GLB at each baked 60 Hz time, independent
    of the importing scene's frame rate. Test both directions in world space."""
    from mathutils import Matrix
    rate=scene.render.fps/scene.render.fps_base
    rows={s['id']:s for s in m['surfaces']}
    assert all(k in scene.objects for k in rows)
    for k,s in rows.items():
        assert scene.objects[k].parent.name==s.get('parent','Loading attitude'),k
    origin=np.array(m['meta']['kneelPivot'])*SCALE
    tilt=m['meta']['tilt']
    worst=0.
    total=0
    for i in [*range(137),*range(194,541)]:
        t=i/60
        fr=(i+1)*rate/60
        scene.frame_set(int(fr),subframe=fr-int(fr))
        load=np.clip(min(t-5,9-t)/1.8,0,1)
        rear=np.clip(min(t-3.24,5-t)/.74,0,1)
        cmd=dict(gear=np.clip(min(t,2.26-t),0,1),loading=load,cargo_aft=rear,cabin_doors=rear)
        angle=np.interp(load,*zip(*tilt))*ANGLE
        R=np.array(Matrix.Rotation(-angle,3,'Z'))
        for k,s in rows.items():
            if s['channel'] not in (('gear','wheels') if i<=136 else ('cabin_doors','cargo_aft') if i<300 else ('loading','wheels')):continue
            pt=pose(rows,k,cmd)@np.r_[s['pv'],1.]
            end=origin+R@(pt[:3]*SCALE-origin)
            x,y,z=scene.objects[k].matrix_world.translation
            err=np.linalg.norm(end-[x,z,-y])
            assert err<.00025,(i,k,err)
            worst=max(worst,err)
            total+=1
    print('Imported Ruslan world centres',total,'max %.3f mm'%(worst*1000),flush=True)

def check_structure(m):
    from check_transport_motion import tree
    from ruslan_gear import B,H
    rows=m["surfaces"]
    parts=m["parts"]
    assert len(rows)==len(set(s["id"] for s in rows))==216
    channels={r['channel'] for r in rows if not r.get('rpm')}
    if any(r.get('pitchBias') for r in rows):channels.add('trim')
    assert {r['id'] for r in m['controls']}==channels
    assert all(s['e'] for s in rows) and set(m['anchors'])==set(parts)
    v,f=geometry([e for group in parts.values() for e in group]+[e for s in rows for e in s['e']])
    size=np.ptp(v,axis=0)*SCALE
    print('An-124',size,len(f),'triangles',len(rows),'hinges',flush=True)
    assert np.isfinite(v).all() and f.min()>=0 and f.max()<len(v)
    assert np.allclose(size,[L,H,B],atol=.002) and abs(v[:,1].min())<.0001
    a,b,c=v[f.T]
    assert (np.linalg.norm(np.cross(b-a,c-a),axis=1)>0).all()
    issues=set()
    shell=tree(*geometry(parts['fuselage']))
    for name in ['cockpit','wing','vstab','hstab','gear']:
        if not shell.overlap(tree(*geometry(parts[name]))):issues.add(name+' detached')
    return issues

def check(steps=120,folder=ROOT):
    m=json.loads((folder/'an124.json').read_bytes())
    issues=check_structure(m)
    rig=Rig(m)
    power_check(rig,m)
    verify_tracks(rig.s,m['parts']['wing'])
    check_bridge(rig,m)
    check_rear(rig)
    check_tail(rig)
    fit(rig,m)
    linkage(rig)
    hidden(rig)
    rig.sweep(steps)
    return issues|rig.report(contact)

def main():
    a=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    path=ROOT.parent/'models_src/qa317/airlift/models' if '--stage' in a else ROOT
    m=json.loads((path/'an124.json').read_bytes())
    r=Rig(m)
    resolution=next((int(v) for v in a if v.isdigit()),120)
    if 'd18_L0' in r.s:
        issues=check_structure(m)
        assert not issues,issues
        power_check(r,m)
    if '--engine' in a:return
    if '--wing' in a:
        verify_tracks(r.s,m["parts"]["wing"])
        wing_motion(r,resolution)
        return
    check_bridge(r,m)
    if 'rear' in r.s:check_rear(r)
    if '--bridge' in a:return
    if "rudder_0" in r.s:check_tail(r)
    if "flap_L0" in r.s:verify_tracks(r.s,m["parts"]["wing"])
    fit(r,m)
    linkage(r)
    hidden(r)
    blend_timing(path,r,m['meta']['tilt'])
    cargo_timing(r)
    if '--quick' in a:return
    r.sweep(resolution)
    errors=r.report(contact)
    for e in sorted(errors):print(e,flush=True)
    assert not errors
    for side in 'LR':
        assert ('hoist_'+side+'3','Rod end','visor','Lift bearing') in r.contacts
    assert ('visor','Brow pin','hull','Brow socket') in r.contacts

if __name__=='__main__':main()
