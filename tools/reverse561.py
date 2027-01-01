"""Fit existing reverser nodes, v561. Reproducible source is commit 59c57136.
Run with Blender in the repository root. Existing motion and UVs are retained.
"""
import json, sys, struct, shutil, math
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import bpy
import numpy as np
import refine_reversers557 as base
from refine_reversers557 import M, ROOT, Engine, geometry, STEEL, SATIN, BLACK
from portable559 import output
from check_reverse561 import check, W, IDS
TAG='RV561 '
base.TAG=TAG
ORIG=W/'original'
# Existing installations with illustrated internals from v557 and v558.
PRIOR=set('a318 a332 a333 belugaxl a338 a339 a332p2f a333p2f an148 an158 an178'.split())
EYES={'b731','b732'}
EARS={'an71','an72','an74'}
DOUGLAS=set('dc91 dc92 dc9 dc94 dc95 md81 md80 md83 md87 md88'.split())
EARLY=set('b701 b701b b702 b703 b707 b703c b704'.split())
TRI=set('b721 b721c b721qc b727 b722a b722f'.split())
FALCON=set('f2000lxs f900lx f6x f8x f10x'.split())
ALL=[k for k in IDS if k not in PRIOR]

def paths(k):
    return (Path(k+'.json'),Path('glb',k+'.glb'),Path('blender',k+'.blend'))

def snapshot(k):
    ORIG.mkdir(parents=True,exist_ok=True)
    for p in paths(k):
        if not (ORIG/p.name).exists():
            if json.loads((M/(k+'.json')).read_bytes())['meta'].get('rev561'):
                raise ValueError('Restore all three pre-561 originals before rebuilding '+k)
            shutil.copyfile(M/p,ORIG/p.name)

def ring(e):
    p=geometry([e])[0]
    a,b=p.reshape(2,-1,3).mean(1)
    return a,b,np.linalg.norm(p[0]-a)

def unit(v):
    return v/np.linalg.norm(v)

