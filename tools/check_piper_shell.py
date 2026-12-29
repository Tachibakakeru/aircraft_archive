"""Blender background check: stationary cabin fittings vs actual exported hull and belts."""
from pathlib import Path
from mathutils.bvhtree import BVHTree
import json
from base64 import b64decode
import numpy as np

ROOT=Path(__file__).resolve().parents[1]
SKIN={'Sill','Cheek','Entry sill','Rear fuselage','Port side','Shoe','Baggage header',
      'Tapered tailcone','Door lower','Glazed opening','Cantrail','Quarter crown','Rear crown',
      'Baggage door','Windshield','Screen pillar'}
FITTINGS={'Carpet','Rear bulkhead','Baggage shelf','Cargo tie-down','Flight case','Bag handle',
          'Bag contents','Case webbing','Threshold','Sill tread','Seat base','Seat rail',
          'Cushion','Upholstered back','Headrest','Headrest post','Dashboard'}

def decode(e):
    pts=np.frombuffer(b64decode(e['q']),'<u2').reshape(-1,3)*e['qs']+e['qo']
    faces=np.frombuffer(b64decode(e['i']),'<u4' if e['iw']==4 else '<u2').reshape(-1,3)
    return pts,faces

def tree(p,f):
    return BVHTree.FromPolygons(p.tolist(),f.tolist(),all_triangles=True)

def check(k,length,pan):
    plane=json.loads((ROOT/'models'/(k+'.json')).read_bytes())
    cabin=json.loads((ROOT/'models/interiors'/(k+'.json')).read_bytes())
    # Sample from the centre towards the skin. At a split between separate
    # skins also probe two neighbouring stations. A seam is not a deep hole.
    fittings={}
    v,f=[],[]
    for e in sum(plane['parts'].values(),[])+sum((s['e']for s in plane['surfaces']if s['channel'] in ('cabin_doors','cargo_aft')),[]):
        name=e['name'].split('.')[0]
        if name in SKIN:
            a,b=decode(e)
            f.extend((b+len(v)).tolist())
            v.extend(a.tolist())
        if name in FITTINGS:
            fittings[e['name']]=decode(e)[0]
    skin=BVHTree.FromPolygons(v,f,all_triangles=True)
    scale=length*.0254/12
    nearest=1
    missing=[]
    assert FITTINGS<={name.split('.')[0]for name in fittings}
    for name,pts in fittings.items():
        for x,y,z in pts:
            for dx,dy in ((0,0),(.006,0),(-.006,0),(0,-.01),(0,.01),(.013,0),(-.013,0)):
                hit=skin.ray_cast((x+dx/scale,y+dy/scale,0),(0,0,1 if z>0 else -1),2)[3]
                if hit is not None:break
            if hit is None:
                missing.append((name,x,y,z))
                continue
            gap=(hit-abs(z))*scale
            nearest=min(gap,nearest)
            assert gap>.002,(k,name,round(gap*1000,2),'mm',x,y,z)
    assert not missing,(k,len(missing),missing[:1])
    # Ignore the lap strap anchor at the cushion. Reject contact above
    # the anchor between the shoulder strap and any seat trim or welt.
    for row,h in [('front',pan),('rear',pan+.026)]:
        group='Cabin '+row+' seats '
        parts={e['name'][len(group):]:decode(e)for e in cabin['meshes'] if e['name'].startswith(group)}
        a,b=parts.pop('trWeb')
        web=tree(a,b)
        for colour,(c,d) in parts.items():
            if colour in ('chrome','alloy','trNight','trFire'):continue
            overlaps=web.overlap(tree(c,d))
            if overlaps:
                assert a[b[[i for i,_ in overlaps]],1].max()<h+.025,(k,row,colour)
    print(k,len(fittings),'fittings, minimum clearance',round(1000*nearest,2),'mm, front and rear belts OK')

if __name__=='__main__':
    for args in [('warrior2',285.5,.303),('dakota',295.77,.319),('arrow3',296.25,.31)]:
        check(*args)
