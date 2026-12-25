"""Baron G58, TH-2538+ exterior. Textron S&D (2022) figures 1/2.
Stations aft of radome, port +Y. Surface angles and hidden details are
visual approximations. Keep actual holes in both wings and the nose.
"""
from functools import lru_cache
from airframe_parts import *
from transport_parts import braked_wheel,animate

L,B,H=9.09,11.53,2.97
def X(s):return L/2-s
def P(s,y,z):return Vector((X(s),y,z))
SIDES=((1,'L'),(-1,'R'))
# The manufacturer's dimension diagram labels the MAIN TRACK, not
# the longitudinal distance. Axle stations from the starboard drawing.
MAIN,NOSE,TRACK=3.217,.699,2.92
N0,N1,NW=.475,1.944,.177
M0,M1,MI,MO,MS=2.92,3.513,.54,1.663,1.061
ENTRY=(2.524,3.307,1.169,2.019)
REAR=(4.109,5.252,1.068,1.957)
BAG=(1.024,1.999,1.351,1.707)
LOFT=[(0,.006,1.409,1.426),(.041,.115,1.327,1.499),(.183,.213,1.235,1.58),
      (.45,.315,1.078,1.653),(.796,.397,.96,1.716),(1.245,.48,.839,1.783),
      (1.674,.529,.766,1.812),(1.992,.547,.788,1.817),(2.12,.551,.768,1.844),
      (2.452,.56,.729,2.048),(2.735,.565,.707,2.215),(2.958,.568,.681,2.253),
      (3.433,.565,.657,2.222),(4.07,.559,.659,2.132),(4.535,.543,.674,2.068),
      (5.275,.488,.721,1.954),(5.905,.419,.773,1.861),(6.651,.341,.867,1.797),
      (7.201,.286,.929,1.741),(7.75,.209,.982,1.704),(8.102,.168,1.041,1.627),
      (8.471,.118,1.127,1.442),(8.64,.069,1.183,1.344),(8.727,.009,1.228,1.257)]
@lru_cache(None)
def ring(s):
    w,k,t=c.profile(LOFT,s)
    # The cowling fairs into a straight longitudinal door opening.
    line=1.055-.331*(s-N0)/(N1-N0)
    blend=min(1,max(0,(s-N0+.28)/.28),max(0,(N1+.34-s)/.34))
    return w,k*(1-blend)+line*blend,t
def eased(a,b,n):return [a+(b-a)*(.5-.5*cos(t)) for t in span(0,pi,n)]
def width(s,z):
    w,k,t=ring(s)
    return w*max(0,1-abs((2*z-t-k)/(t-k))**2.46)**(1/2.46)
def wall(s,z,side=-1,h=0):return P(s,side*(width(s,z)+h),z)
def keel(s,y):
    w,k,t=ring(s)
    return (t+k-(t-k)*max(0,1-abs(y/w)**2.46)**(1/2.46))*.5
def stripe(s):
    return c.profile([(0,1.416),(.437,1.322),(1.783,1.179),(2.556,1.254),(3.074,1.263),
                      (4.271,1.266),(6.693,1.524),(7.633,1.439),(8.727,1.237)],s)[0]

def paint(side,a,b,key=None):
    # Curved waterline, fine silver pinstripe and navy return.
    for off,hue,t in ((0,'ink',.046),(.059,'steel',.01),(.104,'navy',.019)):
        def line(s,z,h):
            fade=min(1,s/.58,(8.727-s)/.975)
            return wall(s,stripe(s)+z*fade,side,.004)
        patch('Racing stripe',line,a,b,off-t,off+t,hue,'fuselage',key,ns=max(6,int((b-a)*24)),nt=3)

