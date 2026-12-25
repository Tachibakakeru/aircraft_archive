"""An-71, second flying prototype (No. 03) CCCP-780361. Blender background build.

The shared pressure shell forward of the wing, inwards folding bogie legs
and upper-surface blown wing derive from the An-72 tooling. The wing datum,
tail, underbelly, auxiliary intake, observer cabin and paint are specific
to the prototype. Inferred dimensions are recorded in models/blender/README.
"""
from pathlib import Path
from contextlib import contextmanager
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
import build_an72 as a
from build_an72 import g,wing,jet,tail,F,A,D,M,T,W,LOW,HIGH,FLOOR,block,wall,cushion
from build_an74 import marking
from coaler_gear import P,X,YAX,ZAX,SIDES
from airframe_parts import *
from build_an8 import rail,ease

ROOT=Path(__file__).resolve().parents[1]
QA=g.QA/'madcap'
L,B,H=g.TYPES['an71'].size
# Plan y245 - 134 and side x159 - 49. The nacelle is not the root.
WING_SHIFT=-.398
NOSE=3.55
BASE=8.12
MAIN=NOSE+BASE
BREAK=14.57
DISC=17.54
RADIUS=3.895
DISH=8.7825
@contextmanager
def stations():
    # Rebuild other members of the family in the same Blender session
    # without leaking the shorter body or the wing station.
    saved=[]
    def assign(module,**kw):
        for key,v in kw.items():
            saved.append((module,key,getattr(module,key)))
            setattr(module,key,v)
    try:
        assign(g,L=L,NOSE=NOSE,NP=NOSE-.048,N0=NOSE-.355,N1=NOSE+1.296,
            MAIN=MAIN,M0=MAIN-g.PITCH-.208,M1=MAIN+g.PITCH,S1=BREAK-.064,FORE=7.62)
        assign(a,REAR=BREAK+.064)
        def mount(s,y,z):return P(s+WING_SHIFT,y,z)
        assign(wing,P=mount)
        assign(jet,P=mount,COUNT=29)
        yield
    finally:
        for module,key,old in reversed(saved):setattr(module,key,old)

# The centre fuselage continues aft of the wheels as two separate lobes.
# Coordinates are referenced to the ground, not the cargo floor.
SECTIONS=[(BREAK,W,M,.798,T),(15.05,1.509,2.308,.862,3.818),
 (15.66,1.455,2.404,1.069,3.922),(16.45,1.343,2.62,1.482,4.053),
 (17.39,1.174,2.873,1.913,4.163),(18.42,.998,3.104,2.358,4.24),
 (19.85,.759,3.45,2.935,4.341),(21.05,.553,3.734,3.394,4.395),
 (21.98,.413,3.941,3.72,4.424),(22.61,.296,4.049,3.91,4.414),
 (23.31,.108,4.19,4.133,4.297),(23.478,.037,4.217,4.192,4.245),
 (L,.005,4.22,4.216,4.224)]
def dims(s):return c.profile(SECTIONS,s)
def aft(s,j,t,h=0):
    w,m,low,high=dims(s)
    expo=2+.48*(1-a.step((s-BREAK)/1.62))
    dh=(high-m)*sin(t) if t>=0 else -(m-low)*math.sqrt(max(0,1-cos(t)**expo))
    # Raise the keel over the jetpipe. A blended saddle, not a flat
    # disc cut into the underside of a continuous pressure shell.
    if t<0:
        u=a.step((s-15.41)/1.58)*(1-a.step((s-17.82)/1.17))
        dh+=max(0,2.473-low)*u*max(0,-sin(t))**4
    return P(s,j*(w+h)*cos(t),m+dh+h*sin(t))
