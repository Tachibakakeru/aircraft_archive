"""ACJ TwoTwenty / BD-500-1A10. Airbus ACP tables 2 & 4 pp.152–160,
door layout pp.99–107. Coordinates in metres aft of nose, port and up.
Dimensions use the loaded span and nominal apron pose. The installation
details, contours, actuator axes, opening limits and timing are estimates.
"""
from functools import lru_cache
from airframe_parts import *
from transport_parts import braked_wheel
import build_c919_a35k_blender as air
from build_c919_a35k_blender import jets,panels

L=34.9758
B=35.0855
N=135.2*.0254  # ACP W, use the inch value (metric column missing leading 3).
M=N+13.0988
TRACK=6.731
NR,MR=27*.0127,42*.0127
F0,F1,FW=1.142,3.942,.497
M0,M1,MW=M-.679,M+.647,2.263
SIDES=[(1,'L'),(-1,'R')]
def X(x):return L/2-x
def P(s,y,z):return Vector((X(s),y,z))
# Station, half-width, keel, crown. Preserve the low radome and tangent
# transition between cockpit glazing, cylindrical cabin and APU tailcone.
ST=[(0,.009,2.539,2.579),(.056,.236,2.409,2.727),(.21,.447,2.28,2.908),
    (.485,.681,2.161,3.168),(.88,.944,2.043,3.461),(1.25,1.146,1.934,3.711),
    (1.635,1.308,1.855,3.989),(2.177,1.466,1.756,4.402),(2.416,1.513,1.718,4.58),
    (2.953,1.609,1.664,4.882),(3.58,1.701,1.63,5.085),(4.415,1.748,1.603,5.228),
    (5.682,1.7526,1.594,5.315),(6.241,1.7526,1.597,5.318),
    (22.61,1.7526,1.705,5.426),(23.68,1.752,1.733,5.432),(25.634,1.711,1.984,5.43),
    (27.244,1.556,2.276,5.416),(28.98,1.307,2.679,5.393),(30.45,1.072,3.102,5.336),
    (31.95,.821,3.524,5.271),(33.677,.552,3.998,5.146),(34.796,.343,4.313,5.005),
    (L,.323,4.365,4.98)]
@lru_cache(maxsize=None)
def ring(s):return c.profile(ST,s)
def steps(a,b,ds=.18):
    return sorted(set(span(a,b,max(2,math.ceil((b-a)/ds)))+[x for x,*_ in ST if a<x<b]))
def depth(s,y):
    r,b,t=ring(s)
    return b+(t-b)*.5*(1-math.sqrt(max(0,1-(y/r)**2)))
def wall(s,z,f,h=0):
    r,b,t=ring(s)
    y=r*math.sqrt(max(0,1-((2*z-b-t)/(t-b))**2))
    return P(s,f*(y+h),z)
def section(s,a,f,h=0):
    r,b,t=ring(s)
    return P(s,f*(r+h)*sin(a),.5*(b+t)+(.5*(t-b)+h)*cos(a))
# Entrance, opposite service doors, emergency exits and below-floor baggage.
def doors(f):
    left=f==1
    ls=[('fore',4.805,5.6,3.047,4.949 if left else 4.55),
        ('aft',25.71,26.492,3.277,5.074 if left else 4.773)]
    if not left:
        ls+= [('cargo_fwd',6.512,7.615,1.775,2.608),
              ('cargo_aft',21.099,22.2,1.924,2.755)]
    return ls
