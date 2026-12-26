"""Clip textured v2 triangles without losing per-vertex UVs."""
import base64
import numpy as np

def decode(e, scale):
    p = np.frombuffer(base64.b64decode(e["q"]), "<u2").reshape(-1,3)*e["qs"]+e["qo"]
    uv = (np.frombuffer(base64.b64decode(e["u"]), "<u2").reshape(-1,2)/65535
          if e.get("u") else np.zeros((len(p),2)))
    idx = np.frombuffer(base64.b64decode(e["i"]), "<u2" if e["iw"]==2 else "<u4")
    return np.column_stack((p/scale,uv))[idx].reshape(-1,3,5)


def encode(tris, template, scale):
    pts,idx=np.unique(tris.reshape(-1,5).round(8),axis=0,return_inverse=True)
    p=pts[:,:3]*scale
    lo=p.min(axis=0)
    step=np.maximum(np.ptp(p,axis=0)/65535,1e-10)
    def packed(a, dtype):
        return base64.b64encode(a.astype(dtype).tobytes()).decode()
    iw=2 if len(p)<=65536 else 4
    e=dict(template, qo=lo.tolist(),qs=step.tolist(),q=packed(np.rint((p-lo)/step),"<u2"),
           i=packed(idx,"<u2" if iw==2 else "<u4"),iw=iw)
    if template.get("u"):
        e["u"]=packed(np.rint(pts[:,3:]*65535),"<u2")
    return e


def partition(tris, boxes):
    """Clip a polygon soup to convex half-spaces; interpolate UVs at the shared seam."""
    outside=[]
    for dim,sign,limit in boxes:
        if not len(tris): break
        dist=sign*(tris[:,:,dim]-limit)
        inside=(dist>=-1e-8).all(axis=1)
        out=(dist<=1e-8).all(axis=1)&~inside
        if out.any(): outside.append(tris[out])
        pos=[]; neg=[]
        for tri,ds in zip(tris[~(inside|out)],dist[~(inside|out)]):
            for side,dst in ((1,pos),(-1,neg)):
                poly=[]
                for i,b in enumerate(tri):
                    a=tri[i-1]; da,db=ds[i-1]*side,ds[i]*side
                    if (da>0)!=(db>0): poly.append(a+(b-a)*da/(da-db))
                    if db>0: poly.append(b)
                for j in range(1,len(poly)-1):
                    t=np.array([poly[0],poly[j],poly[j+1]])
                    if np.linalg.norm(np.cross(t[1,:3]-t[0,:3],t[2,:3]-t[0,:3]))>1e-10:
                        dst.append(t)
        tris=np.concatenate([tris[inside],np.asarray(pos).reshape(-1,3,5)])
        if neg: outside.append(np.asarray(neg))
    return tris, np.concatenate(outside) if outside else np.empty((0,3,5))
