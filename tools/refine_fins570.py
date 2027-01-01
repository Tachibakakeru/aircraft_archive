"""Apply once to the v569 files using Blender. See docs/fins570.md."""
import sys, struct, json, base64, copy
from pathlib import Path
import numpy as np
import bpy
from mathutils import Matrix
sys.path.insert(0,str(Path(__file__).resolve().parent))
from refine_tips568 import M, ROOT, update_gltf
from refine_wings569 import add_node
from sync_flight_motion import curves,vec
from check_transport_motion import geometry, pose, tree
from build_atr_family import tail_hinges
W=ROOT/'models_src/fins570'
IDS='citation citationm2 citationcj3 citationcj4 citationxls citationlat citationlong c750 c750p ascend p180 calidus b721 b721c b721qc b727 b722a b722f atr72 atr72f vl3 da40 l410ng phenom300ev cj1 cj2 cj3 cj4 m500 m350 sr22 sr22t p2010 an14'.split()
FIXED=IDS[:22]
DOUBLE='citation l410ng phenom300ev citationm2 cj1 cj2 cj3 cj4 citationcj3 citationcj4 citationxls citationlat m500 m350 sr22 sr22t p2010 an14'.split()
# Change of aft rake per unit height, and height where the fairing stays put.
# Fit to side elevations, keeping the T-tail mounting and all travel limits.
RAKE={'citationm2':(.46,3.49),'citationcj3':(.36,3.16),'citationcj4':(.255,3.06),
      'citationlat':(.137,3.58),'citationlong':(.31,2.84),
      'c750':(.39,2.76),'c750p':(.39,2.71)}
ATR=('atr72','atr72f')
def load(p):return json.loads(p.read_bytes())
def put_json(p,x):p.write_bytes((json.dumps(x,ensure_ascii=False,separators=(',',':'))+'\n').encode())
def glb(p):
    raw=p.read_bytes()
    size=struct.unpack_from('<I',raw,12)[0]
    return json.loads(raw[20:20+size]),bytearray(raw[28+size:])
def name_for(k,n):
    return ('Panel ' if k in ('calidus','vl3','ascend','p180') else '')+n
def correct(e,v):
    lo=v.min(0);step=np.maximum(np.ptp(v,axis=0)/65535,1e-12)
    idx=np.rint((v-lo)/step).astype('<u2')
    e.update(qo=lo.tolist(),qs=step.tolist(),q=base64.b64encode(idx.tobytes()).decode())
def profile(v):
    y,b=np.unique(np.round(v[:,1],4),return_inverse=True)
    x=np.full(len(y),np.inf);lead=-x.copy()
    np.minimum.at(x,b.ravel(),v[:,0]);np.maximum.at(lead,b.ravel(),v[:,0])
    return y,x,lead
def shear(k,v):
    slope,ref=RAKE[k]
    v=np.array(v,float,copy=True)
    v[...,0]+=slope*(ref-v[...,1])
    return v
def axis(k,a):
    v=np.array(a);v[0]-=RAKE[k][0]*v[1]
    return v/np.linalg.norm(v)
def pack_pose(k,r):
    r['pv']=shear(k,r['pv']).tolist()
    r['ax']=axis(k,r['ax']).tolist()
def fit_gap(k,m,kit,fin,start,end):
    # Fit the stationary trailing edge to the swept volume of this rudder.
    parts={s['id']:copy.deepcopy(s) for s in m['surfaces'] if s.get('part')=='vstab' and s.get('channel')=='rudder'}
    if 'replace' in kit:
        key,j,_=kit['replace']
        parts[key]['e'][j:j+1]=copy.deepcopy(kit['fixed'])
    poses=[]
    for s in parts.values():
        v,f=geometry(s['e'])
        if k in RAKE:
            v=shear(k,v)
            pack_pose(k,s)
        for t in np.linspace(-1,1,21):
            a=pose(parts,s['id'],{'rudder':t})
            poses.append(tree(v@a[:3,:3].T+a[:3,3],f))
    _,f=geometry([fin])
    def fits(u):
        fixed=tree(start+u*(end-start),f)
        return not any(fixed.overlap(p) for p in poses)
    if fits(1):return end
    lo=0;hi=1
    assert fits(0),k
    for i in range(10):
        mid=(hi+lo)/2
        if fits(mid):lo=mid
        else:hi=mid
    print('margin',k,lo)
    return start+.92*lo*(end-start)

