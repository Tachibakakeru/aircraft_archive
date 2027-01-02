"""Blender background: screen fan/prop assemblies against moving access panels.
Bind-space BVH broad check. A contact is a candidate, not proof of a collision.
"""
import sys, json
from pathlib import Path
import numpy as np
from mathutils import Matrix,Vector
sys.path.insert(0,str(Path(__file__).resolve().parent))
from check_engine_access import geometry,tree,ROOT
W=ROOT.parent/'models_src/power578'
W.mkdir(exist_ok=True,parents=True)
def run(k):
    m=json.loads((ROOT/(k+'.json')).read_bytes())
    ss=m.get('surfaces',[])
    covers=[s for s in ss if s.get('channel') in ('fan_cowl','engine_access') and s['e']]
    rotors=[s for s in ss if s.get('rpm')]
    def descendants(s):
        yield from s['e']
        for t in ss:
            if t.get('parent')==s['id']:yield from descendants(t)
    rec={'panels':len(covers),'rotors':len(rotors),'hits':[]}
    if not covers or not rotors:return rec
    lids=[]
    for s in covers:
        v,f=geometry(s['e'])
        # Compare moving covers in aircraft bind space with rotors parked.
        p=np.array(s['pv'])
        for phase in (0,.25,.5,.75,1):
            start=s.get('start',0)
            travel=max(0,(phase-start)/(1-start))
            if s.get('motion'):
                times,angles=zip(*s['motion'])
                travel=np.interp(phase,times,angles)
            R=np.asarray(Matrix.Rotation(s['angle']*travel,3,Vector(s['ax'])))
            z=(v-p)@R.T+p+np.array(s.get('travel',[0,0,0]))*travel
            lids.append((s['id'],phase,z.min(0),z.max(0),tree(z,f)))
    for s in rotors:
        entries=list(descendants(s))
        if not entries:continue
        v,f=geometry(entries)
        p=np.array(s['pv'])
        for a in (0,9,23,47,71):
            z=(v-p) @ np.asarray(Matrix.Rotation(np.deg2rad(a),3,Vector(s['ax']))).T+p
            lo,hi=z.min(0),z.max(0)
            b=None
            for name,phase,l,h,c in lids:
                if phase and a:continue
                if (lo>h).any() or (l>hi).any():continue
                if b is None:b=tree(z,f)
                n=len(c.overlap(b))
                if n:rec['hits'].append([name,s['id'],a,n,phase])
    return rec
if __name__=='__main__':
    ids=[e['id'] for e in json.loads((ROOT.parent/'data/fleet.json').read_bytes())['aircraft']]
    if '--' in sys.argv:ids=sys.argv[sys.argv.index('--')+1:]
    with (W/('sweep.jsonl' if len(ids)>300 else 'review.jsonl')).open('w') as out:
        for k in ids:
            row=run(k)
            print(json.dumps(dict(id=k,**row)),file=out,flush=True)
            if row['hits']:print(k,len(row['hits']),row['hits'][0],flush=True)
