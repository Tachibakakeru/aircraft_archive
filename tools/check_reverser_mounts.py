"""Blender -b -P tools/check_reverser_mounts.py -- [aircraft ids]
Default: check carrier roots, bushing gaps and collisions over 101 positions.
Pass -- --screen to screen v2 jet reversers for separation, separately from swept-volume checks.
Distance is from sampled moving vertices to fixed triangles, normalized to
the diameter of each panel. A remote hinge or prop needs individual review.
"""
import json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from check_engine_access import ROOT,geometry,tree,np
from mathutils import Matrix,Vector

def read(p):
    return json.loads(p.read_bytes())

def check(k):
    m=read(ROOT/(k+'.json'))
    joints=[s for s in m['surfaces'] if s.get('channel')=='reverse' and s['e']]
    if not joints:return
    entries=m['parts']['engine']
    if not entries:return
    fixed=tree(*geometry(entries))
    for j in joints:
        verts=[]
        for e in j['e']:
            v,_=geometry([e])
            verts.append((v[::max(1,len(v)//350)],np.array(e.get('slide',[0,0,0]))))
        scale=max(np.ptp(np.vstack([v for v,d in verts]),axis=0))
        gaps=[]
        for u in (0,.25,.5,.75,1):
            rotation=np.asarray(Matrix.Rotation(j['angle']*u,3,Vector(j['ax'])))
            origin=np.asarray(j['pv'])
            points=np.vstack([(v+d*u-origin)@rotation.T+origin for v,d in verts])
            points+=np.asarray(j.get('travel',[0,0,0]))*u
            gaps.append(round(100*min(fixed.find_nearest(p)[3] for p in points)/scale,2))
        print('GAP',k,j['id'],j['e'][0]['name'].replace(' ','_'),*gaps,flush=True)

def trees(es):
    parts=[];i=0
    for e in es:
        _,faces=geometry([e]); parts.extend([e['name']]*len(faces))
    return tree(*geometry(es)),parts
def check_supports(k):
    m=read(ROOT/(k+'.json'))
    if m['meta'].get('rev563') and k.startswith('b72'):
        from check_jet563 import deployed,transform
        deployed(k,m,3.3825 if k.startswith('b721') else 3.89)
        fixed=tree(*geometry(m['parts']['engine']))
        doors=[(s,*geometry(s['e'])) for s in m['surfaces'] if s.get('channel')=='reverse']
        assert len(doors)==6
        for i in range(101):
            active=[fixed]
            for s,v,f in doors:
                mat=np.asarray(transform(s,i/100,{}))
                moving=tree(v@mat[:3,:3].T+mat[:3,3],f)
                assert not any(prev.overlap(moving) for prev in active),(k,s['id'],i)
                active.append(moving)
        print('TEST',k,'six clamshells, bearings and ducts OK',flush=True)
        return
    leaves=[s for s in m['surfaces'] if any(e['name'].startswith('TR ')for e in s['e'])]
    assert len(leaves)==sum(j.get('channel')=='reverse' and bool(j['e']) and
                            not j.get('tether') and not j['id'].startswith('sleeve_') for j in m['surfaces'])>0,k
    parts=sum(m['parts'].values(),[])
    frozen,names=trees(parts)
    beams=[e for e in parts if e['name'].startswith('TR carrier beam')]
    original,old=trees([e for e in parts if not e['name'].startswith('TR ')])
    misses=[]
    for e in beams:
        if not original.overlap(tree(*geometry([e]))):misses.append(e['name'])
    data={}
    for j in leaves:
        # Each side must still be attached to the actual door skin, even
        # when a loose decorative pin happens to lie close to the nacelle.
        skin,_=geometry([j['e'][0]])
        forks=[e for e in j['e'] if e['name'].startswith('TR door fork')]
        assert len(forks)==2,(k,j['id'])
        for e in forks:
            rod,_=geometry([e])
            root=rod[:len(rod)//2].mean(axis=0)
            assert np.linalg.norm(skin-root,axis=1).min()<max(np.ptp(skin,axis=0))*.0001,(k,e['name'])
        v,f=geometry(j['e'])
        data[j['id']]=(v,f,trees(j['e'])[1])
    bad=set();gaps=[]
    for t in range(101):
        active=[]
        for j in leaves:
            id=j['id'];v,f,labels=data[id]
            origin=np.array(j['pv'])
            w=(v-origin)@np.array(Matrix.Rotation(t*.01*j['angle'],3,Vector(j['ax']))).T+origin
            moving=tree(w,f)
            for a,b in moving.overlap(frozen):
                if names[b].startswith('TR ') or labels[a].startswith('TR '):bad.add((labels[a].split('.')[0],names[b].split('.')[0]))
            for other,ol in active:
                for a,b in moving.overlap(other):
                    if ol[b].startswith('TR ') or labels[a].startswith('TR '):bad.add((labels[a].split('.')[0],ol[b].split('.')[0]))
            active.append((moving,labels))
            if t%10==0:
                for e in j['e']:
                    if e['name'].startswith('TR bush'):
                        p,_=geometry([e]);p=(p-origin)@np.array(Matrix.Rotation(t*.01*j['angle'],3,Vector(j['ax']))).T+origin
                        gaps.append(min(frozen.find_nearest(pt)[3] for pt in p)/max(np.ptp(v,axis=0)))
    assert not bad and not misses and len(gaps)==len(leaves)*22 and max(gaps)<.003,(k,bad,misses,max(gaps))
    print('TEST',k,len(leaves),'gap',round(max(gaps)*100,3),'miss',len(misses),bad,flush=True)

if __name__=='__main__':
    from reverser_mounts import MODELS
    ids=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    if '--screen' in ids:
        for k in [a['id'] for a in read(ROOT.parent/'data/fleet.json')['aircraft']]:
            check(k)
    else:
        for k in ids or MODELS:
            check_supports(k)
