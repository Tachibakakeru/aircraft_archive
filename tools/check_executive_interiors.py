"""Blender -b --python-exit-code 1 -P tools/check_executive_interiors.py [-- g700 ...]."""
from pathlib import Path
import json
import sys
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'tools'))
from airlift_equipment import unpack


def collision(k, steps):
    m = json.loads((ROOT/'models/interiors'/(k+'.json')).read_bytes())
    exterior = json.loads((ROOT/'models'/(k+'.json')).read_bytes())
    channels = {c['id'] for c in exterior['controls']}
    light = m.get('light', False)
    airliner = m.get('airliner',False)
    rotor=m.get('rotor',False)
    archive=m.get('archive',False)
    ga=m.get('ga',False) or archive
    limits={c['id']:c['min'] for c in exterior['controls']}
    gallery=k=='c939' and m.get('gallery')
    if gallery:
        assert archive and not m['displays'] and not m['engines'] and not m['seats']
        assert len(m['views'])==len(m['labels'])>=10 and len(m['study'])==3
        assert {j['channel'] for j in m['rig']}=={'light'}
        assert len({e['name'] for e in m['meshes']})==len(m['meshes'])
    elif ga or rotor:
        if rotor:assert {'collective','yaw','crew_door'} <= channels
        assert len(m['views'])==len(m['labels'])>=8 and m['displays']
        assert all(0<view['fov']<110 for view in m['views'])
        assert len({e['name'] for e in m['meshes']})==len(m['meshes']), (k,'duplicate mesh names')
    else:
        assert {'flaps', 'elevators', 'ailerons'} <= channels
        if not light and not airliner:
            assert {'spoilers','gear'} <= channels
        assert len(m['views']) in ([11+len(m.get("extraLabels",[]))] if airliner else [8,9])
        assert sum(d['kind']=='pfd' for d in m['displays']) >= (1 if light else 2)
    joints = {r['id']: r for r in m['rig']}
    static, parts = [], {}
    faces=[]
    errors = set()

    def tree(v, f):
        return BVHTree.FromPolygons(v.tolist(), f.tolist(), all_triangles=True)

    for e in m['meshes']:
        v, f = unpack(e)
        assert np.isfinite(v).all() and f.max() < len(v) <= 65535
        if e.get('joint'):
            assert 'repeatZ' not in e
            parts.setdefault(e['joint'], []).append((e['name'],v,f))
        else:
            for z in e.get('repeatZ',[0]):
                xy=v+[0,0,z]
                static.append((e['name'],xy.min(0),xy.max(0),tree(xy,f)))
                tris=xy[f]
                faces.append((tris.min(1),tris.max(1),xy,f))
    assert set(parts)==set(joints)
    if gallery:
        assert all(0<view['fov']<110 for view in m['views'])
    elif ga:
        used={j['channel'] for j in m['rig']}
        required={'display','light','ailerons','rudder'}
        if 'flaps' in channels:required.add('flaps')
        if m['group']=='sail':required.add('spoilers')
        if m['engines']:required.add('power')
        if 'trayView' in m:
            assert 5 <= m['trayView'] < len(m['views'])
            required.add('table')
        if m.get('station'):
            assert archive and len(m['station']) == 3
            required.add('station')
            channels = channels | {'station'}
        assert required <= used <= channels | {'display','light','power'} | ({'table'} if 'trayView' in m else set()), (k,used,required)
        entries={'crew_door','canopy','cabin_doors','cargo_aft','service_door'}
        if archive:
            entries.update(('cargo_fwd','nose','loading','stairs','photo_ports','radome','swing_tail','cargo_door'))
        assert used & entries, k
        assert len(joints)==len(m['rig']) and m['seats']>0 and m['width']>0 and m['height']>0
        assert all(j.get('pitch') or j.get('slide') for j in joints.values() if j['channel']=='ailerons')
        assert all(len({label[i] for label in m['labels']})==len(m['views']) for i in range(3)), (k,'camera labels')
    elif rotor:
        required={'display','light','ailerons','collective','yaw'}
        used={j['channel'] for j in m['rig']}
        assert required <= used <= required | {'power'} | ({'crew_door','cabin_doors'} & channels), (k,used)
        assert len(joints)==len(m['rig'])
        assert all(j.get('pitch') or j.get('slide') for j in joints.values() if j['channel']=='ailerons')
    elif light or airliner:
        required={'display','light','ailerons','flaps','power'}
        if airliner:
            required.update(('bin','blind','table'))
            if 'spoilers' in channels:required.add('spoilers')
            needles={name for name,j in joints.items() if ' needle ' in name and j['channel']=='power'}
            assert len(needles)==(12 if k=='dc10' else 0)
            assert len(joints)==len(required)+1+len(needles)
            assert m['seats']==m['rows']*sum(map(int,m['layout']))
        else:
            required.add('vent')
            assert len(joints)==8 and len(m['views'])==9 and m['gear']==('gear' in channels)
        assert required == {j['channel'] for j in joints.values()}
        assert all(0 < view['fov'] < 110 for view in m['views'])
        sidewalls=[obj for name,_,_,obj in static if name=='Sidewall liner']
        for origin in m['ports']:
            if airliner:
                # A hole test alone also passes a missing or inside-out wall.
                # Probe the web on each side of the reveal from the seat.
                direction=Vector((float(np.sign(origin[0])),0,0))
                for offset in (-.215,.215):
                    start=Vector(origin)+Vector((0,0,offset))
                    hits=[b.ray_cast(start,direction,.21) for b in sidewalls]
                    assert any(pt and n.dot(direction)<-.8 for pt,n,*_ in hits),(k,origin,offset)
            for name,_,_,obj in static:
                if name.startswith('Sidewall'):
                    assert obj.ray_cast(Vector(origin),Vector((np.sign(origin[0]),0,0)),.21)[0] is None,(k,origin,name)
    else:
        assert {'display','light','ailerons','flaps','spoilers','power','table'}=={j['channel'] for j in joints.values()}
        assert len(joints)==8 and all(0 < view['fov'] < 110 for view in m['views'])
        assert sum(e.get('joint')=='Club table' for e in m['meshes'])>=2
        # Every actual cabin opening should be clear at its centre (irrespective of furnishings).
        from executive_interiors import SPECS
        spec=SPECS[k]
        lining=[obj for name,_,_,obj in static if name in ('Club cabin shell','Club cabin bone','Club cabin edge','Club cabin chrome')]
        for sign in (-1,1):
            for i in range(spec.windows):
                origin = Vector((sign*(spec.width*.5-.14),spec.height*.561+.065,2+(i+.5)*spec.length/spec.windows))
                for obj in lining:
                    assert obj.ray_cast(origin, Vector((sign,0,0)),.26)[0] is None, (k,i,sign)
    for i, view in enumerate(m['views']):
        origin = Vector(view['eye'])
        look = (Vector(view['target'])-origin).normalized()
        for name, _, _, obj in static:
            if obj.ray_cast(origin, look, .145)[0] is not None:
                errors.add(('camera '+str(i+1),name))
    if m.get('widebody'):
        assert len(m['layout'])==3 and len(m['aisles'])==2
        assert all(len(a)==3 for a in m['extraLabels'])
        assert m['views'][5]['eye'][0]<0<m['views'][6]['eye'][0]
        for x in m['aisles']:
            for side in (-.17,.17):
                for y in (.23,.655,1.07,1.57):
                    start=Vector((x+side,y,3.87))
                    for name,_,_,obj in static:
                        assert obj.ray_cast(start, Vector((0,0,1)), m['rows']*m['pitch']*.0254)[0] is None,(k,name,start)
    swept = {}
    lower_bounds=np.array([item[1] for item in static])
    upper_bounds=np.array([item[2] for item in static])
    for name, meshes in parts.items():
        j = joints[name]
        sweeps = {}
        # Prune static triangles just once by the circumscribed sphere
        # of the full moving group, including telescoping travel.
        origin=np.asarray(j['pv'])
        radius=max(np.linalg.norm(v-origin,axis=1).max() for _,v,_ in meshes)
        radius+=np.linalg.norm(j.get('slide') or [0,0,0])+.001
        bridge=j.get('bridgeZ',0)
        if bridge:
            assert j['channel']=='hoist' and 'crane' in used and not j['angle'] and not j['slide']
            radius+=abs(bridge)+j.get('drop',0)+radius*j.get('payout',0)
        nearby=[]; bounds=[]
        for idx,(lo,hi,v,tri) in enumerate(faces):
            if (lower_bounds[idx]>origin+radius).any() or (upper_bounds[idx]<origin-radius).any():
                continue
            use=np.all((lo<=origin+radius)&(hi>=origin-radius),axis=1)
            if not use.any():
                continue
            kept,inv=np.unique(tri[use],return_inverse=True)
            nearby.append((static[idx][0],tree(v[kept],inv.reshape(-1,3))))
            bounds.append((lo[use].min(0),hi[use].max(0)))
        nearby_lo=np.array([x[0] for x in bounds]).reshape(-1,3)
        nearby_hi=np.array([x[1] for x in bounds]).reshape(-1,3)
        both=j['channel']=='ailerons'
        for u in np.linspace(-1 if both or j['channel']=='yaw' or (ga and limits.get(j['channel'])==-1) else 0,1,steps):
            rot = np.array(Matrix.Rotation(u*j['angle'],3,Vector(j['ax'])))
            for tilt in ([-1,-.5,0,.5,1] if both else [0,.25,.5,.75,1] if bridge else [0]):
                aim=np.array(Matrix.Rotation(tilt*j.get('pitch',0),3,'X'))@rot
                offset=(tilt if both else u)*np.array(j.get('slide') or (0,0,0))
                if bridge:
                    offset += np.array([0.,-u*j.get('drop',0),tilt*bridge])
                    aim[1,1]=1+u*j.get('payout',0)
                for label,v,f in meshes:
                    moved=(v-j['pv'])@aim.T+j['pv']+offset
                    lo,hi = moved.min(0),moved.max(0)
                    if label not in sweeps:
                        sweeps[label]=[moved.copy(),moved.copy(),f]
                    else:
                        low,high,_=sweeps[label]
                        np.minimum(low,moved,out=low)
                        np.maximum(high,moved,out=high)
                    obj=None
                    overlap=np.all((lo<=nearby_hi)&(hi>=nearby_lo),axis=1)
                    for idx in np.flatnonzero(overlap):
                        mat,other=nearby[idx]
                        if (label,mat) in errors:
                            continue
                        if obj is None:
                            obj=tree(moved,f)
                        if obj.overlap(other):
                            errors.add((label,mat))
        # Bounds per triangle avoid treating a whole yoke and its narrow shaft as a solid box.
        swept[name]=[(l[f].min(1),h[f].max(1)) for l,h,f in sweeps.values()]
    def possible(a,b):
        for al,ah in a:
            for bl,bh in b:
                if (al.min(0)>bh.max(0)).any() or (ah.max(0)<bl.min(0)).any():
                    continue
                candidates=np.all((al<=bh.max(0))&(ah>=bl.min(0)),axis=1)
                for low,high in zip(al[candidates],ah[candidates]):
                    if np.any(np.all((bl<=high)&(bh>=low),axis=1)):
                        return True
        return False
    for a,vol in swept.items():
        for b,other in swept.items():
            # The hook and its cable translate together. Test their relative
            # clearance at both extrema. Each bound is affine in line payout.
            if a<b and joints[a].get('bridgeZ') and joints[b].get('bridgeZ'):
                ja,jb=joints[a],joints[b]
                assert ja['bridgeZ']==jb['bridgeZ']
                def bounds_at(j,t):
                    xyz=np.concatenate([v for _,v,_ in parts[j['id']]]).copy()
                    xyz[:,1]+=(xyz[:,1]-j['pv'][1])*t*j.get('payout',0)-t*j.get('drop',0)
                    return np.array([xyz.min(0),xyz.max(0)])
                clearance=[]
                for t in (0,1):
                    la,ha=bounds_at(ja,t)
                    lb,hb=bounds_at(jb,t)
                    clearance.append(np.r_[lb-ha,la-hb])
                if not (np.minimum(*clearance)>0).any():
                    errors.add((a+' relative envelope',b))
            elif a<b and possible(vol,other):
                errors.add((a+' envelope',b))
    return errors


if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    keys=[k for k in args if k!='--trial'] or sorted(p.stem for p in (ROOT/'models/interiors').glob('*.json'))
    failures=0
    for key in keys:
        errors=collision(key,11 if '--trial' in args else 101)
        failures+=bool(errors)
        print('FAIL' if errors else 'OK',key,sorted(errors),flush=True)
    assert not failures,failures
