"""CubCrafters CC19-180 and CC11-160.
Stations in level flight. Parked attitude is baked into ALL axes and meshes.
See CC11-160 AFM fig. 1-1 and illustrated parts catalogue chs. 52 to 57.
"""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from airframe_parts import *
from build_an8 import rail,SIDES,LABELS,ease
from build_an70 import configure
from dataclasses import dataclass
from transport_parts import animate,linear_gear_motion
from regional_gear import mix,clamp
from an2_frame import pad,pin,boss
from build_an124 import stencil
from functools import lru_cache

QA=Path(__file__).resolve().parents[1]/'models_src/qa317/cubs'
F,Y,U=[Vector(v) for v in [(1,0,0),(0,1,0),(0,0,1)]]
G=Vector((0,0,1))
C='cockpit'
BODY='fuselage'
@dataclass(frozen=True)
class Airframe:
    ss:bool
    L:float
    B:float
    H:float
    main:float
    track:float
    radius:float
    tread:float
    hub:float
    wing:float
    axle:float
    att:float
    cow:float
    door:float
    sill:float
    roof:float
    tail:float
    paint:str
    accent:str
    @property
    def tw(self):return self.main+self.axle*cos(self.att)+(self.radius-.10)*sin(self.att)
    @property
    def tz(self):return self.radius+self.axle*sin(self.att)+(.10-self.radius)*cos(self.att)
    @property
    def prop(self):return (80 if self.ss else 78)*.0254
# Take the product page envelope for the current SS. IPC/AFM drawings
# are an older tire and spinner fit. Tailwheel, track and rigging follow AMM 5.2.
TYPES={'xcub':Airframe(False,7.2644,10.4648,2.56032,1.956,1.082,.329,.214,1.436,1.66,5.051,rad(11.73),1.158,1.775,1.49,1.989,6.35,'pearl','slate'),
       'carboncub':Airframe(True,7.0866,10.4394,2.54,1.878,.961898,.290,.188,1.387,1.525,5.06476,rad(11.36),1.049,1.674,1.431,1.931,6.221,'sun','ash')}
def P(s,y,z):return O+F*(a.main-s)+Y*y+U*(z-a.radius)
def init(id,stage):
    global a,O
    a=TYPES[id]
    F.xyz=cos(a.att),0,sin(a.att)
    U.xyz=-sin(a.att),0,cos(a.att)
    O=Vector((a.L/2-a.main,0,a.radius))
    L=a.L
    d.ROOT=QA if stage else QA.parents[2]
    (d.ROOT/'models/blender').mkdir(exist_ok=True,parents=True)
    configure()
    c.SCALE=12/L
    d.X=lambda s:L/2-s
    for k,col in dict(slate=(.069,.078,.102),sun=(.982,.451,.003),fire=(.723,.004,.014),cloth=(.843,.841,.831),black=(.011,.014,.018),pearl=(.843,.859,.891),ocean=(.009,.061,.22),claret=(.522,.005,.019),champagne=(.526,.315,.107),ice=(.681,.759,.83),italia=(.013,.343,.114),
            gold=(.547,.326,.086),rubber=(.073,.092,.119),maple=(.713,.015,.021),
            dural=(.482,.514,.57),smoke=(.019,.048,.074),ash=(.078,.081,.087),
            seat=(.067,.103,.187),metal=(.215,.266,.289),prop=(.023,.023,.029),
            teal=(.032,.361,.468),screen=(.009,.04,.059),bronze=(.417,.286,.133)).items():
        d.M[k]=c.material(k,col,.55 if k in ('dural','gold','metal') else .15)

def spar(n,p,q,w,h,col,part='gear',key=None):
    axis=(q-p).normalized()
    u=axis.cross(F).normalized()
    v=u.cross(axis)
    strip(n,[[p.lerp(q,f)+(v*w*cos(t)+u*h*sin(t))*(.89+.11*sin(f*pi)) for t in span(0,tau,24)[:-1]]
        for f in span(0,1,6)],col,part,key,True,True)

