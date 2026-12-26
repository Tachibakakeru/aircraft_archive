"""Per-airframe motion scan. Usage: blender -b -P tools/check_legacy452.py -- <steps> <ids...>"""
import json,sys,re
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from check_transport_motion import Rig,ROOT
import numpy as np

def scan(k,n,out=ROOT.parent/'models_src/qa452',labels=None):
    m=json.loads((ROOT/f'{k}.json').read_bytes())
    for key,group in list(m['parts'].items())+[(s['id'],s['e']) for s in m['surfaces']]:
        for i,ob in enumerate(group):
            ob.setdefault('name',(labels or {}).get(f'{key}:{i}','unlabelled'))
    if not m.get('controls') and all('rpm' in s for s in m['surfaces']):
        m['controls']=[]
    r=Rig(m)
    xyz=np.vstack([r.static[0]]+[r.at(a,{})[0] for a in r.data])
    size=np.ptp(xyz,axis=0)
    assert np.isfinite(xyz).all() and len(r.s)==len(m['surfaces'])
    assert all(ch in {label for s in m['surfaces'] for label in (s['channel'],s.get('brakeChannel'))} for ch in r.channels if ch!='spin' and not (ch=='trim' and any('pitchBias' in u for u in r.s.values()))),k
    print(k,'normalised',size,'ground',xyz[:,1].min(),'pivots',len(r.s),flush=True)
    r.sweep(n)
    for ch,other in [('flaps','spoilers'),('flaps','slats'),('trim','elevators')]:
        if ch in r.channels and other in r.channels:
            for f in (0,.35,.7,1):
                for v in ([-1,1] if r.channels[other]<0 else [1]):
                    r.sample({ch:f,other:v},ch+'+'+other,f,r.dependencies[ch]|r.dependencies[other])
    # A 1% grid alone misses transient contact as the small doors unseat.
    doors={name for name in r.dependencies.get('gear',())
           if re.search('door|geardr|well_arc|arc_drop|bay_flank',name)}
    if doors:
        for i in range(1,41):
            for t in (i/1000,1-i/1000):
                r.sample({'gear':t},'gear',t,doors)
    out.mkdir(exist_ok=True,parents=True)
    (out/(k+'.qa')).write_text('\n'.join(sorted(r.report(lambda *x:False))),encoding='utf8')
    (out/(k+'.stats')).write_text(json.dumps(dict(axes=len(r.s),size=size.tolist(),ground=xyz[:,1].min(),
        samples=r.count,steps=n,contacts=len(r.contacts),controls=list(r.channels))),encoding='utf8')
if __name__=='__main__':
    n,*keys=sys.argv[sys.argv.index('--')+1:]
    for k in keys:scan(k,int(n))
