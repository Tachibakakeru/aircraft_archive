"""Reopen all three representations before installing the staged reversers."""
import sys, json, struct, hashlib
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import bpy
import numpy as np
from mathutils import Vector
from refine_reversers557 import transform, tree
from jet563 import paths, ORIG, W, M, TRI, TYPES, TAG, geometry, read_motion
from check_reverse561 import check

def read(path):
    return json.loads(path.read_bytes())

def close(a,b,where,eps=.00001):
    diff=np.max(np.abs(np.array(a)-np.array(b)))
    assert diff<eps, (where,diff)

def deployed(k,m,scale):
    # Shoot along the bore. An overlap test alone cannot detect an open
    # centre seam or an obstruction left in a stowed exhaust.
    pivot_doors = k=='b717'
    S=[s for s in m['surfaces'] if s.get('channel')=='reverse' and not s.get('tether')]
    stations='LR' if pivot_doors else 'LRC'
    for station in stations:
        pair=[s for s in S if s['id'].startswith(('bucket_' if pivot_doors else 'clamshell_')+station)]
        assert len(pair)==2
        pivot=np.mean([s['pv'] for s in pair],axis=0)
        y=2 if station=='C' else 1
        z=3-y
        radial=np.eye(3)[y]
        radius=(.440 if pivot_doors else .360 if station=='C' else .295)/scale
        assert all(abs(abs(s['ax'][z])-1)<.00001 for s in pair)
        for t in [0,1]:
            leaves=[]
            for s in pair:
                v,f=geometry(s['e'])
                a=np.array(transform(s,t,{}))
                leaves.append(tree(v@a[:3,:3].T+a[:3,3],f))
            for i in range(-9,10):
                for j in range(-9,10):
                    if i==0 or i*i+j*j>84:continue
                    eye=pivot + radius*(i*radial+j*np.eye(3)[z])/10
                    eye[0]-=1.8/scale
                    hit=any(b.ray_cast(Vector(eye),Vector((1,0,0)))[0] is not None for b in leaves)
                    assert hit==bool(t),(k,station,i,j,t)
        # Distance to the fixed spindle under full travel, independent
        # of which meshes are visible in the viewer.
        if not pivot_doors:
            shafts=[e for e in m['parts']['engine'] if e['name'].startswith('JT8D Shaft')]
            for s in pair:
                pads=[e for e in s['e'] if e['name'].startswith('JT8D Bearing shoe')]
                assert len(pads)==2
                for pad in pads:
                    p=geometry([pad])[0]
                    near=min(shafts,key=lambda e:np.linalg.norm(geometry([e])[0].mean(0)-p.mean(0)))
                    w=geometry([near])[0]
                    close(w[:,[0,y]].mean(0),pivot[[0,y]],station)
                    radial_range=np.linalg.norm((p-pivot)[:,[0,y]],axis=1)*scale
                    assert .0128<min(radial_range)<.0132
                    assert min(w[:,z])<p[:,z].mean()<max(w[:,z])

