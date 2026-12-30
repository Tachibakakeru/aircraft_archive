"""ICON A5 S-LSA, three-blade configuration. Dimensions in metres.
POH ICA013115 B fig. 1-1, chapters 7/8, rigging references in fleet44_references.
Axes: s aft of bow, local y port, z above the tyre contact plane. Small fittings,
hull sections, well contours, hinge locations and links are photo approximations.
"""
from functools import lru_cache
from airframe_parts import *
from transport_parts import animate,braked_wheel,linear_gear_motion

FT=.3048
L,B,H=23*FT,34.8*FT,7.5*FT
F=.656
M=F+7.7*FT
TRACK=5.8*FT/2
SIDES=((1,'L'),(-1,'R'))
Y=(0,1,0)
Z=(0,0,1)
D=(1,0,0)
def X(s):return L/2-s
def P(s,y,z):return Vector((X(s),y,z))
def ease(a,b,n):return [a+(b-a)*(.5-.5*cos(t)) for t in span(0,pi,n)]
def path(rows):return [P(*p) for p in rows]
def blend(x):return min(1,max(0,x))
def curve(points,x):return c.profile(points,x)[0]
def rail(name,pts,width,mat,part,key=None):
    # Sweep an uninterrupted circular section normal to a curved centreline.
    rows=[]
    u=Vector((0,1,0))
    for i,p in enumerate(pts):
        w=(pts[min(len(pts)-1,i+1)]-pts[max(i-1,0)]).normalized()
        if abs(w.dot(u))>.998:u=Vector((0,0,1)) if abs(w.z)<.95 else Vector((1,0,0))
        v=w.cross(u).normalized()
        u=v.cross(w)
        rows.append([p+width*(u*cos(t)+v*sin(t)) for t in span(0,tau,12)[:-1]])
    strip(name,rows,mat,part,key,True,True)

# Two chines, spray rail, deep V step and the rising aft planing surface.
# s, half breadth, keel height, chine height, sheer at glass, crown
HULL=[(0,.012,.736,.743,.746,.75),(.063,.128,.66,.732,.76,.8),
 (.255,.267,.532,.72,.792,.893),(.451,.36,.463,.715,.817,.957),
 (.739,.454,.377,.697,.855,1.047),(1.026,.519,.338,.684,.883,1.186),
 (1.349,.58,.315,.661,.917,1.352),(1.785,.628,.303,.646,.937,1.529),
 (2.09,.637,.296,.626,.953,1.627),(2.427,.597,.29,.612,.967,1.655),
 (2.753,.537,.284,.602,.966,1.65),(2.848,.513,.275,.598,.962,1.643),
 (3.169,.452,.307,.596,.923,1.598),(3.342,.407,.312,.602,.869,1.461),
 (3.451,.39,.321,.603,.829,1.243),(3.494,.383,.326,.603,.781,.86),
 (3.546,.372,.334,.606,.698,.747),(3.866,.308,.358,.612,.666,.688),
 (4.541,.231,.41,.635,.706,.768),(5.171,.171,.493,.679,.823,.916),
 (5.706,.13,.579,.761,.915,1.05),(6.07,.112,.677,.809,.969,1.167),
 (6.403,.09,.767,.916,1.144,1.27),(6.673,.047,.84,1.003,1.168,1.304),
 (6.705,.013,.87,1.02,1.158,1.27)]
STEP=2.789
LO,HI,W=.241,1.104,.139
A,BACK=.757,2.026
@lru_cache(None)
def dims(s):return c.profile(HULL,s)
def lid(s,u,off=0):
    # Elliptical canopy with a pinched upper windscreen, rising to the intake.
    w,b,h,a,t=dims(s)
    ang=u*pi/2
    r=1-.104*sin(ang)**4*blend((s-.58)/.9)*blend((3.6-s)/.68)
    return P(s,(w*.958*r+off)*sin(ang),a+(t-a+off)*cos(ang))
def sidepanel(s,v,j,o=0):
    w,b,h,a,t=dims(s)
    return P(s,j*(w*(1-.042*v*v)+o),h+(a-h)*v)
def keel(s,y,after=False):
    w,b,h,a,t=dims(s)
    b+=.143*blend((5.223-s)/1.75) if after else 0
    return b+(h-b)*(.825*abs(y)/w+.175*(y/w)**2)
def bottom(s,y,after=False):
    z=keel(s,y,after)
    # Nose doors flush with the V. Locally straighten the hinge line.
    f=blend(min((s-.131)/.11,(1.33-s)/.226))*blend((.2-abs(y))/.061)
    return P(s,y,z+f*(.62-.165*s+.465*abs(y)-z))