def skin(f,tag,cuts=None,bay=(M0,M1),passenger=False):
    if cuts is None:cuts=doors(f)
    zones=sorted(set([0,F0,F1,*bay,L]+[s for _,a,b,_,_ in cuts for s in (a,b)]))
    for a,b in zip(zones,zones[1:]):
        cut=next((it for it in cuts if it[1]==a),None)
        rows=steps(a,b,.112 if a<5.7 else .25)
        def arc(s,lo,hi):
            r,k,t=ring(s)
            def at(z):return math.acos(min(1,max(-1,(z*2-k-t)/(t-k))))
            bottom=math.asin(FW/r) if a==F0 else .0
            low=at(lo) if lo else pi-bottom
            high=at(hi) if hi else 0.
            return [section(s,ang,f) for ang in span(high,low,40)]
        # The centre well is open from below. Keep the box above the wheel.
        for lo,hi in ([(None,cut[3]),(cut[4],None)] if cut else [(2.858,None)] if a==bay[0] else [(None,None)]):
            strip('Pressure shell',[arc(s,lo,hi) for s in rows],'white','fuselage')
    for s in (0,L):
        strip('Cap',[[section(s,t,f),section(s,t,f,-ring(s)[0])] for t in span(.001,pi-.001,16)],'steel','fuselage')
    def crown(s,t,o):return section(s,t,f,o)
    # Two large panes on each side, including the curved outer side pane.
    pane('Forward glass',crown,[(1.404,.04),(1.944,.787),(2.569,.748),(2.241,.031)],
         'windshield',radius=.177,off=.024)
    pane('Side glass',crown,[(1.978,.852),(2.245,1.044),(3.084,1.214),(3.151,.932),(2.974,.821),(2.637,.789)],
         'windshield',radius=.245,off=.026)
    tube('Wiper',[section(1.287,.197,f,.024),section(1.498,.134,f,.037),
                  section(1.912,.69,f,.038)],.015,'ink','windshield')
    for x in (1.474,1.836,2.018):
        p=section(x,1.572,f,.014)
        rod('Air data probe',p,p+Vector((.17,f*.087,-.02)),.021,'steel','cockpit')
    strip('Radome joint',[[section(s,t,f,.01) for t in span(1.24,pi,36)]
                            for s in (.987,1.003)],'trim','cockpit')
    patch('Cockpit escape panel',crown,2.825,3.364,0,.154,'control','cockpit',ns=10,nt=4,off=.008)
    if passenger:
        for name,a,b,low,high in cuts:door(name,a,b,low,high,f,tag,executive=False)
        return
    # Follow the cabin datum. The executive cabin layout and shades vary by operator.
    for i,s in enumerate([6.17+.754*j for j in range(10)]+[13.401]+[14.17+.754*j for j in range(15)]):
        z=3.96+.00663*(s-5)
        if i==10:
            pane('Exit seal',lambda s,z,h:wall(s,z,f,h),[(s-.296,z-.42),(s+.296,z-.42),
                (s+.296,z+.605),(s-.296,z+.605)],'fuselage',color='white',radius=.183,off=.008)
        pane('Cabin glazing',lambda s,z,h:wall(s,z,f,h),
             [(s-.145,z-.203),(s+.145,z-.203),(s+.145,z+.203),(s-.145,z+.203)],
             'fuselage',radius=.392,off=.022)
    for name,a,b,low,high in cuts:door(name,a,b,low,high,f,tag)
    # Satin gold cheatline and metallic aft sweeps, separated at the door reveals.
    for a,b in [(3.46,4.787),(5.61,25.691),(26.505,30.94)]:
        for offset,w,mat in ((0,.051,'gold'),(-.081,.014,'ink')):
            def accent(s,t,h):return wall(s,3.721+.00663*(s-5)+.048*max(0,s-23)+offset+t,f,.008)
            patch('Horizon',accent,a,b,-w,w,mat,'fuselage',ns=42,nt=3)
    for j in range(3):
        start=27.08+.48*j
        patch('Tail sweep',lambda s,t,h:section(s,2.777-.247*(s-start)+t,f,.015),start,
              start+5.385,0,.096 if j else .355,'anthracite' if j!=1 else 'gold','fuselage',ns=28,nt=6)
    for x,z in ((9.246,5.337),(17.9,5.39),(22.58,5.422)):
        if f==1:
            foil('VHF blade',[(P(x,0,z-.03),.246),(P(x+.128,0,z+.221),.073)],
                 (-1,0,0),(0,1,0),'white','fuselage')
    if f==1:
        d.revolve('APU exhaust',P(L-.188,0,4.674),[(.036,.233),(.18,.238),(.187,.208),(.12,.202)],'steel','fuselage')
        d.revolve('APU outlet',P(L-.188,0,4.674),[(.186,.211),(.187,.004)],'dark','fuselage')