def controls(k,staged,after,scale):
    views=read(W/(k+'-mat.json'))
    for i in range(101):
        current={}
        for s in after:
            name=s['id']
            expected=transform(s,i/100,current)
            current[name]=expected
            actual=np.array(views[name][i]).reshape(4,4).T
            close(expected,actual,(k,name,i))
            close(actual[:3,:3].T@actual[:3,:3],np.eye(3),name)
            if s.get('rigidAt')=='end':
                mate=current[name.replace('ram_end_', 'ram_start_')]
                start=Vector(s['pv'])
                travel=Vector((s['tether'][2],0,0))
                close(current[name]@(start+travel),s['fixedEnd'],name)
                p=(mate@start)
                q=(current[name]@start)
                close(p,current[s['tether'][0]]@start,name)
                # The tip of the ram stays within the barrel, including
                # the extreme travel reached between the deployment gates.
                depth=.631-.408-(q-p).length*scale
                assert .08<depth<.24,(name,i,depth)
    deployed(k,staged,scale)

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def verify(k,install):
    files = paths(k)
    m = read(W/files[0])
    assert m['meta'].get('rigidBatches'), (k, 'run the batched takeoff checks')
    hits = check(k,m,W)
    print(k,len(hits),hits[:5],flush=True)
    assert not hits
    old = read(ORIG/files[0])
    before = [s for s in old['surfaces'] if s.get('channel')=='reverse']
    after = [s for s in m['surfaces'] if s.get('channel')=='reverse']
    assert len(before)*(5 if k=='b717' else 1)==len(after)
    assert [s for s in old['surfaces'] if s not in before]==[s for s in m['surfaces'] if s not in after]

    raw=(W/files[1]).read_bytes()
    g,tracks=read_motion(raw)
    _,prior=read_motion((ORIG/files[1].name).read_bytes())
    names={n['name']:n for n in g['nodes']}
    parent={g['nodes'][j]['name']:n['name'] for n in g['nodes'] for j in n.get('children',[])}
    assert len(names)==len(g['nodes'])
    scale=3.15 if k=='b717' else 3.3825 if k.startswith('b721') else 3.89
    controls(k,m,after,scale)
    for key,(t,arr) in prior.items():
        if k in TRI and key[0].startswith('bucket_'):
            assert key not in tracks
        else:
            assert np.array_equal(t,tracks[key][0]) and np.array_equal(arr,tracks[key][1]),key
    bpy.ops.wm.open_mainfile(filepath=str(W/files[2]),load_ui=False,use_scripts=False)
    sc=bpy.context.scene
    sc.frame_set(sc.frame_start)
    offset=28+struct.unpack_from('<I',raw,12)[0]
    def unpack(index):
        a=g['accessors'][index]
        view=g['bufferViews'][a['bufferView']]
        start=offset+view.get('byteOffset',0)+a.get('byteOffset',0)
        count=a['count']*(3 if a['type']=='VEC3' else 1)
        return np.frombuffer(raw,{5126:'<f4',5123:'<u2'}[a['componentType']],count,start).reshape(-1,3)
    total=0
    triangles=0
    for s in [dict(e=m['parts']['engine'],pv=[0,0,0],id=None)]+after:
        for e in s['e']:
            key=e['name']
            if not key.startswith(('BR715 ',TAG)):continue
            ob=sc.objects[key]
            assert parent.get(key)==s['id']==(ob.parent.name if ob.parent else None)
            v,f=geometry([e])
            v=(v-s['pv'])*scale
            a,b,c=v[f].transpose(1,0,2)
            assert np.linalg.norm(np.cross(b-a,c-a),axis=1).min()>1.e-11,(key,'degenerate')
            if not key.startswith('BR715 End face'):
                assert np.sum(np.cross(a-v.mean(0),b-v.mean(0))*(c-v.mean(0)))>0,key
            mesh=g['meshes'][names[key]['mesh']]['primitives'][0]
            close(unpack(mesh['attributes']['POSITION']),v,key,3e-6)
            assert np.array_equal(unpack(mesh['indices']),f)
            coords=np.empty(v.size,'f')
            ob.data.vertices.foreach_get('co',coords)
            close(coords.reshape(-1,3)[:,[0,2,1]]*[1,1,-1],v,key,3e-6)
            idx=np.empty(f.size,'i')
            ob.data.loops.foreach_get('vertex_index',idx)
            assert np.array_equal(idx,f.ravel())
            total+=1
            triangles+=len(f)
    assert total==len([n for n in names if n.startswith((TAG,'BR715 '))])
    t,q=prior[before[0]['id'],'rotation']
    u=np.clip(2*np.arctan2(np.linalg.norm(q[:,:3],axis=1),abs(q[:,3]))/abs(before[0]['angle']),0,1)
    assert min(u)<1e-4 and max(u)>.9999
    frames=np.rint((t-t[0])*sc.render.fps/sc.render.fps_base)+sc.frame_start
    poses=[{} for _ in u]
    for s in after:
        name=s['id']
        n=names[name]
        ob=sc.objects[name]
        ad=ob.animation_data
        curves=ad.action.layers[0].strips[0].channelbag(ad.action_slot).fcurves
        def values(path):
            rows=[]
            for i,v in enumerate(getattr(ob,path)):
                f=curves.find(path,index=i)
                rows.append([f.evaluate(x) for x in frames] if f else [v]*len(t))
            return np.array(rows).T
        def samples(path,default):
            if (name,path) in tracks:
                times,data=tracks[name,path]
                close(t,times,name)
                return data
            return np.tile(n.get(path,default),(len(t),1))
        rot=samples('rotation',[0,0,0,1])
        pos=samples('translation',[0,0,0])
        close(samples('scale',[1,1,1]),1.,name)
        close(values('scale'),1.,name)
        close(values('location')[:,[0,2,1]]*[1,1,-1],pos,name)
        if ob.rotation_mode=='AXIS_ANGLE':
            axis=values('rotation_axis_angle')
            br=np.column_stack([axis[:,[1,3,2]]*[1,1,-1]*np.sin(axis[:,0:1]/2),np.cos(axis[:,0]/2)])
        else:
            assert ob.rotation_mode=='QUATERNION'
            br=values('rotation_quaternion')[:,[1,3,2,0]]*[1,1,-1,1]
        close(br,rot,(name,'Blender vs GLB rotation'))
        for i,amt in enumerate(u):
            mat=poses[i][name]=transform(s,float(amt),poses[i])
            q=mat.to_quaternion()
            close(pos[i],(mat@Vector(s['pv']))*scale,(name,'translation',i))
            close(rot[i],[q.x,q.y,q.z,q.w],(name,'rotation',i))
    report=dict(model=k,newMeshes=total,triangles=triangles,frames=len(t),nodes=len(after),
                collisions=hits,preserved=len([a for a in prior if a in tracks]),
                digests=[digest(W/f) for f in files])
    if install:
        for i,f in enumerate(files):
            assert digest(M/f) in (digest(ORIG/f.name),report['digests'][i]),(k,f)
        for i,f in enumerate(files):
            temp=W/(k+'.tmp')
            temp.write_bytes((W/f).read_bytes())
            temp.replace(M/f)
            assert digest(M/f)==report['digests'][i]
    (W/(k+'-verified.json')).write_text(json.dumps(report))
    print('OK',k,total,triangles,len(t),len(after),flush=True)

if __name__=="__main__":
    args=sys.argv[sys.argv.index('--')+1:]
    for k in [arg for arg in args if not arg.startswith('--')] or TYPES:
        assert k in TYPES
        verify(k,'--install' in args)
