"""Cirrus SF50 Vision Jet G3. Metric reconstruction from G3 brochure and SF50 AFM fig 1-1 / 1-2.
Dimensions use the manufacturer's common imperial datum across the two editions.
Nose +X, port +Y and ground zero. Stations measured aft from the nose.
"""
from functools import lru_cache
from airframe_parts import *
from transport_parts import braked_wheel, animate

L,B,H=tuple(x*.3048 for x in (30.7,38.7,10.9))
def X(s):return L/2-s
def P(s,y,z):return Vector((X(s),y,z))
SIDES=[(1,'L'),(-1,'R')]
LOFT=[
 (0,.006,1.139,1.155),(.024,.111,1.066,1.23),(.107,.215,.996,1.308),
 (.255,.327,.929,1.399),(.61,.487,.842,1.523),(1.04,.597,.784,1.642),
 (1.333,.663,.748,1.713),(1.45,.69,.736,1.765),(1.89,.779,.694,2.075),
 (2.35,.835,.672,2.294),(2.83,.874,.659,2.421),(3.312,.888,.651,2.459),
 (3.961,.87,.641,2.397),(4.39,.843,.632,2.312),(4.905,.782,.606,2.196),
 (5.25,.705,.669,2.055),(5.95,.571,.823,1.927),(6.51,.499,.943,1.879),
 (7.264,.418,1.096,1.858),(7.786,.358,1.184,1.813),(8.24,.287,1.245,1.789),
 (8.87,.181,1.36,1.751),(9.17,.119,1.419,1.697),(9.286,.067,1.483,1.654),(9.34,.009,1.557,1.588)]
@lru_cache(maxsize=None)
def ring(s):return c.profile(LOFT,s)
def width(s,z):
    w,k,t=ring(s)
    return w*math.sqrt(max(0,1-((2*z-k-t)/(t-k))**2))
def depth(s,y):
    w,k,t=ring(s)
    return .5*(t-k)*(1-math.sqrt(max(0,1-(y/w)**2)))
def keel(s,y):return ring(s)[1]+depth(s,y)
def wall(s,z,side,off=0):return P(s,side*(width(s,z)+off),z)
def stations(a,b,ds=.062):
    return sorted(set(span(a,b,math.ceil((b-a)/ds))+[s for s,*_ in LOFT if a<s<b]))
def eased(a,b,n):
    return [a+(b-a)*(.5-.5*cos(t)) for t in span(0,pi,n)]
def line(s):
    return c.profile([(.0,1.144),(.48,1.184),(1.427,1.309),(2.19,1.546),(3.734,1.546),
                      (5.565,1.792),(6.17,1.792),(7.246,1.679),(9.34,1.574)],s)[0]
