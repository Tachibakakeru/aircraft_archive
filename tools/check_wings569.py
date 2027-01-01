"""Blender -b -P tools/check_wings569.py -- [--installed] [ids]."""
from pathlib import Path
import sys,json,struct
import numpy as np
import bpy
sys.path.insert(0,str(Path(__file__).resolve().parent))
from refine_wings569 import LENGTH,W,M,ATR,TRIPLES,targets
from check_transport_motion import Rig,geometry,tree

def glb(p):
    raw=p.read_bytes()
    assert raw[:4]==b'glTF' and len(raw)==struct.unpack_from('<I',raw,8)[0]
    n=struct.unpack_from('<I',raw,12)[0]
    g=json.loads(raw[20:20+n])
    b=raw[28+n:]
    def buf(ix):
        a=g['accessors'][ix]
        view=g['bufferViews'][a['bufferView']]
        i=view.get('byteOffset',0)
        return b[i:i+view['byteLength']]
    return g,buf

def test(k,installed):
    dest=W/k
    paths=[M/(k+'.json'),M/'glb'/(k+'.glb'),M/'blender'/(k+'.blend')]
    if installed:
        assert all(p.read_bytes()==(dest/p.name).read_bytes() for p in paths)
    m=json.loads((dest/paths[0].name).read_bytes())
    g,buf=glb(dest/paths[1].name)
    if not installed:
        base=json.loads(paths[0].read_bytes())
        assert m['controls']==base['controls']
        for old,new in zip(base['surfaces'],m['surfaces'],strict=True):
            if k in TRIPLES and old['id'] in ('trim_L','trim_R'):
                old['e']=new['e']
            assert old==new
        og,ob=glb(paths[1])
        assert g['animations']==og['animations'] and g['nodes'][:len(og['nodes'])]==og['nodes']
        for anim in g['animations']:
            for sampler in anim['samplers']:
                for key in ('input','output'):
                    assert buf(sampler[key])==ob(sampler[key])
    bpy.ops.wm.open_mainfile(filepath=str(dest/paths[2].name),load_ui=False,use_scripts=False)
    items=list(targets(k,m)) if k not in ATR else [(e['name'],e) for e in m['parts']['hstab'][-2:]]
    assert [name for name,e in items]==m['meta']['wings569']
    for name,e in items:
        v,f=geometry([e])
        obj=bpy.data.objects[name]
        pos=np.array([a.co for a in obj.data.vertices])[:,[0,2,1]]*[1,1,-1]
        assert np.allclose(pos,v*LENGTH[k]/12,atol=5e-6,rtol=0),(k,name)
        node,=[n for n in g['nodes'] if n.get('name')==name]
        prim,=g['meshes'][node['mesh']]['primitives']
        assert np.allclose(np.frombuffer(buf(prim['attributes']['POSITION']),'<f4').reshape(-1,3),pos,rtol=0,atol=5e-6)
        assert np.array_equal(np.frombuffer(buf(prim['indices']),'<u2').reshape(-1,3),f)
        a,b,c=v[f].transpose(1,0,2)
        assert np.linalg.norm(np.cross(b-a,c-a),axis=1).min()>1e-13,(k,name)
    rig=Rig(m)
    v,f=geometry([e for _,e in items])
    static=tree(v,f)
    if k in ATR:
        base=tree(*geometry(m['parts']['hstab'][:1]))
        assert all(base.overlap(tree(*geometry([e]))) for _,e in items)
    if k=='fdf2':assert abs(np.ptp(v[:,2])*LENGTH[k]/12-3.15)<.001
    hits={};count=0
    for key,s in rig.s.items():
        if key not in rig.data or s['part']!=('wing' if k=='bn2' else 'hstab'):continue
        if k in TRIPLES and s['channel']=='trim':continue
        parent=rig.s.get(s.get('parent'))
        for t in np.linspace(rig.channels.get(s['channel'],0),1,101):
            for p in ([-1,0,1] if parent else [0]):
                q={s['channel']:t}
                if parent:q[parent['channel']]=p
                mv,mf,_=rig.at(key,q)
                if k in TRIPLES:
                    tv,tf,_=rig.at(s['parent'],q)
                    static=tree(tv,tf)
                count+=1
                if static.overlap(tree(mv,mf)):hits[key]=hits.get(key,0)+1
    print('TEST',k,len(items),count,hits,flush=True)
    return not hits

if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    assert all([test(k,'--installed' in args) for k in ([a for a in args if not a.startswith('--')] or LENGTH)])
