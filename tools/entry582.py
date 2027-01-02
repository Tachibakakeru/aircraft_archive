"""767 upper tracks and Type I exits. Run in background Blender against v581.
Stage the three formats in models_src/entry582, see docs/entry582.md.
"""
from pathlib import Path
import collections,sys,json,base64,math,copy,shutil
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
ROOT=Path(__file__).resolve().parents[1]
M=ROOT/'models'
OUT=ROOT/'models_src/entry582'
IDS='b762 b763 b764 b763f b763bcf'.split()
EXTRA='b772 b773 b788 b789 crj700 crj900 c909 b779 b78x cbj909 f70 f100'.split()
def points(e):
    return np.frombuffer(base64.b64decode(e['q']),'<u2').reshape(-1,3)*e['qs']+e['qo']
def tris(e):
    return np.frombuffer(base64.b64decode(e['i']),'<u4' if e['iw']==4 else '<u2').astype(int).reshape(-1,3)
def patch(e,v,f=None):
    lo=v.min(0);step=np.maximum(np.ptp(v,axis=0)/65535,1e-12)
    e.update(qo=lo.tolist(),qs=step.tolist(),q=base64.b64encode(np.rint((v-lo)/step).astype('<u2').tobytes()).decode())
    if f is not None:e.update(iw=2,i=base64.b64encode(np.array(f,'<u2').tobytes()).decode())
def baseline(k,ext):
    src=M/dict(json='',blend='blender',glb='glb')[ext]/(k+'.'+ext)
    p=OUT/'before'/src.name;p.parent.mkdir(exist_ok=True,parents=True)
    if not p.exists():shutil.copyfile(src,p)
    return p
def split_exit(s,frame,scale):
    skin=s['e'][0];v=points(skin).reshape(17,4,3);f=tris(skin)
    mid=v[0,:,0].mean();w=.610/scale;dy=1.524/scale;gap=.009/scale
    fraction=dy/np.ptp(v[:,:,1])
    def panel(x0,x1,t0,t1):
        a=v.copy()
        for j in range(4):
            for u in [1,2]:
                a[:,j,u]=np.interp(np.linspace(t0,t1,17),np.linspace(0,1,17),v[:,j,u])
        a[:,:,0]=np.where(v[:,:,0]<mid,x0,x1)
        return a.reshape(-1,3)
    left=mid-w/2;right=mid+w/2
    door=panel(left,right,0,fraction)
    patch(skin,door)
    sections=[panel(v[:,:,0].min(),left-gap,0,1),panel(right+gap,v[:,:,0].max(),0,1),
              panel(left-gap,right+gap,fraction+gap/np.ptp(v[:,:,1]),1)]
    patch(frame,np.vstack(sections),np.vstack([f+i*len(door) for i in range(3)]))
    frame['c']=skin['c']
    side=np.sign(v[0,0,2])
    return [mid,float(door[:,1].min()),float(v[0,:,2].mean()+side*.017/scale)]
def slots(faces,jobs):
    mask=np.zeros(len(faces),bool)
    c=faces.mean(axis=1)
    for _,s,_,special,disabled in jobs:
        if special or disabled:continue
        v=points(s['e'][0])
        mask|=((abs(c[:,0]-v[:,0].mean())<np.ptp(v[:,0])*.52)&(c[:,2]*v[0,2]>0)
              &(abs(c[:,1]-v[:,1].max())<.012*np.ptp(v[:,1]))&(np.ptp(faces[:,:,1],axis=1)<.0001))
    return mask