def door(name,a,b,z0,z1,f,tag,executive=True,angle=139,inset_arm=False):
    cargo=name.startswith('cargo') or name=='lower_hold'
    key=name if cargo else name+'_'+tag
    ss=steps(a,b,.06)
    zs=span(z0,z1,22)
    def edge(x,z,h=0):return wall(x,z,f,h)
    def lining(s,z):return P(s,f*(-.355 if cargo and angle<0 else .377),z)
    for s in (a,b):
        strip('Door jamb',[[edge(s,z),edge(s,z,-.069),lining(s,z)] for z in zs],'trim','fuselage')
    for z in (z0,z1):
        strip('Threshold',[[edge(s,z),edge(s,z,-.077),lining(s,z)] for s in ss],'steel','fuselage')
    strip('Hold lining' if cargo else 'Vestibule',[[lining(s,z) for z in zs] for s in ss],
          'bay' if cargo else 'sand','fuselage')
    if name=='lower_hold' or (cargo and angle<0):
        # The A320 bulk hatch is an inward-opening plug. Position the
        # virtual hinge inboard so its lower lip clears the sill first.
        pivot=edge((a+b)/2,z1,-.345)+Vector((0,0,-.017))
        joint(key,pivot,(1,0,0),-f*rad(-angle if angle<0 else 67),key,'fuselage')
        for s in (a+.126,b-.126):
            rod('Bulk link',edge(s,z1-.072,-.029),P(s,pivot.y,pivot.z),.015,'steel','fuselage',key)
    elif cargo:
        pivot=edge((a+b)/2,z1,.079)+Vector((0,0,.029))
        joint(key,pivot,(1,0,0),f*rad(angle),key,'fuselage')
        for j in range(min(8,int((b-a-.14)/.12))):
            s=a+.123+j*.12
            rod('Cargo floor roller',lining(s,z0+.032),edge(s,z0+.032,-.114),.029,'steel','fuselage')
        for s in (a+.192,b-.192):
            rod('Cargo door hinge',edge(s,z1-.042,.013),P(s,f*abs(pivot.y),pivot.z),.009,'trim','fuselage',key)
    else:
        # Parallelogram motion keeps the convex outer face outboard.
        post=edge(a+.052,z0+.29*(z1-z0),.005)
        if inset_arm:
            # The two parallelogram pivots move together. Keep the crank
            # behind the inner facing without changing the door path.
            z=z0+.29*(z1-z0)
            y=min(abs(edge(s,z).y) for s in (a,b))-.092
            post=P(a+.317*(b-a),f*y,z)
        end=post-Vector(((b-a)*.629,0,0))
        arm=key+'_arm'
        joint(arm,post,(0,0,1),-f*rad(144),'cabin_doors','fuselage')
        rod('Door crank',post,end,.024,'steel','fuselage',arm)
        joint(key,end,(0,0,1),f*rad(144),'cabin_doors','fuselage',arm)
        for s in (a+.135,b-.135):
            rod('Entry rail',P(s,f*.45,z0+.22),P(s,f*.45,z1-.208),.018,'gold','fuselage')
        x=(a+b)*.5
        z=z0+.625*(z1-z0)
        pane('Observation port',lambda s,z,h:edge(s,z,h if h>0 else h-.049),
             [(x-.101,z-.125),(x+.101,z-.125),(x+.101,z+.125),(x-.101,z+.125)],
             'fuselage',key,radius=.48)
        for offset,w,mat in (((0,.051,'gold'),(-.081,.014,'ink')) if executive else ()):
            patch('Door stripe',lambda s,t,h:edge(s,3.721+.00663*(s-5)+.048*max(0,s-23)+offset+t,.009),
                  a+.017,b-.017,-w,w,mat,'fuselage',key,nt=2)
    for j in (0,1):
        # Bevel the lower cargo seal so it clears the sill during break-out.
        bevel=.01 if cargo else 0
        strip('Door seal' if not j else 'Door skin',[[edge(s,z,-.004 if not j else .006) for z in span(z0+.014+j*.017+bevel,z1-.014-j*.017,24)]+
              [edge(s,z,-.048 if not j else -.013) for z in span(z1-.014-j*.017,z0+.014+j*.017+2*bevel,24)]
              for s in span(a+.014+j*.018,b-.014-j*.018,12)],'trim' if not j else 'white','fuselage',key,True,True)
    z=z0+(.355 if cargo else min(.844,.45*(z1-z0)) if inset_arm else .844)
    rod('Recessed handle',edge(b-.327,z,.018),edge(b-.142,z,.019),.022,'steel','fuselage',key)

