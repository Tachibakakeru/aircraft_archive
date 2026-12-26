"""Sweep exported XL rig against actual skin. Run in Blender -b, default 1%."""
from pathlib import Path
import json,sys,itertools
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
from check_fleet44_motion import pose,tree,geometry,ROOT
from mathutils import Vector


def coupling(key):
    """Only allow the pin/strut, guide/spar, guide/slat and rail/carriage
    interfaces. Neither the aerofoil nor its fairing may contact other parts."""
    a,pa,b,pb=key
    if b=='hull':
        if a in ('gear_L','gear_R'):
            return pa=='Upper oleo '+a[-1] and pb=='Trunnion pin'
        if a.startswith('carriage_flap_'):
            return pa=='Flap carriage rail' and pb in ('Carriage sleeve','Sleeve collar')
    if b=='carriage_'+a or a=='carriage_'+b:
        return {pa,pb}=={'Moving flap track fairing tail','Flap carriage rail'}
    if a.startswith('leading_edge_tracks_'):
        side=a[-1]
        for i in range(7):
            if pa==f'Slat guide {side} {i}':
                return (b=='hull' and pb=='Wing torsion box '+side) or b==pb==f'slat_{side}_{i}'
    return False


def check_seams(m):
    # Test long chordwise openings separately from scarfed tip joints.
    # A chordwise ray can pass along an angled joint for ~120 mm while
    # the clearance measured across the very same joint is much smaller.
    from check_fleet94_wings import section
    surfaces={s['id']:s for s in m['surfaces'] if s['part']=='wing'}
    def triangles(rows):
        v,f=geometry(rows)
        return v[f]*(63.10/12)
    t=triangles(m['parts']['wing']+[e for s in surfaces.values() for e in s['e']])
    lower,upper=t[:,:,2].min(1),t[:,:,2].max(1)
    main=[]
    for sign,tag in ((-1,'L'),(1,'R')):
        for y in (4.75,5.85,7.18,8.53,10.33,11.68,13.91,15.06,16.80,
                  17.99,18.97,20.05,21.43,22.15,23.28,24.85,26.41,27.60,28.21):
            station=y*sign
            main.append(section(t[(lower<=station)&(upper>=station)],station)[0])
        panels=[]
        for key in ('flap_'+tag+'_1','aileron_'+tag+'_0'):
            tri=triangles([e for e in surfaces[key]['e'] if e['name'].startswith(key)])
            s=31.55-tri[:,:,0]
            y=sign*tri[:,:,2]
            # Rotate by the measured end-cut angle into the local frame.
            k=.25/(1-.25*(.632-.284*.7-.348))
            length=np.hypot(1,k)
            tri[:,:,0]=(y-k*s)/length
            tri[:,:,2]=(s+k*y)/length
            panels.append(tri)
        # Restrict both intervals to the facing end caps. Further
        # forward the two noses give way to different fixed spars.
        caps=[]
        for p,k in zip(panels,(1,-1)):
            x,z=p[:,:,0]*k,p[:,:,2]
            caps.append(z[x>x.max()-.0007])
        first=max(a.min() for a in caps)
        last=min(a.max() for a in caps)
        assert last-first>1
        both=np.vstack(panels)
        gaps=[section(both,z)[0] for z in np.linspace(first+.02,last-.02,40)]
        print('Bevel',tag,'[mm]',np.round([min(gaps)*1000,max(gaps)*1000],3))
        assert .001<min(gaps)<=max(gaps)<.04
    print('Neutral stations',len(main),'maximum [mm]',round(max(main)*1000,3))
    assert max(main)<.016


def check_structure(m):
    groups=m['parts']
    s={r['id']:r for r in m['surfaces']}
    assert len(s)==len(m['surfaces'])
    # Both stabilizers move with the THS. A selectable part can consist
    # entirely of child meshes. Require a populated part for every anchor.
    assert all(group or any(r['part']==key and r['e'] for r in s.values())
               for key,group in groups.items())
    controls={c['id'] for c in m['controls']}
    assert {'gear','wheels','steer','nose_hatch','crew_door','bulk_door','cargo_aft','fan_cowl','reverse'}<=controls
    assert set(groups)==set(m['anchors'])
    assert len([r for r in s.values() if r.get('rpm')])==2
    rows=[e for g in groups.values() for e in g]+[e for r in s.values() for e in r['e']]
    v,f=geometry(rows)
    assert f.min()>=0 and f.max()<len(v) and np.isfinite(v).all()
    assert (np.linalg.norm(np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]),axis=1)>0).all()
    scale=63.10/12
    assert np.allclose(np.ptp(v,axis=0)*scale,(63.1,18.9,60.3),atol=.012)
    assert abs(v[:,1].min())<1.e-5
    check_seams(m)
    assert (ROOT.parent/m['texture']).is_file()
    for r in s.values():
        assert r['e'] and not r.get('visibleFrom')
        if 'parent' in r:assert list(s).index(r['parent'])<list(s).index(r['id'])
    def placed(key,t):
        row=s[key]
        v=geometry(row['e'])[0]
        mat=pose(s,key,{'gear':t,'nose_hatch':t})
        return (v@mat[:3,:3].T+mat[:3,3])*scale
    assert abs(placed('nose_hatch',1)[:,1].max()-17.18)<.04
    wheels=[n for n in s if n.startswith('wheel_')]
    assert len(wheels)==5 and len([e for e in rows if 'tyre' in e['name']])==10
    for k in wheels:
        samples=[placed(k,t).mean(0) for t in (0,.475,1)]
        # A purely sliding or hidden wheel would fail the arc check.
        assert np.linalg.norm(samples[1]-(samples[0]+samples[2])*.5)>.6
        assert (samples[2][0]-samples[0][0]>2 if k=='wheel_nose' else
                abs(samples[2][2])<abs(samples[0][2])-2.9)
    floor=tree(*geometry([e for e in groups['fuselage'] if e['name'].startswith('Freight floor')]))
    assert not floor.overlap(tree(*geometry(groups['wing']+groups['gear']))),'wing box protrudes into deck'
    print('DIMENSIONS, DECK, HOOD, WHEELS',len(f),'triangles',flush=True)
    return []


