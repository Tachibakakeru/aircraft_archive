"""v556 targeted exterior clearance pass. From repository root:
python -B tools/contact556_rotor.py [ssj100 tu214 il963 b77wsf]
python -B tools/contact556_rotor.py --verify [ids...]
The latter uses private viewer matrices and Blender BVHs. No interior writes.
"""
from pathlib import Path
import os, json, sys, subprocess, math
import numpy as np
from base64 import b64encode,b64decode

HERE=Path(__file__).resolve()
ROOT=HERE.parents[1]
WORK=ROOT/'models_src/civil556/rotorextra'
IDS=('ssj100','tu214','il963','b77wsf')

def points(e):
    return np.frombuffer(b64decode(e['q']),'<u2').reshape(-1,3)*e['qs']+e['qo']

def faces(e):
    return np.frombuffer(b64decode(e['i']),'<u%d'%e['iw']).reshape(-1,3)

def setpoints(e,p):
    lo=p.min(0)
    step=np.maximum(np.ptp(p,axis=0),1e-10)/65535.
    e.update(qo=lo.tolist(),qs=step.tolist(),q=b64encode(np.rint((p-lo)/step).astype('<u2')).decode())
    a,b,c=points(e)[faces(e).T]
    assert np.all(np.linalg.norm(np.cross(b-a,c-a),axis=1)>1e-11),e['name']

def repair(k,m):
    assert m['meta']['model']==k and m['meta'].get('civilRevision')==556
    if k in ('ssj100','b77wsf'):
        # Existing viewer.js coupledControl and applyDeploy handle transition AND URL restore.
        m['meta']['slatCowlLock']=True
    if k=='ssj100':
        for e in m['parts']['fuselage']:
            if e['name'] not in ('Pressure shell','Pressure shell.011'):continue
            p=points(e)
            x,y,z=p.T
            a=(abs(z)<.13)&(y<.85)
            if not a.any() or min(x[a])>=5.56:continue
            assert 5.517<min(x[a])<5.519
            # Keep the bottom of the brow registered with the actual front door.
            # Fade to zero at the bay corners, without moving the outside chine.
            x+=.047*np.clip((5.698-x)/.18,0,1)*np.clip((.176-abs(z))/.049,0,1)*np.clip((.89-y)/.1,0,1)
            setpoints(e,p)
    for s in m['surfaces']:
        key=s['id']
        if k=='ssj100' and key in ('nose_aft_L','nose_aft_R'):
            for e in s['e']:
                if e['name'] in ('End seal.003','End seal.007') and e['qo'][0]<4.65:
                    e['qo'][0]=4.6507
        if k=='tu214' and key in ('nose_door_leg_L','nose_door_leg_R'):
            # Preserve hinge edge and forward seam. Only trim the small aft overhang.
            for e in s['e']:
                if not e['name'].startswith(key):continue
                p=points(e)
                x=p[:,0]
                aft=4.3359
                if x.min()<aft-1e-6:
                    assert aft-.02<x.min()
                    x[:]=aft+(x-x.min())*((x.max()-aft)/np.ptp(x))
                    setpoints(e,p)
        if k=='il963' and key=='cargo_fwd':
            for e in s['e']:
                if e['name']=='Door seal.008':
                    # The front end of the elastomer seal crosses the cut edge
                    # just as the forward hold unlocks. Keep the opposite jamb.
                    e['qs'][0]=min(e['qs'][0],(4.543-e['qo'][0])/65535)
        if k=='b77wsf' and key=='main_hatch':
            # Replace offset rectangular lugs with hinge knuckles concentric with
            # the actual door axis. Offset lugs swung into the skin mid-travel.
            for e in s['e']:
                if e['name']!='Hinge barrel' or len(points(e))!=8:continue
                y,z=s['pv'][1:]
                x=points(e)[:,0]
                N=16
                ring=np.arange(N)*(2*math.pi/N)
                p=np.array([(u,y+.006*math.cos(t),z+.006*math.sin(t)) for u in [x.min(),x.max()] for t in ring])
                f=[]
                for i in range(N):
                    j=(i+1)%N
                    f.extend([(i,j,j+N),(i,j+N,i+N)])
                for i in range(1,N-1):
                    f.extend([(0,i+1,i),(N,N+i,N+i+1)])
                e.update(iw=2,i=b64encode(np.asarray(f,dtype='<u2').tobytes()).decode())
                setpoints(e,p)

def write(k):
    dest=ROOT/'models'/(k+'.json')
    before=dest.read_bytes()
    m=json.loads(before)
    def encode():
        return json.dumps(m,separators=(',',':'),ensure_ascii=False,allow_nan=False).encode()
    original=encode()
    repair(k,m)
    out=encode()
    repair(k,m)
    assert out==encode(),k
    if original==out:
        print(k,'unchanged',flush=True)
        return
    temp=WORK/(k+'.json.tmp')
    temp.write_bytes(out)
    if dest.read_bytes()!=before:
        raise RuntimeError('concurrent edit to '+k)
    os.replace(temp,dest)
    print(k,'updated',flush=True)

