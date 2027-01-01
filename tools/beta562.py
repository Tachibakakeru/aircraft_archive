"""Synchronize physical reverse pitch in v2, Blender and GLB, preserving other animation.
Use a checkout or stored snapshots of the v559 sources. See docs/reverse561.md.
"""
import json,sys,struct,csv,shutil,math
from pathlib import Path
from base64 import b64encode,b64decode
import bpy
from mathutils import Vector,Quaternion
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
from refine_reversers557 import M,ROOT,geometry,read_motion
from portable559 import compact,keys
W=ROOT/'models_src/reverse561'
ORIG=W/'original'
PROPS=[x[0] for x in csv.reader((ROOT/'docs/reverse559.csv').open(encoding='utf-8-sig')) if x[2]=='螺旋槳反槳']
# Targets for a representative chord measured 75% out on the web mesh.
# Limits are not transferable between installations. See notes and sources.
LIMITS={
 'dh8a':(-18.5,77.5), 'dh8b':(-18.5,77.5),'dh8c':(-18.5,77.5),
 'q400':(-19,84.5),'an132':(-19,84.5),
 'atr424':(-14,78.5),'atr42':(-14,78.5),'atr426':(-14,78.5),'atr72':(-14,78.5),'atr72f':(-14,78.5),
 'c208':(-21,79),'c208b':(-16,81),'at802f':(-16,81),'fireboss':(-16,81),
 'kodiak900':(-16,81),'kodiak100':(-12,82),'pac750':(-10,82),'m500':(-11,83.2),
 'l410ng':(-14,82),'l410uvp':(-14,82),'sf34':(-17,81),'sb20':(-17,81),'f50':(-17,81),
 'an70':(-10,82)}
def read(p):
    return json.loads(p.read_bytes())
def paths(k):
    return (Path(k+'.json'),Path('glb',k+'.glb'),Path('blender',k+'.blend'))
def source(k):
    for p in paths(k):
        if not (ORIG/p.name).exists():
            assert not read(M/(k+'.json'))['meta'].get('beta562')
            shutil.copyfile(M/p,ORIG/p.name)
    return read(ORIG/(k+'.json'))

def virtual(m):
    if any(s.get('channel')=='reverse' for s in m['surfaces']):return
    m['meta']['betaProp']=True
    m['controls'].append(dict(id='reverse',min=0,max=1,step=.01,
          label=dict(zh='反槳',en='Reverse pitch',ja='リバースピッチ')))
    out=[]
    for s in m['surfaces']:
        if s.get('channel')=='pitch':
            b=dict(id='beta-'+s['id'],channel='reverse',part=s['part'],pv=s['pv'],ax=s['ax'],
                   parent=s['parent'],angle=-np.sign(s['angle'])*math.pi/6,e=[])
            s['parent']=b['id']
            out.append(b)
        out.append(s)
    m['surfaces']=out

def blade_pairs(m):
    groups={s['id']:s for s in m['surfaces']}
    for p in groups.values():
        if p.get('channel')!='pitch':continue
        b=groups[p['parent']]
        if b.get('channel')=='reverse':
            shaft=groups[b['parent']]
            leaf=p
        else:
            shaft=b
            leaf=b=next(q for q in groups.values() if q.get('parent')==p['id'] and q.get('channel')=='reverse')
        assert shaft.get('rpm') and np.allclose(b['ax'],p['ax']) and np.allclose(b['pv'],p['pv'])
        yield p,b,shaft,leaf

def norm(v):
    return np.asarray(v)/np.linalg.norm(v)
