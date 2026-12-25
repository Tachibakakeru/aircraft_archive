"""Run in Blender with -- followed by model IDs. Tests exported v2 meshes."""
from pathlib import Path
import sys,json,struct,math
import numpy as np
from mathutils import Matrix,Vector
sys.path.insert(0,str(Path(__file__).resolve().parent))
from check_engine_access import tree,geometry,ROOT
from rotorcraft_specs import TYPES
from light_specs import LINES
from build_bizjets import JETS

def inspect(id):
    m=json.loads((ROOT/(id+'.json')).read_bytes())
    rig={s['id']:s for s in m['surfaces']}
    assert len(rig)==len(m['surfaces'])
    assert set(s['channel'] for s in rig.values() if not s.get('rpm'))=={v['id'] for v in m['controls']}
    parts=m['parts']
    tests=[]
    issues=set()
    all_entries=[e for items in parts.values() for e in items]+[e for s in rig.values() for e in s['e']]
    v,f=geometry(all_entries)
    assert np.isfinite(v).all() and f.min()>=0 and f.max()<len(v)
    assert abs(v[:,1].min())<.012,(id,'ground',v[:,1].min())
    assert len(f)<230000,(id,'budget',len(f))
    def group(*channels):
        return [s for s in rig.values() if s['channel'] in channels]
    def make(entries):
        return tree(*geometry(entries))
    def pack(nodes):
        return [e for s in nodes for e in s['e']]
    def transform(s,value):
        frames=s.get('motion')
        t=float(np.interp(value,*zip(*frames))) if frames else value
        p=np.array(s['pv'])
        mat=np.eye(4)
        mat[:3,:3]=np.array(Matrix.Rotation(t*s['angle'],3,Vector(s['ax'])))
        mat[:3,3]=p-mat[:3,:3]@p+np.array(s.get('travel',[0,0,0]))*t
        if s.get('parent'):
            return transform(rig[s['parent']],value)@mat
        return mat
    def dynamic(s,value,raw):
        vv,ff=raw
        mat=transform(s,value)
        return tree(vv@mat[:3,:3].T+mat[:3,3],ff)
    def test(label,nodes,others,signed=False):
        if not nodes or not others:return
        raw=[geometry(s['e']) for s in nodes]
        other=make(others)
        tests.append(label)
        for v in np.linspace(-1 if signed else 0,1,101):
            if any(dynamic(s,v,r).overlap(other) for s,r in zip(nodes,raw)):
                issues.add((label,round(float(v),3)))
                break
    if id in TYPES:
        spec=TYPES[id]
        main,tail=group('collective'),group('yaw')
        assert len(main)==spec.blades and len(tail)==abs(spec.tail_blades)
        # Rotation through a full turn at min, neutral and max pitch, 2 degree steps.
        for groupname,blades,hub,static in [
            ('main',main,'mainshaft',['engine','vstab','hstab','fuselage','windshield']),
            ('tail',tail,'tailshaft',['fuselage','vstab','hstab'])]:
            fixed=make([e for part in static for e in parts[part]])
            blade=blades[0]
            raw=geometry(blade['e'])
            node=rig[hub]
            assert node['rpm']
            node['angle']=math.tau
            for pitch in (0,-1,1) if groupname=='tail' else (0,1):
                local={**blade,'parent':None}
                vv,ff=raw
                mat=transform(local,pitch)
                angled=(vv@mat[:3,:3].T+mat[:3,3],ff)
                for n in range(180):
                    if dynamic(node,n/180,angled).overlap(fixed):
                        issues.add((groupname,n*2))
                        break
            node['angle']=0
        test('crew-step',group('crew_door'),parts['gear'])
        test('cabin-step',group('cabin_doors','cargo_aft'),parts['gear'])
        test('crew-cabin',group('crew_door'),pack(group('cabin_doors','cargo_aft')))
        test('cabin-crew',group('cabin_doors','cargo_aft'),pack(group('crew_door')))
        test('crew-screen',group('crew_door'),parts['windshield'])
        # Compare the moving wheel and door in the same frame (including
        # parent translation), not the stowed door against a parked wheel.
        bays=[(node,geometry(node['e'])) for node in group('gear') if 'bay' in node['id']]
        if bays:
            shell=make(parts['gear']+parts['cockpit'])
            for node in group('gear','wheels'):
                if 'bay' in node['id']:continue
                raw=geometry(node['e'])
                for n in range(101):
                    if dynamic(node,n/100,raw).overlap(shell):
                        issues.add((node['id']+'-well',n))
                        break
        for wheel in group('wheels'):
            raw=geometry(wheel['e'])
            for n in range(101):
                v=n/100
                wheel_at=dynamic(wheel,v,raw)
                if any(wheel_at.overlap(dynamic(node,v,data)) for node,data in bays
                       if node['id'].startswith(wheel['parent']+'bay')):
                    issues.add((wheel['id']+'-bay',v))
                    break
    if id in ('da50','m700','tbm910','tbm960','denali','pc12pro'):
        # Use the per-channel pose so caster, wheel spin and gear extension
        # are independent. The older single-value transform cannot do this.
        from check_tourers import Rig,diamond_metrics,turbine_metrics,mating
        from da50_frame import DA50
        r=Rig(m)
        if id=='da50':diamond_metrics(r,DA50.__new__(DA50),m['meta']['overall']/12)
        else:turbine_metrics(id,r,m['meta']['overall']/12)
        for t in np.linspace(0,1,101):
            r.sample(dict(gear=t),'gear',t,[k for k in r.s if r.follows(k,'gear')])
        assert not r.report(mating)
    elif id in JETS:
        from check_bizjets import Rig,metrics,mating
        r=Rig(m)
        metrics(id,r,m)
        for t in np.linspace(0,1,101):
            r.sample(dict(gear=t),'gear',t,r.dependencies['gear'])
        assert not r.report(mating)
    elif id in LINES:
        # The viewer centres the steering linkage before retraction.
        rig['steer']['angle']=0
        assert {s['id'] for s in group('wheels')}=={'wheel_N','wheel_L','wheel_R'}
        # A door can pass every intersection test while floating below the
        # wing. Check both outer hinge axes against the fixed bay surround.
        from light_specs import TYPES as fixed_wing
        rim = make(parts['gear'])
        for side in ('L','R'):
            pivot = Vector(rig['outer_shield_'+side]['pv'])
            gap = rim.find_nearest(pivot)[3]*fixed_wing[id].gear[-1]/m['meta']['wheelRadius']
            assert gap < .012, (id,side,'unsupported door hinge',gap)
        for node in group('wheels'):
            # Translation and rotation come from the v2 hierarchy. Include
            # the actual well, not just the animated door object.
            keys=('cockpit','fuselage','engine','gear') if node['id']=='wheel_N' else (
                'wing','fuselage','gear')
            shell=make([e for key in keys for e in parts[key]])
            raw=geometry(node['e'])
            for n in range(101):
                v=n/100
                if dynamic(node,v,raw).overlap(shell):
                    issues.add((node['id']+'-skin',n))
                    break
    if m['meta'].get('sailplane'):
        for label,channel,keys in [('main-tyre','gear',('wheel','strut')),('motor','mast',('mast','prop'))]:
            if keys[0] not in rig or not group(channel):continue
            nodes=[rig[k] for k in keys]
            hull=make(parts['fuselage'])
            raw=[geometry(s['e']) for s in nodes]
            leaves=[(s,geometry(s['e'])) for s in group(channel) if '_bay' in s['id']]
            for u in range(101):
                v=u/100
                others=[dynamic(s,v,r) for s,r in leaves]
                for node,r in zip(nodes,raw):
                    tree0=dynamic(node,v,r)
                    if tree0.overlap(hull):
                        issues.add((label+'-skin',u))
                        if '--detail' in sys.argv:
                            for e in parts['fuselage']:
                                hit=tree0.overlap(make([e]))
                                if hit:print(node['id'],e.get('name'), geometry([e])[0][geometry([e])[1][hit[0][1]]].mean(axis=0))
                    if any(tree0.overlap(other) for other in others):issues.add((label+'-lid',u))
                if issues:break
        test('canopy-wing',group('canopy'),parts['wing'])
        # The trainer has interlocking hinge pins. check_glider inspects
        # pin contacts by pair. Keep the blade itself tested against them.
        rudder=group('rudder')
        if id=='ask21b':
            rudder=[dict(r,e=[e for e in r['e'] if e['name'].split('.')[0]!='Rudder link']) for r in rudder]
        test('rudder-fin',rudder,parts['vstab']+parts['fuselage'],True)
        test('aileron-wing',group('ailerons'),parts['wing'],True)
        test('flap-wing',group('flaps'),parts['wing'])
        test('elevator-stabilizer',group('elevators'),parts['hstab'],True)
        test('rudder-elevator',group('rudder'),pack(group('elevators')),True)
        test('spoilers',group('spoilers'),parts['wing'])
        test('aileron-flap',group('ailerons'),pack(group('flaps')),True)
    if '--glb' in sys.argv:
        raw=(ROOT/'glb'/(id+'.glb')).read_bytes()
        magic,ver,size,n,typ=struct.unpack('<4sIII4s',raw[:20])
        assert (magic,ver,size,typ)==(b'glTF',2,len(raw),b'JSON')
        g=json.loads(raw[20:20+n])
        animated={g['nodes'][ch['target']['node']]['name'] for anim in g['animations'] for ch in anim['channels']}
        assert set(rig)<=animated, (id,set(rig)-animated)
    print(id,len(f),'tris',len(rig),'nodes',sorted(issues) or 'clear',flush=True)
    return not issues
failed=[]
for id in sys.argv[sys.argv.index('--')+1:]:
    if not id.startswith('--'):
        if not inspect(id): failed.append(id)
assert not failed,failed
