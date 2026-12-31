"""Batch refinements based on d78b0d63. Run from Blender with -- [--export] ids.
+X nose, +Y up, +Z starboard. Dimensions of internal fittings illustrative.
"""
import sys, json, math, shutil, struct
from pathlib import Path
from math import pi, radians as rad
sys.path.insert(0,str(Path(__file__).resolve().parent))
import refine_reversers557 as base
from refine_reversers557 import (M,ROOT,geometry,Engine,vec,np,X,
    STEEL,BLACK,GREY,WHITE,SATIN,scan)
W=ROOT/'models_src/reverse559'
ORIG=W/'original'
KEYS={'a321':'a321_gear','a319n':'a319neo','a320n':'a320neo','a321n':'a321neo'}
TAG='RV559 '
base.TAG=TAG
PALE=[.655,.716,.77]
TAY={'f70','f100'}
AE={'erj135','erj140','erj145'}
DOORS=TAY|AE
def asset(k):
    key=KEYS.get(k,k)
    for folder,name in [('',k+'.json'),('blender',key+'.blend'),('glb',key+'.glb')]:
        p=ORIG/name
        if not p.exists():
            shutil.copyfile(M/folder/name,p)
    return key

def scene_glb(k):
    raw=(ORIG/(KEYS.get(k,k)+'.glb')).read_bytes()
    d=json.loads(raw[20:20+struct.unpack_from('<I',raw,12)[0]])
    return raw,d