def hull():
    for j,tag in SIDES:
        for u,v in [(0,LO),(LO,HI),(HI,STEP),(STEP,6.705)]:
            ss=[s for s,*_ in c.sampled(HULL,.036) if u<s<v]
            ss=[u,*ss,v]
            strip('V bottom',[[bottom(s,j*y,u==STEP) for y in span(W if u==LO else 0,dims(s)[0],21)]
                  for s in ss],'white','fuselage')
            strip('Upper chine',[[sidepanel(s,q,j) for q in span(0,1,16)] for s in ss],'white','fuselage')
        strip('Planing step',[[bottom(STEP,j*y,h) for y in span(0,dims(STEP)[0],32)]
                  for h in (False,True)],'control','fuselage')
        # Integral spray rails taper into the bow and break at the step.
        strip('Spray deflector',[[bottom(s,j*dims(s)[0]*.83)+Vector((0,j*.014*b,-.019*a))
              for a,b in ((0,-.46),(1,-.21),(.82,1),(-.15,1))] for s in span(.364,2.772,77)],'control','fuselage',None,True,True)
        strip('Sheer pinstripe',[[sidepanel(s,v,j,.0035) for v in (.087,.137)]
             for s in span(.022,3.341,102)],'crimson','fuselage')
        strip('Astra ribbon',[[sidepanel(s,v,j,.005) for v in (a,b)]
             for s,a,b in c.sampled([(.267,.801,.807),(1.5,.633,.696),(1.95,.589,.742),
              (2.482,.726,.98),(2.946,.976,.98)],.022)],'crimson','fuselage')
        strip('LED surround',[[lid(s,j*u,.006) for u in span(a,b,6)] for s,a,b in c.sampled([
            (.16,.577,.59),(.34,.488,.69),(.49,.48,.696),(.676,.514,.524)],.014)],'ink','fuselage')
        for i in range(6):
            s=.265+i*.043
            rail('LED', [lid(s,j*t,.014) for t in span(.548,.603,5)],.012,'lamp','fuselage')
    for u,v in [(0,A),(BACK,6.705)]:
        strip('Foredeck' if not u else 'Turtledeck',[[lid(s,q) for q in span(-1,1,54)]
              for s in [u,*[s for s,*_ in c.sampled(HULL,.028) if u<s<v],v]],'white','fuselage')
    strip('Bow paint',[[lid(s,t,.0045) for t in span(-v,v,20)]
          for s,v in c.sampled([(.002,.979),(.28,.361),(.518,.269),(.751,.186)],.016)],'crimson','fuselage')
    rail('Bow handle',path([(.019,-.052,.727),(.005,-.031,.715),(.005,.031,.715),(.019,.052,.727)]),.005,'steel','fuselage')
    for s in (0,6.705):
        loop=[lid(s,u) for u in span(-1,1,24)]+[sidepanel(s,0,1),bottom(s,0,s>1),sidepanel(s,0,-1)]
        mesh('End cap',loop,[tuple(range(len(loop)))],'white','fuselage')
    # Enclosed footwell, no solid layer below the opening.
    strip('Coaming',[[P(s,y*dims(s)[0]*.946,dims(s)[3]-.016) for y in (-1,1)]
           for s in [A,*span(.786,1.116,16)]],'ink','cockpit')
    strip('Cabin floor',[[P(s,y,.661) for y in (-.44,.44)] for s in [1.1,2.242]],'charcoal','cockpit')
    for s in (A-.004,BACK+.004):
        strip('Canopy frame',[[lid(s,t,o) for t in span(-1,1,44)] for o in [0,-.023]],'ink','cockpit')
    for j,tag in SIDES:
        rail('Sill',[sidepanel(s,.928,j,-.015) for s in span(A,BACK,43)],.011,'charcoal','cockpit')
        strip('Armrest',[[sidepanel(s,t,j,-.018) for t in span(.29,.92,9)] for s in span(1.03,BACK,24)],'charcoal','cockpit')

def canopy():
    # Hinged from the forward deck, with fixed quarter windows aft of the arch.
    k='canopy'
    a=P(A-.053,0,1.052)
    joint(k,a,Y,rad(51),'canopy','windshield')
    for s in (A+.007,BACK-.009):
        rail('Canopy arch',[lid(s,t) for t in span(-.995,.995,61)],.0055,'ink','windshield',k)
    for j,tag in SIDES:
        def glass(s,v):
            end=curve([(.762,.011),(.86,.444),(1.196,.884),(1.6,.97),(2.03,.968)],s)
            return lid(s,j*end*v)
        for u,v,mat in [(0,.946,'clear'),(.946,1,'ink')]:
            strip('Wraparound windscreen',[[glass(s,t) for t in span(u,v,29 if not u else 4)]
                  for s in span(A+.009,BACK-.011,84)],mat,'windshield',k)
        strip('Canopy apron',[[lid(s,j*t) for t in span(curve([(.762,.011),(.86,.444),(1.196,.884),
              (1.6,.97),(2.03,.968)],s),1,13)] for s in span(A+.009,BACK-.011,84)],'white','windshield',k)
        rail('Pillar',[lid(s,j*v,.004) for s,v in zip(span(1.716,1.966,28),span(.956,.068,28))],.009,'ink','windshield',k)
        rail('Window latch',[lid(1.924,j*u,-.018) for u in span(.77,.943,12)],.012,'silver','cockpit',k)
        pane('Rear quarter',lambda s,v,o:lid(s,j*v,o),
             [(2.038,.33),(2.368,.47),(2.162,.93),(2.04,.962)],'windshield',off=.009)
        rod('Canopy bearing',P(A-.053,j*.048,1.067),P(A-.053,j*.091,1.067),.014,'steel','cockpit')
        rod('Hinge link',P(A-.053,j*.066,1.067),lid(.836,j*.099,.006),.006,'trim','cockpit',k)
    rail('Upper header',[lid(BACK-.043,v,-.008) for v in span(-.341,.341,16)],.022,'ink','cockpit',k)