def slant(z):return .258*(z-.95)
# Local skinned openings. The upper and lower door leaves share a slanted
# jamb rather than sweeping a rectangular decal across an intact fuselage.
def point(u,z,side=1,offset=0):return wall(u+slant(z),z,side,offset)
F0,F1=.159,1.513
FW=.184
D0,D1=2.422,3.048
Z0,Z1,Z2=.967,1.546,2.212
def shell(side):
    def band(start,end,bot,top,name,mat='paint'):
        strip(name,[[wall(s,z,side) for z in eased(bot(s),top(s),27)]
                     for s in stations(start,end)],mat,'fuselage')
    # Both skin colours meet exactly at the swept belt line.
    for start,end in ((0,F0),(F0,F1),(F1,2.19),(2.19,3.734),(3.734,5.565),
                      (5.565,6.17),(6.17,9.34)):
        for mat,j in (('ink',0),('paint',1)):
            if side>0 and start==2.19:
                low,high=((Z0,Z1) if j==0 else (Z1,Z2))
                if j==0:band(start,end,lambda s:ring(s)[1],lambda s:Z0,'Lower sill','ink')
                else:band(start,end,lambda s:Z2,lambda s:ring(s)[2],'Overhead sill')
                for k in (0,1):
                    rows=[]
                    for t in span(0,1,16):
                        row=[]
                        for z in span(low,high,16):
                            a,b=(D1+slant(z),end) if k else (start,D0+slant(z))
                            row.append(wall(a+t*(b-a),z,side))
                        rows.append(row)
                    strip('Pressure shell',rows,mat,'fuselage')
                continue
            if side>0 and start==5.565:
                if j:band(start,end,lambda s:1.792,lambda s:ring(s)[2],'Hold header')
                else:band(start,end,lambda s:ring(s)[1],lambda s:1.31,'Hold sill','ink')
                continue
            def seam(s):
                w,k,t=ring(s)
                return min(t-.002,max(k+.002,line(s)))
            k=(lambda s:keel(s,FW)) if start==F0 else (lambda s:ring(s)[1])
            band(start,end,seam if j else k,(lambda s:ring(s)[2]) if j else seam,'Pressure shell',mat)
    for s in (0,9.34):
        _,k,t=ring(s)
        strip('End cap',[[wall(s,z,side),P(s,0,z)] for z in eased(k,t,16)],'paint','fuselage')
    for a,b in ((.065,2.556),(3.212,5.549),(6.181,7.138)):
        for off,hue,t in ((.0,'silver',.031),(.052,'ice',.012)):
            patch('Sweep accent',lambda s,z,h:wall(s,line(s)+z+off,side,.007),a,b,-t,t,hue,'fuselage',ns=44,nt=2)
    for s in (.739,1.021):
        rod('Static port',wall(s,1.118,side),wall(s,1.118,side,.012),.013,'steel','cockpit')
    def crown(x,v,h):
        # Occupy a fraction of half-beam. Keep the windscreen frame
        # continuous through the corner where the canopy rolls into the side.
        w,k,t=ring(x)
        a=v*1.579
        return P(x,side*(w+h)*sin(a),.5*(t+k)+(.5*(t-k)+h)*cos(a))
    pane('Forward quarter',crown,[(1.442,.019),(1.497,.361),(1.689,.581),(2.147,.763),
         (2.485,.791),(2.603,.689),(2.632,.542),(2.388,.319),(2.239,.016)],'windshield',
         radius=.271,off=.014)
    for i,(s,w,b,t) in enumerate(((2.735,.218,1.71,2.151),(3.438,.216,1.716,2.116),(4.055,.165,1.731,2.052))):
        q=[(s-w-.039,b),(s+w-.034,b+.006),(s+w+.038,t-.014),(s-w+.045,t)]
        key='cabin_upper' if side>0 and i==0 else None
        pane('Cabin glazing',lambda u,z,h:point(u,z,side,h-.031 if h<0 else h),q,
             'fuselage',key,color='glass',radius=.415,off=.014)
    # Small forward avionics panel and the flush CAPS hatch.
    patch('Avionics hatch',crown,.444,1.289,.0,.498,'cobalt','cockpit',ns=26,nt=20,off=.004)
    patch('CAPS panel',crown,2.566,3.137,.0,.154,'cobalt','cockpit',ns=14,nt=18,off=.004)

def chair(s,y):
    # Piped, radiused cushions around a separate head restraint.
    for h,r in ((.985,.112),(1.11,.141)):
        rod('Seat riser',P(s,y,h),P(s,y,h+.084),r,'trim','cockpit',None,24)
    def ring(x,z,a,b):
        def p(t):return math.copysign(abs(t)**.595,t)
        return [P(x+a*p(cos(f)),y+b*p(sin(f)),z) for f in span(0,tau,24)[:-1]]
    strip('Seat pan',[ring(s,h,l,w) for h,l,w in [(1.145,.18,.132),(1.167,.23,.191),
         (1.196,.244,.202),(1.238,.228,.193),(1.256,.175,.153)]],'ivory','cockpit',closed=True,caps=True)
    strip('Seat back',[ring(s+x,h,l,w) for x,h,l,w in [(.133,1.235,.053,.143),
         (.169,1.281,.074,.194),(.21,1.542,.065,.186),(.228,1.649,.056,.159),(.231,1.684,.04,.127)]],
         'ivory','cockpit',closed=True,caps=True)
    for f in (-1,1):
        rod('Headrest post',P(s+.228,y+f*.065,1.64),P(s+.237,y+f*.065,1.731),.007,'steel','cockpit')
        rod('Armrest',P(s-.076,y+f*.191,1.374),P(s+.148,y+f*.191,1.386),.026,'ivory','cockpit')
    oval('Head restraint',P(s+.236,y,1.758),(.055,.134,.074),'ivory','cockpit')

