"""Run in Blender background, optionally -- staged for staged output."""
from pathlib import Path
import sys,json,collections
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
from check_engine_access import geometry,tree
from entry582 import IDS,prepare,fraction,OUT
for k in IDS:
    m,jobs,_=prepare(k)
    if 'staged' in sys.argv:
        baked=json.loads((OUT/k/(k+'.json')).read_bytes())
        assert m==baked
    body=[]
    for part in ['fuselage','wing','cockpit','windshield']:
        for e in m['parts'][part]:
            v,f=geometry([e])
            body.append((e.get('name',part),v.min(0),v.max(0),tree(v,f)))
    for arm,s,e,emergency,inactive in jobs:
        if inactive:continue
        name=s['id'];p=np.array(s['pv'])
        v,f=geometry(s['e']);mn,mx=v.min(0),v.max(0)
        side=np.sign(mn[2]);ht=np.ptp(v[:,1])
        nearby=[(lab,b) for lab,l,h,b in body if l[0]<=mx[0] and h[0]>=mn[0] and h[1]>mn[1]-.55]
        hits=collections.defaultdict(list)
        for i in range(401):
            u=i/400;a=s['angle']*fraction(s,u);c=np.cos(a);t=np.sin(a)
            pos=(v-p)@np.array([[1,0,0],[0,c,t],[0,-t,c]])+p+np.array(arm['travel'])*fraction(arm,u)
            assert np.min(side*pos[:,2])>0
            if not emergency and i==400:assert pos[:,1].min()>=mx[1]-.024*ht
            b=tree(pos,f)
            for lab,bv in nearby:
                if bv.overlap(b):hits[lab].append(i)
        print('TEST',k,name,[(lab,min(v),max(v))for lab,v in hits.items()][:7],flush=True)
        assert not hits,(k,name,hits)

if 'staged' in sys.argv:
    import bpy
    from entry582 import M,EXTRA,points,tris
    from power578 import open_scene,glb,accessor
    count=0
    for k in IDS+EXTRA:
        sc=open_scene(OUT/k/(k+'.blend'));sc.frame_set(1)
        m=json.loads((OUT/k/(k+'.json')).read_bytes())
        g,b=glb(OUT/k/(k+'.glb'))
        nodes=[n for n in g['nodes'] if 'Passenger window' in n['name']]
        panes=[e for e in m['parts']['fuselage'] if e['name'].startswith('Passenger window')]
        assert len(panes)==len(nodes)
        if not panes:continue
        shell=next(e for e in m['parts']['fuselage'] if e['name']=='Pressure shell')
        bv=tree(*geometry([shell]))
        xyz=[]
        for n in nodes:
            name=n['name'];o=bpy.data.objects[name]
            assert len(o.data.polygons)==28 and o.parent is None
            v=np.array([(p.co.x,p.co.z,-p.co.y) for p in o.data.vertices])
            p=g['meshes'][n['mesh']]['primitives'][0]
            assert g['accessors'][p['indices']]['count']==84
            assert np.allclose(v,accessor(g,b,p['attributes']['POSITION'],3),atol=1e-5)
            xyz.append(v)
        mid=np.array(xyz).mean(1)
        ref=np.array([points(e)for e in panes])
        scale=np.ptp(mid[:,0])/np.ptp(ref.mean(1)[:,0])
        dist=np.linalg.norm(mid[:,None]-ref.mean(1)[None]*scale,axis=2)
        assert len(set(dist.argmin(0)))==len(panes)
        assert np.allclose(np.array(xyz)[dist.argmin(0)],ref*scale,atol=.0001)
        for e in panes:
            v,f=points(e),tris(e)
            assert len(set(f.ravel()))==30 and len(f)==28
            u=v[f];normal=np.cross(u[:,1]-u[:,0],u[:,2]-u[:,0])
            assert (normal[:,2]*v[0,2]>0).all()
            assert not tree(v,f).overlap(bv),(k,e['name'])
            for pt in np.vstack((v,u.mean(1))):
                side=np.sign(pt[2])
                hit=bv.ray_cast(tuple(pt),(0,0,-side),.009)
                assert hit[0] is not None,(k,e['name'],pt)
        count+=len(panes)
        print('TEST glazing',k,len(panes),flush=True)
    assert count==1512
