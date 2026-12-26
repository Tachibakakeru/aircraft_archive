"""Blender background audit of v2 meshes. Report contact ranges, including
designed seams, for manual classification. Handles empty parents and slides."""
from pathlib import Path
import json, sys, re
import numpy as np
from collections import defaultdict
sys.path.insert(0,str(Path(__file__).resolve().parent))
from check_fleet44_motion import pose,tree,geometry
MODELS=["an225","belugaxl","l410ng","c172","c182","c182t","c206","c208","c208b","sr20","sr22","sr22t","da20","da40","kodiak900","bell412","rv10","rv14","slingtsi","velise","explorer","ventus3","arcus","as33me","ask21b","an70","an124","an148","an158","an178"]

def audit(k,steps):
    m=json.loads(Path(f'models/{k}.json').read_bytes())
    ss={s['id']:s for s in m['surfaces']}
    if k in ('an70','an124'):
        expected=sum(e.get('name','').startswith('Track sleeve') for s in ss.values()
                     if s['id'].startswith('sleeve_flap') for e in s['e'])
        for label in ('Bearing liner','Guide collar'):
            assert sum(e.get('name','').startswith(label) for e in m['parts']['wing'])==expected>0,(k,label)
    if k in ('ventus3','as33me'):
        assert sum(e.get('name','').startswith('Bay seal') for e in m['parts']['gear'])==6,k
    if k=='an225':
        covers=[s for s in ss.values() if s['channel']=='fan_cowl']
        assert len(covers)==12 and all(any(e['name']=='Cowl frame zinc' for e in s['e']) for s in covers)
    buckets=defaultdict(list)
    metrics=defaultdict(set)
    for pid,l in m['parts'].items():
        for e in l:
            label=e.get('name','')
            if label.startswith('Bay seal'):
                buckets[('', 'seal')].append(e)
                continue
            is_freight=pid=='fuselage' and re.match('Hold (floor|light|liner|deck|back)|Cargo (deck|rib|sidewall)|Cabin floor|Freight floor|Luggage liner|Floor (channel|roller|runner)|Restraint bar|Quilted liner',label)
            buckets[('', 'interior' if is_freight else pid)].append(e)
    for key,s in ss.items():
        pid=s['part']
        for e in s['e']:
            name=e.get('name','?')
            group=pid
            if name.startswith(('Hinge sleeve','Door lug')) and key.startswith('wheel_bay'):
                group='hinge'
            if k=='an225':
                if re.search('Br[0-9]F|Track fore',name):group='fore'
                elif re.search('Br[0-9]R|Track aft',name):group='aft'
                elif 'Door' in name or 'Leg shutter' in name:group='door'
                elif 'Tyre' in name:group='tyre'
                elif name.startswith('Powerplant'):group='machinery'
                elif name.startswith('Strut '):group='strut'
                elif re.search('Ramp|Deck|Hold|Hoist',name):group='freight'
            buckets[(key,group)].append(e)
    def classify(key,part):
        if part in ('fore','aft','machinery','strut','door','tyre','freight','hinge'):return part
        ch=ss[key]['channel'] if key else ''
        if key.startswith('kneel-') and ch=='loading':return part
        if ch=='wheels':return 'tyre'
        if ch=='gear' and re.search('door|leaf|cover|blister|wheel_bay|insert_|cuff_',key,re.I):return 'door'
        return ch or part
    class Item:
        def __init__(self,key,part,entries):
            self.key=key
            self.kind=classify(key,part)
            self.v,self.f=geometry(entries)
            self.names=np.repeat([e.get('name','?').split('.')[0] for e in entries],[len(geometry([e])[1]) for e in entries])
            self.slides=[]
            start=0
            for e in entries:
                end=start+len(geometry([e])[0])
                if 'slide' in e:self.slides.append((slice(start,end),np.array(e['slide']),e.get('slideStart',0),e.get('slideEnd',1)))
                start=end
            self.cache=None
        def at(self,t,q):
            if self.cache and self.cache[0]==t:return self.cache[1]
            v=self.v
            if self.key:
                a=pose(ss,self.key,q)
                if self.slides:
                    v=v.copy()
                    for sl,d,u,w in self.slides:v[sl]+=d*np.clip((q.get(ss[self.key]['channel'],0)-u)/(w-u),0,1)
                v=v@a[:3,:3].T+a[:3,3]
            b=[v.min(0),v.max(0),None,v]
            self.cache=t,b
            return b
    items=[Item(i,p,l) for (i,p),l in buckets.items() if l]
    issues={}
    def sweep(channel,aa,bb,other=None,level=0):
        A=[o for o in items if o.kind in aa.split()]
        B=[o for o in items if o.kind in bb.split()]
        if not A or not B:return
        tag=f'{channel}+{other}={level:g}' if other else channel
        metrics[tag].update(o.key for o in A)
        def follows(o):
            key=o.key
            while key:
                if ss[key]['channel']==channel:return True
                key=ss[key].get('parent')
        fixed={o for o in B if not follows(o)}
        samples=min(steps,20) if other else steps
        for i in range(-samples if channel == 'steer' else 0, samples+1):
            q={channel:i/samples}
            if other:q[other]=level
            for o in A:
                x=o.at((tag,i),q)
                for b in B:
                    if o is b:continue
                    y=b.at((other,level) if b in fixed else (tag,i),q)
                    if (x[0]>y[1]).any() or (y[0]>x[1]).any():continue
                    if x[2] is None:x[2]=tree(x[3],o.f)
                    if y[2] is None:y[2]=tree(y[3],b.f)
                    for u,v in x[2].overlap(y[2]):
                        pair=tag+' '+o.key+'/'+o.names[u]+' -- '+b.key+'/'+b.names[v]
                        r=issues.setdefault(pair,[i,i,0])
                        r[1]=i;r[2]+=1
    sweep('flaps','flaps','fore aft wing')
    sweep('flaps','aft','fore')
    sweep('gear','hinge','seal')
    for other in ('spoilers','ailerons'):
        for level in ((0,.25,.5,.75,1) if other=='spoilers' else (-1,-.5,0,.5,1)):
            sweep('flaps','flaps aft',other,other,level)
    for ch in ('engine_access','fan_cowl'):sweep(ch,ch,'engine machinery')
    if any(s['channel']=='gear' for s in ss.values()):sweep('gear','tyre strut','door')
    for ch in ('cargo_fwd','cargo_aft','nose_hatch','bulk_door','loading','cabin_doors'):
        sweep(ch,ch,'interior')
    if any(s['channel']=='steer' for s in ss.values()):
        sweep('steer','tyre steer strut','door')
    if k=='an225':
        sweep('steer','strut','fuselage')
        for tag,key in [('L','gear-71'),('R','gear-78')]:
            assert any(e['name'].startswith('Strut fixed '+tag) for e in ss[key]['e']),key
        sweep('gear','tyre strut','freight loading fuselage')
        sweep('loading','tyre strut','loading fuselage')
        sweep('loading','freight','loading door tyre strut')
        sweep('loading','tyre strut','door')
        sweep('flaps','flaps','flaps')
    if not any(s['channel']=='gear' for s in ss.values()):
        for obj in items:
            if obj.kind!='tyre':continue
            ix=np.array([bool(re.search('tyre|tire',n,re.I)) for n in obj.names])
            if ix.any():
                obj.f=obj.f[ix]
                obj.names=obj.names[ix]
        sweep('steer','tyre','gear steer')
    print(k, {a:len(b) for a,b in metrics.items()},len(issues),flush=True)
    return dict(steps=steps,combinedSteps=min(steps,20),checks={a:len(b) for a,b in metrics.items()},contacts=issues)