def shell(side):
    ends=sorted({0,N0,N1,8.727, *[s for rect in (ENTRY,REAR,BAG) for s in rect[:2]]})
    for a,b in zip(ends,ends[1:]):
        s0=.5*(a+b)
        hole=next((r for r in (BAG,ENTRY,REAR) if r[0]<s0<r[1] and side<0),None)
        def lower(s):return keel(s,NW) if N0<s0<N1 else ring(s)[1]
        def upper(s):return ring(s)[2]
        def belt(s):
            z=stripe(s)-.042
            return min(max(z,lower(s)+.004),upper(s)-.004)
        stages=[(lower,upper,'white')]
        if not hole or hole==BAG:
            stages=[(lower,belt,'navy'),(belt,upper,'white')]
            paint(side,a,b)
        else:stages=[(lower,lambda s:hole[2],'navy'),(lambda s:hole[3],upper,'white')]
        if hole==BAG:
            stages[1]=(belt,lambda s:BAG[2],'white')
            stages.append((lambda s:BAG[3],upper,'white'))
        for lo,hi,mat in stages:
            strip('Pressure shell',[[wall(s,z,side) for z in eased(lo(s),hi(s),32)]
                for s in span(a,b,max(5,math.ceil((b-a)/.046)))],mat,'fuselage')
    for x in [0,8.727]:
        w,k,t=ring(x)
        strip('Cap',[[wall(x,z,side),P(x,0,z)] for z in eased(k,t,14)],'white','fuselage')
    # One-piece wraparound windshield, continuous across the centre line.
    def canopy(s,t,h):
        w,k,top=ring(s)
        def p(t):return math.copysign(abs(t)**(2/2.46),t)
        return P(s,(w+h)*p(sin(t)),(top+k)/2+((top-k)/2+h)*p(cos(t)))
    if side>0:
        pane('Single windscreen',canopy,[(2.02,0),(2.071,.636),(2.189,.94),(2.347,.992),
             (2.679,.586),(2.751,.413),(2.769,0),(2.751,-.413),(2.679,-.586),
             (2.347,-.992),(2.189,-.94),(2.071,-.636)],'windshield',radius=.29)
    for i,(key,q) in enumerate([
        ('pilot',[(2.553,1.61),(3.235,1.602),(3.213,1.985),(2.894,2.001)]),
        (None,[(3.4,1.595),(3.983,1.551),(3.979,1.952),(3.436,2.026)]),
        ('aft_a',[(4.169,1.532),(4.629,1.51),(4.612,1.796),(4.188,1.807)]),
        ('aft_b',[(4.752,1.498),(5.188,1.471),(5.169,1.775),(4.779,1.798)])]):
        pane('Cabin glazing',lambda s,z,h:wall(s,z,side,h-.028 if h<0 else h),
             q,'fuselage',key if side<0 else None,radius=.238,off=.011)
    for s in (.575,2.151):
        w,k,t=ring(s)
        tube('Radome seam' if s<1 else 'Cowling joint',
             [wall(s,z,side,.002) for z in eased(keel(s,NW) if s<1 else 1.362,t if s<1 else 1.695,21)],.003,'steel','cockpit')
    rod('Static port',wall(1.997,1.154,side),wall(1.997,1.154,side,.012),.012,'silver','cockpit')

def cabin():
    for rect in (BAG,ENTRY,REAR):
        a,b,k,t=rect
        for s in (a,b):
            strip('Jamb',[[wall(s,z),wall(s,z,-1,-.036)] for z in span(k,t,14)],'ink','fuselage')
        for z in (k,t):
            strip('Threshold',[[wall(s,z),wall(s,z,-1,-.035)] for s in span(a,b,22)],'steel','fuselage')
    mid=4.688
    for key,(a,b,k,t),angle in [('nose_lid',BAG,-75),('pilot',ENTRY,67),
             ('aft_a',(REAR[0],mid,*REAR[2:]),97),('aft_b',(mid,REAR[1],*REAR[2:]),-101)]:
        if key=='nose_lid':
            u,v=P(a,-.424,t+.024),P(b,-.424,t+.024)
            joint(key,u,u-v,rad(angle),'nose_hatch','fuselage')
        else:
            seq=[(0,0),(.7,1),(1,1)] if key=='aft_a' else [(0,0),(.245,0),(1,1)]
            s=a if angle>0 else b
            joint(key,wall(s,1.469,-1,.012),(0,0,1),rad(angle),
                  'cabin_doors' if key=='pilot' else 'cargo_aft','fuselage',motion=seq)
            paint(-1,a+.012,b-.012,key)
        l,h=a+(.011),b-.011
        for top in ((True,) if key=='nose_lid' else (True,False)):
            rows=[]
            for s in span(l,h,24):
                z0=k+.012 if key=='nose_lid' or not top else stripe(s)-.043
                z1=t-.012 if top else stripe(s)-.043
                rows.append([wall(s,z) for z in span(z0,z1,24)]+[wall(s,z,-1,-.023) for z in span(z1,z0,24)])
            strip('Arched door skin',rows,'white' if top else 'navy','fuselage',key,True,True)
        s=h-.12 if angle>0 else l+.115
        z=k+.249 if key!='nose_lid' else k+.076
        rod('Latch',wall(s-.055,z,-1,.017),wall(s+.055,z,-1,.017),.015,'steel','fuselage',key)
        for ht in [.205,.794]:
            if key=='nose_lid':
                s=l+ht*(h-l)
                rod('Lid pivot',wall(s-.044,t,-1,.026),wall(s+.044,t,-1,.026),.012,'steel','fuselage',key)
            else:
                s=l if angle>0 else h
                z=k+(t-k)*ht
                rod('Barrel hinge',wall(s,z-.035,-1,.015),wall(s,z+.035,-1,.015),.011,'silver','fuselage',key)
    for z in (1.272,1.696):
        strip('Forward hold',[[P(s,0,z),wall(s,z,-1,-.04)] for s in span(BAG[0],BAG[1],20)],'bay','fuselage')
    strip('Hold bulkhead',[[P(s,0,1.249),P(s,0,1.706)] for s in BAG[:2]],'trim','fuselage')
    strip('Carpet',[[wall(s,.926,1,-.011),wall(s,.926,-1,-.011)]
                     for s in span(2.215,5.797,32)],'trim','cockpit')
    rod('Side step',P(5.109,-.314,.802),P(5.109,-.631,.568),.022,'steel','fuselage')
    rod('Step pad',P(5.001,-.638,.558),P(5.214,-.638,.558),.024,'ink','fuselage')
    for y in (-.208,.208):
        for s,face in ((3.053,1),(3.576,-1),(4.852,1)):
            oval('Pedestal',P(s,y,1.029),(.122,.103,.119),'trim','cockpit')
            oval('Club seat',P(s,y,1.148),(.231,.19,.077),'ivory','cockpit')
            oval('Upholstery',P(s+.18*face,y,1.402),(.072,.194,.303),'ivory','cockpit')
            oval('Head restraint',P(s+.199*face,y,1.743),(.053,.126,.077),'ivory','cockpit')
            for f in (-1,1):
                rod('Headrest rail',P(s+.188*face,y+f*.067,1.636),P(s+.196*face,y+f*.067,1.722),.009,'steel','cockpit')
        rod('Control column',P(2.355,y,1.392),P(2.58,y,1.358),.027,'ink','cockpit')
        tube('Control yoke',[P(2.58,y+v,z) for v,z in [(-.128,1.473),(-.109,1.356),(0,1.358),(.109,1.356),(.128,1.473)]],.014,'ink','cockpit')
        for dx,w,z,mat in [(0,.19,.145,'ink'),(.011,.145,.094,'glass')]:
            strip('Flight display',[[P(2.375+dx+u,y+v,1.537+h) for v,h in
                  [(-w,-z),(w,-z),(w,z),(-w,z)]] for u in (-.009,0)],mat,'cockpit',closed=True,caps=True)
    # Instrument coaming and the hinged right baggage compartment.
    oval('Coaming',P(2.325,0,1.641),(.164,.43,.058),'ink','cockpit')
    for x,h in [(3.535,.091),(4.416,.186),(6.144,.114)]:
        z=ring(x)[2]
        foil('Antenna',[(P(x,0,z-.021),.164),(P(x+.1,0,z+h),.037)],(-1,0,0),(0,1,0),'white','fuselage',tc=.21)

