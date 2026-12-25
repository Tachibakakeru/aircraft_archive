"""Blender -b -P tools/check_fleet44.py [-- id ...] / released geometry, not source curves."""
from pathlib import Path
import sys,math,json
import numpy as np
from mathutils import Matrix,Vector
sys.path.insert(0,str(Path(__file__).resolve().parent))
from check_engine_access import tree, geometry, ROOT
from fleet44 import TYPES

def check(id):
    model=json.loads((ROOT/f'{id}.json').read_bytes())
    if id in ('an24','an26','an30','an32','an132'):
        from check_an24_an26_motion import check_structure
        return check_structure(id,model)
    if id in ('an10','an12'):
        from check_an10_an12_motion import check_structure
        return check_structure(id,model)
    if id in ('an71','an72','an74'):
        from check_an72 import check_structure
        return check_structure(model)
    if id in ('an148','an158'):
        from check_an148 import check_structure
        return check_structure(model,id)
    if id in ('p2012','p2012stol'):
        from check_traveller import check_structure
        return check_structure(model,id=='p2012stol')
    if id in ('c929','c939'):
        from check_comac_studies import check_structure
        return check_structure(model)
    if id=='extrang':
        from check_extrang import check_structure
        return check_structure(model)
    if id in ('xcub','carboncub'):
        from check_cubpair import check_structure
        return check_structure(model,id=='carboncub')
    if id=='c408':
        from check_courier import check_structure
        return check_structure(model)
    if id=='dhc6-400':
        from check_otter import check_structure
        return check_structure(model)
    if id=='an38':
        from check_an38 import check_structure
        return check_structure(model)
    if id=='an28':
        from check_an28 import check_structure
        return check_structure(model)
    if id=='an14':
        from check_an14 import check_structure
        return check_structure(model)
    if id=='an2':
        from check_an2 import check_structure
        return check_structure(model)
    if id=='an178':
        from check_an178 import check_structure
        return check_structure(model)
    if id=='an140':
        from check_an140 import check_structure
        return check_structure(model)
    if id=='an124':
        from check_an124_motion import check_structure
        return check_structure(model)
    if id=='an70':
        from check_an70_motion import check_structure
        return check_structure(model)
    if id=='an22':
        from check_an22_motion import check_structure
        return check_structure(model)
    if id=='an8':
        from check_an8_motion import check_structure
        return check_structure(model)
    if id=='icona5':
        from check_icona5_motion import check_structure
        return check_structure(model)
    if id=='p2006t':
        from check_p2006t_motion import check_structure
        return check_structure(model)
    if id in ('da42','da62'):
        from check_diamond_motion import check_structure
        return check_structure(model)
    if id in ('kingair260','kingair360','kingair360er'):
        from check_kingair_motion import check_structure
        return check_structure(model)
    if id=='seminole':
        from check_seminole_motion import check_structure
        return check_structure(model)
    if id=='baron':
        from check_baron_motion import check_structure
        return check_structure(model)
    if id=='acj220':
        from check_acj220_motion import check_structure
        return check_structure(model)
    if id=='visionjet':
        from check_visionjet_motion import check_structure
        return check_structure(model)
    if id=='l410ng':
        from check_l410ng_motion import check_structure
        return check_structure(model)
    if id=='belugaxl':
        from check_belugaxl_motion import check_structure
        return check_structure(model)
    a=TYPES[id]
    length,span,height=a.size
    ctrl={c['id'] for c in model['controls']}
    surf={s['id']:s for s in model['surfaces']}
    parts=model['parts']
    assert len(surf)==len(model['surfaces'])
    assert {s['channel'] for s in surf.values() if not s.get('rpm')}==ctrl
    assert {'ailerons','elevators','wheels','cabin_doors'}<=ctrl
    assert all(s['e'] for s in surf.values())
    assert set(parts)==set(model['anchors'])
    vv,ff=geometry([e for g in parts.values() for e in g]+[e for s in surf.values() for e in s['e']])
    extent=np.ptp(vv,axis=0)*length/12
    err=np.abs(extent/[length,height,span]-1)
    assert np.isfinite(vv).all() and ff.min()>=0 and ff.max()<len(vv)
    assert abs(vv[:,1].min())<.001
    assert (np.linalg.norm(np.cross(vv[ff[:,1]]-vv[ff[:,0]],vv[ff[:,2]]-vv[ff[:,0]]),axis=1)>0).all()
    failures=[]
    if max(err)>.01:failures.append('size '+str(extent.round(2)))
    def world(s,v):
        x=v.get(s['channel'],0)
        if s.get('motion'):x=np.interp(x,*zip(*s['motion']))
        M=np.eye(4)
        angle=v.get('spin',0) if 'rpm' in s else s['angle']*x
        M[:3,:3]=Matrix.Rotation(angle,3,Vector(s['ax']))
        p=np.array(s['pv'])
        M[:3,3]=p-M[:3,:3]@p+np.array(s.get('travel',[0,0,0]))*x
        return world(surf[s['parent']],v)@M if s.get('parent') else M
    def grab(name,e=None):
        s=surf[name]
        return (s,*geometry(e or s['e']))
    def coords(item,v):
        s,p,f=item
        m=world(s,v)
        return p@m[:3,:3].T+m[:3,3],f
    def pair(label,A,B,channel,start=0,end=1,n=41):
        for t in np.linspace(start,end,n):
            v={channel:t}
            below=coords(A,v)
            if isinstance(B,tuple):
                above=coords(B,v)
                if np.any(np.minimum(below[0].max(0),above[0].max(0))<np.maximum(below[0].min(0),above[0].min(0))):continue
                other=tree(*above)
            else:other=B
            if tree(*below).overlap(other):
                failures.append(f'{label}@{t:.3g}')
                return
    def fixed(entries):return tree(*geometry(entries))
    rails=[e for e in parts['wing'] if e.get('name','').startswith('Track shroud')]
    wings=fixed(parts['wing']+parts['wingtip'])
    nacelles=fixed(parts['engine'])
    skin=fixed(parts['fuselage']+parts['windshield'])
    shell=[e for e in parts['fuselage'] if e.get('name','').startswith('Pressure shell')]
    assert shell and parts['windshield']
    if fixed(shell).overlap(fixed(parts['windshield'])):failures.append('windshield')
    for side in 'LR':
        if 'flap_'+side in surf:
            key='flap_'+side
            flap=grab(key)
            if rails:
                pair('shroud'+side,flap,fixed(rails),'flaps',n=101)
                mov=surf[key]['e']
                assert len([e for e in mov if e.get('name','').startswith('Aft carriage')])>=3
                # The carriage travels on the same rigid transform as the flap.
                pair('carriage'+side,grab(key,mov[:1]),fixed([e for e in mov if e.get('name','').startswith('Aft carriage')]),'flaps',0,0,1)
            pair('engine/flap'+side,flap,nacelles,'flaps')
            pair('aileron/flap'+side,flap,grab('aileron_'+side),'flaps')
            if 'spoiler_'+side+'0' in surf:
                for i in range(4):pair('spoiler'+side+str(i),grab('spoiler_'+side+str(i)),grab(key),'spoilers')
        if 'slats' in ctrl:
            for i in range(2):
                pair('slat'+side+str(i),grab('slat'+str(i)+'_'+side),nacelles,'slats')
    if 'gear' in ctrl:
        for tag in ('L','R','N','NR','NL'):
            if 'gear_'+tag not in surf:continue
            for sign in [-1,1]:
                door=grab('bay_'+tag+str(sign))
                for name in surf:
                    if name.startswith('wheel_'+tag) and name[len('wheel_'+tag):][:1] in ('','0','1','2','3','4'):
                        pair(name,grab(name),door,'gear',n=51)
    for name,s in surf.items():
        if name.startswith('prop_') and s.get('rpm'):
            # Use one blade through an entire revolution for each shaft.
            blade=name+'_0'
            if blade in surf:
                pair('prop/hull'+name,grab(blade),skin,'spin',0,2*math.pi,61)
                pair('prop/wing'+name,grab(blade),wings,'spin',0,2*math.pi,61)
    pair('door/engine',grab('cabin'),nacelles,'cabin_doors')
    pair('door/wing',grab('cabin'),wings,'cabin_doors')
    print('CHECK',id,len(ff),len(ctrl),' '.join(failures) if failures else 'PASS',flush=True)
    return failures

ids=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else TYPES
bad=[id for id in ids if check(id)]
if bad:raise RuntimeError(bad)
