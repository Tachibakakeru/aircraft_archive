"""Extra NG D-EXNG. Level datum on the canopy rails, metres aft of spinner.
Factory side elevation and AMM ch. 6. Parked coordinates throughout.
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

QA=Path(__file__).resolve().parents[1]/'models_src/qa317/extra'
F,Y,U=[Vector(v) for v in [(1,0,0),(0,1,0),(0,0,1)]]
G=Vector((0,0,1))
C='cockpit'
BODY='fuselage'
@dataclass(frozen=True)
class Extra:
    L:float=7.11
    B:float=8.30
    H:float=2.52
    prop:float=1.98
    main:float=1.818
    track:float=.900
    radius:float=.178
    tread:float=.134
    hub:float=1.318
    axle:float=4.90
    att:float=math.asin((.687-.0625)/4.90)
    cow:float=1.554
    sill:float=1.423
    tail:float=6.314
    wing:float=2.016
    @property
    def tw(self):return self.main+self.axle*cos(self.att)+(self.radius-.0625)*sin(self.att)
    @property
    def tz(self):return self.radius+self.axle*sin(self.att)+(.0625-self.radius)*cos(self.att)

a=Extra()
TYPES={'extrang':a}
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


    for label,color,metal in [('ruby',(.886,.006,.012),.29),('alu',(.54,.566,.619),.48),
        ('shade',(.168,.214,.323),.44),('tint',(.052,.151,.215),.26)]:
        d.M[label]=c.material(label,color,metal)
    pane=d.M['tint']
    pane.diffuse_color[3]=.455
    pane.node_tree.nodes.get('Principled BSDF').inputs['Alpha'].default_value=.455
    pane.surface_render_method='DITHERED'

def lam(q,p):return math.copysign(abs(q)**p,q)

def wheel(p,key,r,b,j,solid=False):
    inner=.57 if solid else .36
    outline=[(inner,.39),(.68,.48),(.77,.50),(.845,.483),(.926,.418),(.979,.305),(.992,.251)]
    tread=[(1,-m) for m in span(-.20,.20,6)]
    if not solid:
        tread=[(1 if l!=0 else .976,u+l*.016) for u in (-.206,-.072,.072,.206) for l in (-1,0,1)]
        tread.reverse()
    shape=outline+tread+[(f,-w) for f,w in outline[::-1]]
    def band(n,cur,col):
        strip(n,[[p+r*f*(F*cos(t)+U*sin(t))+Y*(j*b*w) for t in span(0,tau,72)[:-1]] for f,w in cur],col,'gear',key,True)
    band('Solid tyre' if solid else 'Main tyre',shape,'black')
    band('Bead',[(inner+.043,-.4),(inner,-.38),(inner,.39),(inner+.05,.414),(inner-.06,.416)],'dural')
    boss('Hub',p,Y,(inner-.01)*r,b*.74,'metal',key)
    boss('Wheel cap',p+j*Y*b*.361,Y,r*.203,b*.20,'steel',key)
    for i in range(6):
        t=i*tau/6
        boss('Wheel nut',p+j*Y*b*.39+.284*r*(F*cos(t)+U*sin(t)),Y,.03*r,b*.074,'alloy',key,n=6)

def gear():
    for j,t in SIDES:
        p=P(a.main,j*a.track,a.radius)
        k='wheel_'+t
        joint(k,p,Y,tau*6,'wheels','gear')
        wheel(p,k,a.radius,a.tread,j)
        pin('Axle',p-j*Y*.171,p-j*Y*.041,.017,'metal')
        boss('Disc brake',p-j*Y*.083,Y,.066,.022,'ash')
        # Curved glass spring. Follow a bowed path instead of a straight rod.
        stations=[(0,.193,.814,.151,.151),(.16,.365,.719,.128,.12),(.48,.605,.563,.085,.092),
                  (.74,.722,.392,.037,.077),(1,.753,.182,.014,.062)]
        def row(f,t):
            y,z,back,w=c.profile(stations,f)
            return P(a.main+back+w*cos(t),j*(y+.018*sin(t)),z+.011*(1-f)*sin(t))
        strip('Glass spring',[[row(f,t) for t in span(0,tau,36)[:-1]] for f in span(0,1,46)],'ruby','gear',None,True,True)
        pad('Root gaiter',P(1.944,j*.244,.78),F,Y,U,.186,.097,.061,'ruby','gear')
        rail('Brake line',[row(f,pi-.31)+U*.005 for f in span(0,1,25)],.005,'graphite','gear')
        # Open bottom and hollow rear exit. The tire spins inside a fixed spat.
        curve=[(-.406,.017,.02,.223),(-.381,.075,.064,.227),(-.269,.139,.124,.235),
               (-.068,.162,.154,.241),(.058,.158,.156,.238),(.258,.138,.119,.235),
               (.37,.118,.095,.246),(.568,.083,.07,.281)]
        def fair(x,t,e=0):
            w,h,z=c.profile(curve,x)
            return P(a.main+x,j*(a.track+(w+e)*cos(t)),z+(h+e)*sin(t))
        def shell(l,h,t1,t2,col='ruby'):
            strip('Wheel spat',[[fair(x,t) for t in span(t1,t2,42)]+[fair(x,t,-.005) for t in span(t2,t1,42)]
                  for x in span(l,h,28)],col,'gear',None,True,True)
        shell(-.406,.568,-.752,pi+.752)
        shell(-.406,-.212,pi+.752,tau-.752)
        shell(.212,.568,pi+.752,tau-.752)
        boss('Spat fastener',fair(0,-.16),Y,.011,.011,'dural')
        rail('Spat perimeter',[fair(.568,t) for t in span(0,tau,51)],.004,'graphite','gear')
    p=P(a.tw,0,a.tz)
    top=p+G*.124+Vector((.070,0,0))
    root=P(6.129,0,.891)
    for j in (-1,1):
        p0=P(6.253,j*.038,.855)
        p1=top+Y*j*.058
        delta=(p1-p0).normalized()
        normal=delta.cross(Y).normalized()
        pin('Wire clevis',p0,p0+U*.042,.007,'metal')
        pin('Tail link',p0,p1,.003,'metal')
        rail('Tension spring',[p0.lerp(p1,.193+.56*f)+.009*(Y*cos(tau*18*f)+normal*sin(tau*18*f)) for f in span(0,1,180)],.002,'steel','gear')
        pin('Spring anchor',top+G*.007,p1,.007,'metal')
    strip('Tail spring',[[root.lerp(top+G*.02,t)-U*(.025*sin(pi*t))+Y*y+U*z
           for y,z in ((-.028,-.009),(.028,-.009),(.028,.009),(-.028,.009))]
           for t in span(0,1,36)],'metal','gear',None,True,True)
    boss('Kingpin',top,G,.021,.045,'metal')
    joint('fork',top,G,rad(30),'rudder','gear',motion=[(-1,-1),(0,0),(1,1)])
    boss('Fork race',top-G*.033,G,.021,.025,'dural','fork')
    for j,_ in SIDES:
        v=p+Y*j*.043
        rail('Fork',[v,v+G*.018,top+Y*j*.045-G*.046,top-G*.038],.008,'steel','gear','fork')
        boss('Axle bolt',v,Y,.013,.015,'metal','fork',n=8)
    joint('wheel_N',p,Y,tau*6*a.radius/.0625,'wheels','gear',parent='fork')
    wheel(p,'wheel_N',.0625,.05,1,True)

# Per-station half breadth, keel height and crown. Side elevation 12..919 x 24..346.
SECTIONS=[(1.554,.408,.778,1.613),(2.032,.418,.746,1.64),(2.56,.419,.759,1.847),
    (3.16,.423,.784,1.979),(3.61,.425,.803,2.005),(3.983,.413,.813,1.981),
    (4.296,.381,.834,1.936),(4.82,.334,.855,1.845),(5.63,.219,.878,1.694),
    (5.948,.167,.868,1.645),(6.17,.125,.827,1.53),(6.314,.077,.824,1.445)]

@lru_cache(None)
def sect(s):return c.profile(SECTIONS,s)

def bottom(s,t,e=0):
    w,b,h=sect(s)
    return P(s,(w+e)*lam(cos(t),.903),a.sill-(a.sill-b+e)*lam(max(0,sin(t)),.74 if s<4 else .74+.25*clamp((s-4)/2)))
def crown(s,t,e=0):
    w,b,h=sect(s)
    return P(s,(w+e)*cos(t),a.sill+(h-a.sill+e)*sin(t))
def flank(j,s,z,e=0):
    w,b,h=sect(s)
    if z>=a.sill:return P(s,j*(w*math.sqrt(max(0,1-((z-a.sill)/(h-a.sill))**2))+e),z)
    r=math.asin(min(1,((a.sill-z)/(a.sill-b))**(1/(.74+.25*clamp((s-4)/2)))))
    return P(s,j*(w*lam(cos(r),.903)+e),z)

def shell():
    # The main moulding is open above the longerons beneath the moving bubble.
    for j,t in SIDES:
        def flank_angle(s,f):
            q=math.asin(((a.sill-1.236)/(a.sill-sect(s)[1]))**(1/(.74+.25*clamp((s-4)/2))))
            return (pi if j<0 else 0)+j*(q*f if f<=1 else q+(pi/2-q)*(f-1))
        for lo,hi,col in ((0,1,'alu'),(1,2,'ruby')):
            strip('Body skin',[[bottom(s,flank_angle(s,f)) for f in span(lo,hi,44)]
                for s in span(a.cow,6.314,160)],col,BODY)
        for z,rise,end,col in ((1.241,0,-.014,'shade'),(1.13,-.014,-.13,'alu')):
            start=1.572 if col=='shade' else 3.112
            strip('Flash',[[flank(j,mix(start,6.314,f),z+f*mix(rise,end,t)+(1-f)*(-.017*t),.003)
                   for t in span(0,1,9)] for f in span(0,1,85)],col,BODY)
        # Map the registration onto a curved flank in short strips.
        for i,char in enumerate('D-EXNG'):
            stencil(char,lambda u,v: flank(j,4.851+j*((i-2.5)*.207+(u-.5)*(.12 if char=='-' else .176)-.061*(v-.5)),1.269+.241*v if char!='-' else 1.357+.027*v,.009),'prop',BODY)
        stencil('EXTRA',lambda u,v:flank(j,2.432+j*(u-.5)*.237,1.282+.039*v,.006),'shade',BODY)
        stencil('NG',lambda u,v:flank(j,2.432+j*(.217+(u-.5)*.154-.027*v),1.282+.085*v,.006),'ruby',BODY)
    # Spinner-facing firewall and tail closeouts.
    for s in (a.cow,6.314):
        strip('End former',[[p(x,t) for p in (bottom,crown)] for t in span(0,pi,64) for x in (s,)],'metal',BODY)
    low=2.381
    high=3.981
    def front(t):return low-.357*sin(t)
    def rear(t):return high+.331*sin(t)
    k='bubble'
    joint(k,P(low,-.457,a.sill+.005),F,rad(81),'cabin_doors','windshield')
    for l,h,mat,key,n,part in ((lambda t:a.cow,front,'alu',None,'Forward deck',BODY),
            (front,lambda t:front(t)+.03,'shade',k,'Front bow',C),
            (lambda t:front(t)+.03,lambda t:rear(t)-.035,'tint',k,'Perspex','windshield'),
            (lambda t:rear(t)-.035,rear,'alu',k,'Aft bow',C),
            (rear,lambda t:6.314,'alu',None,'Turtle deck',BODY)):
        strip(n,[[crown(mix(l(t)+(.004 if key else 0),h(t)-(.004 if key else 0),f),t)
                   +U*(.007 if key else 0) for t in span(0,pi,80)] for f in span(0,1,8 if 'bow' in n else 82)],mat,part,key)
    rail('Fixed seal',[crown(front(t)-.004,t) for t in span(0,pi,80)],.004,'metal','windshield')
    for i,fun in enumerate((front,rear)):
        rail('Hood seal',[crown(fun(t)+(.011 if not i else -.011),t)+U*.008 for t in span(0,pi,76)],.006,'graphite',C,k)
    for j,t in SIDES:
        def curve(s):return P(s,j*sect(s)[0],a.sill)
        for h,r,col,key in [(-.027,.026,'metal',None),(.021,.014,'alu',k)]:
            rail('Canopy rail',[curve(q)+U*h for q in span(low+.019,high-.019,52)],r,col,C,key)
        for s in ([2.552,3.344,3.82] if j<0 else [2.548,3.268]):
            p=curve(s)
            if j<0:
                q=P(s,-.457,a.sill+.005)
                boss('Canopy hinge',q,F,.011,.076,'metal',k,C)
                pin('Moving leaf',q,p+U*.023,.007,'steel',k,C)
                for sign in (-1,1):
                    pin('Hinge foot',q+F*sign*.028,p+F*sign*.028-U*.023,.006,'metal',None,C)
            else:
                pad('Latch base',p-U*.057,F,Y,U,.076,.017,.026,'metal',C)
                pad('Canopy latch',p-U*.05+Y*.018,F,Y,U,.056,.014,.009,'dural',C)
                pin('Release',p-Y*.003+U*.02,p-Y*.069+U*.084,.009,'maple',k,C)
    for i,fun in enumerate((front,rear)):
        for off,mat in ((.002,'prop'),(.01,'metal')):
            rail('Frame reveal',[crown(fun(t)+off*(1 if i else -1),t)-U*.004 for t in span(0,pi,84)],.006,mat,C)
    # Red on-axis flash over the deck.
    strip('Nose ribbon',[[crown(s,pi/2+q*(2.025-s),.002) for q in span(-.54,.54,15)]
        for s in span(a.cow,2.018,18)],'ruby',BODY)

def interior():
    def box(n,p,x,y,z,col):pad(n,p,F,Y,U,x,y,z,col,C)
    def dial(p,r):
        for off,f,mat in ((0,1,'metal'),(.007,.88,'black'),(.009,.78,'screen')):
            boss('Gauge',p-F*off,F,r*f,.007,mat,part=C,n=36)
        for t in span(0,tau,12)[:-1]:
            v=Y*cos(t)+U*sin(t)
            pin('Index',p-F*.014+v*.69*r,p-F*.014+v*.82*r,.00082,'pearl',part=C,n=6)
        pin('Needle',p-F*.015,p-F*.015+r*(.45*Y+.47*U),.0012,'ruby',part=C,n=8)
    box('Floor',P(3.108,0,1.074),.927,.29,.014,'black')
    box('Rear bulkhead',P(4.063,0,1.35),.021,.342,.247,'ash')
    # Carbon rear shelf and rear rollover arch under the aft deck.
    for s in (4.104,4.196):
        rail('Bow',[P(s,.336*cos(t),1.394+.444*sin(t)) for t in span(0,pi,48)],.023,'black',C)
    box('Locker lid',P(4.36,0,1.524),.291,.295,.018,'metal')
    for j,_ in SIDES:
        box('Side panel',P(3.113,j*.321,1.274),.924,.03,.144,'ash')
        box('Red insert',P(3.113,j*.296,1.319),.852,.011,.063,'claret')
    for rear,s in enumerate((2.762,3.669)):
        base=P(s,0,1.169)
        q=base+U*.03
        box('Cushion',q,.183,.216,.051,'ruby')
        back=q-F*.19+U*.277
        aft=U*.977-F*.213
        normal=F*.977+U*.213
        pad('Seat shell',back-F*.026,normal,Y,aft,.044,.244,.294,'prop',C)
        pad('Backrest',back+F*.011,normal,Y,aft,.039,.208,.268,'ruby',C)
        pad('Headrest',back+aft*.295,normal,Y,aft,.073,.127,.058,'black',C)
        for j,_ in SIDES:
            box('Bolster',q+Y*j*.208,.207,.044,.083,'ruby')
            # Twin diagonal seams form the diamond quilt.
            for i in range(-5,6):
                u=i*.067
                y0=max(-.156,-.202-u)
                y1=min(.156,.202-u)
                if y1>y0+.004:
                    pin('Sewing',*[back+normal*.051+Y*j*y+aft*(y+u) for y in (y0,y1)],.001,'champagne',None,C,7)
                    pin('Stitch',*[q+U*.052+Y*j*y+F*.69*(y+u) for y in (y0,y1)],.001,'champagne',None,C,7)
            pad('Webbing',back+normal*.058+Y*j*.119,normal,Y,aft,.009,.022,.228,'black',C)
            pad('Buckle',back+normal*.067+Y*j*.119-aft*.076,normal,Y,aft,.009,.027,.018,'metal',C)
        stick=base+.23*F
        pin('Column',stick-U*.081,stick+U*.271,.016,'black',None,C)
        boss('Stick grip',stick+U*.284,U,.024,.111,'ruby',part=C)
        for j in [-1,1]:
            boss('Switch',stick+U*.341+Y*j*.01,U,.006,.009,'metal',part=C)
            box('Pedal',P(s-.526,j*.119,1.154),.017,.076,.042,'metal')
        panel=P(s-.529,0,1.51)
        box('Panel',panel,.042,.289,.119,'black')
        for side in (-1,1):
            pin('Pedestal brace',panel+Y*.22*side-U*.051,panel+Y*.118*side-U*.435,.015,'ash',None,C)
            boss('Air vent',panel-F*.05+Y*side*.267-U*.071,F,.021,.018,'metal',part=C)
            boss('Vent',panel-F*.059+Y*side*.267-U*.071,F,.015,.009,'black',part=C)
        if rear:
            p=panel+U*.145
            box('Compass housing',p,.041,.054,.038,'prop')
            box('Card',p-F*.041,.004,.043,.022,'screen')
            for y in span(-.035,.035,5):box('Compass index',p-F*.046+Y*y,.001,.001,.012,'pearl')
        box('Centre console',panel-U*.217,.035,.107,.148,'ash')
        face=panel-F*.05
        if rear:
            box('G3X',face,.012,.14,.094,'prop')
            for sign,col in ((1,'teal'),(-1,'bronze')):
                box('Horizon',face-F*.014+U*.039*sign,.003,.125,.038,col)
            for z in span(-.054,.055,7):
                box('Horizon tick',face-F*.019+U*z,.001,.019 if z!=0 else .053,.0017,'pearl')
            box('Glare pad',panel+U*.124,.056,.194,.017,'ruby')
        else:dial(face,.074)
        for j in [-1,1]:
            for z in [.056,-.046]:
                dial(face+Y*j*.207+U*z,.044)
        for off in span(-.089,.089,8):
            boss('Switch',face-U*.135+Y*off,F,.006,.012,'fire',part=C)
        for i in range(3):
            p=P(s-.264+i*.081,.274,1.33)
            pin('Lever',p,p+U*.081,.006,'steel',part=C)
            boss('Lever handle',p+U*.086,Y,.018,.029,('pearl','maple','teal')[i],part=C)