def axle(tag,pt,parent,r,w):
    key='wheel_'+tag
    joint(key,pt,(0,1,0),tau*5,'wheels','gear',parent)
    braked_wheel(tag,pt,key,r,w)

def nosegear():
    for side,tag in SIDES:
        key='fore_door_'+tag
        a,b=(P(x,side*NW,ring(x)[1]-.006) for x in (N0,N1))
        # Hinge line lies outside the curved skin, between the two knuckles.
        joint(key,a,b-a,rad(-side*88),'gear','gear',
              motion=[(0,1),(.743,1),(.851,.58),(.95,0),(1,0)] if side>0
                     else [(0,1),(.784,1),(.886,.63),(1,0)])
        strip('Nose door',[[P(s,y*side,keel(s,y)-.003+h) for h,ys in
            [(0,span(.00028,NW-.009,12)),(.009,span(NW-.009,.00028,12))] for y in ys]
            for s in span(N0+.006,N1-.006,53)],'navy','gear',key,True,True)
        if side==1:
            # Stepped meeting edge. Port door closes first into the well.
            strip('Centre seal',[[P(s,y,keel(s,y)+h) for y,h in
                     [(.013,.005),(.013,.015),(-.02,.015),(-.02,.011),(.008,.011),(.008,.005)]]
                 for s in span(N0+.009,N1-.009,51)],'trim','gear',key,True,True)
        strip('Nose jamb return',[[P(s,y*side,keel(s,y)+.021) for y in (NW-.028,NW)]
              for s in span(N0,N1,59)],'ink','gear')
        for s,sign in [(N0,1),(N1,-1)]:
            strip('Nose stop lip',[[P(x,y,keel(x,y)+.024) for x in (s,s+sign*.041)]
                for y in span(0,side*NW,13)],'ink','gear')
        for t in (.047,.963):
            axis=a.lerp(b,t)
            s=N0+(N1-N0)*t
            rod('Hinge foot',a.lerp(b,t+.026),P(s+.037,side*(NW+.014),keel(s+.037,NW+.014)+.005),.006,'trim','gear')
            rod('Knuckle arm',axis,P(s,side*(NW-.025),keel(s,NW-.025)),.008,'steel','gear',key)
        strip('Nose sill',[[P(s,NW*side,keel(s,NW)),P(s,NW*side,1.263)]
                           for s in span(N0,N1,54)],'bay','gear')
        for t in (.047,.963):
            u,v=a.lerp(b,t-.027),a.lerp(b,t+.027)
            rod('Keeper',u,v,.014,'steel','gear')
            rod('Nose knuckle',u,v,.011,'trim','gear',key)
        for s in (N0,N1):
            strip('Wheel stop',[[P(s,y,keel(s,y)),P(s,y,1.263)] for y in span(0,side*NW,12)],'trim','gear')
    strip('Nose roof',[[P(s,y,1.263) for y in (-NW,NW)] for s in (N0,N1)],'bay','gear')
    pivot=P(.744,0,1.093)
    key='gear_N'
    joint(key,pivot,(0,1,0),rad(90),'gear','gear',motion=[(0,0),(.09,0),(.777,1),(1,1)])
    rod('Nose trunnion',P(.744,-NW,1.093),P(.744,NW,1.093),.039,'steel','gear')
    rod('Nose barrel',pivot,P(.761,0,.544),.043,'white','gear',key)
    rod('Side brace',P(.787,0,.793),P(.846,0,.757),.014,'steel','gear',key)
    rod('Drag link',P(.846,0,.757),P(.772,0,.613),.013,'white','gear',key)
    sw='steering'
    joint(sw,P(.761,0,.544),(.062,0,-.364),rad(17),'steer','gear',key)
    rod('Piston',P(.761,0,.548),P(.737,0,.407),.027,'steel','gear',sw)
    rod('Taxi light',P(.721,0,.479),P(.657,0,.479),.048,'ink','gear',sw,28)
    rod('Lens',P(.657,0,.479),P(.649,0,.479),.043,'ice','gear',sw,28)
    for side,_ in SIDES:
        tube('Fork',[P(.737,0,.407),P(.737,.119*side,.372),P(NOSE,side*.119,.18)],.021,'white','gear',sw)
    rod('Axle',P(NOSE,-.119,.18),P(NOSE,.119,.18),.021,'steel','gear',sw)
    axle('N',P(NOSE,0,.18),sw,.18,.122)

