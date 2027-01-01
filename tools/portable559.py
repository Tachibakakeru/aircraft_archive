"""Synchronous v2/Blender/glTF export. Preserve the rest of the aircraft,
including the original UVs, interior, and non-reverser animation samplers.
"""
from pathlib import Path
import json,struct
import bpy
from mathutils import Vector,Quaternion
from refine_reversers557 import geometry,read_motion,transform,np

def recipe(e):
    _,tracks=read_motion(e.raw)
    for s in e.old:
        if s['angle']!=0:
            ts,q=tracks[s['id'],'rotation']
            t=2*np.arctan2(np.linalg.norm(q[:,:3],axis=1),abs(q[:,3]))/abs(s['angle'])
        else:
            key=s['id']+'.001' if e.k=='an225' else s['id'] if 'travel' in s else e.prefix+next(x['name'] for x in s['e'] if x.get('slide'))
            ts,p=tracks[key,'translation']
            t=(p[:,0]-p[0,0])/e.setback(s)[0]
        if max(t)>.8:break
    assert t.min()>-.005 and .8<t.max()<1.01,(e.k,t.min(),t.max())
    values=np.clip(t,0.,1.)
    values=np.where(values<1e-5,0.,np.where(values>.99999,1.,values))
    return ts,values

def compact(g,raw,names):
    """Prune replaced nodes, meshes and samplers. All references are remapped."""
    assert 'skins' not in g
    def select(objs,keys):
        keys=sorted(set(keys))
        return [objs[i]for i in keys],{old:new for new,old in enumerate(keys)}
    nodes=g['nodes']
    g['nodes'],ni=select(nodes,[i for i,n in enumerate(nodes)if n['name']not in names])
    assert len(nodes)-len(ni)==len(names), names-set(x['name'] for x in nodes)
    for scene in g['scenes']:scene['nodes']=[ni[x]for x in scene['nodes']if x in ni]
    g['meshes'],mi=select(g['meshes'],[n['mesh'] for n in g['nodes'] if 'mesh' in n])
    for n in g['nodes']:
        if 'mesh'in n:n['mesh']=mi[n['mesh']]
        if 'children'in n:
            ch=[ni[x]for x in n.pop('children') if x in ni]
            if ch:n['children']=ch
    refs=[]
    for anim in g['animations']:
        anim['channels']=[c for c in anim['channels']if c['target']['node']in ni]
        anim['samplers'],sm=select(anim['samplers'],[c['sampler'] for c in anim['channels']])
        for c in anim['channels']:
            c['target']['node']=ni[c['target']['node']]
            c['sampler']=sm[c['sampler']]
        for a in anim['samplers']:refs.extend([(a,'input'),(a,'output')])
    for mesh in g['meshes']:
        for prim in mesh['primitives']:
            if 'indices'in prim:refs.append((prim,'indices'))
            for attrs in [prim['attributes']]+prim.get('targets',[]):
                refs.extend((attrs,key)for key in attrs)
    g['accessors'],ai=select(g['accessors'],[a[key]for a,key in refs])
    for a,key in refs:a[key]=ai[a[key]]
    ref=[a for a in g['accessors']+g.get('images',[]) if 'bufferView'in a]
    g['bufferViews'],vi=select(g['bufferViews'],[a['bufferView'] for a in ref])
    for a in ref:a['bufferView']=vi[a['bufferView']]
    offset=28+struct.unpack_from('<I',raw,12)[0]
    blob=bytearray()
    for view in g['bufferViews']:
        start=offset+view.get('byteOffset',0)
        view['byteOffset']=len(blob)
        blob+=raw[start:start+view['byteLength']]
        blob+=bytes(-len(blob)%4)
    return blob

def keys(ob,frames,data,path):
    setattr(ob,path,data[0])
    ob.keyframe_insert(data_path=path,frame=frames[0])
    ad=ob.animation_data
    bag=ad.action.layers[0].strips[0].channelbag(ad.action_slot)
    for c in bag.fcurves:
        if c.data_path!=path:continue
        c.keyframe_points.add(len(frames)-1)
        c.keyframe_points.foreach_set('co',np.column_stack((frames,data[:,c.array_index])).astype('f').ravel())
        c.keyframe_points.foreach_set('interpolation',np.full(len(frames),1,dtype=np.int32))
        c.update()

