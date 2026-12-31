"""Run with Blender -b -P tools/export_avanti549.py -- <stage directory>."""
import sys, json
from pathlib import Path
import bpy
import math
from mathutils import Quaternion
sys.path.insert(0,str(Path(__file__).resolve().parent))
from sync_yaw import open_scene, M, export, obj, mesh, unpack, vec
from check_yaw_exports import read

stage=Path(sys.argv[sys.argv.index('--')+1]).resolve()
scene=open_scene(M/'blender/p180.blend')
assert scene.get('yaw_sync')
data=json.loads((M/'p180.json').read_bytes())
ss={j['id']:j for j in data['surfaces']}
dst=stage/'blender/p180.blend'
dst.parent.mkdir(parents=True,exist_ok=True)
objects=bpy.data.objects
frames=range(1,scene.frame_end+1)
scene.frame_set(1)
prev=read(M/'glb/p180.glb')[1]
for root in ('pusher1','pusher-1'):
    prop=objects[root]
    axis=vec(ss[root]['ax'])
    scale=prop.location.x/ss[root]['pv'][0]
    pitch=[objects[root+'pitch'+str(i)] for i in range(5)]
    samples=[]
    for f in frames:
        scene.frame_set(f)
        samples.append((prop.rotation_axis_angle[0],abs(pitch[0].rotation_axis_angle[0])))
    max_angle=max(x[1] for x in samples)
    assert max_angle>0
    prop.animation_data_clear()
    for f,(angle,_) in zip(frames,samples):
        prop.rotation_axis_angle=(angle,*axis)
        prop.keyframe_insert('rotation_axis_angle',frame=f)
    for grip in pitch:
        j=ss[grip.name]
        axis=vec(j['ax'])
        beta=objects.get(j['parent']) or obj(j['parent'],parent=prop)
        beta.rotation_mode='AXIS_ANGLE'
        beta['channel']='reverse'
        grip.parent=beta
        grip.animation_data_clear()
        beta.animation_data_clear()
        for f,(_,val) in zip(frames,samples):
            ratio=max(0,min(1,(f-96)/12,(130-f)/12))
            assert not ratio or val<1e-6
            beta.rotation_axis_angle=(ss[j['parent']]['angle']*ratio,*axis)
            beta.keyframe_insert('rotation_axis_angle',frame=f)
            grip.rotation_axis_angle=(j['angle']*val/max_angle,*axis)
            grip.keyframe_insert('rotation_axis_angle',frame=f)
        for e in j['e']:
            o=next(c for c in grip.children if e['name'] in c.name)
            v,t=unpack(e)
            material=o.data.materials[0]
            o.data=mesh(o.name,[vec(pt)*scale for pt in v],t.tolist())
            o.data.materials.append(material)
            o.location=-prop.location
scene.frame_set(1)
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(dst),compress=True)
export()
scene=open_scene(dst)
nodes,tracks,keys=read(stage/'glb/p180.glb')
assert not prev.keys()-tracks.keys(),prev.keys()-tracks.keys()
assert scene.get('yaw_sync')
for j in ss.values():
    if j.get('channel') not in ('pitch','reverse'):continue
    o=bpy.data.objects[j['id']]
    assert o.parent.name==j['parent']
    frame=110 if j['channel']=='reverse' else 50
    scene.frame_set(frame)
    expected=Quaternion(vec(j['ax']),j['angle'])
    assert abs(o.matrix_local.to_quaternion().dot(expected))>.99999
    t,q=keys(j['id'],'rotation')
    assert abs(max(2*math.acos(min(1,abs(float(w)))) for w in q[:,3])-abs(j['angle']))<.0001
print('Verified Avanti EVO ground range, prop pitch, axes and prior tracks',len(prev),len(tracks))
