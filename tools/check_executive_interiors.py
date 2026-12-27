"""Blender -b --python-exit-code 1 -P tools/check_executive_interiors.py [-- g700 ...]."""
from pathlib import Path
import json
import sys
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'tools'))
from airlift_equipment import unpack


def collision(k, steps):
    m = json.loads((ROOT/'models/interiors'/(k+'.json')).read_bytes())
    exterior = json.loads((ROOT/'models'/(k+'.json')).read_bytes())
    channels = {c['id'] for c in exterior['controls']}
    assert {'flaps', 'spoilers', 'gear', 'ailerons'} <= channels
    assert len(m['views']) in [8, 9] and sum(d['kind']=='pfd' for d in m['displays']) == 2
    joints = {r['id']: r for r in m['rig']}
    static, parts = [], {}
    faces=[]
    errors = set()

    def tree(v, f):
        return BVHTree.FromPolygons(v.tolist(), f.tolist(), all_triangles=True)

    for e in m['meshes']:
        v, f = unpack(e)
        assert np.isfinite(v).all() and f.max() < len(v) <= 65535
        if e.get('joint'):
            parts.setdefault(e['joint'], []).append((e['name'],v,f))
        else:
            static.append((e['name'],v.min(0),v.max(0),tree(v,f)))
            tris=v[f]
            faces.append((tris.min(1),tris.max(1),v,f))
    assert set(parts)==set(joints)
    assert {'display','light','ailerons','flaps','spoilers','power','table'}=={j['channel'] for j in joints.values()}
    assert len(joints)==8 and all(0 < view['fov'] < 110 for view in m['views'])
    assert sum(e.get('joint')=='Club table' for e in m['meshes'])>=2
    # Every actual cabin opening should be clear at its centre (irrespective of furnishings).
    from executive_interiors import SPECS
    spec=SPECS[k]
    lining=[obj for name,_,_,obj in static if name in ('Club cabin shell','Club cabin bone','Club cabin edge','Club cabin chrome')]
    for sign in (-1,1):
        for i in range(spec.windows):
            origin = Vector((sign*(spec.width*.5-.14),spec.height*.561+.065,2+(i+.5)*spec.length/spec.windows))
            for obj in lining:
                assert obj.ray_cast(origin, Vector((sign,0,0)),.26)[0] is None, (k,i,sign)
    for i, view in enumerate(m['views']):
        origin = Vector(view['eye'])
        look = (Vector(view['target'])-origin).normalized()
        for name, _, _, obj in static:
            if obj.ray_cast(origin, look, .145)[0] is not None:
                errors.add(('camera '+str(i+1),name))
    swept = {}
    lower_bounds=np.array([item[1] for item in static])
    upper_bounds=np.array([item[2] for item in static])
    for name, meshes in parts.items():
        j = joints[name]
        points = []
        # Prune static triangles just once by the circumscribed sphere
        # of the full moving group, including telescoping travel.
        origin=np.asarray(j['pv'])
        radius=max(np.linalg.norm(v-origin,axis=1).max() for _,v,_ in meshes)
        radius+=np.linalg.norm(j.get('slide') or [0,0,0])+.001
        nearby=[]; bounds=[]
        for idx,(lo,hi,v,tri) in enumerate(faces):
            if (lower_bounds[idx]>origin+radius).any() or (upper_bounds[idx]<origin-radius).any():
                continue
            use=np.all((lo<=origin+radius)&(hi>=origin-radius),axis=1)
            if not use.any():
                continue
            kept,inv=np.unique(tri[use],return_inverse=True)
            nearby.append((static[idx][0],tree(v[kept],inv.reshape(-1,3))))
            bounds.append((lo[use].min(0),hi[use].max(0)))
        nearby_lo=np.array([x[0] for x in bounds]).reshape(-1,3)
        nearby_hi=np.array([x[1] for x in bounds]).reshape(-1,3)
        both=j['channel']=='ailerons'
        for u in np.linspace(-1 if both else 0,1,steps):
            rot = np.array(Matrix.Rotation(u*j['angle'],3,Vector(j['ax'])))
            for tilt in ([-1,-.5,0,.5,1] if both else [0]):
                aim=np.array(Matrix.Rotation(tilt*j.get('pitch',0),3,'X'))@rot
                offset=tilt*np.array(j.get('slide') or (0,0,0))
                for label,v,f in meshes:
                    moved=(v-j['pv'])@aim.T+j['pv']+offset
                    lo,hi = moved.min(0),moved.max(0)
                    points.append((lo,hi))
                    obj=None
                    overlap=np.all((lo<=nearby_hi)&(hi>=nearby_lo),axis=1)
                    for idx in np.flatnonzero(overlap):
                        mat,other=nearby[idx]
                        if (label,mat) in errors:
                            continue
                        if obj is None:
                            obj=tree(moved,f)
                        if obj.overlap(other):
                            errors.add((label,mat))
        swept[name]=(np.min([a for a,b in points],axis=0),np.max([b for a,b in points],axis=0))
    for a,(lo,hi) in swept.items():
        for b,(lower,upper) in swept.items():
            if a<b and not ((lo>upper).any() or (hi<lower).any()):
                errors.add((a+' envelope',b))
    return errors


if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    keys=[k for k in args if k!='--trial'] or sorted(p.stem for p in (ROOT/'models/interiors').glob('*.json'))
    failures=0
    for key in keys:
        errors=collision(key,11 if '--trial' in args else 101)
        failures+=bool(errors)
        print('FAIL' if errors else 'OK',key,sorted(errors),flush=True)
    assert not failures,failures
