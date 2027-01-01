"""Blender -b -P tools/refine_wings569.py -- [ids]. Stage only, see docs/wings569.md."""
from pathlib import Path
import sys, json, struct, base64
import bpy
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
from refine_tips568 import M, ROOT, packed, update_gltf
from check_transport_motion import geometry

W=ROOT/'models_src/wings569'
ATR='atr422 atr423 atr4232 atr424 atr42 atr426 atr72 atr72f'.split()
TRIPLES='b772 b772er b77l'.split()
SPORT={'slinghw':(7.193,2.65,-3.861,.16),'vl3':(6.24,2.53,-3.872,.24),'fdf2':(6.86,3.08,-3.662,0.)}
LENGTH={'bn2':10.86,'an28':13.1,'an38':15.67,**{k:t[0] for k,t in SPORT.items()},
        **{k:63.73 for k in TRIPLES},**{k:22.67 if k.startswith('atr42') else 27.166 for k in ATR}}

def targets(k,m):
    if k=='bn2':
        for part in ['wing','wingtip']:
            for e in m['parts'][part]:
                v,_=geometry([e])
                if abs(v[:,2]).max()>2.64 and v[:,0].max()>.32:
                    yield 'Panel '+e['name'],e
    elif k in TRIPLES:
        for s in m['surfaces']:
            if s['id'] in ('trim_L','trim_R'):
                for e in s['e']:
                    yield e['name'],e
    elif k not in ATR:
        for e in m['parts']['hstab']:
            if k in SPORT and e['name'].startswith(('Tailplane ','Tail cap ')):
                yield 'Panel '+e['name'],e
            if k in ('an28','an38') and e['name'].startswith(('Stabilizer','Tail boot')):
                yield e['name'],e

def warp(k,p):
    q=p.copy()
    x,y,z=q.T
    r=abs(z)
    if k=='bn2':
        # Keep nacelle sockets and the entire flap and aileron hinge region.
        le=np.interp(r,[2.64,3.26,5.50,7.82],[1.592,1.687,1.891,2.044])
        x-=np.clip((x-.32)/(le-.32),0,1)*(le-1.592)
    elif k in ('an28','an38'):
        span,end,shift={'an28':(2.3542,-5.11,.37),'an38':(1.9681,-5.302,.34)}[k]
        # Keep the aft hinge line and the central boom fitting.
        le0,delta=(-4.268,.17) if k=='an28' else (-4.481,.12)
        u=r/span
        x-=shift*u*(x-end)/(le0+delta*u-end)
    elif k in TRIPLES:
        # Match the elevator leading-edge line without moving its pivot.
        aft=-4.502-(r-.21)*1.386/1.81
        x-=.021*np.clip((2.0204-r)/1.6476,0,1)*np.clip(1-(x-aft)/.28,0,1)
    return q

def sport_rows(k,name):
    # Separate solid tip caps; the two skins meet at a single station.
    length,span,front,sweep=SPORT[k]
    aft={'slinghw':-4.796,'vl3':-4.889,'fdf2':-4.695}[k]
    if k=='fdf2':
        span=1.575*12/length
        front=aft+.395*12/length
    width={'slinghw':.078,'vl3':.066,'fdf2':.135}[k]
    cap='cap' in name
    sections=np.linspace(0,np.pi/2,10) if cap else np.linspace(.07,span-width,14)
    rows=[]
    for station in sections:
        r=span-width+width*np.sin(station) if cap else station
        u=(r-.07)/(span-.07)
        rounding=1-np.cos(station) if cap else 0.
        le=front-sweep*u-width*rounding
        trail=aft+.022*rounding
        a=np.arange(32)*np.pi/16
        s=(1-np.cos(a))*.5
        y={'slinghw':1.86,'vl3':1.87,'fdf2':1.88}[k]
        amp={'slinghw':.093,'vl3':.081,'fdf2':.067}[k]*(1-.31*u)*(1-.70*rounding)
        rows.append(np.column_stack((le+(trail-le)*s,y+amp*np.sin(a)*(1.3-.79*s),
                                      np.full_like(s,(-1 if name.endswith('L') else 1)*r))))
    return np.array(rows)

def patch_atr(m,k,side):
    # Spanwise sections taken from each -42 or -72 horn recess.
    # Recessed forward lip under the existing skin. Stop before the balance.
    v,_=geometry(m['parts']['hstab'][:1])
    span=abs(v[:,2]).max()
    s=span/1.70144
    x0=v[:,0].min()
    y0=v[:,1].max()
    ring=[]
    for frac in (.884,.889,.9,.92,.94,.96,.98,.99,.994):
        u=(frac-.884)/.11
        le=.357+.077*u
        aft=.086+.010*u+.018*u**8
        t=.041-.008*u-.009*u**6
        a=np.linspace(0,2*np.pi,32,endpoint=False)
        w=(1-np.cos(a))*.5
        x=x0+(le+(aft-le)*w)*s
        y=y0+s*(-.054-.004*w+t*np.sin(a)*(1.05-.38*w))
        ring.append(np.column_stack((x,y,np.full_like(x,span*frac*side))))
    e={'name':'Horn recess fairing '+('L' if side<0 else 'R'),'t':0,'c':[.91,.93,.95,1.]}
    v,f=packed(e,np.array(ring))
    m['parts']['hstab'].append(e)
    return e,v,f

