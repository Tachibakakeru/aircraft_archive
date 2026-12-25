"""Beechcraft King Air 260 / 360 / 360ER. SI, s aft of radome.
See models/blender/README.md for type drawings, photographs and limits.
The 360ER depicts the optional large door, not the belly sensor option.
"""
import sys
from functools import lru_cache
from airframe_parts import *
from transport_parts import braked_wheel,animate
from build_baron import eased,hinged_panel

MODEL=sys.argv[-1]
SHORT=MODEL=='kingair260'
ER=MODEL=='kingair360er'
assert MODEL in ('kingair260','kingair360','kingair360er')
# Overall length, height, wheelbase, propeller radius and cabin windows.
L,H,WB,PR,COUNT={
    'kingair260':(13.36,4.57,4.55,1.1811,5),
    'kingair360':(14.22,4.37,4.95,1.3335,7),
    'kingair360er':(14.22,4.37,4.95,1.3335,7)
}[MODEL]
B=17.65
STRETCH=L-13.36
NOSE=.477
MAIN=NOSE+WB
Y=2.615
Z=1.618 if SHORT else 1.695
PROP=MAIN-(3.518 if SHORT else 3.657)
ACCENT='navy' if SHORT else 'ink' if ER else 'crimson'
SIDES=((1,'L'),(-1,'R'))
N0,N1,NW=.344,2.319,.207
M0,M1,MW=MAIN-1.504,MAIN+.231,.34 if ER else .335
D0=6.623+STRETCH
D1=D0+.704
D2=D1+.641 if ER else D1
DOOR=(D0,D2,1.197,2.531)
END=L-1.562

def X(s):return L/2-s
def P(s,y,z):return Vector((X(s),y,z))

# The cockpit does not scale with the extra two window bays. The wing
# moves by the wheelbase difference and the aft pressure bulkhead by .86.
BODY=[(0,.009,1.388,1.41),(.04,.113,1.312,1.489),(.143,.207,1.243,1.556),
      (.344,.31,1.178,1.643),(.578,.398,1.121,1.712),(.886,.495,1.061,1.785),
      (1.335,.594,1.011,1.89),(1.895,.687,.977,1.982),(2.017,.712,.972,2.019),
      (2.425,.745,.945,2.331),(2.792,.769,.936,2.585),(3.116,.792,.916,2.671),
      (3.372,.803,.906,2.689),(4.57,.804,.901,2.688)]
BODY.extend((s+STRETCH,w,k,t) for s,w,k,t in [
      (6.505,.802,.916,2.679),(7.028,.799,.947,2.663),(7.405,.783,.998,2.649),
      (7.961,.733,1.114,2.624),(8.711,.649,1.299,2.575),(9.447,.54,1.481,2.528),
      (10.134,.432,1.639,2.483),(10.736,.317,1.793,2.434),
      (11.275,.192,1.924,2.374),(11.586,.098,2.025,2.294),(11.798,.012,2.16,2.184)])
@lru_cache(None)
def ring(s):
    w,k,t=c.profile(BODY,s)
    line=1.178-.241*(s-N0)/(N1-N0)
    f=max(0,min(1,(s-.114)/.23,(2.67-s)/.35))
    return w,line*f+k*(1-f),t
def width(s,z):
    w,k,t=ring(s)
    return w*max(0,1-abs((z-k)*2/(t-k)-1)**2.21)**(1/2.21)
def wall(s,z,side,h=0):return P(s,side*(width(s,z)+h),z)
def keel(s,y):
    w,k,t=ring(s)
    return .5*(t+k-(t-k)*(1-min(1,abs(y/w))**2.21)**(1/2.21))
def chine(s):
    # Distinctive flowing black/red sweep and Crimson Edition waterline.
    if ACCENT=='crimson':
        return c.profile([(0,1.4),(.52,1.44),(2,1.53),(4.1,1.662),(8.1,1.755),
                          (10.8,1.979),(END,2.172)],s)[0]
    return c.profile([(0,1.4),(.5,1.341),(1.986,1.377),(3.556,1.583),
        (5.415+STRETCH,1.604),(7.056+STRETCH,1.895),(8.251+STRETCH,1.812),
        (9.79+STRETCH,1.854),(11.07+STRETCH,2.084),(END,2.172)],s)[0]
def paint(side,a,b,key=None):
    for off,hue,thick in [(-.116,'steel',.015),(-.075,'ink',.019),(-.019,'crimson',.028),(.03,ACCENT,.018)]:
        def paint_at(s,t,h):
            fade=min(1,s/.97,(END-s)/1.42)
            return wall(s,chine(s)+t*fade,side,.0064)
        patch('Pinstripe',paint_at,a,b,off-thick,off+thick,hue,'fuselage',key,
              ns=max(5,math.ceil((b-a)/.054)),nt=3)
