"""Rebuild from v571 site and archive. Run via Blender from repository root."""
import sys, json, re, traceback
from pathlib import Path
import bpy
import numpy as np
from mathutils.bvhtree import BVHTree
sys.path.insert(0,str(Path(__file__).resolve().parent))
from refine_controls571 import M, ROOT, glb, geometry, correct, load, put_json, accessor, groups, normals, locate, adjust
from refine_tips568 import packed, update_gltf
from refine_wings569 import add_node
W=ROOT/'models_src/highlift572'
IDS='f70 f100 a380 b772 b772er b77l b773 b77w b77f b77wsf b779 b788 b789 b78x b731 b732 b733 b734 b735 an124 da50'.split()
SEAL=IDS[3:14]
CLASSIC=('b772','b772er','b773')

def shape(k,m,scale):
    mods=[];removed=set();added=[]
    def change(e,w):
        v=geometry([e])[0]
        correct(e,w)
        mods.append((e['name'],v,geometry([e])[0]))
    def build(name,rows,color,parent=None):
        e=dict(name=name,c=color,t=0)
        v,f=packed(e,np.asarray(rows))
        (parent['e'] if parent else m['parts']['wing']).append(e)
        added.append((name,v,f,color,parent))
    joints={s['id']:s for s in m['surfaces']}
    ctrl={c['id']:c for c in m['controls']}
    if k in ['f70','f100']:
        # Preserve each wing station, weld the old slat splits into one fixed shell.
        for side in 'LR':
            rows=[]
            for j in range(5):
                e=joints[f'slat_{side}_{j}']['e'][0]
                a,b=geometry([e])[0].reshape(2,18,3)
                assert abs(a[0,2])<abs(b[0,2])
                if rows:rows[-1]=(rows[-1]+a)/2
                else:rows.append(a)
                rows.append(b)
            build('Fixed leading edge '+side,rows,e['c'])
        removed.update(s['id'] for s in m['surfaces'] if s.get('channel')=='slats')
        m['surfaces']=[s for s in m['surfaces'] if s['id'] not in removed]
        m['controls'].remove(ctrl['slats'])
    elif k=='a380':
        ctrl['slats']['label']=dict(zh='內側下垂前緣與外側縫翼',en='Droop noses and slats',ja='内側ドループノーズと外側スラット')
        for side in 'LR':
            s=joints['leading_edge_tracks_'+side]
            rods=[e for e in s['e'] if re.match('Slat guide '+side+' [01](?:[.]|$)',e['name'])]
            assert len(rods)==4
            removed.update(e['name'] for e in rods)
            s['e']=[e for e in s['e'] if e not in rods]
    elif k in SEAL:
        ctrl['slats']['label']=dict(zh='前緣縫翼與密封克魯格襟翼',en='Slats and seal Kruegers',ja='前縁スラットとシールクルーガーフラップ')
        for side,sign in [('R',1),('L',-1)]:
            e=joints['slat_'+side+'_0']['e'][0]
            a,b=geometry([e])[0].reshape(2,18,3)
            # Only the -8 / -9 seal span is dimensioned in ESF D-05.9.
            width=(.5842 if k.startswith('b78') else .51)/scale
            clearance=.021/scale
            span=abs(b[0,2]-a[0,2])
            c=np.ptp(b[:,0])
            cut=(width+2*clearance+(.125 if k in CLASSIC else .069)*c)/span
            root=a
            if k in CLASSIC:
                # Clear root and outboard pylon lip at the larger deflection.
                root=a+(b-a)*(.084/scale/span)
                out=joints['slat_'+side+'_1']['e'][0]
                r,t=geometry([out])[0].reshape(2,18,3)
                change(out,np.vstack((r+(t-r)*(.064/scale/abs(t[0,2]-r[0,2])),t)))
            change(e,np.vstack((root,b+(a-b)*cut)))
            inner=b+(a-b)*(width+2*clearance)/span
            # Level hinge seat below the fairing. Preserve the upper mould line.
            x=b[0,0]-.025*c
            y=b[0,1]-(.155 if k in ['b77l','b77w','b77wsf','b779'] else .199)*c
            slices=np.linspace(inner,b,7)
            for row in slices:
                t=(x-row[9:,0])/c
                seat=y+c*(.032-.44*np.maximum(t,-.106))
                y0=row[9:,1].copy()
                w=np.clip(np.minimum((t+.105)/.1,(.56-t)/.22),0,1)
                row[9:,1]=np.maximum(y0+w*(seat-y0),seat)
            build('Strut shoulder '+side,slices,e['c'])
            # Two brackets under the fixed skin anchor the hinge ends.
            for j,offset in enumerate((.5*clearance,width+1.5*clearance)):
                bracket=[]
                for dz in [-.43*clearance,.43*clearance]:
                    station=inner[0,2]+sign*(offset+dz)
                    bracket.append([[x+c*u,y+c*h,station] for u,h in
                                    [(.018,.004),(.018,.084),(-.018,.084),(-.018,.004)]])
                build(f'Seal bearing {side}{j}',bracket,[.38,.45,.50,1])
            length=.164 if k in ['b77l','b77w','b77wsf'] else (.166 if k=='b779' else (.212 if k=='b77f' else .25))
            z=inner[0,2]+sign*clearance
            pivot=[float(x),float(y),float(z)]
            s=dict(id='seal_krueger_'+side,channel='slats',part='wing',pv=pivot,
                   ax=[0,0,1],angle=float(np.deg2rad(143)),start=0,e=[])
            m['surfaces'].append(s)
            # A rounded, tapered underwing leaf and its hinge barrel.
            rows=[];rings=[]
            for u,d in [(0,.93),(.045,1),(.955,1),(1,.93)]:
                station=z+sign*width*u
                rows.append([[x-c*d*length*t,y-c*(length*.52*t-h*(.005+.008*np.sin(t*np.pi))),station]
                            for h in (1,-1) for t in np.linspace(0,1,10)[::h]])
                station+=sign*(2*u-1)*.069*clearance
                rings.append([[x+c*.023*np.cos(t),y+c*.023*np.sin(t),station] for t in np.arange(16)*np.pi/8])
            build('Seal flap '+side,rows,[.66,.72,.79,1],s)
            build('Seal hinge '+side,rings,[.34,.40,.47,1],s)
    elif k.startswith('b73'):
        tails=[geometry([e])[0] for g,e in groups(m) if e['name'].startswith('Moving flap track fairing tail')]
        for e in m['parts']['wing']:
            if not e['name'].startswith('Fixed flap track fairing'):continue
            v=geometry([e])[0]
            if abs(v[:,2].mean())>min(abs(q[:,2].mean()) for q in tails)+.01:continue
            q=min(tails,key=lambda q:abs(v[:,2].mean()-q[:,2].mean()))
            end=v[v[:,0]<v[:,0].min()+.002].mean(0)
            start=q[q[:,0]>q[:,0].max()-.002].mean(0)
            shift=start-end
            shift[0]+=.137*np.ptp(q[:,1])
            shift[2]=0
            t=(v[:,0].max()-v[:,0])/np.ptp(v[:,0])
            change(e,v+(t*t)[:,None]*shift)
        assert len(mods)==2
    else:
        for s in m['surfaces']:
            if s.get('channel')!='flaps':continue
            shells=[e for e in s['e'] if e['name'].startswith(('Moving track boat','Aft fairing'))]
            if not shells:continue
            panels=[e for e in s['e'] if re.match('^(Fowler leaf|Flap)([.]|$)',e['name'])]
            u,f=geometry(panels)
            box=BVHTree.FromPolygons(u.tolist(),f.tolist(),all_triangles=True)
            for e in shells:
                v=geometry([e])[0];bottom=v[:,1].min()
                cap=1.
                for x,y,z in v:
                    hit=box.ray_cast((x,bottom-1,z),(0,1,0))[0]
                    if hit and y>bottom+.00001:
                        cap=min(cap,(hit.y-bottom-.0015)/(y-bottom))
                print(k,e['name'],round(cap,4))
                assert cap>.3
                if cap<1:
                    v[:,1]=bottom+(v[:,1]-bottom)*cap
                    change(e,v)
    m['meta']['highlift572']=True
    return mods,removed,added