def cabin():
    # Analogue A5 instrument panel, side-by-side buckets, centre stack.
    def screen(name,s,y,z,w,h,t,r,mat):
        rows=[]
        for depth,scale in ((t,.88),(.6*t,1),(-.6*t,1),(-t,.88)):
            row=[]
            for i in range(4):
                for a in span(pi*i/2,pi*(i+1)/2,5):
                    row.append(P(s+depth,y+scale*((w-r)*(1 if i in (0,3) else -1)+r*cos(a)),
                              z+scale*((h-r)*(1 if i<2 else -1)+r*sin(a))))
            rows.append(row)
        strip(name,rows,mat,'cockpit',None,True,True)
    for j,tag in SIDES:
        y=j*.277
        for s,z,r,mat in [(1.687,.751,(.243,.217,.074),'charcoal'),(1.819,.901,(.124,.186,.167),'trim'),
               (1.908,1.041,(.082,.194,.17),'ink'),(1.957,1.21,(.059,.117,.081),'charcoal')]:
            oval('Sport seat',P(s,y,z),r,mat,'cockpit')
        for f in (-1,1):
            oval('Bolster',P(1.655,y+f*.153,.806),(.21,.046,.059),'trim','cockpit')
            rail('Belt',path([(1.966,y+f*.076,1.185),(1.813,y+f*.087,1.083),
                (1.737,y+f*.074,.862),(1.677,y,.806)]),.012,'crimson','cockpit')
        rail('Control column',path([(1.415,y,.689),(1.46,y,.823),(1.519,y,.902)]),.018,'trim','cockpit')
        oval('Stick grip',P(1.521,y,.943),(.028,.029,.069),'ink','cockpit')
        screen('Seat shroud',1.256,y,.881,.211,.116,.069,.057,'charcoal')
    screen('Centre console',1.49,0,.78,.068,.092,.331,.026,'trim')
    screen('Throttle slot',1.586,0,.875,.027,.006,.093,.004,'ink')
    rod('Power lever',P(1.526,0,.877),P(1.49,0,.957),.009,'steel','cockpit')
    rod('Throttle',P(1.49,-.042,.957),P(1.49,.042,.957),.018,'ink','cockpit')
    screen('Display bezel',1.334,-.011,.973,.108,.084,.023,.018,'ink')
    screen('LCD',1.36,-.011,.973,.091,.067,.004,.006,'display')
    for i in range(7):
        screen('Map data',1.365,-.02,.945+i*.008,.032+i*.004,.001,.001,.0006,'lamp')
    for i,(y,z,r) in enumerate([(.302,1.007,.053),(.203,.967,.041),(.396,.957,.044),
            (.291,.901,.035),(.209,.88,.027),(.38,.875,.026),(-.21,.959,.038),(-.308,.957,.04)]):
        for s,t,ratio,mat in [(1.206,1.34,1.17,'ink'),(1.34,1.345,1,'steel'),(1.345,1.349,.909,'dark')]:
            rod('Instrument bezel',P(s,y,z),P(t,y,z),r*ratio,mat,'cockpit',n=36)
        def point(a,f):return P(1.351,y+sin(a)*r*f,z+cos(a)*r*f)
        for a in span(-2.29,2.29,12):
            rod('Scale',point(a,.667),point(a,.838),.0016,'amber' if i==0 and a>1 else 'white','cockpit',n=6)
        rod('Needle',point(0,0),point(i*.74-1.25,.71),.002,'crimson','cockpit')
    for i in range(8):
        rod('Switch',P(1.319,-.178-i*.038,.851),P(1.343,-.178-i*.038,.857),.008,'red' if i==0 else 'steel','cockpit')
    strip('Rear bulkhead',[[P(2.047,t*.548,z) for t in (-1,1)] for z in (.65,.946)],'ink','cockpit')

def wheel(tag,s,y,r,w,parent):
    k='wheel_'+tag
    joint(k,P(s,y,r),Y,5*tau,'wheels','gear',parent)
    braked_wheel('Nose' if tag=='N' else 'Main',P(s,y,r),k,r,w)
    rod('Axle',P(s,y-w*.52-.054,r),P(s,y+w*.52+.054,r),.014,'steel','gear',parent)
    for i in (-1,1):
        q=y+i*(.52*w+.015)
        for t in span(0,tau,6)[:-1]:
            p=P(s+.275*r*sin(t),q,r+.275*r*cos(t))
            rod('Stud',p,p+Vector((0,i*.008,0)),.006,'trim','gear',k,8)
def nose():
    # Tapered well in the foredeck with separate pair of aft side doors.
    def skin(s,y):return bottom(s,y)
    for s in (LO,HI):
        strip('Well end',[[skin(s,y).lerp(P(s,y,.881),t) for y in span(-W,W,28)]
             for t in (0,1)],'ink','gear')
    strip('Well roof',[[P(s,y,.881) for y in (-W,W)] for s in (LO,HI)],'charcoal','gear')
    for j,tag in SIDES:
        strip('Well liner',[[skin(s,y).lerp(P(s,y,.881),t) for s in span(LO,HI,22)]
               for t in (0,1) for y in [j*W]],'charcoal','gear')
        # Narrow seats for the curved doors, clear of the caster as it
        # swings up. Follow the hull skin rather than a horizontal bar.
        strip('Side flange',[[skin(s,j*y)+Vector((0,0,.009)) for y in span(W-.019,W,7)]
              for s in span(.618,HI,26)],'charcoal','gear')
        strip('End flange',[[skin(s,j*y)+Vector((0,0,.01)) for y in span(0,W,20)]
              for s in (HI-.021,HI)],'charcoal','gear')
        k='aft_'+tag
        a,b=[skin(s,j*(W-.003)) for s in (LO,HI)]
        joint(k,a,b-a,rad(j*82),'gear','gear',motion=[(0,0),(.76,0),(1,1)])
        # Door local mesh authored in extended (open) pose.
        rot=Matrix.Rotation(rad(-j*82),3,b-a)
        strip('Aft door',[[a+rot@(skin(s,j*y)-a) for y in span(.001,W-.004,11)]
             for s in span(.624,HI-.006,16)],'white','gear',k)
        strip('Door rebate',[[a+rot@(skin(s,j*y)+Vector((0,0,z))-a) for y in span(.002,W-.025,16)]
              for s,z in [(.636,0),(.631,.004),(.611,.004)]],'trim','gear',k)
        for s in [.682,1.014]:
            rod('Door hinge',skin(s,j*W),skin(s+.049,j*W),.007,'steel','gear')
    k='apron'
    a=skin(LO+.009,0)
    joint(k,a,Y,rad(58),'gear','gear',motion=[(0,0),(.67,0),(1,1)])
    rot=Matrix.Rotation(rad(-58),3,Vector(Y))
    strip('Forward door',[[a+rot@(skin(s,y)-a) for y in span(-W+.006,W-.006,16)]
         for s in span(LO+.01,.618,16)],'white','gear',k)
    a=P(.332,0,.649)
    rod('Nose pin',P(.332,-.148,.649),P(.332,.148,.649),.02,'steel','gear')
    joint('gear_N',a,Y,rad(62),'gear','gear',motion=[(0,0),(.655,1),(1,1)])
    rod('Cast collar',P(.332,-.062,.649),P(.332,.062,.649),.029,'silver','gear','gear_N')
    strip('Forward leaf',[[P(s+.019*cos(t),.047*sin(t),z+.01*cos(t)) for t in span(0,tau,22)[:-1]]
          for s,z in c.sampled([(.332,.614),(.428,.408),(.522,.33)],.012)],'control','gear','gear_N',True,True)
    foot=P(.526,0,.288)
    rod('Caster head',P(.526,0,.341),foot,.028,'steel','gear','gear_N')
    joint('fork',foot,Z,rad(68),'steer','gear','gear_N')
    rod('Crown',P(.526,-.09,.286),P(.526,.09,.286),.017,'steel','gear','fork')
    for j,_ in SIDES:
        rail('Caster fork',path([(.526,j*.09,.286),(.543,j*.09,.229),(.656,j*.092,.126)]),.011,'steel','gear','fork')
    wheel('N',F,0,.126,.087,'fork')