def warp(k,m,kit):
    # Work from actual section edges, not a constant gap in metres.
    attrs={}; ss={s['id']:s for s in m['surfaces']}
    if k not in FIXED:return attrs
    if k in ATR:
        import build_atr_family as a
        a.scale=12/27.166
        tail_hinges(m)
        for j,e in enumerate(ss['rudder']['e'][-2:]):
            e['name']='Rudder hinge shroud '+('lower','upper')[j]
            attrs[e['name']]=e
        return attrs
    fn='Swept fin' if k.startswith('b72') else ('Dorsal fin' if k in ['vl3','calidus','da40'] else 'Fin')
    fin=next(e for e in m['parts']['vstab'] if e['name']==fn)
    v,f=geometry([fin]);ys,a,b=profile(v)
    y=v[:,1]
    r=np.interp(y,ys,a)
    chord=np.interp(y,ys,b-a)
    if k.startswith('b72'):extra=.054*chord
    elif k=='calidus':extra=.075*np.ones(len(v))
    elif k=='da40':extra=.025*np.ones(len(v))
    elif k=='vl3':extra=.034*np.ones(len(v))
    else:extra=.052*chord
    # Keep the leading edge, dorsal blend, lamps and flash undisturbed.
    weight=np.clip(1-(v[:,0]-r)/(.22*chord),0,1)
    orig=v.copy()
    v[:,0]-=weight**2*extra
    if k in RAKE:v=shear(k,v)
    if k in RAKE or k.startswith("b72"):
        v=fit_gap(k,m,kit,fin,shear(k,orig) if k in RAKE else orig,v)
    correct(fin,v)
    attrs[name_for(k,fn)]=fin
    if k=='da40':
        # Continue the rudder closer to the T-tail, along its existing hinge.
        e=ss['rudder']['e'][0]
        w,_=geometry([e]);ax=ss['rudder']['ax']
        top=w[:,1]>w[:,1].mean()
        w[top,1]+=.138;w[top,0]+=.138*ax[0]/ax[1]
        correct(e,w);attrs['Rudder']=e
    if k not in RAKE:return attrs
    def shift(e,label):
        correct(e,shear(k,geometry([e])[0]))
        attrs[label]=e
    for e in m['parts']['vstab']:
        if e is not fin and e['name']!='Tailplane glove':shift(e,e['name'])
    for s in m['surfaces']:
        if s['channel']=='rudder':
            pack_pose(k,s)
            for e in s['e']:shift(e,e['name'])
    if 'tab' in kit:
        pack_pose(k,kit['tab'])
        for j,e in enumerate(kit['fixed']+kit['tab']['e']):
            shift(e,kit['replace'][2] if j==0 else 'SKY '+e['name'])
    for field in ('point','reference'):
        kit['view'][field]=shear(k,kit['view'][field]).tolist()
    return attrs
def node(g,name):
    n,=[n for n in g['nodes'] if n.get('name')==name]
    return n
def accessor(g,buf,ix,dim):
    ac=g['accessors'][ix]
    vw=g['bufferViews'][ac['bufferView']]
    assert not vw.get('byteStride') and ac['componentType']==5126
    return np.frombuffer(buf,dtype='<f4',count=dim*ac['count'],offset=vw.get('byteOffset',0)+ac.get('byteOffset',0)).reshape(-1,dim)
def rerig(k,g,buf,ss,scale):
    for s in ss.values():
        if s['channel'] not in ('rudder','yaw_trim','yawtrim'):continue
        name=s['id'];o=bpy.data.objects[name];n=node(g,name)
        pv=np.array(s['pv'])*scale;loc=pv.copy()
        if s.get('parent'):loc-=np.array(ss[s['parent']]['pv'])*scale
        n['translation']=loc.tolist()
        o.matrix_parent_inverse=Matrix.Identity(4);o.location=vec(loc)
        for child in o.children:
            if child.type!='MESH':continue
            child.matrix_parent_inverse=Matrix.Identity(4);child.location=vec(-pv)
            node(g,child.name)['translation']=(-pv).tolist()
        assert o.rotation_mode=='AXIS_ANGLE'
        for c in curves(o):
            if c.data_path!='rotation_axis_angle' or c.array_index==0:continue
            for p in c.keyframe_points:
                p.co[1]=p.handle_left[1]=p.handle_right[1]=vec(s['ax'])[c.array_index-1]
            c.update()
        for anim in g['animations']:
            for channel in anim['channels']:
                tgt=channel['target']
                if g['nodes'][tgt['node']] is not n:continue
                assert tgt['path']=='rotation'
                ix=anim['samplers'][channel['sampler']]['output']
                q=accessor(g,buf,ix,4)
                lengths=np.linalg.norm(q[:,:3],axis=1)
                q[:,:3]=np.outer(lengths*np.sign(q[:,:3]@s['ax']),s['ax'])
                for key,fn in [('min',np.min),('max',np.max)]:
                    if key in g['accessors'][ix]:g['accessors'][ix][key]=fn(q,axis=0).tolist()
