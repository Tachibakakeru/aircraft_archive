"""Post-export model, provenance and swept-contact checks. Pass the QA folder."""
import re
import sys
from base64 import b64decode
from pathlib import Path

import numpy as np

from check_citation_classics import check_asset, decode, shapes, read, ROOT, MODELS

EXPECTED = {
    'c750': (22.04, 19.39, 5.85, 'Primus 2000'),
    'c750p': (22.43, 21.10, 5.85, 'G5000'),
    'c909f': (33.46, 27.29, 8.44, 'Pro Line 21'),
}
# Static mating surfaces are checked too. Keep the list narrow enough
# that a new wheel/door or flap/track interference fails the build.
MATES = [
    ('Axle', 'Hub|Inside hub face|Hub ring|Grease cap'),
    ('Wheel well clevis', 'Trunnion|Shock body'), ('Trunnion', 'Shock body'),
    ('Fin|Tailplane glove', 'Tailplane'), ('Vertical fin','Horizontal stabilizer'),
    ('Door skin door0_[LR]', 'Door hinge arm door0_[LR]'),
    ('Hinge barrel','Door skin main_cargo'), ('Upper oleo nose','Piston nose'),
    ('Wing torsion box','Slat guide.*'), ('Slat guide.*','slat_[LR]_[0-4]'),
    ('Flap carriage rail','Moving flap track fairing tail'),
    ('Reverse release [12] alloy','Throttle fittings (bezel|charcoal)'),
]


def contacts(k, report):
    for section, low in [('outer', 600), ('inner', 266)]:
        scan=report[section]
        assert scan['poses']>=low
        for _,first,_,second,initial,*_ in scan['contacts']:
            a,b=(re.sub(r'\.\d+$','',part).removesuffix(' L').removesuffix(' R')
                 for part in (first,second))
            assert initial and any(re.fullmatch(x,a) and re.fullmatch(y,b)
                                   for p,q in MATES for x,y in ((p,q),(q,p))), (k,first,second)


def check(k, path):
    length,span,height,suite=EXPECTED[k]
    m=read(MODELS/(k+'.json'))
    cab=read(MODELS/'interiors'/(k+'.json'))
    d=read(ROOT/'data'/(k+'.json'))
    nodes=check_asset(k,False)
    check_asset(k,True)
    assert cab['suite']==suite and cab['seats']==(1 if k=='c909f' else 8)
    assert len(d['parts'])==len(d['partOrder'])==10
    for p in d['parts'].values():
        assert all(p[f].get(l) for l in ('en','ja','zh') for f in ('name','summary','fact'))
        for photo in p['images']:
            assert (ROOT/photo['src'].split('?')[0]).is_file()
            if 'viewBox' in photo:
                x,y,w,h,W,H=photo['viewBox']
                assert 0<=x<x+w<=W and 0<=y<y+h<=H
    all_meshes=sum(m['parts'].values(),[])+sum((s['e'] for s in m['surfaces']),[])
    axes={s['id']:s for s in m['surfaces']}
    assert {'power','steer','reverse','ailerons'} <= {j['channel'] for j in cab['rig']}
    if k=='c909f':
        assert cab['freighter'] and not cab['ports'] and not any(e['name'].startswith('Cabin window') for e in all_meshes)
        leaf=next(j for j in cab['rig'] if j['channel']=='main_cargo')
        assert abs(axes['main_cargo']['angle']+leaf['angle'])<1e-5
    else:
        assert sum(e['name'].startswith('Cabin window') and 'gasket' not in e['name'] for e in all_meshes)==12
        assert sum(s['channel']=='slats' for s in axes.values())==6
        assert [round(np.degrees(axes[n]['angle'])) for n in ('rudder','rudder_upper')]==[30,18]
        assert sum(p['kind']=='touch' for p in cab['displays'])==(4 if k=='c750p' else 0)
    for e in all_meshes+cab['meshes']:
        v=decode(e)
        faces=np.frombuffer(b64decode(e['i']),'<u4' if e['iw']==4 else '<u2').reshape(-1,3)
        assert np.isfinite(v).all() and faces.max()<len(v)
        a,b,c=v[faces].transpose(1,0,2)
        assert (np.linalg.norm(np.cross(b-a,c-a),axis=1)>1e-12).all(),(k,e['name'])
    assert all(e['name'] in nodes for e in all_meshes)
    v=np.vstack([decode(e) for e in all_meshes])*length/12
    assert abs(v[:,1].min())<.001
    assert np.allclose(np.ptp(v,axis=0),[length,height,span],atol=.003)
    contacts(k,read(path/'scan'/(k+'.json')))
    print(k,len(all_meshes),len(cab['meshes']),np.round(np.ptp(v,axis=0),4))
    return shapes(all_meshes,length/12),shapes(cab['meshes'],1)


if __name__=='__main__':
    results={k:check(k,Path(sys.argv[1])) for k in EXPECTED}
    for key,a,b in zip(('exterior','interior'),results['c750'],results['c750p']):
        print('Model 750 shared',key,len(a&b),'of',len(a|b),'unique mesh shapes')
        assert a!=b
