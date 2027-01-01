"""Recover the ATR window belt from overlapping triangles on the imported mesh.
Keep source boundaries and UVs. No decals or generated photographs.
"""
from base64 import b64decode,b64encode
import numpy as np
import collections
from mathutils import Vector,geometry as geo
from refine_reversers557 import geometry
def patches(v,f):
    t=v[f]
    c=t.mean(1)
    n=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0])
    n/=np.maximum(1.e-11,np.linalg.norm(n,axis=1)[:,None])
    sel=(c[:,1]>.96)&(c[:,1]<1.34)&(abs(c[:,2])>.47)&(abs(n[:,2])>.76)&(abs(n[:,0])<.12)
    edge=collections.defaultdict(list)
    for j in np.flatnonzero(sel):
        a,b,c0=f[j]
        for i,q in ((a,b),(b,c0),(c0,a)):edge[tuple(sorted((i,q)))].append(j)
    adj=collections.defaultdict(list)
    for e,group in edge.items():
        for u in group:
            for w in group:
                if u!=w:adj[u].append(w)
    done=set()
    for i in np.flatnonzero(sel):
        if i in done:continue
        group={i}
        todo=[i]
        while todo:
            for j in adj[todo.pop()]:
                if j not in group:
                    group.add(j)
                    todo.append(j)
        done.update(group)
        a=sorted(group)
        if len(a)>=3 and (n[a,2]*c[a,2]<0).any():
            yield a,int(np.sign(c[i,2])),int((n[a,2]*c[a,2]<0).sum())
def bound(f):
    edges=collections.Counter((a,b)for fs in f for a,b in zip(fs,np.roll(fs,-1)))
    return [(int(a),int(b)) for (a,b),count in edges.items() for _ in range(count-edges[b,a])]
def repair(v,f,sign,points):
    bd=bound(f)
    vv=sorted(set(f.ravel()))
    local={j:i for i,j in enumerate(vv)}
    xy=v[vv,:2]
    pts,_,tri,source,_,_=geo.delaunay_2d_cdt([Vector(x) for x in xy],[(local[i],local[j]) for i,j in bd],[],0,1e-7)
    tr=np.asarray(tri)
    flat=np.array(pts)
    if sign<0:tr=tr[:,::-1]
    x,y=flat[tr,:2].mean(1).T
    winding=np.zeros(len(tr))
    for a,b in bd:
        u,w=v[a,:2];r,s=v[b,:2]
        if w==s:continue
        winding+=(((w>y)!=(s>y))&(x<u+(r-u)*(y-w)/(s-w)))*np.sign(s-w)
    # Classify by winding to retain the individual recessed window outlines.
    result=tr[(winding*sign)>0]
    mapped={}
    for j in sorted(set(result.ravel())):
        if source[j]:
            mapped[j]=vv[source[j][0]]
            continue
        # CDT split a crossing. Interpolate height and UV along the boundary.
        p=flat[j]
        a,b=v[np.array(bd)].transpose(1,0,2)
        edge=b[:,:2]-a[:,:2]
        t=np.clip(((p-a[:,:2])*edge).sum(1)/np.maximum(1e-15,(edge*edge).sum(1)),0.,1.)
        nearest=np.linalg.norm(a[:,:2]+edge*t[:,None]-p,axis=1).argmin()
        l,r=bd[nearest]
        val=points[l]+t[nearest]*(points[r]-points[l])
        assert np.linalg.norm(val[:2]-p)<.00005
        mapped[j]=len(points)
        points.append(val)
    return np.array([[mapped[j] for j in row] for row in result])

def repair_skin(k,m,g,buf,obs):
    name='fuselage/fuselage'
    e=next(e for e in m['parts']['fuselage'] if e['name']==name)
    v,f=geometry([e])
    uv=np.frombuffer(b64decode(e['u']),'<u2').reshape(-1,2)/65535 if 'u' in e else None
    points=list(np.column_stack((v,uv)) if uv is not None else v)
    keep=np.ones(len(f),bool)
    new=[]
    for group,side,wrong in patches(v,f):
        if k=='atr72f':
            # A pair of continuous strips on the cargo variant had the
            # opposite winding. Do not change the cargo cutout.
            if wrong!=len(group) or len(group)<500:continue
            patch=f[group,::-1]
        else:
            if wrong<4:continue
            patch=repair(v,f[group],side,points)
            assert len(patch)
        keep[group]=False
        new.append(patch)
    assert len(new)>=2
    conn=np.concatenate([f[keep],*new])
    q=np.array(points)
    packed=np.rint((q[:,:3]-e['qo'])/e['qs'])
    assert packed.min()>=0 and packed.max()<=65535
    v=packed*e['qs']+e['qo']
    u,w,z=v[conn].transpose(1,0,2)
    normals=np.cross(w-u,z-u)
    conn=conn[np.linalg.norm(normals,axis=1)>1.e-10]
    used,idx=np.unique(conn,return_inverse=True)
    f=idx.reshape(-1,3)
    v=v[used]
    e.update(q=b64encode(packed[used].astype('<u2').tobytes()).decode(),
        i=b64encode(f.astype('<u2').tobytes()).decode())
    if uv is not None:
        packeduv=np.rint(q[used,3:]*65535).astype('<u2')
        e['u']=b64encode(packeduv.tobytes()).decode()
        uv=packeduv/65535
    # Sync the untransformed airframe group. Its coordinates are in metres.
    mesh=obs[name].data
    xyz=v*(27.166/12)
    mesh.clear_geometry()
    mesh.from_pydata((xyz[:,[0,2,1]]*[1,-1,1]).tolist(),[],f.tolist())
    mesh.polygons.foreach_set('use_smooth',[True]*len(f))
    if uv is not None:
        layer=mesh.uv_layers.active or mesh.uv_layers.new()
        layer.data.foreach_set('uv',(uv[f]*[1,-1]+[0,1]).astype('f').ravel())
    mesh.update()
    n=np.empty(len(v)*3,'f')
    mesh.vertices.foreach_get('normal',n)
    n=n.reshape(-1,3)[:,[0,2,1]]*[1,1,-1]
    n[np.linalg.norm(n,axis=1)<.1]=[0,1,0]
    prim=g['meshes'][next(n for n in g['nodes']if n['name']==name)['mesh']]['primitives'][0]
    def put(i,arr):
        a=g['accessors'][i]
        view=g['bufferViews'][a['bufferView']]
        val=arr.astype('<u2' if a['type']=='SCALAR' else '<f4')
        a.update(count=len(val))
        if 'min' in a:
            a.update(min=val.min(0).tolist(),max=val.max(0).tolist())
        view.update(byteOffset=len(buf),byteLength=val.nbytes)
        buf.extend(val.tobytes())
        buf.extend(bytes(-len(buf)%4))
    put(prim['indices'],f.ravel())
    put(prim['attributes']['POSITION'],xyz)
    put(prim['attributes']['NORMAL'],n)
    if uv is not None:put(prim['attributes']['TEXCOORD_0'],uv)
    print('SHELL',k,len(v),len(f),len(new),flush=True)