def main_gear(side,tag,bottom):
    # Port leg rotates about -X, starboard +X, inside edge of each
    # inner door is pinned. Outer trapezoidal skin is bolted to the leg.
    def V(y,z,x=MAIN):return P(x,side*y,z)
    key='gear_'+tag
    p=V(1.486,.912)
    joint(key,p,(1,0,0),rad(-90*side),'gear','gear',motion=[(0,0),(.268,0),(.89,1),(1,1)])
    rod('Spar pin',V(1.486,.912,M0),V(1.486,.912,M1),.038,'steel','gear')
    rod('Main socket',p,V(1.586,.553),.046,'white','gear',key)
    rod('Oleo',V(1.586,.568),V(1.613,.224),.025,'steel','gear',key)
    tube('Torque links',[V(1.586,.547),V(1.591,.434,MAIN+.122),V(1.604,.301)],.014,'white','gear',key)
    rod('Axle',V(1.613,.224),V(TRACK/2,.224),.028,'steel','gear',key)
    axle(tag,V(TRACK/2,.224),key,.224,.158)
    a,b=[bottom(MI+.007,x,-.028) for x in (M0,M1)]
    inner='inner_'+tag
    joint(inner,a,b-a,rad(84*side),'gear','gear',motion=[(0,0),(.22,1),(.75,1),(1,0)])
    for u in (.12,.88):
        rod('Leaf pin',a.lerp(b,u-.057),a.lerp(b,u+.057),.01,'steel','gear')
        rod('Leaf sleeve',a.lerp(b,u-.062),a.lerp(b,u+.062),.008,'silver','gear',inner)
        rod('Inboard arm',a.lerp(b,u),bottom(MI+.031,M0+(M1-M0)*u,.001),.008,'trim','gear',inner)
        rod('Inner mount',a.lerp(b,u+.059),bottom(MI-.011,M0+(M1-M0)*(u+.059),0),.008,'trim','gear')
    # Short, tapered moving outer leaf and matching fixed fillets.
    openrot=Matrix.Rotation(side*pi/2,3,'X')
    def half(y):return .178+min(1,max(0,(y-MS)/.331))*.114
    for sign in (-1,1):
        strip('Well fillet',[[bottom(y,x,0) for x in (MAIN+sign*half(y),M0 if sign<0 else M1)]
                              for y in span(MS,MO,17)],'white','wing')
    def skin(y,x,h):
        relief=.039*math.exp(-((x-MAIN-.017)/.123)**4-((y-1.044)/.314)**4)
        return bottom(y,x,h-relief)
    for name,lo,hi,token in [('Inboard door',MI+.012,MS-.002,inner),('Outer door',MS+.002,1.622,key)]:
        def pt(x,y,z):
            r=skin(y,x,z)
            return r if token==inner else p+openrot@(r-p)
        def row(y):
            w=half(y)-.006 if token==key else .291
            return [pt(x,y,z) for z,order in [(-.004,1),(.007,-1)]
                    for x in span(MAIN-order*w,MAIN+order*w,13)]
        strip(name,[row(y) for y in span(lo,hi,24)],'white','gear',token,True,True)
    for sign in (-1,1):
        strip('Fillet lip',[[bottom(y,MAIN+sign*(half(y)+h),.014) for h in (-.035,.015)]
            for y in span(MS,1.298,17)],'ink','gear')
    # Returns along the ribs. They follow the bay contour inside the door.
    for x,m in [(M0,1),(M1,-1)]:
        strip('Rib flange',[[bottom(y,s,.023) for s in [x,x+m*.039]]
              for y in span(MI,1.274,20)],'ink','gear')
    strip('Inner lip',[[bottom(y,s,.018) for y in [MI,MI+.032]]
          for s in span(M0,M1,15)],'steel','gear')
    strip('Lap',[[skin(y,s,-.014) for y in [MS-.029,MS+.034]]
          for s in span(M0+.011,M1-.011,31)],'ink','gear',inner)
    strip('Outer jamb',[[bottom(y,s,-.014) for y in [1.604,1.632]] for s in span(M0,M1,26)],'white','gear')
    # Fixed strip inboard of the nacelle, beyond the trunnion.
    strip('Outer sill',[[bottom(y,x,0) for x in span(M0,M1,18)] for y in span(1.627,MO,5)],'white','wing')
    for z in (.584,.743):
        y=z-.912+1.486
        rod('Door brace',V(1.531,z),p+openrot@(skin(y,MAIN,.004)-p),.012,'trim','gear',key)