def wheel(p,key,r,b,j):
    # The nearly slick balloon casing has a small bead, short sidewall ribs and inset hub.
    half=[(.258,.241),(.29,.317),(.33,.353),(.412,.402),(.583,.478),(.701,.501),(.784,.472),
          (.858,.405),(.928,.314),(.98,.17),(.997,.093)]
    curve=half+[(1,0)]+[(f,-g) for f,g in half[::-1]]
    def band(n,pts,col):
        strip(n,[[p+r*fr*(F*cos(t)+U*sin(t))+Y*(j*b*w) for t in span(0,tau,96)[:-1]]
              for fr,w in pts],col,'gear',key,True)
    band('Smooth tundra tyre',curve,'black')
    for u in (.438,.551):
        band('Raised bead',[(f+.007 if abs(f-u)<.001 else f,w+.004) for f,w in
            ((u-.011,.403 if u<.5 else .454),(u,.423 if u<.5 else .475),(u+.009,.418 if u<.5 else .47))],'rubber')
    band('Pressed rim',[(.33,-.348),(.315,-.293),(.302,.321),(.338,.366),(.323,.384),(.28,.345),(.25,.289)],'dural')
    boss('Hub',p,Y,.277*r,b*.567,'metal',key)
    boss('Wheel cap',p+j*Y*b*.319,Y,r*.141,b*.11,'steel',key)
    for i in range(6):
        t=i*tau/6
        boss('Wheel nut',p+j*Y*b*.299+.202*r*(F*cos(t)+U*sin(t)),Y,.022*r,b*.052,'alloy',key,n=6)

def gear():
    r,b=a.radius,a.tread
    for j,t in SIDES:
        p=P(a.main,j*a.track,r)
        k='wheel_'+t
        joint(k,p,Y,tau*6,'wheels','gear')
        wheel(p,k,r,b,j)
        foot=p-j*Y*b*.568
        boss('Caliper',foot,Y,r*.272,.023,'steel')
        pin('Axle',foot-j*Y*.052,p-j*Y*b*.226,.024,'metal')
        q=foot-j*Y*.029
        if a.ss:
            for s in (a.door-.076,a.door+.722):
                v=P(s,j*.284,.813)
                spar('Tripod',q,v,.027,.038,'pearl')
                boss('Wishbone fitting',v,Y,.045,.083,'steel')
            rib=P(a.door+.086,j*.045,.64)
            for side in (1,-1):
                pin('Cabane',rib,P(a.door+side*.179,j*.235,.803),.016,'steel')
            pin('Spring shaft',rib,q,.017,'metal')
            pin('Shock cover',rib.lerp(q,.11),rib.lerp(q,.64),.058,'ash')
            pin('Shock sleeve',rib.lerp(q,.155),rib.lerp(q,.601),.059,'sun')
        else:
            path=[(.253,.863,.112),(.315,.836,.113),(.453,.755,.093),(.743,.57,.074),(.909,.45,.062),(.948,.347,.059),(.952,.318,.049)]
            strip('Forged spring',[[P(a.main-.123*(1-f)+w*cos(t),j*(y+.018*sin(t)),z+.013*sin(t))
                for t in span(0,tau,32)[:-1]] for y,z,w in path for f in [y/.952]],'slate','gear',None,True,True)
            pad('Leg fairing',P(a.main-.087,j*.341,.827),F,Y,U,.179,.117,.068,'slate','gear')
        rail('Brake line',[q,q-F*.043,q-F*.073+U*.079,P(a.main-.008,j*.381,.795)],.005,'graphite','gear')
    p=P(a.tw,0,a.tz)
    top=p+G*.158+Vector((.09,0,0))
    root=P(a.tail-.204,0,1.327)
    for i in range(3):
        end=root.lerp(top+G*.027,1-.14*i)+U*i*.012
        strip('Tail spring',[[root.lerp(end,t)-U*(.047*sin(t*pi)) + Y*y+U*z
            for y,z in [(-.024,-.008),(.024,-.008),(.024,.008),(-.024,.008)]]
            for t in span(0,1,21)],'steel','gear',None,True,True)
    pad('Tail heel',root+U*.061,F,Y,U,.127,.056,.105,'ash','gear')
    boss('Kingpin',top,G,.026,.056,'metal')
    joint('fork',top,G,rad(34),'steer','gear')
    boss('Fork race',top-G*.036,G,.039,.039,'metal','fork')
    for j,_ in SIDES:
        v=p+Y*j*.064
        rail('Fork',[v,v+G*.018,top+Y*j*.061-G*.05,top-G*.044],.012,'steel','gear','fork')
        boss('Axle bolt',v,Y,.019,.025,'metal','fork',n=8)
    joint('wheel_N',p,Y,tau*6*r/.10,'wheels','gear',parent='fork')
    wheel(p,'wheel_N',.10,.08,1)

