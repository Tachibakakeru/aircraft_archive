"""Refit v449 An-225. Displacements in metres in the aircraft frame.
Run after detail_an225.py, before build_an225_blender.py. Preserve the FG UVs.
"""
import json,re
from pathlib import Path
from base64 import b64encode,b64decode
import numpy as np
from detail_an225 import verts,Kit
from skin_partition import decode,encode,partition
from packed_geometry import prune_quantized_faces


def store(e,v):
    v=v/7
    lo=v.min(0)
    step=np.maximum(np.ptp(v,axis=0),1e-8)/65535
    e.update(qo=lo.tolist(),qs=step.tolist(),q=b64encode(np.rint((v-lo)/step).astype('<u2')).decode())


def jack_sockets(joints):
    """Pierce both belly sockets and return their actual skin edges to the jack shelf."""
    skin=next(e for e in joints['kneel-fuselage']['e'] if e['name']=='Fuselage')
    tris=decode(skin,1/7)
    cavity=Kit()
    for side in (-1,1):
        pad=next(e for e in joints['Support-'+str(side)]['e'] if e['name']=='Jack foot olive')
        v=verts(pad)
        x,y,z=(v.max(0)+v.min(0))/2
        r=np.linalg.norm(v[:,(0,2)]-[x,z],axis=1).max()+.014
        local,keep=partition(tris,[(0,1,x-.53),(0,-1,x+.53),(2,1,z-.53),(2,-1,z+.53),(1,-1,3.65)])
        outside=[keep]
        for theta in np.arange(32)*np.pi/16:
            c,s=np.cos(theta),np.sin(theta)
            R=np.array([[c,-s],[s,c]])
            local[:,:,[0,2]]=(local[:,:,[0,2]]-[x,z])@R
            local,cut=partition(local,[(0,-1,r)])
            for patch in (local,cut):patch[:,:,[0,2]]=patch[:,:,[0,2]]@R.T+[x,z]
            outside.append(cut)
        assert len(local)
        tris=np.concatenate(outside)
        ring=[(x+(r+.003)*np.cos(t),z+(r+.003)*np.sin(t)) for t in np.arange(32)*np.pi/16]
        cavity.loft('dark',[[(a,h,b) for a,b in ring] for h in (3.12,3.117)],True)
        # Trim the well lining to the compound curve of the skin.
        for i in range(32):
            t=i*np.pi/16
            unit=np.array([np.cos(t),np.sin(t)])
            dists=(local[:,:,[0,2]]-[x,z])@unit
            edge=local[np.abs(dists-r)<1e-6,:3]
            if len(edge)<2:continue
            along=(edge[:,[0,2]]-[x,z])@np.array([-unit[1],unit[0]])
            a,b=edge[along.argmin()],edge[along.argmax()]
            cavity.loft('zinc',[[(u,h,w),(u,3.118,w),(u+.004*unit[0],3.118,w+.004*unit[1]),
                                  (u+.004*unit[0],h,w+.004*unit[1])] for u,h,w in (a,b)])
    cavity.flush(joints['kneel-fuselage'],'Stabilizer jack pocket')
    skin.update(encode(tris,skin,1/7))


def main_recess(joints):
    # The three fixed and four steerable pairs swing farther inboard than their tyres.
    # Keep the keel width below the knees and return the inner lining into
    # the fuselage, stopping 0.4 m short of the symmetry plane on each side.
    for e in joints['kneel-gear']['e']:
        if not e['name'].endswith('MG-WheelWell'):continue
        tri=decode(e,1/7)
        z=verts(e)[2,2]
        f=np.sign(z)
        a,b=-2.89,8.61
        _,outer=partition(tri,[(1,1,2.06),(1,-1,3.026),(2,-f,z+.002*f),(0,1,a),(0,-1,b)])
        profile=[(2.06,z),(2.06,1.07*f),(2.095,.89*f),(2.135,.645*f),
                 (2.153,.501*f),(2.18,.43*f),(2.227,.4*f),(2.911,.4*f),
                 (2.962,.425*f),(3.008,.492*f),(3.026,.611*f),(3.026,z)]
        rows=[[(x,h,w,0,0) for h,w in profile] for x in (a,b)]
        skin=[]
        for i in range(len(profile)-1):
            u,v=rows[0][i:i+2]
            w,t=rows[1][i:i+2]
            skin.extend([[u,w,v],[v,w,t]])
        for row in rows:
            for i in range(1,len(row)-1):skin.append([row[0],row[i],row[i+1]])
        e.update(encode(np.concatenate([outer,np.array(skin)]),e,1/7))


