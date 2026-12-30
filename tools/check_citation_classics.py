"""Validate the four early 525s after export. Pass the directory containing scan/."""
from base64 import b64decode
from itertools import combinations
from math import degrees, isclose
from pathlib import Path
import re
import sys
import numpy as np
from check_piper_classics import check_asset, read, MODELS, ROOT

# Independent of the generator. CJ4 manufacturer's overall dimensions include lamps.
# L, B, H, left/right panes, seats, PFDs, rudder, ground flap
TYPES = {
    'cj1': (12.98, 14.20, 4.19, 4, 4, 4, 2, 30, 60),
    'cj2': (14.53, 15.09, 4.27, 6, 6, 6, 1, 35, 60),
    'cj3': (15.29, 16.13, 4.62, 7, 7, 6, 2, 27, 55),
    'cj4': (16.26, 15.49, 4.69, 5, 6, 7, 2, 32, 35),
}
# Only mating surfaces present at rest. Reject any pair starting in motion.
MATES = {('Actuator', 'Crank'), ('Attenuator clevis', 'Paddle axle'),
         ('Wheel well clevis', 'Trunnion'), ('Wheel well clevis', 'Shock body'),
         ('Trunnion', 'Shock body'), ('Stair rail', 'Knee pin'),
         ('Axle', 'Grease cap'), ('Axle', 'Hub'), ('Axle', 'Hub ring')}


def decode(m):
    return np.frombuffer(b64decode(m['q']), '<u2').reshape(-1, 3)*m['qs'] + m['qo']


def shapes(meshes, metres):
    # Ignore materials, mesh names and translations. Keep the actual connectivity.
    result = set()
    for m in meshes:
        v = decode(m)
        result.add((np.rint((v-v.min(axis=0))*metres*1000).astype('<i4').tobytes(), m['i']))
    return result


def check(k, path):
    length, span, height, left, right, seats, pfd, rudder, flap = TYPES[k]
    model = read(MODELS/(k+'.json'))
    interior = read(MODELS/'interiors'/(k+'.json'))
    data = read(ROOT/'data'/(k+'.json'))
    nodes = check_asset(k, False)
    check_asset(k, True)
    assert data['interior']=='executive' and interior['seats']==seats
    assert sum(d['kind']=='pfd' for d in interior['displays'])==pfd
    assert len(data['partOrder'])==len(data['parts'])==10
    for key in data['partOrder']:
        p = data['parts'][key]
        assert all(p[f].get(l) for l in ('en','ja','zh') for f in ('name','summary','fact'))
        for img in p['images']:
            x,y,w,h,W,H = img['viewBox']
            assert 0<=x<x+w<=W and 0<=y<y+h<=H
            assert img['licenseUrl'] and (ROOT/img['src']).is_file()
    joints = {s['id']:s for s in model['surfaces']}
    flap_limit = model['meta']['flapDegrees']
    assert flap==flap_limit and model['meta']['flightFlapLimit']==35
    assert isclose(model['meta']['takeoffFlaps']*flap,15)
    assert isclose(degrees(joints['rudder']['angle']), rudder, abs_tol=.01)
    channels = [j['channel'] for j in joints.values()]
    assert 'reverse' not in channels
    assert channels.count('attenuator')==(2 if k in ('cj1','cj2') else 0)
    assert channels.count('lift_dump')==(6 if k=='cj4' else 0)
    assert joints['cabin_doorsL']['motion'][1][0]<joints['upper_steps']['motion'][1][0]
    assert any(o['name']=='Cabin window L' for o in joints['cabin_doorsL']['e'])==(k!='cj4')
    meshes = sum(model['parts'].values(),[]) + sum((s['e'] for s in joints.values()),[])
    for side,count in zip('LR',(left,right)):
        assert joints['tab_'+side]['parent']=='elevator_'+side
        assert sum(bool(re.fullmatch('Cabin window '+side+r'(\.\d+)?',o['name'])) for o in meshes)==count
    points = []
    tris = 0
    for m in meshes:
        assert m['name'] in nodes,(k,m['name'])
        v = decode(m)
        t = np.frombuffer(b64decode(m['i']),'<u4' if m['iw']==4 else '<u2').reshape(-1,3)
        assert np.isfinite(v).all() and t.max()<len(v)
        a,b,c = v[t].transpose(1,0,2)
        assert (np.linalg.norm(np.cross(b-a,c-a),axis=1)>1e-12).all(),(k,m['name'])
        tris += len(t)
        points.append(v)
    v = np.concatenate(points)*length/12
    assert abs(v[:,1].min())<.001
    assert np.allclose(np.ptp(v,axis=0),[length,height,span],atol=.003)
    scan = read(path/'scan'/(k+'.json'))
    assert scan['outer']['poses']>=586 and scan['inner']['poses']>=266
    assert not scan['inner']['contacts']
    for _,a,_,b,at_rest,*_ in scan['outer']['contacts']:
        pair = tuple(re.sub(r'\.\d+$','',name).removesuffix(' L').removesuffix(' R') for name in (a,b))
        assert at_rest and (pair in MATES or pair[::-1] in MATES),(k,a,b)
    print(k,len(meshes),'meshes',tris,'triangles',len(scan['outer']['contacts']),'mechanical mates')
    return shapes(meshes,length/12), shapes(interior['meshes'],1)


if __name__=='__main__':
    models = {k:check(k,Path(sys.argv[1])) for k in TYPES}
    for k in ('citationcj3','citationcj4'):
        m = read(MODELS/(k+'.json'))
        meshes = sum(m['parts'].values(),[])+sum((s['e'] for s in m['surfaces']),[])
        i = read(MODELS/'interiors'/(k+'.json'))
        models[k] = shapes(meshes, (15.59 if k=='citationcj3' else 16.26)/12), shapes(i['meshes'],1)
    for a,b in list(combinations(TYPES,2))+[('cj3','citationcj3'),('cj4','citationcj4')]:
        for label,u,v in zip(['outer','interior batches'],models[a],models[b]):
            assert u-v and v-u,(a,b,'duplicated geometry',label)
            print(a,b,label,'common / union',len(u&v),len(u|v))