def hinged_panel(w,key,ch,part,a,b,f,deg,want,mat,tab=None):
    p,q=[w.point(u,f) for u in (a,b)]
    joint(key,p,q-p,rad(deg),ch,part,probe=w.point(a,1),want=want)
    if not tab:
        w.solid(key,span(a,b,16),f,1,mat,part,key,nf=15)
    else:
        u,v,tc=tab
        for i,j,h in [(a,u,1),(u,v,.876),(v,b,1)]:
            w.solid(key,span(i,j,9),f,h,mat,part,key,nf=13)
        p,q=[w.point(y,.897) for y in (u,v)]
        k=key+'_tab'
        joint(k,p,q-p,rad(16),tc,part,key,probe=w.point(u,1),want=want)
        w.solid('Trim tab',span(u+.013,v-.013,9),.897,1,'steel',part,k)

def wing(side,tag):
    def le(y):return 2.436+.09*y
    def te(y):return 4.687-.228*y
    def height(y):return .826+.102*y
    w=d.Surface(le,te,height,lambda y:.183-.01*y,(0,1,0),(0,0,1),side)
    def prof(y,x,h=0,face=-1):return w.point(y,(x-le(y))/(te(y)-le(y)),face,h)
    for x,y in ((.311,MI),(MO,5.626)):
        w.solid('Wing box',span(x,y,30),0,.779,'white','wing',nf=39)
    for face in (1,-1):
        def section(y):
            top=le(y)+.779*(te(y)-le(y))
            fore=eased(le(y),M0,23)
            aft=eased(M1,top,10)
            if face>0:return [prof(y,s,0,1) for s in fore[:-1]+span(M0,M1,21)[:-1]+aft]
            return ([prof(y,s) for s in fore]+[P(s,side*y,height(y)+.15) for s in [M0,M1]]
                +[prof(y,s) for s in aft])
        strip('Wheel well' if face<0 else 'Carry through',[section(y) for y in span(MI,MO,31)],'white','wing')
    for y in (MI,MO):
        strip('Well rib',[[prof(y,s),P(s,side*y,height(y)+.15)] for s in span(M0,M1,16)],'bay','gear')
    main_gear(side,tag,prof)
    # Aileron nose sits behind the rear spar. Carry the centre web
    # into the narrow clearance instead of leaving an open sky slit.
    for u,v,end in [(.633,3.25,.793),(3.25,5.6,.808)]:
        breaks=[u,v] if u<1 else [u,3.387,3.407,4.371,4.391,5.455,5.475,v]
        for lo,hi in zip(breaks[::2],breaks[1::2]):
            strip('Rear spar seal',[[w.point(y,f) for f in (.775,end)] for y in span(lo,hi,17)],
                  'trim','wing')
    # Two visible hinge stations under each flap, not jet fairings.
    a,b=.632,3.239
    k='flap_'+tag
    offset=-.115
    p,q=[w.point(y,.803,0,offset) for y in (a,b)]
    joint(k,p,q-p,rad(30),'flaps','wing',probe=w.point(a,1),want=(0,0,-1))
    w.solid('Flap',span(a,b,22),.797,1,'white','wing',k,nf=20)
    for y in (.845,2.991):
        r=w.point(y,.803,0,offset)
        rod('Flap hinge',r,w.point(y,.876,0,-.017),.011,'steel','wing',k)
        rod('Flap support',r,w.point(y,.717,0,-.035),.013,'white','wing')
    w.solid('Root fillet',span(.31,.623,6),.779,1,'white','wing')
    hinged_panel(w,'aileron_'+tag,'ailerons','wing',3.264,5.592,.811,20,(0,0,side),'white',
                 (3.476,4.072,'roll_trim') if side>0 else None)
    if side<0:
        for lo,hi,key in ((.09,.771,None),(.81,.995,k)):
            patch('Wing walk',lambda y,f,h:w.point(y,f,1,.005),.641,1.029,lo,hi,'ink','wing',key,ns=12,nt=25)
    for y in (3.397,4.381,5.465):
        a=w.point(y,.804)
        rod('Pivot tube',w.point(y,.758),a,.007,'steel','wing')
        rod('Aileron bearing',w.point(y,.797),w.point(y,.845),.008,'trim','wing','aileron_'+tag)
    # Dark deice boots outboard of nacelles with position light and tip lens.
    for k in (1,-1):
        patch('Boot',lambda y,f,h:w.point(y,f,k,.003*k),2.349,5.487,.002,.057,'ink','wing',nt=15)
    tip=[(5.626,le(5.626),te(5.626),.046),(5.692,2.983,3.361,.044),
         (5.747,3.023,3.312,.034),(5.765,3.088,3.251,.013)]
    strip('Rounded cap',[[P((l+r)/2-(r-l)*cos(u)/2,y*side,height(y)+z*sin(u))
          for u in span(0,tau,32)[:-1]] for y,l,r,z in c.sampled(tip,.009)],'navy','wingtip',closed=True,caps=True)
    oval('Lens',P(3.048,side*5.657,1.411),(.106,.066,.045),'red' if side>0 else 'green','wingtip')
    oval('Recognition',P(2.915,side*5.238,1.363),(.034,.083,.027),'ice','wingtip')

