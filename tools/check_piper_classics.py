"""Regression checks for the three Piper classics. See models/blender/piper-classics.md."""
from base64 import b64decode
import json
from pathlib import Path
import re
import struct
import sys
import numpy as np
from itertools import combinations

ROOT = Path(__file__).resolve().parents[1]
MODELS = ROOT / 'models'
DIMS = {'warrior2': (285.5, 420, 87.6), 'dakota': (295.77, 425.11, 88.02),
        'arrow3': (296.25, 425.11, 94.22)}
# The neutral pose intentionally seats hinge pins, shafts, oleos, and blade roots.
MATES = {('Front plate', 'Drive shaft'), ('Powerplant flange', 'Drive shaft'),
         ('Airfoil blade', 'Spun nose cone'), ('Axle', 'Grease cap'),
         ('Cylinder', 'Oleo piston'), ('Cylinder', 'Scissors'), ('Lower pan', 'Oleo piston'),
         ('Lower pan', 'Scissors'), ('Strut socket', 'Oleo piston'), ('Rudder pin', 'Rudder')}
for hinge in ['Hinge bracket','Hinge knuckle']:
    for face in ['Aileron','Flap']:
        MATES.add((hinge,face))


def read(path):
    return json.loads(path.read_bytes())


def check_asset(name, interior):
    stem=name+('_interior' if interior else '')
    assert (MODELS/'blender'/(stem+'.blend')).stat().st_size > 10000
    raw=(MODELS/'glb'/(stem+'.glb')).read_bytes()
    tag,v,size,n,chunk=struct.unpack_from('<4sIII4s',raw)
    assert (tag,v,size,chunk)==(b'glTF',2,len(raw),b'JSON')
    asset=json.loads(raw[20:20+n])
    assert asset['meshes'] and asset['animations'][0]['channels']
    return {node.get('name')for node in asset['nodes']}


def check(k,folder):
    outer=read(MODELS/(k+'.json'))
    inside=read(MODELS/'interiors'/(k+'.json'))
    surface=outer['surfaces']
    channels={x['channel'] for x in surface}
    assert ('gear' in channels)==(k=='arrow3')==inside['gear']
    assert ('pitch' in channels)==(k!='warrior2')
    assert {'engine_access','flaps','ailerons','rudder','elevators','trim','wheels',
            'steer','cargo_aft','cabin_doors'}<=channels
    assert len(inside['views'])==len(inside['labels'])==11 and inside['seats']==4
    assert {'mixture','trim'}<={r['channel']for r in inside['rig']}
    joints={r['id']:r for r in surface}
    def limits(joint,expected):
        r=joints[joint]
        stops=r.get('motion',[[-1,-1],[0,0],[1,1]])
        actual=sorted(round(np.degrees(r['angle'])*v,3) for _,v in stops if v)
        assert actual==expected,(k,joint,actual)
    angle=20 if k=='warrior2' else 30
    limits('fork',[-angle,angle])
    limits('rudder',[-28,28])
    for side in 'LR':
        limits('aileron_'+side,[-12.5,25] if side=='L' else [-25,12.5])
        limits('stabilator_'+side,[-2,14 if k=='warrior2' else 16])
        limits('tab_'+side,[-12,3])
        assert joints['tab_'+side]['parent']=='tab_link_'+side
        assert joints['tab_link_'+side]['parent']=='stabilator_'+side
    assert {r['channel'] for r in inside['rig']} >= {'power','rudder','flaps','cabin_doors','ailerons'} | (channels & {'gear','pitch'})
    assert sum(r['channel']=='engine_access' for r in surface)==2
    nodes=check_asset(k,False)
    assert {r['id']for r in surface}<=nodes
    check_asset(k,True)
    vertices=[]
    count=0
    for obj in sum(outer['parts'].values(),[])+sum((s['e']for s in surface),[]):
        assert obj['name'] in nodes,(k,'Missing GLB node',obj['name'])
        v=np.frombuffer(b64decode(obj['q']),'<u2').reshape(-1,3)*obj['qs']+obj['qo']
        t=np.frombuffer(b64decode(obj['i']),'<u4' if obj['iw']==4 else '<u2').reshape(-1,3)
        assert np.isfinite(v).all() and t.max()<len(v)
        a,b,c=v[t].transpose(1,0,2)
        assert np.all(np.linalg.norm(np.cross(b-a,c-a),axis=1)>1e-12),(k,obj.get('name'))
        vertices.append(v)
        count+=len(t)
    v=np.concatenate(vertices)*DIMS[k][0]*.0254/12
    assert abs(v[:,1].min())<.001 and np.allclose(np.ptp(v,axis=0)[[0,2,1]],np.array(DIMS[k])*.0254,atol=.003)
    for side in 'LR':
        lid=joints['cowl_'+side]
        part=next(e for e in lid['e']if e['name'].startswith('Cowl '))
        points=np.frombuffer(b64decode(part['q']),'<u2').reshape(-1,3)*part['qs']+part['qo']
        # Outer edge of every hoop must stay close to the common hinge axis
        # even when the lid is open. Rigid rotation preserves these distances.
        rim=points.reshape(-1,21,3)[:,-1,:]
        radius=np.linalg.norm(np.cross(rim-lid['pv'],lid['ax']),axis=1)*DIMS[k][0]*.0254/12
        assert max(radius)<.006 and min(radius)>.004,(k,side,radius)
    scan=read(folder/'scan'/(k+'.json'))
    assert not scan['inner']['contacts']
    assert scan['outer']['poses'] >= dict(warrior2=348,dakota=760,arrow3=982)[k]
    assert scan['inner']['poses'] >= dict(warrior2=269,dakota=274,arrow3=279)[k]
    for joint_a,a,joint_b,b,neutral,*_ in scan['outer']['contacts']:
        pair=tuple(re.sub(r'(\.\d+| [LR])$','',x).removesuffix(' L').removesuffix(' R') for x in (a,b))
        assert neutral and (pair in MATES or pair[::-1] in MATES),(k,joint_a,a,joint_b,b)
    print(k,count,'triangles,',scan['outer']['poses'],'exterior poses,',scan['inner']['poses'],'interior poses')
    # Detect identical meshes independent of colour, names or translation.
    # Separate complete shapes from material batches inside the cabin.
    def shapes(entries,scale):
        result=set()
        for e in entries:
            p=np.frombuffer(b64decode(e['q']),'<u2').reshape(-1,3)*e['qs']
            result.add((np.rint((p-p.min(axis=0))*scale*1000).astype('<i4').tobytes(),e['i']))
        return result
    return (shapes(sum(outer['parts'].values(),[])+sum((s['e'] for s in surface),[]),
                   DIMS[k][0]*.0254/12),shapes(inside['meshes'],1))


if __name__=='__main__':
    models={k:check(k,Path(sys.argv[1]))for k in DIMS}
    for a,b in combinations(DIMS,2):
        for part,x,y in zip(['exterior','cabin batches'],models[a],models[b]):
            assert x-y and y-x,(a,b,part,'possible recolour')
            print(a,b,part,'common / union',len(x&y),len(x|y))