def nose_gear():
    axle=P(N,0,NR)
    pv=P(3.298,0,1.937)
    joint('gear_N',pv,(0,1,0),rad(-114),'gear','gear',motion=[(0,0),(.157,0),(.786,1),(1,1)])
    for side,tag in SIDES:
        def lip(s,y,h=0):return P(s,side*y,depth(s,y)+h)
        strip('Nose bay side',[[lip(s,FW),P(s,side*FW,3.013),P(s,0,3.013)] for s in steps(F0,F1)],'bay','gear')
        for x in (F0,F1):
            strip('Nose bay frame',[[lip(x,y),P(x,side*y,3.013)] for y in span(0,FW,18)],'trim','gear')
        for i,(a,b) in enumerate([(F0+.138,2.847),(2.861,F1-.012)]):
            name='nose_'+('fore_' if not i else 'aft_')+tag
            first=lip(a,FW+.018,-.075)
            last=lip(b,FW+.018,-.075)
            # The forward pair returns shut after the strut clears the bay.
            seq=[(0,0),(.135,1),(.812,1),(1,0)] if i==0 else [(0,1),(.814,1),(1,0)]
            joint(name,first,first-last,side*rad(84),'gear','gear',motion=seq)
            strip('Nose door',[[lip(s,y,-.004) for y in span(.002,FW-.026,12)]+
                  [lip(s,y,.022) for y in span(FW-.026,.002,12)] for s in steps(a,b,.06)],'white','gear',name,True,True)
            for s in [a+.123,b-.123]:
                pin=first.lerp(last,(s-a)/(b-a))
                v=(first-last).normalized()*.061
                rod('Nose hinge pin',pin-v,pin+v,.014,'steel','gear')
                rod('Pin strap',pin,lip(s,FW-.084),.013,'steel','gear',name)
                for x in (-.8,.8):
                    rod('Nose hinge bracket',pin+x*v,lip(s-.06*x,FW+.067,.012),.013,'trim','gear')
            # Rolled inner edges block sight lines through the skin gap.
            for s in (a,b):
                strip('End seal',[[lip(ss,y,.046) for y in span(.002,FW-.06,12)]
                       for ss in ((s-.006 if s==a else s-.022),(s+.022 if s==a else s+.006))],'rubber','gear',name)
            if side==1:
                strip('Longitudinal seal',[[lip(s,y,.032) for y in (-.028,.031)]
                        for s in steps(a,b,.042)],'rubber','gear',name)
        strip('Nose return',[[lip(s,y,.066) for y in span(0,FW,12)] for s in steps(F0,F0+.20,.025)],'white','gear')
        strip('Sill rebate',[[lip(s,FW-.059,.058),lip(s,FW,.063)]
              for s in steps(F0,F1,.051)],'trim','gear')
    rod('Nose trunnion',P(3.298,-.53,1.937),P(3.298,.53,1.937),.071,'steel','gear')
    rod('Nose cylinder',pv,P(3.293,0,.904),.087,'steel','gear','gear_N')
    rod('Nose piston',P(3.293,0,.947),P(3.289,0,.583),.059,'silver','gear','gear_N')
    joint('steer_nose',P(3.289,0,.641),(0,0,1),rad(42),'steer','gear','gear_N')
    rod('Nose fork',P(3.289,0,.68),axle,.065,'steel','gear','steer_nose')
    rod('Nose axle',P(N,-.265,NR),P(N,.265,NR),.054,'steel','gear','steer_nose')
    joint('wheel_N',axle,(0,1,0),5*tau,'wheels','gear','steer_nose')
    for side,tag in SIDES:
        braked_wheel('Nose '+tag,P(N,side*.4717/2,NR),'wheel_N',NR,.2159)
        tube('Drag stay',[P(3.298,side*.105,1.937),P(3.51,side*.076,1.17),P(3.295,side*.057,.971)],
             .027,'trim','gear','gear_N')
        d.revolve('Taxi light',P(3.158,side*.089,.791),[(0,.009),(.008,.057),(.136,.063)],'control','gear','gear_N')
        d.revolve('Taxi lens',P(3.156,side*.089,.791),[(0,.009),(.007,.051)],'ice','gear','gear_N')

# Fuselage/wing fillet sections. A circular opening, not a second full-length
# door, surrounds the outboard main tyre when the legs are retracted.
FAIR=[(8.47,.83,1.727,2.124),(9.78,1.67,1.555,2.725),
      (11.858,2.161,1.349,3.046),(14.34,2.287,1.281,3.023),
      (M0,MW,1.249,2.982),(M1,MW,1.249,2.982),
      (18.697,2.183,1.305,2.756),(19.945,1.687,1.463,2.461),(20.816,.584,1.841,2.096)]
PY,PZ=3.24,2.148
WC=PY-PZ+MR
# With the leg folded, the outboard tyre face is visible from below.
# Section shared by both edges of the aperture and the moving fairing.
def sill(y):
    return 1.249+.04*y*y+.21*max(y-2.05,0)**2
def rim(s):
    return .009+math.sqrt(max(0,.588**2-(s-M)**2))
def rim_stations(a,b):
    # Constant angular spacing around the tyre, including both tangencies.
    return [a]+[M+.588*sin(t) for t in span(-pi/2,pi/2,64)]+[b]
