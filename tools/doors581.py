"""Blender -b --python-exit-code 1 -P tools/doors581.py [-- ids...]
Stage only. Input: 6ee9c0ee with model-assets-v580, see docs/doors581.md.
"""
import sys, json, base64, math, copy
from pathlib import Path
import numpy as np
import bpy
sys.path.insert(0,str(Path(__file__).resolve().parent))
from refine_fins570 import correct,put_json,glb,accessor,name_for
from power578 import write, open_scene, curves
M=Path(__file__).resolve().parents[1]/'models'
W=M.parent/'models_src/doors581'
IDS='citation citationxls citationlat citationlong denali p180 ascend'.split()
def points(e):
    return np.frombuffer(base64.b64decode(e['q']),'<u2').reshape(-1,3)*e['qs']+e['qo']
def tris(e):
    return np.frombuffer(base64.b64decode(e['i']),'<u4' if e['iw']==4 else '<u2').reshape(-1,3).astype(int)
def pack(e,v,f):
    correct(e,v)
    e.update(iw=2,i=base64.b64encode(np.array(f,'<u2').tobytes()).decode())
def rot(v,p,a):
    c,s=np.cos(a),np.sin(a)
    return (v-p)@np.array([[1,0,0],[0,c,s],[0,-s,c]])+p
def split(s):
    # Cut the two matching skins through the same station. Reuse the two
    # superseded rung slots for the upper skins to avoid orphaning GLB nodes.
    up=dict(s,id='cabin_upper',pv=[3.47,1.165,-.658],ax=[0,1,0],angle=math.radians(-108),
            motion=[[0,0],[.56,1],[1,1]],e=[])
    s['motion']=[[0,0],[.42,0],[1,1]]
    low=[]
    remap={}
    for e in s['e']:
        name=e['name']
        if name.startswith('Hatch cabin'):
            v=points(e);f=tris(e);assert len(v)==325
            assert np.ptp(v.reshape(13,25,3)[:,:,1],axis=0).max()<1e-5
            for upper in (True,False):
                piece=dict(e);index=np.arange(len(v))%25
                face=f[np.all(index[f]>=13 if upper else index[f]<=13,axis=1)]
                ix,inv=np.unique(face.ravel(),return_inverse=True)
                part=v[ix].copy()
                part[index[ix]==13,1]+=.0014 if upper else -.0014
                pack(piece,part,inv.reshape(-1,3))
                if upper:
                    piece['name']='Upper '+name
                    remap[piece['name']]='Boarding step.00'+('3' if name.endswith('.001') else '2')
                    up['e'].append(piece)
                else:low.append(piece)
        elif name.startswith('Boarding step'):
            if name in ('Boarding step','Boarding step.001'):low.append(e)
        elif name.startswith('Coach line'):low.append(e)
        else:up['e'].append(e)
    s['e']=low
    return up,remap
def tread(e,liner,p,a,h,depth,inset):
    # Build in the deployed plane. Two supports meet the curved inner liner.
    v=points(e);x=v[:,0].mean();half=np.ptp(v[:,0])*inset
    line=rot(points(liner),p,a)
    line=line[np.argsort(-line[:,2])]
    line=line[:np.argmin(line[:,1])+1][::-1]
    z=float(np.interp(h-.028,line[:,1],line[:,2]))
    if depth/p[1]>.23:
        rank=round((1-h/p[1])*5)-1
        z=min(z,np.interp(p[1]*.8-.028,line[:,1],line[:,2])-rank*depth)
    verts=[];faces=[]
    def prism(x0,x1,profile):
        # positive winding in y,z
        start=len(verts);n=len(profile)
        for xx in (x0,x1):verts.extend((xx,y,z)for y,z in profile)
        for i in range(1,n-1):
            faces.extend([(start,start+i+1,start+i),(start+n,start+n+i,start+n+i+1)])
        for i in range(n):
            l=start+i;r=start+(i+1)%n
            faces.extend([(l,r,r+n),(l,r+n,l+n)])
    b=.007
    prism(x-half,x+half,[(h-.021,z-depth+b),(h-b,z-depth+b),(h,z-depth+2*b),
                         (h,z),(h-.021,z)])
    for side in (-1,1):
        mid=x+side*half*.83
        end=z-depth*.75
        y=float(np.interp(end,line[:,2],line[:,1]))
        y=max(.014,min(h-.026,y-.003))
        prism(mid-.009,mid+.009,[(y,end),(h-.021,end),(h-.021,z-.01)])
    pack(e,rot(np.array(verts),p,-a),faces)