def stern():
    for j,_ in SIDES:
        for l,r,n,mat in [(BREAK,21.96,94,'white'),(21.96,L,41,'graphite')]:
            strip('Tapered rear shell',[[aft(s,j,t) for t in span(-pi/2,pi/2,80)]
                for s in ease(l,r,n)],mat,'fuselage')
        rail('Tailcone seal',[aft(21.96,j,t,.002) for t in span(-pi/2,pi/2,72)],.007,'dusk')
        for i in range(5):
            s=22.182+.044*i
            rail('Cone vent',[aft(s,j,t,.003) for t in span(-pi/2,-1.267,13)],.008,'ink')
    oval('Tail lamp',P(23.45,0,4.222),(.05,.051,.041),'lamp','fuselage')

def pods():
    # On this aircraft there is a recessed intake on the starboard
    # shoulder and no cutouts for cargo support legs.
    for j,t in SIDES:
        g.bay(j,t,'belly')
        for front in (True,False):
            lo,hi=(g.FORE+.001,g.M0) if front else (g.M1,16.912)
            def point(s,t):
                r=.801+(.016 if t>pi/2 else 0.)
                return convert(s,P(s,j*(g.SY+r*sin(t)),g.SZ-r*cos(t)))
            def convert(s,v):
                if front:return g.shape(v,s,j)
                u=(s-lo)/(16.915-lo)
                f=(1-u**2)**.71
                yc=1.124-.248*a.step((u-.3)/.7)
                zc=1.524+.715*a.step((u-.3)/.7)
                return P(s,j*(yc+(abs(v.y)-1.124)*f),zc+(v.z-1.524)*f)
            def section(s):
                # Match both arch end vertices and the full return flange.
                return [convert(s,v) for v in g.capsule(j,s)[1:-3]]
            ss=ease(lo,hi,76)
            if front and j==1:g.pod_skin(j,lo,hi,ss,section,'belly')
            elif front:scoop(ss,point,section)
            else:
                strip('Pod cheek',list(map(section,ss)),'belly','gear')
                for s in (13.455,14.52,15.39):
                    for l,r in ((.042,1.57),(1.571,2.582)):
                        rail('Access seam',[point(s,u) for u in span(l,r,30)],.003,'slate','gear')
            mesh('Pod tip',section(lo if front else hi),[tuple(range(len(section(lo))))],'belly','gear',smooth=False)
            strip('Pod belly',[[convert(s,g.keel(j,s,y)) for y in (g.KY,g.SY)] for s in ss],'belly','gear')
            if not front:
                def close(s):
                    v=convert(s,g.keel(j,s,g.KY))
                    q=section(s)[-1]
                    f=a.step((s-BREAK)/.78)
                    return [v,P(s,j*1.196,1.105).lerp(v.lerp(q,.44),f),q]
                strip('Pod return',[close(s) for s in ss if s>=BREAK-.2],'belly','gear')
        for s in (g.M0-.26,g.M1+.21):
            for off in range(5):
                x=s+off*.034
                rail('Cooling slot',[g.shape(g.arch(j,x,u,-.004),x,j)
                       for u in span(1.032,1.136,6)],.008,'graphite','gear')

def scoop(ss,point,section):
    l,r=8.025,9.585
    def edge(s):
        f=(s-l)/(r-l)
        h=.018+.284*a.step(f*1.61)
        return 1.208-h,1.208+h
    before=[s for s in ss if s<l]+[l]
    after=[r]+[s for s in ss if s>r]
    mid=span(l,r,54)
    for s1 in [before,after]:
        strip('Pod cheek',[section(s) for s in s1],'belly','gear')
    def inner(s,t):
        return point(s,t)+Vector((0,.32*((s-l)/(r-l))**1.68,0))
    def upper(s):
        return [point(s,t) for t in span(edge(s)[1],pi/2,9)]+section(s)[33:]
    strip('Pod cheek',list(map(upper,mid)),'belly','gear')
    strip('Pod cheek',[[point(s,t) for t in span(0,edge(s)[0],28)] for s in mid],'belly','gear')
    for k in (0,1):
        strip('Inlet side',[[point(s,edge(s)[k]),inner(s,edge(s)[k])] for s in mid[1:]],'steel','engine')
        rail('Intake chine',[point(s,edge(s)[k]) for s in mid],.006,'alloy','engine')
    strip('Intake ramp',[[inner(s,t) for t in span(*edge(s),15)] for s in mid],'control','engine')
    strip('Intake throat',[[inner(r,t),point(r,t)] for t in span(*edge(r),16)],'ink','engine')
    for t in span(*edge(r),7)[1:-1]:
        rod('Intake grille',point(r,t),inner(r,t),.005,'slate','engine')