def remove(g,names):
    if not names:return
    assert not g.get('skins')
    nodes=g['nodes']
    # Blender may prefix the guide mesh names.
    for name in list(names):
        if name not in bpy.data.objects:
            matches=[o.name for o in bpy.data.objects if o.name.endswith(name)]
            assert len(matches)==1,(name,matches)
            names.remove(name);names.add(matches[0])
    for name in list(names):
        names.update(c.name for c in bpy.data.objects[name].children_recursive)
    assert names.issubset(n['name'] for n in nodes)
    for name in names:bpy.data.objects.remove(bpy.data.objects[name],do_unlink=True)
    kept=[i for i,n in enumerate(nodes) if n['name'] not in names]
    ids={i:j for j,i in enumerate(kept)}
    g['nodes']=[nodes[i] for i in kept]
    for n in g['nodes']:
        if 'children' in n:
            n['children']=[ids[i] for i in n['children'] if i in ids]
            if not n['children']:del n['children']
    for s in g['scenes']:s['nodes']=[ids[i] for i in s['nodes'] if i in ids]
    meshids=sorted({n['mesh'] for n in g['nodes'] if 'mesh' in n})
    mapping={i:j for j,i in enumerate(meshids)}
    for n in g['nodes']:
        if 'mesh' in n:n['mesh']=mapping[n['mesh']]
    g['meshes']=[g['meshes'][i] for i in meshids]
    for a in g['animations']:
        a['channels']=[c for c in a['channels'] if c['target']['node'] in ids]
        samps=sorted({c['sampler'] for c in a['channels']})
        a['samplers']=[a['samplers'][i] for i in samps]
        for c in a['channels']:
            c['target']['node']=ids[c['target']['node']]
            c['sampler']=samps.index(c['sampler'])

