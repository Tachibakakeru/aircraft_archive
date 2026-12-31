"""Blender background check for v558 geometry, export and attachments.
This complements check_reversers557.cjs, which checks the animated transforms.
"""
from pathlib import Path
import sys
import json
import struct
import bpy
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from refine_reversers557 import M, LENGTH, TAG, geometry
from nacelle558 import TARGETS


def check(key):
    m = json.loads((M/f'{key}.json').read_bytes())
    assert m['meta']['nacelleDetail'] == 558
    scale = LENGTH[key]/12
    buf = (M/'glb'/f'{key}.glb').read_bytes()
    assert len(buf)<25*1024**2 and buf[:4]==b'glTF'
    end = 20+struct.unpack_from('<I',buf,12)[0]
    d = json.loads(buf[20:end])
    nodes = d['nodes']
    lookup = {n['name']: n for n in nodes if 'name' in n}
    parents = {nodes[i]['name']: n.get('name') for n in nodes for i in n.get('children',[])}

    def accessor(i):
        a = d['accessors'][i]
        view = d['bufferViews'][a['bufferView']]
        off = end+8+view.get('byteOffset',0)+a.get('byteOffset',0)
        typ = {5121:'u1',5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']]
        width = {'VEC3': 3,'SCALAR': 1}[a['type']]
        size = np.dtype(typ).itemsize
        return np.ndarray((a['count'],width), dtype=typ, buffer=buf, offset=off,
                          strides=(view.get('byteStride',width*size),size))

    bpy.ops.wm.open_mainfile(filepath=str(M/'blender'/f'{key}.blend'),load_ui=False,use_scripts=False)
    scene = bpy.context.scene
    root = 'Loading attitude' if key=='an178' else None
    rev = [s for s in m['surfaces'] if s.get('channel')=='reverse']
    fixed = m['parts']['engine']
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
            vertices *= scale
            pts = np.empty(len(ob.data.vertices)*3,dtype=np.float32)
            ob.data.vertices.foreach_get('co',pts)
            points = pts.reshape(-1,3)[:,[0,2,1]]*[1,1,-1]
            assert len(ob.data.polygons)==len(tri), name
            assert np.allclose(points,vertices,rtol=0,atol=2e-6), name
            pr, = d['meshes'][lookup[name]['mesh']]['primitives']
            pos = accessor(pr['attributes']['POSITION'])
            ix = accessor(pr['indices']).ravel()
            # glTF can split vertices at seams. Compare the indexed corners.
            delta = abs(pos[ix]-vertices[tri.ravel()]).max()
            assert delta<2e-6, (name,delta)
            error = max(error,delta)
            count += 1
    assert count==sum(n.startswith(TAG) for n in lookup)
    def of(entries,name):
        return [e for e in entries if e['name'].startswith(TAG+name+' ')]
    if key=='an178':
        assert not any(x['name'].startswith(('Cascade rib','Cascade louvre')) for x in fixed)
        assert len(of(fixed,'FM turning vane'))==68
        blanks = of(fixed,'FM blind panel')
        assert len(blanks)==2
        for fan in (s for s in m['surfaces'] if s.get('rpm')):
            offsets = [(geometry([p])[0][:,2]-fan['pv'][2])*scale for p in blanks]
            assert sum(v.min()>.73 and v.max()<.82 for v in offsets)==1
    else:
        assert len(of(fixed,'Bypass bifurcation'))==4
        assert len(of(fixed,'Hydraulic cylinder'))==4
        for s in (s for s in rev if s.get('travel') and not s['angle']):
            rods = of(s['e'],'Chrome ram')
            assert len(rods)==2 and len(of(s['e'],'Cowl drive shoe'))==2
            for rod in rods:
                v = geometry([rod])[0]*scale
                a = min(of(fixed,'Hydraulic cylinder'),
                        key=lambda e: np.linalg.norm(geometry([e])[0].mean(axis=0)*scale-v.mean(axis=0)))
                w = geometry([a])[0]*scale
                assert np.linalg.norm(v[:,1:].mean(axis=0)-w[:,1:].mean(axis=0))<1e-5
                # Positive rod engagement even at full deployment.
                assert w[:,0].min()<v[:,0].max()+s['travel'][0]*scale<v[:,0].max()<w[:,0].max()
    print('VERIFIED',key,count,'meshes, GLB max corner error (m)',error,flush=True)


if __name__=='__main__':
    requested = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    for key in requested or TARGETS:
        check(key)
