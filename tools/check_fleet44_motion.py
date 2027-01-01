"""Second-pass animation checks against the v2 meshes, in background Blender.

Each flight surface, access door, reverser and cowl sweeps against the
fixed airframe. Additional sweeps exercise adjacent controls together.
A ray that escapes the retracted gear is reported separately from a
mesh intersection. This checks the display rig, not aviation tolerances.
"""
import json
import sys
from pathlib import Path
import numpy as np
from mathutils import Matrix, Vector
sys.path.insert(0,str(Path(__file__).resolve().parent))
from check_engine_access import tree, geometry, ROOT
from fleet44 import TYPES


def pose(surfaces, key, values):
    s=surfaces[key]
    t=values.get(s['channel'],0)
    if 'pitchBias' in s:
        from pitch_trim import mix
        t=mix(s,t,values.get('trim',0))
    if s.get('motion'):
        t=np.interp(t,*zip(*s['motion']))
    elif s.get('start'):
        t=np.clip((t-s['start'])/(1-s['start']),0,1)
    if 'rollTravel' in s:
        table=s['rollTravel']['up' if t>0 else 'down']
        t*=np.interp(values.get('flaps',0),*zip(*table))
    m=np.eye(4)
    m[:3,:3]=Matrix.Rotation(s['angle']*t,3,Vector(s['ax']))
    if 'payout' in s:m[1,1]=1+s['payout']*t
    if 'springX' in s:m[0,0]=1+s['springX']*t
    p=np.array(s['pv'])
    # A translating blocker follows the sleeve even when its rotation is delayed.
    travel=values.get(s['channel'],0) if s.get('linearTravel') else t
    m[:3,3]=p-m[:3,:3]@p+travel*np.array(s.get('travel',(0,0,0)))
    if 'tether' in s:
        a,b,length=s['tether']
        source=pose(surfaces,a,values)
        target=pose(surfaces,b,values) if b else np.eye(4)
        begin=source[:3,:3]@p+source[:3,3]
        end=target[:3,:3]@np.asarray(s.get('fixedEnd',p+[length,0,0]))+target[:3,3]
        direction=Vector(end-begin)
        if s.get('rigidAt')=='end':
            begin=end-np.asarray(direction.normalized())*length
        m[:3,:3]=Vector((1,0,0)).rotation_difference(direction).to_matrix()
        if not s.get('rigidAt'):
            m[:3,0]*=direction.length/length
        m[:3,3]=begin-m[:3,:3]@p
    if s.get('slide') and 'parent' in s:
        parent=surfaces[s['parent']]
        start=s.get('slideStart',0)
        amt=np.clip((values.get(parent['channel'],0)-start)/(s.get('slideEnd',1)-start),0,1)
        m[:3,3]+=np.asarray(s['slide'])*amt
    return pose(surfaces,s['parent'],values)@m if 'parent' in s else m


def attachment_issues(parts):
    """Check the fixed load paths too. A wing-mounted nacelle or T-tail
    need not intersect the fuselage, but must contact its supporting part."""
    def group(name,prefix=''):
        group=[e for e in parts[name] if e['name'].startswith(prefix)]
        return tree(*geometry(group)) if group else None
    body=group('fuselage','Pressure shell')
    wing=group('wing')
    engine=group('engine')
    tail=group('hstab')
    fin=group('vstab')
    glazing=group('fuselage','Cabin glazing')
    issues=set()
    if not body.overlap(wing):issues.add('wing detached')
    if not (body.overlap(engine) or wing.overlap(engine)):issues.add('engine detached')
    if not (body.overlap(tail) or body.overlap(fin)):issues.add('empennage detached')
    if not tail.overlap(fin) and not (tail.overlap(body) and fin.overlap(body)):
        issues.add('tail or fin detached')
    if glazing and glazing.overlap(group('windshield')):issues.add('cabin / windshield')
    return issues