def glass(fixed,edits,k):
    # Perimeter samples start at the aft midpoint. Join opposite sides
    # at each height to follow the curvature instead of spanning the oval.
    for e in fixed:
        if not e['name'].startswith('Passenger window'):continue
        v=points(e)
        assert len(v)==30 and tris(e).max()==11
        # Port row reused across the starboard opening. Redistribute its neighbours.
        if k in ('f70','f100') and v[0,2]>0:
            x=v[:,0].mean()
            for src,dst in ({-1.139:-1.255,-.812:-.76} if k=='f70' else
                            {-.956:-1.09,-.721:-.933,-.486:-.776}).items():
                if abs(x-src)<.001:v[:,0]+=dst-x
        pairs=[(i%30,(15-i)%30) for i in range(-7,8)]
        f=np.array([t for (l,r),(u,w) in zip(pairs,pairs[1:]) for t in [(l,u,r),(r,u,w)]])
        if v[0,2]>0:f=f[:,::-1]
        patch(e,v,f);edits[e['name']]=e
def prepare(k):
    m=json.loads(baseline(k,'json').read_bytes());assert not m['meta'].get('entry582')
    by={s['id']:s for s in m['surfaces']}
    fixed=m['parts']['fuselage'];edits={};jobs=[]
    freight=k in ('b763f','b763bcf')
    label=next(c for c in m['controls'] if c['id']=='cabin_doors')
    if freight:label['label']=dict(zh='左前機組門 1L',en='Crew entry door 1L',ja='左前方乗員扉 1L')
    if k=='b764':
        m['controls'].append(dict(label,id='service_door',label=dict(zh='翼後緊急出口（Type I）',en='Aft-of-wing exit (Type I)',ja='主翼後方非常口（タイプ I）')))
    for name,s in by.items():
        if not name.startswith('door') or not name.endswith(('_L','_R')):continue
        arm=by[s['parent']];e=arm['e'].pop();skin=s['e'][0];v=points(skin)
        mid=v[:,0].mean();side=np.sign(v[0,2]);hi=v[:,1].max();lo=v[:,1].min();h=hi-lo
        scale={'b762':48.51,'b763':54.94,'b764':61.37,'b763f':54.94,'b763bcf':54.94}[k]/12
        emergency=k=='b764' and name.startswith('door2')
        inactive=freight and name!='door0_L'
        jobs.append((arm,s,e,emergency,inactive))
        if inactive:
            fixed.append(skin)
            m['surfaces'].remove(arm);m['surfaces'].remove(s)
            continue
        arm.update(ax=[1,0,0],angle=0.)
        s.update(ax=[1,0,0])
        if emergency:
            s['channel']=arm['channel']='service_door'
            s['pv']=split_exit(s,e,scale)
            fixed.append(e);edits[skin['name']]=skin
            arm.update(travel=[0,.014*h,side*.095*h],motion=[[0,0],[.2,1],[1,1]])
            s.update(angle=side*math.radians(157),start=.14)
        else:
            # Inward release before the lower rollers rise. Solve an effective
            # track centre from the sill and crown constraints for each door.
            angle=-side*math.radians(49.2)
            c,t=math.cos(angle),math.sin(angle)
            r=np.array([[c,-t],[t,c]])
            yz=v[:,1:]@r.T
            off=np.array([hi+.009*h-yz[:,0].min(),side*(.037*h-(side*yz[:,1]).min())])
            pivot=np.linalg.solve(np.eye(2)-r,off)
            s.update(pv=[mid,*pivot.tolist()],angle=angle,start=.14)
            arm.update(travel=[0,.005*h,-side*.096*h],motion=[[0,0],[.18,1],[.68,.85],[1,0]])
            # Move the top reveal into a narrow header. Leave a track slot behind it.
            for deck in fixed:
                if deck['name']=='Entry deck '+name+'.001':
                    a=points(deck);z0=side*(side*a[:,2]).max()
                    a[:,2]=z0+.006*(a[:,2]-z0)
                    patch(deck,a);edits[deck['name']]=deck
            # Reuse the external swing arm as an interior cross-member.
            a=points(e);a-=a.mean(0);a*=.64
            a+=np.array([mid,lo+.055*h,side*((side*v[:8,2]).min()-.022*h)])
            patch(e,a);s['e'].append(e)
        edits[e['name']]=e
    shell=next(e for e in fixed if e['name']=='Pressure shell')
    f=tris(shell);slot=slots(points(shell)[f],jobs)
    assert 5<=slot.sum()<=60
    patch(shell,points(shell),f[~slot])
    glass(fixed,edits,k)
    m['meta']['entry582']=True
    return m,jobs,edits