def shell(side):
    a,b,k,t=DOOR
    stops=[0,N0,N1,a,b,END]
    for u,v in zip(stops,stops[1:]):
        def bottom(s):return keel(s,NW) if u==N0 else ring(s)[1]
        def roof(s):return ring(s)[2]
        def belt(s):return max(bottom(s)+.002,min(roof(s)-.002,chine(s)+.023))
        def upper(s):return min(roof(s)-.001,chine(s)+.142*min(1,s/.97,(END-s)/1.42))
        if side>0 and u==a:
            zones=[(bottom,lambda _:k,'white'),(lambda _:t,roof,ACCENT if ACCENT=='crimson' else 'white')]
        else:
            paint(side,u,v)
            zones=[(bottom,belt,'white'),(belt,upper,ACCENT),(upper,roof,ACCENT if ACCENT=='crimson' else 'white')]
        for lo,hi,mat in zones:
            strip('Pressure shell',[[wall(s,z,side) for z in eased(lo(s),hi(s),9 if hi==upper else 24)]
                      for s in span(u,v,math.ceil((v-u)/(.042 if u<N1 else .068)))],mat,'fuselage')
    for s in (0,END):
        w,lo,hi=ring(s)
        strip('End cap',[[wall(s,z,side),P(s,0,z)] for z in eased(lo,hi,12)],'white','fuselage')
    strip('Radome reveal',[[wall(s,z,side,.003) for z in eased(keel(s,NW),ring(s)[2],27)]
                      for s in (.653,.662)],'steel','cockpit')
    # Six individual sections over the cockpit shell, including the
    # very narrow triangular quarter light between pilot and forward glass.
    def canopy(s,t,h):
        w,k,top=ring(s)
        def sp(x):return math.copysign(abs(x)**(2/2.21),x)
        return P(s,side*(w+h)*sp(sin(t)),(top+k)/2+((top-k)/2+h)*sp(cos(t)))
    pane('Front windshield',canopy,[(2.018,.025),(2.163,.899),(2.728,.807),(2.637,.025)],
        'windshield',off=.014,radius=.093)
    for name,q in [('Quarter pane',[(2.242,2.001),(2.609,1.995),(2.609,2.291),(2.56,2.268)]),
                   ('Side window',[(2.672,1.99),(3.171,1.993),(3.052,2.35),(2.68,2.361)])]:
        pane(name,lambda s,z,h:wall(s,z,side,h),q,'cockpit',radius=.29,off=.019)
    tube('Wiper',[canopy(2.157,.899,.027),canopy(2.097,.558,.038),canopy(2.091,.341,.039)],.009,'ink','cockpit')
    tube('Wiper blade',[canopy(2.105,.61,.044),canopy(2.064,.359,.044),canopy(2.048,.079,.044)],.009,'trim','cockpit')
    for i in range(COUNT):
        s=(3.891+i*.538) if SHORT else (3.968+i*.519)
        porthole(side,s,2.143-.007*i,.199,.199)
    if not ER or side<0:porthole(side,7.835+STRETCH,2.061,.204,.132)
    for s in (1.014,1.154):
        for u in range(4):
            x=s+u*.023
            strip('Avionics vent',[[wall(v,z,side,.008) for z in span(1.46,1.578,6)]
                    for v in (x,x+.009)],'trim','cockpit')
    tube('Pitot',[wall(1.422,1.316,side),wall(1.393,1.286,side,.129),
                  wall(1.393,1.286,side,.129)+Vector((.201,0,0))],.014,'steel','cockpit')
def porthole(side,s,z,w,h,key=None):
    for name,a,b,mat in [('Bezel',1.04,.955,'steel'),('Seal',.955,.893,'rubber'),('Cabin glazing',.893,.003,'glass')]:
        strip(name,[[wall(s+u*w*cos(t),z+u*h*sin(t),side,.009+.005*(1-u))
               for t in span(0,tau,36)[:-1]] for u in span(a,b,8 if a<.9 else 2)],mat,'fuselage',key,True)