def cabin():
    for u in (D0,D1):
        strip('Clamshell jamb',[[point(u,z),point(u,z,1,-.049)] for z in span(Z0,Z2,32)],'trim','fuselage')
    for z in (Z0,Z2):
        strip('Clamshell sill',[[point(u,z),point(u,z,1,-.068)] for u in span(D0,D1,12)],'trim','fuselage')
    for upper in (True,False):
        a,b,pivot,angle,mat=(Z1+.005,Z2-.007,Z2,93,'paint') if upper else (Z0+.006,Z1-.005,Z0,-148,'ink')
        key='cabin_upper' if upper else 'cabin_lower'
        x,y=point(D0,pivot,1,.044 if upper else .01),point(D1,pivot,1,.044 if upper else .01)
        joint(key,x,x-y,rad(angle),'cabin_doors','fuselage',
              motion=[(0,0),(.72,1),(1,1)] if upper else [(0,0),(.26,0),(1,1)])
        strip('Clamshell leaf',[[point(u,z) for z in span(a,b,21)]+[point(u,z,1,-.027)
             for z in span(b,a,21)] for u in span(D0+.01,D1-.01,16)],mat,'fuselage',key,True,True)
        if upper:
            for h,mat,r in ((.028,'silver',.018),(.063,'ice',.01)):
                patch('Door pinstripe',lambda u,z,o:point(u,z,1,.004),D0+.013,D1-.013,Z1+h-r,Z1+h+r,mat,'fuselage',key,nt=2)
        if not upper:
            for i,z in enumerate((1.124,1.397)):
                sub='tread_'+str(i)
                u=(D0+D1)/2
                joint(sub,point(u,z,1,-.075),(1,0,0),rad(59),'cabin_doors','fuselage',key,
                      motion=[(0,0),(.565,0),(1,1)])
                for f in (-1,1):
                    rod('Step link',point(u+.171*f,z,1,-.021),point(u+.171*f,z,1,-.095),.012,'steel','fuselage',key)
                strip('Tread',[[point(q,z+v,1,h) for v,h in ((0,-.078),(.134,-.078),(.134,-.095),(0,-.095))]
                       for q in span(u-.192,u+.192,10)],'steel','fuselage',sub,True,True)
        else:
            rod('Door grip',point(2.62,1.609,1,.009),point(2.778,1.609,1,.012),.014,'steel','fuselage',key)
    for s in (5.565,6.17):
        strip('Cargo lining',[[wall(s,z,1),P(s,.18,z)] for z in span(1.31,1.792,15)],'trim','fuselage')
    strip('Bag compartment',[[wall(s,1.31,1),P(s,.178,1.31),P(s,.178,1.792),wall(s,1.792,1)]
          for s in stations(5.565,6.17)],'dark','fuselage')
    a,b=wall(5.565,1.792,1,.033),wall(6.17,1.792,1,.033)
    joint('bag_door',a,a-b,rad(89),'cargo_aft','fuselage')
    strip('Hold door',[[wall(s,z,1) for z in span(1.319,1.781,19)]+[wall(s,z,1,-.022)
          for z in span(1.781,1.319,19)] for s in span(5.578,6.157,16)],'ink','fuselage','bag_door',True,True)
    patch('Baggage pinstripe',lambda s,z,o:wall(s,z,1,.006),5.581,6.156,1.746,1.778,'silver','fuselage','bag_door',nt=2)
    rod('Hold latch',wall(5.819,1.39,1,.006),wall(5.926,1.39,1,.009),.012,'steel','fuselage','bag_door')
    strip('Cabin floor',[[wall(s,.973,side,-.056) for side in (-1,1)] for s in stations(1.86,5.35)],'trim','fuselage')
    for s in (1.784,5.278):
        strip('Liner',[[wall(s,z,f,-.009) for f in (-1,1)] for z in eased(.959,ring(s)[2]-.009,19)],'trim','cockpit')
    for s in (2.311,3.567,4.531):
        for y in (-.343,.343):
            chair(s,y)