def stage(k,kit):
    dest=W/k;dest.mkdir(exist_ok=True,parents=True)
    m=load(M/(k+'.json'))
    assert not m['meta'].get('fins570')
    g,buf=glb(M/'glb'/(k+'.glb'))
    bpy.ops.wm.open_mainfile(filepath=str(M/'blender'/(k+'.blend')),load_ui=False,use_scripts=False)
    scene=bpy.context.scene;scene.frame_set(1)
    ss={s['id']:s for s in m['surfaces']}
    pivot=next(s for s in m['surfaces'] if s.get('channel')=='rudder' and s['part']=='vstab')
    scale=node(g,pivot['id'])['translation'][0]/pivot['pv'][0]
    if k in DOUBLE:
        parent=kit['replace'][0]
        ob=next(z for z in bpy.data.objects[parent].children if z.type=='MESH' and not z.name.startswith('SKY') and np.linalg.norm(z.matrix_world.translation)>.1)
        n=node(g,ob.name)
        expected=-scale*np.array(ss[parent]['pv'])
        assert np.allclose(n['translation'],2*expected,atol=.001)
        ob.matrix_parent_inverse=Matrix.Identity(4);ob.location=vec(expected)
        n['translation']=expected.tolist()
    attrs=warp(k,m,kit)
    if k in RAKE:
        if 'tab' in kit:ss[kit['tab']['id']]=kit['tab']
        rerig(k,g,buf,ss,scale)
    changes={}
    for name,e in attrs.items():
        v,f=geometry([e]);xyz=v*scale;verts=xyz[:,[0,2,1]]*[1,-1,1]
        if k in ATR:
            ob=bpy.data.objects.new(name,bpy.data.meshes.new(name))
            bpy.context.collection.objects.link(ob)
            ob.parent=bpy.data.objects['rudder'];ob.location=vec(-scale*np.array(pivot['pv']))
            ob['partId']='vstab'
            ob.data.from_pydata(verts.tolist(),[],f.tolist(),shade_flat=False)
            mat=bpy.data.materials.new(name);mat.diffuse_color=e['c'];ob.data.materials.append(mat)
            add_node(g,name)
            g['materials'][-1]['pbrMetallicRoughness']['baseColorFactor']=e['c']
            g['scenes'][g.get('scene',0)]['nodes'].pop()
            node(g,'rudder')['children'].append(len(g['nodes'])-1)
            g['nodes'][-1]['translation']=(-scale*np.array(pivot['pv'])).tolist()
        else:
            ob=bpy.data.objects[name]
            assert not e.get('u') and not ob.modifiers and ob.data.users==1
            assert len(verts)==len(ob.data.vertices),(k,name,len(verts),len(ob.data.vertices))
            ob.data.vertices.foreach_set('co',np.ascontiguousarray(verts,dtype=np.float32).ravel())
        mesh=ob.data;mesh.update()
        assert not mesh.validate(),(k,name)
        normals=np.array([a.normal[:] for a in mesh.vertices])[:,[0,2,1]]*[1,1,-1]
        assert np.linalg.norm(normals,axis=1).min()>.98,(k,name)
        changes[name]=(xyz.astype('<f4'),normals.astype('<f4'),f.astype('<u2'))
    if attrs:
        m['meta']['fins570']=list(attrs)
        put_json(dest/(k+'.json'),m)
    put_json(dest/'kit.json',kit)
    raw=update_gltf(g,buf,changes,local_space=True)
    (dest/(k+'.glb')).write_bytes(raw)
    bpy.context.preferences.filepaths.save_version=0
    scene.frame_set(1)
    assert 'FINISHED' in bpy.ops.wm.save_as_mainfile(filepath=str(dest/(k+'.blend')),compress=True)
    print('STAGED',k,len(attrs),scale,flush=True)
if __name__=='__main__':
    import traceback
    kits=load(M/'yaw-kit.json');failed=[]
    for k in (sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else IDS):
        try:stage(k,kits.get(k,{}))
        except Exception:
            traceback.print_exc();failed.append(k)
    assert not failed,failed