# The horizontal main wheel recesses are open from below, unlike the bow.
SW=[(1.279,.492,.677,.744),(1.523,.797,.622,.758),(1.845,1.086,.6,.789),
    (2.101,1.188,.582,.802),(2.481,1.218,.555,.813),(2.887,1.2192,.535,.849),
    (3.105,1.217,.547,.844),(3.337,1.195,.557,.781),(3.649,1.109,.573,.633),
    (3.777,.929,.598,.61)]
def deck(s,j,y,up):
    w,b,t=c.profile(SW,s)
    u=max(0,(y-.32)/(w-.32))
    # Rounded gunwale, raised wheel blisters, recessed nonskid tread.
    lip=math.sqrt(max(0,1-u**7))
    crown=.055*math.exp(-((s-2.982)/.435)**2-((y-.94)/.149)**2)
    z=(b+t)*.5+lip*((t-b)*.5+crown if up else -(t-b)*.5)
    return P(s,j*y,z)
def sponson(j,tag):
    def well(s):
        v=abs(s-M)
        length=math.sqrt(max(0,.208**2-v*v))
        return .949-max(length,.351*blend((.128-v)/.044)),.949+length+.038*blend((.208-v)/.049)
    for s0,s1,hole in [(SW[0][0],M-.208,False),(M-.208,M+.208,True),(M+.208,3.777,False)]:
        ss=sorted(list(set(ease(s0,s1,46)+[s for s,*_ in SW if s0<s<s1]+[s for s in
            (M-.128,M-.084,M+.084,M+.128) if s0<s<s1])))
        def row(s,u):
            w=c.profile(SW,s)[0]
            a,b=(.32,w) if not hole else ((.32,well(s)[0]) if u==0 else (well(s)[1],w))
            return [deck(s,j,y,False) for y in ease(a,b,27)]
        for u in range(2 if hole else 1):
            strip('Seawing sole',[row(s,u) for s in ss],'white','fuselage')
        strip('Seawing',[[deck(s,j,y,True) for y in ease(.32,c.profile(SW,s)[0],48)] for s in ss],'white','fuselage')
        strip('Rub strip',[[deck(s,j,c.profile(SW,s)[0],True)+Vector((0,j*.002,v)) for v in (-.009,.009)]
              for s in ss],'crimson','fuselage')
        if hole:
            def ceiling(s,y):
                p=deck(s,j,y,True)
                return p-Vector((0,0,.019))
            for n in (0,1):
                strip('Wheel recess',[[deck(s,j,y,False),ceiling(s,y)] for s in ss for y in [well(s)[n]]],
                      'charcoal','gear')
            strip('Wheel recess roof',[[ceiling(s,y) for y in span(*well(s),17)] for s in ss],'charcoal','gear')
    for s in (SW[0][0],SW[-1][0]):
        strip('End rail',[[deck(s,j,y,h) for y in ease(.32,c.profile(SW,s)[0],31)] for h in (True,False)],'white','fuselage')
    strip('Non skid',[[deck(s,j,y,True)+Vector((0,0,.004)) for y in span(a,b,17)] for s,a,b in c.sampled([
         (1.726,.606,.632),(1.977,.664,.942),(2.195,.674,1.002),(2.411,.644,1.004),
         (2.587,.649,.913),(2.691,.676,.688)],.016)],'trim','fuselage')
    # Blend the trunnion into the boat body. The two cheeks support the
    # pin outside the leaf's swept width. Leave the centre of the slot open.
    for side in [-1,1]:
        stations=[(.068,.715,.412),(.092,.729,.416),(.153,.706,.461),(.233,.612,.503),
                  (.29,.482,.542),(.345,.392,.56)]
        def section(ds,edge,z):
            w=.344
            return [P(M+side*ds,j*(w+(edge-w)*.5*(1-cos(t))),
                      z+.036*(1+cos(t))+.113*max(0,-sin(t))+.011*math.cos(2*t))
                    for t in span(0,tau,36)[:-1]]
        strip('Castellated fillet',[section(*args) for args in c.sampled(stations,.011)],
              'control','fuselage',None,True,True)
    strip('Keel shoulder',[[P(M+ds,j*(.478+.145*cos(t)),.536+.101*sin(t))
          for t in span(0,tau,34)[:-1]] for ds in span(-.184,.184,14)],'white','fuselage',None,True,True)
    # Leaf swings the disc up into a recess. Gear remains visible underneath.
    k='gear_'+tag
    a=P(M,j*.666,.465)
    joint(k,a,D,j*pi/2,'gear','gear',motion=[(0,0),(.05,0),(.91,1),(1,1)])
    rod('Trunnion',P(M-.105,j*.666,.465),P(M+.105,j*.666,.465),.024,'steel','gear')
    for s in (M-.088,M+.088):
        rod('Stay',P(s,.666*j,.465),P(s,.657*j,.724),.014,'trim','gear')
    rod('Carrier',P(M-.067,.666*j,.465),P(M+.067,.666*j,.465),.031,'silver','gear',k)
    strip('Glass spring',[[P(M+r*cos(t),j*(y+.017*sin(t)),z+.006*sin(t)) for t in span(0,tau,22)[:-1]]
        for y,z,r in c.sampled([(.666,.465,.062),(.745,.361,.049),(.753,.274,.041),(.758,.18,.032)],.012)],
        'control','gear',k,True,True)
    rod('Disc brake',P(M,.755*j,.18),P(M,.778*j,.18),.072,'trim','gear',k,32)
    wheel(tag,M,j*TRACK,.18,.129,k)

