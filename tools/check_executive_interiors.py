"""Blender -b --python-exit-code 1 -P tools/check_executive_interiors.py [-- g700 ...]."""
from pathlib import Path
import json
import math
import sys
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'tools'))
from airlift_equipment import unpack


def check_gear_frame(m):
    """Keep the down-position handle above the touch strip at the default zoom."""
    view = next(v for v,t in zip(m['views'][9:], m['extraLabels']) if t[1]=='Gear lever')
    eye = np.array(view['eye'])
    forward = np.array(view['target']) - eye
    forward /= np.linalg.norm(forward)
    right = np.cross(forward, [0,1,0])
    up = np.cross(right/np.linalg.norm(right), forward)
    points = np.vstack([unpack(e)[0] for e in m['meshes']
                        if e.get('joint')=='Gear selector' or 'down lamps' in e['name']]) - eye
    depth = points @ forward
    assert depth.min() > 0, m['id']
    y = .5 - .5*(points @ up)/(depth*math.tan(math.radians(view['fov']/2)))
    assert y.min() > .12 and y.max() < .79, (m['id'], 'gear close-up', y.min(), y.max())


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
    refit=m.get('refit548',False)
    pedals={j['id'] for j in m['rig'] if j['channel']=='rudder' and not (ga or rotor or airliner or refit)}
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
        if light and m.get('deck550'):
            assert len(m['views'])==len(m['labels'])>=9
        else:assert len(m['views']) in ([11+len(m.get("extraLabels",[]))] if airliner else [9+len(m["extraLabels"])] if refit else [10,11] if pedals else [8,9])
        assert sum(d['kind']=='pfd' for d in m['displays']) >= (1 if light or k=='cj2' else 2)
    joints = {r['id']: r for r in m['rig']}
    assert len(joints)==len(m['rig'])
    accessories={'toga','reverse'}
    option = m.get('thrust',{})
    extra = {n for n,j in joints.items() if j['channel'] in accessories}
    assert bool([n for n in extra if joints[n]['channel']=='toga'])==(option.get('mode') in ('button','ga')),k
    assert bool([n for n in extra if joints[n]['channel']=='reverse'])==(option.get('reverse','none')!='none'),k
    for n in extra:
        parent=joints[n].get('parent')
        if parent:
            assert joints[parent]['channel'] in ('power','ailerons')
    steering={n for n,j in joints.items() if j['channel']=='steer'}
    if steering:
        assert 'steer' in channels and all(0<abs(joints[n]['angle'])<math.pi for n in steering)
    if pedals:
        assert len(pedals)==(2 if k=='at802f' else 4) and limits['rudder']==-1
        for side in ((-1,) if k=='at802f' else (-1,1)):
            pair=sorted((joints[n] for n in pedals if k=='at802f' or joints[n]['pv'][0]*side>0),key=lambda j:j['pv'][0])
            assert len(pair)==2 and pair[0]['angle']==-pair[1]['angle']>0
    base={n:j for n,j in joints.items() if n not in extra|steering|pedals}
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
        if refit:required.update(channels & {'roll_trim','pitch','trim','gear'})
        if k=='p2010':required.discard('pitch')  # Single-lever TDI
        if m['engines']:required.add('power')
        if k in ('warrior2','dakota','arrow3'):
            required.update(('mixture','trim'))
            channels = channels | {'mixture'}
        if 'trayView' in m:
            assert 5 <= m['trayView'] < len(m['views'])
            required.add('table')
        if m.get('station'):
            assert archive and len(m['station']) == 3
            required.add('station')
            channels = channels | {'station'}
        assert required <= used <= channels | accessories | {'display','light','power'} | ({'table'} if 'trayView' in m else set()), (k,used,required)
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
        assert required <= used <= required | {'power'} | ({'crew_door','cabin_doors','gear','hoist','trim'} & channels), (k,used)
        assert len(joints)==len(m['rig'])
        assert all(j.get('pitch') or j.get('slide') for j in joints.values() if j['channel']=='ailerons')
    elif light and m.get('deck554'):
        if m.get('lamps554'):check_gear_frame(m)
        expected={'display','light','power','ailerons','flaps','vent','rudder','trim'} | (channels & {'gear','roll_trim'})
        if 'P' in m['engineType']:expected.add('pitch')
        assert expected=={j['channel'] for j in base.values()}, (k,expected,{j['channel'] for j in base.values()})
        assert sum(j['channel']=='rudder' for j in base.values())==4
    elif (m.get('deck549') or m.get('deck553')) and not airliner:
        expected={'display','light','gear','rudder','ailerons','flaps','spoilers','power','trim','table'}
        if k=='p180':expected.add('pitch')
        assert expected=={j['channel'] for j in base.values()}
        assert sum(j['channel']=='rudder' for j in base.values())==4
        assert sum(e.get('joint')=='Club table' for e in m['meshes'])>=2
    elif refit and not airliner:
        assert k=='cbj909' and m['seats']==8
        assert {'display','light','gear','rudder','ailerons','flaps','spoilers','power','trim','table'}=={j['channel'] for j in base.values()}
        assert sum(j['channel']=='table' for j in joints.values())==2
    elif light or airliner:
        required={'display','light','ailerons','flaps','power'}
        if airliner:
            if m.get('freighter'):
                required.add('main_cargo')
                assert k in ('c909f','b763bcf','a320p2f','a321p2f','a332p2f','a333p2f','b738bcf','e190f') and not m['ports'] and m['seats']==1
            else:required.update(('bin','blind','table'))
            if 'spoilers' in channels:required.add('spoilers')
            needles={name for name,j in joints.items() if 'needle' in name.lower() and j['channel']=='power'}
            if refit:
                required.update(('gear','rudder','pitchtrim' if k.startswith('atr') else 'trim'))
                if 'pitch' in channels:required.add('pitch')
                required.update(channels & {'rolltrim','propbrake'})
                assert len(needles)==(12 if k.startswith('dc10') else 0 if m.get('deck552') or m.get('deck549') or m.get('deck551') or k in ('b763bcf','sb20') else 4 if k.startswith('atr') or k=='sf34' else 8)
                assert sum(j['channel']=='rudder' for j in base.values())==4
                assert sum(j['channel']=='pitch' for j in base.values())==(2 if 'pitch' in channels else 0)
            else:
                assert len(needles)==(12 if k.startswith('dc10') else 0)
                assert len(base)==len(required)+1+len(needles)
            assert m['seats']==m['rows']*sum(map(int,m['layout']))
        else:
            required.add('vent')
            if m.get('deck550'):
                required.update({'pitch','trim','crew_door'})
                assert k in ('at802f','c208','c208b') and len(pedals)==(2 if k=='at802f' else 4)
                if k=='at802f':required.add('fire_gate')
                else:required.add('cabin_doors')
            else:assert len(base)==8 and len(m['views'])==9+2*bool(pedals)
            assert m['gear']==('gear' in channels)
        assert required == {j['channel'] for j in base.values()}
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
        assert {'display','light','ailerons','flaps','spoilers','power','table'}=={j['channel'] for j in base.values()}
        assert len(base)==8 and all(0 < view['fov'] < 110 for view in m['views'])
        assert sum(e.get('joint')=='Club table' for e in m['meshes'])>=2
        # Every actual cabin opening should be clear at its centre (irrespective of furnishings).
        from executive_interiors import SPECS, cabin_windows
        spec=SPECS[k]
        lining=[obj for name,_,_,obj in static if name in ('Club cabin shell','Club cabin bone','Club cabin edge','Club cabin chrome')]
        for sign in (-1,1):
            for i,station in enumerate(cabin_windows(k,spec,sign)):
                origin = Vector((sign*(spec.width*.5-.14),spec.height*.561+.065,station))
                for obj in lining:
                    assert obj.ray_cast(origin, Vector((sign,0,0)),.26)[0] is None, (k,i,sign)
    for i, view in enumerate(m['views']):
        origin = Vector(view['eye'])
        look = (Vector(view['target'])-origin).normalized()
        for name, _, _, obj in static:
            if obj.ray_cast(origin, look, .145)[0] is not None:
                errors.add(('camera '+str(i+1),name))
    if m.get('widebody') and not m.get('freighter'):
        assert len(m['layout'])==3 and len(m['aisles'])==2
        assert all(len(a)==3 for a in m['extraLabels'])
        assert m['views'][5]['eye'][0]<0<m['views'][6]['eye'][0]
        for x in m['aisles']:
            for side in (-.17,.17):
                for y in (.23,.655,1.07,1.57):
                    start=Vector((x+side,y,3.87))
                    for name,_,_,obj in static:
                        assert obj.ray_cast(start, Vector((0,0,1)), m['rows']*m['pitch']*.0254)[0] is None,(k,name,start)
    # All of the branches of a pedestal move in one physical frame. Include
    # the negative travel of a combined lever and the motion of its children.
    shaft = {n for n,j in joints.items() if j['channel']=='power' and 'needle' not in n.lower()}
    extra |= {j['id'] for j in m['rig'] if j.get('parent') and j['channel'] in ('trim','pitchtrim','fire_gate')}
    extra |= {j['id'] for j in m['rig'] if j.get('parent') and j['channel']=='power'}
    carriers={joints[n]['parent'] for n in extra if joints[n].get('parent')}
    linked = shaft | extra | carriers
    def path(name):
        chain=[]
        while name:
            assert name not in chain and name in linked
            chain.append(name)
            name=joints[name].get('parent')
        return chain
    def stroke(ch,forward,rev,button):
        if ch=='collective':return button
        if ch=='ailerons':return forward
        if ch=='power':return forward-option.get('aft',0)*max(0,(rev-.18)/.82)
        return rev if ch=='reverse' else button
    def transform(v, chain, pose):
        for key in chain:
            j=joints[key]
            u=stroke(j['channel'],*pose)
            slide=pose[1] if j['channel']=='ailerons' else u
            pitch=j.get('pitch',0)*slide+j.get('trimBias',0)*pose[2]
            if not u and not slide and not pitch:continue
            rot=np.array(Matrix.Rotation(u*j['angle'],3,Vector(j['ax'])))
            if pitch:rot=np.array(Matrix.Rotation(pitch,3,'X'))@rot
            v=(v-j['pv'])@rot.T+j['pv']+slide*np.array(j.get('slide') or (0,0,0))
        return v
    def samples(chain):
        channels={joints[n]['channel'] for n in chain}
        seq=np.linspace(0,1,steps)
        if 'collective' in channels:
            for t in seq:
                for lift in (0,.25,.5,.75,1):yield t,0,lift
            return
        if 'ailerons' in channels:
            for t in seq:
                for pitch in [-1,-.5,0,.5,1]:
                    for pressed in ([-1,0,1] if channels & {'trim','pitchtrim'} else [0,1]):
                        yield 2*t-1,pitch,pressed
            for t in seq:yield 0,0,t
            return
        if 'fire_gate' in channels:
            for t in seq:yield 0,0,t
        if channels & {'trim','pitchtrim'}:
            for t in seq:yield 0,0,2*t-1
        if 'power' in channels:
            for t in seq:yield t,0,0
        if 'reverse' in channels or 'power' in channels and option.get('aft'):
            for r in seq:yield 0,r,0
        if 'toga' in channels:
            for t in ([0,.5,1] if 'power' in channels else [0]):
                for b in seq:yield t,0,b
            if 'power' in channels:
                for t in seq:yield t,0,1
    def relative(a,b):
        # Test the parts at the SAME instant. Intersecting swept boxes are
        # common when two pieces ride the same arm, even with a clear gap.
        left,right=path(a),path(b)
        while left and right and left[-1]==right[-1]:
            left.pop()
            right.pop()
        for l,v,f in parts[a]:
            for r,x,tri in parts[b]:
                if not left and not right:continue
                if any(np.allclose(joints[n]['ax'],(1,0,0)) for n in left+right):
                    dx=sum(abs((joints[n]['slide'] or [0])[0]) for n in left+right)
                    if all(abs(joints[n]['ax'][0])>.99999 or not joints[n]['angle'] for n in left+right):
                        if v[:,0].min()>x[:,0].max()+dx or x[:,0].min()>v[:,0].max()+dx:continue
                attached=bool(tree(v,f).overlap(tree(x,tri)))
                for pose in samples(left+right):
                    vl,xr=transform(v,left,pose),transform(x,right,pose)
                    if np.any(vl.min(0)>xr.max(0)) or np.any(xr.min(0)>vl.max(0)):continue
                    if tree(vl,f).overlap(tree(xr,tri)):
                        # Captive switches may be embedded in the grip at rest.
                        if attached and (not left or not right):break
                        errors.add((l,r))
                        break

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
        parent=joints.get(j.get('parent'))
        if parent:
            for n in path(name)[1:]:
                par=joints[n]
                radius+=2*np.linalg.norm(origin-par['pv'])+np.linalg.norm(par['slide'] or [0,0,0])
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
        if name in linked and (parent or (name in shaft and option.get('aft'))):
            chain=path(name)
            poses=((stroke(j['channel'],*t),t) for t in samples(chain))
        else:
            poses=((u,None) for u in np.linspace(-1 if both or j['channel'] in ('yaw','steer','rudder') or ((ga or refit or m.get('deck550')) and limits.get(j['channel'])==-1) else 0,1,101 if name in steering|pedals else steps))
        for u,pose in poses:
            rot = np.array(Matrix.Rotation(u*j['angle'],3,Vector(j['ax'])))
            for tilt in ([-1,-.5,0,.5,1] if both else [0,.25,.5,.75,1] if bridge else [0]):
                aim=np.array(Matrix.Rotation(tilt*(j.get('pitch',0)+abs(j.get('trimBias',0))),3,'X'))@rot
                offset=(tilt if both else u)*np.array(j.get('slide') or (0,0,0))
                if bridge:
                    offset += np.array([0.,-u*j.get('drop',0),tilt*bridge])
                    aim[1,1]=1+u*j.get('payout',0)
                for label,v,f in meshes:
                    moved=(v-j['pv'])@aim.T+j['pv']+offset
                    if parent:
                        moved=transform(moved,chain[1:],pose)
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
                if ja['bridgeZ']!=jb['bridgeZ']:
                    if possible(vol,other):errors.add((a+' opposing bridge',b))
                    continue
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
                if a in linked and b in linked and (a in extra or b in extra):
                    relative(a,b)
                    continue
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
