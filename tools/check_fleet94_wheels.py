"""Screen actual wheel travel, rubber contact and stowed visibility of the 94 types.

blender -b -t 3 --python-exit-code 1 -P tools/check_fleet94_wheels.py -- report.json [ids...]
A ray escaping from the tyre can indicate a real opening or a seam. A contact
can be an intentional attachment. Use both as leads for manual review.
"""
import itertools
import json
from pathlib import Path
import sys

import numpy as np
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from audit_fleet94 import groups
from check_fleet44_motion import ROOT, geometry, pose, tree

DIRECTIONS = [Vector(d) for d in itertools.product((-1,0,1), repeat=3) if any(d)]

def tyres(e,diameter):
    if 'name' in e:
        return 'tyre' in e['name'].lower() or 'tire' in e['name'].lower()
    # In older files the material alone also picks out vent discs.
    # Include all full-diameter wheels on the axle, not the dark centres.
    x,y,z = e['qs']
    return max(e['c'][:3]) < .04 and x >= diameter*.95 and .97 < x/y < 1.03 and x > 1.3*z

def transformed(data,mat):
    v,f=data
    return v @ mat[:3,:3].T+mat[:3,3],f

def screen(k):
    model=json.loads((ROOT/(k+'.json')).read_bytes())
    nodes={n['id']:n for n in model['surfaces']}
    wheels={}
    for i,n in nodes.items():
        if n['channel']!='wheels':continue
        diameter=max(e['qs'][0] for e in n['e'])
        selected=[e for e in n['e'] if tyres(e,diameter)]
        if not selected:raise ValueError((k,i,'tyre selection'))
        wheels[i]=geometry(selected)
    result={'model':k,'mode':'fixed','axes':{}}
    if not wheels:
        assert model['meta']['rotorcraft'] and not any(n['channel']=='gear' for n in nodes.values())
        result.update(mode='skid',lowest=round(float(geometry(model['parts']['gear'])[0][:,1].min()),6))
        return result
    gear={i:n for i,n in nodes.items() if n['channel']=='gear'}
    for i in set(wheels)|set(gear):
        n=nodes[i]
        if n.get('start') or 'visibleFrom' in n or any('slide' in e for e in n['e']):
            raise ValueError((k,i,'timing requires separate review'))
    # Door names differ (leaf, blister, fore, aft, shield...), and some
    # outer panels share the leg pivot. Test every gear mesh. Keep the
    # names of the intersected elements so we can identify a shared axle.
    gear_data={i:geometry(n['e']) for i,n in gear.items() if n['e']}
    for i,n in nodes.items():
        if i not in wheels and i not in gear and n['e']:
            gear_data[i]=geometry(n['e'])
    entries=[e for g in model['parts'].values() for e in g]
    fixed=geometry(entries)
    def face_labels(items):
        return np.repeat([e.get('name',str(j)).split('.')[0] for j,e in enumerate(items)],
                         [len(geometry([e])[1]) for e in items])
    labels={'airframe':face_labels(entries),**{i:face_labels(nodes[i]['e']) for i in gear_data}}
    solid=tree(*fixed)
    times={0.}
    if gear:
        result['mode']='retractable'
        times.update(np.linspace(0.,1.,41))
        for n in gear.values():
            times.update(t for t,_ in n.get('motion',[]) if 0<=t<=1)
    paths={i:[] for i in wheels}
    contacts={i:{} for i in wheels}
    for t in sorted(times):
        q={'gear':t}
        cover={i:tree(*transformed(d,pose(nodes,i,q))) for i,d in gear_data.items() if i in gear}
        if t==1:
            # For occlusion include closed baggage doors, gear leg fairings
            # and the installed airframe. Exclude the wheels themselves.
            hidden=[transformed(d,pose(nodes,i,q)) for i,d in gear_data.items()]
            if hidden:
                vs,fs=zip(*hidden)
                offsets=np.cumsum([0,*map(len,vs)])
                moving=tree(np.vstack(vs),np.vstack([f+off for f,off in zip(fs,offsets)]))
        for i,w in wheels.items():
            m=pose(nodes,i,q)
            pts,f=transformed(w,m)
            # The true axle centre is the wheel spin pivot. A tyre bounding
            # box can shift a little with camber and asymmetric tread.
            paths[i].append((m@np.r_[nodes[i]['pv'],1.])[:3])
            tyre=tree(pts,f)
            for obj,mesh in [('airframe',solid),*cover.items()]:
                for part in {str(labels[obj][j]) for _,j in tyre.overlap(mesh)}:
                    contacts[i].setdefault(obj+'/'+part,[float(t),float(t)])[1]=float(t)
            if t==0:
                result['axes'][i]={'groundGapDiameters':round(float(pts[:,1].min()/np.ptp(pts[:,1])),5),
                                   'touch':contacts[i]}
            if t==1:
                # Check every tyre vertex without the hub or other tyres.
                escaped=[sum(1 for p in pts if solid.ray_cast(Vector(p),d)[2] is None
                             and (not hidden or moving.ray_cast(Vector(p),d)[2] is None))
                         for d in DIRECTIONS]
                a=paths[i][-1]-paths[i][0]
                travel=float(np.linalg.norm(a))
                h=np.linalg.norm(np.cross(np.array(paths[i])-paths[i][0],a),axis=1)
                result['axes'][i].update(arcRatio=round(float(h.max()/max(1e-12,travel**2)),6),
                     travelDiameters=round(travel/np.ptp(w[0][:,1]),4),vertices=len(pts),
                     escaped={','.join(map(str,map(int,d))):n for d,n in zip(DIRECTIONS,escaped) if n})
    result['samples']=sorted(times)
    for i,a in result['axes'].items():
        a['path']=np.round(paths[i],6).tolist()
    result['poses']=len(times)
    return result

def main(out,*ids):
    rows=[]
    for k,b,_ in groups():
        if ids and k not in ids:continue
        r=screen(k)
        r['batch']=b
        rows.append(r)
        hits=[i for i,w in r['axes'].items() if w['touch']]
        leaks=[i for i,w in r['axes'].items() if w.get('escaped')]
        print(k,r['mode'],'contacts',hits,'visible',leaks,flush=True)
    assert len(rows)==(len(ids) or 94)
    Path(out).write_text(json.dumps(rows,ensure_ascii=False,separators=(',',':'))+'\n',encoding='utf8')

if __name__=='__main__':
    main(*sys.argv[sys.argv.index('--')+1:])