def refit(m):
    if m['meta'].get('detailRevision')==454:return
    assert m['meta']['detailRevision']==449
    joints={s['id']:s for s in m['surfaces']}
    # Keep the pylon saddle stationary, and the painted band attached
    # to the translating cowl. Index partitions retain all original UVs.
    base=joints['kneel-engine']
    paint=next(e for e in base['e'] if e['name']=='Engine_Stripes')
    def faces(e):return np.frombuffer(b64decode(e['i']),'<u%d'%e['iw']).reshape(-1,3)
    def subset(e,f):
        # A detached decal must not retain the bounds of the other five
        # engines. Reindex without rounding its original UVs or positions.
        used,indices=np.unique(f,return_inverse=True)
        out=dict(e,i=b64encode(indices.astype(f.dtype).tobytes()).decode())
        for attr,n in (('q',3),('u',2)):
            if attr in e:
                data=np.frombuffer(b64decode(e[attr]),'<u2').reshape(-1,n)
                out[attr]=b64encode(data[used].tobytes()).decode()
        return out
    decals=faces(paint)
    for r in joints.values():
        if r['channel']!='reverse':continue
        sleeve=r['e'][0]
        v=verts(sleeve)
        cz=np.mean([v[:,2].min(),v[:,2].max()])
        cy=.5*(v[:,1].min()+v[:,1].max())
        triangles=faces(sleeve)
        coords=v[triangles]
        fixed=(coords[:,:,1].max(axis=1)>cy+.17)&(np.abs(coords[:,:,2]-cz).min(axis=1)<.295)
        base['e'].append(dict(subset(sleeve,triangles[fixed]),name=r['id']+' saddle'))
        base['e'][-1].pop('slide')
        sleeve.update(subset(sleeve,triangles[~fixed]))
        pts=verts(paint)[decals]
        select=(np.abs(pts[:,:,2].mean(axis=1)-cz)<1.65)&(pts[:,:,0].mean(axis=1)<v[:,0].max())
        if select.any():
            r['e'].append(dict(subset(paint,decals[select]),name='Sliding livery',slide=sleeve['slide']))
            decals=decals[~select]
    paint.update(subset(paint,decals))
    for s in joints.values():
        ch=s['channel']
        if s['id'] in ('gear-72','gear-79'):
            # Both halves hinge below the keel. Stop short of the centre plane.
            parent=joints[s['parent']]
            for r in (s,parent):
                r.update(angle=np.deg2rad(89.3),pv=[34.3/7,2.33/7,0],ax=[-.99708,-.07636,0],travel=[0,-np.sign(r['motion'][1][1])*.014/7,0])
        if s['id'].startswith('Ramp-'):
            # Slide on the level deck, lower the deployed bridge only after
            # clearing the forward lip. On the return stroke lift it first.
            s['motion']=[[0,0],[.86,0],[1,1]]
            for e in s['e']:e['slideEnd']=.86
        if ch=='slats':
            # Pivot nearer the centre of the section. The upper edge of the
            # original hinge was driving the underside back through the wing.
            s['pv'][1]-=.47/7
            s.update(travel=[.83/7,-.085/7,np.sign(s['pv'][2])*.03/7])
            s['e'][0].pop('slide')
        for e in s['e']:
            name=e['name']
            v=verts(e)
            x,y,z=v.T
            side=np.sign(z.mean())
            if s['id'].startswith('forward-bay-'):
                z+=side*(.006-.042*np.abs(z)/1.777)
                s['pv'][1]=2.611/7
                x[:]=np.clip(x,34.436,35.88)
            elif s['id'] in ('gear-72','gear-79'):
                x[:]=np.clip(x,31.80,34.37)
                z*=.962
                z+=side*.006
                if 'shutter' in name:
                    e['slide'][2]=side*.414/7
                    x[:]=np.minimum(x,32.56)
            elif s['id'] in ('gear-73','gear-80'):
                x[:]=np.clip(x,31.80,34.37)
                z[:]=side*np.minimum(np.abs(z),1.781)
            elif name.endswith(('-Fan-Blades','-Fan-LeadingEdges')):
                centre=7*np.array(s['pv'])
                v[:,1:]=centre[1:]+.986*(v[:,1:]-centre[1:])
            elif name.endswith('-Casing-Sleeve') or name=='Sliding livery':
                # A seam at both the thrust reverser shoulder and the nozzle.
                x-=.012
            elif name=='Hold alloy':
                y[(x>27.5)&(y<3.33)]-=.027
            elif name=='CP-Bulkheads':
                y[:]=np.maximum(y,7.49)
            elif ch=='ailerons':
                x-=.17
                z-=side*(np.abs(z)-38)*.038
            elif ch=='elevators':
                # Taper the outboard corner before the fixed twin fin cuff.
                t=np.clip((np.abs(z)-9.25)/5.86,0,1)
                x+=.385*t-.219
                z-=side*(1.04*t-.069)
            elif ch=='rudder':
                x-=.154 if y.min()>11 else .258
                y-=(.024 if y.min()>11 else .092)*(y-(y.max()+y.min())*.5)
            elif ch=='slats':
                x+=.055
                z-=side*(np.abs(z)-25.3)*.004
            elif ch=='spoilers':
                x-=.083 if 'Outer' in name else .037
                z-=side*(np.abs(z)-(np.abs(z).min()+np.abs(z).max())/2)*.012
                y+=.018
            elif s['id'].startswith('Ramp-'):
                z*=.90
                # Match the layer spacing to the nested runners.
                if s['id']=='Ramp-0':y[:]=3.218+(y-3.1885)*.55
            else:continue
            store(e,v)
    for r in list(joints.values()):
        if r['channel']!='slats':continue
        e=r['e'][0]
        sign=np.sign(np.mean(verts(e)[:,2]))
        tris=decode(e,1/7)
        for i,zc in enumerate((9.5125,17.3775,25.0175)):
            # Separate the stationary nose at each engine pylon from the moving spans.
            cuff,tris=partition(tris,[(2,sign,sign*(zc-.51)),(2,-sign,sign*(zc+.51))])
            _,tris=partition(tris,[(2,sign,sign*(zc-.587)),(2,-sign,sign*(zc+.587))])
            assert len(cuff)
            local=encode(cuff,e,1/7)
            local.pop('slide',None)
            local.update(name=e['name']+' pylon cuff '+str(i+1))
            joints['kneel-wing']['e'].append(local)
        e.update(encode(tris,e,1/7))
    main_recess(joints)
    jack_sockets(joints)
    # Rubber rub strips and tie-down cleats inside the forward cargo hold.
    for i in (-1,1):
        rail=Kit()
        for x in (16,20,24,28,30):
            for y in (3.92,4.19):
                rail.rod('alloy',(x-.07,y,i*2.97),(x+.07,y,i*2.97),.024,12)
                for a in (-.07,.07):
                    rail.rod('chrome',(x+a,y,i*2.96),(x+a,y,i*3.08),.018,12)
        rail.box('rubber',(22.9,3.69,i*3.02),(16.7,.065,.058))
        rail.flush(joints['kneel-fuselage'],'Hold lash fittings')
    m['meta']['detailRevision']=454

if __name__=='__main__':
    path=Path(__file__).resolve().parents[1]/'models/an225.json'
    data=json.loads(path.read_bytes())
    refit(data)
    path.write_text(json.dumps(data,ensure_ascii=False,separators=(',',':')),encoding='utf8')
    prune_quantized_faces(path)
