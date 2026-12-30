"""Blender background -P tools/sync_flight_motion.py -- <qa-dir> [ids].
Run flight_poses.cjs first. Preserve meshes, hinges, engine and ground
animations, and replace the flight-control demonstration. Stage files
until sampled Blender and portable rotations agree with the web rig.
"""
from pathlib import Path
import sys,json,math,struct,os,traceback
import bpy
import numpy as np
from mathutils import Vector,Quaternion
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'tools'))
from export_executive_interiors import interior
M=ROOT/'models'
def read(f):return json.loads(f.read_bytes())
def stem(k):
    return {'a321':'a321_gear','a319n':'a319neo','a320n':'a320neo','a321n':'a321neo'}.get(k,k)
def vec(a):return Vector((a[0],-a[2],a[1]))
def curves(obj):
    ad=obj.animation_data
    return ad.action.layers[0].strips[0].channelbag(ad.action_slot).fcurves
def verify(file,expected,fps):
    blob=file.read_bytes()
    magic,ver,size,n=struct.unpack_from('<4sIII',blob)
    assert magic==b'glTF' and ver==2 and size==len(blob)
    doc=json.loads(blob[20:20+n]);anim=doc['animations'][0]
    def data(i,w):
        a=doc['accessors'][i];bv=doc['bufferViews'][a['bufferView']]
        assert a['componentType']==5126 and not bv.get('byteStride')
        return np.frombuffer(blob,'<f4',a['count']*w,28+n+bv.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,w)
    result={}
    for c in anim['channels']:
        t=c['target'];name=doc['nodes'][t['node']]['name']
        if name not in expected or t['path']!='rotation':continue
        a=anim['samplers'][c['sampler']]
        ts=data(a['input'],1).ravel()*fps
        result[name]=(ts,data(a['output'],4))
    tested=0
    for name,keys in expected.items():
        if name not in result and all(abs(q.w)>.999999 for q in keys.values()):continue
        ts,rot=result[name]
        for f,q in keys.items():
            # The glTF exporter can omit intermediate constant samples.
            t=f-1+ts[0]
            xyzw=np.array([np.interp(t,ts,rot[:,j]) for j in range(4)])
            ref=[q.x,q.z,-q.y,q.w]
            assert abs(np.dot(xyzw/np.linalg.norm(xyzw),ref))>.99999,(file.name,name,f,ts[:2],xyzw,ref)
            tested+=1
    return tested