def lam(q,p):return math.copysign(abs(q)**p,q)
@lru_cache(None)
def lines(cfg):
    s=cfg.door
    h=cfg.sill
    return [(cfg.cow,.375,h,.837,.75),(s-.23,.386,h,.776,.64),
       (s,.399,h,.759,.57),(s+.77,.399,h,.753,.57),(s+1.17,.39,h,.785,.55),
       (s+1.45,.352,h+.024,.829,.57),(s+2.06,.292,h+.061,.968,.621),
       (s+2.92,.204,1.544,1.125,.687),(s+3.788,.123,1.549,1.294,.728),
       (cfg.tail-.237,.071,1.545,1.375,.714),(cfg.tail+.019,.024,1.534,1.46,.842)]
@lru_cache(None)
def sect(cfg,s):return c.profile(lines(cfg),s)
def side(j,s,z,off=0):
    w,h,b,n=sect(a,s)
    f=min(1,max(0,(h-z)/(h-b)))
    m=max(0,(z-h)/(a.roof-a.sill))
    return P(s,j*(w*max(0,1-f**(2/n))**(n/2)-.032*m+off),z)

def belt(j,s):
    d=s-a.door
    up=(.479 if a.ss else .483)*(.5-.5*cos(pi*max(0,min(1,(d+.534)/2.53))))
    return a.sill-.398+up-.035*max(d-2.627,0)
def band(j,s0,s1,lo,hi,n='Body skin',key=None):
    steps=max(4,math.ceil((s1-s0)*43))
    xs=span(s0,s1,steps)
    def line(s,z,f):
        w,h,b,e=sect(a,s)
        if z<=b+1e-6:return P(s,0,b)
        return side(j,s,z,f)
    def row(s,upper,lower,off):
        top=min(hi(s),upper(s))
        base=max(lo(s),lower(s))
        if top-base<1e-6:return None
        return [line(s,base+(top-base)*(v*v*(2-v)),off) for v in span(0,1,18)]
    strip(n,[row(s,hi,lo,0) for s in xs],a.paint,BODY,key)
    # Swept chevrons cross the entrance leaf. Clip at every real opening.
    for k,(l,h,col) in enumerate([(-.186,-.035,a.accent),(-.027,-.012,a.accent),(-.093,-.054,'pearl' if a.ss else 'fire')]):
        def limit(s,height):return belt(j,s)+height*min(1,max(.08,.27+(s-a.cow)*.41),max(.04,(a.tail-s)*.55))
        grid=[]
        for s in xs:
            x=row(s,lambda q:limit(q,h),lambda q:limit(q,l),.0025+k*.001)
            if x is not None:grid.append(x)
        if len(grid)>1:strip('Swept stripe',grid,col,BODY,key)
    if key:
        for f in [lo,hi]:
            rail('Door welt',[side(j,s,f(s),-.002) for s in xs],.005,'metal',BODY,key)
        for s in (s0,s1):
            rail('Door seam',[side(j,s,z,-.001) for z in span(lo(s),hi(s),30)],.004,'metal',BODY,key)