def booster():
    # The catchment below the rear fuselage tapers *into* the efflux
    # cutout. Its tip is several metres forward of the aft navigation lamp.
    sections=[(13.15,.34,1.006,.147),(13.85,.78,1.035,.331),
        (14.6,1.094,1.183,.519),(15.5,1.076,1.382,.593),
        (16.2,.933,1.629,.61),(16.9,.823,1.867,.598),
        (17.31,.682,1.987,.534),(17.59,.496,2.034,.428),(17.76,.354,2.041,.345)]
    def row(s,off=0):
        w,z,h=c.profile(sections,s)
        return [P(s,(w+off)*sin(v),z+(h+off)*cos(v)) for v in span(0,tau,84)[:-1]]
    strip('Auxiliary nacelle',[row(s) for s in ease(13.15,17.76,72)],'belly','engine',None,True)
    for s in (14.512,15.613,16.672,17.241):
        strip('Booster access ring',[row(x,.0018) for x in (s,s+.007)],'steel','engine',None,True)
    def jetpipe(s,r):
        return [P(s,r*sin(t),2.041+.056*(17.76-s)+r*cos(t)) for t in span(0,tau,84)[:-1]]
    strip('Auxiliary rim',[row(17.76),jetpipe(17.774,.324),jetpipe(17.742,.307)],'alloy','engine',None,True)
    strip('Booster duct',[jetpipe(s,r) for s,r in [(17.742,.307),(17.416,.307),(17.227,.274),
           (17.1,.253),(17.081,.004)]],'graphite','engine',None,True)
    strip('Nozzle lip',[jetpipe(s,r) for s,r in [(17.471,.281),(17.814,.267),(17.828,.262),(17.781,.256),
            (17.472,.263)]],'steel','engine',None,True)
    strip('Jet cone',[jetpipe(x,r) for x,r in [(17.093,.108),(17.261,.092),(17.414,.036),(17.46,.01)]],
          'dusk','engine',None,True)
    for k in range(21):
        strip('Exit vanes',[[P(s,r*sin(t),2.074+r*cos(t)) for r in (.082,.254)]
             for s,t in [(17.154,k*tau/21),(17.204,k*tau/21+.107)]],'steel','engine')