def nose_bay(side,tag):
    key='nose_leaf_'+tag
    # Full length clamshell doors hinge on the lower longerons.
    def edge(s):return P(s,side*FW,keel(s,FW))
    def axis(s):return P(s,side*.246,.85+(.84-s)*.17)
    joint(key,axis(.84),(1,0,.17),side*rad(86),'gear','gear',motion=[(0,1),(.82,1),(1,0)])
    def bottom(s,y,h=0):return P(s,y*side,keel(s,y)+h)
    # A short rear leaf, a rolled sill and visible actuating links.
    for lo,hi in ((F0+.008,.973),(.979,1.214),(1.22,F1-.005)):
        strip('Nose leaf',[[bottom(s,y) for y in span(.0006,FW-.018,14)]+
              [bottom(s,y,.009) for y in span(FW-.018,.0006,14)] for s in stations(lo,hi)],
              'ink','gear',key,True,True)
    for s in (.238,1.443):
        # Each strap shares a pin with two fixed lugs under the longeron.
        rod('Sill pin',axis(s-.040),axis(s+.040),.006,'silver','gear')
        for x in (s-.031,s+.031):
            rod('Sill lug',axis(x),bottom(x,.246,.006),.009,'trim','gear')
        rod('Hinge sleeve',axis(s-.018),axis(s+.018),.010,'steel','gear',key)
        tube('Nose hinge clevis',[bottom(s,.154,.001),bottom(s,.176,-.02),axis(s)],.006,'steel','gear',key)
    if side>0:
        strip('Seam gasket',[[bottom(s,y,.015) for y in (-.008,.008)]
            for s in stations(F0+.01,F1-.01,.033)],'rubber','gear',key)
    for s in (F0,.976,1.217,F1):
        if s<.25 or s>1.3:
            # Recess the centre of the front lip to clear the pivoting tyre.
            # The wider shoulders close the two diagonal sightlines.
            def return_edge(y,d):
                fillet=min(1,max(0,(y-.048)/.04))
                reach=.0195+.018*fillet if s<1 else -.026
                return bottom(s+d*reach,y,.019 if s<1 else .03)
            strip('Front sill' if s<1 else 'Aft sill',[[return_edge(y,d) for y in span(0,FW,18)]
                  for d in (0,1)],'trim','gear')
        else:
            strip('Rear seal',[[bottom(x,y,.013) for y in span(.001,FW-.032,9)] for x in (s-.013,s+.013)],'trim','gear',key)
    strip('Door seat',[[bottom(s,FW,.024),bottom(s,FW-.045,.028),bottom(s,FW-.046,.016)]
          for s in stations(F0,F1)],'trim','gear')
    strip('Nose well',[[edge(s),P(s,side*FW,1.225+.21*s),P(s,0,1.225+.21*s)] for s in stations(F0,F1)],'bay','gear')
    for s in (F0,F1):
        strip('Well frame',[[bottom(s,y),P(s,side*y,1.225+.21*s)] for y in span(0,FW,12)],'bay','gear')

def nosegear():
    pivot=P(1.046,0,.858)
    axle=P(1.148,0,.163)
    joint('gear_N',pivot,(0,1,0),rad(-117.8),'gear','gear',motion=[(0,0),(.035,0),(.795,1),(1,1)])
    rod('Nose trunnion',P(1.046,-.19,.858),P(1.046,.19,.858),.031,'steel','gear')
    rod('Nose oleo',pivot,P(1.02,0,.518),.049,'steel','gear','gear_N',24)
    rod('Polished rod',P(1.02,0,.54),P(1.004,0,.369),.036,'silver','gear','gear_N',24)
    # Castoring wheel. It centres before retraction.
    joint('steer_nose',P(1.004,0,.374),(0,0,1),rad(34),'steer','gear','gear_N')
    rod('Fork crown',P(1.006,-.106,.374),P(1.006,.106,.374),.029,'steel','gear','steer_nose')
    for f in (-1,1):
        tube('Fork',[P(1.006,f*.107,.374),P(1.05,f*.107,.25),P(1.148,f*.107,.163)],.017,'steel','gear','steer_nose')
        tube('Drag brace',[P(1.046,f*.034,.858),P(1.203,f*.034,.503),P(1.01,f*.034,.441)],.013,'trim','gear','gear_N')
    rod('Castor axle',P(1.148,-.107,.163),P(1.148,.107,.163),.031,'steel','gear','steer_nose')
    joint('wheel_N',axle,(0,1,0),5*tau,'wheels','gear','steer_nose')
    braked_wheel('Nose',axle,'wheel_N',.163,.099)