# Inboard folding shaft and embedded root fitting. Extension is about 21 in.
ROOT=.96
TIP=B/2
SP=2.775
SZ=1.536
def wing(j,tag):
    def wingpoint(y,f,t):
        le,z,ch=c.profile([(0,2.131,1.534,1.322),(.961,2.131,1.536,1.322),(3.128,2.157,1.601,1.296),
            (4.822,2.204,1.674,.875),(5.032,2.241,1.684,.779),
            (5.246,2.347,1.635,.721),(TIP,2.535,1.595,.519)],y)
        if 3.133<y<4.984:
            # Straight outboard hinge. Ease the cuff on the LE, not along
            # the aileron hinge axis, or the centre bearing cuts the skin.
            hinge=(wingpoint(3.133,.794,0).lerp(wingpoint(4.984,.794,0),(y-3.133)/(4.984-3.133)))
            ch=(L/2-hinge.x-le)/.794
        camber=.018*ch*4*f*(1-f)
        return P(le+ch*f,j*y,z+camber+.032*(.5-f)+t*ch*d.naca(f,.137-.046*blend((y-2.92)/1.981)))
    def surface(name,ys,lo,hi,key,mat='white',part='wing',count=26):
        rows=[[wingpoint(y,f,v) for v in (1,-1)
             for f in (ease(lo,hi,count) if v==1 else ease(hi,lo,count))]
             for y in ys]
        socket=name=='Root rib' or name=='Main panel' and ys[0]<1
        strip(name,rows,mat,part,key,True,not socket and name!='Root cuff')
        if name=='Root cuff':
            p=P(SP-.145,j*(ROOT-.005),SZ)
            def throat(q):
                v=q-p
                return p+v/max(abs(v.x)/.224,abs(v.z)/.033)
            strip('Rail mouth',[rows[-1],[throat(q) for q in rows[-1]]],mat,part,None,True)
            strip('Rail sleeve',[[throat(q)-Vector((0,j*v,0)) for q in rows[-1]]
                  for v in (0,.304)],'trim',part,None,True)
        if socket:
            for y,row in zip([ys[0],ys[-1]],[rows[0],rows[-1]]):
                p=P(SP,j*y,SZ)
                if y<1:
                    strip('Socket wall',[row,[p+(q-p).normalized()*.034 for q in row]],mat,part,key,True)
                else:mesh('End rib',row,[tuple(range(len(row)))],mat,part,key)
    surface('Root cuff',span(.346,ROOT-.005,17),0,1,None)
    wp=P(SP,j*.937,SZ)
    root='root_'+tag
    slide(root,'wing_fold','wing',(0,j*.184,0),motion=[(0,0),(.2,1),(1,1)])
    rod('Spar rail',P(SP-.193,j*.605,SZ),P(SP-.193,j*.705,SZ),.012,'steel','wing',root)
    shoe='shoe_'+tag
    slide(shoe,'wing_fold','wing',(.132,0,0),root,[(0,0),(.75,0),(.933,1),(1,1)])
    rod('Rail socket',P(SP-.335,j*.719,SZ),P(SP-.149,j*.719,SZ),.018,'trim','wing',root)
    rod('Fore slide',P(SP,j*.719,SZ),P(SP-.23,j*.719,SZ),.009,'steel','wing',shoe)
    rod('Yoke',P(SP,j*.719,SZ),wp,.009,'trim','wing',shoe)
    def motion(a,b):
        return [(0,0),(a,0),(b,1),(1,1)]
    yaw='sweep_'+tag
    joint(yaw,wp,Z,rad(88.98*j),'wing_fold','wing',shoe,motion=motion(.45,.75))
    rod('Pivot eye',P(SP,j*.937,SZ-.014),P(SP,j*.937,SZ+.014),.014,'steel','wing',yaw)
    # Remaining travel slides inside the rotated socket when locked aft.
    pull='pull_'+tag
    slide(pull,'wing_fold','wing',(0,j*.349,0),yaw,[(0,0),(.2,1),(.75,1),(.933,0),(1,0)])
    rod('Wing spar',wp,P(SP,j*1.485,SZ),.012,'steel','wing',yaw)
    rod('Collar',P(SP,j*1.009,SZ),P(SP,j*1.052,SZ),.021,'steel','wing',pull)
    rise='lift_'+tag
    joint(rise,wp,D,j*rad(1.24),'wing_fold','wing',pull,motion=[(0,0),(.2,0),(.45,-1),(.933,-1),(1,0)])
    rod('Wing pin',P(SP-.018,j*1.026,SZ),P(SP+.018,j*1.026,SZ),.012,'trim','wing',rise)
    k='twist_'+tag
    joint(k,wp,Y,-pi/2,'wing_fold','wing',rise,motion=motion(.2,.45))
    surface('Root rib',span(ROOT,.979,4),.003,.983,k,'control')
    # Closing the butt joint around the sliding spar is a sliding fit.
    for f in [.22,.346,.559,.683]:
        for h in (-.026,.026):
            p=wingpoint(.961,f,0)+Vector((0,0,h))
            rod('Root bolt',p,p+Vector((0,j*.007,0)),.006,'trim','wing',k)
    for name,start,end,ch,angle in [('Flap',.98,3.124,'flaps',-30),('Aileron',3.133,4.984,'ailerons',25*j)]:
        surf=name.lower()+'_'+tag
        a,b=[wingpoint(y,.794,0) for y in (start,end)]
        joint(surf,a,(b-a)*j,rad(angle),ch,'wing',k,
              motion=(None if ch=='flaps' else [(-1,-.6 if j>0 else -1),(0,0),(1,1 if j>0 else .6)]))
        yy=span(start,end,32)
        surface('Main panel',yy,0,.77,k)
        surface(name,yy,.804,1,surf,'control','wing',13)
        # Circular leading edge concentric to the hinge. No flat window
        # through the slot when viewed square-on.
        def bullnose(y):
            p=a.lerp(b,(y-start)/(end-start))
            upper=wingpoint(y,.804,1)
            lower=wingpoint(y,.804,-1)
            root=wingpoint(y,.77,0)
            return [upper]+[p+Vector(((root.x-p.x-.004)*cos(t),0,(upper.z-lower.z)*.45*sin(t)))
                 for t in span(pi/2,-pi/2,17)]+[lower]
        knuckles=span(start+.13,end-.127,3)
        for a0,a1 in zip([start]+[t+.013 for t in knuckles],[t-.013 for t in knuckles]+[end]):
            strip('Rounded nose',[bullnose(y) for y in [a0,*[i for i in yy if a0<i<a1],a1]],
                  'control','wing',surf,True,True)
        for y in knuckles:
            p=wingpoint(y,.758,0)
            q=wingpoint(y,.826,-.56)
            # Visible bearing pivot in the slot, carried by folding panel.
            rod('Bracket',p,a.lerp(b,(y-start)/(end-start)),.006,'steel','wing',k)
            rod('Knuckle',q,a.lerp(b,(y-start)/(end-start)),.007,'trim','wing',surf)
    # Leading edge cuff, outboard step and wing tip handhold.
    for u,v,mat in [(3.144,3.195,'control'),(3.195,4.984,'white'),(4.984,5.13,'crimson')]:
        strip('Leading edge cuff',[[wingpoint(y,f,sign*1.083)+Vector((.024*(1-f/.24),0,0))
                   for sign in (1,-1) for f in (ease(.24,0,14) if sign==1 else ease(0,.24,14))]
                   for y in span(u,v,33 if v-u>.3 else 5)],mat,'wing',k,True,True)
    surface('Downturned cap',ease(4.991,TIP,24),0,1,k,'crimson','wingtip')
    q=P(2.871,j*(TIP-.016),1.623)
    oval('Handhold',q,(.087,.012,.025),'ink','wingtip',k)
    rod('Wing grip',q+Vector((.068,0,0)),q-Vector((.068,0,0)),.007,'steel','wingtip',k)
    oval('Navigation light',P(2.536,j*(TIP-.023),1.623),(.039,.023,.014),
          'red' if j>0 else 'green','wingtip',k)
    if j>0:
        for s in [2.282,2.37]:
            a=P(s,1.669,1.496)
            rod('Mirror stalk',P(s,1.669,1.548),a,.005,'ink','wing',k)
            oval('Gear mirror',a,(.043,.024,.009),'steel','wing',k)


