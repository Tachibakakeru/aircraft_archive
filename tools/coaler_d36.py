"""D-36-2A installation on the production, long-span An-72.
Air intake, round-to-flat outlet and upward bucket derived from photographs.
Stations, linkages and blade count are visual estimates. See Blender README.
"""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from airframe_parts import *
from coaler_gear import X,P,L,QA,SIDES,XAX,YAX,ZAX
from build_an8 import rail, ease
from transport_parts import animate
def blend(a,b,t):return a+(b-a)*t
OUT=QA/'jet'
INTAKE=5.426
# Scaled from Antonov's head-on view and UR-74010 underside
# photograph. Keep the saddle clear of the inboard wing join.
LATERAL=2.490
HEIGHT=4.385
FAN=1.63
FAN_RADIUS=.6665
COUNT=32
OPEN=1.16
END=3.27
THETA=.155
LIMIT=2.454
LABELS=dict(reverse=('上翻式反推','Upper bucket reversers','上開き逆噴射装置'),
            fan_cowl=('風扇整流罩','Fan cowls','ファンカウル'))
# x is distance aft of lip, using the engine centreline as datum.
# Semi-width, crown and keel offsets. The aft section rides above the
# suction side of the upper surface blowing installation.
BODY=[(.203,.914,.906,-.943),(.51,.965,.952,-1.004),(.96,.991,.983,-1.035),
      (OPEN,1.,.994,-1.043),(1.865,1.021,1.016,-1.045),(2.68,1.017,1.013,-1.025),
      (END,.998,.982,-.982),(3.785,.953,.923,-.811),(4.182,.908,.89,-.565),
      (4.648,.877,.855,-.316)]