def window(j,t):
    # Straight top rail, heavily raked windshield post and quarter light.
    s,z,h=a.door,a.sill,a.roof
    back=s+(.95 if a.ss else .968)
    def front(v):return s-.429+.298*v
    def aft(v):return back-.043*v
    def panel(u,v,off=0):
        return side(j,mix(front(v),aft(v),u),mix(z,h,v),off)
    k='vent_'+t
    joint(k,panel(.4,1,.014),F,rad(j*89),'cabin_doors' if t=='R' else 'service_door',C,
        motion=[(0,0),(.49,1),(1,1)] if t=='R' else None)
    loop=[(0,0),(1,0),(1,1),(0,1),(0,0)]
    def glaze(n,u,v,r,o):
        pts=[]
        for (x,y),(p,q) in zip(loop,loop[1:]):
            pts.extend(panel(mix(u,v,mix(x,p,l)),mix(o,1-o,mix(y,q,l))) for l in span(0,1,32)[:-1])
        rail(n,pts+pts[:1],r,'black',C,k)
        strip('Opening pane',[[panel(x,y) for x in span(u,v,36)] for y in span(o,1-o,25)],'smoke',C,k)
    if a.ss:
        glaze('Front frame',.025,.499,.009,.043)
        glaze('Rear frame',.502,.981,.009,.043)
    else:glaze('Side frame',.028,.975,.012,.046)
    for f in (.158,.854):
        boss('Latch',panel(f,.07,.009),Y,.02,.024,'metal',k,C)
        pin('Latch arm',panel(f,.07,.015),panel(f+.054,.07,.015),.007,'metal',k,C)
        boss('Sash hinge',panel(f,1,.014),F,.008,.086,'metal',k,C)
        boss('Upper lug',panel(f,1,.014)+U*.011,F,.008,.073,'metal',None,C)
    # Fixed rear quarter pane with a round trailing corner.
    def backedge(v):
        return aft(v)+(.683 if a.ss else .81)*(.12+.88*(1-v**1.43)**.46)
    for k1,m in [(.002,'black'),(.006,'smoke')]:
        off=.012 if k1<.005 else .043
        strip('Quarter light',[[side(j,mix(aft(v),backedge(v),t0),mix(z,h,v),k1)
            for t0 in span(.032+off,.995-off,22)] for v in span(off,1-off,44)],m,C)
    strip('Rear post',[[side(j,mix(backedge(v),s+1.96,u),mix(z,h,v))
        for u in span(0,1,14)] for v in span(0,1,54)],a.paint,BODY)
    for f in (front,aft):
        rail('Cabin pillar',[side(j,f(v),mix(z,h,v),-.015) for v in span(0,1,18)],.016,'graphite',C)
    # Curved one-piece windshield and tubular braces, with a joined centre.
    def screen(v,q):
        x=front(v)-((s-.429-a.cow)*.882+.018*v)*cos(q*pi/2)
        w=sect(a,front(v))[0]-.032*v
        return P(x,j*w*sin(q*pi/2),mix(z,h,v)+.066*cos(q*pi/2)*(1-.54*v))
    strip('Windscreen',[[screen(v,q) for q in span(0,1,34)] for v in span(0,1,35)],'glass','windshield')
    for v in [0,1]:rail('Seal',[screen(v,q) for q in span(0,1,34)],.012,'black','windshield')
    strip('Boot cowl',[[P(a.cow,j*.375*sin(q*pi/2),z+.066*cos(q*pi/2)).lerp(screen(0,q),v)
        for q in span(0,1,34)] for v in span(0,1,16)],a.paint,BODY)
    strip('Roof',[[screen(1,q).lerp(P(s+1.96,j*side(1,s+1.96,h).y*sin(q*pi/2),h+.044*cos(q*pi/2)),u)
        for q in span(0,1,34)] for u in span(0,1,43)],'smoke',C)
    rail('Canopy rail',[side(j,x,h,-.026) for x in span(front(1),s+1.96,38)],.017,'graphite',C)
    pin('Windscreen brace',P(s-.113,j*.321,h-.005),P(a.cow+.121,j*.056,z+.031),.013,'ink',None,C)

