"""Verify wingtip exports. Blender -b --python-exit-code 1 -P tools/check_tips568.py [-- --stage]"""
import sys
from pathlib import Path
from collections import Counter
import json
import struct
import bpy
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
from refine_tips568 import SPEC, WORK, SELECT, M
from check_transport_motion import Rig, geometry, tree


def read_glb(path):
    raw=path.read_bytes()
    assert raw[:4]==b'glTF' and len(raw)==struct.unpack_from('<I',raw,8)[0]
    n=struct.unpack_from('<I',raw,12)[0]
    return json.loads(raw[20:20+n]),raw[28+n:]


def payload(doc,b,ix):
    view=doc['bufferViews'][ix]
    start=view.get('byteOffset',0)
    return b[start:start+view['byteLength']]


def check(k,stage):
    length,span,*_=SPEC[k]
    src=WORK/k if stage else M
    obj=json.loads((src/f'{k}.json').read_bytes())
    assert obj['meta']['tips568']
    targets=[e for e in obj['parts']['wingtip'] if e['name'].startswith(SELECT)]
    g,b=read_glb((src if stage else M/'glb')/f'{k}.glb')
    bpy.ops.wm.open_mainfile(filepath=str((src if stage else M/'blender')/f'{k}.blend'),load_ui=False,use_scripts=False)
    pairs={}
    edits=set()
    for e in targets:
        v,f=geometry([e])
        assert set(Counter(tuple(sorted(pair)) for tri in f for pair in zip(tri,tri[[1,2,0]])).values())=={2}
        assert np.linalg.norm(np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]),axis=1).min()>1e-13
        mag=v.copy()
        mag[:,2]=abs(mag[:,2])
        tag=e['name'].split('.')[0].removesuffix(' L').removesuffix(' R')
        if k=='a380':tag+=str(v[:,1].mean()>1.44)
        pairs.setdefault(tag,[]).append(mag)
        name=('Panel ' if k in ('il963','ascend','p180','f50') else '')+e['name']
        mesh,=[o for o in bpy.context.scene.objects if (o.name==name or (k in ('ascend','p180','f50') and o.name==name+'.001'))
               and np.sign(o.data.vertices[0].co.y)==-np.sign(v[0,2]) and o.name not in edits]
        edits.add(mesh.name)
        pos=np.array([a.co for a in mesh.data.vertices])[:,[0,2,1]]*[1,1,-1]
        assert np.allclose(pos,v*length/12,rtol=0,atol=5e-6)
        assert np.array_equal(f,np.array([p.vertices[:] for p in mesh.data.polygons]))
        node,=[n for n in g['nodes'] if n.get('name')==mesh.name]
        pr,=g['meshes'][node['mesh']]['primitives']
        for ix,expected,dt in [(pr['attributes']['POSITION'],pos,'<f4'),(pr['indices'],f,'<u2')]:
            got=np.frombuffer(payload(g,b,g['accessors'][ix]['bufferView']),dt).reshape(expected.shape)
            assert np.array_equal(got,expected)
    for a,c in pairs.values():
        # Mirroring flips sort order for pairs with identical X and Y.
        from mathutils.kdtree import KDTree
        for src_pts,dst_pts in ((a,c),(c,a)):
            lookup=KDTree(len(dst_pts))
            for i,p in enumerate(dst_pts):lookup.insert(p,i)
            lookup.balance()
            error=max(lookup.find(p)[2] for p in src_pts)
            assert error<.00005,(k,error)
    if stage:
        old=json.loads((M/f'{k}.json').read_bytes())
        assert obj['surfaces']==old['surfaces'] and obj['controls']==old['controls']
        assert all(old['parts'][key]==es for key,es in obj['parts'].items() if key!='wingtip')
        og,ob=read_glb(M/'glb'/f'{k}.glb')
        assert og['animations']==g['animations'] and og['nodes']==g['nodes']
        for a in g['animations']:
            for s in a['samplers']:
                for ix in [s['input'],s['output']]:
                    j=g['accessors'][ix]['bufferView']
                    assert payload(g,b,j)==payload(og,ob,j)
    pts,faces=geometry(targets)
    assert abs(np.ptp(pts[:,2])*length/12-span)<.012
    tips=tree(pts,faces)
    if k in ('p180','ascend','f50','da40'):
        fairings=[e for e in obj['parts']['wingtip'] if e['name'].startswith(('Rolled wingtip','Tip fairing','Tip cap'))]
        base=tree(*geometry(fairings))
        for device in targets:
            assert base.overlap(tree(*geometry([device]))),('disconnected tip',k)
    rig=Rig(obj)
    count=0
    for key,s in rig.s.items():
        if s['part']!='wing' or key not in rig.data:continue
        for t in np.linspace(rig.channels.get(s['channel'],0),1,101):
            v,f,_=rig.at(key,{s['channel']:t})
            count+=1
            if abs(v[:,2]).max()<abs(pts[:,2]).min():continue
            assert not tips.overlap(tree(v,f)),(key,t)
    print('PASS',k,len(targets),count,flush=True)


for key in (sys.argv[sys.argv.index('--ids')+1:] if '--ids' in sys.argv else SPEC):
    check(key,'--stage' in sys.argv)