def wing_belly(f,tag):
    for a,b in ((8.47,M0),(M1,20.816)):
        def row(s):
            w,k,t=c.profile(FAIR,s)
            # Blend the short trunnion fairing out before the deployed
            # flap reaches it. The body fillet has a much longer run-out.
            dist=min(abs(s-M0),abs(s-M1))
            def ramp(length):
                u=min(1,dist/length)
                return u*u*(3-2*u)
            flare=1-ramp(.33 if s>=M1 else 1.38)
            blend=ramp(2.48)
            def section(u):
                q=2.26*u
                return P(s,f*q,sill(q)).lerp(P(s,f*w*sin(1.24*u),k+(t-k)*(1-cos(1.24*u))),blend)
            points=[section(u) for u in span(0,1,34)]
            for q in span(2.26,3.65,24)[1:]:
                u=(q-2.26)/1.39
                a=1.24+.24*u
                normal=P(s,f*2.26,sill(2.26)+(2.34-sill(2.26))*u)
                normal=normal.lerp(P(s,f*w*sin(a),k+(t-k)*(1-cos(a))),blend)
                points.append(normal.lerp(P(s,f*q,min(2.301,sill(q))),flare))
            points.append(P(s,f*(2.26+1.39*flare),2.35).lerp(P(s,f*w,t),blend))
            points.append(P(s,f*2.256,2.352).lerp(P(s,f*w*.99,t+.009),blend))
            return points+[P(s,f*2.25,t).lerp(P(s,f*w*.96,t+.02),blend),P(s,f*.8,t+.04)]
        strip('Wing fillet',[row(s) for s in steps(a,b,.064)],'white','fuselage')
    for s in (M0,M1):
        strip('Wheel bulkhead',[[P(s,f*q,min(2.301,sill(q))),P(s,f*q,2.35 if q>2.25 else 2.868)]
              for q in span(0,3.65,52)],'bay','gear')
    # The lower wing skin was cut back for the trunnion. Return into the
    # wing here rather than leaving a rectangular through-hole on each side.
    strip('Outer bay return',[[P(s,f*q,z) for q,z in [
          (3.343,2.23),(3.365,2.221),(3.48,2.224),(3.634,2.286),(3.65,2.301),(3.65,2.36),(3.343,2.36)]]
          for s in (M0,M1)],'white','gear')
    strip('Trunnion liner',[[P(s,f*2.19,2.789),P(s,f*2.239,2.36),P(s,f*3.429,2.36)]
          for s in (M0,M1)],'bay','gear')
    strip('Wheel roof',[[P(s,0,2.86),P(s,f*2.21,2.86),P(s,f*2.21,2.697)]
           for s in (M0,M1)],'bay','gear')
    strip('Wing join',[[P(s,f*1.562,2.858),P(s,f*2.28,2.858),P(s,f*2.226,3.049),
           P(s,f*1.512,3.042)] for s in (M0,M1)],'white','fuselage')
    # Shape the cutout around the swept envelope. The forward/aft areas
    # of the ring are fixed while the upper shroud travels with the leg.
    def row(s):
        y=WC-rim(s)
        return [P(s,f*q,sill(q)) for q in span(0,y,20)]+[P(s,f*y,sill(y)+.07)]
    strip('Wheel crescent',[row(s) for s in rim_stations(M0,M1)],'white','gear')
    for x in (M-.45,M+.45):
        rod('Bay line',P(x,0,2.813),P(x,f*1.873,2.811),.022,'steel','gear')

def main_gear(f,tag):
    key='gear_'+tag
    axle=P(M,f*TRACK/2,MR)
    pv=P(M-.199,f*PY,PZ)
    joint(key,pv,(1,0,0),-f*pi/2,'gear','gear',motion=[(0,0),(.04,0),(.95,1),(1,1)])
    rod('Main trunnion',P(M-.81,f*PY,PZ),P(M+.76,f*PY,PZ),.06,'steel','gear')
    rod('Main sleeve',pv,P(M-.153,f*3.279,1.115),.124,'control','gear',key,26)
    rod('Oleo piston',P(M-.153,f*3.279,1.182),P(M-.121,f*3.324,.772),.087,'silver','gear',key,24)
    rod('Cast yoke',P(M-.121,f*3.324,.795),axle,.103,'steel','gear',key,22)
    tube('Main scissors',[P(M-.238,f*3.29,1.272),P(M-.452,f*3.295,.965),P(M-.197,f*3.322,.802)],.045,'steel','gear',key)
    rod('Main axle',P(M,f*(TRACK/2-.479),MR),P(M,f*(TRACK/2+.479),MR),.091,'steel','gear',key,24)
    joint('wheel_'+tag,axle,(0,1,0),5*tau,'wheels','gear',key)
    for j in (-1,1):
        braked_wheel('Main '+tag+str(j),P(M,f*(TRACK/2+.4445*j),MR),'wheel_'+tag,MR,.381)
    inv=Matrix.Rotation(f*pi/2,3,'X')
    def shield(s,y,dz=0):
        z=sill(y)
        return pv+inv@(P(s,y*f,z+dz)-pv)
    def striprow(s):
        y=WC+rim(s)
        # Concentric rolled edge closes the pivot slot when stowed
        # without cutting the fixed lip as the leg swings out.
        def roll(angle,r):
            return pv+inv@(P(s,f*(PY+r*sin(angle)),PZ-r*cos(angle))-pv)
        arc=span(.69,2.16,16)
        return ([shield(s,q) for q in span(y,3.293,24)]+[roll(t,.119) for t in arc]+
            [roll(t,.098) for t in reversed(arc)]+[shield(s,q,.026) for q in span(3.293,y,24)])
    strip('Main leg shroud',[striprow(s) for s in rim_stations(M0+.012,M1-.012)],'white','gear',key,True,True)
    for q in (2.501,2.923):
        rod('Shroud stay',shield(M-.157,q,.017),P(M-.151,f*3.28,PZ+q-PY),.032,'steel','gear',key)