def shell():
    s,z,h=a.door,a.sill,a.roof
    def bottom(q):return sect(a,q)[2]
    def top(q):return z
    def floor(q):return .916
    def ledge(q):return z-.015
    # A fixed sill runs between the shoulder of the wing struts and door hinge.
    for j,t in SIDES:
        if j>0:
            band(j,a.cow,s+1.96,bottom,top)
        else:
            p,q=s+.119,s+.897
            band(j,a.cow,p,bottom,top)
            band(j,p,q,bottom,floor)
            k='entry'
            b=side(j,(p+q)*.5,.916,.043)
            joint(k,b,F,rad(117),'cabin_doors',BODY,motion=[(0,0),(.46,0),(1,1)])
            band(j,p+.011,q-.011,lambda s:.927,lambda s:z-.007,'Lower door',k)
            for x in (p+.093,q-.097):
                pt=b+F*((p+q)*.5-x)
                boss('Door pivot',pt,F,.012,.142,'steel',k,BODY)
                pin('Door wing',pt,side(j,x,.945),.01,'steel',k,BODY)
                pin('Frame wing',pt,side(j,x,.899),.01,'steel',None,BODY)
            pad('Handle',side(j,p+.41,z-.101,.009),F,Y,U,.083,.014,.027,'ash',BODY,k)
            boss('Lock',side(j,p+.391,z-.101,.022),Y,.012,.01,'steel',k,BODY)
            p,q=s+1.241,s+1.833
            band(j,s+.897,p,bottom,top)
            def foot(x):return 1.026+.315*(x-p)
            band(j,p,q,bottom,foot)
            band(j,p,q,ledge,top)
            pt=side(j,p,foot(p),.023)
            ax=side(j,q,foot(q),.023)-pt
            joint('baggage',pt,ax,rad(-102),'cargo_aft',BODY)
            band(j,p+.011,q-.011,lambda s:foot(s)+.013,lambda s:z-.029,'Baggage door','baggage')
            boss('Baggage lock',side(j,p+.224,z-.078,.006),Y,.014,.021,'steel','baggage',BODY)
            for u in (.22,.492,.803):
                boss('Locking lug',pt+ax*u,ax.normalized(),.012,.067,'metal','baggage',BODY)
                pin('Hatch sill',pt+ax*u,side(j,mix(p,q,u),foot(mix(p,q,u))-.016),.011,'metal',None,BODY)
            band(j,q,s+1.96,bottom,top)
        window(j,t)
        p,q=s+1.96,a.tail+.019
        def shoulder(x):return z+(sect(a,x)[1]-z)*min(1,(x-p)*4)
        band(j,p,q,bottom,shoulder)
        # Keep the full arch of the cabin at the join, then ease into
        # the fabric ridge. Both loops use the exact rear roof stations.
        def ridge(x):
            h1=shoulder(x)
            d=max(0,(a.tail-x)/(a.tail-p))
            w=min(1,(x-p)/.709)
            f=.5-.5*cos(pi*w)
            rh=max(h1+.008,1.552+(h+.044-1.552)*d**1.22)
            row=[]
            for u in span(0,1,34):
                t=pi*(1-u)*.5
                b=side(j,x,h1).lerp(P(x,0,rh),.16*(1-u)+u)+U*(.024*d*sin(u*pi))
                # At the aft cabin seam, march from the lower shoulder up
                # the side wall, then round the skylight towards the ridge.
                row.append(P(x,j*side(1,x,rh-.044*d).y*sin(t),rh+.044*d*(cos(t)-1)).lerp(b,f))
            return row
        strip('Dorsal',[ridge(x) for x in span(p,q,90)],a.paint,BODY)
        def cheek(x):
            d=max(0,(a.tail-x)/(a.tail-p))
            f=.5-.5*cos(pi*min(1,(x-p)/.709))
            h1=shoulder(x)
            rh=max(h1+.008,1.552+(h+.044-1.552)*d**1.22)
            return [side(j,x,mix(h1,rh-.044*d,v)).lerp(side(j,x,h1).lerp(P(x,0,rh),.16*v),f) for v in span(0,1,14)]
        strip('Aft crown',[cheek(x) for x in span(p,q,90)],a.paint,BODY)
        strip('Skylight rail',[[side(j,x,h).lerp(P(x,j*mix(.354,side(1,s+1.96,h).y-.009,(x-s+.131)/2.091),h),u)
           for u in span(0,1,6)] for x in span(s-.131,s+1.96,50)],a.paint,BODY)

