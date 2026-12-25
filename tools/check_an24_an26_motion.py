"""An-24 and An-26. Exercise exported triangles and the full gear linkage."""
import sys,json,itertools
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
from check_transport_motion import Rig,geometry,pose,ROOT,tree
from fleet44 import TYPES
from check_fleet44_motion import attachment_issues

def check_structure(id,m):
    L,B,H=TYPES[id].size
    SCALE=L/12
    s={i['id']:i for i in m['surfaces']}
    assert len(s)==len(m['surfaces']) and all(i['e'] for i in s.values())
    v,f=geometry([e for part in m['parts'].values() for e in part]+[e for r in s.values() for e in r['e']])
    dims=np.ptp(v,axis=0)*SCALE
    print('SIZE',dims,len(f),'triangles',flush=True)
    assert np.isfinite(v).all() and f.min()>=0 and f.max()<len(v)
    issues=set()
    if abs(v[:,1].min())>.001:issues.add('Ground')
    if not np.allclose(dims,[L,H,B],atol=.004):issues.add('Dimensions')
    if not (np.linalg.norm(np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]),axis=1)>0).all():issues.add('Null face')
    assert set(m['anchors'])==set(m['parts']) and all(m['parts'].values())
    # Openings in the belly allow the doors and wheels through. The fixed
    # internals must stay inboard, even with the gear fully extended.
    fixed=[e for group in m['parts'].values() for e in group]
    def shell(*names):
        group=[e for e in fixed if e['name'].split('.')[0] in names]
        assert {e['name'].split('.')[0] for e in group}==set(names)
        return tree(*geometry(group))

    # A collision-free flap can still leave a conspicuous slot at neutral.
    # Cast every 2 mm across the closed trailing edge, including both
    # vanes, inner cove and aileron hinge. Allow narrow assembly seams.
    skin=tree(*geometry(m['parts']['wing']+[e for r in s.values()
                     if r['channel'] in ('flaps','ailerons','roll_trim') for e in r['e']]))
    lead=7.854 if id=="an32" else 9.124 if id=="an132" else 8.08 if id=="an30" else 8.136 if id=='an26' else 8.035
    worst=0
    for side,y in itertools.product((-1,1),(1.9,2.5,2.88,5.1,6.71,8.135,9.1,9.57,11.02,12.24,13.88)):
        u=max(0,y-4.7)/9.9
        x0=lead+((11.084 if id=="an132" else 9.9972)-lead)*u
        chord=3.5+(1.1042-3.5)*u
        gap=0
        for x in np.arange(x0+.65*chord,x0+.905*chord,.002):
            if skin.ray_cast(((L/2-x)/SCALE,H/SCALE,side*y/SCALE),(0,-1,0))[2] is None:
                gap+=2
                worst=max(worst,gap)
            else:gap=0
        if worst>17:issues.add('Open wing slot at neutral')
    print('Largest neutral chord gap',worst,'mm at 2 mm resolution',flush=True)
    body=shell('Pressure shell')
    issues.update(attachment_issues(m['parts']))
    for part in ['Cabin floor','Frame','Flight deck','Well roof','Panel','Face','Pilot seat',
                 'Bulkhead','Header','Door post','Cabinet','Partition door','Partition glass','Cushion','Seat base','Backrest','Freight rail','Ceiling light','Dial','Aisle edge']:
        if any(e['name'].split('.')[0]==part for e in fixed):
            if body.overlap(shell(part)):issues.add('Internal protrusion '+part)
    cargo=id in ('an26','an32','an132')
    assert ('ramp' in s)==cargo and ('baggage' in s)==(id=='an24')
    assert len([k for k in s if k.startswith('nose_door_')])==(6 if id in ('an26','an32') else 4)
    assert set(i['channel'] for i in s.values() if 'rpm' not in i)=={x['id'] for x in m['controls']}
    assert len([i for i in s.values() if 'rpm' in i])==2
    pairs=['wheel_'+t for t in 'LRN']
    pivots=np.array([s[k]['pv'] for k in pairs])*SCALE
    assert abs(np.ptp(pivots[:2,2])-7.9)<.001
    assert abs(pivots[2,0]-pivots[0,0]-(8.55 if id=='an132' else 7.6 if id=='an32' else 7.7 if id=='an30' else 7.65 if cargo else 7.85))<.001
    for k in pairs:
        assert 'visibleFrom' not in s[k] and 'travel' not in s['gear_'+k[-1]]
        p=[(pose(s,k,dict(gear=t))@np.r_[s[k]['pv'],1])[:3]*SCALE for t in (0,.5,1)]
        assert np.linalg.norm(p[1]-(p[0]+p[2])*.5)>.297 and p[2][0]-p[0][0]>1.13
        tyres=[e for e in s[k]['e'] if 'tyre' in e['name']]
        assert len(tyres)==2
        for entry in tyres:
            pts=geometry([entry])[0]*SCALE
            if abs(np.ptp(pts[:,1])-(.70 if k=='wheel_N' else 1.05 if cargo else .90))>.003:
                issues.add('diameter '+k)
    if id=='an132':
        # Each door carries two bored eyes on the fixed rim. Check that
        # straps actually touch the skin and bearings. A visual gap in
        # a contact-free animation would go unnoticed in a sweep alone.
        pins=[geometry([e])[0] for e in fixed if e['name'].startswith('Spindle')]
        assert len(pins)==8
        for key,node in s.items():
            if not key.startswith('nose_door_'):continue
            eyes=[e for e in node['e'] if e['name'].startswith('Pivot eye')]
            arms=[e for e in node['e'] if e['name'].startswith('Strap')]
            skin=tree(*geometry([e for e in node['e'] if e['name'].startswith('Door')]))
            assert len(eyes)==2 and len(arms)==4
            for e in eyes:
                bearing=tree(*geometry([e]))
                linked=[tree(*geometry([a])) for a in arms if bearing.overlap(tree(*geometry([a])))]
                assert len(linked)==2 and all(arm.overlap(skin) for arm in linked),key
                # The pin has unequal overhangs. Test coaxiality and axial
                # coverage independently on both ends of the actual eye.
                verts=geometry([e])[0]
                u=(verts.max(axis=0)+verts.min(axis=0))*.5
                pin=min(pins,key=lambda x:np.linalg.norm(x.mean(axis=0)-u))
                direction=np.linalg.svd(pin-pin.mean(axis=0),full_matrices=False)[2][0]
                def endpoints(v):
                    s=v@direction
                    return np.stack([np.unique(v[np.abs(s-a)<.0001],axis=0).mean(axis=0)
                                     for a in (s.min(),s.max())])
                p0,p1=endpoints(pin)
                bearing_centres=endpoints(verts)
                for t in (0,.11,.5,.93,1):
                    tr=pose(s,key,dict(gear=t))
                    for c in bearing_centres:
                        offset=(tr@np.r_[c,1])[:3]-p0
                        along=offset@direction
                        assert 0<along<(p1-p0)@direction,key
                        assert np.linalg.norm(offset-direction*along)*SCALE<.001, key
    return issues