class Wing:
    # ACP top view. Split the spoiler pockets, pylon gap and track lines at
    # their individual span stations. One ground panel + four flight spoilers.
    stroke=(-.496,0,-.128)
    def geometry(self):
        le=lambda y:10.893+.553*max(0,y-1.76)
        te=lambda y:17.752+.344*max(0,y-6.135)
        h=lambda y:2.681+.0964*y
        tc=lambda y:.142-.00351*y
        edges=[2.36,4.09,6.135,7.617,9.161,10.524]
        self.spans=[(a+.026,b-.026) for a,b in zip(edges,edges[1:])]
        return (le,te,h,tc,2.235,6.135,16.34,edges,
                [(2.428,4.589),(6.039,9.35),(9.426,12.862),(12.93,16.275)],
                [(2.355,6.101,.815,[4.807]),(6.174,12.016,.756,[7.648,10.421])],
                [(12.092,16.238)])
    def cut(self,ob):
        panels.open_wheel_bay(ob,M0,M1,3.657,2.315)
        if ob.name.startswith(('Wing torsion','Root trailing','Rear spar')):
            panels.open_wheel_bay(ob,M0,M1,2.238,2.753)
    def finish(self,w,f,tag):
        def loc(t):
            return P(18.955+.944*t+.555*t*t,f*(16.34+1.182*t),w.height(16.34)+1.582*t**1.53)
        def airfoil(t):
            normal=Vector((0,-f*2.42*t**.53,1.182)).normalized()
            chord=(w.te(16.34)-w.le(16.34))*(1-.775*t)
            return [loc(t)+Vector((-q*chord,0,0))+normal*(v*max(.007,d.naca(q,.083)*chord))
                    for v in (1,-1) for q in [.5-.5*cos(j*pi/24) for j in (range(25) if v>0 else reversed(range(25)))]]
        sections=[airfoil(t) for t in span(0,1,24)]
        for i,j,mat in [(0,7,'white'),(7,11,'gold'),(11,24,'anthracite')]:
            strip('Raked winglet',sections[i:j+1],mat,'wingtip',None,True,True)
        oval('Position light',loc(.185),(.069,.066,.058),'red' if f>0 else 'green','wingtip')
        for i,(a,b) in enumerate(self.geometry()[8]):
            key=f'slat_{tag}_{i}'
            panel=next(ob for ob in d.OBJECTS if ob.get('joint')==key)
            def row(q):
                return [w.point(y,q,1,.004) for y in (b-.077,b-.048)]
            stripe=strip('Slat seam',[row(q) for q in span(.002,.146,14)],'trim','wing',key)
            stripe['slide']=panel['slide']

def tail(top=11.749,half_span=6.1322):
    def vle(z):return c.profile([(5.153,24.719),(5.497,26.21),(6.228,27.777),(10.984,31.75),(11.565,32.38),(11.75,32.88)],z)[0]
    def vte(z):return 32.232+.307*(z-5.15)
    fin=d.Surface(vle,vte,lambda z:0,lambda z:.132-.006*(z-5),(0,0,1),(0,1,0))
    # One continuous surface from dorsal fillet to tip. Keep the rotating
    # leading edge concentric with a straight rudder hinge on the swept fin.
    za,zb=6.308,11.632
    def hinge(z):return 31.258+.449*(z-za)
    def chord(z,x):return (x-vle(z))/(vte(z)-vle(z))
    def section_at(z,lo,hi):
        return [fin.point(z,r,side) for side in (1,-1) for r in
                [lo+(hi-lo)*(.5-.5*cos(i*pi/25)) for i in (range(26) if side>0 else reversed(range(26)))]]
    def cut(z):return chord(z,hinge(z)-.066)
    heights=span(5.14,za,19)+span(za,zb,39)[1:]+span(zb,top,6)[1:]
    strip('Swept fin',[section_at(z,0,cut(z)) for z in heights],'white','vstab',None,True,True)
    for zs in [span(5.14,za,19),span(zb,top,6)]:
        strip('Fin extension',[section_at(z,cut(z),1) for z in zs],'anthracite','vstab',None,True,True)
    def helm(z):
        frac=chord(z,hinge(z))
        r=fin.point(z,frac,1).y
        nose=[P(hinge(z)+.047-.056*cos(a),-r*sin(a),z) for a in span(-pi/2,pi/2,10)]
        row=section_at(z,chord(z,hinge(z)+.048),1)
        return row+nose[::-1]
    pv=P(hinge(za),0,za)
    joint('rudder',pv,P(hinge(zb),0,zb)-pv,rad(25),'rudder','vstab',probe=P(31.9,0,za),want=(0,1,0))
    strip('Rudder skin',[helm(z) for z in span(za+.031,zb-.031,37)],'anthracite','vstab','rudder',True,True)
    for side,_ in SIDES:
        for first,delta,mat in [(.11,.171,'gold'),(.347,.05,'anthracite')]:
            def ribbon(z):
                return [fin.point(z,chord(z,hinge(z)-q),side,.008) for q in span(first,first+delta,4)]
            strip('Fin trim',[ribbon(z) for z in span(5.16,top-.023,40)],mat,'vstab')
        oval('Tail beacon',P(33.28,side*.014,top-.033),(.083,.055,.033),'ice','vstab')
    for f,tag in SIDES:
        h=d.Surface(lambda y:28.686+.648*max(0,y-1.216),lambda y:32.257+.294*y,
             lambda y:4.468+.127*y,lambda y:.118-.0068*y,(0,1,0),(0,0,1),f)
        key='trim_'+tag
        joint(key,h.point(.316,.408),(0,1,0),rad(4.5),'trim','hstab')
        h.solid('Stabilizer '+tag,[.316,1.216,5.92,6.012,6.081,half_span],0,.686,'white','hstab',key,nf=18)
        h.solid('Tail root '+tag,[.316,1.354],.686,1,'white','hstab',key)
        h.hinged('elevator_'+tag,1.389,6.091,.706,rad(24),'elevators','hstab','control',(0,0,1),parent=key)
        h.solid('Tip '+tag,[6.101,half_span],.686,1,'white','hstab',key)

