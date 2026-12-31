"""Blender background export, per-frame GLB and clearance checks. See docs/yaw546.md and docs/yaw547.md."""
import json,sys
from pathlib import Path
import bpy
import numpy as np
from mathutils import Vector,Quaternion
sys.path.insert(0,str(Path(__file__).resolve().parent))
from yaw_pedals import M,IDS
from sync_yaw import open_scene,obj,material,mesh,vec,unpack,export,curves
from check_yaw_exports import read
from check_transport_motion import Rig
from check_fleet44_motion import pose

def expected(s,ss,u,ratio):
    # Drivers are defined relative to the same normalized rudder input.
    pos=vec(s['pv'])*ratio
    scale=Vector((1,1,1))
    q=Quaternion(vec(s['ax']),s['angle']*u)
    if 'travel' in s:pos+=vec(s['travel'])*ratio*u
    if 'tether' in s:
        a,b,length=s['tether']
        def point(name,x):
            p=np.array([*s['pv'],1.])
            p[0]+=x
            if name:p=pose(ss,name,{'rudder':u})@p
            return vec(p[:3])*ratio
        pos=point(a,0)
        v=point(b,length)-pos
        q=Vector((1,0,0)).rotation_difference(v)
        scale.x=v.length/(length*ratio)
    return pos,q,scale

def stage(k,m,folder):
    scene=open_scene(M/'blender'/(k+'.blend'))
    ss={s['id']:s for s in m['surfaces']}
    driver='yaw_L' if k=='visionjet' else 'rudder'
    r=bpy.data.objects[driver]
    ratio=r.location.x/ss[driver]['pv'][0]
    assert r.rotation_mode=='AXIS_ANGLE' and ratio>0
    def remove(o):
        if o:bpy.data.objects.remove(o,do_unlink=True)
    for o in list(scene.objects):
        if o.get('sky_pedals'):remove(o)
    if k=='as33me':
        for name in ['Tail fork','Tail fork.001']:remove(bpy.data.objects.get(name))
        wheel=bpy.data.objects['tailwheel']
        for e in ss['tailwheel']['e']:
            if e.get('recessed'):
                old=next(o for o in wheel.children if o.name==e['name'])
                v,f=unpack(e)
                g=mesh(old.name,[vec(p-ss['tailwheel']['pv'])*ratio for p in v],f.tolist())
                g.materials.append(old.data.materials[0])
                old.data=g
                old.matrix_parent_inverse.identity()
                old.location=(0,0,0)
    ctl=next(c for c in curves(r) if c.data_path=='rotation_axis_angle' and c.array_index==0)
    # XCub's left stop is 90% of the right stop; use full pedal travel
    # in both directions, regardless of unequal rudder limit angles.
    def input_at(f):
        v=ctl.evaluate(f)/ss[driver]['angle']
        return v/.9 if k=='xcub' and v<0 else v
    def add(e,parent,base,part):
        if 'originalPart' in e:remove(bpy.data.objects.get(e['name']))
        v,f=unpack(e)
        g=mesh('Link '+e['name'],[vec(p-base)*ratio for p in v],f.tolist())
        g.materials.append(material('Link '+str(e['c'][:3]),e['c']))
        item=obj('Link '+e['name'],g,parent)
        item['sky_pedals']=True
        item['partId']=part
    mount=obj('yaw_mount')
    mount['sky_pedals']=True
    for e in m['parts']['fuselage']:
        if e.get('yawMount'):add(e,mount,np.zeros(3),'fuselage')
    for s in ss.values():
        if not s.get('linkage'):continue
        p=obj(s['id'])
        p['sky_pedals']=True
        p['channel']='rudder'
        p.rotation_mode='QUATERNION'
        for e in s['e']:add(e,p,np.array(s['pv']),s['part'])
        if s['id']=='yaw_link_fork':
            wheel.parent=p
            wheel.location=(0,0,0)
        for f in range(scene.frame_start,scene.frame_end+1):
            p.location,p.rotation_quaternion,p.scale=expected(s,ss,input_at(f),ratio)
            if 'tether' in s or 'travel' in s:p.keyframe_insert('location',frame=f)
            if 'tether' in s or s['angle']:p.keyframe_insert('rotation_quaternion',frame=f)
            if 'tether' in s:p.keyframe_insert('scale',frame=f)
        for c in curves(p):
            for pt in c.keyframe_points:pt.interpolation='LINEAR'
    dest=folder/'blender'/(k+'.blend')
    dest.parent.mkdir(parents=True,exist_ok=True)
    scene.frame_set(scene.frame_start)
    bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True)
    export()