class Jet:
    rotor_prefix='d36'
    engine_name='D36'
    def __init__(self,j,tag):
        self.j,self.tag=j,tag
        self.y=LATERAL*j
    def p(self,x,y=0,h=0):
        return P(INTAKE+x,self.y+y,HEIGHT+h)
    def polar(self,x,r,t):
        return self.p(x,r*sin(t),r*cos(t))
    def surface(self,x,t,dz=0):
        width,top,bottom=c.profile(BODY,x)
        return self.p(x,(width+dz)*sin(t),.5*(top+bottom)+(.5*(top-bottom)+dz)*cos(t))
    def lathe(self,name,profile,m,key=None,n=72):
        strip(name,[[self.polar(x,r,t) for t in span(0,tau,n)[:-1]] for x,r in profile],m,'engine',key,True)
    def wrap(self,name,s0,s1,left,right,material='white',key=None,offset=0,ns=18,nt=44):
        strip(name,[[self.surface(x,t,offset) for t in span(left,right,nt)] for x in span(s0,s1,ns)],
              material,'engine',key)
    def fan(self):
        k=self.rotor_prefix+'_'+self.tag
        c.rotor(k,self.p(FAN),131)
        self.lathe(self.engine_name+' dome',[(FAN-.356+.344*(1-cos(v)),.185*sin(v)) for v in
            span(.007,pi*.5,18)]+[(FAN+.041,.191)],'steel',k)
        self.lathe('Spinner band',[(FAN-.045,.185),(FAN-.032,.186)],'alloy',k)
        self.lathe('Fan hub',[(FAN+.035,.189),(FAN+.063,.202),(FAN+.191,.231),
              (FAN+.218,.218),(FAN+.219,.003)],'blade',k)
        for a in span(0,tau,12)[:-1]:
            rod('Dome screw',self.polar(FAN-.016,.181,a),self.polar(FAN-.016,.189,a),.004,'graphite','engine',k,8)
        step=tau/COUNT
        def blade(i,r,t,back):
            radius=.187+(FAN_RADIUS-.187)*r
            turn=.111*r*r+(.67-.136*r)*t+.094*sin(pi*t)
            axial=.052-.09*r+.021*r*r+(.13+.048*r)*t-.011*sin(pi*t)
            return self.polar(FAN+axial+back*(.0014+.008*sin(pi*t)),radius,(i+turn)*step)
        for name,mat,u,v,n in [(self.engine_name+' vane','blade',.069,1,8),('Fan leading edge','steel',0,.069,2)]:
            vs,fs=[],[]
            for i in range(COUNT):
                first=len(vs)
                for r in span(0,1,12):
                    for sign in (0,1):
                        vs.extend(blade(i,r,t,sign) for t in span(u,v,n)[::1-2*sign])
                fs.extend(tuple(first+j for j in f) for f in grid_faces(13,2*(n+1)))
            mesh(name,vs,fs,mat,'engine',k)
        self.lathe('Part span shroud',[(FAN+.043,.489),(FAN+.081,.489),(FAN+.081,.494),
                   (FAN+.043,.494),(FAN+.043,.489)],'steel',k)
        # Fixed bypass straightener. Thin blades in a single mesh behind
        # the free fan, with a separate central stream and dark flow path.
        vs,fs=[],[]
        for theta in span(0,tau,49)[:-1]:
            first=len(vs)
            for r in (.226,.675):
                vs+=[self.polar(FAN+x,r,theta+twist+.12*r) for x,twist in
                      ((.265,.084),(.343,.013),(.392,0),(.392,.008),(.343,.023),(.269,.092))]
            fs.extend(tuple(first+j for j in f) for f in grid_faces(2,6))
        mesh('Bypass straightener',vs,fs,'graphite','engine')
        self.lathe('Fan stator hub',[(1.886,.004),(1.886,.232),(2.178,.319),(2.797,.397),(3.12,.367)],'dusk')
        self.lathe('Bypass shadow',[(2.048,.003),(2.056,.686)],'dark')
    def intake(self):
        # Roll the metallic lip continuously into the inlet duct.
        self.lathe('Inlet lip',[(.304,.748),(.179,.763),(.09,.778),(.043,.79),(.009,.811),
            (0,.827),(.004,.844),(.016,.862),(.042,.879),(.099,.896),(.203,.914)],'chrome',n=96)
        strip('Lip transition',[[self.polar(.203,.914,t),self.surface(.249,t)] for t in span(0,tau,96)[:-1]],
                  'chrome','engine',None,True)
        self.wrap('Collector',.248,OPEN-.011,0,tau,nt=96)
        self.lathe('Inner diffuser',[(.304,.748),(.622,.716),(.955,.694),(1.242,.684),
            (1.532,.676),(1.921,.676),(2.47,.678),(3.256,.658)],'dusk',n=96)
        for u,r in ((.445,.733),(.642,.715),(.933,.696),(1.216,.685),(1.468,.678)):
            self.lathe('Liner seam',[(u,r-.002),(u+.008,r-.002)],'graphite')
        for t in span(0,tau,16)[:-1]:
            strip('Duct joint',[[self.polar(u,r,t+b) for b in (-.003,.003)]
                  for u,r in ((.305,.746),(.622,.714),(.955,.692),(1.242,.682),(1.532,.674))],
                  'graphite','engine')
        for x in (.261,.406,.975,OPEN-.023):
            self.wrap('Inlet seam',x,x+.007,0,tau,'steel',offset=.002,ns=1,nt=96)
    def accessories(self):
        # The high point of the case is inside the cowl and still visible
        # when either leaf is raised. Bolt rings and pipes are fixed.
        self.lathe('Fan shell',[(1.142,.699),(1.38,.74),(1.95,.735),(2.44,.719),
             (2.962,.731),(3.3,.708)],'steel')
        for x in (OPEN-.013,END+.012):
            strip('Fire ring',[[self.surface(x,t),self.polar(x,.674,t)] for t in span(0,tau,84)[:-1]],
                  'graphite','engine',None,True)
        for u in (1.269,1.447,1.812,1.963,2.498,2.806,3.146):
            self.lathe('Engine case joint',[(u-.026,.716),(u-.021,.754),(u+.007,.76),(u+.011,.724)],'chrome')
        for t in span(0,tau,24)[:-1]:
            rod('Casing bolt',self.polar(1.943,.748,t),self.polar(1.981,.748,t),.007,'graphite','engine',n=8)
        for side in (-1,1):
            for i in range(4):
                t=side*(.431+i*.041)
                rail('Upper harness',[self.polar(x,h,t+side*dt) for x,h,dt in
                    ((1.22,.732,0),(1.26,.792,0),(1.88,.785,.012),(2.1,.811,.259),
                    (2.55,.794,.273),(2.74,.798,.448),(2.879,.728,.467))],
                     (.012,.008,.011,.009)[i],('alloy','chrome','blade','alloy')[i],'engine')
            for u,t,r in [(2.233,1.058,.076),(2.586,1.618,.119),(1.874,2.24,.103)]:
                for x0,x1,f,m in ((-.224,.216,1,'dusk'),(-.226,-.199,1.057,'chrome'),
                              (-.006,.021,1.026,'steel'),(.197,.216,1.066,'chrome'),(.213,.233,.71,'graphite')):
                    rod('Accessory drive',self.polar(u+x0,.796,side*t),self.polar(u+x1,.796,side*t),r*f,m,'engine',n=24)
                rod('Coupling',self.polar(u+.198,.796,side*t),self.polar(u+.283,.796,side*t),.023,'red','engine')
                rail('Return line',[self.polar(u+dx,h,side*(t+dt)) for dx,h,dt in
                     ((.28,.796,0),(.314,.808,0),(.315,.834,.164),(.18,.849,.194),(.161,.745,.194))],
                     .011,'chrome','engine')
            for q in (1.56,2.984):
                for n in (0,1):
                    rail('Case pipe',[self.polar(q+.029*n,.815,side*t) for t in span(.325,2.872,33)],
                          .01,'chrome' if n else 'graphite','engine')
                for t in (.334,1.18,1.905,2.868):
                    rod('Pipe clip',self.polar(q+.015,.73,t*side),self.polar(q+.015,.833,t*side),.023,
                        'alloy','engine')
    def cowls(self):
        self.wrap('Crown',OPEN-.011,END+.01,-THETA+.011,THETA-.011,nt=15)
        self.wrap('Keel',OPEN-.011,END+.01,LIMIT+.012,tau-LIMIT-.012,nt=32)
        for side in (-1,1):
            tag='in' if self.j*side<0 else 'out'
            k='bonnet_'+self.tag+'_'+tag
            a,b=[self.surface(x,side*(THETA-.003),.059) for x in (OPEN,END)]
            joint(k,a,a-b,side*rad(54 if tag=='in' else 64),'fan_cowl','engine')
            def uv(x,t,dz=0):return self.surface(x,t*side,dz)
            # Two complete return lips, thin inner skin and ribs on each
            # maintenance door. No second painted skin underneath.
            for m,u in [('white',0),('control',-.024)]:
                self.wrap('Clamshell',OPEN,END,side*THETA,side*LIMIT,m,k,u,18,54)
            for s in (OPEN,END):
                strip('Bonnet edge',[[uv(s,t,u) for u in (-.024,0)] for t in span(THETA,LIMIT,54)],'steel','engine',k)
            for t in (THETA,LIMIT):
                strip('Longeron',[[uv(x,t,u) for u in (-.024,0)] for x in span(OPEN,END,18)],'dusk','engine',k)
            for r in (.119,.508,.865):
                u=blend(OPEN,END,r)
                strip('Cowling stiffener',[[uv(u+x,t,h) for x,h in
                    ((-.025,-.023),(-.015,-.048),(.015,-.048),(.025,-.023))]
                     for t in span(.236,LIMIT-.066,32)],'alloy','engine',k)
                pin=blend(a,b,r)
                rod('Cowl journal',pin-Vector(XAX)*.077,pin+Vector(XAX)*.077,.018,'steel','engine')
                rod('Journal post',pin,uv(u,.089,0),.013,'steel','engine')
                rod('Cowl ear',pin,uv(u,THETA+.047,-.021),.011,'steel','engine',k)
                strip('Latch plate',[[uv(u+v,t,.0025) for t in span(LIMIT-.094,LIMIT-.017,6)]
                    for v in (-.051,.051)],'steel','engine',k)
                strip('Latch lever',[[uv(u+v,t,.005) for t in span(LIMIT-.082,LIMIT-.029,3)]
                    for v in (-.017,.017)],'dark','engine',k)
            for u in (1.68,2.82):
                self.wrap('Cowl panel seam',u,u+.005,.203*side,(LIMIT-.032)*side,'alloy',k,.002,1,54)
    def outlet(self):
        # A round bypass duct transitions to a wide arch over the wing.
        # Flat duct floor remains in place beneath the moving upper bucket.
        self.wrap('Nacelle transition',END+.012,4.648,0,tau,nt=88)
        rim=4.648
        half=.923
        def exit(t,inner):
            return self.p(rim,half*sin(t)*(1-.046*inner),
                        -.246+max(cos(t),0)*(.995-.04*inner))
        def outlet(t,f):
            # Blend circular section into rounded D section (angle on top
            # half runs to ±pi/2 at the horizontal tangent).
            if abs(t)<=pi/2:
                q=exit(t,1)
            else:q=self.p(rim,half*.954*sin(t),-.246-.008*cos(t))
            return self.polar(END+.01,.647,t).lerp(q,f)
        strip('Exhaust liner',[[outlet(t,u) for t in span(-pi,pi,96)[:-1]] for u in span(0,1,18)],'graphite','engine',None,True)
        strip('Nozzle transition',[[self.surface(rim,t),outlet(t,1)] for t in span(-pi,pi,96)[:-1]],
              'steel','engine',None,True)
        # Exhaust plug and tailpipe inside the dark cavity.
        self.lathe('Core nozzle',[(3.062,.367),(3.461,.34),(3.874,.236),(3.877,.222),(3.453,.209)],'steel')
        self.lathe('Exhaust plug',[(3.372,.002),(3.395,.164),(3.653,.151),(3.932,.085),
                (4.068,.008)],'graphite')
        self.lathe('Exhaust shadow',[(3.29,.003),(3.301,.686)],'dark')
        def deck(x,y):
            return self.p(x,y,-.246-.062*(x-rim))
        strip('Exhaust plate',[[deck(x,v) for v in (-.952,.952)] for x in span(rim,6.27,8)],
              'dusk','engine')
        # Blend the plate into the local wing contour. Includes a spanwise
        # reinforced lip and the two stationary cheek pieces for the hinge.
        from coaler_wing import skin
        for side in (-1,1):
            strip('Wing saddle',[[self.surface(x,side*t),skin(self.j,abs(self.surface(x,side*t).y),INTAKE+x)]
                for x,t in [(3.385,2.469),(3.691,2.181),(4.112,1.961),(4.648,1.898)]],'control','engine')
            strip('Bed rail',[[deck(x,.951*side),
                    skin(self.j,abs(self.y+side*.951),INTAKE+x)] for x in span(rim,6.27,14)],'steel','engine')
        for x in (4.776,5.33,5.981,6.181):
            strip('Heat shield joint',[[deck(x+h,v)+Vector((0,0,.003)) for v in (-.951,.951)]
                for h in (-.005,.005)],'steel','engine')
        strip('Exhaust lip',[[deck(6.27,y),
            skin(self.j,abs(self.y+y),INTAKE+6.589)] for y in span(-.952,.952,28)],'steel','engine')
        self.bucket(rim)

    def bucket(self,rim):
        # Unlike an underwing sleeve, the entire bucket tips up. The
        # curved trailing lip swings back toward the hot plate when deployed.
        k='bucket_'+self.tag
        x0=5.975
        h0=-.193
        joint(k,self.p(x0,0,h0),YAX,-rad(77),'reverse','engine')
        def hood(f,t,d=0):
            s=cos(t)
            x=blend(rim+.022,5.864+.266*s,f)
            z=blend(-.188,-.22,f)+s*(blend(1.04,.877,f)+.038*sin(pi*f)-d)
            return self.p(x,(.915-.018*f-d)*sin(t),z)
        angles=span(-pi*.5,pi*.5,64)
        for name,m,h in [('Reverser','white',0),('Bucket lining','dusk',.049)]:
            strip(name,[[hood(f,t,h) for t in angles] for f in span(0,1,22)],m,'engine',k)
        for f in (0,1):
            strip('Bucket hem',[[hood(f,t,h) for h in (0,.049)] for t in angles],'steel','engine',k)
        for t in span(-1.42,1.42,10):
            strip('Reverser web',[[hood(f,t+u,d) for u,d in ((-.02,.048),(-.012,.068),(.012,.068),(.02,.048))]
                 for f in span(.032,.973,12)],'graphite','engine',k)
        for side in (-1,1):
            strip('Bucket sill',[[hood(f,side*pi*.5,h) for h in (0,.049)] for f in span(0,1,22)],'steel','engine',k)
            # Hinge pedestals on the jet pipe, external shoulders of the
            # mounting, and a rounded bearing plate around the bucket arm.
            for u in (4.797,5.662):
                rod('Anchor',self.p(u,.982*side,-.326),self.p(u,.794*side,-.442),.035,'steel','engine')
            strip('Exhaust cheek',[[self.p(x,v*side,z) for v in (.951,.99)] for x,z in
                [(4.604,-.234),(4.675,-.236),(5.582,-.273),(5.914,-.255),(5.977,-.247)]],
                'alloy','engine')
            for h in (.05,.945):
                strip('Reverser panel joint',[[hood(f,side*t,-.002) for t in span(0,1.546,38)]
                  for f in (h,h+.006)],'steel','engine',k)
            for phi in (.514,1.207):
                strip('Reverser splice',[[hood(f,side*(phi+a),-.0017) for a in (-.003,.003)]
                 for f in span(.062,.942,12)],'alloy','engine',k)
            for u in (.163,.426,.806):
                strip('Bucket fastener',[[hood(u+du,side*t,-.003) for t in span(1.476,1.509,4)]
                    for du in (-.021,.021)],'steel','engine',k)
            pin=self.p(x0,.91*side,h0)
            rod('Bucket ear',pin,hood(.85,side*(pi/2-.056),.02),.035,'steel','engine',k)
            rod('Reverser pivot',self.p(x0,.86*side,h0),self.p(x0,.995*side,h0),.041,'steel','engine')
            rod('Bucket link',self.p(x0,.985*side,h0),self.p(x0-.412,.985*side,-.332),.034,'alloy','engine')
            rod('Pivot cap',self.p(x0,.992*side,h0),self.p(x0,1.012*side,h0),.023,'chrome','engine')

    def build(self):
        self.intake()
        self.fan()
        self.accessories()
        self.cowls()
        self.outlet()

def geometry():
    for j,tag in SIDES:Jet(j,tag).build()

def fixture():
    from build_an70 import configure
    configure()
    d.X=X
    c.SCALE=12/L
    d.ROOT=OUT
    (OUT/'models/blender').mkdir(exist_ok=True,parents=True)
    geometry()
    for ob in d.OBJECTS:ob['modelLabel']=True
    prepare_skin()
    ctrls=[(k,tr(*v),0) for k,v in LABELS.items() if any(r['channel']==k for r in d.RIG.values())]
    d.export_model('an72','an72','D-36 fixture',ctrls,dict(engine=P(INTAKE,LATERAL,HEIGHT)),animate)
if __name__=='__main__':fixture()
