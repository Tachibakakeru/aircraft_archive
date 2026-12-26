"""Match v2 parts to original .blend meshes by first vertex, extent and topology.
Blender -b -t 1 -P tools/map_fleet_meshes.py -- [ids...]"""
from pathlib import Path
import bpy,sys,numpy as np,json,base64
sys.path.insert(0,str(Path(__file__).resolve().parent))
from check_fleet454 import ROOT, QA
from check_legacy_exports import LENGTH
aliases=dict(a321='a321_gear',a319n='a319neo',a320n='a320neo',a321n='a321neo')
def point(e):
    return np.frombuffer(base64.b64decode(e['q']),'<u2').reshape(-1,3)*e['qs']+e['qo']
def mapping(k,m):
    bpy.ops.wm.open_mainfile(filepath=str(ROOT/'models/blender'/(aliases.get(k,k)+'.blend')),load_ui=False)
    scene=bpy.context.scene
    scene.frame_set(1)
    obs={}
    for o in scene.objects:
        if o.type!='MESH':continue
        v=np.empty(len(o.data.vertices)*3,np.float32)
        o.data.vertices.foreach_get('co',v)
        v=v.reshape(-1,3)[:,[0,2,1]]*np.array([1.,1.,-1.])
        obs.setdefault(len(v),[]).append((o.name,v))
    entries=[(g,i,e,point(e)) for g,es in list(m['parts'].items())+[(s['id'],s['e']) for s in m['surfaces']] for i,e in enumerate(es)]
    factors=[]
    for g,i,e,v in entries:
        matches=obs.get(len(v),[])
        if len(matches)==1:
            factors.append(np.linalg.norm(v)/np.linalg.norm(matches[0][1]))
    if not factors:return {}
    scale=float(np.median(factors))
    result={}
    for g,i,e,v in entries:
        matches=obs.get(len(v),[])
        if not matches:continue
        a,name=min((np.abs(v[[0,-1]]-x[[0,-1]]*scale).max(),n) for n,x in matches)
        if a<.0002:result[f'{g}:{i}']=name
    return dict(scale=scale,total=len(entries),objects=result)
if __name__=='__main__':
    keys=sys.argv[sys.argv.index('--')+1:]
    (QA/'labels').mkdir(exist_ok=True)
    for k in keys or [r['id'] for r in json.loads((ROOT/'data/fleet.json').read_bytes())['aircraft'] if r['id'] not in LENGTH]:
        m=json.loads((ROOT/f'models/{k}.json').read_bytes())
        if not keys and all('name' in e for g in [*m['parts'].values(),*[s['e'] for s in m['surfaces']]] for e in g):continue
        d=mapping(k,m)
        if not d:
            print('NO MAPPING',k,flush=True)
            continue
        (QA/f'labels/{k}.json').write_text(json.dumps(d))
        print('MATCH',k,len(d['objects']),d['total'],d['scale'],flush=True)
