"""Check staged yaw exports against web samples before updating the asset tree."""
import argparse,json,struct,os
from pathlib import Path
import numpy as np
from ground_yaw import ROWS,PREFIX,PHOTO

def load(p):return json.loads(p.read_bytes())
def read(p):
    b=p.read_bytes()
    magic,v,size,n=struct.unpack_from('<4sIII',b)
    assert (magic,v,size)==(b'glTF',2,len(b))
    g=json.loads(b[20:20+n])
    assert len(g['buffers'])==1 and 0<=len(b)-28-n-g['buffers'][0]['byteLength']<=3
    def acc(i,w):
        a=g['accessors'][i]
        z=g['bufferViews'][a['bufferView']]
        assert a['componentType']==5126 and not z.get('byteStride')
        return np.frombuffer(b,'<f4',w*a['count'],28+n+z.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,w)
    anim=g['animations'][0]
    nodes=g['nodes']
    tracks={(nodes[ch['target']['node']]['name'],ch['target']['path']):anim['samplers'][ch['sampler']] for ch in anim['channels']}
    origin=min(g['accessors'][s['input']]['min'][0] for s in anim['samplers'])
    def keys(name,path):
        s=tracks[name,path]
        times=acc(s['input'],1).ravel()-origin
        assert np.all(np.diff(times)>0)
        return times,acc(s['output'],4 if path=='rotation' else 3)
    return nodes,tracks,keys

def check(qa,stage,install):
    kit=load(Path('models/yaw-kit.json'))
    files=[]
    samples=0
    for key in list(kit)+list(ROWS):
        stem={'a321':'a321_gear','a319n':'a319neo','a320n':'a320neo','a321n':'a321neo'}.get(key,key)
        def pair(name):
            files.extend([stage/'blender'/(name+'.blend'),stage/'glb'/(name+'.glb')])
            assert files[-2].stat().st_size>2048
            return read(files[-1])
        ext,tr,ek=pair(stem)
        if key in ROWS:
            parent=next(n for n in ext if n.get('name')=='rudder')
            assert ('rudder','rotation') in tr
            attached=[ext[i] for i in parent['children'] if ext[i]['name'].startswith(PREFIX)]
            assert len(attached)==(1+PHOTO[key][3] if key in PHOTO else 4)
            assert sum(o['name']==PREFIX+'fixed blade' for o in attached)==1
            assert not any(name.startswith(PREFIX) for name,path in tr)
            continue
        d=kit[key]
        cab,tc,ck=pair(key+'_interior')
        assert any(n.get('name')=='RUD TRIM panel' for n in cab)
        if 'tab' in d:
            joint=next(n for n in ext if n['name']==d['tab']['parent'])
            assert d['tab']['id'] in [ext[i]['name'] for i in joint['children']]
        start=int((qa/(key+'.ok')).read_text())
        poses=load(qa/'poses'/(key+'.json'))['poses']
        # Check actual time, not just whether a sampler exists.
        for name,path,reader in [('RUD TRIM indicator','translation',ck),('RUD TRIM grip','rotation',ck)]+[(n,'rotation',ek) for n in poses[0]['angles']]:
            ts,vals=reader(name,path)
            assert ts[-1]>=start+2.15,(key,name,ts[-1])
            for i in (0,6,12,18,24,30,36,42,48,54,60,66):
                ix=np.abs(ts-(start+i/30)).argmin()
                pose=poses[round(float(ts[ix]-start)*30)]
                assert abs(ts[ix]-(start+i/30))<.023
                v=vals[ix]
                if path=='translation':
                    assert abs(v[0]-pose['marker'])<.01,(key,i,v)
                elif reader==ck:
                    assert abs(np.dot(v,pose['grip']))>.99999,(key,i,v)
                else:assert abs(abs(v[3])-abs(np.cos(pose['angles'][name]/2)))<1e-5,(key,i,v)
                samples+=1
    assert len(files)==len(set(files))
    print(len(kit),'paired assemblies,',len(ROWS),'fixed tabs,',samples,'track checks,',len(files),'files')
    if install:
        import shutil
        for f in files:
            target=Path('models')/f.parent.name/f.name
            assert target.exists()
            tmp=target.with_suffix(target.suffix+'.yawtmp')
            shutil.copyfile(f,tmp)
            os.replace(tmp,target)
        print('Installed after validation.')

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('qa',type=Path)
    p.add_argument('--install',action='store_true')
    p.add_argument('--published-files',action='store_true')
    args=p.parse_args()
    check(args.qa,Path('models') if args.published_files else args.qa/'stage',args.install)