def check(k,folder=ROOT,steps=100):
    if k in ('an24','an26','an30','an32','an132'):
        from check_an24_an26_motion import check as check_twin
        return check_twin(k,steps,folder)
    if k in ('an10','an12'):
        from check_an10_an12_motion import check as check_four
        return check_four(k,steps,folder)
    if k in ('an71','an72','an74'):
        from check_an72 import check_site
        return check_site(steps,folder,k)
    if k in ('an148','an158'):
        from check_an148 import check as test_jet
        return test_jet(steps,folder,k)
    if k in ('p2012','p2012stol'):
        from check_traveller import check as traveller
        return traveller(steps,folder,k)
    if k in ('c929','c939'):
        from check_comac_studies import check as study
        return study(steps,folder,k)
    if k=='extrang':
        from check_extrang import check as extra
        return extra(steps,folder,k)
    if k in ('xcub','carboncub'):
        from check_cubpair import check as cubpair
        return cubpair(steps,folder,k)
    if k=='c408':
        from check_courier import check as courier
        return courier(steps,folder)
    if k=='dhc6-400':
        from check_otter import check as otter
        return otter(steps,folder)
    if k=='an38':
        from check_an38 import check as check38
        return check38(steps,folder)
    if k=='an28':
        from check_an28 import check as cash
        return cash(steps,folder)
    if k=='an14':
        from check_an14 import check as bee
        return bee(steps,folder)
    if k=='an2':
        from check_an2 import check as biplane
        return biplane(steps,folder)
    if k=='an178':
        from check_an178 import check as freight
        return freight(steps,folder)
    if k=='an140':
        from check_an140 import check_site
        return check_site(steps,folder)
    if k=='an124':
        from check_an124_motion import check as an124
        return an124(steps,folder)
    if k=='an70':
        from check_an70_motion import check as an70
        return an70(steps,folder)
    if k=='an22':
        from check_an22_motion import check as an22
        return an22(steps,folder)
    if k=='an8':
        from check_an8_motion import check as an8
        return an8(steps,folder)
    if k=='icona5':
        from check_icona5_motion import check as icon
        return icon(steps,folder)
    if k=='p2006t':
        from check_p2006t_motion import check as check_ng
        return check_ng(steps,folder)
    if k in ('da42','da62'):
        from check_diamond_motion import check as diamond
        return diamond(k,steps,folder)
    if k in ('kingair260','kingair360','kingair360er'):
        from check_kingair_motion import check as check_kingair
        return check_kingair(k,steps,folder)
    if k=='seminole':
        from check_seminole_motion import check as check_pa44
        return check_pa44(steps,folder)
    if k=='baron':
        from check_baron_motion import check as check_g58
        return check_g58(steps,folder)
    if k=='acj220':
        from check_acj220_motion import check as check_aj
        return check_aj(steps,folder)
    if k=='visionjet':
        from check_visionjet_motion import check as check_sf
        return check_sf(steps,folder)
    if k=='l410ng':
        from check_l410ng_motion import check as check_ng
        return check_ng(steps,folder)
    if k=='belugaxl':
        from check_belugaxl_motion import check as check_xl
        return check_xl(steps,folder)
    model=json.loads((folder/(k+'.json')).read_bytes())
    s={r['id']:r for r in model['surfaces']}
    vertices={n:geometry(r['e']) for n,r in s.items()}
    fixed=[e for g in model['parts'].values() for e in g]
    V,F=geometry(fixed)
    skin=tree(V,F)
    hits=attachment_issues(model['parts'])
    def coords(key,values):
        p,f=vertices[key]
        m=pose(s,key,values)
        return p@m[:3,:3].T+m[:3,3],f
    def fixed_names(entries):
        return np.repeat([e['name'].split('.')[0] for e in entries],[len(geometry([e])[1]) for e in entries])
    # Pressure hull vs secondary windows in both the fixed and hinged skin.
    for parts in [fixed,s['cabin']['e']]:
        body=[e for e in parts if e['name'].startswith('Pressure shell')]
        shell=tree(*geometry(body))
        for e in parts:
            if e['name'].startswith(('Cabin glazing','Door light','Windshield','Navigator glazing')):
                if shell.overlap(tree(*geometry([e]))):
                    hits.add(e['name']+' / body')
    channels={c['id']:c['min'] for c in model['controls']}
    checked=0
    labels=None
    for key,r in s.items():
        ch=r['channel']
        if ch in ('wheels','gear','pitch',None) or key.startswith('beta_'):
            continue
        # One percent slider steps, including negative deflection where present.
        for i in range(channels[ch]*steps,steps+1):
            pts,faces=coords(key,{ch:i/steps})
            contact=tree(pts,faces).overlap(skin)
            checked+=1
            if contact:
                if labels is None:labels=fixed_names(fixed)
                hits.add(f"{key} / {','.join(sorted(set(labels[j] for _,j in contact)))} at {i/steps:.3f}")
                break
    # Broad-phase swept boxes before constructing trees for the two-control grid.
    samples={}
    def positions(n):
        if n not in samples:
            c=s[n]['channel']
            if c=='wheels' and 'gear' in channels:c='gear'
            ts=np.linspace(channels[c],1,11 if channels[c] else 7)
            samples[n]=[(t,coords(n,{c:t})) for t in ts]
        return samples[n]
    def overlap(a,b):
        return not (np.any(a[0]>b[1]) or np.any(b[0]>a[1]))
    def bounds(v):return v.min(0),v.max(0)
    boxes={}
    def swept(n):
        if n not in boxes:boxes[n]=bounds(np.vstack([p for _,(p,_) in positions(n)]))
        return boxes[n]
    def pair(a,b):
        if not overlap(swept(a),swept(b)):return
        for va,(pa,fa) in positions(a):
            ta=None
            for vb,(pb,fb) in positions(b):
                if s[a]['channel']==s[b]['channel'] and va!=vb:continue
                if not overlap(bounds(pa),bounds(pb)):continue
                if ta is None:ta=tree(pa,fa)
                if ta.overlap(tree(pb,fb)):
                    hits.add(f'{a} / {b} at {va:.2f},{vb:.2f}')
                    return
    candidates=[n for n,r in s.items() if r['channel'] not in (None,'pitch') and not n.startswith('beta_')]
    for i,a in enumerate(candidates):
        for b in candidates[i+1:]:
            gear={'gear','wheels'}
            if s[a]['channel'] in gear and s[b]['channel'] in gear:continue
            pair(a,b)
    if 'gear_L' in s:
        # Cast from both sides of each stowed wheel, fork and sleeve.
        # Rebuild the shell in its closed pose, with the gear itself removed.
        visible=[(V,F)]
        retract=('gear_','wheel_','bogie_','oleo_')
        for n in s:
            if not n.startswith(retract):visible.append(coords(n,{'gear':1}))
        faces=[]
        offset=0
        for v,f in visible:
            faces.append(f+offset)
            offset+=len(v)
        envelope=tree(np.vstack([v for v,_ in visible]),np.vstack(faces))
        for key in s:
            if not key.startswith(retract):continue
            pts,_=coords(key,{'gear':1})
            for j,ray in enumerate(((0,-1,0),(0,1,0),(0,0,-1),(0,0,1),(1,0,0),(-1,0,0),(.7,-1,-1),(-.7,-1,-1),(.7,-1,1),(-.7,-1,1))):
                missed=sum(envelope.ray_cast(Vector(p),Vector(ray))[2] is None for p in pts)
                if missed:
                    hits.add(f'{key} ray {j} {missed}/{len(pts)}')
    print('SWEEP',k,checked,'PASS' if not hits else ' | '.join(sorted(hits)),flush=True)
    return hits


if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    failed=[k for k in args or TYPES if check(k)]
    if failed:raise RuntimeError(failed)
