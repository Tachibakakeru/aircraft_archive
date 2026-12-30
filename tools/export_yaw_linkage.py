"""Blender background export and verification for the three v545 cutaways."""
from pathlib import Path
import sys,json
import numpy as np
import bpy
sys.path.insert(0,str(Path(__file__).resolve().parent))
from yaw_linkage import M,IDS
from sync_yaw import open_scene,obj,material,mesh,vec,unpack,export,curves
from check_yaw_exports import read
from check_transport_motion import Rig

def linkage(m):
    return [s for s in m['surfaces'] if s.get('linkage')]

def stage(k,m,folder):
    scene=open_scene(M/'blender'/(k+'.blend'))
    for o in list(scene.objects):
        if o.get("sky_linkage"):bpy.data.objects.remove(o,do_unlink=True)
    hinge=bpy.data.objects['rudder']
    r=next(s for s in m['surfaces'] if s['id']=='rudder')
    scale=hinge.location.x/r['pv'][0]
    assert scale>0 and hinge.rotation_mode=='AXIS_ANGLE'
    # Keep the original animation's sample spacing and steering timing.
    curve=next(c for c in curves(hinge) if c.data_path=='rotation_axis_angle' and c.array_index==0)
    if k=='slingtsi':
        factor=r['angle']/max(abs(p.co.y) for p in curve.keyframe_points)
        for p in curve.keyframe_points:
            p.co.y*=factor
            p.interpolation='LINEAR'
        curve.update()
    keys=[(p.co.x,p.co.y/r['angle']) for p in curve.keyframe_points]
    def add(e,parent,pv):
        v,f=unpack(e)
        g=mesh('Link '+e['name'],[vec(p-pv)*scale for p in v],f.tolist())
        g.materials.append(material('Link '+str(e['c'][:3]),e['c']))
        o=obj('Link '+e['name'],g,parent)
        o['sky_linkage']=True
        o['partId']='fuselage'
    mount=obj('yaw_mount')
    mount['sky_linkage']=True
    for e in m['parts']['fuselage']:
        if e.get('yawMount'):add(e,mount,np.zeros(3))
    for s in linkage(m):
        pivot=obj(s['id'])
        pivot['sky_linkage']=True
        pivot['channel']='rudder'
        base=vec(s['pv'])*scale
        pivot.location=base
        for e in s['e']:add(e,pivot,np.asarray(s['pv']))
        for f,t in keys:
            if 'travel' in s:
                pivot.location=base+vec(s['travel'])*scale*t
                pivot.keyframe_insert('location',frame=f)
            else:
                pivot.scale.x=1+s['springX']*t
                pivot.keyframe_insert('scale',frame=f)
        for c in curves(pivot):
            for p in c.keyframe_points:p.interpolation='LINEAR'
    dest=folder/'blender'/(k+'.blend')
    dest.parent.mkdir(parents=True,exist_ok=True)
    scene.frame_set(scene.frame_start)
    bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True)
    export()

def verify(k,m,folder):
    rig=Rig(m)
    links=linkage(m)
    ids=[s['id'] for s in links]
    assert len(ids)==(4 if k=='slingtsi' else 2) and 'yaw_trim' not in rig.channels
    for u in np.linspace(-1,1,101):
        rig.sample(dict(rudder=u),'rudder',u,ids)
    expected=set()
    if k=='slingtsi':
        for d in 'LR':
            expected.add(('yaw_link_cable_'+d,'Tension wire','yaw_link_spring_'+d,'Collar'))
            expected.add(('yaw_link_spring_'+d,'Collar','hull','Eye'))
    assert set(rig.contacts)==expected,(k,rig.contacts)
    assert all(t['rudder']==[-1,1] for t in rig.contacts.values())
    scene=open_scene(folder/'blender'/(k+'.blend'))
    nodes,tracks,get=read(folder/'glb'/(k+'.glb'))
    hz=scene.render.fps/scene.render.fps_base
    def track(name,path):
        times,vs=get(name,path)
        return lambda t: np.array([np.interp(t,times,v) for v in vs.T])
    rot=track('rudder','rotation')
    samplers={s['id']:track(s['id'],'translation' if 'travel'in s else 'scale') for s in links}
    hinge=bpy.data.objects['rudder']
    r=rig.s['rudder']
    scale=hinge.location.x/r['pv'][0]
    assert sum(n.get('name','').startswith('Link ') and 'mesh' in n for n in nodes)==sum(len(s['e']) for s in links)+sum(bool(e.get('yawMount')) for e in m['parts']['fuselage'])
    values=[]
    for f in range(scene.frame_start,scene.frame_end+1):
        scene.frame_set(f)
        t=(f-scene.frame_start)/hz
        q=hinge.matrix_basis.to_quaternion()
        assert abs(rot(t)@[q.x,q.z,-q.y,q.w])>.99999,(k,f)
        u=hinge.rotation_axis_angle[0]/r['angle']
        values.append(u)
        for s in links:
            pivot=bpy.data.objects[s['id']]
            if 'travel' in s:
                target=(np.array(s['pv'])+u*np.array(s['travel']))*scale
                actual=vec(target)
                assert np.allclose(pivot.location,actual,atol=1e-5)
            else:
                target=[1+u*s['springX'],1,1]
                assert np.allclose(pivot.scale,target,atol=1e-5)
            assert np.allclose(samplers[s['id']](t),target,atol=1e-5),(k,s['id'],f)
    assert min(values)<-.99 and max(values)>.99 and max(map(abs,values))<1.001
    print('PASS',k,len(values),'frames',len(ids),'moving groups, 101 positions, contacts',len(expected),flush=True)

if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:]
    folder=M if args[0]=='--installed' else Path(args[0]).resolve()
    for k in IDS:
        m=json.loads((M/(k+'.json')).read_bytes())
        if folder!=M:stage(k,m,folder)
        verify(k,m,folder)
