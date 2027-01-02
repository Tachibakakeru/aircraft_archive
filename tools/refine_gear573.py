"""Rebuild from v572 site and archive. Run via Blender from repository root."""
import sys, traceback
from pathlib import Path
import bpy
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
from refine_controls571 import M, ROOT, glb, geometry, correct, load, put_json, accessor, normals, locate, adjust
from refine_tips568 import packed, update_gltf
from refine_wings569 import add_node
W=ROOT/'models_src/gear573'
IDS='dh8a dh8b dh8c crj100 crj200 bonanza p180 erj135 erj140 erj145 sb20 sf34 stemmes12 f70 f100 ssj100 m350 m500'.split()


def shape(k,m,scale):
    mods=[];added=[];rebuilt=[]
    def change(e,w):
        v=geometry([e])[0]
        correct(e,w)
        mods.append((e['name'],v,geometry([e])[0]))
    def build(name,rows,color,parent):
        e=dict(name=name,c=color,t=0)
        v,f=packed(e,np.asarray(rows))
        parent['e'].append(e)
        added.append((name,v,f,color,parent))
    joints={s['id']:s for s in m['surfaces']}
    if k.startswith('crj'):
        for side,sign in [('L',-1),('R',1)]:
            for part in ['main_door_hinge_', 'main_door_leg_']:
                s=joints[part+side]
                s['pv'][1:]=[.678,sign*1.075]
            e=joints['main_door_inner_'+side]['e'][0]
            v=geometry([e])[0].copy()
            bevel=np.clip((.16-abs(v[:,2]))/.09,0,1)
            v[:,1]+=.007*bevel
            v[:,2]+=sign*.018*bevel
            change(e,v)
            e=joints['nose_door_leg_'+side]['e'][0]
            v=geometry([e])[0].copy()
            v[:,0]-=.030*np.clip((v[:,0]-5)*5,0,1)
            change(e,v)
    elif k.startswith('dh8'):
        for key,s in joints.items():
            if not (key.startswith('pod_door_') and key.endswith('_1')):continue
            e=s['e'][0]
            v=geometry([e])[0].copy()
            # Redistribute door camber, preserving both seam stations.
            x=(v[:,0]-v[:,0].min())/np.ptp(v[:,0])
            v[:,1]-=.005*np.clip(np.minimum(x,1-x)*7,0,1)
            change(e,v)
    elif k=='bonanza':
        for side,sign in [('L',-1),('R',1)]:
            nose=joints['nose_door_'+str(-sign)]['e'][0]
            v=geometry([nose])[0].copy()
            v[:,2]=sign*np.where(abs(v[:,2])<.03,.004,abs(v[:,2]))
            change(nose,v)
            # A hinged wheel cover fits the recess left by the strut-mounted shield.
            name='inner_main_'+side
            s=dict(id=name,part='gear',channel='gear',pv=[1.40334,1.061,.808*sign],
                   ax=[1.,0.,0.],angle=sign*np.pi/2,start=0,
                   motion=[[0,0],[.16,1],[.84,1],[1,0]],e=[])
            m['surfaces'].append(s)
            rows=[]
            for x,span in [(-.352,1.23),(-.327,1.3),(-.272,1.39),(-.223,1.433),
                           (-.217,1.322),(0,1.322),(.217,1.322),(.223,1.433),
                           (.272,1.39),(.327,1.3),(.352,1.23)]:
                row=[]
                for z in np.linspace(.808,span,3):
                    row.append((x+1.40334,1.055+.005*(x/.352)**2+.008*(z-.808),z*sign))
                rows.append(row+[(a,b+.011,c)for a,b,c in row[::-1]])
            build('Inboard wheel door '+side,rows,nose['c'],s)
    elif k=='p180':
        # A separate rear door cycles while the forward strut shield remains open on the ramp.
        for side,sign in [('L',-1),('R',1)]:
            s=dict(id='aft_main_'+side,part='gear',channel='gear',pv=[-.446,.565,.725*sign],
                   ax=[1.,0.,0.],angle=sign*np.pi*.49,start=0,
                   motion=[[0,0],[.17,1],[.84,1],[1,0]],e=[])
            m['surfaces'].append(s)
            rows=[]
            for x,span in [(-.668,1.104),(-.657,1.158),(-.635,1.209),(-.578,1.218),
                           (-.575,1.045),(-.45,1.045),(-.317,1.045),(-.314,1.216),
                           (-.256,1.202),(-.223,1.149)]:
                row=[]
                for z in np.linspace(.725,span,4):
                    row.append((x,.561+.003*((z-.95)/.25)**2+.001*((x+.446)/.23)**2,z*sign))
                rows.append(row+[(a,b+.005,c)for a,b,c in row[::-1]])
            build('Rear wheel closure '+side,rows,joints['outer_shield_'+side]['e'][0]['c'],s)
    elif k=='ssj100':
        for side,sign in [('L',-1),('R',1)]:
            e=next(e for e in joints['gear_'+side]['e'] if e['name'].startswith('Main leg shroud'))
            v=geometry([e])[0].copy()
            v[:,0]-=.0075*np.clip((v[:,0]-.51)/.055,0,1)
            change(e,v)
            s=dict(id='fuselage_main_'+side,part='gear',channel='gear',pv=[.3326,.4355,.353*sign],
                   ax=[1.,0.,0.],angle=sign*1.364,start=0,
                   motion=[[0,0],[.19,1],[.915,1],[1,0]],e=[])
            m['surfaces'].append(s)
            rows=[]
            for a in np.linspace(-1.51,1.51,29):
                x=.3326+.2015*np.sin(a)
                row=[]
                for z in np.linspace(.566-.2015*np.cos(a),.566+.2015*np.cos(a),3):
                    row.append((x,.433+.024*(z-.36)/.41,z*sign))
                rows.append(row+[(u,b+.005,c)for u,b,c in row[::-1]])
            build('Fuselage wheel door '+side,rows,e['c'],s)
    elif k.startswith('erj') or k in ('f70','f100'):
        for side,sign in [('L',-1),('R',1)]:
            if k.startswith('erj'):
                edge=geometry(joints['main_door_hinge_'+side]['e'])[0]
                lip=edge[abs(edge[:,2])>abs(edge[:,2]).max()-.001]
                for part in ['main_door_hinge_','main_door_leg_']:
                    joints[part+side]['pv'][1:]=[float(lip[:,1].mean()+.002),sign*float(abs(lip[:,2]).mean()-.006)]
            else:
                e=joints['main_door_hinge_'+side]['e'][0]
                v=geometry([e])[0].copy()
                v[:,0]+=.012*np.clip((v[:,0].min()+.12-v[:,0])/.12,0,1)
                change(e,v)
            jamb=next(e for e in m['parts']['wing'] if e['name']=='Wheel bay shoulder jamb.'+('001' if sign<0 else '003'))
            end=geometry([jamb])[0][:,0].max()+.002
            for e in joints['bay_flank_'+side]['e']:
                v=geometry([e])[0].copy()
                if v[:,0].min()<end:
                    v[:,0]+=np.clip((v[:,0].min()+.12-v[:,0])/.12,0,1)*(end-v[:,0].min())
                    change(e,v)
    elif k in ('sb20','sf34'):
        for side in 'LR':
            e=next(e for e in m['parts']['wing'] if e['name']=='Wing torsion box '+side)
            sec=geometry([e])[0].reshape(-1,28,3)
            d=geometry([joints['pod_door_'+side+sg+'_0']['e'][0] for sg in ('-1','1')])[0]
            left,right=min(abs(d[:,2]))-.017,max(abs(d[:,2]))+.017
            stations=[]
            for pos in [left-.022,left,right,right+.022]:
                w=(pos-abs(sec[1,0,2]))/(abs(sec[2,0,2])-abs(sec[1,0,2]))
                assert 0<w<1
                ring=(1-w)*sec[1]+w*sec[2]
                if left<=pos<=right:
                    # Notch the aft edge of the wing box around the swept volume.
                    u=ring[:,0]
                    u[:]=np.interp(u,[u.min(),u.max()],[d[:,0].max()+.012,u.max()])
                stations.append(ring)
            v,f=packed(e,np.vstack([sec[:2],stations,sec[2:]]))
            rebuilt.append((e['name'],v,f))
    elif k=='stemmes12':
        for side in 'LR':
            s=joints['door_'+side]
            s['motion']=[[0,1],[.83,1],[1,0]]
            e=s['e'][0]
            v=geometry([e])[0].copy()
            v[:,1]-=.012
            change(e,v)
    elif k in ('m350','m500'):
        # Rotate the fork as the leg folds. Ground steering stays independent.
        fork=joints['steer']
        assert fork['parent']=='leg_N' and fork['pv']==joints['leg_N']['pv']
        twist=dict(id='nose_swivel',parent='leg_N',part='gear',channel='gear',
                   pv=fork['pv'][:],ax=[0,1,0],angle=np.pi/2,start=0,
                   motion=joints['leg_N']['motion'],e=[])
        m['surfaces'].insert(m['surfaces'].index(fork),twist)
        fork['parent']=twist['id']
        for name in ('nose_door_-1','nose_door_1'):
            e=joints[name]['e'][0]
            v=geometry([e])[0].copy()
            v[:,2]=np.where(abs(v[:,2])<.03,np.sign(v[:,2])*.0045,v[:,2])
            change(e,v)
    m['meta']['gear573']=True
    return mods,added,rebuilt

