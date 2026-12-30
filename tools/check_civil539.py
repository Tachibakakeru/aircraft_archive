"""Structural verification of the distributable and web builds. Optionally read a BVH report directory."""
from build_civil539 import *
from collections import Counter
import struct
def read(path):return json.loads(path.read_bytes())
fleet={a['id']:a for a in read(D/'fleet.json')['aircraft']}
sil=read(D/'silhouettes.json')
def glb(path,targets=()):
    raw=path.read_bytes()
    magic,version,size,n=struct.unpack('<4sIII',raw[:16])
    assert magic==b'glTF' and version==2 and size==len(raw)
    payload=json.loads(raw[20:20+n])
    assert payload['meshes'] and payload['animations'] and payload['animations'][0]['channels']
    if targets:
        anim=payload['animations'][0]
        tracks={payload['nodes'][c['target']['node']]['name']:anim['samplers'][c['sampler']]['output']
                for c in anim['channels'] if c['target']['path']=='rotation'}
        for name in targets:
            acc=payload['accessors'][tracks[name]]
            view=payload['bufferViews'][acc['bufferView']]
            offset=28+n+view.get('byteOffset',0)+acc.get('byteOffset',0)
            assert acc['componentType']==5126 and acc['type']=='VEC4' and acc['count']==181
            quat=np.ndarray((181,4),dtype='<f4',buffer=raw,offset=offset,strides=(view.get('byteStride',16),4))
            # Rudder input is in the third phase. Verify a separate trim
            # sweep in the fourth phase, not just the existence of keys.
            start=60 if name.startswith('tailshaft_') else 90
            v=Rotation.from_quat(quat[[start,start+7,start+22,start+30]])
            neutral=v[0].inv()
            left,right,stop=(neutral*v[1:]).as_rotvec()
            assert np.dot(left,right)<-1e-5 and np.linalg.norm(stop)<1e-5,(path,name)
    return payload
for d in profiles:
    k=d['id']
    assert k in fleet and sil[k]['s']==k
    assert Path(fleet[k]['thumb']).stat().st_size and Path('assets/silhouettes',k+'.png').stat().st_size
    article=read(D/(k+'.json'))
    assert article['sources']==d['sources']
    web=read(M/(k+'.json'))
    cabin=read(M/'interiors'/(k+'.json'))
    tags={s['id'] for s in web['surfaces']}
    assert len(tags)==len(web['surfaces'])
    for part in article['partOrder']:
        for key in ['name','summary','fact']:
            assert all(article['parts'][part][key][lng] for lng in ['zh','en','ja'])
    assert len(cabin['views'])>=5 and cabin['id']==k
    if cabin.get('freighter'):
        assert not any(re.search('Lift[0-9]|Passenger window|Cabin window',e['name'])for e in web['parts']['fuselage'])
        assert 'main_hatch'in tags and any(s['channel']=='main_cargo'for s in cabin['rig'])
    for suffix in ('','_interior'):
        p=M/'blender'/(k+suffix+'.blend')
        assert p.stat().st_size>10000
        if k=='cabrig2':
            hinges=[s['id'] for s in web['surfaces'] if s['channel']=='yaw']
            assert len(hinges)==7
        else:
            hinges=[web['meta']['equipmentViews'][0]['hinge']]
            assert sum(c['id']=='yaw_trim' for c in web['controls'])==1
        payload=glb(M/'glb'/(k+suffix+'.glb'),[] if suffix else hinges)
        if not suffix:
            nodes={a['name'] for a in payload['nodes']}
            assert not tags-nodes,(k,tags-nodes)
    a,b=bounds(web);dims=(b-a)*d['L']/12
    if k!='cabrig2':
        assert np.allclose(dims,[d['L'],d['H'],d['S']],atol=.01),(k,dims)
    else:
        for shaft,count,idx,size in [('mainshaft',3,1,7.2),('tailshaft',7,2,.6)]:
            hub=next(s for s in web['surfaces'] if s['id']==shaft)
            blades=[s for s in web['surfaces'] if s.get('parent')==shaft]
            assert len(blades)==count
            tip=max(np.linalg.norm(np.delete(P(e)-hub['pv'],idx,axis=1),axis=1).max()for s in blades for e in s['e'])
            assert abs(2*tip*d['L']/12-size)<.002
    print(k,len(tags),len(cabin['views']),end=' ')
    if len(sys.argv)>1:
        report=read(Path(sys.argv[1])/(k+'.json'))
        for key,s in report.items():
            print(key,s['poses'],len([a for a in s['contacts'] if not a[4]]),end=' ')
    print()
