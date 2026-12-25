"""Blender -b --python-exit-code 1 -P tools/check_transport_trim.py [-- ids...]
Check exported pitch trim, parent motion, and oblique sight lines into the wheel wells.
"""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from check_transport_motion import ROOT, Rig, np, json, Vector
from check_classic_motion import SIZES
from check_acj220_motion import SIZES as BD500

def check(k):
    scale=(BD500 if k in BD500 else SIZES)[k][0]/12
    m=json.loads((ROOT/(k+'.json')).read_bytes())
    r=Rig(m)
    c=next(c for c in m['controls'] if c['id']=='trim')
    assert (c['min'],c['max'])==(-1,1) and all(c['label'][l] for l in ('zh','en','ja'))
    # Measure the actual trailing edges with both elevator commands held.
    for e in (-1,0,1):
        offsets=[]
        for tag in 'LR':
            a,b='trim_'+tag,'elevator_'+tag
            if k=='bae146':
                assert r.s[a]['parent']==b
                b=a
            else:assert r.s[b]['parent']==a
            pt=r.at(b,{})[0].argmin(axis=0)[0]
            heights=np.array([r.at(b,dict(trim=t,elevators=e))[0][pt,1]*scale
                              for t in np.linspace(-1,1,21)])
            assert np.min(np.diff(heights)*(-1 if k=='bae146' else 1))>.0003,(tag,e,heights)
            offsets.append(heights[-1]-heights[0])
        assert abs(offsets[0]-offsets[1])<.003,(k,e,offsets)
    # Do not use the wheel itself as an occluder. Cast from the actual tyre
    # vertices, including along diagonals missed by the axial enclosure test.
    q={'gear':1}
    skin=r.enclosure([i for i in r.dependencies['gear'] if i not in r.dependencies['wheels']],q)
    issues=[]
    for wheel in sorted(r.dependencies['wheels']):
        exposed=k in BD500 and wheel!='wheel_N'
        dirs=[(x,y,z) for x in (-1,0,1) for y in (-1,0,1) for z in (-1,0,1)
              if (x or y or z) and (not exposed or y>0)]
        pts=r.at(wheel,q)[0]
        for d in dirs:
            ray=Vector(d)
            # A single line can pass through the panel joint. Check for
            # an actual opening (a clear 36 mm disc sampled at 8 radii).
            radial=ray.orthogonal().normalized()*(.018/scale)
            perp=ray.normalized().cross(radial)
            ring=[radial*np.cos(t)+perp*np.sin(t) for t in np.arange(8)*np.pi/4]
            def clear(p):return skin.ray_cast(p,ray)[2] is None
            misses=[p for p in map(Vector,pts[::11]) if clear(p)]
            n=sum(all(clear(p+v) for v in ring) for p in misses)
            if n:issues.append((wheel,d,n))
    print(k,'trim full stroke (m)',round(float(offsets[0]),4),'gaps',issues[:6],flush=True)
    return issues

if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    failed=[k for k in args or [*SIZES,*BD500] if check(k)]
    assert not failed,failed