def swivel(scene,g,buf):
    key='nose_swivel'
    leg=bpy.data.objects['leg_N']
    steer=bpy.data.objects['steer']
    assert steer.parent==leg
    pivot=bpy.data.objects.new(key,None)
    scene.collection.objects.link(pivot)
    pivot.parent=leg
    steer.parent=pivot
    pivot.rotation_mode='AXIS_ANGLE'
    pivot['channel']='gear'
    nodes=g['nodes']
    ix={n['name']:i for i,n in enumerate(nodes)}
    children=nodes[ix['leg_N']]['children']
    children[children.index(ix['steer'])]=len(nodes)
    nodes.append(dict(name=key,children=[ix['steer']],extras={'channel':'gear'}))
    a,=g['animations']
    src=next(c for c in a['channels'] if c['target']==dict(node=ix['leg_N'],path='rotation'))
    sm=a['samplers'][src['sampler']]
    q=accessor(g,buf,sm['output'],4).copy()
    q[:,1]=-q[:,2]
    q[:,2]=0
    times=accessor(g,buf,sm['input'],1).ravel().copy()
    for sec,(_,y,_,w) in zip(times,q):
        pivot.rotation_axis_angle=(2*np.arctan2(y,w),0,0,1)
        pivot.keyframe_insert(data_path='rotation_axis_angle',frame=round(float(sec)*scene.render.fps/scene.render.fps_base,3))
    from sync_flight_motion import curves
    for fc in curves(pivot):
        for pt in fc.keyframe_points:pt.interpolation='LINEAR'
    a['channels'].append(dict(sampler=len(a['samplers']),target=dict(node=len(nodes)-1,path='rotation')))
    a['samplers'].append(dict(sm,output=len(g['accessors'])))
    g['accessors'].append(dict(bufferView=len(g['bufferViews']),type='VEC4',componentType=5126,count=len(q)))
    g['bufferViews'].append(dict(buffer=0,byteOffset=len(buf),byteLength=q.nbytes))
    return buf+q.tobytes()