def add_node(g,name):
    # New independent opaque panel. Preserve all animation tracks and UVs.
    mat=len(g['materials'])
    g['materials'].append(dict(name=name,pbrMetallicRoughness={'baseColorFactor':[.91,.93,.95,1.],'roughnessFactor':.58,'metallicFactor':0}))
    def slot(index=False):
        j=len(g['bufferViews'])
        g['bufferViews'].append({'buffer':0,'target':34963 if index else 34962,'byteLength':0})
        acc={'bufferView':j,'type':'SCALAR' if index else 'VEC3','componentType':5123 if index else 5126}
        if not index:acc.update(min=[],max=[])
        g['accessors'].append(acc)
        return len(g['accessors'])-1
    prim=dict(material=mat,attributes=dict(POSITION=slot(),NORMAL=slot()),indices=slot(True))
    g['scenes'][g.get('scene',0)]['nodes'].append(len(g['nodes']))
    g['nodes'].append(dict(mesh=len(g['meshes']),name=name))
    g['meshes'].append(dict(primitives=[prim],name=name))

def stage(k):
    dest=W/k
    dest.mkdir(exist_ok=True,parents=True)
    m=json.loads((M/(k+'.json')).read_bytes())
    assert not m['meta'].get('wings569')
    scale=LENGTH[k]/12
    raw=(M/'glb'/(k+'.glb')).read_bytes()
    size=struct.unpack_from('<I',raw,12)[0]
    g=json.loads(raw[20:20+size])
    buf=raw[28+size:]
    bpy.ops.wm.open_mainfile(filepath=str(M/'blender'/(k+'.blend')),load_ui=False,use_scripts=False)
    changes={}
    def put(ob,v,f):
        mesh=ob.data
        assert mesh.users==1 and not ob.modifiers
        verts=v[:,[0,2,1]]*[1,-1,1]*scale
        if k in SPORT:mesh.clear_geometry()
        if len(mesh.vertices):
            assert len(verts)==len(mesh.vertices)
            mesh.vertices.foreach_set('co',np.ascontiguousarray(verts,dtype=np.float32).ravel())
        else:
            mesh.from_pydata(verts.tolist(),[],f.tolist(),shade_flat=False)
        mesh.update()
        assert not mesh.validate()
        normals=np.array([a.normal[:] for a in mesh.vertices])[:,[0,2,1]]*[1,1,-1]
        assert np.linalg.norm(normals,axis=1).min()>.98,(k,ob.name)
        changes[ob.name]=((v*scale).astype('<f4'),normals.astype('<f4'),f.astype('<u2'))
    if k in ATR:
        for side in (-1,1):
            e,v,f=patch_atr(m,k,side)
            name=e['name']
            ob=bpy.data.objects.new(name,bpy.data.meshes.new(name))
            bpy.context.collection.objects.link(ob)
            mat=bpy.data.materials.new(name)
            mat.diffuse_color=e['c']
            ob.data.materials.append(mat)
            add_node(g,name)
            put(ob,v,f)
    else:
        for name,e in targets(k,m):
            v,f=geometry([e])
            ob=bpy.data.objects[name]
            orig=np.array([a.co[:] for a in ob.data.vertices])[:,[0,2,1]]*[1,1,-1]
            assert len(orig)==len(v) and np.allclose(orig,v*scale,atol=.0002),(k,name,orig.shape,v.shape)
            assert not ob.parent or k in TRIPLES
            assert not e.get('u')
            if k in SPORT:
                put(ob,*packed(e,sport_rows(k,name)))
                continue
            q=warp(k,v)
            lo=q.min(0); delta=np.maximum(np.ptp(q,axis=0)/65535,1e-12)
            idx=np.rint((q-lo)/delta).astype('<u2')
            e.update(qo=lo.tolist(),qs=delta.tolist(),q=base64.b64encode(idx.tobytes()).decode())
            put(ob,lo+idx*delta,f)
    assert changes
    m['meta']['wings569']=list(changes)
    new=update_gltf(g,buf,changes,local_space=k in TRIPLES)
    assert len(new)<25*1024**2
    (dest/(k+'.json')).write_bytes(json.dumps(m,ensure_ascii=False,separators=(',',':')).encode())
    (dest/(k+'.glb')).write_bytes(new)
    bpy.context.preferences.filepaths.save_version=0
    assert 'FINISHED' in bpy.ops.wm.save_as_mainfile(filepath=str(dest/(k+'.blend')),compress=True)
    print('STAGED',k,len(changes),flush=True)

if __name__=='__main__':
    for k in (sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else LENGTH):
        stage(k)
