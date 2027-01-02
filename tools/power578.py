"""v578 rotor animation fix. Run Blender -b -P tools/power578.py -- [IDs].
Original files are read-only. Staged files go to models_src/power578/<id>.
Run before installing the staged files with a clean v577 source tree.
"""
import sys,json,math,struct,traceback
from pathlib import Path
import bpy
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
from sync_flight_motion import curves
from refine_fins570 import glb,accessor,put_json
ROOT=Path(__file__).resolve().parents[1]
M=ROOT/'models'
W=ROOT/'models_src/power578'
# Signed rpm follows the model's local axis. Positive X spins clockwise seen from aft.
DIRECTION={'a332':-1,'a333':-1,'a332p2f':-1,'belugaxl':-1,'a359':-1,'a35k':-1,
           'a380':-1,'a338':-1,'a339':-1,'b752':-1,'b753':-1,'a345':-1,'a346':-1,
           'erj135':-1,'erj140':-1,'erj145':-1,'c750':-1,'c750p':-1}
CLOCK=set("a359 b736 b737 b738 b739 b762 b763 b764 b772 b772er b77l b773 b77w b788 b789 crj100 crj200 crj700 crj900 crj1000 e170 e190 e195 c909 c919 a338 a339 a35k b37m b38m b39m b3xm b779 b78x b763f b77f e175 e190e2 e195e2 g400 g500 g600 g700 g800 cl3500 cl650 global5500 global6500 global7500 global8000 c909f".split())
def write(path,g,b):
    j=json.dumps(g,ensure_ascii=False,separators=(',',':')).encode()
    j+=b' '*(-len(j)%4)
    path.write_bytes(struct.pack('<4sIII4s',b'glTF',2,28+len(j)+len(b),len(j),b'JSON')+j+struct.pack('<I4s',len(b),b'BIN\0')+b)
def tracks(g,b,keys):
    a,=g['animations']
    for ch in a['channels']:
        t=ch['target'];n=g['nodes'][t['node']]
        if t['path']!='rotation' or n.get('name') not in keys:continue
        sm=a['samplers'][ch['sampler']]
        assert sm.get('interpolation','LINEAR')=='LINEAR'
        assert all(g['nodes'][c['target']['node']].get('name') in keys and c['target']['path']=='rotation'
                   for c in a['channels'] if a['samplers'][c['sampler']]['output']==sm['output'])
        yield n,sm,accessor(g,b,sm['input'],1).ravel(),accessor(g,b,sm['output'],4)
def open_scene(p):
    bpy.ops.wm.open_mainfile(filepath=str(p),load_ui=False,use_scripts=False)
    return bpy.context.scene
def bake(k):
    dest=W/k
    dest.mkdir(exist_ok=True,parents=True)
    m=json.loads((M/(k+'.json')).read_bytes())
    g,b=glb(M/'glb'/(k+'.glb'))
    sc=open_scene(M/'blender'/(k+'.blend'))
    fps=sc.render.fps/sc.render.fps_base
    fans={s['id']:s for s in m['surfaces'] if s.get('rpm')}
    assert len(fans) in (2,3,4)
    touched={}
    expected={}
    for n,sm,t,q in tracks(g,b,fans):
        name=n['name'];s=fans[name];ob=bpy.data.objects[name]
        assert ob.rotation_mode=='AXIS_ANGLE'
        cs={c.array_index:c for c in curves(ob) if c.data_path=='rotation_axis_angle'}
        fc=cs[0];ax=np.array(s['ax'],float);ax/=np.linalg.norm(ax)
        frames=np.rint(t*fps)
        assert np.max(abs(frames-t*fps))<.002
        angles=np.array([fc.evaluate(f) for f in frames])
        assert abs(angles[0])<1e-5
        speed=np.abs(np.diff(angles)/np.diff(frames)).max()*fps
        if k in DIRECTION:s['rpm']=abs(s['rpm'])*DIRECTION[k]*int(np.sign(ax[0]))
        scale=(abs(s['rpm'])*math.tau/60/speed if k in CLOCK else 1.0)
        assert (speed>math.pi*fps)==(k in CLOCK),(k,speed,fps)
        # Match Blender axis to the decoded website axis, allowing equivalent reversed bases.
        av=np.array([cs[i].evaluate(frames[0]) for i in (1,3,2)])*[1,1,-1]
        dot=av@ax
        assert abs(abs(dot)-1)<.0001,(name,av,ax)
        scale*=np.sign(dot*s['rpm']*angles[-1])
        ob['demo_rpm']=s['rpm']
        n.setdefault('extras',{})['demo_rpm']=s['rpm']
        for p in fc.keyframe_points:
            l,r=p.handle_left.y,p.handle_right.y
            p.co.y*=scale
            p.handle_left.y=l*scale
            p.handle_right.y=r*scale
        fc.update()
        theta=np.array([fc.evaluate(f) for f in frames])*np.sign(dot)
        assert np.min(np.diff(theta)*np.sign(s['rpm']))>-.0001,(name,theta.min(),theta.max())
        assert np.max(abs(np.diff(theta)))<math.pi*.9
        out=np.column_stack([np.sin(theta[:,None]/2)*ax,np.cos(theta/2)])
        if sm['output'] in touched:assert np.allclose(out,q,atol=1e-5)
        touched[sm['output']]=name
        q[:]=out
        ac=g['accessors'][sm['output']]
        if 'min' in ac:ac.update(min=q.min(0).tolist(),max=q.max(0).tolist())
        expected[name]=theta
    assert set(expected)==set(fans)
    bpy.context.preferences.filepaths.save_version=0
    sc.frame_set(1)
    assert 'FINISHED' in bpy.ops.wm.save_as_mainfile(filepath=str(dest/(k+'.blend')),compress=True)
    write(dest/(k+'.glb'),g,b)
    if k in DIRECTION:put_json(dest/(k+'.json'),m)
    sc=open_scene(dest/(k+'.blend'))
    g,b=glb(dest/(k+'.glb'))
    total=0
    for n,sm,t,q in tracks(g,b,fans):
        name=n['name'];ob=bpy.data.objects[name];cs={c.array_index:c for c in curves(ob) if c.data_path=='rotation_axis_angle'}
        ac=np.array([[cs[i].evaluate(f) for i in (0,1,3,2)] for f in np.rint(t*fps)])
        pred=np.column_stack([np.sin(ac[:,:1]/2)*ac[:,1:]*[1,1,-1],np.cos(ac[:,0]/2)])
        assert np.max(abs(pred-q))<.00005
        assert n['extras']['demo_rpm']==ob['demo_rpm']==fans[name]['rpm']
        assert ((q[1:]*q[:-1]).sum(1)>0).all()
        total+=len(q)
    print('VERIFIED',k,len(expected),total,flush=True)
if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    errors=[]
    for k in args or sorted(CLOCK|set(DIRECTION)):
        try:bake(k)
        except Exception:
            traceback.print_exc()
            print('FAIL',k,flush=True)
            errors.append(k)
    assert not errors,errors