# One nacelle mounted above the fuselage. The entire front annulus is open
# through to the independent spinner, blades and stator.
def powerplant():
    duct=[(4.883,.272,2.417,.202),(4.91,.309,2.413,.23),
          (5.06,.354,2.402,.274),(5.283,.37,2.371,.289),(5.824,.367,2.293,.305),
          (6.341,.32,2.239,.266),(6.997,.227,2.112,.209),(7.151,.202,2.079,.189)]
    def shell(s,t,o=0):
        w,z,h=c.profile(duct,s)
        return P(s,(w+o)*math.sin(t),z+(h+o)*cos(t))
    def full(a,b,mat):
        strip('Dorsal nacelle',[[shell(s,t) for t in span(0,tau,60)[:-1]] for s in stations(a,b,.031)],
              mat,'engine',closed=True)
    full(4.883,4.994,'steel')
    full(4.994,5.376,'paint')
    full(6.352,6.967,'paint')
    full(6.967,7.151,'trim')
    def arc(s,y,z,h,t):return P(s,y*sin(t),z+h*cos(t))
    def bell(name,rows,mat):
        strip(name,[[arc(s,w,z,h,t) for t in span(0,tau,64)[:-1]] for s,w,z,h in rows],mat,'engine',closed=True)
    bell('Lip',[(4.883,.272,2.417,.202),(4.878,.266,2.418,.193),(4.891,.253,2.418,.182)],'steel')
    bell('Intake liner',[(4.891,.253,2.418,.182),(4.963,.242,2.416,.193),(5.152,.212,2.39,.208),
          (5.296,.211,2.366,.21)],'smoke')
    bell('Nozzle liner',[(7.151,.202,2.079,.189),(7.146,.18,2.079,.172),(6.703,.135,2.139,.13),
          (6.689,.001,2.139,.001)],'dark')
    rod('Exhaust plug',P(6.68,0,2.139),P(7.056,0,2.074),.06,'steel','engine')
    rod('Fan backing',P(5.275,0,2.381),P(5.415,0,2.368),.231,'dark','engine',None,42)
    core=P(5.183,0,2.388)
    spin('rotor_C',core,(1,0,0),375,'engine')
    oval('Spinner',core,(.084,.062,.062),'steel','engine','rotor_C')
    for i in range(20):
        def blade(t,a):
            az=tau*i/20+.26*t*t+(.105+.022*t)*cos(a)
            return P(5.186+.028*t+.023*cos(a)+.004*sin(a),t*.184*cos(az),2.388+t*.184*sin(az))
        strip('Swept fan blade',[[blade(t,a) for a in span(0,tau,12)[:-1]] for t in span(.218,1,10)],
              'silver' if i%2 else 'steel','engine','rotor_C',True,True)
    tube('Hub stripe',[P(5.183-.0845*math.sqrt(1-r*r),.062*r*cos(7*r),2.388+.062*r*sin(7*r))
             for r in span(.02,.86,20)],.004,'ice','engine','rotor_C')
    rod('FJ33 casing',P(5.334,0,2.367),P(6.39,0,2.235),.171,'steel','engine',None,32)
    for s in (5.453,5.67,5.926,6.204):
        p=P(s,0,2.367-(s-5.33)*.125)
        rod('Turbine band',p,p+Vector((-.053,0,-.007)),.203,'trim','engine',None,36)
    for side,tag in SIDES:
        f,g=.178,1.965
        key='cowl_'+tag
        a,b=shell(5.376,f*side,.026),shell(6.352,f*side,.026)
        joint(key,a,a-b,rad(77*side),'fan_cowl','engine')
        strip('Service cowl',[[shell(s,t*side) for t in span(f+.014,g-.014,25)]+
           [shell(s,t*side,-.011) for t in span(g-.014,f+.014,25)] for s in stations(5.384,6.344)],
           'paint','engine',key,True,True)
        for i,z in enumerate([2.423,2.371,2.282]):
            tube('Engine plumbing',[P(s,side*(.214+.023*sin(6*s)),z-.122*(s-5.451)) for s in span(5.38,6.352,13)],
                 .009,'gold' if not i else 'silver','engine')
    for a,b in ((-.178,.178),(1.965,tau-1.965)):
        patch('Cowl rim',shell,5.376,6.352,a,b,'paint','engine',ns=22,nt=22)
    foil('Pylon',[(P(5.764,0,1.842),2.096),(P(5.867,0,2.013),1.824),(P(5.966,0,2.2),1.308)],
         (-1,0,0),(0,1,0),'cobalt','engine',tc=.25)