def tail(side,tag):
    w=d.Surface(lambda y:7.072+.111*y,lambda y:8.33-.111*y,
           lambda y:1.365+.016*y,lambda y:.116,(0,1,0),(0,0,1),side)
    w.solid('Tailplane',span(.054,2.322,32),0,.634,'white','hstab',nf=23)
    hinged_panel(w,'elevator_'+tag,'elevators','hstab',.281,2.311,.671,21,(0,0,1),'white',
                 (.533,1.457,'trim'))
    strip('Tailplane hinge web',[[w.point(y,f) for f in (.627,.664)]
                               for y in span(.279,2.316,21)],'trim','hstab')
    w.solid('Root',span(.078,.271,4),.634,1,'white','hstab')
    strip('Tail cap',[[P(7.689-r*cos(t),y*side,1.401+z*sin(t)) for t in span(0,tau,28)[:-1]]
          for y,r,z in [(2.322,.352,.046),(2.39,.311,.035),(2.425,.182,.013)]],'white','hstab',closed=True,caps=True)
    if side<0:return
    # Straight swept rudder axis, filleted leading edge at the spine.
    def fr(z):return c.profile([(1.412,6.068),(1.721,6.675),(1.776,6.996),(1.866,7.191),
            (2.689,8.003),(2.924,8.234),(2.934,8.255)],z)[0]
    def edge(z):return 8.268+.303*(z-1.41)
    def back(z):return L+.337*(z-2.934)
    def half(z):return .103-.045*(z-1.41)
    def outline(z):
        front=fr(z)
        aft=edge(z)-.015
        return [P(front+(aft-front)*(.5-.5*cos(t)),.0+half(z)*v*(.36+.64*sin(t)**.63)*min(1,t*2.53),z)
               for v,angles in ((1,span(0,pi,23)),(-1,span(pi,0,23)[:-1])) for t in angles]
    strip('Fin',[outline(z) for z in span(1.412,2.934,84)],'white','vstab',closed=True,caps=True)
    p,q=[P(edge(z),0,z) for z in (1.501,2.934)]
    joint('rudder',p,q-p,rad(25),'rudder','vstab')
    rod('Rudder spar',p,q,.011,'ink','vstab',None,24)
    # Continuous flexible seal in the rudder gap and painted tip flashes.
    strip('Seal web',[[P(s,0,z) for s in (edge(z)-.019,edge(z)+.006)]
                      for z in span(1.516,2.933,61)],'ink','vstab')
    for sign in (-1,1):
        for low,high,mat in [(2.813,2.856,'steel'),(2.864,2.929,'navy')]:
            strip('Fin flash',[[P(fr(z)+(edge(z)-.015-fr(z))*(.5-.5*cos(t)),
               sign*(.004+half(z)*(.36+.64*sin(t)**.63)*min(1,t*2.53)),z)
               for t in span(.19,pi,24)] for z in span(low,high,6)],mat,'vstab')
    def panel(a,b,lo,hi,name,key):
        strip(name,[[P(edge(z)+(back(z)-edge(z))*u,y*half(z)*(.375-.323*u),z)
            for y,r in [(1,[lo,hi]),(-1,[hi,lo])] for u in r] for z in span(a,b,17)],
            'white' if key=='rudder' else 'control','vstab',key,True,True)
    for z1,z2,u in [(1.543,1.766,1),(1.766,2.416,.71),(2.416,2.934,1)]:
        panel(z1,z2,.052,u,'Rudder','rudder')
    p,q=[P(edge(z)+.753*(back(z)-edge(z)),0,z) for z in (1.779,2.401)]
    joint('yawtab',p,q-p,rad(16),'yaw_trim','vstab','rudder')
    panel(1.779,2.401,.755,1,'Rudder tab','yawtab')
    for a,b,mat in [(2.813,2.856,'steel'),(2.864,2.929,'navy')]:
        for sign in (-1,1):
            strip('Rudder flash',[[P(edge(z)+(back(z)-edge(z))*u,sign*(.004+half(z)*(.375-.323*u)),z)
                for u in (.052,1)] for z in span(a,b,6)],mat,'vstab','rudder')
    oval('Beacon',P(8.43,0,2.935),(.066,.034,.035),'red','vstab')