def measure(p,b,shaft,leaf):
    # Section the longest blade mesh at 75% radius. Use the extreme chord,
    # not an AABB or a handful of points on a swept/painted blade.
    meshes=[geometry([e])for e in leaf['e']]
    v,f=max(meshes,key=lambda a:np.ptp(a[0],axis=0).max())
    v=v-shaft['pv']
    axis=norm(p['ax'])
    span=v@axis
    hand=1 if span.max()>-span.min() else -1
    span*=hand
    turn=np.sign(shaft['ax'][0]*shaft['rpm'])
    nose=norm(shaft['ax'])*np.sign(shaft['ax'][0])
    tangent=np.cross(nose*turn,axis*hand)
    radial=span.max()*.75
    i,j=f.ravel(),f[:,[1,2,0]].ravel()
    hit=(span[i]<radial)&(span[j]>=radial)
    i,j=i[hit],j[hit]
    w=v[i]+((radial-span[i])/(span[j]-span[i]))[:,None]*(v[j]-v[i])
    section=np.column_stack((w@tangent,w@nose))
    vec=section[:,None]-section
    u=vec.reshape(-1,2)[np.argmax((vec*vec).sum(2))]
    start=math.degrees(math.atan2(u[1],u[0]))
    start=(start+90)%180-90
    signed=hand*turn
    return signed,np.array([start,start+signed*math.degrees(b['angle']),start+signed*math.degrees(p['angle'])])

def summary(m):
    angles=np.array([measure(*row)[1] for row in blade_pairs(m)])
    return dict(count=len(angles),min=angles.min(0).round(3).tolist(),max=angles.max(0).round(3).tolist())

def invert_chord(e,x):
    v,f=geometry([e])
    v[:,0]=2*x-v[:,0]
    low=v.min(0)
    e['qo']=low.tolist()
    e['q']=b64encode(np.rint((v-low)/np.maximum(e['qs'],1e-12)).astype('<u2').tobytes()).decode()
    e['i']=b64encode(f[:,[0,2,1]].astype('<u2' if e['iw']==2 else '<u4').tobytes()).decode()

SIX={'atr424','atr42','atr426','atr72','atr72f'}

def trim_root(v,shaft,scale):
    # Shorten only the small projecting counterweight. It originally passed
    # through the next blade below 0.28R. Leave all airfoil sections, UVs
    # and the full 568F blade travel intact. Positions in the aircraft frame.
    delta=v-np.array(shaft['pv'])*scale
    radius=np.linalg.norm(delta[:,1:],axis=1)
    tip=radius.max()
    ix=(radius<.18*tip)&(delta[:,0]<-.052*tip)
    assert ix.any()
    v[ix,0]-=delta[ix,0]*.35
    return ix

def atr_portable(g,buf,obs,part,shaft,leaf):
    assert len(part['children'])==1
    n=g['nodes'][part['children'][0]]
    o=obs[n['name']]
    assert o.data.users==1
    scale=-n['translation'][0]/leaf['pv'][0]
    def access(i):
        a=g['accessors'][i]
        v=g['bufferViews'][a['bufferView']]
        typ={5126:'<f4',5123:'<u2',5125:'<u4'}[a['componentType']]
        assert not v.get('byteStride')
        return np.frombuffer(buf,typ,a['count']*(3 if a['type']=='VEC3' else 1),
                v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,3)
    verts=np.empty(len(o.data.vertices)*3,dtype='f')
    o.data.vertices.foreach_get('co',verts)
    v=verts.reshape(-1,3)[:,[0,2,1]]*[1,1,-1]
    trim_root(v,shaft,scale)
    o.data.vertices.foreach_set('co',(v[:,[0,2,1]]*[1,-1,1]).astype('f').ravel())
    o.data.update()
    for prim in g['meshes'][n['mesh']]['primitives']:
        idx=prim['attributes']['POSITION']
        a=g['accessors'][idx]
        points=access(idx)
        ix=trim_root(points,shaft,scale)
        a.update(min=points.min(0).tolist(),max=points.max(0).tolist())
        # Preserve unrelated split normals and UV seams.
        faces=access(prim['indices'])
        tri=faces[ix[faces].any(1)]
        normals=access(prim['attributes']['NORMAL'])
        u,b,c=points[tri].transpose((1,0,2))
        face=np.cross(b-u,c-u)
        sums=np.zeros_like(normals)
        for column in tri.T:np.add.at(sums,column,face)
        used=ix&(np.linalg.norm(sums,axis=1)>1.e-10)
        normals[used]=sums[used]/np.linalg.norm(sums[used],axis=1)[:,None]
    assert np.allclose(v.min(0),points.min(0),atol=.0001) and np.allclose(v.max(0),points.max(0),atol=.0001)