def cabin():
    for j,_ in SIDES:
        for l,r in [(F,A),(A,D),(D,BREAK)]:
            low=math.asin((HIGH-M)/(T-M)) if j==1 and l==A else 0
            strip('Spine',[[P(s,j*W*cos(v),M+(T-M)*sin(v)) for v in span(low,pi/2,52)]
                       for s in span(l,r,round((r-l)*4))],'white','fuselage')
        skin=[(1.068,FLOOR),(1.174,1.407),(1.25,1.852),(1.25,2.656),
              (1.204,2.821),(1.11,2.986),(.848,3.26),(.727,3.372)]
        for lo,hi in ([(5.25,A-.021),(D+.021,BREAK)] if j==1 else [(5.25,BREAK)]):
            strip('Liner',[[P(s,j*x,z) for x,z in skin] for s in (lo,hi)],'dusk','fuselage')
            for s in (lo,hi):
                strip('Return',[[P(s,j*y,z),wall(s,z,j,-.012)] for y,z in skin if z<3.1],'steel','fuselage')
    a.entry()
    a.port(8.018,2.562,1,.121)
    strip('Entrance tread',[[P(s,y,z) for y,z in ((.896,FLOOR),(1.078,FLOOR),(1.136,1.229),
        (1.136,LOW-.017),(.896,LOW-.017))] for s in (A+.012,D-.012)],'steel','fuselage',None,True,True)
    strip('Door lintel',[[P(s,y,z) for y,z in skin[5:]] for s in (A-.021,D+.021)],'dusk','fuselage')
    strip('Cargo decking',[[P(s,y,z) for y,z in ((-1.068,FLOOR),(1.068,FLOOR),
        (1.026,1.15),(-1.026,1.15))] for s in (5.246,BREAK)],'dusk','fuselage',None,True,True)
    block('Ceiling panel',5.25,BREAK,-.728,.728,3.372,3.397,'control')
    for s in span(5.82,13.94,8):block('Hold light',s-.18,s+.18,-.105,.105,3.35,3.379,'lamp')
    # Approximation of three bays behind the flight deck. No consoles
    # or internal wire routing are represented as technical spec.
    for s in (9.98,12.342,14.475):
        for j,_ in SIDES:block('Cabin divider',s,s+.044,*sorted([j*.302,j*1.085]),FLOOR,3.005,'control')
        block('Arch',s,s+.044,-.97,.97,2.966,3.145,'steel')
    block('Bulkhead',14.48,14.524,-.42,.42,1.175,3.002,'steel')
    for s in (6.91,8.037,9.176):
        block('Console',s-.49,s+.49,-1.17,-.817,1.48,2.692,'slate')
        block('Console desk',s-.479,s+.479,-.987,-.407,1.88,1.939,'alloy')
        for r,m in ((.273,'gasket'),(.241,'steel'),(.219,'port')):
            rod('Scope',P(s,-.83,2.317),P(s,-.749-.19*r,2.317),r,m,'fuselage',n=48)
        for i in range(9):
            rod('Console key',P(s+(i-4)*.063,-.631,1.933),P(s+(i-4)*.063,-.631,1.962),
                .017,'graphite' if i else 'lamp','fuselage',n=10)
        rod('Chair stem',P(s,-.159,FLOOR),P(s,-.159,1.615),.061,'chrome','fuselage')
        cushion('Crew seat',s,-.159,1.63,.247,.079,.247,0,'slate','fuselage')
        # Face the seats toward the right console.
        block('Observer back',s-.241,s+.241,.046,.126,1.632,2.254,'slate')
    for k in range(11):
        s=6.722+k*.694
        j=1 if k<5 or k%2 else -1
        block('Equipment rack',s-.29,s+.29,*sorted((j*.71,j*1.077)),1.204,2.929,'slate')
        for i in range(7):
            h=1.254+.231*i
            block('Removable unit',s-.261,s+.261,*sorted((j*.652,j*.716)),h,h+.205,'dusk')
            for x in (s-.207,s+.207):
                rail('Pull handle',[P(x,j*y,z) for y,z in ((.66,h+.028),(.614,h+.043),
                    (.614,h+.148),(.66,h+.17))],.008,'chrome')

class D436K(jet.Jet):
    rotor_prefix='d436k'
    engine_name='D436K'
    def build(self):
        super().build()
        for side in [-1,1]:
            k='bonnet_'+self.tag+('_in' if self.j*side<0 else '_out')
            for l,r,key in ((.255,jet.OPEN-.021,None),(jet.OPEN+.011,jet.END-.008,k),(jet.END+.023,4.591,None)):
                for lo,hi in ((1.371,1.423),(1.491,1.529)):
                    self.wrap('Engine blue band',l,r,lo*side,hi*side,'ocean',key,.006,26,4)
        rod('Drain pipe',self.surface(2.744,pi),self.surface(2.744,pi,.214),.016,'steel','engine')
        self.lathe('Inlet rim joint',[(.117,.759),(.144,.762)],'alloy')

# Reverse sweep on the vertical fin. The two rudder panels have their own
# stocks; the rear leaf of the lower panel contains the balance tab.
SLOPE=-.458
def gle(z):return 17.02-.257*(z-4.4)
def axis(z):return 20.754+SLOPE*(z-4.4)
def fixed(z,s):
    u=abs(s-gle(z))/(axis(z)-gle(z))
    return max(.002,.354*d.naca(u,.133)/.067*(1-.054*(z-4.4))+.168*u**4)

