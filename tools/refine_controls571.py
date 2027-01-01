"""Fit skin boundaries to the v570 rig. Run with Blender, see docs/controls571.md."""
import sys, struct, json, re
from pathlib import Path
import numpy as np
import bpy
sys.path.insert(0,str(Path(__file__).resolve().parent))
from refine_fins570 import M,ROOT,glb,geometry,correct,load,put_json,accessor
W=ROOT/'models_src/controls571'
BAE='b461 bae146 b463 rj70 rj85 rj100'.split()
TAIL=BAE+['b717','dc10','md11','sf34']
SPAR='a342 a343 a345 a346 a359 a380 a338 a339 a35k b744 b762 b779 b78x tu214 il963'.split()
ROLL='f8x emb203 a300b2 a300b4 dhc6300g dhc6-400'.split()
FIT='b731 b732 atr72 atr72f l410uvp fireboss ssj100 p180 pac750'.split()
IDS=FIT+TAIL+ROLL+SPAR

def groups(m):
    for p,es in m['parts'].items():
        for e in es:yield p,e
    for s in m['surfaces']:
        for e in s['e']:yield s['id'],e

def shorten(v,dimension,amount):
    # Move the end station along its existing edges, preserving hinge rake.
    z=np.abs(v[:,dimension]);span=np.ptp(z)
    inner=z<z.min()+.001;outer=z>z.max()-.001
    lo=v[inner];hi=v[outer]
    edge=lo if amount>0 else hi
    other=hi if amount>0 else lo
    d=np.clip(1-abs(z-abs(edge[0,dimension]))/span,0,1)
    v[:,dimension]+=np.sign(v[:,dimension])*d*amount
    for c in [0,1]:
        u=(v[:,c]-edge[:,c].min())/max(np.ptp(edge[:,c]),1.e-6)
        v[:,c]+=abs(amount)/span*d*(other[:,c].min()-edge[:,c].min()+u*(np.ptp(other[:,c])-np.ptp(edge[:,c])))

def lip(v,ratio=0,add=0,front=False):
    # Continuous section across inset stations, including root cutouts.
    z=abs(v[:,2]);x=v[:,0]
    start=v[z<z.min()+.0005,0];end=v[z>z.max()-.0005,0]
    t=(z-z.min())/np.ptp(z)
    l=start.min()*(1-t)+end.min()*t
    h=start.max()*(1-t)+end.max()*t
    # Affine spanwise shear preserves even long thin triangulated caps.
    # Do not bend a planar cap by applying a nonlinear chord multiplier.
    factor=ratio+add/max(np.ptp(start),np.ptp(end))
    x+=(x-(l if front else h))*factor

def warp(k,group,n,v):
    x,y,z=v.T
    if k in ('b731','b732') and re.match('elevator_[LR]\\.',n):
        shorten(v,2,.115 if k=='b731' else .104)
    elif k=='l410uvp' and n.startswith('aileron_'):
        shorten(v,2,-.236)
    elif k=='fireboss' and n=='Auxiliary fin':
        # Preserve the apex and forward edge, free the elevator arc.
        x+=.151*np.clip((-4.54-x)/.66,0,1)**1.65
    elif k=='ssj100' and re.match('flap_[LR]_0\\.',n):
        shorten(v,2,.18)
    elif k=='pac750' and n.startswith('Fowler flap'):
        shorten(v,2,.115)
    elif k=='pac750' and n=='Main strut boot':
        x+=.054*np.clip((.507-x)/.359,0,1)**2
    elif k=='p180' and n=='Forward flap':
        shorten(v,2,.155)
    elif k=='p180' and n=='Forward lifting surface':
        # Smooth nose section continues into a finite trailing edge ahead of flap.
        x+=.156*np.clip((4.568-x)/.448,0,1)**2
    elif k in ['atr72','atr72f'] and group=='engine' and re.match('wing.inner[01]/(cylinder|engine)',n) and x.min()<.44:
        # Keep exhaust axes and the forward nacelle. Pull in the aft lip only.
        x+=.181*np.clip((.86-x)/.592,0,1)**2
    elif k in BAE and n in ('Stabilizer','Stabilizer.001'):
        lip(v,.057)
    elif k in TAIL and n.startswith('Horizontal stabilizer'):
        lip(v,{'dc10':.046,'md11':.046,'b717':.038,'sf34':.033}[k])
    elif k in SPAR and n.startswith('Rear spar '):
        # Distance from aft spar edge to flap nose, in normalised units.
        lip(v,add={'il963':.029,'tu214':.019,'a380':.025,'b762':.023,'b744':.021}.get(k,.018))
    elif k=='f8x' and n.startswith('Outboard spar'):
        lip(v,add=.003)
    elif k=='emb203' and n.startswith('Outboard box'):
        lip(v,add=.009)
    elif k in ['a300b2','a300b4'] and n.startswith('Outboard low speed aileron'):
        lip(v,.064,front=True)
    elif k in ['dhc6300g','dhc6-400'] and group.startswith('droop_') and n.startswith(('Fore flap','Upper paint')):
        lip(v,add=.008)
    else:return False
    return True

