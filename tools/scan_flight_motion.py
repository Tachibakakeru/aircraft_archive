"""Background Blender: -P tools/scan_flight_motion.py -- <qa-dir> [ids].
Generate poses with flight_poses.cjs first. A BVH hit is not necessarily
a fault. Report name pairs including neutral, occurrence counts and samples.
"""
import json,sys,time
from pathlib import Path
import numpy as np
from mathutils.bvhtree import BVHTree
sys.path.insert(0,str(Path(__file__).resolve().parent))
from check_engine_access import geometry,ROOT

def scan(k,inside,poses,only_channels=None):
    m=json.loads((ROOT/('interiors'if inside else '')/(k+'.json')).read_bytes())
    groups={'*':[]}
    if inside:
        for e in m['meshes']:
            groups.setdefault(e.get('joint') or '*',[]).append(e)
        channels={j['id']:j['channel'] for j in m['rig']}
    else:
        groups['*']=[e for g in m['parts'].values()for e in g]
        groups.update({s['id']:s['e'] for s in m['surfaces'] if s['e']})
        channels={j['id']:j.get('channel')or 'rpm' for j in m['surfaces']}
    geom={}
    for key,entries in groups.items():
        if not entries:continue
        points=[];tris=[];labels=[];slides=[];offset=0
        for e in entries:
            v,f=geometry([e])
            for z in e.get('repeatZ',[0]):
                points.append(v+[0.,0.,z])
                tris.append(f+offset)
                if 'slide'in e:
                    slides.append((slice(offset,offset+len(v)),e.get('slideStart',0),e.get('slideEnd',1),np.array(e['slide'])))
                offset+=len(v)
                labels.append((len(f),e['name']))
        faces=np.vstack(tris)
        geom[key]=(np.vstack(points),faces.tolist(),slides,np.cumsum([n for n,_ in labels]),[x for _,x in labels])
    def make(key,state,row):
        v,f,slides,_,_=geom[key]
        if row is None:return None
        if len(row):
            if slides:
                t=state.get(channels[key],0)
                v=v.copy()
                for block,a,b,d in slides:
                    v[block]+=min(1,max(0,(t-a)/(b-a)))*d
            v=v@np.array(row[:12]).reshape((3,4))[:,:3]+row[12:15]
        return (BVHTree.FromPolygons(v.tolist(),f,all_triangles=True),v.min(0).tolist(),v.max(0).tolist())
    neutral={key:make(key,{},[])for key in geom}
    rows={}; materialized=0; overlaps=0
    for idx,(state,mat)in enumerate(poses):
        local=state
        moving={a for a in mat if a in geom} if idx else set(geom)-{'*'}
        if not inside and m['meta'].get('kneelDrop') and state.get('loading'):
            mat=dict(mat)
            for j in m['surfaces']:
                if j.get('part')=='gear' and j['id'] in geom:
                    a=j['id'];moving.add(a)
                    mat[a]=list(mat.get(a,[1,0,0,0,0,1,0,0,0,0,1,0,0,0,0]))
                    mat[a][13]+=m['meta']['kneelDrop']*state['loading']
        bodies=neutral.copy()
        # Even the first viewer pose can differ from the authored bind
        # pose, e.g. open leg doors on parked aircraft with gear down.
        for a in moving:
            if a in mat:
                bodies[a]=make(a,local,mat[a])
                materialized+=1
        for a in sorted(moving):
            if not bodies[a]:continue
            tree,lo,hi=bodies[a]
            for b,B in bodies.items():
                if only_channels and channels.get(a) not in only_channels and channels.get(b) not in only_channels:continue
                if not B or b==a or (b<a and b in moving):continue
                if idx and b in moving and mat.get(a)==mat.get(b)and not(geom[a][2]or geom[b][2]):continue
                other,l,h=B
                if lo[0]>h[0]or lo[1]>h[1]or lo[2]>h[2]or hi[0]<l[0]or hi[1]<l[1]or hi[2]<l[2]:continue
                overlaps+=1
                hit=tree.overlap(other)
                if not hit:continue
                ids=np.asarray(hit,dtype=np.int32)
                pairs=np.searchsorted(geom[a][3],ids[:,0],side='right')*len(geom[b][4])+np.searchsorted(geom[b][3],ids[:,1],side='right')
                for pair,n in zip(*np.unique(pairs,return_counts=True)):
                    i,j=divmod(int(pair),len(geom[b][4]))
                    x,y=sorted([(a,geom[a][4][i]),(b,geom[b][4][j])])
                    data=rows.setdefault(x+y,[0,0,0,{},{}])
                    if not idx:data[0]=int(n)
                    else:
                        data[1]+=1
                        if n>data[2]:data[2:4]=int(n),state
                        for c,t in state.items():
                            u=data[4].setdefault(c,[t,t]);u[:]=min(u[0],t),max(u[1],t)
    return dict(poses=len(poses),trees=materialized,pairs=overlaps,contacts=[list(tag)+r for tag,r in sorted(rows.items())])

def main():
    folder,*keys=sys.argv[sys.argv.index('--')+1:]
    folder=Path(folder)
    store=folder/'scan'
    store.mkdir(exist_ok=True)
    for k in keys or [f.stem for f in (folder/'poses').glob('*.json')]:
        started=time.time()
        q=json.loads((folder/'poses'/(k+'.json')).read_bytes())
        info={x:scan(k,x=='inner',q[x])for x in ('outer','inner')}
        (store/(k+'.json')).write_text(json.dumps(info,ensure_ascii=False),encoding='utf8')
        print('SCAN',k,round(time.time()-started,2),[(len(i['contacts']),sum(not t[4] for t in i['contacts']))for i in info.values()],flush=True)
if __name__=='__main__':main()