def cabin():
    a,b,k,t=DOOR
    def face(s,z,depth=0):return wall(s,z,1,depth)
    for s in (a,b):
        strip('Jamb',[[face(s,z),face(s,z,-.036)] for z in span(k,t,20)],'ink','fuselage')
    for z in (k,t):
        strip('Sill',[[face(s,z),face(s,z,-.044)] for s in span(a,b,20)],'steel','fuselage')
    def skin(u,v,lo,hi,key):
        for l,h,mat in ((lo,hi,'white'),(lo+.005,hi-.005,'trim')):
            r=.0 if mat=='white' else -.025
            strip('Compound door',[[face(s,z,r) for z in span(l,h,28)] for s in span(u,v,16)],mat,'fuselage',key)
        for s in (u,v):
            strip('Edge',[[face(s,z,r) for r in (0,-.025)] for z in span(lo,hi,28)],'steel','fuselage',key)
        for z in (lo,hi):
            strip('Lip',[[face(s,z,r) for r in (0,-.025)] for s in span(u,v,20)],'steel','fuselage',key)
        if lo<1.655 and hi>2.043:
            paint(1,u+.002,v-.002,key)
            def color(s,f,h):
                l=chine(s)
                return face(s,l+.029+f*((hi-l-.029) if ACCENT=='crimson' else .116),.004)
            patch('Door livery',color,u,v,0,1,ACCENT,'fuselage',key,ns=16,nt=14)
    carrier=None
    if ER:
        carrier='freight'
        joint(carrier,P(a,.684,t+.026),(1,0,0),rad(109),'main_cargo','fuselage')
        skin(D1+.007,b-.012,k+.012,t-.012,carrier)
        porthole(1,D1+.307,2.051,.154,.15,carrier)
        for z0,z1 in [(k+.009,k+.044),(t-.05,t-.009)]:
            skin(a+.01,D1+.007,z0,z1,carrier)
        for s in (a+.05,D1+.12,b-.202):
            rod('Load hinge',P(s,.684,t+.026),P(s+.126,.684,t+.026),.017,'silver','fuselage',carrier)
        k,t=k+.057,t-.066
    else:
        k,t=k+.013,t-.013
    joint('stair',P(a,.749,k-.012),(1,0,0),rad(-139),'cabin_doors','fuselage',carrier)
    skin(a+.013,D1-.009,k,t,'stair')
    if ER:porthole(1,a+.35,2.051,.154,.15,'stair')
    for s in (a+.058,D1-.066):
        strip('Side stringer',[[face(s+u,z,h) for u,h in [(-.022,-.025),(-.022,-.083),(.022,-.083),(.022,-.025)]]
             for z in span(k+.066,t-.167,25)],'steel','fuselage','stair',True,True)
        rod('Stair pivot',P(s-.041,.749,k-.012),P(s+.041,.749,k-.012),.015,'silver','fuselage','stair')
        rod('Stair arm',P(s,.749,k-.012),face(s,k+.081,-.049),.013,'steel','fuselage','stair')
    for level in (.182,.455,.729,1.004):
        z=k+level
        v=min(width(a+.079,z),width(D1-.08,z))-.07
        for mat,bottom,top in [('steel',0,.032),('ink',.032,.042)]:
            strip('Riser',[[P(s,v+u,z+u*.64+h) for u,h in [(.012,bottom),(-.144,bottom),(-.144,top),(.012,top)]]
               for s in (a+.054,D1-.061)],mat,'fuselage','stair',True,True)
    for j in range(2):
        s=a+.104+.39*j
        rod('Stair lock',face(s,1.765,.002),face(s,1.765,.019),.036,'steel','fuselage','stair')
    rod('Pressure handle',face(a+.097,1.765,.024),face(a+.282,1.765,.024),.017,'silver','fuselage','stair')
    strip('Aisle',[[wall(s,1.156,y,-.011) for y in (-1,1)] for s in span(2.38,b+.238,46)],'trim','cockpit')
    x=b+.257
    strip('Baggage partition',[[wall(x,z,r,-.025) for r in (-1,1)]
          for z in span(1.168,2.479,26)],'ivory','cockpit')
    for y in (-.19,.19):
        rod('Cargo net rail',P(x-.042,y,1.19),P(x-.042,y,2.477),.019,'steel','cockpit')
    # Two cockpit seats, club arrangement / utility cabin, continuous headliner.
    for side,tag in SIDES:
        y=side*.337
        layout=[(2.96,1),(3.789,-1),(5.294,1)]
        if not SHORT:layout=[(3.003,1),(3.71,-1),(4.997,1),(5.61,-1),(6.996,1)]
        if ER:layout=[(3.003,1)]+[(3.854+n*.917,1) for n in range(4)]
        if SHORT:layout.append((6.144,1))
        for s,f in layout:
            mat='trim' if ER else 'ivory'
            oval('Seat mount',P(s,y,1.282),(.158,.128,.144),'ink','cockpit')
            oval('Seat cushion',P(s,y,1.398),(.235,.209,.084),mat,'cockpit')
            oval('Back',P(s+.197*f,y,1.715),(.074,.211,.363),mat,'cockpit')
            oval('Head rest',P(s+.227*f,y,2.046),(.065,.154,.107),mat,'cockpit')
            for sign in (-1,1):
                rod('Armrest',P(s-.137,y+.198*sign,1.609),P(s+.177,y+.198*sign,1.609),.037,mat,'cockpit')
        rod('Yoke column',P(2.285,y,1.82),P(2.602,y,1.783),.023,'ink','cockpit')
        tube('Yoke',[P(2.602,y+u,h) for u,h in [(-.147,1.898),(-.133,1.761),(0,1.778),(.133,1.761),(.147,1.898)]],.016,'ink','cockpit')
    for y in (0,.401,-.401):
        for s,w,h,mat in [(2.287,.199,.152,'rubber'),(2.297,.173,.124,'glass')]:
            strip('Avionics',[[P(x,y+v,1.682+z) for v,z in [(-w,h),(w,h),(w,-h),(-w,-h)]]
                        for x in (s-.041,s)],mat,'cockpit',closed=True,caps=True)
    for x,h in [(3.422,.087),(5.316,.098),(6.153+STRETCH,.258)]:
        z=ring(x)[2]
        foil('Dorsal aerial',[(P(x,0,z-.025),.233),(P(x+.173,0,z+h),.088)],(-1,0,0),(0,1,0),'white','fuselage',tc=.18)

def under(u):
    return .718+(.037 if ER else .052)*(abs(u)/MW)**2