def update(k,m):
    s=next(s for s in m['surfaces'] if s.get('channel')=='cabin_doors')
    assert not m['meta'].get('doors581')
    old=s['angle'];p=np.array(s['pv']);edits={};remap={};upper=None
    if k=='p180':
        upper,remap=split(s);m['surfaces'].append(upper)
        for e in [*s['e'],*upper['e']]:
            if 'Hatch cabin' in e['name']:edits[e['name']]=e
    v=np.vstack([points(e) for e in s['e'] if not e['name'].startswith('Boarding step')])
    a=-abs(old)
    while rot(v,p,a)[:,1].min()<.009:
        a+=math.radians(.05)
        assert a< -math.pi/2
    s['angle']=a*np.sign(s['ax'][0])
    if k!='denali':
        steps=[e for e in s['e'] if e['name'].startswith('Boarding step')]
        assert len(steps)==(2 if upper else 4)
        for i,e in enumerate(steps,1):
            tread(e,s['e'][1],p,a,p[1]*(1-i/(len(steps)+1)),p[1]*(.215 if upper else .255),
                  .38 if k in ('citationlat','citationlong') else .49)
            edits[e['name']]=e
    m['meta']['doors581']=True
    return s,upper,remap,edits,old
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
def baseline(k,ext):
    original=W/'before'/(k+'.'+ext)
    if original.exists():return original
    return M/({'json':'','blend':'blender','glb':'glb'}[ext])/original.name