def check(k):
    from mathutils.bvhtree import BVHTree
    m=json.loads((ROOT/'models'/(k+'.json')).read_bytes())
    rows=json.loads((WORK/'poses'/(k+'.json')).read_bytes())['outer']
    assert len(rows)>=739
    assert all(sum(q.get('gear')==t/100 for q,r in rows)>=4 for t in range(101))
    # The sweep driver stores the *requested* slat extension for slides, even
    # if applyDeploy reset it. Preserve all its rows, then explicitly exercise
    # the two reachable independent trajectories (no residual slat slide).
    if k in ('ssj100','b77wsf'):
        assert m['meta']['slatCowlLock']
        states=list(rows)
        for i in range(101):
            t=i/100
            for channel,other,prefix in [('slats','fan_cowl','slat_'),('fan_cowl','slats','cowl_')]:
                q,r=next((q,r) for q,r in states if q.get(channel,0)==t and
                         (channel=='fan_cowl' or q.get(other,0)==0))
                rows.append(({channel:t},{j:v for j,v in r.items() if j.startswith(prefix)}))
    entries={'*':sum(m['parts'].values(),[])}
    entries.update({s['id']:s['e'] for s in m['surfaces']})
    def block(key,prefix):
        chunks=[e for e in entries[key] if e['name'].startswith(prefix)]
        vv=[];ff=[];names=[];offset=0;slides=[]
        for e in chunks:
            p=points(e)
            if 'slide' in e:slides.append((slice(offset,offset+len(p)),e.get('slideStart',0),e.get('slideEnd',1),np.array(e['slide'])))
            v=faces(e).astype(np.int32)
            names.extend([e['name']]*len(v))
            vv.append(p);ff.append(v+offset);offset+=len(p)
        assert vv,(key,prefix)
        return np.vstack(vv),np.vstack(ff).tolist(),names,slides
    data={}
    def compare(a,pa,b,pb):
        # Equal transforms in the four sweep permutations share a BVH test.
        def get(key,sel):
            if (key,sel) not in data:data[key,sel]=block(key,sel)
            return data[key,sel]
        av,af,an,sa=get(a,pa);bv,bf,bn,sb=get(b,pb)
        def posed(v,r,slides,t):
            if slides and r:
                v=v.copy()
                for sl,u,w,delta in slides:v[sl]+=delta*min(1,max(0,(t-u)/(w-u)))
            return v if not r else v@np.asarray(r[:12]).reshape(3,4)[:,:3]+r[12:]
        def bvh(v,f):return BVHTree.FromPolygons(v.tolist(),f,all_triangles=True)
        base=bvh(av,af) if a=='*' else None
        seen=set();hits={};ranges={}
        lmin,lmax=av.min(0),av.max(0)
        for q,row in rows:
            A=row.get(a,[]);B=row.get(b,[])
            if A is None or B is None:continue
            ta=q.get('slats',0) if sa and A else 0
            tb=q.get('slats',0) if sb and B else 0
            ident=tuple(A),tuple(B),ta,tb
            if ident in seen:continue
            seen.add(ident)
            l=posed(av,A,sa,ta);r=posed(bv,B,sb,tb)
            if A:lmin,lmax=l.min(0),l.max(0)
            if np.any(lmin>r.max(0)) or np.any(lmax<r.min(0)):continue
            overlap=(base if base is not None else bvh(l,af)).overlap(bvh(r,bf))
            if not overlap:continue
            for i,j in overlap:
                pair=an[i],bn[j]
                hits.setdefault(pair,set()).add(round(q.get('gear',q.get('main_cargo',0))*100))
                ranges.setdefault(pair,[]).append(l[af[i]])
        for pair,ts in hits.items():
            p=np.vstack(ranges[pair])
            print(k,a,b,pair,len(ts),min(ts),max(ts),'local',np.r_[p.min(0),p.max(0)].round(5).tolist(),flush=True)
        return len(hits)
    checks=[]
    if k=='ssj100':
        checks+=[('*','Pressure shell','wheel_N','Nose')]
        for x in 'LR':
            checks.extend([('*','Pressure shell','nose_aft_'+x,'End seal'),('*','Pressure shell','nose_fore_'+x,'')])
    if k in ('tu214','il963'):
        for x in 'LR':checks.append(('*','Pressure shell','nose_door_leg_'+x,''))
    if k=='il963':
        checks.extend([('*','Pressure shell','cargo_fwd','Door seal'),('*','Pressure shell','wheel_nose',''),('*','Pressure shell','steer_nose','')])
        for x in 'LR':
            checks.extend([('*','Belly fillet','wheel_'+x+'_'+end,x+' tyre') for end in ('front','aft')])
            checks.extend([('*','Belly fillet','bay_flank_'+x,'Cheek'),('*','Wing torsion box '+x,'spoiler_'+x+'_1','')])
    if k=='b77wsf':
        for part in ('Pressure shell','Portal jamb','Ceiling liner'):
            checks.append(('*',part,'main_hatch','Hinge barrel'))
    if k in ('ssj100','b77wsf'):
        for x,sg in [('L','-1'),('R','1')]:
            checks.append(('cowl_'+x+('_' if k=='b77wsf' else '')+sg,'','slat_'+x+'_0',''))
    hits=sum(compare(*c) for c in checks)
    print(k,'poses',len(rows),'checks',len(checks),'hit pairs',hits,flush=True)
    return hits

def main():
    args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else sys.argv[1:]
    keys=[k for k in args if k in IDS] or IDS
    WORK.mkdir(parents=True,exist_ok=True)
    if '--bvh' in args:
        results=[check(k) for k in keys]
        if any(results):raise RuntimeError('Review hits above')
    elif '--verify' in args:
        three=ROOT/'models_src/qa309/node_modules/three/build/three.js'
        subprocess.run(['node','tools/flight_poses.cjs',three,WORK/'poses',*keys,'--transport-sweep'],cwd=ROOT,check=True)
        subprocess.run(['D:/blender.exe','-b','-t','1','--factory-startup','--python-exit-code','1','-P',HERE,'--','--bvh',*keys],cwd=ROOT,check=True)
    else:
        for k in keys:write(k)

if __name__=='__main__':main()
