"""Blender -b -P tools/check_pitch_trim.py [-- model ...]. Check actual packed surfaces and GLB tracks."""
import json,sys,struct
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
from check_fleet44_motion import ROOT,geometry,pose,tree
from pitch_trim import TABS,SPRINGS,POWER

MODELS=[*TABS,'da40','l410ng','belugaxl','bell412',*SPRINGS,*POWER]

def check_clip(key,targets):
    b=(ROOT/'glb'/(key+'.glb')).read_bytes()
    assert b[:4]==b'glTF'
    end=20+struct.unpack_from('<I',b,12)[0]
    g=json.loads(b[20:end])
    seen=set()
    def read(i):
        a=g['accessors'][i]
        view=g['bufferViews'][a['bufferView']]
        offset=end+8+view.get('byteOffset',0)+a.get('byteOffset',0)
        n=4 if a['type']=='VEC4' else 1
        return np.frombuffer(b,'<f4',a['count']*n,offset).reshape(-1,n)
    for clip in g['animations']:
        for ch in clip['channels']:
            t=ch['target']
            name=g['nodes'][t['node']]['name']
            if t['path']!='rotation' or name not in targets:continue
            sample=clip['samplers'][ch['sampler']]
            x=read(sample['input']).ravel()
            rot=read(sample['output'])
            # Check the late independent sweep, not just an elevator cycle.
            diff=1-np.abs(rot@rot[0])
            assert diff[x>x[-1]*.61].max()>1e-6,(name,'missing trim sweep')
            assert diff[-1]<1e-5,(name,'neutral')
            seen.add(name)
    assert set(targets)==seen, set(targets)-seen

def check(key,clip=True):
    m=json.loads((ROOT/(key+'.json')).read_bytes())
    mode=m['meta']['pitchTrim']
    controls=[c for c in m['controls'] if c['id']=='trim']
    assert len(controls)==1 and controls[0]['min']==-1 and controls[0]['max']==1
    assert set(controls[0]['label'])=={'zh','en','ja'}
    ss={s['id']:s for s in m['surfaces']}
    targets={k:r for k,r in ss.items() if r['channel']=='trim' or r.get('pitchBias')}
    assert targets
    if clip:check_clip(key,targets)
    geos={k:geometry(s['e']) for k,s in ss.items() if s['channel'] in ('trim','elevators','rudder')}
    if key in TABS or key=='da40':
        fixed=tree(*geometry([e for p in ('fuselage','hstab','vstab') for e in m['parts'][p]]))
        for k,r in ss.items():
            if r['channel']!='elevators':continue
            v,f=geos[k]
            for e in np.linspace(-1,1,101):
                a=pose(ss,k,dict(elevators=e))
                assert not fixed.overlap(tree(v@a[:3,:3].T+a[:3,3],f)),(k,e,'fixed tail or fuselage')
    if key=='bell412':
        fixed=tree(*geometry(m['parts']['cockpit']))
        for k in targets:
            v,f=geos[k]
            for t in np.linspace(-1,1,101):
                a=pose(ss,k,dict(trim=t))
                assert not fixed.overlap(tree(v@a[:3,:3].T+a[:3,3],f)),(k,t,'cockpit')
    for k,r in targets.items():
        p=np.array(r['pv'])
        v,f=geos[k]
        tip=v[np.argmin(v[:,0])] if mode!='force' else v[np.argmax(v[:,1])]
        moved=[]
        for u in np.linspace(-1,1,201):
            a=pose(ss,k,dict(trim=u))
            assert np.linalg.norm(a[:3,:3]@p+a[:3,3]-p)<1e-5 or key=='an70'
            moved.append((a[:3,:3]@tip+a[:3,3]-tip)[0 if mode=='force' else 1])
        if mode in ('tabs','tab','force'):moved=np.negative(moved)
        assert min(np.diff(moved))>-1e-5 and moved[-1]>1e-5 and abs(moved[100])<1e-5,(k,moved[0],moved[-1])
        if 'pitchBias' in r:
            for sign in (-1,1):
                end=pose(ss,k,dict(elevators=sign))
                for t in (-1,1):assert np.allclose(end,pose(ss,k,dict(elevators=sign,trim=t)))
            continue
        if mode in ('tab','tabs'):
            # Pin ends intentionally sit in bearings. Test the panel separately.
            v,f=geometry(r['e'][:1])
            parent=tree(*geos[r['parent']])
            for t in np.linspace(-1,1,201):
                a=pose(ss,k,dict(trim=t))
                assert not parent.overlap(tree(v@a[:3,:3].T+a[:3,3],f)),(k,t,'elevator')
            for e in (-1,-.5,0,.5,1):
                for t in (-1,-.5,0,.5,1):
                    a=pose(ss,k,dict(elevators=e,trim=t))
                    skin=tree(v@a[:3,:3].T+a[:3,3],f)
                    if key in TABS or key=='da40':
                        assert not skin.overlap(fixed),(k,t,e,'fixed tail or fuselage')
                    for j,s in ss.items():
                        if s['channel']!='rudder':continue
                        w,g=geos[j]
                        for yaw in (-1,0,1):
                            b=pose(ss,j,dict(rudder=yaw))
                            assert not skin.overlap(tree(w@b[:3,:3].T+b[:3,3],g)),(k,t,e,yaw,'rudder')
    print('PASS',key,mode,len(targets),flush=True)

if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    failed=[]
    for key in [a for a in args if not a.startswith('--')] or MODELS:
        try:check(key,'--geometry' not in args)
        except Exception as exc:
            failed.append(key)
            print('FAIL',key,type(exc).__name__,exc,flush=True)
    assert not failed,failed
