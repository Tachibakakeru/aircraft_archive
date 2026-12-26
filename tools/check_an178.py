"""An-178 UR-EXP. Independent export, retraction and loading checks."""
import sys,json
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
import an178_gear as g
from check_transport_motion import Rig,ROOT,pose,geometry,tree
from check_an148 import contact as regional_contact
S=g.L/12
def contact(k,p,b,t):
    if regional_contact(k,p,b,t):return True
    if k=='cargo_ramp' and p=='Lift clevis' and b.startswith('rod_gate') and t in ('Rod end','Chrome shaft'):return True
    if k.startswith('jack_gate') and p in ('Jack eye','Hydraulic barrel') and (b,t)==('hull','Anchor'):return True
    if k.startswith('guard_') and b=='hull' and t=='Main trunnion' and p in ('Shield stay','Guard clevis'):return True
    if k.startswith('gear_'):
        tag=k[5:]
        if b=='link_'+tag and (p,t) in {('Link pin','Hub bearing'),('Link pin','Swing arm'),('Main upright','Hub bearing')}:return True
        if (p,b,t)==('Rear brace','hull','Main trunnion'):return True
        if p=='Shock eye' and b=='jack_oleo'+tag and t in ('Jack eye','Hydraulic barrel','Jack gland'):return True
    if k.startswith('link_') and b=='rod_oleo'+k[5:] and p=='Shock lug' and t in ('Rod end','Chrome shaft'):return True
    return False

def wheels(rig,m,steps):
    wheelkeys=[k for k in rig.s if k.startswith("wheel_")]
    assert len(wheelkeys)==5
    worst=0
    for k in wheelkeys:
        v,f,n=rig.at(k,{})
        front=k=='wheel_N'
        tyres=[e for e in rig.s[k]['e'] if 'tyre' in e['name']]
        assert len(tyres)==(2 if front else 1)
        for e in tyres:
            size=(.589,.589,.183) if front else (1.12,1.12,.45)
            assert np.allclose(np.ptp(geometry([e])[0]*S,axis=0),size,atol=.0001)
        pivot=np.array(m['meta']['kneelPivot'])*S
        for value in np.linspace(0,1,max(201,steps+1)):
            ang=-g.ANGLE*np.interp(value,*zip(*m['meta']['tilt']))
            q=pose(rig.s,k,dict(loading=value))@np.r_[rig.s[k]['pv'],1]
            dx,dz,_=q[:3]*S-pivot
            z=dx*np.sin(ang)+dz*np.cos(ang)+pivot[1]
            worst=max(worst,abs(z-(g.NR if front else g.MR)))
        pts=rig.at(k,dict(gear=1))[0]*S
        if front:assert abs(pts[:,2]).max()<g.shared.NW
        else:
            assert pts[:,1].min()>g.BOTTOM and pts[:,1].max()<g.ROOF
            assert abs(pts[:,2]).min()>g.IN
            assert np.hypot(pts[:,0]-g.X(g.AXLES[int(k[-1])]),abs(pts[:,2])-g.CY).max()<.582
    print('Kneeling: max axle height minus tyre radius (mm)',1000*worst,flush=True)
    assert worst<.0006

