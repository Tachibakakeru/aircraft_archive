"""Blender -b -P tools/check_atr_barrel.py -- [ids]. Check actual exported triangles."""
import json
from pathlib import Path
import sys

from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from check_engine_access import geometry
from build_atr_family import PORTALS, scale, types, width


def bvh(v, f):
    return BVHTree.FromPolygons(v.tolist(), f.tolist(), all_triangles=True)


def check_folds(k, item, low, high, limit):
    """Reject doubled-back neighbours even when both faces clear the glass."""
    v, f = geometry([item])
    triangles = v[f] / scale
    x = triangles[:, :, 0].mean(1)
    use = (x > low) & (x < high)
    a,b,c = triangles[use].transpose(1,0,2)
    normals = np.cross(b-a,c-a)
    lengths = np.linalg.norm(normals,axis=1)
    assert lengths.min()>1e-9, (k,item['name'],'degenerate')
    normals /= lengths[:,None]
    edges = {}
    for i, (a,b,c) in enumerate(f[use]):
        for u,w in ((a,b),(b,c),(c,a)):
            assert (u,w) not in edges, (k,item['name'],'winding',u,w)
            if (w,u) in edges:
                dot = normals[i] @ normals[edges[w,u]]
                assert dot > limit, (k,item['name'],'fold',u,w,dot)
            edges[u,w] = i


def check(k):
    model = json.loads(Path('models', k+'.json').read_bytes())
    surfaces = {s['id']: s for s in model['surfaces']}
    body = model['parts']['fuselage']
    shell = [e for e in body if e['name'].startswith(('Pressure shell','Cabin window'))]
    glass = [e for e in body if e['name']=='Cabin window pane']
    assert len(glass)==34
    assert not any(e['name'] in ('fuselage/cylinder','fuselage/fuselage') for e in body)
    check_folds(k,next(e for e in body if e['name']=='Pressure shell ATR 42'),-6.38,7.91,0)
    # The aft lip changes slope sharply but must not double back on itself.
    check_folds(k,next(e for e in model['parts']['wing'] if e['name']=='fuselage/wingroot'),-2,4,-.5)
    for key, (side, *_) in PORTALS.items():
        fixed = shell + [e for e in body if e['name'].startswith(key)]
        frame = bvh(*geometry(fixed))
        s = surfaces[key]
        v, f = geometry(s['e'])
        skin, _ = geometry([e for e in s['e'] if e['name'].endswith('curved skin')])
        error = max(abs(width(x,y)-z*side) for x,y,z in skin/scale)
        assert error < .00025, (k,key,error)
        for step in range(101):
            w, joint = v, s
            while joint:
                a = joint['pv']
                r = Matrix.Rotation(joint['angle']*step/100,3,Vector(joint['ax']))
                w = (w-a) @ np.asarray(r).T + a
                joint = surfaces.get(joint.get('parent'))
            hits = bvh(w,f).overlap(frame)
            assert not hits, (k,key,step,len(hits))
    print(k, '3 x 101 poses, seated door skins within 0.25 mm',flush=True)


if __name__=='__main__':
    for k in (sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []) or types:
        check(k)
