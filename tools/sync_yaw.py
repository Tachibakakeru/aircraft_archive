"""Run Blender in background after tools/yaw_poses.cjs. See docs/yaw543.md."""
import bpy,sys,json,traceback,math,os
from pathlib import Path
import numpy as np
from mathutils import Vector,Quaternion,Matrix
sys.path.insert(0,str(Path(__file__).resolve().parent))
from sync_flight_motion import stem,read,vec,tracks,verify,M,curves
from export_blender_glb import export
from airlift_equipment import unpack

def obj(name,data=None,parent=None):
    o=bpy.data.objects.new(name,data)
    bpy.context.scene.collection.objects.link(o)
    if parent:o.parent=parent
    o.empty_display_size=.02
    return o

def material(name,color):
    m=bpy.data.materials.get(name)
    if not m:
        m=bpy.data.materials.new(name)
        m.diffuse_color=tuple(color[:3])+(1,)
        m.use_nodes=True
        p=m.node_tree.nodes.get('Principled BSDF')
        p.inputs['Base Color'].default_value=m.diffuse_color
        p.inputs['Roughness'].default_value=.5
    return m

def mesh(name,p,f):
    g=bpy.data.meshes.new(name)
    g.from_pydata(p,[],f)
    g.validate()
    g.update()
    g.polygons.foreach_set('use_smooth',[True]*len(g.polygons))
    g.set_sharp_from_angle(angle=.85)
    return g

def add_tab(kit,defs):
    parent,index,blade=kit['replace']
    j=bpy.data.objects[parent]
    o=next((z for z in j.children if z.name==blade),None)
    if not o:
        choices=[z for z in j.children if z.type=='MESH' and z.name.split('.')[0]==blade.split('.')[0]]
        assert len(choices)==1,(blade,[z.name for z in j.children])
        o=choices[0]
    scale=j.matrix_world.translation.x/defs[parent]['pv'][0]
    assert scale>0
    t=kit['tab']
    defs[t['id']]=t
    tab=obj(t['id'],parent=j)
    tab.location=(vec(t['pv'])-vec(defs[parent]['pv']))*scale
    tab['channel']=kit['key']
    tab.rotation_mode='AXIS_ANGLE'
    for group,pivot in [(kit['fixed'],j),(t['e'],tab)]:
        for e in group:
            p,f=unpack(e)
            g=mesh(e['name'],[vec(v)*scale for v in p],f.tolist())
            if e is kit['fixed'][0]:
                g.materials.append(o.data.materials[0])
                o.data=g
                item=o
            else:
                item=obj('SKY '+e['name'],g,pivot)
                g.materials.append(material('SKY '+e['name'],e['c']))
            # Vertices are already in aircraft space. An inherited inverse
            # from the source rig would subtract the hinge a second time.
            item.matrix_parent_inverse=Matrix.Identity(4)
            item.location=-scale*vec(defs[pivot.name]['pv'])
            item['partId']='vstab'

def label(root,text,x,z,h):
    font=bpy.data.curves.new('Trim markings','FONT')
    font.body=text
    font.align_x='CENTER'
    font.align_y='CENTER'
    font.size=h
    o=obj('RUD TRIM '+text,font,root)
    o.location=(x,-z,7.4)
    dg=bpy.context.evaluated_depsgraph_get()
    g=bpy.data.meshes.new_from_object(o.evaluated_get(dg))
    bpy.data.objects.remove(o,do_unlink=True)
    t=obj('Label '+text,g,root)
    t.location=(x,-z,7.4)
    g.materials.append(material('SKY Ivory',(.88,.96,1)))