def fraction(s,v):
    if 'motion' in s:return np.interp(v,*zip(*s['motion']))
    return np.clip((v-s['start'])/(1-s['start']),0,1)

def append(g,b,arr,typ='VEC3'):
    arr=np.array(arr,dtype='<f4' if typ!='SCALAR' else '<u2')
    assert len(b)%4==0
    g['bufferViews'].append(dict(buffer=0,byteOffset=len(b),byteLength=arr.nbytes))
    b.extend(arr.tobytes());b.extend(bytes(-len(b)%4))
    g['accessors'].append(dict(bufferView=len(g['bufferViews'])-1,componentType=5123 if typ=='SCALAR' else 5126,
                              count=len(arr),type=typ,min=arr.min(0).reshape(-1).tolist(),max=arr.max(0).reshape(-1).tolist()))
    return len(g['accessors'])-1
def mesh(g,b,node,mat,v,f,smooth):
    u=v[f];fn=np.cross(u[:,1]-u[:,0],u[:,2]-u[:,0])
    assert np.linalg.norm(fn,axis=1).min()>1e-10
    if smooth:
        normal=np.zeros_like(v)
        for i in range(3):np.add.at(normal,f[:,i],fn)
    else:
        v=u.reshape(-1,3);f=np.arange(len(v)).reshape(-1,3)
        normal=np.repeat(fn,3,axis=0)
    normal/=np.linalg.norm(normal,axis=1)[:,None]
    assert np.isfinite(normal).all()
    assert sum(n.get('mesh')==node['mesh'] for n in g['nodes'])==1
    g['meshes'][node['mesh']]=dict(name=node['name'],primitives=[dict(material=mat,indices=append(g,b,f.ravel(),'SCALAR'),
        attributes=dict(POSITION=append(g,b,v),NORMAL=append(g,b,normal)))])
def xyz(a):
    return [a[0],-a[2],a[1]]