def vertical():
    part='vstab'
    zs=span(3.613,8.293,59)
    def row(z):
        ss=ease(gle(z),axis(z),63)
        return [P(s,fixed(z,s),z) for s in ss[:-1]]+tail.flange(
          lambda x,y:P(axis(z)+x,y,z),.168,SLOPE,1)+[P(s,-fixed(z,s),z) for s in ss[-2::-1]]
    tail.segment('Forward swept fin',list(map(row,zs)),part,None)
    for j,_ in SIDES:
        def point(s,z,e=.006):return P(s,j*(e+fixed(z,s)),z)
        for i in range(8):
            z=4.524+i*.423
            patch('Fin datum stripe',lambda s,v,h:point(gle(v)+s,v,h),0,.49,z,z+.194,'graphite',part,off=.006,ns=32,nt=5)
            strip('Stripe return',[[P(gle(v)-.001,j*y,v) for y in (0,.009)] for v in [z,z+.194]],'graphite',part)
        patch('Flag',point,17.331,18.651,6.643,7.336,'signal',part,off=.006,ns=20)
        marking('CCCP-780361',.223,j,lambda x,y:point(18.416+x,5.617+y,.012),'ink',part)
        # Small star and the fin inspection panel, both follow the local camber.
        stars=[point(17.502+r*cos(v),7.171+r*sin(v),.012)
            for i,v in enumerate(span(pi/2,pi/2+tau,10)[:-1]) for r in [(.082,.035)[i%2]]]
        mesh('Star',stars,[tuple(range(10))],'ochre',part,None,False)
        for h in (6.427,7.916):
            rail('Inspection seam',[point(gle(h)+s,h,.002) for s in span(.526,2.211,26)],.003,'steel',part)
    # Fillet starts in the crown, then blends into the vertical leading edge.
    rows=[(15.06,.012,3.787),(15.45,.139,3.874),(16.434,.226,4.193),(17.024,.195,4.51),(17.436,.193,4.762)]
    def root(s):
        w,h=c.profile(rows,s)
        return [P(s,w*sin(t),h-.056*(1-cos(t))-.613*(1-cos(t))**3) for t in span(-pi/2,pi/2,32)]
    strip('Fin fillet',[root(s) for s in span(15.06,17.436,53)],'white',part)
    def bounded(label,rows,m,key):
        strip(label,rows,m,part,key,True)
        for row in (rows[0],rows[-1]):
            mesh(label+' end',row,[tuple(range(len(row)))],m,part,key,False)
    for tag,lo,hi,m,reach in [('lower',4.579,6.387,'white',1.798),('upper',6.418,8.218,'control',1.337)]:
        key='rudder_'+tag
        joint(key,P(axis(lo),0,lo),(-SLOPE,0,1),rad(24 if tag=='lower' else 21),'rudder',part)
        split=1.405
        def rudder(z,cut):
            at=lambda x,y:P(axis(z)+x,y,z)
            end=split if cut else reach
            edge=tail.flange(lambda u,v:at(split+u,v),.041,SLOPE,1) if cut else [at(end,.005),at(end,-.005)]
            def face(j):
                return [at(x,j*(.153-.148*x/reach+.007*sin(pi*x/reach))) for x in span(0,end,21)[1:-1]]
            return face(1)+edge+face(-1)[::-1]+tail.flange(at,.153,SLOPE,-1)
        for l,r,cut in ([(lo,4.926,False),(4.926,6.02,True),(6.02,hi,False)] if tag=='lower' else [(lo,hi,False)]):
            bounded('Directional surface',[rudder(z,cut) for z in span(l,r,18)],m,key)
        if tag=='lower':
            joint('yaw_balance',P(axis(4.95)+split,0,4.95),(-SLOPE,0,1),-rad(14),'yaw_trim',
                  part,key,motion=[(-1,-1),(0,0),(1,1)])
            def tab(z):
                q=lambda x,y:P(axis(z)+split+x,y,z)
                return [q(.38,.004),q(.38,-.004)]+tail.flange(q,.028,SLOPE,-1)
            strip('Yaw trim',[tab(z) for z in span(4.951,5.995,14)],'alloy',part,'yaw_balance',True,True)