def powerplant(side,tag):
    y=1.843*side
    z=1.197
    # Three individual McCauley blades. Both engines rotate clockwise
    # viewed from behind. Feathering uses the radial axis of each root.
    spin_key='prop_'+tag
    center=P(1.201,y,z)
    spin(spin_key,center,(-1,0,0),265,'engine')
    def V(s,t,h):return P(s,y+t,z+h)
    strip('Polished spinner',[[V(s,r*cos(f),r*sin(f)) for f in span(0,tau,48)[:-1]]
        for s,r in c.sampled([(.891,.006),(.94,.048),(1.103,.116),(1.225,.14),(1.324,.141)],.019)],
        'steel','engine',spin_key,True,True)
    rod('Drive shaft',V(1.318,0,0),V(1.575,0,0),.067,'steel','engine',spin_key,32)
    for i in range(3):
        a=pi/2+tau/3*i
        dv,dh=cos(a),sin(a)
        ax=Vector((0,dv,dh))
        key=spin_key+'_'+str(i)
        joint(key,center,ax,rad(-62),'pitch','engine',spin_key)
        rod('Pitch collar',center+ax*.123,center+ax*.19,.032,'steel','engine',key,24)
        def section(r):
            f=r/.9779
            b=rad(12+52*(1-f)**2)
            width=.034+.044*sin(pi*f)**.85-.016*f**6
            pts=[]
            for t in span(0,tau,18)[:-1]:
                u=cos(t)*width
                w=sin(t)*width*.149
                ds=u*sin(b)+w*cos(b)
                dt=u*cos(b)-w*sin(b)
                pts.append(V(1.201+ds,dv*r-dh*dt,dh*r+dv*dt))
            return pts
        for l,h,mat in [(.151,.901,'ink'),(.901,.919,'white'),(.919,.943,'ink'),(.943,.9779,'white')]:
            strip('Airfoil',[section(u) for u in span(l,h,18 if l<.4 else 3)],mat,'engine',key,True,True)
    stations=[(1.347,.238,.181),(1.373,.356,.237),(1.436,.399,.251),(1.512,.419,.267),
              (1.895,.444,.291),(2.223,.45,.318),(2.41,.446,.325),(2.525,.435,.316)]
    def cow(s,t,h=0):
        def f(t):return math.copysign(abs(t)**.789,t)
        w,v=c.profile(stations,s)
        return V(s,(w+h)*f(sin(t)),(v+h)*f(cos(t)))
    def cover(name,x1,x2,a,b,mat,key=None):
        strip(name,[[cow(s,t) for t in span(a,b,25)]+[cow(s,t,-.012) for t in span(b,a,25)]
                    for s in span(x1,x2,17)],mat,'engine',key,True,True)
    for out in (-1,1):
        cover('Split nose bowl',1.347,1.534,0,pi*out,'navy')
        cover('Lower tub',1.534,2.364,1.626*out,pi*out,'navy')
        cover('Aft bulkhead',2.364,2.525,0,pi*out,'white')
        cover('Centre spine',1.534,2.364,0,.094*out,'white')
        key='bonnet_'+tag+('p' if out==1 else 's')
        a,b=[cow(s,out*.1,.021) for s in (1.551,2.345)]
        joint(key,a,a-b,rad(out*71),'engine_access','engine')
        cover('Upper cowl',1.549,2.349,.123*out,1.589*out,'white',key)
        rod('Cowl pin',a,b,.011,'steel','engine')
        for x in (1.611,1.923,2.287):
            rod('Cowl knuckle',a.lerp(b,(x-1.59)/.794),a.lerp(b,(x-1.51)/.794),.012,'trim','engine',key)
            rod('Fastener',cow(x,1.432*out),cow(x,1.432*out,.008),.012,'steel','engine',key)
        # Opposed cylinders, pushrods, fins and ignition leads exposed on opening.
        for i in range(3):
            s=1.675+.224*i+out*.021
            rod('Cylinder',V(s,.083*out,0),V(s,.324*out,0),.077,'trim','engine',None,24)
            for p in span(.143,.312,10):
                rod('Cooling fins',V(s,p*out,0),V(s,(p+.008)*out,0),.096,'steel','engine',None,20)
            oval('Head',V(s,.328*out,0),(.089,.044,.089),'ink','engine')
            for ds in (-.046,.046):
                rod('Push rod',V(s+ds,.07*out,.095),V(s+ds,.334*out,.079),.01,'steel','engine')
            tube('HT lead',[V(s,.339*out,.033),V(s+.042,.356*out,.099),
                 V(s+.083,.237*out,.145),V(s+.086,.08*out,.107)],.008,'coral','engine')
        oval('Intake lip',V(1.365,.261*out,.048),(.051,.115,.115),'steel','engine')
        oval('Intake recess',V(1.355,.261*out,.047),(.061,.099,.093),'dark','engine')
        for dz in (-.03,0,.03):
            rod('Grille',V(1.31,.189*out,.049+dz),V(1.31,.323*out,.049+dz),.005,'trim','engine')
        strip('Cowl striping',[[cow(s,t,.005) for t in span(1.766*out,1.835*out,4)]
            for s in span(1.398,2.403,23)],'white','engine')
    rod('IO 550 crankcase',V(1.484,0,0),V(2.338,0,0),.123,'trim','engine',None,24)
    rod('Firewall',V(2.353,0,0),V(2.403,0,0),.282,'bay','engine',None,36)
    oval('Landing light',V(1.373,0,-.148),(.041,.062,.042),'ice','engine')
    # The turtledeck tapers down to the top wing skin, leaving space
    # beneath for the outer main leaf.
    strip('Nacelle fillet',[[P(s,y+w*sin(t),h+r*cos(t)) for t in span(0,tau,44)[:-1]]
           for s,w,h,r in c.sampled([(2.409,.414,1.192,.312),(2.566,.421,1.207,.297),
              (2.76,.389,1.248,.222),(3.277,.301,1.235,.118),(3.716,.163,1.136,.077),
              (3.832,.093,1.099,.056)],.039)],'white','engine',closed=True,caps=True)
    a,b=V(2.17,side*.226,-.193),V(2.397,side*.251,-.396)
    rod('Tail pipe',a,b,.051,'steel','engine',None,24)
    rod('Soot',b,b+(b-a).normalized()*.005,.043,'dark','engine',None,24)