def tune(k,m):
    if k not in LIMITS:return
    m['meta']['beta562']=True
    for p,b,r,leaf in blade_pairs(m):
        if k!='an70' and r['ax'][0]*r['rpm']<0:r['rpm']*=-1
        if k in ('l410ng','l410uvp'):
            for e in leaf['e']:invert_chord(e,leaf['pv'][0])
        if k in SIX:
            for e in leaf['e']:
                v,_=geometry([e])
                trim_root(v,r,1.)
                low=v.min(0)
                step=np.ptp(v,axis=0)/65535
                e.update(qo=low.tolist(),qs=step.tolist(),
                    q=b64encode(np.rint((v-low)/step).astype('<u2').tobytes()).decode())
        direction,angles=measure(p,b,r,leaf)
        assert 0<angles[0]<40,(k,angles)
        for s,val in zip((b,p),LIMITS[k]):
            s['angle']=float(direction*math.radians(val-angles[0]))

def portable(k,m):
    jfile,gfile,bfile=paths(k)
    raw=(ORIG/gfile.name).read_bytes()
    g,tracks=read_motion(raw)
    bpy.ops.wm.open_mainfile(filepath=str(ORIG/bfile.name),load_ui=False,use_scripts=False)
    sc=bpy.context.scene
    sc.frame_set(sc.frame_start)
    obs=sc.objects
    nodes=g['nodes']
    idx={n['name']:i for i,n in enumerate(nodes)}
    def node(s):return nodes[idx[s['id']]]
    assert len(g['animations'])==1
    anim=g['animations'][0]
    channels={nodes[c['target']['node']]['name']:c for c in anim['channels']if c['target']['path']=='rotation'}
    original=read(ORIG/jfile.name)
    old={s['id']:s for s in original['surfaces']}
    bin_start=28+struct.unpack_from('<I',raw,12)[0]
    buf=bytearray(raw[bin_start:])
    additions=[]
    done=set()
    for p,b,r,leaf in blade_pairs(m):
        pn,bn,rn=p['id'],b['id'],r['id']
        if bn not in idx:
            # Install a new parent at the existing grip, without moving the
            # mesh, rotor pivot or original feather track in neutral.
            child=node(p)
            parent=node(r)
            slot=parent['children'].index(idx[pn])
            idx[bn]=parent['children'][slot]=len(nodes)
            trans=child.pop('translation',[0.,0.,0.])
            nodes.append(dict(name=bn,children=[idx[pn]],translation=trans,extras=dict(channel='reverse')))
            grip=obs[pn]
            assert grip.parent.name==rn and not any(c['target']['node']==idx[pn] and
                c['target']['path']=='translation' for c in anim['channels'])
            ob=bpy.data.objects.new(bn,None)
            sc.collection.objects.link(ob)
            ob.parent=obs[rn]
            ob.location=Vector((trans[0],-trans[2],trans[1]))
            ob.empty_display_size=.085
            ob['channel']='reverse'
            grip.parent=ob
            grip.matrix_parent_inverse.identity()
            grip.location=(0,0,0)
        if k in ('l410ng','l410uvp'):
            for i in node(leaf)['children']:
                obj=nodes[i]
                assert 'rotation' not in obj and 'scale' not in obj
                obj['scale']=[-1,1,1]
                obj['translation'][0]*=-1
                ob=obs[obj['name']]
                # Reflect the local pitch skin about the spindle plane.
                ob.location.x*=-1
                ob.location.x-=2*ob.matrix_parent_inverse.to_translation().x
                ob.scale.x*=-1
        if k in SIX:atr_portable(g,buf,obs,node(leaf),r,leaf)
        for s in [p,b,r]:
            name=s['id']
            if name in done:continue
            done.add(name)
            if s is r and r['rpm']==old[rn]['rpm']:continue
            axis=norm(s['ax'])
            if name in channels:
                ch=channels[name]
                t,q=tracks[name,'rotation']
                sampler=anim['samplers'][ch['sampler']]
                turn=np.unwrap(2*np.arctan2(q[:,:3]@axis,q[:,3]))
                turn-=2*math.pi*np.round(turn[0]/(2*math.pi))
                if s is r:turn=-turn
                else:
                    u=turn/old[name]['angle']
                    assert u.min()>-.02 and .89<u.max()<1.02,(k,name,u.min(),u.max())
                    turn=np.clip(u/u.max(),0.,1.)*s['angle']
            else:
                assert s is b
                ch=dict(target=dict(node=idx[bn],path='rotation'))
                anim['channels'].append(ch)
                sampler=anim['samplers'][channels[pn]['sampler']]
                t,q=tracks[pn,'rotation']
                start=int(np.flatnonzero(np.linalg.norm(q[:,:3],axis=1)>.0001)[-1])+2
                u=np.clip((np.arange(len(t))-start)/(len(t)*.22),0.,1.)
                turn=np.sin(math.pi*u)**2*s['angle']
                turn*=s['angle']/turn[np.argmax(abs(turn))]
            data=np.column_stack((np.outer(np.sin(turn/2),axis),np.cos(turn/2)))
            additions.append((ch,sampler['input'],data))
            obj=obs[name]
            # Keep any non-rotation curves on the object.
            ad=obj.animation_data
            if ad and ad.action:
                assert ad.action.users==1,(k,name)
                bag=ad.action.layers[0].strips[0].channelbag(ad.action_slot)
                for curve in list(bag.fcurves):
                    if curve.data_path.startswith('rotation_'):bag.fcurves.remove(curve)
            frames=np.rint((t-t[0])*(sc.render.fps/sc.render.fps_base))+sc.frame_start
            assert frames[-1]<=sc.frame_end and np.all(np.diff(frames)>0),(k,name,frames[-1])
            obj.rotation_mode='AXIS_ANGLE'
            vals=np.column_stack((turn,np.tile(axis[[0,2,1]]*[1,-1,1],(len(t),1))))
            keys(obj,frames,vals,'rotation_axis_angle')
    for ch,input_id,data in additions:
        a=len(g['accessors'])
        g['accessors'].append(dict(bufferView=len(g['bufferViews']),componentType=5126,count=len(data),type='VEC4'))
        g['bufferViews'].append(dict(buffer=0,byteLength=data.size*4,byteOffset=len(buf)))
        buf.extend(data.astype('<f4').tobytes())
        ch['sampler']=len(anim['samplers'])
        anim['samplers'].append(dict(input=input_id,output=a,interpolation='LINEAR'))
    if k in ('atr72','atr72f'):
        from atr_skin562 import repair_skin
        repair_skin(k,m,g,buf,obs)
    blob=compact(g,raw[:bin_start]+buf,set())
    g['buffers'][0]['byteLength']=len(blob)
    body=json.dumps(g,separators=(',',':')).encode()
    body+=bytes([32])*(-len(body)%4)
    file=struct.pack('<4sIIII',b'glTF',2,28+len(body)+len(blob),len(body),0x4e4f534a)+body+struct.pack('<II',len(blob),0x4e4942)+blob
    assert len(file)<25*1024**2
    sc.frame_set(sc.frame_start)
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(W/bfile),compress=True,relative_remap=False)
    (W/gfile).write_bytes(file)
    (W/jfile).write_text(json.dumps(m,ensure_ascii=False,separators=(',',':')),encoding='utf8')
    return len(additions)

def main():
    ORIG.mkdir(parents=True,exist_ok=True)
    for d in ('glb','blender'):(W/d).mkdir(exist_ok=True)
    args=sys.argv[sys.argv.index('--')+1:]
    for k in [s for s in args if not s.startswith('--')]or PROPS:
        assert k in PROPS
        m=source(k)
        virtual(m)
        before=summary(m)
        tune(k,m)
        result=summary(m)
        assert result['min'][0]>0 and result['max'][1]<0 and result['min'][2]>70,(k,result)
        tracks=portable(k,m) if k in LIMITS and '--export' in args else 0
        (W/(k+'-blade.json')).write_text(json.dumps(dict(before=before,after=result,tracks=tracks)))
        print('BETA',k,result['min'],tracks,flush=True)
if __name__=='__main__':main()
