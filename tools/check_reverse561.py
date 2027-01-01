"""Inspect independently articulated neighbours and reverser assemblies in Blender."""
import sys, json, csv
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from refine_reversers557 import ROOT, M, geometry, tree, np
from base64 import b64decode
W=ROOT/'models_src/reverse561'
IDS=[r[0] for r in csv.reader((ROOT/'docs/reverse559.csv').open(encoding='utf-8-sig')) if r[2]=='複查保留']


def check(k,model,stage=W):
    poses=json.loads((stage/(k+'-mat.json')).read_bytes())
    contacts={}
    def make(items,label,matrices):
        v,f=geometry(items)
        idx=np.cumsum([len(b64decode(e['i']))//(e['iw']*3) for e in items])
        names=[e['name'] for e in items]
        sides=[]
        at=0
        for e in items:
            size=len(b64decode(e['q']))//6
            if e.get('slide'):sides.append((slice(at,at+size),e))
            at+=size
        for frame,flat in enumerate(matrices):
            q=np.asarray(flat).reshape((4,4))
            p=v.copy() if sides else v
            for region,e in sides:
                start,end=e.get('slideStart',0),e.get('slideEnd',1)
                p[region]+=np.array(e['slide'])*np.clip((frame/(len(matrices)-1)-start)/(end-start),0,1)
            p=p@q[:3,:3]+q[3,:3]
            yield p.min(0),p.max(0),tree(p,f),names,idx,label,frame

    def pairs(a,b):
        if (a[0]>b[1]).any() or (a[1]<b[0]).any():return
        for u,v in a[2].overlap(b[2]):
            x=a[3][a[4].searchsorted(u,'right')]
            y=b[3][b[4].searchsorted(v,'right')]
            if 'tether' in byid.get(a[5],{}) and b[5]==byid[a[5]]['tether'][0] and 'clevis' in y.lower():continue
            if 'tether' in byid.get(b[5],{}) and a[5]==byid[b[5]]['tether'][0] and 'clevis' in x.lower():continue
            key=(a[5],x,b[5],y)
            if key not in contacts:contacts[key]=[a[6],b[6],a[6],b[6]]
            else:contacts[key][2:]=a[6],b[6]
    byid={s['id']:s for s in model['surfaces']}
    fixed=next(make(model['parts']['engine'],'fixed',[np.eye(4)]))
    other=[]
    for key in ('wing','tail','fuselage','vstab','hstab'):
        if model['parts'].get(key):other.extend(make(model['parts'][key],key,[np.eye(4)]))
    groups=[]
    for name,mat in poses.items():
        s=byid[name]
        items=make(s['e'],name,mat)
        if s['channel']=='reverse':groups.append(items)
        else:other.extend(items)
    lower,upper=[np.array([a[j] for a in other]) for j in range(2)]
    for frame,rev in enumerate(zip(*groups,strict=True)):
        for i,obj in enumerate(rev):
            pairs(obj,fixed)
            for prev in rev[:i]:pairs(obj,prev)
            if frame%5==0:
                for j in np.flatnonzero(((obj[1]>=lower)&(obj[0]<=upper)).all(1)):
                    pairs(obj,other[j])
    assert frame==100
    return [list(key)+vals for key,vals in contacts.items()]


if __name__=='__main__':
    keys=sys.argv[sys.argv.index('--')+1:]
    for k in keys or IDS:
        hits=check(k,json.loads((M/(k+'.json')).read_bytes()))
        (W/(k+'-hits.json')).write_text(json.dumps(hits),encoding='utf-8')
        print(k,len(hits),hits[:1],flush=True)