def check_rails(s,parts,steps,issues):
    # Check all eight physical load paths independently. Each sliding
    # rail must remain engaged with both its sleeve and its own moving
    # fairing even when the flap is fully extended.
    count=0
    for key in [k for k in s if k.startswith('carriage_flap_')]:
        flap=key[len('carriage_'):]
        tails=[e for e in s[flap]['e'] if e['name'].startswith('Moving flap track fairing tail')]
        assert len(tails)==len(s[key]['e'])
        for e in s[key]['e']:
            rv,rf=geometry([e])
            def closest(items):
                centre=rv[:,2].mean()
                ob=min(items,key=lambda o:abs(geometry([o])[0][:,2].mean()-centre))
                v,f=geometry([ob])
                assert abs(v[:,2].mean()-centre)<.001
                return ob,v,f
            tail,tv,tf=closest(tails)
            _,sv,sf=closest([e for e in parts['wing'] if e['name'].startswith('Carriage sleeve')])
            sleeve=tree(sv,sf)
            for t in np.linspace(0,1,steps+1):
                count+=1
                piston=tree(rv+t*np.array(e['slide']),rf)
                matrix=pose(s,flap,dict(flaps=t))
                pts=(tv+t*np.array(tail['slide']))@matrix[:3,:3].T+matrix[:3,3]
                if not piston.overlap(sleeve) or not piston.overlap(tree(pts,tf)):
                    issues.add(f"Rail {e['name']} unseated at {t:.4f}")
                    break
    print('RAIL COUPLINGS',count,flush=True)
    if count!=8*(steps+1):issues.add('Incomplete track supports')