def joint_contact(model,pair):
    """Match only the nested guide/link surfaces. Never exempt flap skins."""
    channel,parts=pair.split(' ',1)
    if model=='velise' and channel.startswith('flaps+ailerons='):
        # The flap input rotates the axle; the matching flaperon is mounted
        # on that axle and applies differential roll relative to it.
        return any(parts==f'flap_{side}/Flaperon axle -- aileron_{side}/Flaperon' for side in 'LR')
    if channel!='flaps':return False
    a,b=(x.split('/',1)[1] for x in parts.split(' -- '))
    if model=='an225':
        return a in ('Track guide chrome','Track guide alloy') and b in ('Track fore grey','Track aft ivory','Track aft zinc')
    if model in ('an148','an158','an178'):
        return (a,b)==('Fairing pin','Fairing rod')
    if model=='belugaxl':
        return a=='Flap carriage rail' and b in ('Sleeve collar','Carriage sleeve')
    return False


if __name__=='__main__':
    folder,count,*ids=sys.argv[sys.argv.index('--')+1:]
    Path(folder).mkdir(exist_ok=True,parents=True)
    failures={}
    if int(count)<1:raise ValueError('Expected at least one interval')
    for k in ids or MODELS:
        report=audit(k,int(count))
        Path(folder,k+'.audit').write_text(json.dumps(report,indent=1))
        bad=[pair for pair in report['contacts'] if not joint_contact(k,pair)]
        if bad:failures[k]=bad
    if failures:raise AssertionError(failures)
