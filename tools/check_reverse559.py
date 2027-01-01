"""Verify v559 v2 vertices, GLB corners, and keyed Blender transforms."""
from pathlib import Path
import sys
import json
import struct
import bpy
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from refine_reversers557 import M, geometry
from reverse559 import KEYS,TAG


def check(key):
    m = json.loads((M/f'{key}.json').read_bytes())
    assert m['meta']['rev559']
    key=KEYS.get(key,key)
    buf = (M/'glb'/f'{key}.glb').read_bytes()
    assert len(buf)<25*1024**2 and buf[:4]==b'glTF'
    end = 20+struct.unpack_from('<I',buf,12)[0]
    d = json.loads(buf[20:end])
    nodes = d['nodes']
    lookup = {n['name']: n for n in nodes if 'name' in n}
    parents = {nodes[i]['name']: n.get('name') for n in nodes for i in n.get('children',[])}

    fan=next(s for s in m['surfaces'] if s.get('rpm') and lookup.get(s['id'],{}).get('translation'))
    root={'an124':'Loading attitude','an225':'kneel-engine'}.get(key)
    offset=np.array(lookup[root]['translation'] if root else [0,0,0])
    scale=round(float(np.linalg.norm(np.array(lookup[fan['id']]['translation'])+offset)/np.linalg.norm(fan['pv']))*12,3)/12
    def accessor(i):
        a = d['accessors'][i]
        view = d['bufferViews'][a['bufferView']]
        off = end+8+view.get('byteOffset',0)+a.get('byteOffset',0)
        typ = {5121:'u1',5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']]
        width = {'VEC4':4,'VEC3': 3,'SCALAR': 1}[a['type']]
        size = np.dtype(typ).itemsize
        return np.ndarray((a['count'],width), dtype=typ, buffer=buf, offset=off,
                          strides=(view.get('byteStride',width*size),size))

    bpy.ops.wm.open_mainfile(filepath=str(M/'blender'/f'{key}.blend'),load_ui=False,use_scripts=False)
    scene = bpy.context.scene
    rev = [s for s in m['surfaces'] if s.get('channel')=='reverse']
    fixed = m['parts']['engine'] or next(s['e'] for s in m['surfaces'] if s['id']=='kneel-engine')
    pairs = [(root,fixed)]+[(s['id'],s['e']) for s in rev]
    count = 0
    error = 0.
    for parent,entries in pairs:
        for e in entries:
            name = e['name']
            if not name.startswith(TAG):
                continue
            ob = scene.objects[name]
            assert (ob.parent.name if ob.parent else None)==parent, name
            assert parents.get(name)==parent, (name,parents.get(name),parent)
            vertices,tri = geometry([e])
            if parent==root:vertices-=offset/scale
            elif parent:vertices-=np.array(next(s['pv']for s in rev if s['id']==parent))
            vertices *= scale
            pts = np.empty(len(ob.data.vertices)*3,dtype=np.float32)
            ob.data.vertices.foreach_get('co',pts)
            points = pts.reshape(-1,3)[:,[0,2,1]]*[1,1,-1]
            assert len(ob.data.polygons)==len(tri), name
            assert np.allclose(points,vertices,rtol=0,atol=5e-6), name
            pr, = d['meshes'][lookup[name]['mesh']]['primitives']
            pos = accessor(pr['attributes']['POSITION'])
            ix = accessor(pr['indices']).ravel()
            # glTF can split vertices at seams. Compare the indexed corners.
            delta = abs(pos[ix]-vertices[tri.ravel()]).max()
            assert delta<5e-6, (name,delta)
            error = max(error,delta)
            count += 1
    assert count==sum(n.startswith(TAG) for n in lookup)

    names={s['id'] for s in rev if any(x['name'].startswith(TAG)for x in s['e'])}
    tracks=[]
    anim=d['animations'][0]
    for c in anim['channels']:
        name=nodes[c['target']['node']]['name']
        if name not in names:continue
        a=anim['samplers'][c['sampler']]
        times=accessor(a['input']).ravel()
        tracks.append((name,c['target']['path'],accessor(a['output'])))
    assert set(x[0]for x in tracks)==names
    for i in set([0,len(times)//4,len(times)//2,len(times)*3//4,len(times)-1]+[int(np.argmax(np.linalg.norm(a-a[0],axis=1))) for _,_,a in tracks]):
        scene.frame_set(int(scene.frame_start+round(float(times[i]-times[0])*scene.render.fps/scene.render.fps_base)))
        for name,path,values in tracks:
            ob=scene.objects[name]
            v=np.array(values[i])
            if path=='translation':diff=abs(np.array(ob.location)-v[[0,2,1]]*[1,-1,1])
            if path=='scale':diff=abs(np.array(ob.scale)-v[[0,2,1]])
            if path=='rotation':
                q=v[[3,0,2,1]]*[1,1,-1,1]
                diff=min(abs(np.array(ob.rotation_quaternion)-sign*q).max() for sign in (-1,1))
            assert np.max(diff)<.00006,(name,path,i,diff)
    print('VERIFIED',key,count,len(names),len(times),error,flush=True)
if __name__=='__main__':
    for k in sys.argv[sys.argv.index('--')+1:]:check(k)