def check_structure(m):
    from check_transport_motion import bound,decode
    ss=m['surfaces']
    assert len(set(x['id'] for x in ss))==len(ss)==145
    seen=set()
    for s in ss:
        assert 'parent' not in s or s['parent'] in seen
        seq=s.get('motion',[])
        assert all(a[0]<b[0] for a,b in zip(seq,seq[1:]))
        seen.add(s['id'])
    channels={s['channel'] for s in ss if 'rpm' not in s}
    if any('pitchBias' in s for s in ss):
        assert m['meta']['pitchTrim']
        channels.add('trim')
    assert channels=={x['id'] for x in m['controls']}
    issues=set()
    parts=m['parts']
    assert set(parts)==set(m['anchors'])
    static=sum(parts.values(),[])
    entries=static+sum((x['e'] for x in ss),[])
    v,f=geometry(entries)
    dim=np.ptp(v,axis=0)*S
    print('AN178',len(entries),'meshes',len(ss),'joints',len(f),'triangles',dim,flush=True)
    assert np.allclose(dim,(32.23,9.57,30.57),atol=.001)
    assert np.isfinite(v).all() and f.min()>=0 and f.max()<len(v)
    a,b,c=v[f.T]
    collapsed=np.linalg.norm(np.cross(b-a,c-a),axis=1)==0
    if collapsed.any():issues.add(f'{collapsed.sum()} collapsed faces')
    names=[e['name'].split('.')[0] for e in entries]
    for name,n in [('Windscreen',6),('Porthole',5),('Slat',6),('Fan edge',2),('Blocker door',24),
                   ('Fixed track fairing',8),('Mobile track fairing',8),('Interceptor',10),
                   ('Slip runner',2),('Double slot main',4)]:
        assert names.count(name)==n,(name,names.count(name))
    bodies={k:tree(*geometry(group)) for k,group in parts.items()}
    for x,y in [('engine','wing'),('wing','fuselage'),('hstab','vstab'),('vstab','fuselage'),
                ('gear','fuselage'),('cockpit','fuselage')]:
        if not bodies[x].overlap(bodies[y]):issues.add(x+' detached from '+y)
    def pieces(names):
        return bound(*decode([e for e in static if e['name'].split('.')[0] in names])[:3])
    a=pieces({'Seat pan','Seat back','Head cover','Mount','Radio rack','Seat base','Avionics','Threshold','Flight deck bulkhead',
              'Forward partition','Cabin walls','Quilt rib','Ceiling lamp','Overhead track','Conduit','Cargo deck','Tie rod'})
    b=pieces({'Cargo shell','Crown','Sill cowl','Quarter pillar','Windscreen','Deck arch','Door jamb','Chin','Lower lobe',
              'Belly fairing','Well ceiling','Nose ceiling','Door spindle','Pod shoulder','Tail cheeks'})
    issues.update(str(a[3][i])+' / '+str(b[3][j]) for i,j in a[0].overlap(b[0]))
    return issues

def ramp(r,m):
    pivot=np.array(m['meta']['kneelPivot'])*S
    low=9
    for v in np.linspace(0,1,201):
        angle=-g.ANGLE*np.interp(v,*zip(*m['meta']['tilt']))
        for k in ['cargo_ramp','runners','cargo_lid']:
            xyz=r.at(k,dict(loading=v))[0]*S-pivot
            z=xyz[:,1]*np.cos(angle)+xyz[:,0]*np.sin(angle)+pivot[1]
            low=min(low,z.min())
    print('Ramp clearance mm',1000*low,flush=True)
    assert .001<low<.005,low

def imported_timing(scene,m,source=False):
    import check_an140 as flight
    flight.imported_timing(scene,m['surfaces'],source,scale=S,jet=True,loading=m['meta'])

def check(steps,folder):
    m=json.loads((folder/'an178.json').read_bytes())
    issues=check_structure(m)
    print('Structure',issues,flush=True)
    r=Rig(m)
    if '--test' in sys.argv:
        todo=sys.argv[sys.argv.index('--test')+1].split(',')
        r.channels={k:v for k,v in r.channels.items() if k in todo}
        assert r.channels
    if '--quick' not in sys.argv:
        r.sweep(steps)
        if '--test' not in sys.argv:
            from check_an148 import combined
            combined(r,steps,S,0,transport=True)
    errors=r.report(contact)|issues
    if errors:print(*sorted(errors),sep='\n',flush=True)
    wheels(r,m,steps)
    ramp(r,m)
    if '--source' in sys.argv:
        g.bpy.ops.wm.open_mainfile(filepath=str(folder/'blender/an178.blend'))
        imported_timing(g.bpy.context.scene,m,True)
    return errors

if __name__=='__main__':
    folder=ROOT if '--site' in sys.argv else g.QA/'models'
    failed=check(int(sys.argv[sys.argv.index('--')+1]),folder)
    assert not failed,len(failed)