def shape(k,m):
    entries=[]
    for group,e in groups(m):
        v,f=geometry([e]);w=v.copy()
        if warp(k,group,e['name'],w):
            correct(e,w)
            final=geometry([e])[0]
            def faces(vertices):
                a,b,c=vertices[f].transpose(1,0,2)
                return np.cross(b-a,c-a)
            old,new=faces(v),faces(final)
            assert np.all(np.sum(old*new,axis=1)>=0),(k,e['name'],'reversed')
            assert np.all(np.linalg.norm(new,axis=1)>=.1*np.linalg.norm(old,axis=1)),(k,e['name'],'collapsed')
            entries.append((group,e['name'],v,final))
    assert entries,k
    m['meta']['controls571']=[n for _,n,_,_ in entries]
    return entries

def locate(q,v):
    # glTF splits vertices along UV seams and sharp edges.
    idx=np.concatenate([np.sum((chunk[:,None,:]-v[None,:,:])**2,axis=2).argmin(1)
                        for chunk in np.array_split(q,1+len(q)//128)])
    err=np.max(np.linalg.norm(q-v[idx],axis=1))
    assert err<.00012,err
    return idx

def normals(q,faces):
    a,b,c=q[faces].transpose(1,0,2)
    out=np.zeros_like(q)
    nn=np.cross(b-a,c-a)
    for i in faces.T:np.add.at(out,i,nn)
    return out/np.maximum(1.e-15,np.linalg.norm(out,axis=1,keepdims=True))

def adjust(g,buf,p,before,after,scale,write,used):
    ix=p['attributes']['POSITION']
    assert ix not in used
    used.add(ix)
    pos=accessor(g,buf,ix,3)
    src=before if write else after
    old=pos.astype(float)/scale
    i=locate(old,src)
    if not write:return
    new=old+(after-before)[i]
    if 'NORMAL' in p['attributes']:
        nm=accessor(g,buf,p['attributes']['NORMAL'],3)
        ac=g['accessors'][p['indices']]
        vw=g['bufferViews'][ac['bufferView']]
        faces=np.frombuffer(buf,{5121:'u1',5123:'<u2',5125:'<u4'}[ac['componentType']],ac['count'],
                            vw.get('byteOffset',0)+ac.get('byteOffset',0)).reshape(-1,3)
        a=normals(old,faces);b=normals(new,faces)
        # Rotate the original custom normals by the local section change.
        u=np.cross(a,b)
        d=np.sum(a*b,axis=1,keepdims=True)
        if np.min(d)<-.99:
            # At a two-sided skin the incident face vectors can cancel.
            # Preserve opposite normals using the analytic inverse transpose.
            assert np.min(before[:,0])>.26 and np.max(before[:,0])<1.89
            w=nm.copy()
            w[:,0]/=1-2*.181/.592*np.clip((.86-old[:,0])/.592,0,1)
        else:
            t=np.cross(u,nm)
            w=nm+t+np.cross(u,t)/(1+d)
        nm[:]=w/np.maximum(1.e-12,np.linalg.norm(w,axis=1,keepdims=True))
    pos[:]=new*scale
    g['accessors'][ix].update(min=pos.min(0).tolist(),max=pos.max(0).tolist())

def sync(k,write):
    dest=W/k
    dest.mkdir(exist_ok=True,parents=True)
    m=load(M/(k+'.json'))
    assert 'controls571' not in m['meta']
    entries=shape(k,m)
    blend=k+'.blend';file=k+'.glb'
    g,buf=glb((M/'glb' if write else dest)/file)
    nodes={n['name']:n for n in g['nodes'] if 'name'in n}
    bpy.ops.wm.open_mainfile(filepath=str((M/'blender' if write else dest)/blend),load_ui=False,use_scripts=False)
    scene=bpy.context.scene
    scene.frame_set(1)
    scales=[]
    for s in m['surfaces']:
        if s.get('parent') or s['id'] not in nodes:continue
        pv=np.array(s['pv'])
        if np.linalg.norm(pv)>.3 and 'translation' in nodes[s['id']]:
            scales.append(np.dot(pv,nodes[s['id']]['translation'])/np.dot(pv,pv))
    scale=float(np.median(scales))
    assert scale>0
    used=set();seen=set()
    for group,n,v,w in entries:
        src=v if write else w
        choices=[]
        for ob in bpy.data.objects:
            if ob.type!='MESH' or ob.name in seen or len(ob.data.vertices)!=len(src):continue
            q=np.array([x.co[:] for x in ob.data.vertices])[:,[0,2,1]]*[1,1,-1]/scale
            err=max(np.max(abs(q.min(0)-src.min(0))),np.max(abs(q.max(0)-src.max(0))))
            choices.append((err,ob.name,q))
        choices.sort(key=lambda x:x[:2])
        assert choices and choices[0][0]<.00012,(k,n,len(src),scale,[c[:2]for c in choices[:2]])
        err,name,q=choices[0]
        ob=bpy.data.objects[name];seen.add(name)
        assert ob.data.users==1,(name,ob.data.users)
        i=locate(q,src)
        if write:
            new=((q+(w-v)[i])[:,[0,2,1]]*[1,-1,1]*scale).astype('f')
            ob.data.vertices.foreach_set('co',new.ravel())
            ob.data.update()
        for p in g['meshes'][nodes[name]['mesh']]['primitives']:adjust(g,buf,p,v,w,scale,write,used)
    if write:
        put_json(dest/(k+'.json'),m)
        h=json.dumps(g,separators=(',',':'),ensure_ascii=False).encode()
        h+=b' '*(-len(h)%4)
        (dest/file).write_bytes(struct.pack('<4sIIII',b'glTF',2,28+len(h)+len(buf),len(h),0x4e4f534a)+h+struct.pack('<II',len(buf),0x004e4942)+buf)
        bpy.context.preferences.filepaths.save_version=0
        assert 'FINISHED' in bpy.ops.wm.save_as_mainfile(filepath=str(dest/blend),compress=True)
    else:
        orig,raw=glb(M/'glb'/file)
        for field in ['nodes','animations','materials','meshes','skins']:
            assert orig.get(field)==g.get(field)
        assert load(dest/(k+'.json'))==m
    print('STAGED' if write else 'VERIFIED',k,len(entries),flush=True)

if __name__=='__main__':
    import traceback
    selected=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else IDS
    failed=[]
    for k in selected:
        try:
            sync(k,True)
            sync(k,False)
        except Exception:
            traceback.print_exc()
            failed.append(k)
    if failed:raise RuntimeError(failed)