class Batch(Engine):
    def __init__(self,k):
        self.key=asset(k)
        m=json.loads((ORIG/(k+'.json')).read_bytes())
        assert not m['meta'].get('rev559')
        self.raw,self.doc=scene_glb(k)
        nodes={n['name']:n for n in self.doc['nodes']}
        eps=[s for s in m['surfaces'] if s.get('rpm') and s['id'] in nodes]
        self.mount={'an124':'Loading attitude','an225':'kneel-engine'}.get(k)
        self.offset=np.array(nodes[self.mount]['translation'] if self.mount else [0.,0.,0.])
        lens=[np.linalg.norm(np.array(nodes[s['id']].get('translation',[0,0,0]))+self.offset)/np.linalg.norm(s['pv'])
              for s in eps if np.linalg.norm(s['pv'])>.1]
        self.scale=round(float(np.median(lens))*12,3)/12
        assert 1<self.scale<8,(k,self.scale)
        self.k,self.m=k,m
        self.profile_caps=True
        self.fixed=next(s['e'] for s in m['surfaces']if s['id']=='kneel-engine') if k=='an225' else m['parts']['engine']
        self.serial=0
        self.remove=[]
        self.rev=[]
        self.extra=[]
        self.old=[s for s in m['surfaces'] if s.get('channel')=='reverse']
        self.fans={s['id']:np.array(s['pv'])*self.scale for s in eps}
        self.prefix='Panel ' if ('Panel '+self.old[0]['e'][0]['name']) in nodes else ''
        self.discard=[s['id']for s in self.old]
        self.remove.extend(e['name'] for s in self.old for e in s['e'])
        m['surfaces']=[s for s in m['surfaces']if s not in self.old]
        m['meta']['rev559']=True

    def point(self,s):
        center=geometry(s['e'])[0].mean(axis=0)*self.scale
        return min(self.fans.values(),key=lambda v:np.linalg.norm(center-v))

    def setback(self,s):
        return np.array(s.get('travel') or next(e['slide']for e in s['e']if e.get('slide')))*self.scale

    def label(self,zh,en,ja):
        next(c for c in self.m['controls'] if c['id']=='reverse')['label']=dict(zh=zh,en=en,ja=ja)

    def build(self):
        if self.mount:
            from cascade559 import d18
            self.discard.clear()
            self.remove.clear()
            self.rev=self.old
            self.m['surfaces'].extend(self.old)
            d18(self)
        elif self.k in DOORS:self.clamshell()
        elif self.k in ('praetor500e','praetor600e'):
            from cascade559 import praetor
            praetor(self)
        else:
            from cascade559 import adapt
            adapt(self)
        self.m['surfaces'].extend(self.extra)
        if self.k=='an225':
            for s in self.extra:s['parent']=self.mount

    def clamshell(self):
        # Mixed-flow turbofans. Keep the outer fan cowls and replace the
        # complete aft end including the former donor's separate core plug.
        tay=self.k in TAY
        self.label('上下反推門','Upper and lower reverser doors','上下の逆噴射ドア')
        H=self.fixed
        self.cut(('Reverser spine','Reverser cascade','Core and exhaust','Exhaust cone','Engine pylon aft'))
        for s in self.old:
            side=s['id'][-1]
            o=self.point(s)
            verts=geometry(s['e'])[0]*self.scale-o
            R=np.linalg.norm(verts[:,1:],axis=1).max()
            start=-verts[:,0].max()
            # Tay has a relatively long plain middle cowl. On the AE3007
            # the doors occupy more of the convergent tail.
            hinge=start+(1.97 if tay else 1.94)*R
            span=(.81 if tay else 1.012)*R
            lip=hinge-span
            radius=(.743 if tay else .681)*R
            lean=(.124 if tay else .045)*(1 if side=='L' else -1)
            up=vec(lean)
            T=np.cross(X,up)
            def ring(name,profile,col):
                self.sector(H,name,o,profile,col,n=80)
            ring('Mixed barrel',[(start,R),(start+.17*R,R*.994),
                  (lip-.27*R,.946*R),(lip-.028*R,.899*R),(lip-.023*R,.861*R)],WHITE)
            ring('Nozzle seal',[(lip-.022*R,.861*R),(lip-.022*R,.894*R),
                 (lip-.012*R,.891*R),(lip-.011*R,.849*R)],STEEL)
            ring('Mixer liner',[(lip-.015*R,.854*R),(lip-.18*R,.79*R),(start-.11*R,.74*R),
                (start-.20*R,.42*R),(start-.21*R,.003*R)],BLACK)
            ring('Mixer cone',[(start-.2*R,.36*R),(start,.32*R),
                (start+.37*R,.125*R),(start+.44*R,.006*R)],STEEL)
            for j in range(12 if tay else 10):
                t=2*pi*j/(12 if tay else 10)
                self.sector(H,'Mixing lobe',o,[(start-.15*R,.54*R),(start+.22*R,.50*R),
                        (start+.22*R,.548*R),(start-.15*R,.665*R)],GREY,t-.13,t+.13,6,True)
            # Attach the inboard pylon to the stationary barrel ahead of both
            # door roots. A tail-mounted pylon must not run through the buckets.
            inboard=-np.sign(o[2])
            rows=[]
            for u in np.linspace(0,1,11):
                lead=start+(.066 if tay else .035-u*.27)*R
                chord=lip-.045*R-lead+.29*R*u
                h=R*(.085+.045*u)
                rows.append([o-X*(lead+chord*(1-math.cos(t))*.5)+
                    vec(0)*(h*math.sin(t))+vec(pi/2)*inboard*((.85*R)*(1-u)+abs(o[2])*.68*u)
                    for t in np.arange(24)*pi/12])
            self.skin(H,'Inner pylon',rows,WHITE,True,False,True)
            for j in (-1,1):
                A=j*T
                d=lean+j*pi/2
                self.sector(H,'Hinge beam',o,[(lip-.12*R,.901*R),(hinge,.693*R),
                     (hinge+.028*R,.738*R),(lip,.905*R)],PALE,d-.046,d+.046,5,True)
                self.rod(H,'Side spindle',o-hinge*X+A*.69*R,o-hinge*X+A*.777*R,.035*R,STEEL)
                self.rod(H,'End plug',o-hinge*X+A*.774*R,o-hinge*X+A*.790*R,.028*R,SATIN)
                for sign in (-1,1):
                    center=o-hinge*X+A*.766*R+up*sign*.051*R
                    self.rod(H,'Journal',center-.029*R*A,center+.016*R*A,.023*R,BLACK)
            for sign in (-1,1):
                name='bucket_'+side+('_upper' if sign==1 else '_lower')
                p=o-hinge*X+up*sign*.051*R
                G=self.joint(name,p,T,sign*rad(86 if tay else 85))
                a=lean+(0 if sign==1 else pi)
                cut=1.432 if tay else 1.410
                # Raised edges, liner and exterior form one connected section.
                e=hinge+.032*R
                profile=[(lip,.899*R),(lip+span*.36,.865*R),(hinge-.19*R,radius+.061*R),
                         (e,radius),(e,radius-.027*R),(hinge-.19*R,radius+.031*R),
                         (lip+span*.36,.833*R),(lip,.86*R)]
                self.sector(G,'Tay clam' if tay else 'AE3007 door',o,profile,WHITE,a-cut,a+cut,42,True)
                self.sector(G,'Bucket liner',o,[(lip+.01*R,.856*R),(lip+span*.36,.825*R),
                     (hinge-.19*R,radius+.024*R),(e-.006*R,radius-.034*R)],GREY,a-cut+.013,a+cut-.013,40)
                for t in np.linspace(a-cut+.125,a+cut-.125,7):
                    self.sector(G,'Liner batten',o,[(lip+.017*R,.856*R),(lip+span*.36,.816*R),
                         (hinge-.19*R,radius+.014*R),(hinge-.05*R,radius-.02*R)],STEEL,t-.009,t+.009,3)
                self.sector(G,'Exit rim',o,[(e-.06*R,radius+.021*R),(e,radius+.004*R),
                      (e+.004*R,radius-.03*R)],SATIN,a-cut,a+cut,40)
                for j in (-1,1):
                    A=j*T
                    pt=p+A*.797*R
                    self.rod(G,'Pivot pin',pt-.014*R*A,pt+.005*R*A,.013*R,STEEL)
                    self.rod(G,'Bucket lug',pt,pt+.021*R*A,.034*R,SATIN)
                    self.rod(G,'Door cheek',pt+.016*R*A,p+X*.243*R+up*sign*.095*R+
                         A*(radius+.09*R),.013*R,STEEL,14,.037*R)
                    self.rod(G,'Link pin',p+.20*R*X+up*sign*.102*R+A*(radius+.04*R),
                             p+.20*R*X+up*sign*.102*R+A*(radius+.102*R),.023*R,SATIN)