def antenna():
    part='vstab'
    key='rotodome'
    joint(key,P(DISC,0,DISH),ZAX,tau,'radome',part)
    # The visible turntable sits on an aluminium saddle. Keep all of
    # the swept underside above the fixed leading/trailing fin corners.
    def ring(r,z):return [P(DISC+r*cos(t),r*sin(t),z) for t in span(0,tau,128)[:-1]]
    for r,z0,z1,m in [(.678,8.213,8.311,'steel'),(.566,8.31,8.329,'gasket'),(.616,8.324,8.359,'alloy')]:
        strip('Radar saddle',[ring(r,z) for z in (z0,z1)],m,part,None,True,True)
    # Oblate shell with the upper and lower access strips conforming to
    # its curvature. The centreline panel gives a visible angle reference.
    def height(r):return .414*max(0,1-(r/RADIUS)**3.24)**.535
    def elev(r,j):return DISH+j*height(r)
    strip('Rotating seat',[ring(.537,z) for z in (8.360,8.394)],'steel',part,key,True,True)
    for j in (1,-1):
        rows=[ring(r,elev(r,j)) for r in ease(.006,RADIUS,65)]
        strip('Rotodome',rows,'radar',part,key,True)
        mesh('Centre plug',rows[0],[tuple(range(128))],'radar',part,key,False)
        def top(u,v,h):
            return P(DISC+u,v,elev(math.hypot(u,v),j)+j*h)
        for n in range(10):
            strip('Rotodome centre panels',[[top(u,v,.0035) for v in span(-2.448,2.448,50)]
               for u in span(-1.72+.344*n,-1.725+.344*(n+1),6)],'control' if n%2 else 'alloy',part,key)
        for u in (-1.726,1.726):
            rail('Panel break',[top(u,t,.004) for t in span(-2.449,2.449,60)],.006,'steel',part,key)
        for i in range(14):
            t=tau*i/14
            strip('Fairing joint',[[top(r*cos(t+b),r*sin(t+b),.003) for b in (-.001,.001)]
                for r in span(3.031,3.868,32)],'alloy',part,key)
    strip('Antenna rim',[ring(RADIUS+.001,z) for z in (DISH-.028,DISH+.028)],'control',part,key,True)