def tracks(dest,scene,expected,info):
    """Keep licensed geometry/material payloads byte-identical. Replace
    samplers per target (the original accessor may serve both wings)."""
    original=M/'glb'/dest.name
    buf=original.read_bytes()
    length=struct.unpack_from('<I',buf,12)[0]
    doc=json.loads(buf[20:20+length]);binchunk=bytearray(buf[28+length:])
    anim=doc['animations'][0]
    nodes={n['name']:i for i,n in enumerate(doc['nodes'])if 'name'in n}
    targets={(c['target']['node'],c['target']['path']):c for c in anim['channels']}
    # The source clip may start at zero or at the first Blender frame.
    fps=scene.render.fps/scene.render.fps_base
    origin=min(doc['accessors'][s['input']]['min'][0]for s in anim['samplers'])
    # Reuse the original tightly packed tracks when the same rig is
    # synchronised again. Several joints may share the same accessor.
    tracks={}
    for sampler in anim['samplers']:
        for idx in (sampler['input'],sampler['output']):
            acc=doc['accessors'][idx]
            if acc['componentType']!=5126 or 'sparse' in acc or 'bufferView' not in acc:continue
            view=doc['bufferViews'][acc['bufferView']]
            width={'SCALAR':1,'VEC3':3,'VEC4':4}.get(acc['type'])
            if not width or view.get('byteStride') or view['buffer']!=0:continue
            start=view.get('byteOffset',0)+acc.get('byteOffset',0)
            data=bytes(binchunk[start:start+4*width*acc['count']])
            tracks.setdefault((acc['type'],data),idx)
    def append(data,kind):
        a=np.asarray(data,dtype='<f4')
        key=kind,a.tobytes()
        if key in tracks:return tracks[key]
        assert np.isfinite(a).all()
        v=len(doc['bufferViews']);i=len(doc['accessors'])
        doc['bufferViews'].append(dict(buffer=0,byteOffset=len(binchunk),byteLength=a.nbytes))
        binchunk.extend(a.tobytes())
        acc=dict(bufferView=v,componentType=5126,count=len(a),type=kind)
        if kind=='SCALAR':acc.update(min=[float(a.min())],max=[float(a.max())])
        doc['accessors'].append(acc)
        tracks[key]=i
        return i
    times={}
    def replace(name,frames,path,values):
        if len(frames)not in times:
            times[len(frames)]=append([(f-1)/fps+origin for f in frames],'SCALAR')
        node=nodes[name]
        t=targets.get((node,path))
        if t is None:
            t=dict(target=dict(node=node,path=path))
            anim['channels'].append(t)
        t['sampler']=len(anim['samplers'])
        anim['samplers'].append(dict(input=times[len(frames)],output=append(values,'VEC4'if path=='rotation'else'VEC3'),interpolation='LINEAR'))
    for name in expected:
        o=bpy.data.objects[name]
        fc={(c.data_path,c.array_index):c for c in curves(o)}
        def values(path,n,f):return [fc[path,i].evaluate(f)if(path,i)in fc else getattr(o,path)[i] for i in range(n)]
        frames=range(1,scene.frame_end+1 if name not in info['demo']else 122)
        qq=[]
        for f in frames:
            a,x,y,z=values('rotation_axis_angle',4,f)
            q=Quaternion((x,y,z),a)
            qq.append([q.x,q.z,-q.y,q.w])
        replace(name,frames,'rotation',qq)
        if name in info['moves']:
            loc=[]
            for f in frames:
                x,y,z=values('location',3,f);loc.append([x,z,-y])
            replace(name,frames,'translation',loc)
    used=sorted({t['sampler']for t in anim['channels']})
    index={j:i for i,j in enumerate(used)}
    anim['samplers']=[anim['samplers'][i]for i in used]
    for t in anim['channels']:t['sampler']=index[t['sampler']]
    doc['buffers'][0]['byteLength']=len(binchunk)
    body=json.dumps(doc,ensure_ascii=False,separators=(',',':')).encode()
    body+=b' '*(-len(body)%4)
    dest.parent.mkdir(exist_ok=True)
    dest.write_bytes(struct.pack('<4sIIII',b'glTF',2,28+len(body)+len(binchunk),len(body),0x4e4f534a)+body+struct.pack('<I4s',len(binchunk),b'BIN\0')+binchunk)