def install(k):
    """Only replace this batch's three assets if the source is unchanged."""
    key=KEYS.get(k,k)
    paths=[Path(k+'.json'),Path('blender')/(key+'.blend'),Path('glb')/(key+'.glb')]
    assert json.loads((W/paths[0]).read_bytes())['meta'].get('rev559')
    for name in paths:
        if (M/name).read_bytes() not in ((ORIG/name.name).read_bytes(),(W/name).read_bytes()):
            raise RuntimeError(f'{name} changed since the snapshot, refusing to overwrite it')
    for name in paths:
        temp=W/(k+'.swap')
        shutil.copyfile(W/name,temp)
        temp.replace(M/name)

def main(keys):
    if '--install' in keys and ('--export' not in keys or '--quick' in keys or '--clearance' in keys):
        raise ValueError('--install requires a full --export')
    ORIG.mkdir(exist_ok=True,parents=True)
    for k in keys:
        if k.startswith('--'):continue
        if not k.isalnum():raise ValueError(k)
        print('START',k,flush=True)
        if '--clearance' in keys:
            base.W=W
            base.clearance(k)
            continue
        e=Batch(k)
        e.build()
        hits=scan(e,10 if '--quick' in keys else 100)
        if hits:raise AssertionError((k, "reverser interference", len(hits)))
        if '--export' in keys:
            from portable559 import output
            output(e,W)
            if '--install' in keys:install(k)
if __name__=='__main__':main(sys.argv[sys.argv.index('--')+1:])