LABELS={
'gear':('起落架','Landing gear','降着装置'),'wheels':('機輪','Wheels','車輪'),
'steer':('前輪偏轉','Nosewheel steering','前輪操向'),
'cabin_doors':('右前座艙門','Cabin door','前方搭乗扉'),
'cargo_aft':('右後對開門','Utility doors','後部観音開きドア'),
'nose_hatch':('機鼻行李門','Nose baggage','機首荷物室扉'),
'flaps':('襟翼','Flaps','フラップ'),'ailerons':('副翼','Ailerons','補助翼'),
'elevators':('升降舵','Elevators','昇降舵'),'rudder':('方向舵','Rudder','方向舵'),
'trim':('俯仰配平','Pitch trim','ピッチトリム'),
'yaw_trim':('方向舵配平','Rudder trim','ラダートリム'),
'roll_trim':('副翼配平','Aileron trim','エルロントリム'),
'engine_access':('引擎檢修蓋','Engine access','エンジンカウル'),
'pitch':('槳距至順槳','Pitch to feather','プロペラピッチ・フェザー')}

def build():
    reset(L,'white')
    for mat,rgb in dict(navy=(.027,.032,.145),control=(.821,.867,.914),steel=(.469,.532,.598),
                       ice=(.833,.935,1),rubber=(.022,.026,.033),glass=(.013,.038,.063),
                       ivory=(.893,.847,.744),trim=(.279,.317,.378),bay=(.082,.094,.133)).items():
        d.M[mat]=c.material(mat,rgb,.5 if mat=='steel' else .12)
    save=d.X
    try:
        d.X=X
        cabin()
        for side,tag in SIDES:
            shell(side)
            wing(side,tag)
            powerplant(side,tag)
            tail(side,tag)
        nosegear()
    finally:d.X=save
    for ob in d.OBJECTS:ob['modelLabel']=True
    prepare_skin()
    ctrl=[(k,tr(*name),-1 if k in ('ailerons','elevators','steer','rudder','trim','yaw_trim','roll_trim') else 0)
          for k,name in LABELS.items()]
    opts=dict(batch=312,revision=3,wheelRadius=.224*12/L,wheelCycleTurns=5,engines=2,
              propellerBlades=3,takeoffFlaps=0,viewExtent=round(6.1*B/L,3),fixedGear=False,tailwheel=False,concept=False)
    anchors=dict(cockpit=P(2.77,.44,1.788),windshield=P(2.403,.346,1.946),
                 fuselage=P(4.418,.526,1.362),gear=P(MAIN,1.46,.224),
                 engine=P(1.763,1.842,1.471),wing=P(3.198,3.939,1.308),wingtip=P(3.047,5.641,1.414),
                 vstab=P(8.279,.06,2.431),hstab=P(7.728,1.461,1.407))
    d.export_model('baron','baron','SKY ARCHIVE / Baron G58 TH-2538+ / Textron S&D fig. 1-2',
                   ctrl,anchors,animate,takeoff=opts)

if __name__=='__main__':build()