def output(e,W):
    key=e.key
    ts,values=recipe(e) if e.extra else ([],[])
    g=e.doc
    src=W/'original'/f'{key}.blend'
    bpy.ops.wm.open_mainfile(filepath=str(src),load_ui=False,use_scripts=False)
    sc=bpy.context.scene
    sc.frame_set(sc.frame_start)
    remove=set(e.discard)
    for name in e.remove:
        full=e.prefix+name
        if not sc.objects.get(full):full=name
        assert sc.objects.get(full),(key,full)
        remove.add(full)
    blob=compact(g,e.raw,remove)
    bpy.data.batch_remove([sc.objects[n]for n in remove])
    nodes=g['nodes']
    material={}
    def acc(arr,typ,bounds=False):
        idx=typ=='SCALAR' and not bounds
        a=np.ascontiguousarray(arr,dtype='<u2' if idx else '<f4')
        view=dict(buffer=0,byteOffset=len(blob),byteLength=a.nbytes)
        blob.extend(a.tobytes())
        blob.extend(bytes(-len(blob)%4))
        entry=dict(bufferView=len(g['bufferViews']),componentType=5123 if idx else 5126,count=len(a),type=typ)
        if bounds:
            entry['min']=np.atleast_1d(a.min(axis=0)).tolist()
            entry['max']=np.atleast_1d(a.max(axis=0)).tolist()
        g['bufferViews'].append(view)
        g['accessors'].append(entry)
        return len(g['accessors'])-1
    anim=g['animations'][0]
    if e.extra:
        timing=acc(ts,'SCALAR',True)
        # Some source clips retain Blender's first frame time (1 / fps).
        # Do not add frame 1 twice when driving their existing hinges.
        frames=np.rint((ts-ts[0])*(sc.render.fps/sc.render.fps_base))+sc.frame_start
        assert frames[-1]<=sc.frame_end and np.all(np.diff(frames)>0),(key,frames[-1],sc.frame_end)
    def attach(name,mesh=None,parent=None):
        ob=bpy.data.objects.new(name,mesh)
        sc.collection.objects.link(ob)
        assert ob.name==name,(name,ob.name)
        j=len(nodes)
        if parent:
            ob.parent=parent[0]
            nodes[parent[1]].setdefault('children',[]).append(j)
        else:g['scenes'][g.get('scene',0)]['nodes'].append(j)
        nodes.append(dict(name=name))
        return ob,j
    mount=(sc.objects[e.mount],next(i for i,n in enumerate(nodes)if n['name']==e.mount)) if e.mount else None
    def emit(ent,parent=None,origin=0):
        name=ent['name']
        v,f=geometry([ent])
        v=(v-origin)*e.scale
        assert len(v)<65536
        mesh=bpy.data.meshes.new(name)
        mesh.from_pydata((v[:,[0,2,1]]*[1,-1,1]).tolist(),[],f.tolist())
        mesh.polygons.foreach_set('use_smooth',[True]*len(f))
        mesh.update()
        ob,j=attach(name,mesh,parent)
        ob['partId']='engine'
        color=tuple(ent['c'])
        if color not in material:
            title=getattr(e,'finish','Reverser 559')+' '+str(len(material))
            mat=bpy.data.materials.new(title)
            mat.diffuse_color=color
            mat.metallic=.14 if color[0]>.72 else .43
            mat.roughness=.4
            material[color]=mat,len(g['materials'])
            g['materials'].append(dict(name=title,pbrMetallicRoughness=dict(
               baseColorFactor=color,metallicFactor=mat.metallic,roughnessFactor=.4)))
        mat,idx=material[color]
        mesh.materials.append(mat)
        normals=np.empty(v.size,dtype='f')
        mesh.vertices.foreach_get('normal',normals)
        normals=normals.reshape(-1,3)[:,[0,2,1]]*[1,1,-1]
        normals[np.linalg.norm(normals,axis=1)<.1]=[0,1,0]
        nodes[j].update(mesh=len(g['meshes']),extras=dict(partId='engine'))
        attr=dict(POSITION=acc(v,'VEC3',True),NORMAL=acc(normals,'VEC3'))
        g['meshes'].append(dict(name=name,primitives=[dict(attributes=attr,material=idx,indices=acc(f.ravel(),'SCALAR'))]))
    for entry in e.fixed:
        if entry['name'].startswith(getattr(e,'fixed_prefix','RV559 ')):emit(entry,mount,e.offset/e.scale)
    # Finish intact door assemblies without replacing their animation,
    # parent hierarchy, event timing, or the manufacturer's mesh names.
    for parent,pivot,entries in getattr(e,'fittings',()):
        link=(sc.objects[parent],next(i for i,n in enumerate(nodes) if n['name']==parent))
        for entry in entries:emit(entry,link,np.array(pivot))
    # All new joints are animated in aircraft space; no viewer-only driver.
    outputs={}
    poses=[{} for _ in ts]
    # New connecting rods may follow a door with an existing animation.
    # Sample that hinge without exporting a second copy of its node.
    for s in getattr(e,'drivers',()):
        for t,d in zip(values,poses):
            d[s['id']]=transform(s,float(t),d)
    for s in e.extra:
        name=s['id']
        parent=ob,j=attach(name,None,mount)
        ob.rotation_mode='QUATERNION'
        ob['channel']='reverse'
        ob.empty_display_size=.075
        nodes[j]['extras']=dict(channel='reverse')
        pv=Vector(s['pv'])
        rows=[]
        for t,d in zip(values,poses):
            mat=d[name]=transform(s,float(t),d)
            q=mat.to_quaternion()
            rows.append([*(mat@pv*e.scale),q.x,q.y,q.z,q.w,*mat.to_scale()])
        a=np.asarray(rows)
        a[:,:3]-=e.offset
        for prop,dat,path,coords in (
            ('translation',a[:,:3],'location',a[:,[0,2,1]]*[1,-1,1]),
            ('rotation',a[:,3:7],'rotation_quaternion',a[:,[6,3,5,4]]*[1,1,-1,1]),
            ('scale',a[:,7:],'scale',a[:,[7,9,8]])):
            nodes[j][prop]=dat[0].tolist()
            if np.ptp(dat,axis=0).max()<1.e-6:
                setattr(ob,path,coords[0])
                continue
            keys(ob,frames,coords,path)
            anim['channels'].append(dict(sampler=len(anim['samplers']),target=dict(node=j,path=prop)))
            token=dat.astype('f').tobytes()
            if token not in outputs:outputs[token]=acc(dat,'VEC'+str(dat.shape[1]))
            anim['samplers'].append(dict(input=timing,output=outputs[token],interpolation='LINEAR'))
        for ent in s['e']:emit(ent,parent,np.array(pv))
    sc.frame_set(sc.frame_start)
    bpy.context.preferences.filepaths.save_version=0
    for folder in ['blender','glb']:(W/folder).mkdir(exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(W/'blender'/src.name),compress=True,relative_remap=False)
    if e.mount:
        # Reuse identical buffer ranges without dropping nodes or keyframes.
        packed=bytearray()
        shared={}
        for view in g['bufferViews']:
            a=view['byteOffset']
            b=bytes(blob[a:a+view['byteLength']])
            if b not in shared:
                shared[b]=len(packed)
                packed.extend(b)
                packed.extend(bytes(-len(packed)%4))
            view['byteOffset']=shared[b]
        blob=packed
    g['buffers'][0]['byteLength']=len(blob)
    body=json.dumps(g,separators=(',',':')).encode()
    body+=b' '*(-len(body)%4)
    output=struct.pack('<4sIIII',b'glTF',2,28+len(body)+len(blob),len(body),0x4e4f534a)+body+struct.pack('<I4s',len(blob),b'BIN\0')+blob
    assert len(output)<25*1024*1024,len(output)
    (W/'glb'/f'{key}.glb').write_bytes(output)
    (W/f'{e.k}.json').write_text(json.dumps(e.m,ensure_ascii=False,separators=(',',':')),encoding='utf8')
    print('READY',e.k,len(e.extra),len(ts),len(output),flush=True)