def interior():
    s,z,h=a.door,a.sill,a.roof
    pad('Floor',P(s+.483,0,.887),F,Y,U,.961,.253,.016,'ash',C)
    pad('Locker shelf',P(s+1.511,0,1.044),F,Y,U,.358,.19,.012,'metal',C)
    pad('Luggage bulkhead',P(s+1.938,0,1.371),F,Y,U,.016,.241,.335,'ash',C)
    pad('Soft bag',P(s+1.473,0,1.169),F,Y,U,.201,.177,.114,'seat')
    for j,t in SIDES:
        pin('V brace',P(s+1.259,j*.237,.92),P(s+1.898,j*.247,1.405),.012,'steel',None,C)
        pin('Floor tube',P(s-.364,j*.229,.89),P(s+1.176,j*.229,.88),.017,'metal',None,C)
        pin('Wing anchor',P(s+.934,j*.311,h-.01),P(s+1.272,j*.226,.917),.014,'steel',None,C)
        for l,r in ([(-.411,1.218)] if j>0 else [(-.411,.107),(.91,1.218)]):
            pin('Cabin belt',P(s+l,j*.361,z-.014),P(s+r,j*.361,z-.014),.013,'ash',None,C)
        pin('Arch',P(s+.232,j*.33,h-.018),P(s+1.081,-j*.331,h-.018),.01,'steel',None,C)
    for i in range(2):
        x=s+.174+i*.678
        p=P(x,0,1.129)
        for j,_ in SIDES:
            for q in (-.13,.13):pin('Chair mount',p+Y*j*.162+F*q,P(x-q,j*.166,.886),.011,'metal',None,C)
            rail('Belt',[p-F*.268+Y*j*.105+U*.439,p-F*.125+Y*j*.118+U*.242,p+Y*j*.202+U*.03],.021,'black',C)
            pad('Pedal',P(x-.361,j*.132,.998),F,Y,U,.024,.059,.072,'steel',C)
        pad('Seat base',p,F,Y,U,.208,.201,.059,'seat',C)
        pad('Backrest',p-F*.22+U*.217,F,Y,U-F*.224,.048,.219,.234,'seat',C)
        pad('Headrest',p-F*.284+U*.494,F,Y,U,.043,.134,.068,'ash',C)
        pad('Cushion',p+F*.025+U*.049,F,Y,U,.187,.182,.024,'ash',C)
        pin('Stick',P(x-.236,0,.891),P(x-.212,0,1.319),.012,'steel',None,C)
        pad('Grip',P(x-.213,0,1.348),F,Y,U,.019,.024,.064,'graphite',C)
        boss('PTT',P(x-.213,0,1.415),U,.01,.008,'fire',None,C)
    x=s-.34
    pad('Panel',P(x,0,z-.114),F,Y,U,.142,.323,.161,'black',C)
    pad('Glare shield',P(x,0,z+.029),F,Y,U,.163,.345,.018,'ash',C)
    for j in (-1,1):
        for i in (0,1):
            p=P(x+.147,j*.229,z-.046-i*.094)
            for l,b,m in [(.002,.043,'steel'),(.006,.041,'ink'),(.011,.036,'black')]:
                boss('Dial',p-F*l,F,b,.008,m,None,C,36)
            pin('Needle',p-F*.016,p-F*.016+U*.024+Y*.009*j,.002,'pearl',None,C)
    p=P(x+.148,0,z-.097)
    pad('Bezel',p,F,Y,U,.012,.141,.091,'ash',C)
    for i,m in enumerate(('bronze','teal')):
        pad('Display',p-F*.014+U*(i-.5)*.077,F,Y,U,.003,.121,.038,m,C)
    for i in range(13):
        pad('Switch',P(x+.151,.035*(i-6),z-.222),F,Y,U,.018,.009,.01,'metal' if i else 'fire',C)