def engine():
    # Cowling split along the intake sill. The top shell clears the exhaust
    # and prop flange as one removable cover. The engine is not a filled pod.
    outline=[(2.08,.211,1.594,1.456,1.71),(2.18,.304,1.642,1.428,1.798),
        (2.371,.349,1.694,1.412,1.861),(2.633,.367,1.709,1.398,1.88),
        (3.004,.353,1.702,1.41,1.873),(3.198,.318,1.68,1.413,1.851),
        (3.401,.202,1.66,1.46,1.812),(3.447,.133,1.653,1.51,1.798)]
    def cow(s,t,h=0):
        w,m,b,u=c.profile(outline,s)
        return P(s,(w+h)*math.sin(t),m+((u if cos(t)>=0 else b)-m+h*(1 if cos(t)>=0 else -1))*abs(cos(t)))
    ss=[s for s,*_ in c.sampled(outline,.017)]
    k='cap'
    slide(k,'engine_access','engine',(0,0,.528))
    for name,ts,key,mat in [('Cheeks',span(pi/2,1.5*pi,38),None,'white'),
                       ('Hood',span(-pi/2+.017,pi/2-.017,42),k,'white')]:
        strip(name,[[cow(s,t) for t in ts] for s in ss],mat,'engine',key)
        strip(name+' lining',[[cow(s,t,-.009) for t in ts] for s in ss],'charcoal','engine',key)
        for t in [ts[0],ts[-1]]:
            strip(name+' seam',[[cow(s,t,h) for s in ss] for h in (-.009,0)],'trim','engine',key)
        for s in (ss[0],ss[-1]):
            strip(name+' lip',[[cow(s,t,h) for t in ts] for h in (-.009,0)],'white','engine',key)
    strip('Intake',[[cow(2.087,t,-.008).lerp(P(2.087,.197*sin(t),1.644),w)
            for t in span(-1.02,1.02,41)] for w in [0,1]],'ink','engine',k)
    strip('Scoop',[[cow(s,t*width,.004) for t in span(-1,1,24)]
        for s,width in c.sampled([(2.089,1.416),(2.35,.94),(2.723,.515),(3.225,.003)],.021)],'crimson','engine',k)
    for j,_ in SIDES:
        strip('Cowl flash',[[cow(s,j*t,.006) for t in span(u,v,11)]
            for s,u,v in c.sampled([(2.622,1.531,1.55),(2.959,.811,1.53),(3.28,.556,1.412),
                                  (3.409,.584,.661)],.018)],'crimson','engine',k)
        for s in (2.298,2.559,2.925,3.25):
            oval('Fastener',cow(s,j*1.416,.007),(.009,.006,.009),'steel','engine',k)
    rod('Crankcase',P(2.523,0,1.637),P(3.256,0,1.637),.105,'trim','engine',n=32)
    for j,_ in SIDES:
        for s in [2.791+j*.017,3.023+j*.017]:
            for i in range(14):
                r=.092 if i%2 else .078
                rod('Cooling fins',P(s,j*(.078+.009*i),1.661),P(s,j*(.085+.009*i),1.661),r,'steel','engine',n=20)
            rod('Valve cover',P(s,j*.203,1.661),P(s,j*.246,1.661),.085,'ink','engine',n=24)
            rail('Manifold',path([(s,j*.188,1.692),(s,j*.175,1.752),(s-.034,j*.131,1.779),
                              (s-.113,j*.093,1.765)]),.023,'silver','engine')
            rail('Ignition cable',path([(s,j*.243,1.71),(s-.083,j*.21,1.766),(2.675,j*.131,1.717)]),.006,'red','engine')
            rail('Exhaust',path([(s,j*.211,1.638),(s,j*.27,1.571),(3.108,j*.26,1.564),
                                  (3.347,j*.284,1.548)]),.023,'bronze','engine')
        rod('Injection rail',P(2.608,j*.13,1.733),P(3.146,j*.13,1.733),.022,'ink','engine')
    h=1.667
    rod('Gearbox',P(3.175,0,h),P(3.437,0,h),.122,'trim','engine',n=32)
    rod('Hub flange',P(3.438,0,h),P(3.538,0,h),.086,'steel','engine',n=32)
    prop='pusher'
    spin(prop,P(3.589,0,h),(-1,0,0),264,'engine')
    rod('Prop shaft',P(3.529,0,h),P(3.653,0,h),.071,'trim','engine',prop,n=32)
    strip('Pusher spinner',[[P(s,r*cos(t),h+r*sin(t)) for t in span(0,tau,48)[:-1]] for s,r in
          c.sampled([(3.575,.12),(3.697,.117),(3.817,.083),(3.90,.039),(3.942,.004)],.013)],'smoke','engine',prop,True,True)
    for i in range(3):
        # 68 in diameter. Park one blade pointing down, leaving the T-tail
        # as the reference for ground height. The turning disc is taller.
        a=-pi/2+i*tau/3
        def blade(q):
            r=.8636*q
            beta=rad(41-29*q)
            f,w=c.profile([(.071,0,.032),(.31,-.015,.062),(.62,-.007,.057),
                           (.893,.034,.038),(.986,.061,.02),(1,.066,.006)],q)
            row=[]
            for t in span(0,tau,22)[:-1]:
                y=f+w*(cos(t)*cos(beta)-.124*sin(t)*sin(beta))
                dx=w*(cos(t)*sin(beta)+.124*sin(t)*cos(beta))
                radius=math.sqrt(r*r-y*y)
                row.append(P(3.598+dx,radius*cos(a)-y*sin(a),h+radius*sin(a)+y*cos(a)))
            return row
        for u,v,mat in [(.084,.86,'ink'),(.86,.875,'white'),(.875,.908,'ink'),
                         (.908,.929,'white'),(.929,1,'ink')]:
            strip('Sensenich blade',[blade(t) for t in span(u,v,32 if u<.2 else 7)],mat,'engine',prop,True,True)
    for s,y,z in [(2.832,0,1.879),(3.124,.051,1.861)]:
        rod('Whip base',P(s,y,z-.004),P(s,y,z+.036),.009,'white','engine',k)
        rod('Antenna',P(s,y,z),P(s+.091,y,z+.311 if s<3 else z+.187),.004,'steel','engine',k)