TRACK=11.2*.3048
WBASE=11.1*.3048
MAIN=1.148+WBASE
R=.185
def main_gear(w,side,tag):
    # The SF50 has an open wheel recess and a strut fairing. Build the
    # latter on the actual lower wing contour then inverse-rig it.
    pv=P(4.227,side*1.695,.93)
    a=P(MAIN,side*TRACK/2,R)
    key='gear_'+tag
    joint(key,pv,(1,0,0),rad(-90*side),'gear','gear',motion=[(0,0),(1,1)])
    rod('Wing pivot',P(3.874,side*1.695,.93),P(4.48,side*1.695,.93),.016,'steel','gear')
    knee=P(4.102,side*1.58,.228)
    rod('Trunnion housing',pv,P(4.148,side*1.615,.465),.052,'trim','gear',key,24)
    rod('Oleopneumatic leg',P(4.148,side*1.615,.465),knee,.035,'silver','gear',key,24)
    rod('Trailing arm',knee,P(MAIN,side*1.58,R),.024,'steel','gear',key,24)
    rod('Axle',P(MAIN,side*1.564,R),a,.039,'steel','gear',key)
    tube('Torque link',[P(4.124,side*1.592,.388),P(4.242,side*1.579,.294),
                        P(4.344,side*1.575,.206)],.021,'steel','gear',key)
    joint('wheel_'+tag,a,(0,1,0),tau*5,'wheels','gear',key)
    braked_wheel('Main '+tag,a,'wheel_'+tag,R,.133)
    inv=Matrix.Rotation(rad(90*side),3,'X')
    def placed(y,s,h=0):
        p=w.point(y,(s-w.le(y))/(w.te(y)-w.le(y)),-1,h)
        return pv+inv@(p-pv)
    def row(y):
        edge=4.743-max(0,y-1.19)*.29
        vals=span(3.96,edge,15)
        return [placed(y,s,-.009) for s in vals]+[placed(y,s,.003) for s in vals[::-1]]
    strip('Leg fairing',[row(y) for y in span(1.219,1.792,17)],'ink','gear',key,True,True)
    for y,s,z in [(1.291,4.176,.469),(1.488,4.209,.673)]:
        rod('Fairing mount',placed(y,s),P(s,side*1.636,z),.014,'steel','gear',key)

