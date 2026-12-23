"""Screen v2 passenger doors for unparented window patches. Run in Blender."""
from pathlib import Path
import sys, json
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
from check_engine_access import geometry, tree
from mathutils import Vector

def audit(path):
    model = json.loads(path.read_bytes())
    doors = [s for s in model.get('surfaces',[]) if s.get('channel') in
             ('cabin_doors','crew_door','service_door','cargo_aft') and s.get('e')]
    if not doors:
        return 0
    skins = [(s['id'],tree(*geometry(s['e']))) for s in doors]
    for part in ('fuselage','cockpit','windshield'):
        for i,e in enumerate(model['parts'].get(part,[])):
            rgb=e.get('c',[1,1,1])[:3]
            if max(rgb)>.45 or e.get('t'): continue
            v,f=geometry([e])
            span=np.ptp(v,axis=0)
            if span[1]<.015 or span[0]<.015 or span[2]>.7: continue
            pts=v[f].mean(axis=1)[::max(1,len(f)//60)]
            for name,bvh in skins:
                # Project along the lateral axis, from outside the fuselage.
                hits=0
                for p in pts:
                    side=1 if p[2]>0 else -1
                    d=bvh.ray_cast(Vector(p)+Vector((0,0,.001*side)),Vector((0,0,-side)),.095)[2]
                    hits+=d is not None
                if hits>.65*len(pts): print('Review',path.stem,name,part,i,span.round(2),rgb)
    return len(doors)

if __name__=='__main__':
    counts=[audit(p) for p in (Path(__file__).resolve().parents[1]/'models').glob('*.json')]
    print('Models',sum(bool(n) for n in counts),'doors',sum(counts))