def contacts(k,rig,ids):
    if k=='as33me':ids=ids+['tailwheel']
    for u in np.linspace(-1,1,101):
        rig.sample(dict(rudder=u,wheels=(u+1)/2),'rudder',u,ids)
    fit=set()
    for d in 'LR':
        if k=='visionjet':
            for station in ('pilot','copilot'):
                fit.add(('yaw_link_'+station+'_'+d,'Pedal bearing','hull','Pivot pin'))
        if k=='ventus3':
            fit.add(('yaw_link_sport_'+d,'Pedal bearing','hull','Pivot pin'))
        if k=='extrang':
            for ring in ['Groove','Sheave rim']:
                fit.add(('yaw_link_sheave_'+d,ring,'hull','Spindle'))
            for leg in ['lower_','upper_']:
                for crimp in ['Copper sleeve','Shrink wrap']:
                    fit.add(('yaw_link_'+leg+d,crimp,'hull','Running line'))
        if k=='xcub':
            for station in ['yaw_link_pedal_', 'yaw_link_pedal_rear_']:
                for end in ['Bearing lug','Retaining cap']:
                    fit.add((station+d,'Pedal bearing','hull',end))
            fit.add(('yaw_link_pedal_'+d,'Pedal eye','yaw_link_spring_'+d,'End turn'))
            fit.add(('yaw_link_spring_'+d,'End turn','hull','Eye bolt'))
        if k=='as33me':
            fit.add(('yaw_link_fork','Steering cheek','hull','Steering bearing'))
            fit.add(('tailwheel','Wheel axle','yaw_link_fork','Axle boss'))
            fit.add(('yaw_link_fork','Cable clevis','yaw_link_link_'+d,'End turn'))
            fit.add(('yaw_link_link_'+d,'End turn','yaw_link_plate','Plate lug'))
    assert set(rig.contacts)==fit,(k,set(rig.contacts)^fit)
    assert all(q['rudder']==[-1,1] for q in rig.contacts.values())

def verify(k,m,folder):
    rig=Rig(m)
    ids=[key for key,s in rig.s.items() if s.get('linkage')]
    contacts(k,rig,ids)
    scene=open_scene(folder/'blender'/(k+'.blend'))
    nodes,tracks,readtrack=read(folder/'glb'/(k+'.glb'))
    by={n['name']:n for n in nodes if 'name' in n}
    assert sum(n.get('name','').startswith('Link ') and 'mesh' in n for n in nodes)==sum(len(rig.s[i]['e']) for i in ids)+sum(bool(e.get('yawMount')) for e in m['parts']['fuselage'])
    if k=='as33me':assert any(nodes[i]['name']=='tailwheel' for i in by['yaw_link_fork']['children'])
    if k=='as33me':
        # Check mesh placement too. A retained parent inverse can displace
        # the hub cap even though the wheel's channel is correct.
        for e in rig.s['tailwheel']['e']:
            o=bpy.data.objects[e['name']]
            pts=np.array([o.matrix_local@v.co for v in o.data.vertices])
            v,_=unpack(e)
            target=np.array([vec(p-rig.s['tailwheel']['pv']) for p in v])*abs(bpy.data.objects['rudder'].location.x/rig.s['rudder']['pv'][0])
            assert np.max(abs(pts.mean(0)-target.mean(0)))<.0001,(o.name,pts.mean(0),target.mean(0))
            if e.get('recessed'):assert np.linalg.norm(by[o.name].get('translation',[0,0,0]))<.00001
    hz=scene.render.fps/scene.render.fps_base
    driver='yaw_L' if k=='visionjet' else 'rudder'
    r=bpy.data.objects[driver]
    ratio=r.location.x/rig.s[driver]['pv'][0]
    drivers=['yaw_L','yaw_R'] if k=='visionjet' else ['rudder']
    data={key:readtrack(*key) for key in tracks if key[0] in ids+drivers+['tailwheel']}
    def at(name,path,t):
        if (name,path) not in data:
            return np.array(by[name].get(path,dict(translation=[0]*3,rotation=[0,0,0,1],scale=[1]*3)[path]))
        times,v=data[name,path]
        return np.array([np.interp(t,times,a) for a in v.T])
    inputs=[]
    for f in range(scene.frame_start,scene.frame_end+1):
        scene.frame_set(f)
        t=(f-scene.frame_start)/hz
        u=r.rotation_axis_angle[0]/rig.s[driver]['angle']
        if k=='xcub' and u<0:u/=.9
        inputs.append(u)
        for name in ids+drivers+(['tailwheel'] if k=='as33me' else []):
            o=bpy.data.objects[name]
            q=o.matrix_basis.to_quaternion()
            assert abs(at(name,'rotation',t)@[q.x,q.z,-q.y,q.w])>.99999,(name,f,'rotation')
            if name not in ids:continue
            l,q0,z=expected(rig.s[name],rig.s,u,ratio)
            assert (o.location-l).length<1e-5 and (o.scale-z).length<1e-5 and abs(q.dot(q0))>.99999
            assert np.allclose(at(name,'translation',t),[l.x,l.z,-l.y],atol=1e-5),(name,f,'translation')
            assert np.allclose(at(name,'scale',t),[z.x,z.z,z.y],atol=1e-5),(name,f,'scale')
    assert min(inputs)<-.99 and max(inputs)>.99 and max(map(abs,inputs))<1.001,(min(inputs),max(inputs))
    print('PASS',k,len(inputs),'frames',len(ids),'moving groups, 101 poses, fitted contacts',len(rig.contacts),flush=True)

if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:]
    folder=M if args[0]=='--installed' else Path(args[0]).resolve()
    for k in args[1:] or IDS:
        assert k in IDS
        m=json.loads((M/(k+'.json')).read_bytes())
        if folder!=M:stage(k,m,folder)
        verify(k,m,folder)