def check(steps=100,folder=ROOT):
    m=json.loads((folder/'belugaxl.json').read_bytes())
    s={item['id']:item for item in m['surfaces']}
    parts=m['parts']
    def unpack(group):
        v,f=geometry(group)
        lengths=[tuple(map(len,geometry([e]))) for e in group]
        labels=np.repeat([e['name'].split('.')[0] for e in group],[l[1] for l in lengths])
        return v,f,labels,np.cumsum([0]+[l[0] for l in lengths])
    data={k:unpack(r['e']) for k,r in s.items()}
    fix=unpack([e for g in parts.values() for e in g])
    def body(v,f,labels):
        return tree(v,f),v.min(axis=0),v.max(axis=0),labels,v,f
    hull=body(*fix[:3])
    def moved(n,ch,t):
        v,f,labels,offset=data[n]
        r=s[n]
        matrix=pose(s,n,{ch:t})
        if any('slide' in e for e in r['e']):
            v=v.copy()
            for j,e in enumerate(r['e']):
                if 'slide' in e:
                    start=e.get('slideStart',0)
                    amount=np.clip((t-start)/(e.get('slideEnd',1)-start),0,1)
                    v[offset[j]:offset[j+1]]+=amount*np.array(e['slide'])
        return body(v@matrix[:3,:3].T+matrix[:3,3],f,labels)
    contacts={}
    root_limits={}
    def test(n,a,k,b,t):
        if (a[1]>b[2]).any() or (b[1]>a[2]).any():return
        for i,j in a[0].overlap(b[0]):
            key=(n,str(a[3][i]),k,str(b[3][j]))
            if n in ('ths_L','ths_R') and k=='hull' and key[1] in (
                    'Elevator root fairing '+n[-1], 'Horizontal stabilizer '+n[-1]) and key[-1] in (
                    'Pressure shell '+n[-1], 'Main deck barrel '+n[-1]):
                # The lower fuselage triangles extend outboard of the THS
                # root. Measure the actual intersection segment, not the
                # vertices of the triangle containing it.
                from mathutils.geometry import intersect_ray_tri
                first,second=[Vector(v) for v in a[4][a[5][i]]],[Vector(v) for v in b[4][b[5][j]]]
                distances=[]
                for edges,plane in ((first,second),(second,first)):
                    for u,v in zip(edges,edges[1:]+edges[:1]):
                        hit=intersect_ray_tri(*plane,v-u,u)
                        if hit is not None and (hit-u).length<=(v-u).length+.00001:
                            distances.append(abs(hit.z))
                radius=max(distances,default=min(max(abs(v.z) for v in tri) for tri in (first,second)))*63.10/12
                root_limits[key]=max(radius,root_limits.get(key,0.))
            entry=contacts.setdefault(key,[t,t])
            entry[1]=t
    channels={c['id']:c['min'] for c in m['controls']}
    legs=[k for k in s if k.startswith(('gear_','bogie_','wheel_','steer_'))]
    doors=[k for k,r in s.items() if r['channel']=='gear' and k not in legs]
    checked=0
    for ch,mn in channels.items():
        if ch in ('wheels','steer'):continue
        group=([*legs,*doors] if ch=='gear' else [k for k,r in s.items() if r['channel']==ch])
        grid=set(i/steps for i in range(mn*steps,steps+1))
        for n in group:grid.update(t for t,_ in s[n].get('motion',[]))
        for t in sorted(grid):
            meshes={n:moved(n,ch,t) for n in group}
            for idx,n in enumerate(group):
                checked+=1
                test(n,meshes[n],'hull',hull,t)
                for k in group[idx+1:]:
                    if n in legs and k in legs:continue
                    test(n,meshes[n],k,meshes[k],t)
    # Neighbouring sliders are independent in the web viewer. Do not
    # restrict the check to controls on the very same channel.
    for ch,other in (('flaps','ailerons'),('flaps','spoilers'),('slats','fan_cowl'),
                     ('flaps','gear'),('slats','reverse'),('flaps','reverse')):
        group=[k for k,r in s.items() if r['channel']==ch]
        neighbours=[k for k,r in s.items() if r['channel']==other]
        count=max(6,steps//4)
        for end in ([0,.5,1] if channels[other]==0 else [-1,0,1]):
            fixed=[(k,moved(k,other,end)) for k in neighbours]
            for t in np.linspace(0,1,count+1):
                for n in group:
                    checked+=1
                    current=moved(n,ch,t)
                    for k,other_mesh in fixed:
                        test(n,current,k,other_mesh,t)
    issues=set()
    for k,(a,b) in sorted(contacts.items()):
        if k in root_limits:
            print('Root contact, span bound (m)',k,root_limits[k])
            # 1.98 m is where the elevator starts. Only its *aft*
            # fairing has that bound. At the forward edge of the THS the
            # larger cargo barrel still has nearly half its 4.397 m radius
            # (53.30 m fuselage station, scale .492).
            limit=4.397*.492 if k[1].startswith('Horizontal stabilizer') else 1.98
            if root_limits[k] < limit:continue
        if not coupling(k):issues.add(' | '.join(k)+f' at {a:.3f}–{b:.3f}')
    check_rails(s,parts,steps,issues)
    # Test all wheel mesh vertices against the assembled, closed underbody.
    enclosure=fix[0].tolist()
    faces=fix[1].tolist()
    for k in doors:
        v,f,_,_=data[k]
        faces.extend((f+len(enclosure)).tolist())
        enclosure.extend(v.tolist())
    roof=tree(np.array(enclosure),np.array(faces))
    misses=0
    for key in legs:
        matrix=pose(s,key,{'gear':1})
        pts=data[key][0]@matrix[:3,:3].T+matrix[:3,3]
        directions=[v for v in itertools.product((-1,0,1),repeat=3) if any(v)]
        for d in directions+[(.7,-1,-1),(-.7,-1,-1),(.7,-1,1),(-.7,-1,1)]:
            ray=Vector(d)
            missed=sum(roof.ray_cast(Vector(p),ray)[2] is None for p in pts)
            if missed:
                if '--trace' in sys.argv:
                    exposed=[p*63.1/12 for p in pts if roof.ray_cast(Vector(p),ray)[2] is None]
                    print('ray',key,d,np.round(np.array(exposed)[::max(1,len(exposed)//2)],3),flush=True)
                misses+=missed
                issues.add(f'{key} exposed to {d}: {missed}/{len(pts)}')
    print('SWEPT',checked,'CONTACT PAIRS',len(contacts),'MISSED RAYS',misses,flush=True)
    for issue in sorted(issues):print(issue)
    return issues


if __name__=='__main__':
    issues=check(int(sys.argv[sys.argv.index('--')+1]) if '--' in sys.argv else 100)
    check_structure(json.loads((ROOT/'belugaxl.json').read_bytes()))
    if issues:raise RuntimeError(f'{len(issues)} clearance issues')