def tail():
    # The A5's rudder descends below the fin trailing edge. Its lower fairing
    # sits above the narrow tail boom and the pair of low strakes.
    spec=[(.873,5.13,6.41,.087),(.998,5.237,6.664,.107),
        (1.144,5.364,6.696,.116),(1.84,5.817,6.699,.107),
        (2.095,5.982,6.698,.084),(2.226,6.156,6.659,.057)]
    def vp(z,t):
        a,b,r=c.profile(spec,z)
        f=.5-.5*cos(t)
        return P(a+(b-a)*f,r*sin(t)*(1-.381*f),z)
    strip('Swept fin',[[vp(z,t) for t in span(0,tau,52)[:-1]] for z,*_ in c.sampled(spec,.035)],
          'white','vstab',None,True,True)
    def tailplane(y,t):
        lead,h=c.profile([(0,5.943,2.2321),(1.448,6.312,2.217),(1.621,6.391,2.206),
                          (1.689,6.474,2.184),(1.70688,6.528,2.17)],abs(y))
        f=.5-.5*cos(t)
        return P(lead+(6.665-lead)*f,y,h+.062*sin(t)*(1-.35*blend((abs(y)-.69)/.896))*(1-.73*f**2))
    for j,tag in SIDES:
        for a,b,mat in [(0,1.182,'white'),(1.182,1.70688,'crimson')]:
            strip('T tail tip' if a else 'T tail',[[tailplane(j*y,t) for t in span(0,tau,44)[:-1]]
                 for y in ease(a,b,23)],mat,'hstab',None,True,True)
        rod('Tip latch',P(6.469,j*1.039,2.212),P(6.469,j*1.039,2.135),.011,'trim','hstab')
        oval('Latch fairing',P(6.469,j*1.039,2.168),(.045,.026,.026),'white','hstab')
        foil('Ventral strake',[(P(s,j*y,z),ch) for y,s,z,ch in
             [(.085,5.974,.888,.924),(.318,6.087,.919,.723),(.91,6.36,.993,.266),
              (.957,6.414,1.008,.123)]],(-1,0,0),(0,0,1),'crimson','vstab',tc=.085)

        # Swept three-lobed tail motif, conforming to the fin.
        for theta in (0,tau/3,-tau/3):
            def mark(dq,v):
                ds=dq*cos(theta)+v*sin(theta)
                z=1.708+dq*sin(theta)-v*cos(theta)
                a,b,r=c.profile(spec,z)
                f=(6.183+ds-a)/(b-a)
                return P(6.183+ds,j*(.004+r*2*math.sqrt(max(0,f*(1-f)))*(1-.381*f)),z)
            strip('Tail mark',[[mark(t,v) for v in span(a,b,6)] for t,a,b in c.sampled([
                     (.012,-.028,.014),(.093,-.04,.017),(.247,-.004,.005)],.008)],'trim','vstab')
    for z in (1.362,1.604,1.845,2.039):
        rod('Post',P(6.552,0,z),P(6.72,0,z),.013,'steel','vstab')
    # ICA013115 B p.4-4: slight right spring bias. 1 degree is illustrative.
    joint('rudder',P(6.725,0,1.546),Z,rad(14),'rudder','vstab',motion=[(-1,-11/14),(0,1/14),(1,1)])
    strip('Rudder',[[P(s+(e-s)*(.5-.5*cos(t)),r*sin(t)*(1+.53*cos(t)),z)
          for t in span(0,tau,36)[:-1]] for z,s,e,r in c.sampled([
          (1.192,6.952,6.965,.004),(1.242,6.834,6.979,.016),(1.323,6.71,6.987,.028),
          (1.526,6.71,7.003,.03),(1.933,6.71,7.004,.028),(2.065,6.71,6.931,.027),
          (2.139,6.716,6.801,.012)],.018)],'white','vstab','rudder',True,True)
    oval('Tail lamp',P(6.987,0,1.753),(.0234,.034,.055),'lamp','vstab','rudder')
    # One elevator with centre trim tab and outboard tip caps.
    joint('elevator',P(6.713,0,2.211),Y,rad(19),'elevators','hstab',motion=[(-1,-21/19),(0,0),(1,1)])
    for y in (-1.36,-.42,.42,1.36):
        rod('Fork shoe',P(6.559,y,2.211),P(6.718,y,2.211),.011,'trim','hstab')
    for lo,hi,end in [(-1.685,-.414,7.005),(-.409,.409,6.878),(.414,1.685,7.005)]:
        strip('Elevator',[[P(6.691+(end-6.691)*(.5-.5*cos(t)),y,2.211+.025*sin(t)*(1+.48*cos(t)))
               for t in span(0,tau,30)[:-1]] for y in span(lo,hi,14)],'white','hstab','elevator',True,True)
    joint('pitch_tab',P(6.893,0,2.21),Y,rad(13),'trim','hstab','elevator')
    foil('Tab',[(P(6.916,y,2.21),.116) for y in (-.403,0,.403)],(-1,0,0),Z,'control','hstab','pitch_tab',.147)
    for y in (-.311,.311):
        rod('Tab pin',P(6.865,y,2.21),P(6.904,y,2.21),.005,'trim','hstab','elevator')
    # Below the aft hull the pedal linkage also steers a retractable blade.
    a=P(5.072,0,.427)
    rod('Rudder post',P(5.072,0,.447),P(5.072,0,.564),.019,'trim','fuselage')
    joint('tiller',a,Z,rad(28),'rudder','vstab')
    rod('Water yoke',P(5.072,-.035,.427),P(5.072,.035,.427),.026,'steel','vstab','tiller')
    joint('water_blade',a,Y,rad(-67),'water','vstab','tiller',motion=[(0,0),(1,1)])
    strip('Water rudder',[[P(s,r*sin(t),z+b*cos(t)) for t in span(0,tau,24)[:-1]]
          for s,z,b,r in c.sampled([(5.061,.422,.012,.011),(5.146,.417,.048,.014),
           (5.345,.439,.066,.012),(5.466,.464,.057,.011),(5.499,.474,.016,.008)],.014)],
          'white','vstab','water_blade',True,True)

