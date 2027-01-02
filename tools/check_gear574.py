"""Re-open the staged or installed v574 assets and check mesh/parent/rig parity."""
from pathlib import Path
import sys
import bpy
import numpy as np
sys.path.insert(0,str(Path('tools').resolve()))
from refine_gear574 import W, IDS
from refine_gear573 import glb, M, geometry, load, accessor
import check_gear573 as rig

def check(k):
    rig.W=W
    rig.validate(k)
    stage='--stage' in sys.argv
    root=W/k if stage else M
    m=load(root/(k+'.json'))
    g,b=glb((root if stage else M/'glb')/(k+'.glb'))
    nodes={n['name']:n for n in g['nodes']}
    pivot={s['id']:s for s in m['surfaces']}
    parents={g['nodes'][c]['name']:n['name'] for n in g['nodes'] for c in n.get('children',[])}
    assert m['meta']['gear574']
    size=[]
    for s in m['surfaces']:
        if s.get('channel')!='gear' or s.get('parent'):continue
        p=np.array(s['pv'])
        size.append(np.dot(nodes[s['id']]['translation'],p)/np.dot(p,p))
    scale=np.median(size)
    assert scale>0
    count=0
    for owner,es in [(None,m['parts']['gear']+m['parts']['wing'])]+[(s['id'],s['e'])for s in m['surfaces'] if s.get('channel')=='gear']:
        for e in es:
            if not e['name'].startswith(('Main leg door','Leg shield ','Wheel lip ','Well forward sill','Well seam ','Hinge sill ','Outer return ','Root lip ')):continue
            name,=[key for key in nodes if key.endswith(e['name'])]
            ob=bpy.data.objects[name]
            assert (ob.parent.name if ob.parent else None)==parents.get(name)==owner
            v,f=geometry([e])
            q=np.array([p.co[:] for p in ob.data.vertices])[:,[0,2,1]]*[1,1,-1]/scale
            item,=g['meshes'][nodes[name]['mesh']]['primitives']
            assert np.allclose(q,v,atol=.00001)
            assert np.allclose(accessor(g,b,item['attributes']['POSITION'],3)/scale,v,atol=.00001)
            assert len(ob.data.polygons)==len(f)==g['accessors'][item['indices']]['count']//3
            assert v[:,1].min()>.01
            if owner:
                offset=-np.array(pivot[owner]['pv'])
                d=(ob.matrix_parent_inverse@ob.matrix_basis).translation
                assert np.allclose(np.array(d)[[0,2,1]]*[1,1,-1]/scale,offset,atol=.00001)
                assert np.allclose(np.array(nodes[name]['translation'])/scale,offset,atol=.00001)
            count+=1
    assert count==(14 if k in ('arrow3','vl3') else 6),count
    print('GEOMETRY',k,count,flush=True)

if __name__=='__main__':
    for key in IDS:check(key)
