"""Cross-section screen, neutral wing geometry. Run with Blender in background.

Intersect actual v2 triangles with a vertical plane at each station and
union their projected chord intervals, rather than judging openings from
a pixel count. The spanwise scan is diagnostic, not an airworthiness test.
An engine, exposed hinge or neighbouring part may occupy a reported gap.
"""
import json
from pathlib import Path
import sys
import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
from audit_fleet94 import groups, load
from check_engine_access import geometry


def section(t,station):
    # Non-coplanar triangles cut the plane in a segment. Include endpoints
    # and avoid division by zero on an edge coincident with a section.
    x,z=t[:,:,0],t[:,:,2]
    dx=np.roll(x,1,axis=1)-x
    dz=np.roll(z,1,axis=1)-z
    u=np.divide(station-z,dz,out=np.full_like(z,-1.),where=dz!=0)
    hits=(u>=0)&(u<=1)
    q=x+dx*u
    lo=np.where(hits,q,np.inf).min(axis=1)
    hi=np.where(hits,q,-np.inf).max(axis=1)
    good=hi>lo
    if not good.any():return
    lo,hi=lo[good],hi[good]
    order=np.argsort(lo)
    lo,hi=lo[order],np.maximum.accumulate(hi[order])
    chord=hi[-1]-lo[0]
    gaps=lo[1:]-hi[:-1]
    if not len(gaps) or gaps.max()<=0:return (0.,0.,0.)
    i=gaps.argmax()
    return gaps[i],gaps[i]/chord,(hi[-1]-lo[i+1])/chord


def inspect(k,width):
    m=load('models/'+k+'.json')
    if m['meta'].get('rotorcraft'):return dict(id=k,mode='rotorcraft')
    nodes=[r for r in m['surfaces'] if r.get('part')=='wing']
    fixed=m['parts']['wing']
    v,f=geometry(fixed+[e for r in nodes for e in r['e']])
    scale=width/np.ptp(v[:,2]) if width else 1.
    if 'wingtip' in m['parts'] and m['parts']['wingtip']:
        cap=geometry(m['parts']['wingtip'])[0]
        if width:scale=width/np.ptp(np.vstack((v,cap))[:,2])
    tri=v[f]
    minz,maxz=tri[:,:,2].min(axis=1),tri[:,:,2].max(axis=1)
    span=min(-minz.min(),maxz.max())
    samples=[]
    for side in [-1,1]:
        for frac in np.linspace(.1841,.9541,48):
            station=span*frac*side
            gap=section(tri[(minz<=station)&(maxz>=station)],station)
            if gap is not None:
                g,ratio,x=gap
                samples.append([round(float(station*scale),3),round(float(g*scale)*1000,2),
                                round(float(ratio)*100,4),round(float(x)*100,2)])
    if not samples:raise ValueError(k)
    return dict(id=k,mode='wing',span=width,sections=len(samples),
                maximumMm=max(s[1] for s in samples),medianMm=float(np.median([s[1] for s in samples])),
                stations=samples)


if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:]
    aircraft={r['id']:r for r in load('data/fleet.json')['aircraft']}
    rows=[]
    for k in args[1:] or [key for key,_,_ in groups()]:
        if k in ('c929','c939'):
            rows.append(dict(id=k,mode='concept'))
            continue
        width=float(aircraft[k]['span'].split()[0])
        assert width>0
        rows.append(inspect(k,width))
    Path(args[0]).write_text(json.dumps(rows,ensure_ascii=False)+'\n',encoding='utf8')
    print('Wing, rotorcraft',sum(r['mode']=='wing' for r in rows),sum(r['mode']=='rotorcraft' for r in rows))
    for row in sorted(rows,key=lambda a:-a.get('medianMm',0)):
        if row['mode']=='wing':print(row['id'],row['medianMm'],row['maximumMm'])