LABELS={
'gear':('起落架','Landing gear','降着装置'),'wheels':('機輪','Wheels','車輪'),
'steer':('前輪偏轉','Nose caster','前輪の首振り'),
'canopy':('座艙罩','Canopy','キャノピー'),
'wing_fold':('折疊機翼','Wing fold','主翼折り畳み'),
'flaps':('襟翼','Flaps','フラップ'),'ailerons':('副翼','Ailerons','補助翼'),
'elevators':('升降舵','Elevator','昇降舵'),'rudder':('方向舵','Rudder','方向舵'),
'trim':('俯仰配平','Pitch trim','ピッチトリム'),
'water':('水舵伸出','Lower water rudder','水中舵展開'),
'engine_access':('拆卸引擎上蓋','Engine cover','エンジン上部カウル')}

def run_demo():
    end=animate()
    for r in d.RIG.values():
        if r['channel'] not in ('wing_fold','water'):continue
        ob=r['object']
        ob.animation_data_clear()
        steps=r['motion']
        track=[(0,0)]+[(2.5+t,v) for t,v in steps]+[(5-t,v) for t,v in reversed(steps)]
        c.keyframe_joint(r,track)
        if 'travel' in r:
            for t,v in track:
                ob.location=Vector(r['pivot'])+Vector(r['travel'])*v
                ob.keyframe_insert('location',frame=1+round(60*t))
        linear_gear_motion(ob)
    return end

def build():
    reset(L,'white')
    for k,rgb in dict(crimson=(.8,.012,.027),steel=(.464,.51,.566),control=(.789,.837,.886),
                     rubber=(.019,.023,.031),trim=(.214,.249,.292),bronze=(.31,.19,.126),
                     lamp=(.836,.94,1),clear=(.018,.046,.085),charcoal=(.076,.088,.116),
                     display=(.036,.314,.471)).items():
        d.M[k]=c.material(k,rgb,.53 if k=='steel' else .138)
    glass=d.M['clear']
    glass.diffuse_color[3]=.592
    glass.surface_render_method='BLENDED'
    glass.node_tree.nodes.get('Principled BSDF').inputs['Alpha'].default_value=.592
    hull()
    cabin()
    canopy()
    nose()
    for j,tag in SIDES:
        sponson(j,tag)
        wing(j,tag)
    engine()
    tail()

    for ob in d.OBJECTS:
        ob['modelLabel']=True
        if ob.get('joint') and ob['partId']!=d.RIG[ob['joint']]['part']:
            ob['detailPart']=ob['partId']
    prepare_skin()
    options=dict(batch=312,revision=4,wheelRadius=.18*12/L,wheelCycleTurns=5,
              engines=1,propellerBlades=3,takeoffFlaps=0,viewExtent=round(6.1*B/L,3),
              fixedGear=False,tailwheel=False,concept=False,foldForStorage=True,
              movingAnchors=dict(wing='twist_L',wingtip='twist_L',gear='wheel_L',windshield='canopy'),
              movingLights=['twist_L','twist_R'],
              equipmentViews=[dict(control='rudder',fixedYaw=True,point=[-5.86,2.8,0],
                  camera=[-1.56,.55,2.4],label=dict(zh='彈簧回中略偏右（示意）',
                  en='Spring center · slight right bias (illustrative)',ja='ばね中立位置はやや右（模式）'))])
    anchors=dict(cockpit=P(1.79,.543,1.15),windshield=P(1.333,.276,1.331),
             fuselage=P(2.238,.938,.762),gear=P(M,.987,.18),engine=P(3.28,.284,1.783),
             wing=P(2.738,3.04,1.57),wingtip=P(2.744,5.21,1.681),
             vstab=P(6.263,.077,1.801),hstab=P(6.422,1.264,2.179))
    controls=[(k,tr(*v),-1 if k in ('ailerons','elevators','rudder','trim','steer') else 0)
              for k,v in LABELS.items() if any(r['channel']==k for r in d.RIG.values())]
    d.export_model('icona5','icona5','SKY ARCHIVE / ICON A5 1510 lb Sensenich / ICA013115 B',
                   controls,anchors,run_demo,takeoff=options)
if __name__=='__main__':build()