def bake(k):
    import bpy,bmesh
    from mathutils import Matrix
    from power578 import write,open_scene,curves,glb,accessor,put_json
    m,jobs,edits=prepare(k)
    out=OUT/k;out.mkdir(exist_ok=True)
    sc=open_scene(baseline(k,'blend'));fps=sc.render.fps/sc.render.fps_base
    g,b=glb(baseline(k,'glb'));b=bytearray(b)
    nodes=g['nodes'];ix={n['name']:i for i,n in enumerate(nodes)}
    prefix='Panel ' if k=='b763bcf' else ''
    roots=g['scenes'][0]['nodes'];anim,=g['animations']
    arm=jobs[0][0]
    scale=nodes[ix[arm['id']]]['translation'][0]/arm['pv'][0]
    def obj(i):return bpy.data.objects[nodes[i]['name']]
    def prim(i):return g['meshes'][nodes[i]['mesh']]['primitives'][0]
    def link(i,parent,loc):
        n=nodes[i];o=obj(i);n['translation']=loc.tolist()
        o.parent=None if parent is None else obj(parent)
        o.matrix_parent_inverse=Matrix.Identity(4)
        o.location=xyz(loc)
        o.animation_data_clear();o.rotation_mode='AXIS_ANGLE';o.rotation_axis_angle=(0,1,0,0)
        n.pop('rotation',None)
        if 'mesh' in n:
            if parent is None:n.setdefault('extras',{}).pop('joint',None);o.pop('joint',None)
            else:n.setdefault('extras',{})['joint']=o['joint']=obj(parent).name
    # Remove only the interior horizontal infill, retaining UVs on the outer skin.
    shell=ix[prefix+'Pressure shell'];p=prim(shell);ac=g['accessors'][p['indices']]
    v=accessor(g,b,p['attributes']['POSITION'],3).copy()/scale
    offset=ac.get('byteOffset',0)+g['bufferViews'][ac['bufferView']].get('byteOffset',0)
    f=np.frombuffer(b,'<u2' if ac['componentType']==5123 else '<u4',ac['count'],offset).reshape(-1,3)
    mask=slots(v[f],jobs);assert 5<=mask.sum()<=60,(k,mask.sum())
    kept=f[~mask];f[:len(kept)]=kept;del f
    ac.update(count=kept.size,min=[int(kept.min())],max=[int(kept.max())])
    data=obj(shell).data;bm=bmesh.new();bm.from_mesh(data)
    groups=collections.defaultdict(list)
    for face in bm.faces:groups[len(face.verts)].append(face)
    remove=[]
    for fs in groups.values():
        a=np.array([[(u.co.x,u.co.z,-u.co.y) for u in face.verts] for face in fs])/scale
        remove.extend(fs[i] for i in np.flatnonzero(slots(a,jobs)))
    assert sum(len(face.verts)-2 for face in remove)==mask.sum(),(k,len(remove),mask.sum())
    bmesh.ops.delete(bm,geom=remove,context='FACES_ONLY')
    bm.to_mesh(data);bm.free();data.update()
    tests=[]
    for arm,s,e,emergency,inactive in jobs:
        ai,si=ix[arm['id']],ix[s['id']];ei=ix[prefix+e['name']]
        skin=ix[prefix+s['e'][0]['name']]
        sm,=[anim['samplers'][c['sampler']]for c in anim['channels']if c['target']['node']==si and c['target']['path']=='rotation']
        anim['channels']=[c for c in anim['channels']if c['target']['node'] not in (si,ai)]
        if inactive:
            roots.remove(ai);roots.append(skin);link(skin,None,np.zeros(3))
            for i in [*nodes[si]['children'],ei,si,ai]:
                if i!=skin:
                    bpy.data.objects.remove(obj(i),do_unlink=True)
                    nodes[i]={'name':'Retired '+nodes[i]['name']}
            continue
        frames=np.rint(accessor(g,b,sm['input'],1).ravel()*fps).astype(int)
        q=accessor(g,b,sm['output'],4).copy()
        progress=2*np.arctan2(abs(q[:,1]),abs(q[:,3]))/math.radians(151)
        assert abs(progress.max()-1)<.0005,(k,progress.max(),q[progress.argmax()])
        progress=np.clip(progress.astype(float),0,1)
        fc=next(c for c in curves(obj(si)) if c.data_path=='rotation_axis_angle' and c.array_index==0)
        assert max(abs(abs(fc.evaluate(int(t))/math.radians(151))-r)for t,r in zip(frames,progress))<.001
        ap=np.array(arm['pv'])*scale;sp=np.array(s['pv'])*scale
        assert np.allclose(nodes[ai]['translation'],ap,atol=1e-5)
        link(ai,None,ap);link(si,ai,sp-ap);nodes[ai]['children']=[si]
        if emergency:
            roots.append(ei);link(ei,None,np.zeros(3))
            obj(ei).data.materials[0]=obj(skin).data.materials[0]
            prim(ei)['material']=prim(skin)['material']
        else:nodes[si]['children'].append(ei)
        for i in nodes[si]['children']:link(i,si,-sp)
        trans=ap+fraction(arm,progress)[:,None]*np.array(arm['travel'])*scale
        theta=fraction(s,progress)*s['angle']
        quat=np.zeros_like(q);quat[:,0]=np.sin(theta/2);quat[:,3]=np.cos(theta/2)
        for i,attr,values,track,path in [(ai,'location',[xyz(a) for a in trans],trans,'translation'),
                                         (si,'rotation_axis_angle',[(t,1,0,0)for t in theta],quat,'rotation')]:
            o=obj(i);o['channel']=nodes[i].setdefault('extras',{})['channel']=s['channel']
            for t,val in zip(frames,values):
                setattr(o,attr,val);o.keyframe_insert(data_path=attr,frame=int(t))
            for c in curves(o):
                for pt in c.keyframe_points:pt.interpolation='LINEAR'
            anim['channels'].append(dict(sampler=len(anim['samplers']),target=dict(node=i,path=path)))
            anim['samplers'].append(dict(input=sm['input'],output=append(g,b,track,'VEC'+str(track.shape[1])),interpolation='LINEAR'))
            tests.append((i,attr,frames,np.array(values),track))
    for name,e in edits.items():
        i=ix[prefix+name];o=obj(i);v=points(e)*scale;f=tris(e)
        assert o.data.users==1
        o.data.clear_geometry();o.data.from_pydata([xyz(a) for a in v],[],f.tolist());o.data.update()
        if name.startswith('Passenger window'):
            for face in o.data.polygons:face.use_smooth=True
        mesh(g,b,nodes[i],prim(i)['material'],v,f,name.startswith('Passenger window'))
    sc.frame_set(1);bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(out/(k+'.blend')),compress=True)
    g['buffers'][0]['byteLength']=len(b)
    write(out/(k+'.glb'),g,b);put_json(out/(k+'.json'),m)
    open_scene(out/(k+'.blend'));g,b=glb(out/(k+'.glb'));anim,=g['animations']
    for i,attr,frames,values,track in tests:
        c=next(c for c in anim['channels'] if c['target']['node']==i)
        q=accessor(g,b,anim['samplers'][c['sampler']]['output'],track.shape[1])
        assert np.allclose(q,track,atol=3e-6)
        fc=sorted((c for c in curves(obj(i))if c.data_path==attr),key=lambda c:c.array_index)
        assert np.allclose([[c.evaluate(int(t))for c in fc]for t in frames],values,atol=5e-6)
    print('OK582',k,len(tests)//2,len(frames),flush=True)
def bake_glass(k):
    import bpy
    from power578 import write,open_scene,glb,accessor,put_json
    out=OUT/k;out.mkdir(exist_ok=True)
    m=json.loads(baseline(k,'json').read_bytes())
    panes=[e for e in m['parts']['fuselage'] if e['name'].startswith('Passenger window')]
    sc=open_scene(baseline(k,'blend'))
    g,b=glb(baseline(k,'glb'));b=bytearray(b)
    nodes=[n for n in g['nodes'] if 'Passenger window' in n['name']]
    assert len(nodes)==len(panes)
    def old(n):
        p=g['meshes'][n['mesh']]['primitives'][0]
        return accessor(g,b,p['attributes']['POSITION'],3).copy()
    coords=[old(n) for n in nodes]
    centers=np.array([v.mean(0) for v in coords])
    src=np.array([points(e)[:12].mean(0)for e in panes])
    scale=np.ptp(centers[:,0])/np.ptp(src[:,0])
    d=np.linalg.norm(centers[:,None]-src[None]*scale,axis=2)
    match=d.argmin(0)
    assert len(set(match))==len(panes) and np.max(d.min(0))<.001,(k,scale,d.min(0).max())
    for e,idx in zip(panes,match):
        assert np.max(np.min(np.linalg.norm(coords[idx][:,None]-points(e)[None]*scale,axis=2),axis=1))<.001
    glass(panes,{},k)
    for e,idx in zip(panes,match):
        n=nodes[idx];o=bpy.data.objects[n['name']]
        v=points(e)*scale;f=tris(e)
        assert o.data.users==1 and not n.get('translation')
        o.data.clear_geometry();o.data.from_pydata([xyz(a) for a in v],[],f.tolist());o.data.update()
        for p in o.data.polygons:p.use_smooth=True
        mesh(g,b,n,g['meshes'][n['mesh']]['primitives'][0]['material'],v,f,True)
    m['meta']['glass582']=True
    sc.frame_set(1);bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(out/(k+'.blend')),compress=True)
    g['buffers'][0]['byteLength']=len(b)
    write(out/(k+'.glb'),g,b);put_json(out/(k+'.json'),m)
    print('OK582 glass',k,len(panes),scale*12,flush=True)
if __name__=='__main__':
    for k in IDS:bake(k)
    for k in EXTRA:bake_glass(k)