def pw1500(f,tag,inlet=10.033):
    # The inner cowl has less room under the slats than the outer one.
    # Keep the display stops independent of the flap lever position.
    # 73-inch fan. Face centre, nacelle OD and apron clearance from the ACP.
    s,y,z=inlet,5.4534*f,1.81
    origin=P(s,y,z)
    key='fan_'+tag
    spin(key,origin,(1,0,0),96,'engine')
    def ringmesh(name,rows,material,k=None):
        return d.revolve(name,origin,rows,material,'engine',k,sides=72)
    ringmesh('PW1500G lip',[(.37,.983),(.16,1.004),(.062,1.033),(.009,1.071),
             (0,1.11),(.018,1.144),(.063,1.175),(.139,1.198),(.257,1.221)],'steel')
    ringmesh('Acoustic lining',[(.369,.983),(.574,.953),(.931,.964),(1.52,.981)],'bay')
    ringmesh('Fan case',[(.253,1.157),(.558,1.161),(1.36,1.14),(1.99,1.109)],'trim')
    ringmesh('Compressor housing',[(1.095,.082),(1.245,.699),(1.973,.844),(3.144,.721),
             (3.705,.585),(4.04,.482),(4.084,.432),(4.087,.266)],'ink')
    ringmesh('Nozzle',[(3.725,.586),(3.988,.518),(4.026,.485)],'steel')
    ringmesh('Tail cone',[(3.92,.319),(4.22,.274),(4.566,.025)],'trim')
    ringmesh('Fan disk',[(.794,.223),(.86,.673),(.922,.952)],'dark')
    ringmesh('Spinner',[(.227,.006),(.27,.121),(.37,.191),(.515,.246),(.782,.265)],'ink',key)
    # Short central light stripe visible in the manufacturer's head-on photograph.
    strip('Spinner stripe',[[P(s+.223+.044*abs(v)**1.77,y+.114*v,z+q)
            for q in (-.017,.017)] for v in span(-1,1,24)],'silver','engine',key)
    for i in range(18):
        def blade(t):
            a=i*tau/18+.12*t*t-.031*t
            sweep=.146-.078*t+.086*t**2
            pts=[]
            for u in span(0,tau,16)[:-1]:
                beta=a+sweep*cos(u)
                r=.234+.6931*t
                x=.581+.096*t-.123*t*t*t+.118*cos(u)*(1.11-.27*t)+.013*sin(u)
                pts.append(P(s+x,y+r*sin(beta),z+r*cos(beta)))
            return pts
        strip('Geared fan blade',[blade(t) for t in span(0,1,11)],'graphite','engine',key,True,True)
    def casing(name,profile,a,b,mat,k=None,sign=1):
        def row(x,r):
            return [P(s+x,y+sign*(r-d)*sin(t),z+(r-d)*cos(t)) for d,params in
                   ((0,span(rad(a),rad(b),35)),(.024,span(rad(b),rad(a),35))) for t in params]
        return strip(name,[row(x,r) for x,r in profile],mat,'engine',k,True,True)
    outer=[(.265,1.222),(.438,1.242),(.721,1.255),(1.271,1.258),(1.515,1.251),(1.679,1.248)]
    ringmesh('Aft cowl band',[(1.685,1.212),(1.691,1.248),(1.806,1.239),(1.949,1.222),(1.948,1.14)],'white')
    casing('Cowl spine',outer,-14,14,'white')
    for j in (-1,1):
        k='cowl_'+tag+str(j)
        joint(k,P(s+1.021,y+j*.315,z+1.241),(1,0,0),rad((26 if j==-f else 48)*j),'fan_cowl','engine')
        casing('Access panel',outer,14.65,179.6,'white',k,j)
        for x in (.487,1.044,1.53):
            rod('Cowl latch',P(s+x,y+j*.126,z-1.245),P(s+x+.097,y+j*.126,z-1.245),.017,'steel','engine',k)
        for x in (.718,1.133,1.628):
            tube('Bleed plumbing',[P(s+x+.109,y+j*.767,z-.882),P(s+x,y+j*1.165,z),
                 P(s+x-.098,y+j*1.061,z+.463)],.026,'steel','engine')
    ringmesh('Case ring',[(.514,.985),(.548,1.063),(.594,1.071)],'trim')
    rev='reverse_'+tag
    slide(rev,'reverse','engine',(-.439,0,0))
    shroud=[(1.965,1.221),(2.383,1.18),(2.966,1.127),(3.401,1.046),(3.493,1.012)]
    casing('Reverser spine',shroud,-14,14,'white')
    for j in (-1,1):
        casing('Translating sleeve',shroud,14.61,179.72,'white',rev,j)
        casing('Cascade grille',[(1.941,1.098),(2.538,1.074)],14.61,179.72,'ink',None,j)
    for i in range(9):
        x=1.967+i*.054
        ringmesh('Cascade vane',[(x,1.082),(x+.016,1.138)],'steel')
    # Flare into the wing above the fan-cowl spine.
    foil('Engine pylon',[(P(11.744,y,2.882),1.423),(P(11.916,y,3.074),1.849),
        (P(12.101,y,3.382),2.279),(P(12.269,y,3.497),2.222)],(-1,0,0),(0,1,0),'white','engine',tc=.194)

