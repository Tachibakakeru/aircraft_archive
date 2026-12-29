"""Apply the v509 seam relief to the archive model, Blender and binary glTF.
Run Blender in background with -- <QA folder> [ids]. The mesh coordinates in
the three formats differ by a uniform scale, a basis change and a node rest
offset. Operate on each object's own bounding box, not its parent pivot.
"""
import sys,json,struct,os
from pathlib import Path
import bpy
import numpy as np
from base64 import b64decode
sys.path.insert(0,str(Path(__file__).resolve().parent))
from sync_flight_motion import M,read,curves,stem
C5={'c5m','c5c','c5a','c5b'}
ROOTS={'da20':1.902,'da40':1.885,'velise':2.136}
NOSE_LINES=set('b744 b762 b763 b763f b764 c909 cl3500 cl650 crj100 crj200 crj1000 crj700 crj900 dreamlifter g400 g500 g600 g700 g800 global5500 global6500 global7500 global8000'.split())
TABS={'bonanza','m350','m500'}
TYPES=TABS|NOSE_LINES|C5|set(ROOTS)|{'a343','a346','a380','l410ng','bonanza','pilot100i'}
def changes(k,s,e):
    name=e['name']
    # Fractional scaling about the centre, then offset in normalised units.
    if k in NOSE_LINES and s=='gear_nose' and name in {'Brake line.003','Brake line.007'}:
        # Terminate the last line at the outside of the stationary lower
        # torque link. The old tail extended through the steerable piston.
        fx,fy=.55,.32
        return (fx,fy,1),((1-fx)*e['qs'][0]*32767.5,(1-fy)*e['qs'][1]*32767.5,0)
    if k=='l410ng' and name.startswith('Fork link') and s=='steer_nose':
        return (1,1,.85),(0,0,.008 if e['qo'][2]>0 else -.008)
    if k in {'a343','a346','a380'} and name=='Fin foot':
        return ((1,.79,1),(0,-.008,0)) if k=='a380' else ((1,.91,1),(0,-.004,0))
    if k in {'bonanza','pilot100i'} and name=='Rudder':
        return (.982,.987,.96),(-.011,-.004,0)
    if k in TABS and name in ('Elevator','Elevator.001'):
        return (1,1,1),(0,0,0)
    if name=='Rudder' and k in ROOTS:
        # Shorten at the root, keeping the upper edge fixed and the leading edge on the hinge.
        h=65535*e['qs'][1]
        d=ROOTS[k]-e['qo'][1]
        return (1,1-d/h,1),(0,d/2,0)
    if k in C5:
        if s.startswith(('fold_bay_door','bay_door')):
            return (1,.9994,.9994),(0,0,0)
        if name=='Nose trunnion sleeve':
            return (1,.865,1),(0,.00712,0)
        if name=='Nose telescope.001':
            return (1,1.128,1),(0,.00605,0)
        if name=='Fin head fairing' and k in ('c5a','c5b'):
            return (1,.77,1),(0,-.0115,0)
def recess(verts):
    # The source has 24 span stations and 16 points on each face. Preserve
    # the airfoil by interpolating the old skins. Two close stations at
    # each end form the sidewalls of the cutout without changing topology.
    assert verts.shape==(768,3)
    grid=verts.reshape(24,2,16,3)
    assert np.max(np.ptp(grid[:,:,:,2].reshape(24,32),axis=1))<1e-4
    result=grid.copy()
    stations=[.108,.146,.184,.186,*np.linspace(.22,.438,6),.474,.476,*np.linspace(.52,.986,12)]
    for j,t in enumerate(stations):
        u=23*(t-.108)/(.986-.108)
        l=min(int(u),22)
        row=grid[l]+(u-l)*(grid[l+1]-grid[l])
        result[j]=row
        if .186<=t<=.474:
            for face,points in enumerate(row):
                ordered=points[np.argsort(points[:,0])]
                tip=ordered[-1,0]
                xs=tip+(points[:,0]-tip)*((.869-.67)/.33)
                result[j,face,:,0]=xs
                result[j,face,:,1]=np.interp(xs,ordered[:,0],ordered[:,1])
    return result.reshape(-1,3)


def match_recess(ar,base,target,units):
    # glTF may split vertices along normals or reorder them.
    points=ar.astype(float)/units
    points+=base.min(0)-points.min(0)
    nearest=np.argmin(((points[:,None,:]-base[None,:,:])**2).sum(2),axis=1)
    assert np.max(np.abs(points-base[nearest]))<.00025
    ar[:]+=(target[nearest]-base[nearest])*units