def bay(tag,y):
    nose=tag=='N'
    if nose:
        first,last,w=N0,N1,NW
        def bottom(s,t):return keel(s,t)
        roof=1.837
    else:
        first,last,w=M0,M1,MW
        def bottom(s,t):return under(t)
        roof=1.534 if not ER else 1.57
    def point(s,t,h=0):return P(s,y+t,bottom(s,t)+h)
    for side,code in SIDES:
        edge=w*side
        key='bay_'+tag+code
        a,b=[point(st,edge,-.03) for st in (first,last)]
        motion=[(0,1),(.797 if side>0 else .73,1),(.996 if side>0 else .939,0),(1,0)]
        joint(key,a,a-b,rad(side*(94 if nose else 91)),'gear','gear',motion=motion)
        strip('Retract doors',[[point(s,t,h) for h,order in [(0,1),(.012,-1)] for t in
              span(side*.003,side*(w-.012),14)[::order]]
              for s in span(first+.008,last-.008,32)],'ink' if nose else 'white','gear',key,True,True)
        if side<0:
            strip('Overlap gasket',[[point(s,t,h) for t,h in
                    [(-.018,.01),(-.018,.025),(.018,.025),(.018,.018),(-.009,.018),(-.009,.01)]]
                 for s in span(first+.011,last-.011,49)],'trim','gear',key,True,True)
        strip('Well liner',[[point(s,edge),P(s,y+edge,min(roof,ring(s)[2]-.052) if nose else roof)]
                             for s in span(first,last,37)],'bay','gear')
        strip('Drip rail',[[point(s,side*t,.031) for t in (w-.034,w)]
                            for s in span(first,last,46)],'steel','gear')
        for m in (.067,.502,.937):
            mid=a.lerp(b,m)
            s=first+m*(last-first)
            rod('Bearing',a.lerp(b,m-.021),a.lerp(b,m+.021),.014,'steel','gear')
            rod('Door pin',a.lerp(b,m-.026),a.lerp(b,m+.026),.011,'ink','gear',key)
            rod('Root mount',a.lerp(b,m+.024),point(s+.045,edge+side*.009),.008,'steel','gear')
            rod('Leaf arm',mid,point(s,edge-.035*side,.005),.008,'silver','gear',key)
    for s,t in ((first,first+.042),(last,last-.042)):
        strip('Wheel stop',[[point(s,u),P(s,y+u,min(roof,ring(s)[2]-.052) if nose else roof)]
                            for u in span(-w,w,21)],'trim','gear')
        strip('Door stop',[[point(v,u,.035) for v in (s,t)]
                            for u in span(-w,w,18)],'bay','gear')
    strip('Well ceiling',[[P(s,y+t,min(roof,ring(s)[2]-.052) if nose else roof) for t in (-w,w)]
                           for s in span(first,last,37)],'bay','gear')
    # The three axles swing along arcs, all wheel meshes remain visible.
    s=NOSE if nose else MAIN
    r=.2794 if nose or ER else .24765
    leg='gear_'+tag
    sx=s+(.094 if nose else .058)
    z=1.404 if nose else 1.146 if ER else 1.132
    pivot=P(sx,y,z)
    joint(leg,pivot,(0,1,0),rad(96 if nose else -92),'gear','gear',
          motion=[(0,0),(.063,0),(.689 if nose else .716,1),(1,1)])
    rod('Trunnion',P(sx,y-w,z),P(sx,y+w,z),.044,'steel','gear')
    stub=P(s+.053,y,.766)
    rod('Hydraulic ram',pivot,stub,.051 if nose else .064,'white','gear',leg)
    for t in (-1,1):
        tube('Drag link',[P(sx,y+t*.091,z),P(sx+(.114 if nose else -.153),y+t*.069,.952),
             P(s+.053,y+t*.034,.802)],.016,'trim','gear',leg)
    hub=P(s,y,r)
    if nose:
        link='steering'
        joint(link,stub,hub-stub,rad(12),'steer','gear',leg)
        rod('Oleo',stub,P(s+.031,0,.626),.032,'steel','gear',link)
        for sign in (-1,1):
            tube('Fork',[P(s+.031,0,.631),P(s+.029,sign*.133,.589),P(s,sign*.133,r)],.023,'white','gear',link)
        rod('Axle',P(s,-.135,r),P(s,.135,r),.029,'steel','gear',link)
        rod('Taxi lamp',P(s+.02,0,.704),P(s-.064,0,.704),.047,'steel','gear',link)
        rod('Lamp face',P(s-.064,0,.704),P(s-.071,0,.704),.042,'ice','gear',link)
        offsets=[0]
    else:
        link=leg
        rod('Oleo',stub,hub,.04 if ER else .034,'steel','gear',leg)
        tube('Torque scissors',[P(s+.058,y,.815),P(s+.183,y,.616),P(s+.021,y,.441)],.017,'white','gear',leg)
        rod('Axle',P(s,y-.216,r),P(s,y+.216,r),.033,'steel','gear',leg)
        offsets=[-.167,.167] if ER else [-.161,.161]
        for sign in (-1,1):
            rod('Disc',P(s,y+sign*.046,r),P(s,y+sign*.058,r),.079 if ER else .066,'trim','gear',leg)
    key='wheel_'+tag
    joint(key,hub,(0,1,0),tau*5,'wheels','gear',link)
    for off in offsets:braked_wheel('Nose' if nose else 'Main',hub+Vector((0,off,0)),key,r,.17145)

def propeller(tag,y):
    key='prop_'+tag
    hub=P(PROP,y,Z)
    spin(key,hub,(-1,0,0),254,'engine')
    strip('Spinner',[[P(PROP+s,y+r*cos(q),Z+r*sin(q)) for q in span(0,tau,44)[:-1]]
        for s,r in c.sampled([(-.452,.007),(-.412,.053),(-.217,.144),(.008,.186),(.119,.186)],.019)],
        'steel','engine',key,True,True)
    rod('Shaft',P(PROP+.104,y,Z),P(PROP+.275,y,Z),.094,'silver','engine',key,28)
    for j in range(4):
        q=(j+.5)*pi/2
        axis=Vector((0,cos(q),sin(q)))
        blade=key+'_'+str(j)
        beta='beta_'+blade
        joint(beta,hub,axis,rad(31),'reverse','engine',key)
        rod('Pitch collar',hub+axis*.162,hub+axis*.206,.043,'trim','engine',beta,24)
        joint(blade,hub,axis,rad(-62),'pitch','engine',beta)
        def airfoil(f):
            twist=rad(13+57*(1-f)**2)
            sweep=(.019 if ER else .136 if not SHORT else .048)*f**4
            half=(.043+.062*sin(pi*f)**.77-.022*f**6)*(.88 if SHORT else 1)
            row=[]
            for t in span(0,tau,19)[:-1]:
                u=cos(t)*half
                v=.135*sin(t)*half
                dx=u*sin(twist)+v*cos(twist)
                dt=u*cos(twist)-v*sin(twist)+sweep
                row.append(hub+axis*(f*PR)+Vector((-dx,-sin(q)*dt,cos(q)*dt)))
            return row
        for a,b,mat in [(.193/PR,.919,'ink'),(.919,.94,'white'),(.94,.966,ACCENT),(.966,1,'white')]:
            strip('Scimitar' if not ER else 'Hartzell',[airfoil(f) for f in span(a,b,25 if a<.8 else 3)],
                 mat,'engine',blade,True,True)