def horizontal(j,t):
    part='hstab'
    key='pitch_'+t
    def h(y):return 4.294+.185*y
    def le(y):return 19.732+.376*y
    def te(y):return 23.036+.039*y
    def ax(y):return 22.061+.112*y
    def pos(y,s,z=0):return P(s,y*j,h(y)+z)
    def stiff(y):return .093-.009*y
    def section(y):
        chord=te(y)-le(y)
        def at(s,k):
            u=(s-le(y))/(ax(y)-le(y))
            q=d.naca((s-le(y))/chord,.107)*chord
            return pos(y,s,k*max(.0017,q*(1-u**5)+stiff(y)*u**5)-.027*sin(pi*u)**2)
        xs=ease(le(y),ax(y),46)
        return [at(s,1) for s in xs[:-1]]+tail.flange(
            lambda x,z:pos(y,ax(y)+x,z),stiff(y),.112,1)+[at(s,-1) for s in xs[-2::-1]]
    tail.segment('Low stabilizer',[section(y) for y in span(.056,5.284,52)],part,None)
    for y in (1.798,3.064,4.261):
        rail('Tailplane panel seam',[v+Vector((0,0,.002)) for v in section(y)[:46]],.003,'steel',part)
    oval('Tail tip',pos(5.341,22.557,-.007),(.847,.091,.078),'signal',part)
    joint(key,pos(.611,ax(.611)),(-.112,j,.185),j*rad(24),'elevators',part)
    def elevator(y,cut):
        r=stiff(y)-.015
        rear=te(y)-(.209 if cut else 0)
        p=lambda x,u:pos(y,ax(y)+x,u)
        edge=tail.flange(lambda x,z:pos(y,rear+x,z),.024,.039,1) if cut else [
              pos(y,rear,.005),pos(y,rear,-.005)]
        return [p(.043,r)]+edge+[p(.043,-r)]+tail.flange(p,r,.112,-1)
    for l,r,k in [(.7,1.244,''),(1.244,2.662,'trim'),(2.662,3.069,''),(3.069,4.238,'servo'),(4.238,5.226,'')]:
        strip('Elevator',[elevator(y,k) for y in span(l,r,18)],'control',part,key,True,True)
        if not k:continue
        sub=k+'_'+t
        joint(sub,pos(l,te(l)-.209),(-.039,j,.185),-j*rad(12),'trim' if k=='trim' else 'elevators',
            part,key,motion=[(-1,-1),(0,0),(1,1)])
        def tab(y):
            p=lambda x,z:pos(y,te(y)-.209+x,z)
            return [p(.205,.004),p(.205,-.004)]+tail.flange(p,.012,.039,-1)
        strip('Pitch tab',[tab(y) for y in span(l+.016,r-.016,18)],'alloy',part,sub,True,True)

def paint(j):
    # Dark blue belt with the pinstripe below. Split on the door and
    # each cowl so the paint moves on the corresponding carrier only.
    for z0,z1 in ((2.312,2.52),(2.187,2.226)):
        for l,r,k in ([(F,A-.004,None),(A+.022,D-.022,'entry_L'),(D+.004,BREAK,None)] if j==1
                      else [(F,BREAK,None)]):
            patch('Fuselage band',lambda s,z,h:wall(s,z,j,h),l,r,z0,z1,'ocean','fuselage',k,.005,78,6)
        # Use the forward sill profile, including the change at the side panes.
        def fore(s,z,h):
            if z<=a.dims(s)[1]:return wall(s,z,j,h)
            w,m,b,t=a.dims(s)
            i=0 if s<2.48 else 1 if s<3.22 else 2 if s<3.89 else 3
            u=(s-a.BOT[i][0])/(a.BOT[i+1][0]-a.BOT[i][0])
            y=a.station(i,u,a.BOT)[1]
            return P(s,j*(w*math.sqrt(max(0,1-(1-(y/w)**2)*((z-m)/(a.GL0-m))**2))+h),z)
        patch('Forward band',fore,2.184,F,z0,z1,'ocean','fuselage',None,.005,95,5)
        def aft_band(s,z,h):
            w,m,b,t=dims(s)
            f=a.step((s-BREAK)/6.48)
            v=(z-M)*(.99-.41*f)-.16*f
            return aft(s,j,math.asin(v/((t if v>0 else m)-(m if v>0 else b))),h)
        patch('Tail band',aft_band,BREAK,21.959,z0,z1,'ocean','fuselage',None,.005,94,7)
    marking('AH-71',.112,j,lambda x,y:fore(3.563+x,2.416+y,.012),'white')
    # Lightning-diverter strips converge just short of the tip.
    for u in (.211,.815,1.3,-.617):
        def p(s):
            w,m,b,t=a.dims(s)
            y=w*cos(u)
            return P(s,j*(y+.002),m+(t-m)*sin(u) if u>0 else a.floor(s,y))
        rail('Diverter',[p(s) for s in span(.074,1.915,52)],.005,'steel','fuselage')