def wing(side,tag):
    def le(y):return 3.328+.095*y
    def te(y):return 5.278-.037*y
    def z(y):return .909+.0583*y
    def thickness(y):return .179-.0172*y
    w=d.Surface(le,te,z,thickness,(0,1,0),(0,0,1),side)
    def prof(y,x,h=0,sign=-1):return w.point(y,(x-le(y))/(te(y)-le(y)),sign,h)
    # Rounded section outside the bay. Form the upper and lower skins
    # independently over the well, including the spar and ribs inside.
    yi,yo=.732,1.86
    start,end=3.901,4.797
    cut=.79
    for a,b in ((.28,yi),(yo,5.541)):
        w.solid('Wing box',span(a,b,20),0,cut,'cobalt','wing',nf=32)
    for positive in (True,False):
        def outline(y):
            leading=le(y)
            trailing=le(y)+(te(y)-le(y))*cut
            front=eased(leading,start,16)
            aft=eased(end,trailing,9)
            if positive:
                return [prof(y,x,0,1) for x in front[:-1]+span(start,end,20)[:-1]+aft]
            ring=[prof(y,x) for x in front]+[P(start,side*y,1.09),P(end,side*y,1.09)]+[prof(y,x) for x in aft]
            return ring
        strip('Spar well' if not positive else 'Top skin',[outline(y) for y in span(yi,yo,24)],
              'cobalt' if positive else 'ink','wing')
    for y in (yi,yo):
        strip('Gear well rib',[[prof(y,s),P(s,side*y,1.09)] for s in span(start,end,19)],'bay','gear')
    for x in (4.025,4.297,4.688):
        rod('Bay tube',P(x,yi*side,1.082),P(x,yo*side,1.082),.006,'steel','gear')
    main_gear(w,side,tag)
    # Rounded upturn and the small stepped rear corner at each wingtip.
    def section(y,front,back,lift,t):
        f=(1-cos(t))*.5
        return P(front+(back-front)*f,y*side,z(y)+lift+sin(t)*(.044-.026*f))
    tip=[(5.541,le(5.541),te(5.541),0),(5.682,3.911,5.081,.012),
         (5.787,4.031,5.089,.038),(5.859,4.293,5.103,.112),(B/2,4.579,5.087,.221)]
    strip('Carbon upturn',[[section(y,l,t,r,f) for f in span(0,tau,48)[:-1]] for y,l,t,r in c.sampled(tip,.012)],
          'paint','wingtip',closed=True,caps=True)
    oval('Position light',P(4.024,5.75*side,1.28),(.088,.038,.039),'red' if side>0 else 'green','wingtip')
    for mat,lo,hi in [('steel',.005,.046),('ice',.046,.056)]:
        patch('Leading edge cuff',lambda y,f,h:w.point(y,f,1,h),2.03,5.56,lo,hi,mat,'wing',off=.004,ns=28,nt=6)
    f0=.811
    k='flap_'+tag
    a,b=.866,3.668
    p,q=[w.point(y,f0,0,-.132) for y in (a,b)]
    joint(k,p,q-p,rad(39),'flaps','wing',probe=w.point(a,1),want=(0,0,-1),motion=[(0,0),(.5,15/39),(1,1)])
    w.solid('Slotted flap',span(a,b,18),f0,1,'paint','wing',k,nf=17)
    for y in (1.135,2.377,3.493):
        p=w.point(y,f0,0,-.132)
        rod('Flap horn',p,w.point(y,.861,0,-.014),.016,'steel','wing',k)
        rod('Flap support',p,w.point(y,.755,0,-.03),.013,'steel','wing')
        oval('Hinge fairing',w.point(y,.755,0,-.082),(.068,.032,.037),'trim','wing')
    w.hinged('aileron_'+tag,3.697,5.501,.809,rad(22),'ailerons','wing','paint',(0,0,side))