def turbine(tag,y):
    propeller(tag,y)
    aperture=PROP+.183
    aft=M0-.112
    # PT6A reduction gearbox in front, burner and compressor towards the rear.
    for start,endp,r1,r2,mat in [(.225,.541,.139,.199,'steel'),(.542,.646,.212,.217,'trim'),
            (.647,.85,.202,.158,'steel'),(.851,1.023,.158,.202,'trim'),(1.024,1.323,.213,.196,'steel'),
            (1.324,1.685,.202,.16,'ink'),(1.686,1.86,.163,.141,'silver')]:
        strip('PT6 gearbox' if start<.5 else 'PT6 core',[[P(PROP+s,y+r*cos(t),Z+r*sin(t))
            for t in span(0,tau,36)[:-1]] for s,r in [(start,r1),(endp,r2)]],mat,'engine',None,True,True)
        rod('Flange',P(PROP+endp-.018,y,Z),P(PROP+endp+.009,y,Z),r2+.013,'silver','engine',n=36)
    for q in span(0,tau,12)[:-1]:
        tube('Oil line',[P(PROP+s,y+r*cos(q),Z+r*sin(q)) for s,r in
             [(.439,.174),(.543,.249),(.982,.251),(1.454,.232),(1.6,.158)]],.008,'gold' if sin(q)<.12 else 'silver','engine')
    front=aperture+.204
    top=Z+.309
    profile=[(aperture,.234,Z-.441,Z+.205),(aperture+.069,.287,Z-.492,Z+.254),
         (front,.326,Z-.516,top-.026),(front+.254,.394,Z-.567,top-.009),
         (front+.745,.435,1.018,top),(aft-.292,.453,.891,top-.015),(aft,.455,.762,top-.031)]
    def skin(s,u,sg,h=0):
        w,l,t=c.profile(profile,s)
        return P(s,y+sg*(w+h)*sin(u),.5*(l+t)+(.5*(t-l)+h)*cos(u))
    for side,suffix in SIDES:
        for a,b in [(aperture,front),(aft-.181,aft)]:
            strip('Fixed cowl',[[skin(s,t,side) for t in span(0,pi,48)] for s in span(a,b,15)],ACCENT,'engine')
        key='lid_'+tag+suffix
        joint(key,P(front,y+.037*side,top+.003),(1,0,0),rad(side*72),'engine_access','engine')
        for a,b,part,mat in [(0,.099,None,ACCENT),(.118,1.047,key,ACCENT),(1.079,pi,None,ACCENT)]:
            strip('Cowling' if part else 'Airbox',[[skin(s,t,side,h) for h,order in [(0,1),(-.009,-1)]
                for t in span(a,b,18)[::order]] for s in span(front+.009,aft-.193,24)],mat,'engine',part,True,True)
        for s in (front+.121,aft-.311):
            rod('Piano hinge',P(s-.061,y+.037*side,top+.003),P(s+.061,y+.037*side,top+.003),.012,'steel','engine',key)
            rod('Lid support',P(s,y+side*.037,top+.003),skin(s,.168,side),.009,'steel','engine',key)
            rod('Latch',skin(s-.041,1.008,side,.003),skin(s+.041,1.008,side,.006),.012,'silver','engine',key)
        pipe=[(.587,.128,-.097,.05),(.637,.244,-.088,.083),
              (.684,.398,-.095,.109),(.746,.47,-.092,.109),(.871,.534,-.078,.091),
              (1.179,.581,-.067,.089)]
        def outlet(s,u,h,r,t):return P(PROP+s,y+side*(u+r*cos(t)),Z+h+.77*r*sin(t))
        # Open exhausts with a rolled lip and recessed dark interiors.
        strip('Exhaust',[[outlet(*st,t) for t in span(0,tau,29)[:-1]] for st in pipe],'steel','engine',None,True)
        strip('Exhaust lip',[[outlet(s,.581,-.067,r,t) for t in span(0,tau,29)[:-1]]
            for s,r in [(1.175,.089),(1.186,.089),(1.19,.082),(1.178,.077)]],'silver','engine',None,True)
        strip('Exhaust liner',[[outlet(s,u,-.067,.077,t) for t in span(0,tau,29)[:-1]]
            for s,u in [(1.18,.581),(.938,.542)]],'rubber','engine',None,True)
        oval('Soot',P(PROP+.948,y+side*.542,Z-.067),(.016,.078,.063),'rubber','engine')
    strip('Chin',[[skin(aperture,t,1) for t in span(0,tau,49)[:-1]],
              [P(aperture-.013,y+.186*sin(t),Z-.312+.093*cos(t)) for t in span(0,tau,49)[:-1]]],
          ACCENT,'engine',None,True)
    strip('Induction lip',[[P(aperture+s,y+r*sin(t),Z-.312+.5*r*cos(t)) for t in span(0,tau,39)[:-1]]
            for s,r in [(-.013,.186),(-.024,.178),(-.023,.168),(.038,.16)]],'steel','engine',None,True)
    oval('Intake',P(aperture+.033,y,Z-.311),(.01,.161,.083),'rubber','engine')
    rod('Firewall',P(aft-.047,y,1.474),P(aft+.009,y,1.474),.362,'trim','engine',n=38)
    # Below-wing fairing with a real through-opening; no solid wing
    # geometry at the retracting wheels. ER upper shoulder holds fuel.
    height=1.962 if ER else 1.821 if SHORT else 1.86
    end=MAIN+(1.635 if ER else 1.013 if SHORT else 1.276)
    locker='locker_'+tag
    hx=M0+.434
    hz=1.812 if SHORT else 1.85
    if not ER:
        joint(locker,P(hx,y,hz),(0,1,0),rad(36),'cargo_aft','engine')
        rod('Locker pin',P(hx,y-.129,hz),P(hx,y+.129,hz),.015,'steel','engine')
        rod('Locker sleeve',P(hx,y-.098,hz),P(hx,y+.098,hz),.018,'silver','engine',locker)
        for dir in (-1,1):
            rod('Locker arm',P(hx,y+dir*.079,hz),P(hx+.061,y+dir*.079,hz-.033),.008,'steel','engine',locker)
        for sign in [-1,1]:
            rod('Restraint',P(MAIN+sign*.299,y-.238,1.561),P(MAIN+sign*.299,y+.238,1.561),.016,'crimson','engine')
    for side,_ in SIDES:
        def section(x):
            w=(.465 if ER else .439)-.027*(x-M0)/(M1-M0)
            h=height+.066*sin(pi*(x-M0)/(M1-M0)) if ER else height-.16*(x-M0)/(M1-M0)
            return [P(x,y+side*((MW+(w-MW)*sin(t))),1.256-(1.256-under(MW))*cos(t)) for t in span(0,pi/2,16)[:-1]]+[
                    P(x,y+side*w*cos(t),1.256+(h-1.256)*sin(t)) for t in span(0,pi/2,26)]
        if ER:
            strip('Nacelle flank',[section(s) for s in span(M0,M1,32)],ACCENT,'engine')
        else:
            # Split along the longitudinal lid seam. The aft rim of the
            # locker is over the flap, so extend the cut through the tail.
            strip('Forward nacelle',[section(s) for s in span(M0,hx,9)],ACCENT,'engine')
        def border(s):
            return section(s)[::-1]+[P(s,y+side*t,under(t)) for t in span(MW,0,16)[1:]]
        nose=[skin(aft,t,side) for t in span(0,pi,len(border(M0))-1)]
        strip('Cowl return',[nose,border(M0)],ACCENT,'engine')
        stages=[(M1,.437,.748,height if ER else height-.16),(M1+.193,.407,.914,height-.042 if ER else height-.185),
                (end-.402,.338,1.08,1.728 if ER else 1.492),(end-.132,.205,1.167,1.551 if ER else 1.388),
                (end,.009,1.266,1.289)]
        aft_rows=[]
        start=border(M1)
        for s,w,l,h in c.sampled(stages,.038):
            u=min(1,(s-M1)/.29)
            f=u*u*(3-2*u)
            aft_rows.append([P(s,y+side*w*sin(t),(l+h)/2+(h-l)*.5*cos(t)).lerp(
                v-Vector((s-M1,0,-(s-M1)*.31)),1-f) for t,v in zip(span(0,pi,len(start)-1),start)])
        if ER:
            strip('ER nacelle tank',aft_rows,ACCENT,'engine')
        else:
            def sliced(s,row):
                z=1.618-(s-hx)*.034
                i=next(i for i,p in enumerate(row) if p.z<=z)
                join=row[i-1].lerp(row[i],(z-row[i-1].z)/(row[i].z-row[i-1].z))
                return join,i
            sections=[section(s)[::-1] for s in span(hx,M1,29)]+aft_rows[1:7]
            base=[];lid=[];inside=[]
            for n,row in enumerate(sections):
                s=L/2-row[0].x
                rim,i=sliced(s,row)
                # Equal arc counts keep the hinge and hatch lips paired.
                def resample(seq,count):
                    out=[]
                    for f in span(0,len(seq)-1,count):
                        j=min(len(seq)-2,int(f))
                        out.append(seq[j].lerp(seq[j+1],f-j))
                    return out
                base.append(resample([rim]+row[i:],46))
                if 0<n<len(sections)-1:
                    lid.append([p+Vector((0,0,.013)) for p in resample(row[:i]+[rim],26)])
                floor=max(1.522,1.545-.086*max(0,s-M1))
                inside.append([rim,rim+Vector((0,-side*.035,-.007)),P(s,rim.y-side*.081,floor),P(s,y,floor)])
            strip('Locker sill',base,ACCENT,'engine')
            strip('Locker lining',inside,'trim','engine')
            strip('Crown',lid,ACCENT,'engine',locker)
            strip('Crown lining',[[p-Vector((0,0,.005)) for p in row] for row in lid],'ivory','engine',locker)
            for n in (0,-1):
                strip('Locker lip',[[v,v-Vector((0,0,.005))] for v in lid[n]],'steel','engine',locker)
                cap=sections[n]
                v,j=sliced(L/2-cap[0].x,cap)
                strip('Locker end wall',[[p,P(L/2-v.x,y,v.z-.059)] for p in cap[:j]+[v]],ACCENT,'engine')
            strip('Roll',[[row[-1],row[-1]-Vector((0,0,.005))] for row in lid],'silver','engine',locker)
            strip('Locker tail',aft_rows[6:],ACCENT,'engine')
            rod('Hatch catch',lid[-5][-5],lid[-5][-5]+Vector((0,.011*side,.009)),.029,'steel','engine',locker)
        strip('Aft cap',[[p,P(end,y,1.277)] for p in aft_rows[-1]],ACCENT,'engine')
        if not ER:
            strip('Rubber seal',[[r[0],r[0]+Vector((0,0,.006))] for r in inside],'ink','engine')
        for s in (M0,M1):
            edge=border(s)
            if ER or s==M0:
                strip('Nacelle former',[[p,P(s,y,1.254)] for p in edge],'trim','engine')
            else:
                strip('Rear rib',[[p,P(s,y,1.254)] for p in edge if p.z<1.54],'trim','engine')
    if ER:
        rod('Fuel fill',P(MAIN+.076,y,1.92),P(MAIN+.076,y,2.021),.077,'silver','engine',n=24)
        rod('Cap',P(MAIN+.076,y,2.021),P(MAIN+.076,y,2.028),.051,'crimson','engine',n=24)
    bay(tag,y)