def animate(scene,g,buf,s,scale,m):
    name=s['id'];src='slat_'+name[-1]+'_0'
    pv=np.array(s['pv'])*scale
    parent=bpy.data.objects.new(name,None)
    scene.collection.objects.link(parent)
    parent.location=pv[[0,2,1]]*[1,-1,1]
    parent.rotation_mode='QUATERNION'
    parent['channel']='slats'
    ix=len(g['nodes'])
    g['nodes'].append(dict(name=name,translation=pv.tolist(),children=[],extras={'channel':'slats'}))
    g['scenes'][0]['nodes'].append(ix)
    a,=g['animations']
    ref=next(c for c in a['channels'] if c['target']['path']=='rotation' and g['nodes'][c['target']['node']]['name']==src)
    sampler=a['samplers'][ref['sampler']]
    assert sampler.get('interpolation','LINEAR')=='LINEAR'
    q=accessor(g,buf,sampler['output'],4).astype(float)
    full=abs(next(r['angle'] for r in m['surfaces'] if r['id']==src))
    t=2*np.arcsin(np.linalg.norm(q[:,:3],axis=1))/full
    assert .95<t.max()<1.01 and t.min()<.01,t.max()
    angle=np.clip(t,0,1)*s['angle']*.5
    v=np.zeros_like(q,dtype='<f4')
    v[:,2]=np.sin(angle);v[:,3]=np.cos(angle)
    secs=accessor(g,buf,sampler['input'],1).ravel().copy()
    for time,(_,_,z,w) in zip(secs,v):
        parent.rotation_quaternion=(w,0,-z,0)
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

def angles(m,g,buf):
    from sync_flight_motion import curves
    a,=g['animations']
    for s in m['surfaces']:
        if not s['id'].startswith('slat_'):continue
        obj=bpy.data.objects[s['id']]
        assert obj.rotation_mode=='AXIS_ANGLE'
        ratio=(35 if s['id'].endswith('_0') else 31.6)/20
        s['angle']*=ratio
        fc=next(c for c in curves(obj) if c.data_path=='rotation_axis_angle' and c.array_index==0)
        for p in fc.keyframe_points:
            p.co[1]*=ratio
            p.handle_left[1]*=ratio
            p.handle_right[1]*=ratio
        fc.update()
        ch=next(c for c in a['channels'] if g['nodes'][c['target']['node']]['name']==obj.name)
        sm=a['samplers'][ch['sampler']]
        q=accessor(g,buf,sm['output'],4).copy()
        ch['sampler']=len(a['samplers'])
        sm=dict(sm,output=len(g['accessors']))
        a['samplers'].append(sm)
        g['accessors'].append(dict(bufferView=len(g['bufferViews']),type='VEC4',componentType=5126,count=len(q)))
        g['bufferViews'].append(dict(buffer=0,byteOffset=len(buf),byteLength=q.nbytes))
        theta=np.arcsin(q[:,:3]@s['ax'])*ratio
        q[:,:3]=np.outer(np.sin(theta),s['ax'])
        q[:,3]=np.cos(theta)
        assert np.isclose(max(abs(theta))*2,abs(s['angle']))
        buf=buf+q.tobytes()
    return buf

def sync(k):
    dest=W/k
    dest.mkdir(exist_ok=True,parents=True)
    original=W/'old' if '--from-backup' in sys.argv else M
    m=load(original/(k+'.json'))
    assert not m['meta'].get('highlift572')
    write=True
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
    if k=='an124':
        # The loading animation translates the root pivot even in frame 1.
        scale=-nodes['Moving track boat']['translation'][0]/next(s['pv'][0] for s in m['surfaces'] if s['id']=='flap_L0')
    assert scale>0

    entries,removed,added=shape(k,m,scale)
    remove(g,removed)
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
        ob['partId']='wing'
        scene.collection.objects.link(ob)
        mat=bpy.data.materials.new(name)
        mat.diffuse_color=color
        mesh.materials.append(mat)
        add_node(g,name)
        g['materials'][-1]['pbrMetallicRoughness']['baseColorFactor']=color
        g['nodes'][-1]['extras']={'partId':'wing'}
        if s:
            ix,p=parents[s['id']]
            ob.parent=p;ob.location=-p.location
            g['nodes'][ix]['children'].append(g['scenes'][0]['nodes'].pop())
            g['nodes'][-1]['translation']=(-np.array(s['pv'])*scale).tolist()
        changes[name]=((v*scale).astype('<f4'),normals(v,f).astype('<f4'),f.astype('<u2'))
    nodes={n['name']:n for n in g['nodes']}
    if k in CLASSIC:buf=angles(m,g,buf)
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
    assert not removed.intersection(nodes)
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
        for sec,(_,_,z,w) in zip(accessor(g,buf,sm['input'],1).ravel(),accessor(g,buf,sm['output'],4)):
            frame=float(sec)*scene.render.fps/scene.render.fps_base
            action=bpy.data.objects[key].animation_data.action
            fc=action.layers[0].strips[0].channelbag(action.slots[0]).fcurves
            assert np.allclose([c.evaluate(frame) for c in fc],(w,0,-z,0),atol=.0001)
    print('VERIFIED',k,len(entries),len(removed),len(added),round(scale,4),flush=True)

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
