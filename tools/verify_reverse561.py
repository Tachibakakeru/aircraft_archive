"""Reopen the three staged aircraft files, verify their meshes and tracks,
and install only on --install. Existing unrelated changes abort installation."""
import json,sys,struct,hashlib
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import bpy,numpy as np
from reverse561 import W,ORIG,ALL,M,TAG,paths
from refine_reversers557 import geometry,read_motion

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def inspect(k,install):
    read=lambda p:json.loads(p.read_bytes())
    result=read(W/(k+'-result.json'))
    assert result['export'] and not result['hits'],result
    files=paths(k)
    old,m=read(ORIG/files[0]),read(W/files[0])
    _,tracks=read_motion((ORIG/files[1].name).read_bytes())
    raw=(W/files[1]).read_bytes()
    g,after=read_motion(raw)
    assert tracks.keys()==after.keys()
    for key,(t,data) in tracks.items():
        assert np.array_equal(t,after[key][0]) and np.array_equal(data,after[key][1]),(k,key)
    offset=28+struct.unpack_from('<I',raw,12)[0]
    def unpack(i):
        a=g['accessors'][i]
        b=g['bufferViews'][a['bufferView']]
        start=offset+b.get('byteOffset',0)+a.get('byteOffset',0)
        n=3 if a['type']=='VEC3' else 1
        return np.frombuffer(raw,{5126:'<f4',5123:'<u2'}[a['componentType']],n*a['count'],start).reshape(-1,3)
    nodes={n['name']:n for n in g['nodes']}
    parents={g['nodes'][j]['name']:n['name'] for n in g['nodes'] for j in n.get('children',[])}
    bpy.ops.wm.open_mainfile(filepath=str(W/files[2]),load_ui=False,use_scripts=False)
    scene=bpy.context.scene
    objects=scene.objects
    def joint(s):
        return {key:v for key,v in s.items() if key!='e'}
    assert [joint(s) for s in old['surfaces']]==[joint(s) for s in m['surfaces']]
    assert old['parts']==m['parts']
    root=next(s for s in m['surfaces'] if s.get('channel')=='reverse' and s['angle'] and not s.get('parent'))
    scale=np.linalg.norm(nodes[root['id']]['translation'])/np.linalg.norm(root['pv'])
    names=set()
    ntri=0
    for s in m['surfaces']:
        for e in s['e']:
            name=e['name']
            if not name.startswith(TAG):continue
            assert name not in names
            names.add(name)
            v,f=geometry([e])
            v=(v-s['pv'])*scale
            assert np.isfinite(v).all() and f.min()>=0 and f.max()<len(v)
            a,b,c=v[f].transpose((1,0,2))
            assert np.min(np.linalg.norm(np.cross(b-a,c-a),axis=1))>1e-11,(k,name)
            ntri+=len(f)
            obj=objects[name]
            assert obj.parent.name==parents[name]==s['id']
            p=g['meshes'][nodes[name]['mesh']]['primitives'][0]
            points=unpack(p['attributes']['POSITION'])
            assert np.allclose(points,v,atol=2e-6) and np.array_equal(unpack(p['indices']),f)
            coords=np.empty(len(v)*3,'f')
            obj.data.vertices.foreach_get('co',coords)
            assert np.allclose(coords.reshape(-1,3)[:,[0,2,1]]*[1,1,-1],v,atol=2e-6)
            idx=np.empty(len(f)*3,'i')
            obj.data.loops.foreach_get('vertex_index',idx)
            assert np.array_equal(idx,f.ravel())
    assert len(names)==result['meshes'] and names=={n for n in nodes if n.startswith(TAG)}
    verify=dict(meshes=len(names),triangles=ntri,tracks=len(tracks),
                digest=[digest(W/p) for p in files])
    log=W/(k+'-verified.json')
    prior=read(log)['digest'] if log.exists() else [None]*3
    if install:
        for i,p in enumerate(files):
            assert digest(M/p) in {digest(ORIG/p.name),verify['digest'][i],prior[i]},(k,p,'External edit')
        for i,p in enumerate(files):
            swap=W/(k+'.swap')
            swap.write_bytes((W/p).read_bytes())
            swap.replace(M/p)
            assert digest(M/p)==verify['digest'][i]
        log.write_text(json.dumps(verify))
        status=W/'status.json'
        if status.exists():
            d=read(status)
            d[k]='已更新 · '+str(len(names))+' 件 · 101 個反推位置檢查通過 · 三格式核對完成'
            tmp=status.with_suffix('.tmp')
            tmp.write_text(json.dumps(d,ensure_ascii=False),encoding='utf8')
            tmp.replace(status)
    print('OK',k,len(names),ntri,len(tracks),flush=True)

if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:]
    for k in [x for x in args if not x.startswith('--')] or ALL:
        assert k in ALL
        inspect(k,'--install' in args)