def station(d,kit):
    # Convert the Three.js local basis (metres), including overhead rotation.
    plate=obj('RUD TRIM panel')
    plate['channel']=kit['key']
    plate['style']=kit['style']
    plate['range']='L 100% / neutral / R 100% (demonstration)'
    x,y,z,s,_=kit['mount']
    plate.location=vec((x,y,z))
    plate.rotation_euler.x=math.pi/2 if kit.get('retrofit') else math.pi if s<0 else 0
    plate.scale=(abs(s)*.001,)*3
    grip=obj('RUD TRIM grip',parent=plate)
    grip.location=vec(d['grip'])
    grip.rotation_mode='QUATERNION'
    grip['channel']=kit['key']
    marker=None
    for i,part in enumerate(d['shapes']):
        if part['label']:continue
        data=d['geom'][part['geometry']]
        m=np.asarray(part['m']).reshape(4,4).T
        p=np.array(data['p']).reshape(-1,3)@m[:3,:3].T+m[:3,3]
        f=np.array(data['i']).reshape(-1,3)
        color=part['color']
        g=mesh('Trim part',[vec(v) for v in p],f.tolist())
        g.materials.append(material('Sky trim %06x'%color,[(((color>>shift)&255)/255)**2.2 for shift in (16,8,0)]))
        o=obj('Trim hardware',g,grip if part['grip'] else plate)
        if i==d['marker']:
            marker=o
            marker.name='RUD TRIM indicator'
    assert marker
    label(plate,'RUD TRIM',0,-42,9)
    label(plate,'L',-46,12,10)
    label(plate,'R',46,12,10)
    label(plate,'100        0        100',0,-28,7)
    for i in range(-5,6):
        o=obj('Trim tick',bpy.data.meshes.new('Tick'),plate)
        h=5 if i%5==0 else 3
        o.data.from_pydata([(i*9+dx,17+dy,7.36) for dx,dy in [(-.5,-h),(.5,-h),(.5,0),(-.5,0)]],[],[(0,1,2,3)])
        o.data.materials.append(bpy.data.materials['SKY Ivory'])
    return grip,marker

def append_panel(glb,scene,first,fps,d):
    """Append only new cockpit hardware. Keep source animations and materials."""
    import struct
    raw=(M/'glb'/glb.name).read_bytes()
    n=struct.unpack_from('<I',raw,12)[0]
    doc=json.loads(raw[20:20+n])
    buf=bytearray(raw[28+n:])
    anim=doc['animations'][0]
    base=min(doc['accessors'][a['input']]['min'][0] for a in anim['samplers'])
    def acc(values,t,bounds=False):
        arr=np.array(values,dtype='<f4')
        assert np.isfinite(arr).all()
        v=dict(buffer=0,byteOffset=len(buf),byteLength=arr.nbytes)
        buf.extend(arr.tobytes())
        a=dict(bufferView=len(doc['bufferViews']),componentType=5126,count=len(arr),type=t)
        if bounds:
            a.update(min=arr.min(axis=0).reshape(-1).tolist(),max=arr.max(axis=0).reshape(-1).tolist())
        doc['bufferViews'].append(v)
        doc['accessors'].append(a)
        return len(doc['accessors'])-1
    times=acc([base]+[base+(f-1)/fps for f in range(first,scene.frame_end+1)],'SCALAR',True)
    def channel(node,path,values,t):
        anim['channels'].append(dict(sampler=len(anim['samplers']),target=dict(node=node,path=path)))
        anim['samplers'].append(dict(input=times,output=acc([values[0]]+values,t),interpolation='LINEAR'))
    mats={}
    def xyz(p):return [p.x,p.z,-p.y]
    def node(o):
        i=len(doc['nodes'])
        item=dict(name=o.name,translation=xyz(o.location))
        doc['nodes'].append(item)
        q=o.matrix_local.to_quaternion()
        item['rotation']=[q.x,q.z,-q.y,q.w]
        item['scale']=[o.scale.x,o.scale.z,o.scale.y]
        if o.get('channel'):item['extras']=dict(channel=o['channel'])
        if o.name=='RUD TRIM grip':
            channel(i,'rotation',[a['grip'] for a in d['poses']],'VEC4')
        if o.name=='RUD TRIM indicator':
            channel(i,'translation',[[a['marker'],0,0] for a in d['poses']],'VEC3')
        if o.type=='MESH':
            g=o.data
            mat=g.materials[0]
            if mat.name not in mats:
                mats[mat.name]=len(doc['materials'])
                doc['materials'].append(dict(name=mat.name,pbrMetallicRoughness=dict(
                    baseColorFactor=list(mat.diffuse_color),metallicFactor=0,roughnessFactor=.5)))
            g.calc_loop_triangles()
            loops=[v for tri in g.loop_triangles for v in tri.loops]
            normals=g.corner_normals
            points=[xyz(g.vertices[g.loops[l].vertex_index].co) for l in loops]
            attrs=dict(POSITION=acc(points,'VEC3',True),NORMAL=acc([xyz(normals[l].vector) for l in loops],'VEC3'))
            item['mesh']=len(doc['meshes'])
            doc['meshes'].append(dict(name=o.name,primitives=[dict(attributes=attrs,material=mats[mat.name])]))
        if o.children:item['children']=[node(z) for z in o.children]
        return i
    assert fps==30
    doc['scenes'][doc.get('scene',0)]['nodes'].append(node(bpy.data.objects['RUD TRIM panel']))
    doc['buffers'][0]['byteLength']=len(buf)
    body=json.dumps(doc,separators=(',',':')).encode()
    body+=b' '*(-len(body)%4)
    glb.write_bytes(struct.pack('<4sIIII',b'glTF',2,28+len(body)+len(buf),len(body),0x4e4f534a)+body+struct.pack('<I4s',len(buf),b'BIN')+buf)