class Detail(Engine):
    def __init__(self,k):
        snapshot(k)
        self.k=self.key=k
        self.raw=(ORIG/(k+'.glb')).read_bytes()
        self.doc=json.loads(self.raw[20:20+struct.unpack_from('<I',self.raw,12)[0]])
        self.nodes={n['name']:n for n in self.doc['nodes']}
        self.m=json.loads((ORIG/(k+'.json')).read_bytes())
        self.old=[s for s in self.m['surfaces'] if s.get('channel')=='reverse']
        driver=next(s for s in self.old if s['angle'] and not s.get('parent'))
        self.scale=np.linalg.norm(self.nodes[driver['id']]['translation'])/np.linalg.norm(driver['pv'])
        assert 1<self.scale<6
        self.mount=None
        self.serial=0
        self.extra,self.remove,self.fixed,self.discard=[],[],[],[]
        self.fittings=[]
        self.finish='Reverser 561'
        self.m['meta']['rev561']=True

    def drop(self,s,prefix):
        old=s['e']
        s['e']=[e for e in old if not e['name'].startswith(prefix)]
        names=[self.doc['nodes'][i]['name'] for i in self.nodes[s['id']]['children']]
        remove=[n for n in names if n.removeprefix('Panel ').startswith(prefix)]
        assert len(remove)==len(old)-len(s['e'])>0,(self.k,s['id'],remove)
        self.discard+=remove

    def bush(self,g,center,axis,r,inside,h):
        # Bore includes a narrow bronze sleeve; no solid caps at the pivot.
        u=unit(np.cross(axis,[1.,0.,0.]))
        a=np.arange(32)*math.tau/32
        base=np.outer(np.cos(a),u)+np.outer(np.sin(a),np.cross(axis,u))
        mid=inside+.28*(r-inside)
        def turn(name,profile,c):
            self.skin(g,name,[center+axis*x+base*y for x,y in profile],c,True,True)
        turn('Eye bevel',[(-h*.87,r),(h*.87,r),(h,r*.95),(h,mid),(-h,mid),(-h,r*.95)],SATIN)
        turn('Bushing',[(-h*1.026,mid),(h*1.026,mid),(h*1.026,inside),(-h*1.026,inside)],[.38,.246,.121])

    def bearing(self,s,g):
        if self.k in EYES:
            if not s['id'].startswith(('drive_','idler_')):return
            for j in (0,3):
                ((a,b,r),(c,d,outer),(f,h,_))=map(ring,s['e'][j:j+3])
                t=unit(b-a)
                for lo,hi,ratio in ((c,d,.746),(f,h,.56)):
                    self.bush(g,(lo+hi)*.5,unit(hi-lo),outer,outer*ratio,np.linalg.norm(lo-hi)*.5)
                self.rod(g,'Rocker shank',a+.88*outer*t,b-.765*outer*t,r,STEEL,24)
            self.drop(s,('Forged link','Link eye'))
        else:
            for e in s['e']:
                if not e['name'].startswith('Bucket ear'): continue
                a,b,r=ring(e)
                self.bush(g,a,np.array([0.,0.,1.]),1.81*r,1.234*r,r*.92)
                self.rod(g,'Pivot web',a+unit(b-a)*r*1.47,b,r,STEEL,24)
            self.drop(s,'Bucket ear')

    def liner(self,s,g):
        """Use the real transverse stations of each door, including tapered and
        flattened lips. Fabrication thickness, seams and fasteners are illustrative."""
        key=self.k
        pv=np.array(s['pv'])
        p=geometry([s['e'][0]])[0]
        hot=[.133,.151,.165]
        titanium=[.33,.363,.375]
        edge=[.413,.448,.47]
        if key in DOUGLAS|TRI|EARLY|{'b717'}:
            n=37 if key in TRI else 31
            section=p.reshape((-1,2*n,3))
            outer,inner=section[:,:n],section[:,n:][:,::-1]
            if key in DOUGLAS:
                # Match the five existing longitudinal ties. The JT8D-200
                # series has a larger exit section, keep its own fore/aft rings.
                partitions,ends,band=6,(.061,.94),.022
            elif key in TRI:
                partitions,ends,band=5,(.088,.84),.037
            elif key in EARLY:
                # Aft core is a separate component on the fan variants.
                core=s['id'].startswith('clamshell')
                partitions,ends,band=(6 if core else 4),(.10,.81 if core else .88),.032
            else:
                partitions,ends,band=4,(.105,.86),.041
        elif key in FALCON:
            outer=p.reshape((-1,23,3))
            inner=geometry([s['e'][1]])[0].reshape(outer.shape)
            partitions,ends,band=(3 if len(outer)==27 else 5),(.118,.827),.024
        elif key=='concorde':
            a=np.linspace(.035,math.pi-.035,33)
            t=np.array([0,.05,.1,.78,.815,.85,.975,1])[:,None]
            h=np.array([0,.014,0,0,.012,0,0,.005])[:,None]
            side=np.sign(s['angle'])
            def shell(r):
                return pv+np.stack([-.795*t*np.sin(a),side*(.60+r)*np.sin(a),(.686+r)*np.cos(a)],axis=-1)/5.175
            # Feather the lining towards the meeting line at full deflection.
            outer,inner=shell(h),shell(np.interp(t,[0,.85,.975,1],[-.023,-.023,-.014,-.009]))
            assert max(min(np.linalg.norm(p-v,axis=1)) for v in outer.reshape(-1,3))<.00002
            partitions,ends,band=4,(.151,.866),.039
        else:
            # Rear target: front and middle frames, exhaust plane and rolled
            # trailing rim. Complete the missing return skin to its actual hem.
            front,mid,aft,hem=p.reshape((4,41,3))
            outer=np.array([front,mid,aft])
            inner=np.array([front,mid,hem])
            inner[:2]+=(hem-aft)*np.array([[.28,.85,.85],[.48,1.,1.]])[:,None,:]
            if key in ('g700','g800','global5500','global6500'):
                partitions,ends,band=5,(.104,.846),.031
            elif key in ('global7500','global8000'):
                partitions,ends,band=6,(.151,.853),.036
            elif key in ('g400','g500','g600','citationlong','cl3500'):
                partitions,ends,band=4,(.106,.817),.039
            elif key in ('c750','c750p'):
                partitions,ends,band=5,(.088,.78),.036
            else:
                partitions,ends,band=3,(.119,.847),.041
        # Parameterise by longitudinal distance, not index: some skins have
        # clustered stations at the folded edge.
        length=np.linalg.norm(np.diff(inner,axis=0),axis=2).mean(1)
        us=np.r_[0,np.cumsum(length)]/sum(length)
        vs=np.linspace(0.,1.,inner.shape[1])
        radius=np.linalg.norm(inner[0,len(vs)//2,1:]-pv[1:])
        outward=outer-inner
        outward[:,:,0]=0.
        outward/=np.linalg.norm(outward,axis=-1)[:,:,None]
        def at(layer,u,v):
            i=min(len(us)-2,max(0,us.searchsorted(u)-1))
            j=min(len(vs)-2,max(0,vs.searchsorted(v)-1))
            a=(u-us[i])/(us[i+1]-us[i])
            b=(v-vs[j])/(vs[j+1]-vs[j])
            r=layer[i,j:j+2]*(1-a)+layer[i+1,j:j+2]*a
            return r[0]*(1-b)+r[1]*b
        def panel(name,a,b,c,d,h,z,col,out=False):
            # Two skins + four closed, oriented rims. Use coincident stations
            # at all source vertices, avoiding a chord cutting across the door.
            def cross(vals,lo,hi):
                return np.r_[lo,vals[(vals>lo+.0001)&(vals<hi-.0001)],hi]
            x,y=cross(us,a,b),cross(vs,c,d)
            pts=np.array([at(outer if out else inner,u,v) for u in x for v in y])
            normal=np.array([at(outward,u,v) for u in x for v in y]) * radius * (1 if out else -1)
            low,high=pts+h*normal,pts+z*normal
            r,w=len(x),len(y)
            offset=len(pts)
            faces=[]
            for i in range(r-1):
                for j in range(w-1):
                    q=i*w+j
                    faces.extend([(q,q+1,q+w+1),(q,q+w+1,q+w)])
            faces.extend([(l+offset,n+offset,m+offset) for l,m,n in faces])
            loop=[*range(w-1),*range(w-1,offset-1,w),*range(offset-1,offset-w,-1),*range(offset-w,0,-w)]
            assert len(loop)==2*(r+w)-4
            for q,t in zip(loop,loop[1:]+loop[:1]):
                faces.extend([(t,q,q+offset),(t,q+offset,t+offset)])
            if np.dot(np.cross(low[1]-low[0],low[w]-low[0]),normal[0])>0:
                faces=[(i,k,j) for i,j,k in faces]
            self.mesh(g,name,np.vstack((low,high)),faces,col)
        if key=='concorde' or len(p)==164:
            # Form a return flange in the single-skin originals.
            rows=np.concatenate((outer[:1],inner,outer[-1:]),axis=0)
            if np.dot(np.cross(rows[1,1]-rows[1,0],rows[2,0]-rows[1,0]),outward[1,1])>0:
                rows=rows[:,::-1,:]
            self.skin(g,'Hot face and returns',rows,hot)
        start,end=ends
        cuts=np.linspace(.065,.935,partitions+1)
        if key in DOUGLAS:cuts[1:-1]=np.arange(1,6)/6
        for j,(a,b) in enumerate(zip(cuts,cuts[1:])):
            gap=.009 if key in DOUGLAS else .004
            panel('Thermal insert',start+band*.64,end-band*.64,a+gap,b-gap,-.001,.007,
                  [.179,.207,.221] if j%2 else [.162,.18,.193])
        for t in (start,end):
            panel('Inner flange',t-band*.5,t+band*.5,.06,.94,-.001,.017,titanium)
            for v in (cuts[:-1]+cuts[1:])*.5:
                u=at(inner,t,v)
                n=unit(at(outward,t,v))
                self.rod(g,'Flange fastener',u-n*radius*.015,u-n*radius*.025,.014*radius,SATIN,8,.011*radius)
        if key not in DOUGLAS:
            for a in cuts[1:-1]:
                panel('Longitudinal rib',start+band*.52,end-band*.52,a-.0036,a+.0036,-.001,.021,edge)
        if key!='concorde':
            panel('Outer rolled lip',.956,.976,.057,.943,-.001,.005,edge,True)
            panel('Joint line',.934,.946,.057,.943,-.001,.003,base.GREY,True)

    def build(self):
        self.scale,scale=1.,self.scale
        for s in self.old:
            if not s['angle']:continue
            g=[]
            if self.k in EARS|EYES:self.bearing(s,g)
            else:self.liner(s,g)
            if g:
                self.fittings.append((s['id'],s['pv'],g))
                s['e'].extend(g)
        self.scale=scale
        assert self.serial

    def run(self,export):
        self.build()
        hits=check(self.k,self.m)
        report={'key':self.k,'meshes':self.serial,'hits':hits,'export':False}
        if not hits and export:
            output(self,W)
            report['export']=True
        (W/(self.k+'-result.json')).write_text(json.dumps(report))
        print('CHECK',self.k,self.serial,len(hits),hits[:1],flush=True)

def main():
    args=sys.argv[sys.argv.index('--')+1:]
    for k in [arg for arg in args if not arg.startswith('--')] or ALL:
        assert k in ALL,k
        Detail(k).run('--export' in args)
if __name__=='__main__':main()
