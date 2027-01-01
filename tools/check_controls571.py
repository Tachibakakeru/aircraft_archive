"""In Blender, recheck the fitted skins using poses from control_poses571.cjs."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from refine_controls571 import IDS,M,W,TAIL,load
from scan_flight_motion import scan

def check(k):
    m=load(M/(k+'.json'))
    labels=set(m['meta']['controls571'])
    keys=['elevators','trim'] if k in TAIL+['b731','b732','fireboss'] else ['flaps','spoilers','ailerons']
    poses=load(W/'poses'/(k+'.json'))['outer']
    poses=[(a,b) for a,b in poses if not a or any(j in a for j in keys)]
    assert len(poses)>=55, (k,'use STEPS=30')
    contacts=scan(k,False,poses,{'ailerons','elevators','flaps','spoilers','elevons'})['contacts']
    unexpected=[v for v in contacts if v[1] in labels or v[3] in labels]
    assert not unexpected,(k,unexpected[:2])
    print(k,len(poses),flush=True)
    return len(poses)

if __name__=='__main__':
    keys=sys.argv[sys.argv.index('--')+1:] if '--'in sys.argv else IDS
    print('PASS',len(keys),sum(check(k) for k in keys))