def open_scene(source):
    bpy.ops.wm.open_mainfile(filepath=str(source),load_ui=False,use_scripts=False)
    bpy.context.preferences.filepaths.save_version=0
    scene=bpy.context.scene
    scene.frame_set(1)
    return scene

def run_part(k,kit,d,folder,inside,start=None):
    name=k+'_interior' if inside else stem(k)
    src=M/'blender'/(name+'.blend')
    scene=open_scene(src)
    fps=scene.render.fps/scene.render.fps_base
    if scene.get('yaw_sync'):
        raise ValueError('Rebuild from unpatched sources first: '+name)
    last=scene.frame_end
    if start is None:start=max(4,math.ceil((last-1)/fps))
    first=1+round(start*fps)
    assert first>=last
    scene.frame_end=first+round(2.2*fps)
    scene['yaw_sync']=543
    scene['yaw_mode']=kit['mode']
    scene['yaw_start']=first
    for dt,text in [(0,'Neutral'),(.4,'Right'),(1.4,'Left'),(2,'Return')]:
        scene.timeline_markers.new('RUD TRIM / '+text,frame=first+round(dt*fps))
    if inside:
        grip,marker=station(d,kit)
        joints={grip.name:grip}
        marker.keyframe_insert('location',frame=1)
        grip.keyframe_insert('rotation_quaternion',frame=1)
    else:
        defs={s['id']:s for s in read(M/(k+'.json'))['surfaces']}
        if 'tab' in kit:add_tab(kit,defs)
        joints={n:bpy.data.objects[n] for n in d['poses'][0]['angles']}
        for n,o in joints.items():
            assert o.rotation_mode=='AXIS_ANGLE',(n,o.rotation_mode)
            if not o.animation_data:o.keyframe_insert('rotation_axis_angle',frame=1)
    expected={n:{} for n in joints}
    for frame in range(first,scene.frame_end+1):
        a=d['poses'][min(66,round((frame-first)*30/fps))]
        for n,o in joints.items():
            if inside:
                x,y,z,w=a['grip']
                q=Quaternion((w,x,-z,y))
                o.rotation_quaternion=q
                o.keyframe_insert('rotation_quaternion',frame=frame)
                marker.location.x=a['marker']
                marker.keyframe_insert('location',frame=frame)
            else:
                axis=vec(defs[n]['ax']).normalized()
                angle=a['angles'][n]
                q=Quaternion(axis,angle)
                o.rotation_axis_angle=(angle,*axis)
                o.keyframe_insert('rotation_axis_angle',frame=frame)
            expected[n][frame]=q
    for o in list(joints.values())+([marker] if inside else []):
        for c in curves(o):
            for pt in c.keyframe_points:
                if pt.co.x>=first:pt.interpolation='LINEAR'
    scene.frame_set(1)
    dest=folder/'blender'/src.name
    dest.parent.mkdir(exist_ok=True,parents=True)
    glb=folder/'glb'/(name+'.glb')
    bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True)
    if inside:append_panel(glb,scene,first,fps,d)
    elif 'tab' in kit:export()
    else:tracks(glb,scene,expected,{'demo':{},'moves':{}})
    count=verify(glb,expected,fps)
    scene=open_scene(dest)
    for f in [first,first+round(.25*fps),first+round(.4*fps),first+round(1.4*fps),scene.frame_end]:
        scene.frame_set(f)
        for n,keys in expected.items():
            assert abs(bpy.data.objects[n].matrix_basis.to_quaternion().dot(keys[f]))>.99999,(name,n,f)
        if inside:assert abs(bpy.data.objects['RUD TRIM indicator'].location.x-d['poses'][min(66,round((f-first)*30/fps))]['marker'])<.01
    print('PASS',name,count,flush=True)
    return start,[dest,glb]

if __name__=='__main__':
    qa,*args=sys.argv[sys.argv.index('--')+1:]
    qa=Path(qa).resolve()
    kit=read(M/'yaw-kit.json')
    for k in args or kit:
        try:
            d=read(qa/'poses'/(k+'.json'))
            start,ext=run_part(k,kit[k],d,qa/'stage',False)
            _,cab=run_part(k,kit[k],d,qa/'stage',True,start)
            (qa/(k+'.ok')).write_text(str(start))
            print('DONE',k,start,flush=True)
        except Exception:
            traceback.print_exc()
            print('FAIL',k,flush=True)

