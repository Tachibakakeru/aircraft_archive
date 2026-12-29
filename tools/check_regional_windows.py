"""Run with blender -b -P tools/check_regional_windows.py -- [ids...].
Verify both sides of the exported fuselage against the cabin glazing."""
import json,sys
from pathlib import Path
import numpy as np
from mathutils.bvhtree import BVHTree
sys.path.insert(0,str(Path(__file__).resolve().parent))
from check_engine_access import geometry

MODELS='atr422 atr423 atr4232 atr424 atr42 atr426 crj100 crj200 dh8a dh8b dh8c b461 b463 rj70 rj85 rj100 a342 a345 b772er b77l b77w e195 crj1000'.split()

def check(k):
    fuselage=json.loads(Path('models',k+'.json').read_bytes())['parts']['fuselage']
    skins=[e for e in fuselage if e['name'].startswith(('Pressure shell','fuselage/fuselage',
        'cylinder','fuselage/cylinder','Escape surround','Type III exit'))]
    vs,fs=geometry(skins)
    skin=BVHTree.FromPolygons(vs.tolist(),fs,all_triangles=True)
    count=[0,0]
    buried=[]
    for e in fuselage:
        if e['name'].split('.')[0] not in ('Passenger window pane','Cabin window pane'):continue
        v,f=geometry([e])
        side=1 if v[:,2].mean()>0 else -1
        count[int(side>0)]+=1
        pts=np.vstack((v,v[f].mean(axis=1)))
        hits=[i for i,(x,y,z) in enumerate(pts)
              if skin.ray_cast((float(x),float(y),float(z+side*1E-5)),(0,0,side))[0] is not None]
        if hits:buried.append((round(float(v[:,0].mean()),3),side,len(hits),len(pts)))
    print(k,count,'clipped',len(buried),buried[:4],flush=True)
    return min(count)>0 and not buried
if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    assert all([check(k) for k in (args or MODELS)])