def wing(side,tag):
    s0=MAIN-1.398
    # Mid chord at engine is interrupted right through the wheel well.
    def le(y):return s0+.098*min(y,3.527)+.052*max(0,y-3.527)+.148*max(0,min(1,(y-3.054)/.473))
    def te(y):return s0+2.416-.143*max(0,y-3.527)
    def h(y):return 1.116+.104*y
    w=d.Surface(le,te,h,lambda y:.177-y*.006,(0,1,0),(0,0,1),side)
    for lo,hi in [(.455,2.259),(2.989,8.215)]:
        w.solid('Wing box',span(lo,hi,43),0,.729,'white','wing',nf=32)
        for face in (1,-1):
            patch('Pneumatic boot',lambda y,f,h:w.point(y,f,face,.004*face),lo,hi,0,.063,'ink','wing',nt=14,ns=36)
    for lo,hi in [(.455,.873),(5.101,5.145),(8.102,8.215)]:
        w.solid('Fillet',span(lo,hi,5),.729,1,'white','wing')
    for j,(lo,hi) in enumerate([(.887,2.165),(3.109,5.086)]):
        k='flap_'+tag+str(j)
        lift=-.149 if j else -.177
        p,q=[w.point(y,.763,0,lift) for y in (lo,hi)]
        joint(k,p,q-p,rad(35),'flaps','wing',probe=w.point(lo,1),want=(0,0,-1))
        w.solid('Flap',span(lo,hi,24),.751,1,'white','wing',k,nf=19)
        strip('Cove',[[w.point(y,f) for f in (.726,.749)] for y in span(lo,hi,27)],'trim','wing')
        for y in (lo+.123,hi-.129):
            r=w.point(y,.763,0,lift)
            rod('Flap hinge',r,w.point(y,.851,0,-.04),.013,'trim','wing',k)
            rod('Flap support',r,w.point(y,.657,0,-.058),.014,'white','wing')
            rod('Knuckle',r+Vector((0,.034,0)),r-Vector((0,.034,0)),.018,'steel','wing')
    hinged_panel(w,'aileron_'+tag,'ailerons','wing',5.167,8.085,.759,19,(0,0,side),'white',
                 (5.569,6.468,'roll_trim') if side>0 else None)
    strip('Web',[[w.point(y,f) for f in (.726,.739)] for y in span(5.161,8.08,27)],'trim','wing')
    for y in [5.232,6.912,7.952]:
        rod('Pivot tube',w.point(y,.711),w.point(y,.75),.011,'steel','wing')
        rod('Aileron bearing',w.point(y,.746),w.point(y,.796),.009,'trim','wing','aileron_'+tag)
    # Swept 260 retrofit-derived winglet and B300 end plate.
    lip=[(8.215,h(8.215),le(8.215),te(8.215),.058),
         (8.438,2.006,s0+.823,s0+1.693,.048),
         (8.639,2.053,s0+.913,s0+1.619,.036),
         (8.71,2.169,s0+1.048,s0+1.598,.029),
         (8.775,2.469 if SHORT else 2.499,s0+1.258,s0+1.571,.024),
         (8.81,2.576 if SHORT else 2.632,s0+1.323,s0+1.561,.015)]
    def section(y,z,front,aft,r):
        a=min(pi/2,max(0,(y-8.554)*7.33))
        return [P(front+(aft-front)*(.5-.5*cos(t)),side*(y+r*sin(a)*sin(t)),z+r*cos(a)*sin(t))
                for t in span(0,tau,39)[:-1]]
    for a,b,mat in [(lip[:2],.018,'white'),(lip[1:],.007,ACCENT)]:
        strip('Blended tip',[section(*row) for row in c.sampled(a,b)],mat,'wingtip',None,True,True)
    oval('Position light',P(s0+.887,side*8.558,2.044),(.074,.051,.039),'red' if side>0 else 'green','wingtip')
    oval('Strobe',P(s0+1.638,side*8.53,2.032),(.051,.04,.029),'ice','wingtip')
    for y in [7.582,7.777]:
        p=w.point(y,0)
        oval('Landing light frame',p,(.028,.089,.047),'silver','wing')
        oval('Landing light',p+Vector((.016,0,0)),(.02,.076,.042),'ice','wing')