def coupling(a,pa,b,pb):
    if pa=='Axle' and b.startswith('wheel_') and (pb.endswith(' hub') or pb in ('Axle cap','Flange')):return True
    if pb=='Trunnion':return pa in ('Yoke','Barrel','Actuator')
    if pa in ('Clevis','Knee','Link') and pb in ('Link','Lug','Clevis','Knee','Brace clevis'):return True
    return (pa,pb) in [('AV hub','Blade cuff'),('Ram','Fork'),('Door lug','Hinge'),('Hinge','Door lug'),
                       ('Ramp pin','Knuckle'),('Ramp pin','Knuckle arm'),('Cowl pin','Lower case')]

def check(id,steps=40,folder=ROOT):
    m=json.loads((folder/(id+'.json')).read_bytes())
    issues=check_structure(id,m)
    rig=Rig(m)
    rig.sweep(steps)
    scale=TYPES[id].size[0]/12
    if id=='an30':
        assert 'service' in rig.s
        # Ray through each optical axis. The moving shutter should
        # occlude the optical flat when closed, fully expose it when open.
        from mathutils import Vector
        flats=[geometry([e])[0] for e in m['parts']['fuselage'] if e['name'].startswith('Optical flat')]
        assert len(flats)==5
        for i,(v,l,w) in enumerate(zip(flats,[.81,.37,.39,.28,.28],[.785,.39,.39,.28,.28]),1):
            assert abs(np.ptp(v[:,0])*scale-l)<.001
            a=np.deg2rad(28 if i>=4 else 0)
            assert abs(np.ptp(v[:,2])*scale-w*np.cos(a)-.006*np.sin(a))<.001
            vertical=Vector((0,np.cos(a),np.sign(v[:,2].mean())*np.sin(a)))
            for t in (0,1):
                cap=tree(*rig.at('shutter_'+str(i),{'photo_ports':t})[:2])
                for u in (-.48,0,.48):
                    p=Vector(v.mean(axis=0))+Vector((l*u/scale,0,0))-vertical
                    assert (cap.ray_cast(p,vertical)[2] is None)==bool(t)

    for tag in 'LR':
        k='prop_'+tag
        blades=[rig.at(k+'_'+str(n),{})[0] for n in range(6 if id=='an132' else 4)]
        diameter=2*np.linalg.norm((np.vstack(blades)-rig.s[k]['pv'])[:,1:],axis=1).max()*scale
        target={'an32':4.7,'an132':4.115}.get(id,3.9)
        if abs(diameter-target)>.002:issues.add('Disc '+k)
        if id in ('an32','an132'):
            # Heights off the side and front views. The PW150 shaft is lower
            # than the AI-20, just above the adjacent wing chord line.
            assert abs(rig.s[k]['pv'][1]*scale-(4.207 if id=='an32' else 3.614))<.001
            for n in (0,1):
                slat='slat_'+tag+str(n)
                start=rig.at(slat,{})[0].mean(axis=0)
                end=rig.at(slat,{'slats':1})[0].mean(axis=0)
                assert end[0]>start[0]+.036 and end[1]<start[1]-.016
        # The upper and lower arms must meet at the knee throughout the sweep.
        a,b=['brace_'+tag+str(i) for i in (0,1)]
        v,f,n,offset=rig.data[a]
        index=next(i for i,e in enumerate(rig.s[a]['e']) if e['name'].startswith('Knee'))
        p=np.r_[v[offset[index]:offset[index+1]].mean(axis=0),1]
        gap=max(np.linalg.norm((pose(rig.s,a,dict(gear=t))-pose(rig.s,b,dict(gear=t)))@p)
                for t in np.linspace(0,1,steps+1))*scale
        print('BRACE',tag,round(gap*1000,3),'mm')
        if gap>.003:issues.add('knee '+tag)
    for a,b in [('rudder','yaw_trim'),('elevators','trim'),('rudder','elevators'),
                ('gear','wheels'),('gear','cabin_doors'),('gear','cargo_aft'),('flaps','ailerons'),
                ('ailerons','roll_trim'),('flaps','engine_access'),('spin','pitch'),('flaps','cabin_doors'),
                ('slats','engine_access'),('slats','flaps'),('slats','spin'),('flaps','gear'),
                ('gear','crew_door'),('crew_door','cabin_doors'),('gear','service_door'),('gear','photo_ports'),('cargo_aft','cabin_doors'),('pitch','engine_access'),('spin','engine_access')]:
        if a not in rig.channels or b not in rig.channels:continue
        group=[k for k in rig.s if rig.follows(k,a) or rig.follows(k,b)]
        for t in np.linspace(rig.channels[a],1,max(8,steps//4)+1):
            for end in ([1] if not rig.channels[b] else [-1,1]):
                rig.sample({a:t,b:end},a+'+'+b,t,group)
    if id in ('an26','an32','an132'):
        pts=[rig.at('ramp',{'cargo_aft':x})[0]*scale for x in np.linspace(-1,1,steps+1)]
        assert min(p[:,1].min() for p in pts)>-.001 and pts[-1][:,1].min()<.001
        assert pts[0][:,1].max()<.59 and pts[0][:,0].mean()>pts[-1][:,0].mean()+3
    issues|=rig.report(coupling)
    closed=rig.enclosure([k for k in rig.s if 'door_' in k],dict(gear=1))
    for k,r in rig.s.items():
        if r['channel']!='wheels':continue
        directions=[v for v in itertools.product((-1,0,1),repeat=3) if any(v)]
        n=rig.exposed(k,closed,dict(gear=1),directions)
        print(k,len(directions),'directions',[(v,num) for v,num in zip(directions,n) if num])
        if any(n):issues.add('Exposed '+k)
    for line in sorted(issues):print(line,flush=True)
    return issues

if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:]
    failed=[k for k in args[1:] or ['an24','an26','an30','an32','an132'] if check(k,int(args[0]))]
    if failed:raise RuntimeError(failed)