def stemme_doors(m,g,buf):
    from sync_flight_motion import curves
    a,=g['animations']
    for side in 'LR':
        key='door_'+side
        ob=bpy.data.objects[key]
        assert ob.rotation_mode=='AXIS_ANGLE'
        fc=next(c for c in curves(ob) if c.data_path=='rotation_axis_angle' and c.array_index==0)
        ch=next(c for c in a['channels'] if g['nodes'][c['target']['node']]['name']==key)
        sm=a['samplers'][ch['sampler']]
        q=accessor(g,buf,sm['output'],4)
        assert q.flags.writeable
        for p in fc.keyframe_points:
            if p.co[0]<10 or p.co[0]>71:
                p.co[1]=fc.evaluate(20)
        fc.update()
        q[:9]=q[19]
        q[71:]=q[19]
def animate(scene,g,buf,s,scale,m):
    name=s['id'];src=('gear_' if name.startswith('fuselage_') else 'leg_')+name[-1]
    pv=np.array(s['pv'])*scale
    parent=bpy.data.objects.new(name,None)
    scene.collection.objects.link(parent)
    parent.location=pv[[0,2,1]]*[1,-1,1]
    parent.rotation_mode='QUATERNION'
    parent['channel']='gear'
    ix=len(g['nodes'])
    g['nodes'].append(dict(name=name,translation=pv.tolist(),children=[],extras={'channel':'gear'}))
    g['scenes'][0]['nodes'].append(ix)
    a,=g['animations']
    ref=next(c for c in a['channels'] if c['target']['path']=='rotation' and g['nodes'][c['target']['node']]['name']==src)
    sampler=a['samplers'][ref['sampler']]
    assert sampler.get('interpolation','LINEAR')=='LINEAR'
    q=accessor(g,buf,sampler['output'],4).astype(float)
    # Match each archive's original gear cycle and hold.
    frames=accessor(g,buf,sampler['input'],1).ravel()*scene.render.fps/scene.render.fps_base
    linear=not name.startswith('inner_main_')
    stroke=np.interp(frames,[1,41,51,81] if name.startswith('fuselage_') else [1,41,43,83] if linear else [1,61,76,136],[0,1,1,0])
    t=np.interp(stroke,*zip(*s['motion']))
    if not linear:t=t*t*(3-2*t)
    angle=np.clip(t,0,1)*s['angle']*.5
    v=np.zeros_like(q,dtype='<f4')
    v[:,0]=np.sin(angle);v[:,3]=np.cos(angle)
    secs=accessor(g,buf,sampler['input'],1).ravel().copy()
    for time,(x,_,_,w) in zip(secs,v):
        parent.rotation_quaternion=(w,x,0,0)
        parent.keyframe_insert(data_path='rotation_quaternion',frame=float(time)*scene.render.fps/scene.render.fps_base)
    action=parent.animation_data.action
    for fc in action.layers[0].strips[0].channelbag(action.slots[0]).fcurves:
        for point in fc.keyframe_points:point.interpolation='LINEAR'
    g['accessors'].append(dict(bufferView=len(g['bufferViews']),type='VEC4',componentType=5126,count=len(v)))
    g['bufferViews'].append(dict(buffer=0,byteOffset=len(buf),byteLength=v.nbytes))
    # Allocate a separate buffer. Other accessors may still have live memoryviews.
    buf=buf+v.tobytes()
    a['channels'].append(dict(sampler=len(a['samplers']),target=dict(node=ix,path='rotation')))
    a['samplers'].append(dict(sampler,output=len(g['accessors'])-1))
    return buf,ix,parent