def tail(side,tag):
    # Ruddervators mix symmetric pitch and antisymmetric yaw about the same hinge.
    half=14.7*.3048/2
    slope=.766
    z=H-slope*half-.022
    v=d.Surface(lambda y:7.652+.438*y,lambda y:8.957+(L-8.957)*y/half,lambda y:z+slope*y,
                lambda y:.111-.027*y,(0,1,0),(0,0,1),side)
    v.solid('V stabilizer',span(.106,half,22),0,.683,'paint','hstab',nf=19)
    v.solid('V tip',[half-.035,half],.683,1,'silver','hstab',nf=10)
    a,b=.271,half-.048
    p,q=[v.point(y,.701) for y in (a,b)]
    yaw,pitch='yaw_'+tag,'elevator_'+tag
    joint(yaw,p,q-p,rad(11),'rudder','vstab',probe=v.point(a,1),want=(0,0,side))
    rod('Mixer shaft',p,q,.009,'steel','vstab',yaw)
    joint(pitch,p,q-p,rad(15),'elevators','hstab',yaw,probe=v.point(a,1),want=(0,0,1))
    v.solid('Ruddervator',span(a,b,16),.701,.875,'cobalt','hstab',pitch,nf=12)
    v.solid('Ruddervator tip',span(1.73,b,7),.875,1,'paint','hstab',pitch)
    v.hinged('trim_'+tag,a,1.712,.894,rad(13),'trim','hstab','silver',(0,0,-1),parent=pitch)
    # Separate lower fins have a yaw stability augmentation surface.
    fin=d.Surface(lambda y:7.15+1.13*y,lambda y:8.865+.334*y,lambda y:1.448-.743*y,
                  lambda y:.063,(0,1,0),(0,0,1),side)
    fin.solid('Ventral fin',span(.106,.522,9),0,.683,'ink','vstab',nf=18)
    fin.hinged('damper_'+tag,.209,.504,.711,rad(12),'yaw_sas','vstab','trim',(0,0,side))

LABELS={
'gear':('起落架','Landing gear','降着装置'),'wheels':('機輪','Wheels','車輪'),
'steer':('前輪偏轉','Nosewheel caster','前輪の首振り'),
'cabin_doors':('上下分離客艙門','Clamshell door','上下開き客室ドア'),
'cargo_aft':('行李艙門','Baggage hatch','手荷物室扉'),
'flaps':('襟翼','Flaps','フラップ'),'ailerons':('副翼','Ailerons','補助翼'),
'elevators':('V 尾俯仰','Ruddervator pitch','V尾翼のピッチ'),
'rudder':('V 尾偏航','Ruddervator yaw','V尾翼のヨー'),
'trim':('俯仰配平片','Pitch trim tabs','ピッチトリムタブ'),
'yaw_sas':('腹鰭偏航增穩面','Ventral yaw SAS','腹びれのヨー安定板'),
'fan_cowl':('引擎整流罩','Engine cowls','エンジンカウル')}

def build():
    reset(L,'blue')
    for name,rgb in dict(cobalt=(.015,.063,.236),paint=(.028,.137,.444),ice=(.79,.849,.94),
        control=(.52,.61,.72),glass=(.012,.037,.055),trim=(.135,.169,.211),ink=(.027,.037,.054),
        ivory=(.847,.791,.607),steel=(.41,.469,.58),rubber=(.023,.027,.032),bay=(.07,.093,.12)).items():
        d.M[name]=c.material(name,rgb,.54 if name in ('steel','silver') else .18)
    save=d.X
    try:
        d.X=X
        cabin()
        for side,tag in SIDES:
            shell(side)
            nose_bay(side,tag)
            wing(side,tag)
            tail(side,tag)
        nosegear()
        powerplant()
    finally:d.X=save
    for ob in d.OBJECTS:ob['modelLabel']=True
    prepare_skin()
    ctrl=[(k,tr(*name),-1 if k in ('ailerons','elevators','steer','rudder','trim','yaw_sas') else 0)
          for k,name in LABELS.items()]
    opts=dict(batch=312,revision=3,wheelRadius=R*12/L,wheelCycleTurns=5,engines=1,takeoffFlaps=.5,
              viewExtent=round(6.1*B/L,3),fixedGear=False,tailwheel=False,concept=False)
    anchors=dict(cockpit=P(1.211,.52,1.47),windshield=P(1.964,.522,1.932),
                 fuselage=P(3.776,.833,1.513),gear=P(MAIN,TRACK*.5,.18),
                 engine=P(5.544,.326,2.396),wing=P(4.094,3.62,1.19),wingtip=P(4.676,5.87,1.44),
                 vstab=P(8.069,.434,1.117),hstab=P(8.752,1.675,2.886))
    d.export_model('visionjet','visionjet','SKY ARCHIVE / G3 Vision Jet, SF50 AFM 1-1 and 1-2',
                   ctrl,anchors,animate,takeoff=opts)

if __name__=='__main__':build()
