"""Verify encoded aircraft at sampled poses, including per-object sliding meshes.
Run with Blender. Room for model-specific contact rules and enclosure checks.
"""
import sys,json
from pathlib import Path
import numpy as np
from mathutils import Vector
sys.path.insert(0,str(Path(__file__).resolve().parent))
from check_fleet44_motion import geometry,tree,pose,ROOT

def decode(items):
    if not items:  # An-225: the entire aircraft follows the loading hinge
        return np.empty((0,3)),np.empty((0,3),int),np.empty(0,str),np.array([0])
    v,f=geometry(items)
    itemsizes=np.asarray([[len(d) for d in geometry([item])] for item in items])
    labels=np.repeat([e['name'].split('.')[0] for e in items],itemsizes[:,1])
    return v,f,labels,np.cumsum([0,*itemsizes[:,0]])

def bound(v,f,n):
    if not len(v):return None,np.full(3,np.inf),np.full(3,-np.inf),n
    return tree(v,f),v.min(0),v.max(0),n

class Rig:
    def __init__(self,m):
        self.drop=m['meta'].get('kneelDrop',0)
        self.s={r['id']:dict(r) for r in m['surfaces']}
        self.channels={c['id']:c['min'] for c in m['controls']}
        for r in self.s.values():
            if 'rpm' in r:
                self.channels['spin']=0
                r.update(channel='spin',angle=np.pi*2)
        # An empty parent still drives its descendants through pose().
        # Only actual meshes participate in the BVH comparisons.
        self.data={k:decode(r['e']) for k,r in self.s.items() if r['e']}
        self.static=decode([e for group in m['parts'].values() for e in group])
        self.hull=bound(*self.static[:3])
        self.rest={k:bound(*self.at(k,{})) for k in self.data}
        self.dependencies={c:{k for k in self.data if self.follows(k,c)} for c in self.channels}
        self.contacts={}
        self.count=0

    def at(self,k,q):
        v,f,n,offset=self.data[k]
        r=self.s[k]
        m=pose(self.s,k,q)
        if any('slide' in e for e in r['e']):
            v=v.copy()
            for j,e in enumerate(r['e']):
                if 'slide' not in e:continue
                t=q.get(r['channel'],0)
                a=e.get('slideStart',0)
                amt=np.clip((t-a)/(e.get('slideEnd',1)-a),0,1)
                v[offset[j]:offset[j+1]]+=amt*np.asarray(e['slide'])
        # In the fuselage frame, the gear stays on the apron during C-5 kneeling.
        if self.drop and r['part']=='gear':
            m[1,3]+=self.drop*q.get('loading',0)
        return v@m[:3,:3].T+m[:3,3],f,n

    def follows(self,k,ch):
        r=self.s[k]
        if self.drop and ch=='loading' and r['part']=='gear':return True
        return r['channel']==ch or ('parent' in r and self.follows(r['parent'],ch))

    def pair(self,k,A,l,B,t,ch):
        if (A[1]>B[2]).any() or (B[1]>A[2]).any():return
        for i,j in A[0].overlap(B[0]):
            a,b=(k,str(A[3][i])),(l,str(B[3][j]))
            if l!='hull' and l<k:a,b=b,a
            self.contacts.setdefault((*a,*b),{}).setdefault(ch,[t,t])[1]=t

    def sample(self,q,ch,t,group):
        # A sweep may animate one assembly while another is held at a
        # nonzero setting (e.g. an extended flap above the gear). Compute
        # obstacles at that same pose, including children of the held part.
        group=list(dict.fromkeys(group))
        parts={k:bound(*self.at(k,q)) for k in group}
        moving=set().union(*(self.dependencies.get(c,()) for c,v in q.items() if v))
        obstacles={k:bound(*self.at(k,q)) if k in moving else obj
                   for k,obj in self.rest.items() if k not in parts}
        for i,k in enumerate(group):
            self.count+=1
            a=parts[k]
            self.pair(k,a,'hull',self.hull,t,ch)
            for n in group[i+1:]:self.pair(k,a,n,parts[n],t,ch)
            for n,b in obstacles.items():self.pair(k,a,n,b,t,ch)

    def sweep(self,steps):
        for ch,mn in self.channels.items():
            group=[k for k in self.data if self.follows(k,ch)]
            # Wheel and fan checks cover a revolution even if their input
            # maps to multiple turns on the site.
            resolution=min(steps,23) if ch in ['wheels','spin'] else steps
            grid=set(i/resolution for i in range(mn*resolution,resolution+1))
            # Child channels can be signed even when the parent's travel is
            # unilateral (e.g. differential ailerons on a flap linkage).
            for k in group:
                if self.s[k]['channel']==ch:
                    grid.update(v for v,_ in self.s[k].get('motion',[]) if mn<=v<=1)
            for t in sorted(grid):
                self.sample({ch:t},ch,t,group)

    def report(self,allow):
        hits=set()
        for pair,ranges in self.contacts.items():
            if allow(*pair):continue
            hits.add(' | '.join(pair)+' '+', '.join(f'{k} {a:.3f}–{b:.3f}' for k,(a,b) in ranges.items()))
        print('SWEEPS',self.count,'CONTACT PAIRS',len(self.contacts),'UNEXPECTED',len(hits),flush=True)
        return hits

    def enclosure(self,keys,q):
        v,f=self.static[:2]
        vs=[v]
        fs=[f]
        start=len(v)
        for k in keys:
            v,f,_=self.at(k,q)
            vs.append(v)
            fs.append(f+start)
            start+=len(v)
        return tree(np.vstack(vs),np.vstack(fs))

    def exposed(self,k,solid,q,directions):
        pts=self.at(k,q)[0]
        return [sum(solid.ray_cast(Vector(p),Vector(d))[2] is None for p in pts) for d in directions]