def hinges(m,g,scale):
    from mathutils import Vector
    for s in m['surfaces']:
        key=s['id']
        if not key.startswith(('main_door_hinge_', 'main_door_leg_')):continue
        parent=bpy.data.objects[key]
        pv=np.array(s['pv'])*scale
        node=next(n for n in g['nodes'] if n['name']==key)
        delta=pv-node['translation']
        node['translation']=pv.tolist()
        for idx in node['children']:
            child=g['nodes'][idx]
            child['translation']=(child['translation']-delta).tolist()
        d=Vector(delta[[0,2,1]]*[1,-1,1])
        parent.location+=d
        for child in parent.children:
            child.matrix_parent_inverse.translation-=d

def sync(k, *, W=W, shape=shape, version=573, retarget=None):
    dest=W/k
    dest.mkdir(exist_ok=True,parents=True)
    original=W/'old' if '--from-backup' in sys.argv else M
    m=load(original/(k+'.json'))
    assert not m['meta'].get('gear'+str(version))
    blend=k+'.blend';file=k+'.glb'
    g,buf=glb((original if original!=M else M/'glb')/file)
    nodes={n['name']:n for n in g['nodes'] if 'name'in n}
    bpy.ops.wm.open_mainfile(filepath=str((original if original!=M else M/'blender')/blend),load_ui=False,use_scripts=False)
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

    entries,added,rebuilt=shape(k,m,scale)

    if retarget:retarget(k,m,scene,g,buf,scale)
    if version==573 and k in ('m350','m500'):buf=swivel(scene,g,buf)
    changes={};parents={}
    for name,v,f,color,s in added:
        if s and s['id'] not in parents:
            buf,i,p=animate(scene,g,buf,s,scale,m)
            parents[s['id']]=(i,p)
        mesh=bpy.data.meshes.new(name)
        mesh.from_pydata((v[:,[0,2,1]]*[1,-1,1]*scale).tolist(),[],f.tolist())
        mesh.update()
        for face in mesh.polygons:face.use_smooth=True
        ob=bpy.data.objects.new(name,mesh)
        part=next((part for part,es in m['parts'].items() if any(e['name']==name for e in es)), 'gear')
        ob['partId']=part
        scene.collection.objects.link(ob)
        mat=bpy.data.materials.new(name)
        mat.diffuse_color=color
        mesh.materials.append(mat)
        add_node(g,name)
        g['materials'][-1]['pbrMetallicRoughness']['baseColorFactor']=color
        g['nodes'][-1]['extras']={'partId':part}
        if s:
            ix,p=parents[s['id']]
            ob.parent=p;ob.location=-p.location
            g['nodes'][ix]['children'].append(g['scenes'][0]['nodes'].pop())
            g['nodes'][-1]['translation']=(-np.array(s['pv'])*scale).tolist()
        changes[name]=((v*scale).astype('<f4'),normals(v,f).astype('<f4'),f.astype('<u2'))
    nodes={n['name']:n for n in g['nodes']}
    if k.startswith(("crj","erj")):hinges(m,g,scale)
    if k=='stemmes12':stemme_doors(m,g,buf)
    for name,v,f in rebuilt:
        matches=[ob for ob in bpy.data.objects if ob.name.endswith(name)]
        assert len(matches)==1,[ob.name for ob in matches]
        ob=matches[0]
        mesh=ob.data
        assert mesh.users==1
        mesh.clear_geometry()
        mesh.from_pydata((v[:,[0,2,1]]*[1,-1,1]*scale).tolist(),[],f.tolist())
        mesh.update()
        for face in mesh.polygons:face.use_smooth=True
        changes[ob.name]=((v*scale).astype('<f4'),normals(v,f).astype('<f4'),f.astype('<u2'))
    for write in (True,False):
        used=set();seen=set()
        for n,v,w in entries:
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
            (dest/file).write_bytes(update_gltf(g,buf,changes,local_space=True))
            bpy.context.preferences.filepaths.save_version=0
            scene.frame_set(1)
            assert 'FINISHED' in bpy.ops.wm.save_as_mainfile(filepath=str(dest/blend),compress=True)
            bpy.ops.wm.open_mainfile(filepath=str(dest/blend),load_ui=False,use_scripts=False)
            scene=bpy.context.scene
            g,buf=glb(dest/file)
            nodes={n['name']:n for n in g['nodes']}
    assert load(dest/(k+'.json'))==m
    for name,v,f,color,s in added:
        ob=bpy.data.objects[name]
        q=np.array([x.co[:] for x in ob.data.vertices])[:,[0,2,1]]*[1,1,-1]/scale
        assert np.max(abs(v-q))<.00001
        p=g['meshes'][nodes[name]['mesh']]['primitives'][0]
        assert np.max(abs(accessor(g,buf,p['attributes']['POSITION'],3)/scale-v))<.00001
    for key in parents:
        a,=g['animations']
        ch=next(c for c in a['channels'] if g['nodes'][c['target']['node']]['name']==key)
        sm=a['samplers'][ch['sampler']]
        for sec,(x,_,_,w) in zip(accessor(g,buf,sm['input'],1).ravel(),accessor(g,buf,sm['output'],4)):
            frame=float(sec)*scene.render.fps/scene.render.fps_base
            action=bpy.data.objects[key].animation_data.action
            fc=action.layers[0].strips[0].channelbag(action.slots[0]).fcurves
            assert np.allclose([c.evaluate(frame) for c in fc],(w,x,0,0),atol=.0001)
    print('VERIFIED',k,len(entries),len(rebuilt),len(added),round(scale,4),flush=True)

if __name__=='__main__':
    failed=[]
    for k in (sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else IDS):
        if k=='--from-backup':continue
        try:sync(k)
        except Exception:
            traceback.print_exc()
            failed.append(k)
            print('FAILED',k,flush=True)
    assert not failed,failed
