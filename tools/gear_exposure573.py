"""Sample sightlines from stowed tires to the exterior. Not every exposed wheel is a defect."""
import json,sys,re
from pathlib import Path
import numpy as np
from mathutils.bvhtree import BVHTree
sys.path.insert(0,str(Path(__file__).resolve().parent))
from check_engine_access import geometry,ROOT
W=Path('models_src/gear573')
def exposed(k,folder):
    poses=json.loads((W/folder/(k+'.json')).read_bytes())['outer']
    mat=next((d for q,d in poses if q.get('gear')==1),None)
    if mat is None:return {}
    m=json.loads((ROOT/(k+'.json')).read_bytes())
    points=[];faces=[];offset=0;rubber=[]
    for s in [{'id':'*','e':[e for group in m['parts'].values()for e in group]}]+m['surfaces']:
        x=mat.get(s['id'],[])
        if x is None:continue
        for e in s['e']:
            v,f=geometry([e])
            for z in e.get('repeatZ',[0]):
                u=v+[0.,0.,z]
                if x:
                    if 'slide'in e and s.get('channel')=='gear':u+=np.array(e['slide'])
                    u=u@np.array(x[:12]).reshape(3,4)[:,:3]+x[12:]
                if re.search('tyre|tire|tread|[.]wheels$',e['name'],re.I) and v[:,1].min()<.08 and s['id']!='*':
                    if u[:,1].min()>.08:rubber.append((s['id']+'/'+e['name'],u))
                    continue
                if s.get('channel')=='wheels':continue
                points.append(u);faces.append(f+offset);offset+=len(v)
    tree=BVHTree.FromPolygons(np.vstack(points).tolist(),np.vstack(faces).tolist(),all_triangles=True)
    out={}
    for key,u in rubber:
        res=[]
        for axis,d in [(1,-1),(2,1 if u[:,2].mean()>0 else -1),(1,1)]:
            vec=np.eye(3)[axis]*d
            v=u[(u@vec)>np.quantile(u@vec,.62)-.00001]
            v=v[::max(1,len(v)//90)]
            res.append(round(sum(tree.ray_cast(p,vec)[0] is None for p in v)/len(v),2))
        out[key]=res
    return out
if __name__=='__main__':
    folder,output,*keys=sys.argv[sys.argv.index('--')+1:]
    out=W/output;out.mkdir(exist_ok=True)
    for k in keys or [a['id']for a in json.loads(Path('data/fleet.json').read_bytes())['aircraft']]:
        (out/(k+'.json')).write_text(json.dumps(exposed(k,folder)))
