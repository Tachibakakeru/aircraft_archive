"""Blender background geometry sweep against nearby fixed structure, excluding door hardware."""
import sys,json,collections
from pathlib import Path
import numpy as np
from mathutils import Matrix, Vector
sys.path.insert(0,str(Path(__file__).resolve().parent))
from check_engine_access import geometry,tree
for k in 'citation citationxls citationlat citationlong denali p180 ascend'.split():
    root=Path(__file__).resolve().parents[1]
    m=json.loads((root/'models'/(k+'.json')).read_bytes())
    surfaces=[s for s in m['surfaces'] if s.get('channel')=='cabin_doors']
    fixed=[]
    for part in ('fuselage','cockpit','wing'):
        for e in m['parts'][part]:
            v,f=geometry([e])
            x=surfaces[0]['pv'][0]
            if v[:,0].max()<x-.72 or v[:,0].min()>x+.73 or v[:,2].min()>-.14:continue
            fixed.append((e.get('name',part),tree(v,f)))
    minima=100;hits=collections.Counter()
    tests=[(s,[(e.get('name','?'),*geometry([e])) for e in s['e']])for s in surfaces]
    for i in range(401):
        transforms={};first=[]
        for s,meshes in tests:
            axis=Vector(s['ax']);p=Vector(s['pv'])
            a=np.interp(i/400,*zip(*s.get('motion',[[0,0],[1,1]])))*s['angle']
            t=Matrix.Translation(p)@Matrix.Rotation(a,4,axis)@Matrix.Translation(-p)
            if 'parent' in s:t=transforms[s['parent']]@t
            transforms[s['id']]=t
            for name,v,f in meshes:
                vt=v@np.array(t)[:3,:3].T+np.array(t)[:3,3]
                minima=min(minima,vt[:,1].min())
                bv=tree(vt,f)
                if s['id']=='cabin_doorsL':
                    if name.startswith('Boarding step'):
                        assert not bv.overlap(first[0][1]),(k,name,i)
                        assert not any(bv.overlap(b) for lab,b in first if lab.startswith('Boarding step'))
                    first.append((name,bv))
                for label,b in fixed+(first if s['id']=='cabin_upper' else []):
                    if bv.overlap(b):hits[(name,label)]+=1
    print('SWEEP',k,round(float(minima),5),len(hits),hits.most_common(8))
    assert minima>=0