def tail(side,tag):
    # Fin cap supports a true T-tail. Both variants have a 5.61 m tailplane.
    def le(y):return L-2.012+.349*y
    def te(y):return L-.413+.094*y
    z=H-.132
    h=d.Surface(le,te,lambda y:z,lambda y:.102,(0,1,0),(0,0,1),side)
    h.solid('Stabilizer',span(.019,2.766,33),0,.652,'white','hstab',nf=31)
    h.solid('Tail root',span(.03,.244,7),.652,1,ACCENT,'hstab')
    strip('Tip cap',[[P(L-1.041+.889*(.5-.5*cos(t)),side*y,z+r*sin(t)) for t in span(0,tau,33)[:-1]]
        for y,r in [(2.766,.044),(2.798,.032),(2.805,.014)]],'white','hstab',None,True,True)
    hinged_panel(h,'elevator_'+tag,'elevators','hstab',.26,2.744,.682,21,(0,0,1),'white',
                 (.552,1.808,'trim'))
    strip('Seal',[[h.point(y,f) for f in (.651,.68)] for y in span(.249,2.757,18)],'trim','hstab')
    for f in (1,-1):
        patch('Tail boot',lambda y,u,v:h.point(y,u,f,.004*f),.171,2.77,0,.082,'ink','hstab')
    # Paired ventral strakes, faired into the upswept tail cone.
    strip('Strake',[[P(s,side*(y+dy),keel(s,y)+v*h) for dy,v in
         [(-.017,.12),(.018,.12),(.048,-.91),(.041,-1),(.03,-.956)]]
         for s,y,h in c.sampled([(L-4.713,.226,.025),(L-4.05,.238,.133),
              (L-3.236,.195,.189),(L-2.194,.109,.194),(L-2.071,.092,.023)],.07)],
          'white','fuselage',None,True,True)
    if side<0:return
    def edge(h):return L-2.103+.561*(h-2.285)
    def end(h):return L-.452+.49*(h-H+.319)
    def top(h):return c.profile([(2.27,L-5.261),(2.623,L-4.48),(2.764,L-3.372),
            (2.884,L-3.102),(H-.346,L-1.746),(H-.122,L-1.614)],h)[0]
    def r(h):return .129-.028*(h-2.27)
    def section(h):
        a,b=top(h),edge(h)-.019
        return [P(a+(b-a)*(.5-.5*cos(u)),sg*r(h)*min(1,u*2)*(.399+.601*sin(u)**.83),h)
                for sg,row in [(1,span(0,pi,24)),(-1,span(pi,0,24)[:-1])] for u in row]
    strip('Vertical fin',[section(h) for h in span(2.27,H-.122,73)],ACCENT if ACCENT=='crimson' else 'white',
              'vstab',None,True,True)
    for sg,_ in SIDES:
        for hh,mat in [(H-.472,'ink'),(H-.563,'steel'),(H-.637,'crimson')]:
            strip('Flash',[[v+Vector((0,sg*.004,0)) for v in
                   (section(t)[1:25] if sg>0 else section(t)[25:])] for t in span(hh,hh+.047,7)],mat,'vstab')
    p,q=[P(edge(u),0,u) for u in (2.404,H-.289)]
    joint('rudder',p,q-p,rad(24),'rudder','vstab')
    strip('Rudder seal',[[P(edge(h)+v,0,h) for v in (-.021,.012)] for h in span(2.406,H-.296,26)],'ink','vstab')
    def panel(lo,hi,u,v,key):
        strip('Rudder',[[P(edge(h)+(end(h)-edge(h))*f,sg*r(h)*(.378-.328*f),h)
            for sg,seq in ((1,[u,v]),(-1,[v,u])) for f in seq] for h in span(lo,hi,23)],
            'control' if key=='yawtab' else 'white','vstab',key,True,True)
    for a,b,hi in [(2.416,2.688,1),(2.688,H-.877,.685),(H-.877,H-.285,1)]:
        panel(a,b,.024,hi,'rudder')
    a,b=[P(edge(u)+.723*(end(u)-edge(u)),0,u) for u in (2.703,H-.89)]
    joint('yawtab',a,b-a,rad(15),'yaw_trim','vstab','rudder')
    panel(2.703,H-.89,.723,1,'yawtab')
    oval('Tip spindle',P(L-1.074,0,H-.136),(1.074,.145,.116),ACCENT,'vstab')
    oval('Beacon',P(L-.811,0,H-.029),(.069,.035,.029),'red','vstab')