def finish_nose():
    # Recolour only the front part of each shell. The nose seal is at
    # s=2.18; no second, intersecting radome over the cabin.
    import bmesh
    for ob in list(d.OBJECTS):
        name=ob.name.split('.')[0]
        if name not in ('Radar dome','Windshield sill','Chin','Radome cap'):continue
        if max(v.co.x for v in ob.data.vertices)<=X(2.18):continue
        if min(v.co.x for v in ob.data.vertices)>=X(2.18):
            ob.data.materials[0]=d.M['radarBlue']
            continue
        bm=bmesh.new()
        bm.from_mesh(ob.data)
        bmesh.ops.bisect_plane(bm,geom=list(bm.verts)+list(bm.edges)+list(bm.faces),
            dist=1e-6,plane_co=(X(2.18),0,0),plane_no=(1,0,0))
        for positive in [True,False]:
            piece=bm.copy()
            bmesh.ops.delete(piece,geom=[f for f in piece.faces if (f.calc_center_median().x>X(2.18))!=positive],context='FACES')
            if positive:
                piece.verts.index_update()
                mesh('Nose cone',[v.co.copy() for v in piece.verts],[tuple(v.index for v in f.verts) for f in piece.faces],
                     'radarBlue','fuselage')
            else:piece.to_mesh(ob.data)
            piece.free()
        bm.free()

def animate():
    end=a.clip()
    r=d.RIG['rotodome']
    r['object'].animation_data_clear()
    c.keyframe_joint(r,[(0,0),(5,1)])
    a.linear_gear_motion(r['object'])
    return end

def build():
    a.configure()
    d.ROOT=QA if '--stage' in sys.argv else ROOT
    (d.ROOT/'models/blender').mkdir(parents=True,exist_ok=True)
    d.X=X
    c.SCALE=12/L
    for k,col in dict(ochre=(.89,.547,.055),ocean=(.024,.066,.137),signal=(.522,.018,.02),
             belly=(.477,.61,.659),radarBlue=(.236,.306,.393),
             radar=(.681,.759,.731),liner=(.211,.27,.181),deckglass=(.012,.028,.042)).items():
        d.M[k]=c.material(k,col,.17)
    glass=d.M['deckglass']
    glass.diffuse_color[3]=.69
    glass.node_tree.nodes.get('Principled BSDF').inputs['Alpha'].default_value=.69
    g.nose('belly')
    pods()
    for j,t in SIDES:
        a.lower(j)
        a.surfaces(j)
    finish_nose()
    a.flight_deck()
    cabin()
    stern()
    booster()
    vertical()
    antenna()
    wing.geometry()
    for j,t in SIDES:
        horizontal(j,t)
        D436K(j,t).build()
        paint(j)
    for ob in d.OBJECTS:ob['modelLabel']=True
    prepare_skin()
    labels=dict(a.LABELS,cabin_doors=('左前艙門','Front entry','左前方乗降扉'),
         radome=('雷達盤罩旋轉','Rotodome position','レドームの回転角'))
    labels.update(wing.LABELS,**jet.LABELS)
    ctrls=[(k,tr(*v),-1 if k in ('ail_trim','steer','ailerons','rudder','elevators','yaw_trim','trim') else 0)
          for k,v in labels.items() if any(r['channel']==k for r in d.RIG.values())]
    d.export_model('an71','an71','SKY ARCHIVE / Antonov An-71 CCCP-780361',ctrls,
        dict(engine=P(5.32,3.18,4.894),wing=P(10.902,7,3.62),wingtip=P(13.062,15.88,2.74),
             vstab=P(17.74,.24,6.33),hstab=P(21.9,2.83,4.87),gear=P(g.MAIN,g.TRACK,.61),
             fuselage=P(7.31,1.51,2.63),cockpit=P(3.76,0,3.72),windshield=P(2.67,.8,2.92)),animate,
        takeoff=dict(batch=312,revision=6,wheelRadius=.525*12/L,wheelCycleTurns=6,
          engines=2,rigidBatches=True,takeoffFlaps=.42,viewExtent=round(6.1*B/L,3),
          fixedGear=False,tailwheel=False,concept=False))

if __name__=='__main__':
    old_root,old_x=d.ROOT,d.X
    try:
        with stations():build()
    finally:d.ROOT,d.X=old_root,old_x