def bake(k):
    m=json.loads(baseline(k,'json').read_bytes())
    s,upper,remap,edits,old=update(k,m)
    sc=open_scene(baseline(k,'blend'));fps=sc.render.fps/sc.render.fps_base
    g,b=glb(baseline(k,'glb'));nodes=g['nodes'];anim,=g['animations']
    ix=next(i for i,n in enumerate(nodes) if n.get('name')==s['id'])
    base=nodes[ix];scale=base['translation'][0]/s['pv'][0]
    assert np.allclose(np.array(s['pv'])*scale,base['translation'],atol=1e-5)
    sm,=[anim['samplers'][c['sampler']] for c in anim['channels'] if c['target']['node']==ix and c['target']['path']=='rotation']
    assert sum(anim['samplers'][c['sampler']]['output']==sm['output'] for c in anim['channels'])==1
    times=accessor(g,b,sm['input'],1).ravel().copy()
    frames=np.rint(times*fps).astype(int)
    raw=accessor(g,b,sm['output'],4).copy()
    assert abs(raw[:,1:3]).max()<1e-5
    travel=2*np.arctan2(abs(raw[:,0]),raw[:,3])/abs(old)
    if k=='denali':
        # Earlier GLB/Blender bake used a slightly different full travel.
        old*=float(travel.max());travel/=travel.max()
    assert abs(travel.max()-1)<.001
    obj=bpy.data.objects[s['id']]
    fc=next(c for c in curves(obj) if c.data_path=='rotation_axis_angle' and c.array_index==0)
    assert max(abs(abs(fc.evaluate(int(t))/old)-r)for t,r in zip(frames,travel))<.0002
    byname={nodes[j]['name']:j for j in base['children']}
    def material(n):
        o=nodes[byname[name_for(k,n)]]
        return g['meshes'][o['mesh']]['primitives'][0]['material'],bpy.data.objects[o['name']].data.materials[0]
    if upper:
        par=bpy.data.objects.new(upper['id'],None)
        obj.users_collection[0].objects.link(par)
        par['channel']=upper['channel'];par.rotation_mode='AXIS_ANGLE'
        tr=np.array(upper['pv'])*scale;par.location=xyz(tr)
        uidx=len(nodes);new=dict(name=upper['id'],translation=tr.tolist(),children=[],extras=dict(channel=upper['channel']))
        nodes.append(new);g['scenes'][0]['nodes'].append(uidx)
        for e in upper['e']:
            name=e['name'];j=byname[name_for(k,remap.get(name,name))]
            base['children'].remove(j);new['children'].append(j)
            n=nodes[j];item=bpy.data.objects[n['name']]
            item.parent=par;item.location=-par.location;n['translation']=(-tr).tolist()
            item.name=n['name']=name_for(k,name)
            byname[n['name']]=j
    for name,e in edits.items():
        item=bpy.data.objects[name_for(k,name)];n=nodes[byname[item.name]]
        mat,bm=material(name.removeprefix('Upper '))
        v=points(e)*scale;f=tris(e);smooth='Hatch' in name
        oldmesh=item.data
        me=bpy.data.meshes.new(item.name);me.from_pydata([xyz(q) for q in v],[],f.tolist());me.materials.append(bm)
        for poly in me.polygons:poly.use_smooth=smooth
        me.update();item.data=me
        if oldmesh.users==0:bpy.data.meshes.remove(oldmesh)
        mesh(g,b,n,mat,v,f,smooth)
    for sf in ([s,upper] if upper else [s]):
        ob=bpy.data.objects[sf['id']]
        norm=np.interp(travel,*zip(*sf.get('motion',[[0,0],[1,1]])))
        theta=norm*sf['angle']
        if sf==s and not upper:
            for pt in fc.keyframe_points:
                l,r=pt.handle_left.y,pt.handle_right.y;ratio=s['angle']/old
                pt.co.y*=ratio;pt.handle_left.y=l*ratio;pt.handle_right.y=r*ratio
            fc.update()
        else:
            if sf==s:
                for c in list(curves(obj)):
                    assert c.data_path=='rotation_axis_angle'
                obj.animation_data_clear()
            for t,val in zip(frames,theta):
                ob.rotation_axis_angle=[val,*xyz(sf['ax'])]
                ob.keyframe_insert(data_path='rotation_axis_angle',frame=int(t))
            for c in curves(ob):
                for pt in c.keyframe_points:pt.interpolation='LINEAR'
        q=np.column_stack([np.sin(theta[:,None]/2)*sf['ax'],np.cos(theta/2)])
        if sf==s:
            accessor(g,b,sm['output'],4)[:]=q
            ac=g['accessors'][sm['output']]
            if 'min' in ac:ac.update(min=q.min(0).tolist(),max=q.max(0).tolist())
        else:
            anim['channels'].append(dict(sampler=len(anim['samplers']),target=dict(node=uidx,path='rotation')))
            anim['samplers'].append(dict(input=sm['input'],output=append(g,b,q,'VEC4'),interpolation='LINEAR'))
    g['buffers'][0]['byteLength']=len(b)
    out=W/k;out.mkdir(parents=True,exist_ok=True)
    sc.frame_set(1);bpy.context.preferences.filepaths.save_version=0
    assert 'FINISHED' in bpy.ops.wm.save_as_mainfile(filepath=str(out/(k+'.blend')),compress=True)
    write(out/(k+'.glb'),g,b);put_json(out/(k+'.json'),m)
    open_scene(out/(k+'.blend'));g,b=glb(out/(k+'.glb'));anim,=g['animations']
    total=0
    for sf in ([s,upper] if upper else [s]):
        ob=bpy.data.objects[sf['id']];cs={c.array_index:c for c in curves(ob) if c.data_path=='rotation_axis_angle'}
        ix=next(i for i,n in enumerate(g['nodes'])if n.get('name')==sf['id'])
        ch,=[c for c in anim['channels']if c['target']==dict(node=ix,path='rotation')]
        qs=accessor(g,b,anim['samplers'][ch['sampler']]['output'],4)
        for frame,q in zip(frames,qs):
            a,x,y,z=[cs[i].evaluate(int(frame)) for i in range(4)]
            assert np.max(abs(np.r_[np.sin(a/2)*np.array([x,z,-y]),np.cos(a/2)]-q))<.00005
            total+=1
        for e in sf['e']:
            if e['name'] not in edits:continue
            child=bpy.data.objects[name_for(k,e['name'])]
            assert child.parent==ob
            v=points(e)*scale
            assert np.allclose(np.array([xyz(p)for p in v]),np.array([list(p.co)for p in child.data.vertices]),atol=.00001)
            entry=next(g['nodes'][i]for i in g['nodes'][ix]['children'] if g['nodes'][i]['name']==child.name)
            pr=g['meshes'][entry['mesh']]['primitives'][0]
            pos=accessor(g,b,pr['attributes']['POSITION'],3)
            assert np.allclose(pos,v if 'Hatch' in e['name'] else v[tris(e)].reshape(-1,3),atol=.00001)
    print('VERIFIED',k,total,round(math.degrees(s['angle']),3),flush=True)
for k in (sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else IDS):
    bake(k)