def exterior(k,folder,info):
    name=stem(k)
    m=read(M/(k+'.json'))
    joints={s['id']:s for s in m['surfaces']}
    source=M/'blender'/(name+'.blend')
    bpy.ops.wm.open_mainfile(filepath=str(source),load_ui=False,use_scripts=False)
    bpy.context.preferences.filepaths.save_version=0
    scene=bpy.context.scene
    assert scene.frame_end>=121
    obs=bpy.data.objects
    scale=None
    for s in joints.values():
        if s.get('parent') or abs(s['pv'][0])<.01 or s['id']not in obs:continue
        scale=abs(obs[s['id']].matrix_world.translation.x/s['pv'][0])
        if scale:break
    scene.frame_set(1)
    expected={}
    for joint,angles in info['demo'].items():
        s=joints[joint];obj=obs[joint]
        if not any(angles) and not s.get('travel'):continue
        assert obj.rotation_mode=='AXIS_ANGLE',(joint,obj.rotation_mode)
        axis=vec(s['ax']).normalized()
        start=obj.location.copy()
        relevant=['rotation_axis_angle']
        if joint in info['moves']:relevant.append('location')
        fc=curves(obj)
        for curve in list(fc):
            if curve.data_path in relevant:fc.remove(curve)
        expected[joint]={}
        for f,a in enumerate(angles,1):
            obj.rotation_axis_angle=(a,*axis)
            obj.keyframe_insert('rotation_axis_angle',frame=f)
            if s.get('travel'):
                obj.location=start+scale*vec(info['moves'][joint][f-1])
                obj.keyframe_insert('location',frame=f)
            if f in [1,9,23,39,53,69,83,99,113,121]:
                expected[joint][f]=Quaternion(axis,a)
        for curve in curves(obj):
            if curve.data_path in relevant:
                for pt in curve.keyframe_points:pt.interpolation='LINEAR'
    if info['signs'].get('wheels')==-1 and not scene.get("sky_rolling_corrected"):
        for s in joints.values():
            if s['channel']!='wheels':continue
            obj=obs[s['id']]
            curve=next(c for c in curves(obj)if c.data_path=='rotation_axis_angle' and c.array_index==0)
            for point in curve.keyframe_points:
                point.co.y*=-1
                point.interpolation='LINEAR'
            curve.update()
        scene['sky_rolling_corrected']=True
    for f,label in [(9,'Pitch up'),(23,'Pitch down'),(39,'Roll right'),(53,'Roll left'),(69,'Yaw right'),(83,'Yaw left'),(99,'Trim +'),(113,'Trim -')]:
        label='Sky / '+label
        if not scene.timeline_markers.get(label):scene.timeline_markers.new(label,frame=f)
    scene.frame_set(1)
    scene['sky_motion']=509
    if info['signs'].get('wheels')==-1:
        for s in joints.values():
            if s['channel']=='wheels':
                obj=obs[s['id']]
                cs={c.array_index:c for c in curves(obj)if c.data_path=='rotation_axis_angle'}
                def wheel(f):
                    a,x,y,z=[cs[i].evaluate(f) for i in range(4)]
                    return Quaternion((x,y,z),a)
                expected[obj.name]={f:wheel(f)for f in (9,23,39,53,69,83,99,113)}
    folder=folder/'staging'
    dest=folder/'blender'/source.name
    dest.parent.mkdir(parents=True,exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True)
    glb=folder/'glb'/(name+'.glb')
    tracks(glb,scene,expected,info)
    check=verify(glb,expected,scene.render.fps/scene.render.fps_base)
    bpy.ops.wm.open_mainfile(filepath=str(dest),load_ui=False,use_scripts=False)
    for f in (9,23,39,53,69,83,99,113):
        bpy.context.scene.frame_set(f)
        for joint,rotation in expected.items():
            assert abs(bpy.data.objects[joint].matrix_basis.to_quaternion().dot(rotation[f]))>.99999,(name,joint,f)
    os.replace(glb,M/'glb'/glb.name)
    os.replace(dest,source)
    return check

def run(folder,keys):
    store=folder/'sync';store.mkdir(exist_ok=True)
    failed=[]
    for k in keys:
        try:
            target=store/(k+'.json')
            info=read(folder/'poses'/(k+'.json'))
            active=any(x==-1 for x in info['signs'].values()) or k in ['an72','an74','pc24','phenom300ev','icona5']
            checks=exterior(k,folder,info)if active else 0
            inside=info['axes'] or info['link']
            if inside:interior(M/'interiors'/(k+'.json'))
            target.write_text(json.dumps(dict(id=k,exterior=active,interior=inside,checks=checks)),encoding='utf8')
            print('DONE',k,checks,inside,flush=True)
        except Exception:
            traceback.print_exc()
            print('FAILED',k,flush=True)
            failed.append(k)
    if failed:raise RuntimeError('Incomplete motion exports: '+', '.join(failed))
if __name__=='__main__':
    qa,*keys=sys.argv[sys.argv.index('--')+1:]
    run(Path(qa).resolve(),keys or [a['id']for a in read(ROOT/'data/fleet.json')['aircraft']])