def fit(k,folder):
    name=stem(k)
    source=M/'blender'/(name+'.blend')
    glb=M/'glb'/(name+'.glb')
    model=M/(k+'.json')
    backup=folder/'beforeFit'
    backup.mkdir(exist_ok=True)
    import shutil
    for f in [model,glb,source]:
        if not (backup/f.name).exists():shutil.copyfile(f,backup/f.name)
    m=read(backup/model.name)
    if m.get('meta',{}).get('clearanceVersion')==509:
        raise RuntimeError('Already fitted. Start from an unmodified matching set: '+k)
    if k=='a343' and read(model)['meta'].get('cabinSection') and not m['meta'].get('cabinSection'):
        raise RuntimeError('This snapshot predates the A340 cabin. Use a new QA folder.')
    m['meta']['clearanceVersion']=509
    bpy.ops.wm.open_mainfile(filepath=str(backup/source.name),load_ui=False,use_scripts=False)
    bpy.context.preferences.filepaths.save_version=0
    scene=bpy.context.scene
    scene.frame_set(1)
    buf=(backup/glb.name).read_bytes()
    n=struct.unpack_from('<I',buf,12)[0]
    g=json.loads(buf[20:20+n]);binary=bytearray(buf[28+n:])
    nodes={v['name']:i for i,v in enumerate(g['nodes']) if 'name'in v}
    def update(e,h):
        change=changes(k,h,e)
        if not change:return 0
        key=e['name']
        scale,delta=map(np.array,change)
        obj=bpy.data.objects[key]
        assert obj.data.users==1 and obj.matrix_basis.to_quaternion().angle<1e-5,key
        v=np.frombuffer(b64decode(e['q']),'<u2').reshape(-1,3)*e['qs']+e['qo']
        node=g['nodes'][nodes[key]]
        prim,=g['meshes'][node['mesh']]['primitives']
        a=g['accessors'][prim['attributes']['POSITION']]
        view=g['bufferViews'][a['bufferView']]
        assert a['componentType']==5126 and not view.get('byteStride')
        aa=np.frombuffer(binary,'<f4',a['count']*3,a.get('byteOffset',0)+view.get('byteOffset',0)).reshape(-1,3)
        units=np.linalg.norm(np.ptp(aa,axis=0))/np.linalg.norm(np.ptp(v,axis=0))
        assert np.allclose(np.ptp(aa,axis=0),np.ptp(v,axis=0)*units,atol=1e-4),key
        bb=np.array([pt.co[:] for pt in obj.data.vertices])[:,[0,2,1]]*[1,1,-1]
        assert np.allclose(np.ptp(aa,axis=0),np.ptp(bb,axis=0),atol=.0001),key
        offset=None
        if key=='Rudder' and k in ROOTS:
            x,y,z=next(s['ax'] for s in m['surfaces'] if s['id']==h)
            offset=x/y*2*delta[1]
        cut=k in TABS and key.startswith('Elevator')
        if cut:
            # Current light-aircraft builders already have the opening.
            if np.ptp(np.diff(v[::32,2]))>.001:return 1
            target=recess(v)
        for ar in [aa,bb]:
            if cut:match_recess(ar,v,target,units)
            if offset:ar[ar[:,1]<ar[:,1].mean(),0]+=offset*units
            centre=(ar.max(0)+ar.min(0))/2
            ar[:]=(ar-centre)*scale+centre+delta*units
        if cut:
            from base64 import b64encode
            v=target
            e['qo']=v.min(0).tolist()
            e['qs']=(np.ptp(v,axis=0)/65535).tolist()
            e['q']=b64encode(np.rint((v-e['qo'])/e['qs']).astype('<u2').tobytes()).decode()
        if offset:
            from base64 import b64encode
            v[v[:,1]<v[:,1].mean(),0]+=offset
            e['qo'][0]=float(v[:,0].min())
            e['qs'][0]=float(np.ptp(v[:,0]))/65535
            e['q']=b64encode(np.rint((v-e['qo'])/e['qs']).astype('<u2').tobytes()).decode()
        a.update(min=aa.min(0).tolist(),max=aa.max(0).tolist())
        for pt,(x,y,z)in zip(obj.data.vertices,bb):pt.co=(x,-z,y)
        obj.data.update()
        e['qo']=(np.array(e['qo'])*scale+(v.max(0)+v.min(0))*.5*(1-scale)+delta).tolist()
        e['qs']=(np.array(e['qs'])*scale).tolist()
        return 1
    count=sum(update(e,'*')for es in m['parts'].values()for e in es)
    count+=sum(update(e,s['id'])for s in m['surfaces']for e in s['e'])
    if k in C5:
        # Keep all three sections nested at the kneeling stop, rather than
        # dragging both gland rings below the fork and through the axle.
        anim=g['animations'][0]
        def add(a,typ):
            a=np.array(a,dtype='<f4')
            record=dict(bufferView=len(g['bufferViews']),componentType=5126,count=len(a),type=typ)
            if typ=='SCALAR':record.update(min=[float(a.min())],max=[float(a.max())])
            g['accessors'].append(record)
            g['bufferViews'].append(dict(buffer=0,byteOffset=len(binary),byteLength=a.nbytes))
            binary.extend(a.tobytes())
            return len(g['accessors'])-1
        # Compound hinge approximation. Move the seam outboard with door
        # opening to clear the curved aft fairing, leave the fully shut door flush.
        for side,sign in [('L',-1),('R',1)]:
            key='aft_petal_'+side
            door=next(j for j in m['surfaces'] if j['id']==key)
            door['travel']=[0,-.025,.08*sign]
            ob=bpy.data.objects[key]
            base=ob.location.copy()
            phase=next(c for c in curves(ob) if c.data_path=='rotation_axis_angle' and c.array_index==0)
            times=[];translations=[]
            start=min(g['accessors'][sm['input']]['min'][0] for sm in anim['samplers'])
            for f in range(1,scene.frame_end+1):
                u=min(1,abs(phase.evaluate(f)/door['angle']))
                x,y,z=base
                ob.location=(x,y-u*6.275*door['travel'][2],z+u*6.275*door['travel'][1])
                ob.keyframe_insert('location',frame=f)
                x,y,z=ob.location
                times.append(start+(f-1)*scene.render.fps_base/scene.render.fps)
                translations.append([x,z,-y])
            assert np.ptp(np.array(translations)[:,2])>.49
            target=dict(node=nodes[key],path='translation')
            chan=next((c for c in anim['channels'] if c['target']==target),None)
            if chan is None:
                chan=dict(target=target);anim['channels'].append(chan)
            chan['sampler']=len(anim['samplers'])
            anim['samplers'].append(dict(input=add(times,'SCALAR'),output=add(translations,'VEC3'),interpolation='LINEAR'))
        for i,(stroke,shrink)in enumerate(((.115,.376),(.412,.805))):
            key='kneeling_sleeve_'+str(i)
            s=next(j for j in m['surfaces']if j['id']==key)
            s['travel'][1]=-stroke/6.275;s['payout']=-shrink
            obj=bpy.data.objects[key]
            base=obj.location.copy()
            fc=curves(obj)
            for c in list(fc):
                if c.data_path in ['location','scale']:fc.remove(c)
            mat=bpy.data.objects['Kneeling airframe']
            shift=next(c for c in curves(mat)if c.data_path=='location' and c.array_index==2)
            scales=[];positions=[]
            for f in range(1,scene.frame_end+1):
                u=max(0,min(1,-shift.evaluate(f)/1.45))
                obj.location.z=base.z-u*stroke;obj.scale.z=1-u*shrink
                obj.keyframe_insert('location',frame=f);obj.keyframe_insert('scale',frame=f)
                scales.append([1,obj.scale.z,1])
                x,y,z=obj.location;positions.append([x,z,-y])
            times=[(f-1)/scene.render.fps+min(g['accessors'][sm['input']]['min'][0]for sm in anim['samplers']) for f in range(1,scene.frame_end+1)]
            ti=add(times,'SCALAR')
            for field,values in [('translation',positions),('scale',scales)]:
                target=dict(node=nodes[key],path=field)
                chan=next((ch for ch in anim['channels']if ch['target']==target),None)
                if not chan:
                    chan=dict(target=target);anim['channels'].append(chan)
                chan['sampler']=len(anim['samplers'])
                anim['samplers'].append(dict(input=ti,output=add(values,'VEC3'),interpolation='LINEAR'))
    assert count>0
    g['buffers'][0]['byteLength']=len(binary)
    head=json.dumps(g,ensure_ascii=False,separators=(',',':')).encode()
    head+=b' '*(-len(head)%4)
    dest=folder/'fit'
    dest.mkdir(exist_ok=True)
    (dest/glb.name).write_bytes(struct.pack('<4sIIII',b'glTF',2,28+len(head)+len(binary),len(head),0x4e4f534a)+head+struct.pack('<I4s',len(binary),b'BIN\0')+binary)
    (dest/model.name).write_text(json.dumps(m,ensure_ascii=False,separators=(',',':'),allow_nan=False),encoding='utf8')
    scene.frame_set(1)
    bpy.ops.wm.save_as_mainfile(filepath=str((dest/source.name).resolve()),compress=True)
    for f in [model,source,glb]:os.replace(dest/f.name,f)
    print('FIT',k,count,flush=True)

if __name__=='__main__':
    folder,*ids=sys.argv[sys.argv.index('--')+1:]
    for k in ids or sorted(TYPES):fit(k,Path(folder).resolve())