TRIM_LABEL=('水平安定面配平','Stabilizer trim','水平安定板トリム')
LABELS={
'flaps':('襟翼','Flaps','フラップ'),'slats':('前緣縫翼','Slats','前縁スラット'),
'spoilers':('擾流板','Spoilers','スポイラー'),'ailerons':('副翼','Ailerons','補助翼'),
'elevators':('升降舵','Elevators','昇降舵'),'rudder':('方向舵','Rudder','方向舵'),
'gear':('起落架','Landing gear','降着装置'),'steer':('前輪轉向','Nose steering','前輪操舵'),
'wheels':('機輪','Wheels','車輪'),'reverse':('反推套筒','Reverse sleeves','逆噴射スリーブ'),
'fan_cowl':('風扇整流罩','Fan cowls','ファンカウル'),
'cabin_doors':('客艙與勤務門','Entry and service doors','客室・サービスドア'),
'cargo_fwd':('前貨艙門','Forward cargo door','前部貨物扉'),
'cargo_aft':('後貨艙門','Aft cargo door','後部貨物扉')}

def demo():
    from transport_parts import animate
    end=animate()
    for ob in d.OBJECTS:
        if 'slide' not in ob:continue
        ob.animation_data_clear()
        base=Vector(ob.location)-Vector(ob['slide'])
        for t,v in [(0,0),(.82,1),(1.6,.61),(2.24,0)]:
            ob.location=base+v*Vector(ob['slide'])
            ob.keyframe_insert('location',frame=round(1+60*t))
    return end

def materials(length):
    reset(length,'blue')
    for name,rgb in dict(white=(.899,.936,.964),control=(.765,.821,.865),graphite=(.098,.114,.139),
        metal=(.5,.54,.66),gold=(.667,.512,.289),ice=(.976,.985,.997),sand=(.68,.607,.49),
        ink=(.023,.041,.064),bay=(.091,.128,.179),actuator=(.27,.31,.232),steel=(.38,.465,.591),
        trim=(.234,.274,.32),glass=(.037,.088,.112),anthracite=(.12,.135,.157),rubber=(.021,.025,.03)).items():
        d.M[name]=c.material(name,rgb,.61 if name in ('gold','steel','graphite') else .079)

def build():
    materials(L)
    cfg=[(d,dict(X=X)),(air,dict(WIDE=False,NEO=False)),(panels,dict(station_x=X,UPDATED=True))]
    old=[(mod,{k:getattr(mod,k) for k in table}) for mod,table in cfg]
    try:
        for mod,table in cfg:vars(mod).update(table)
        for f,tag in SIDES:
            skin(f,tag)
            wing_belly(f,tag)
            main_gear(f,tag)
            air.wing(f,tag,Wing())
            pw1500(f,tag)
        nose_gear()
        tail()
    finally:
        for mod,table in old:vars(mod).update(table)
    for ob in d.OBJECTS:ob['modelLabel']=True
    prepare_skin()
    anchors=dict(windshield=P(2.137,1.065,4.091),cockpit=P(3.41,1.488,3.995),
         fuselage=P(8.12,1.697,3.751),gear=P(M,3.84,.512),engine=P(10.219,5.452,2.204),
         wing=P(16.588,9.566,3.723),wingtip=P(20.36,17.39,5.521),
         vstab=P(31.88,0,9.79),hstab=P(32.115,4.349,5.19))
    controls=[(k,tr(*labels),-1 if k in ('steer','ailerons','rudder','elevators','trim') else 0)
              for k,labels in dict(LABELS,trim=TRIM_LABEL).items()]
    d.export_model('acj220','acj220','SKY ARCHIVE / TwoTwenty · BD-500-1A10 / A220 ACP',
        controls,anchors,demo,takeoff=dict(batch=312,revision=3,engines=2,wheelRadius=MR*c.SCALE,
               takeoffFlaps=.45,wheelCycleTurns=5,viewExtent=6.23,fixedGear=False,tailwheel=False,concept=False))
if __name__=='__main__':build()
