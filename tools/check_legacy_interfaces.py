"""Check hidden travel inside guides and the location of trim-root contacts.
Run blender -b --python-exit-code 1 -P tools/check_legacy_interfaces.py
"""
from pathlib import Path
import sys,json
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
from check_transport_motion import geometry,tree,pose,ROOT
from check_legacy_exports import LENGTH as LEGACY
from check_jet454 import JET_LENGTH
LENGTH=dict(LEGACY,**JET_LENGTH,dreamlifter=71.68,a321=44.51,a319n=33.84,a320n=37.57,a321n=44.51,a321xlr=44.51,
            cs100=34.9758,cs300=38.6893,acj220=34.9758)

def check(k):
    m=json.loads((ROOT/f'{k}.json').read_bytes())
    surf={s['id']:s for s in m['surfaces']}
    static=[e for group in m['parts'].values() for e in group]
    def lenses(group,prefix):
        return [(e,*geometry([e])) for e in group if e['name'].startswith(prefix)]
    fixed=lenses(static,'Fixed flap track fairing')
    guides=[s for s in surf if s.startswith('rail_flap_')]
    assert len(guides)==len(fixed)
    errors=set()
    clearance=100
    for key in guides:
        fk=key[5:].rsplit('_',1)[0]
        rail,faces=geometry(surf[key]['e'])
        def gap(triple):return abs(triple[1][:,2].mean()-rail[:,2].mean())
        _,fore,ff=min(fixed,key=gap)
        e,aft,af=min(lenses(surf[fk]['e'],'Moving flap track fairing tail'),key=gap)
        slide=np.array(e.get('slide',(0,0,0)))
        shells=[]
        for v,f,x in ((fore,ff,fore[:,0].min()),(aft,af,aft[:,0].max())):
            cap=np.all(np.abs(v[f,0]-x)<1e-5,axis=1)
            shells.append((tree(v,f),cap))
        for t in np.linspace(0,1,101):
            T=pose(surf,fk,{'flaps':t})
            at=rail+np.array(surf[key]['travel'])*t
            clearance=min(clearance,fore[:,0].min()-((aft+slide*t)@T[:3,:3].T+T[:3,3])[:,0].max())
            for j,bar in enumerate((at,(at-T[:3,3])@T[:3,:3]-slide*t)):
                bvh,cap=shells[j]
                hits=bvh.overlap(tree(bar,faces))
                if not hits or any(not cap[i] for i,_ in hits):
                    errors.add((key,j,'side' if hits else 'gap'))
    roots=0.
    v,f=geometry(static)
    hull=tree(v,f)
    for s,r in surf.items():
        if r['channel']!='trim' or not r['e']:continue
        u,a=geometry(r['e'])
        for t in np.linspace(-1,1,11):
            T=pose(surf,s,{'trim':t})
            b=u@T[:3,:3].T+T[:3,3]
            hits=hull.overlap(tree(b,a))
            if hits:
                roots=max(roots,abs(v[f[[i for i,_ in hits]],2]).max()/abs(b[:,2]).max())
    print(k,len(guides),'rails; gap mm',round(clearance*LENGTH[k]/.012,1) if guides else '-',
          'root envelope',round(float(roots),3),'errors',len(errors),sorted(errors)[:2],flush=True)
    return clearance>0 and not errors and roots<.35

if __name__=='__main__':
    keys=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else LENGTH
    assert not [k for k in keys if not check(k)]