LABELS={
'gear':('起落架','Landing gear','着陸装置'),'wheels':('機輪','Wheels','車輪'),
'steer':('前輪偏轉','Nosewheel steering','前輪操向'),
'cabin_doors':('登機梯門','Airstair door','ステア付き乗降扉'),
'cargo_aft':('翼上行李艙','Wing lockers','主翼上の荷物室'),
'main_cargo':('選配大貨門','Optional cargo door','大型貨物扉（オプション）'),
'flaps':('襟翼','Flaps','フラップ'),'ailerons':('副翼','Ailerons','補助翼'),
'elevators':('升降舵','Elevators','昇降舵'),'rudder':('方向舵','Rudder','方向舵'),
'trim':('俯仰配平','Pitch trim','ピッチトリム'),
'yaw_trim':('方向舵配平','Rudder trim','ラダートリム'),
'roll_trim':('副翼配平','Aileron trim','エルロントリム'),
'engine_access':('發動機檢修蓋','Cowling','エンジンカウル'),
'pitch':('槳距至順槳','Pitch to feather','プロペラピッチ・フェザー'),
'reverse':('反槳','Reverse pitch','逆ピッチ')}

def demo():
    end=animate()
    if ER:
        for name,start in [('stair',2.314),('freight',3.697)]:
            j=d.RIG[name]
            j['object'].animation_data_clear()
            c.keyframe_joint(j,[(0,0),(start,0),(start+.56,1),(start+.664,1),(start+1.217,0),(5,0)])
    return end

def build():
    reset(L,'white')
    for mat,rgb in dict(navy=(.025,.053,.251),crimson=(.485,.027,.046),control=(.821,.867,.914),
                 steel=(.514,.541,.598),ice=(.833,.935,1),rubber=(.022,.026,.033),glass=(.008,.025,.046),
                 ivory=(.722,.564,.421),trim=(.233,.273,.318),bay=(.08,.112,.149)).items():
        d.M[mat]=c.material(mat,rgb,.51 if mat=='steel' else .12)
    save=d.X
    try:
        d.X=X
        cabin()
        bay('N',0)
        for side,tag in SIDES:
            shell(side)
            turbine(tag,side*Y)
            wing(side,tag)
            tail(side,tag)
    finally:d.X=save
    for ob in d.OBJECTS:ob['modelLabel']=True
    prepare_skin()
    ctrl=[(k,tr(*name),-1 if k in ('ailerons','elevators','steer','rudder','trim','yaw_trim','roll_trim') else 0)
          for k,name in LABELS.items() if k!=('cargo_aft' if ER else 'main_cargo')]
    opts=dict(batch=312,revision=3,wheelRadius=(.2794 if ER else .24765)*12/L,wheelCycleTurns=5,engines=2,
              propellerBlades=4,takeoffFlaps=0,viewExtent=round(6.1*B/L,3),fixedGear=False,tailwheel=False,
              concept=False,betaProp=True,nestedAirstair=ER)
    anchors=dict(cockpit=P(2.978,.659,2.143),windshield=P(2.32,.417,2.302),
                 fuselage=P(5.183,.807,1.96),gear=P(MAIN,Y,.24765),engine=P(PROP+.736,Y+.157,Z),
                 wing=P(MAIN-.241,5.77,1.859),wingtip=P(MAIN-.03,8.777,2.399),
                 vstab=P(L-2.056,.097,3.451),hstab=P(L-.964,1.797,H-.085))
    d.export_model(MODEL,MODEL,'SKY ARCHIVE / Beechcraft King Air '+MODEL[7:].upper()+' / Textron, Beechcraft, FlightSafety',
                   ctrl,anchors,demo,takeoff=opts)

if __name__=='__main__':build()
