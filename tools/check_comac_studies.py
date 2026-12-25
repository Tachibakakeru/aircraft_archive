"""Sweep reconstructed C929/C939 concept geometry, not production kinematics."""
from pathlib import Path
import sys,json
sys.path.insert(0,str(Path(__file__).resolve().parent))
from check_transport_motion import *
from build_comac_studies import QA,TYPES,bpy

def mating(k,a,b,t):
    if b==k+'_arm' and a.startswith('Door skin '):return True
    if k.startswith('trim_') and a.startswith('Tailplane ') and b=='hull' and t in ('Pressure shell','Fin'):return True
    if k.startswith('leading_edge_tracks_') and a.startswith('Slat guide '):
        return t in ('Wing torsion box '+k[-1],'Droop web '+k[-1]) or t=='slat_'+k[-1]+'_'+a.split()[-1]
    if a=='Moving flap track fairing tail' and t=='Flap carriage rail':return True
    if k.startswith('gear_') and b=='hull' and t=='Main trunnion '+k[-1] and a.startswith(('Upper oleo ','Yoke ','Oleo collar ')):return True
    if k=='gear_nose' and b=='hull' and t=='Nose trunnion':return a in ('Nose yoke','Upper oleo nose')
    # Rigid hub on its axle, truck bearing on the piston, nested nose oleo.
    if k.startswith('bogie_') and b=='gear_'+k[-1] and t.startswith('Piston'):return a.startswith(('Truck beam','Axle'))
    if b.startswith('wheel_') and a.startswith('Axle') and (t.endswith(' hub') or t in ('Axle cap','Flange')):
        return (k=='steer_nose' and b=='wheel_nose') or (k.startswith('bogie_') and b[6]==k[-1])
    return k=='gear_nose' and a=='Upper oleo nose' and b=='steer_nose' and t=='Piston nose'

def check_structure(m):
    id=m['meta']['model']
    assert m['meta']['concept']
    s={r['id']:r for r in m['surfaces']}
    for side in ('L','R','nose'):
        g=s['gear_'+side]
        assert abs(g['angle'])>=1.57 and 'travel' not in g
    assert sum(k.startswith('wheel_') for k in s)==(7 if id=='c939' else 5)
    data=list(m['parts'].values())+[r['e'] for r in s.values()]
    entries=sum(data,[])
    verts,faces=geometry(entries)
    length,width,height=TYPES[id].size
    scale=length/12
    assert np.allclose(np.ptp(verts,axis=0)*scale,(length,height,width),atol=.001)
    assert abs(verts[:,1].min())<.00001
    assert set(m['parts'])==set(m['anchors'])
    assert len(m['surfaces'])==len(s)
    assert np.isfinite(verts).all() and faces.min()>=0 and faces.max()<len(verts)
    a,b,c=verts[faces.T]
    assert np.all(np.linalg.norm(np.cross(b-a,c-a),axis=1)>0)
    for prefix,num in [('Fixed flap track fairing',8),('Moving flap track fairing tail',8),
                       ('Travel bracket',16),('Cone stripe',2),('Front light pane',2)]:
        assert sum(e['name'].startswith(prefix) for e in entries)==num,prefix
    for row in s.values():
        assert row['e'] and ('parent' not in row or row['parent'] in s)
        if row['channel']=='wheels':
            tyres=[e for e in row['e'] if 'tyre' in e['name']]
            assert len(tyres)==2
            for e in tyres:assert abs(geometry([e])[0][:,1].min())<1.e-5
    print(id,len(entries),'meshes',len(faces),'tris',len(s),'hinges',flush=True)
    return set()

def combined(r,steps):
    wings=[k for k,p in r.s.items() if p['part']=='wing']
    access=[k for k,p in r.s.items() if p['part']=='fuselage']
    tails=[k for k,p in r.s.items() if p['part'] in ('vstab','hstab')]
    for t in np.linspace(0,1,steps+1):
        u=2*t-1
        r.sample(dict(flaps=t,slats=t,spoilers=t,ailerons=u),'extension',t,wings)
        r.sample(dict(flaps=1-t,slats=1,spoilers=t,ailerons=-u),'retraction',t,wings)
        r.sample(dict(cargo_aft=t,cargo_fwd=t,cabin_doors=t),'doors',t,access)
        for sign in (-1,1):
            r.sample(dict(elevators=u,rudder=u*sign,trim=sign),'tail',t,tails)
    state={'gear':1}
    solid=r.enclosure([k for k,p in r.s.items() if p['channel']=='gear' and 'door' in k or k.startswith('bay_flank')],state)
    for k,p in r.s.items():
        if p['channel']!='wheels':continue
        ext=r.at(k,state)[0]
        assert ext[:,1].min()>.29
        escaped=r.exposed(k,solid,state,[(0,-1,0),(0,0,-1),(0,0,1),(0,1,0),(-1,0,0),(1,0,0)])
        print(k,'rays escaping',escaped,'/',len(ext),flush=True)
        assert not any(escaped),(k,escaped)

def imported_timing(scene,m,source=False):
    from check_an28 import imported_timing as compare
    compare(scene,m,source,TYPES[m['meta']['model']].size[0]/12,belly_slide=True,widebody=True)

def check(steps,folder,id):
    m=json.loads((folder/(id+'.json')).read_bytes())
    rig=Rig(m)
    if '--test' in sys.argv:
        channels=sys.argv[sys.argv.index('--test')+1].split(',')
        rig.channels={k:v for k,v in rig.channels.items() if k in channels}
        assert rig.channels
    issues=check_structure(m)
    if '--engine' in sys.argv:
        import check_engine_access as ca
        assert ca.inspect(folder/(id+'.json'),m)==4 and not ca.errors
    if steps:
        rig.sweep(steps)
        if "--test" not in sys.argv:combined(rig,steps)
    issues.update(rig.report(mating))
    if issues:print(*sorted(issues),sep='\n',flush=True)
    if '--source' in sys.argv:
        bpy.ops.wm.open_mainfile(filepath=str(folder/'blender'/(id+'.blend')))
        imported_timing(bpy.context.scene,m,True)
    return issues

if __name__=='__main__':
    ids=[id for id in sys.argv if id in ('c929','c939')]
    issues=set()
    for key in ids or ['c929','c939']:
        print(key,flush=True)
        issues.update(check(int(sys.argv[sys.argv.index('--')+1]),ROOT if '--site' in sys.argv else QA/'models',key))
    assert not issues,len(issues)
