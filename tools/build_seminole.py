"""PA-44-180, VB-2636 fig. 1-1 and Piper training fleet paint scheme.
Coordinates in metres aft of the radome. Approximate unseen mechanisms.
"""
from functools import lru_cache
from airframe_parts import *
from transport_parts import braked_wheel, animate

L,B,H=8.412,11.75,2.591
def X(s):return L/2-s
def P(s,y,z):return Vector((X(s),y,z))
SIDES=((1,'L'),(-1,'R'))
MAIN,NOSE,TRACK=3.251,.691,3.212
N0,N1,NW=.459,1.765,.165
ENTRY=(2.493,3.265,1.025,1.727)
BAG=(4.515,5.074,.812,1.32)
END=7.507
# Contours from the product side profile, front photo and top view.
STATIONS=[(0,.012,.896,.913),(.038,.09,.85,.976),(.204,.204,.778,1.084),
 (.5,.313,.709,1.19),(.925,.421,.648,1.292),(1.302,.495,.611,1.344),
 (1.713,.532,.579,1.381),(1.804,.543,.573,1.395),(2.352,.565,.548,1.708),
 (2.594,.571,.538,1.778),(2.839,.575,.525,1.798),(3.204,.572,.519,1.78),
 (3.554,.57,.52,1.736),(4.046,.551,.526,1.666),(4.45,.533,.551,1.601),
 (5.09,.463,.615,1.51),(5.582,.394,.656,1.43),(6.139,.315,.72,1.366),
 (6.826,.206,.781,1.257),(7.313,.133,.809,1.154),(END,.074,.869,1.099)]
@lru_cache(None)
def ring(s):
    w,k,t=c.profile(STATIONS,s)
    line=.713-.139*(s-N0)/(N1-N0)
    mix=max(0,min(1,(s-.187)/.272,(2.034-s)/.269))
    return w,k+(line-k)*mix,t

def ease(a,b,n):return [a+(b-a)*(.5-.5*cos(v)) for v in span(0,pi,n)]
def width(s,z):
    w,k,t=ring(s)
    return w*max(0,1-abs((2*z-t-k)/(t-k))**2.72)**(1/2.72)
def wall(s,z,side=-1,h=0):return P(s,side*(width(s,z)+h),z)
def keel(s,y):
    w,k,t=ring(s)
    return (t+k-(t-k)*max(0,1-abs(y/w)**2.72)**(1/2.72))*.5
def stripe(s):
    return c.profile([(0,.903),(.394,.927),(1.545,.957),(2.308,.993),(3.838,.95),
                      (5.638,.868),(6.903,.856),(END,.905)],s)[0]
def paint(side,a,b,key=None):
    for lo,hi,hue in [(.014,.031,'white'),(.031,.109,'ink')]:
        def line(s,z,h):
            return wall(s,stripe(s)+z*min(1,s/.531,(END-s)/3.5),side,.004)
        patch('Piper pinstripe',line,a,b,lo,hi,hue,'fuselage',key,ns=max(7,int((b-a)*28)),nt=3)

def skin(side,a,b,opening):
    def lower(s):return keel(s,NW) if N0<(a+b)/2<N1 else ring(s)[1]
    def top(s):return ring(s)[2]
    def const(v):return lambda x:v
    zones=[(lower,stripe,'wine'),(stripe,top,'white')]
    if opening:
        k,t=opening[2:]
        zones=[(lower,const(k),'wine'),(const(t),top,'white')]
        if opening==ENTRY:
            zones=[(lower,stripe,'wine'),(stripe,const(k),'white'),(const(t),top,'white')]
            patch('Sill stripe',lambda s,f,h:wall(s,stripe(s)+.031+f*(k-stripe(s)-.031),side,.004),
                  a,b,0,1,'ink','fuselage',nt=3)
    else:paint(side,a,b)
    for lo,hi,mat in zones:
        strip('Pressure shell',[[wall(s,z,side) for z in ease(lo(s),hi(s),34)]
              for s in span(a,b,max(6,math.ceil((b-a)/.039)))],mat,'fuselage')

def shell(side):
    cuts=[0,.22,N0,N1,ENTRY[0],ENTRY[1],BAG[0],BAG[1],6.25,END]
    for a,b in zip(cuts,cuts[1:]):
        r=next((rect for rect in (ENTRY,BAG) if rect[0]==a and side<0),None)
        skin(side,a,b,r)
    for x in (0,END):
        w,k,t=ring(x)
        strip('End cap',[[wall(x,z,side),P(x,0,z)] for z in ease(k,t,20)],'white','fuselage')
    # Laminated windshield: two panes, separate centre pillar and raked posts.
    def screen(s,t,h):
        w,k,top=ring(s)
        return P(s,side*(w+h)*sin(t)**.7353,(top+k)/2+((top-k)/2+h)*cos(t)**.7353)
    pane('Windshield',screen,[(1.762,.014),(1.788,.575),(1.877,.915),(2.194,1.078),
         (2.446,.591),(2.47,.014)],'windshield',radius=.22,off=.014)
    if side>0:tube('Centre post',[screen(s,0,.007) for s in span(1.758,2.478,17)],.014,'white','cockpit')
    for key,q in [(('pilot' if side<0 else None),[(2.527,1.291),(3.204,1.222),(3.2,1.591),(2.686,1.66)]),
                (None,[(3.343,1.212),(3.845,1.198),(3.857,1.52),(3.357,1.595)]),
                (None,[(4.04,1.205),(4.42,1.216),(4.422,1.337),(4.042,1.467)])]:
        pane('Cabin glazing',lambda s,z,h:wall(s,z,side,h-.027 if h<0 else h),
             q,'fuselage',key,radius=.22,off=.011)
    if side>0:
        for offset,mat in [(.014,'steel'),(.018,'glass')]:
            patch('Storm vent',lambda s,z,h:wall(s,z,side,offset),2.61+offset,2.873-offset,
                  1.311+offset,1.494-offset,mat,'cockpit')
        rod('Vent latch',wall(2.806,1.388,side,.019),wall(2.864,1.388,side,.029),.009,'silver','cockpit')
    spot=wall(.421,.799,side)
    oval('Nose inlet',spot,(.099,.045,.051),'ink','cockpit')
    rod('Port',wall(1.47,1.113,side),wall(1.47,1.113,side,.011),.008,'steel','cockpit')
    tube('Radome joint',[wall(1.212,z,side,.002) for z in ease(keel(1.212,NW),ring(1.212)[2],24)],.002,'steel','cockpit')

def cabin():
    for key,(a,b,k,t) in [('pilot',ENTRY),('baggage',BAG)]:
        for s in (a,b):
            strip('Jamb',[[wall(s,z),wall(s,z,-1,-.037)] for z in span(k,t,26)],'ink','fuselage')
        for z in (k,t):
            strip('Threshold',[[wall(s,z),wall(s,z,-1,-.036)] for s in span(a,b,22)],'steel','fuselage')
        if key=='pilot':
            pivot=wall(a,1.196,-1,.028)
            joint(key,pivot,(0,0,1),rad(67),'cabin_doors','fuselage')
            for z in (1.054,1.254):
                rod('Door hinge',wall(a,z,-1,.028),wall(a,z+.059,-1,.028),.014,'steel','fuselage',key)
        else:
            p,q=[wall(s,t,-1,.023) for s in (a,b)]
            joint(key,p,p-q,rad(-88),'cargo_aft','fuselage')
            rod('Piano hinge',p,q,.011,'steel','fuselage',key,20)
        for mat in ('white','wine'):
            if key=='pilot' and mat=='wine':continue
            def row(s):
                j=stripe(s)
                lo,hi=(k+.008,t-.008) if key=='pilot' else ((k+.01,j) if mat=='wine' else (j,t-.01))
                return [wall(s,z,-1,h) for h,zs in [(0,ease(lo,hi,20)),(-.026,ease(hi,lo,20))] for z in zs]
            strip('Door skin',[row(s) for s in span(a+.014,b-.012,24)],mat,'fuselage',key,True,True)
        if key=='baggage':paint(-1,a+.014,b-.012,key)
        else:
            patch('Entry stripe',lambda s,f,h:wall(s,k+.008+(stripe(s)+.101-k)*f,-1,.004),
                  a+.014,b-.012,0,1,'ink','fuselage',key,nt=4)
        z=k+.136
        rod('Latch',wall(b-.163,z,-1,.014),wall(b-.058,z,-1,.024),.013,'steel','fuselage',key)
    strip('Carpet',[[wall(s,.811,1,-.013),wall(s,.811,-1,-.013)] for s in span(2.016,5.164,45)],'ink','cockpit')
    strip('Aft wall',[[wall(5.154,z,1),wall(5.154,z,-1)] for z in span(.811,1.493,26)],'bay','cockpit')
    for sy in (-1,1):
        y=sy*.225
        for s in (2.94,3.712):
            oval('Pedestal',P(s,y,.891),(.133,.124,.1),'ink','cockpit')
            oval('Cushion',P(s,y,.984),(.201,.187,.065),'ivory','cockpit')
            oval('Backrest',P(s+.146,y,1.212),(.063,.18,.219),'ivory','cockpit')
            oval('Headrest',P(s+.189,y,1.459),(.056,.119,.081),'ivory','cockpit')
            rod('Headrest guide',P(s+.161,y,1.344),P(s+.188,y,1.481),.011,'steel','cockpit')
        for s,w,h,mat in [(2.24,.188,.143,'ink'),(2.249,.156,.103,'glass')]:
            strip('G1000',[[P(s+x,y+v,1.249+u) for u,v in [(-h,-w),(-h,w),(h,w),(h,-w)]]
                  for x in (-.019,0)],mat,'cockpit',closed=True,caps=True)
        rod('Control column',P(2.244,y,1.186),P(2.503,y,1.134),.019,'ink','cockpit')
        tube('Yoke',[P(2.503,y+v,z) for v,z in [(-.122,1.239),(-.094,1.134),(0,1.134),(.094,1.134),(.122,1.239)]],.013,'ink','cockpit')
        tube('Tie down',[P(4.025,y,.831),P(4.22,y,.849),P(4.686,y,.827)],.01,'steel','cockpit')
    oval('Glare shield',P(2.19,0,1.414),(.154,.414,.042),'ink','cockpit')
    for i,mat in enumerate(['dark','dark','blue','blue','red','red']):
        y=(i-2.5)*.028
        rod('Quadrant',P(2.46,y,.919),P(2.384+i*.025,y,1.041),.006,'steel','cockpit')
        oval('Power lever',P(2.384+i*.025,y,1.041),(.021,.012,.013),mat,'cockpit')
    rod('Step brace',P(4.377,-.304,.689),P(4.539,-.61,.414),.017,'steel','fuselage')
    rod('Boarding step',P(4.45,-.611,.408),P(4.651,-.611,.408),.022,'ink','fuselage')
    for s in (3.661,4.667):
        z=ring(s)[2]
        foil('Blade antenna',[(P(s,0,z-.015),.135),(P(s+.057,0,z+.124),.054)],(-1,0,0),(0,1,0),'white','fuselage',tc=.191)

def axle(tag,pt,parent,r,w):
    key='wheel_'+tag
    joint(key,pt,(0,1,0),tau*5,'wheels','gear',parent)
    braked_wheel(tag,pt,key,r,w)

def nosegear():
    # PA-44 IPC fig. 29: paired nose doors, single hinged side panel on each main.
    for side,tag in SIDES:
        key='fore_door_'+tag
        a,b=(P(x,side*(NW+.003),ring(x)[1]-.011) for x in (N0,N1))
        joint(key,a,b-a,rad(-side*88),'gear','gear',
              motion=[(0,1),(.772,1),(.89,.47),(1,0)] if side>0 else [(0,1),(.752,1),(.849,.51),(.96,0),(1,0)])
        strip('Nose door',[[P(s,y*side,keel(s,y)-.003+h) for h,ys in
            [(0,span(.0021,NW-.008,12)),(.008,span(NW-.008,.0021,12))] for y in ys]
            for s in span(N0+.005,N1-.005,48)],'wine','gear',key,True,True)
        if side<0:
            strip('Door seal',[[P(s,-y,keel(s,y)+h) for y,h in
                     [(.015,.002),(.015,.013),(-.02,.013),(-.02,.01),(.008,.01),(.008,.002)]]
                 for s in span(N0+.01,N1-.01,49)],'ink','gear',key,True,True)
        strip('Nose rim',[[P(s,y*side,keel(s,y)+.01) for y in (NW-.02,NW)]
              for s in span(N0,N1,46)],'ink','gear')
        for s,sign in [(N0,1),(N1,-1)]:
            strip('Stop lip',[[P(x,y,keel(x,y)+.018) for x in (s,s+sign*.03)]
                for y in span(0,side*NW,13)],'ink','gear')
            strip('Wheel stop',[[P(s,y,keel(s,y)),P(s,y,1.179)] for y in span(0,side*NW,15)],'bay','gear')
        strip('Nose sill',[[P(s,NW*side,keel(s,NW)),P(s,NW*side,1.179)]
                           for s in span(N0,N1,46)],'bay','gear')
        for t in (.054,.946):
            u,v=a.lerp(b,t-.027),a.lerp(b,t+.027)
            s=N0+(N1-N0)*t
            rod('Keeper',u,v,.011,'steel','gear')
            rod('Hinge foot',v,P(s+.037,side*(NW+.014),keel(s+.037,NW+.014)+.005),.006,'trim','gear')
            rod('Knuckle arm',a.lerp(b,t),P(s,side*(NW-.029),keel(s,NW-.029)),.007,'trim','gear',key)
            rod('Nose knuckle',u,v,.008,'trim','gear',key)
        for s in (.844,1.29,1.64):
            rod('Rivet',P(s,.132*side,keel(s,.132)-.006),P(s,.132*side,keel(s,.132)+.001),.006,'steel','gear',key)
    strip('Nose roof',[[P(s,y,1.179) for y in (-NW,NW)] for s in (N0,N1)],'bay','gear')
    pivot=P(.701,0,.879)
    key='gear_N'
    joint(key,pivot,(0,1,0),rad(90),'gear','gear',motion=[(0,0),(.054,0),(.786,1),(1,1)])
    rod('Nose trunnion',P(.701,-NW,.879),P(.701,NW,.879),.037,'steel','gear')
    rod('Nose barrel',pivot,P(.689,0,.503),.037,'white','gear',key)
    tube('Scissors',[P(.69,0,.637),P(.558,0,.54),P(.689,0,.533)],.012,'white','gear',key)
    sw='steering'
    joint(sw,P(.689,0,.507),(0,0,-1),rad(30),'steer','gear',key)
    rod('Piston',P(.689,0,.516),P(.691,0,.408),.023,'steel','gear',sw)
    tube('Fork',[P(.691,0,.418),P(.691,.118,.37),P(NOSE,.118,.185)],.022,'white','gear',sw)
    rod('Axle',P(NOSE,-.07,.185),P(NOSE,.118,.185),.021,'steel','gear',sw)
    axle('N',P(NOSE,0,.185),sw,.185,.12)

def main_gear(side,tag,bottom):
    def V(y,z,x=MAIN):return P(x,side*y,z)
    pivot=V(1.527,.828)
    key='gear_'+tag
    joint(key,pivot,(1,0,0),rad(-90*side),'gear','gear',motion=[(0,0),(.064,0),(.843,1),(1,1)])
    rod('Spar pin',V(1.527,.828,MAIN-.184),V(1.527,.828,MAIN+.184),.033,'steel','gear')
    rod('Socket',pivot,V(1.481,.533),.041,'white','gear',key)
    rod('Main piston',V(1.481,.548),V(1.481,.22),.025,'steel','gear',key)
    tube('Scissor',[V(1.483,.531),V(1.481,.411,MAIN+.108),V(1.481,.304)],.015,'steel','gear',key)
    rod('Axle',V(1.481,.22),V(TRACK/2,.22),.027,'steel','gear',key)
    axle(tag,V(TRACK/2,.22),key,.22,.148)
    # Strut panel folds into the narrow section outboard of the round recess.
    # Its shaft is distinct from the spar pin; the tyre face remains visible.
    key='shield_'+tag
    a,b=[bottom(1.727,MAIN+x,-.009) for x in (-.156,.156)]
    joint(key,a,b-a,rad(-109*side),'gear','gear',motion=[(0,1),(.361,.944),(.733,.591),(.94,.131),(1,0)])
    def row(y):
        r=.161-.035*(y-1.16)/.56
        return [bottom(y,MAIN+v,h) for sign,h in [(1,-.004),(-1,.004)] for v in span(-r*sign,r*sign,14)]
    strip('Strut fairing',[row(y) for y in span(1.157,1.711,19)],'white','gear',key,True,True)
    rod('Panel rib',bottom(1.19,MAIN,.005),bottom(1.69,MAIN,.009),.009,'trim','gear',key)
    for f in (.167,.82):
        pt=a.lerp(b,f)
        rod('Shield hinge',a.lerp(b,f-.075),a.lerp(b,f+.075),.012,'steel','gear')
        rod('Shield arm',pt,bottom(1.664,MAIN+.312*(f-.5),0),.01,'trim','gear',key)

def wing(side,tag):
    def le(y):return 2.283+.082*max(0,y-2.635)-.216*max(0,1.44-y)
    def te(y):return 3.87-.095*max(0,y-2.635)
    def height(y):return .764+.109*(y-.56)
    w=d.Surface(le,te,height,lambda y:.178-.009*y,(0,1,0),(0,0,1),side)
    def prof(y,x,h=0,face=-1):return w.point(y,(x-le(y))/(te(y)-le(y)),face,h)
    for x,y in ((.322,.668),(1.744,2.635),(2.635,5.64)):
        w.solid('Wing box',span(x,y,26),0,.798,'white','wing',nf=36)
    # Continuous roof above a profiled well. Leave a small annulus
    # around the sidewall; there is no inner door on this aircraft.
    def gap(y):
        return max(.172-.032*max(0,y-1.157)/.59 if y>1.046 else .018,
                   math.sqrt(max(0,.252**2-(y-.919)**2)))
    ys=ease(.668,1.744,132)
    for face in (1,-1):
        def section(y):
            a=MAIN-gap(y)
            b=MAIN+gap(y)
            fore=ease(le(y),a,27)
            aft=ease(b,le(y)+.798*(te(y)-le(y)),12)
            if face>0:return [prof(y,s,0,1) for s in fore[:-1]+span(a,b,21)[:-1]+aft]
            return [prof(y,s) for s in fore+aft]
        if face==1:strip('Wing top',[section(y) for y in ys],'white','wing')
        else:
            for seg in (slice(0,28),slice(28,None)):
                strip('Well opening',[section(y)[seg] for y in ys],'white','wing')
    for sign in (-1,1):
        strip('Wheel lining',[[prof(y,MAIN+sign*gap(y),h,f) for h,f in ((0,-1),(-.002,1))]
                         for y in ys],'bay','gear')
        strip('Rim',[[prof(y,MAIN+sign*(gap(y)+dr),-.002) for dr in (0,.008)]
                         for y in ys],'steel','gear')
    strip('Well crown',[[prof(y,MAIN+r*gap(y),-.002,1) for r in span(-1,1,22)] for y in ys],'bay','gear')
    for y in (ys[0],ys[-1]):
        strip('End rib',[[prof(y,s,h,f) for h,f in ((0,-1),(-.002,1))]
                         for s in span(MAIN-gap(y),MAIN+gap(y),19)],'bay','gear')
    main_gear(side,tag,prof)
    # Plain flaps and ailerons. Flap hinges live below the skin, with
    # the outboard break matching the change in leading edge sweep.
    w.solid('Walk root',span(.29,.619,10),.798,1,'white','wing')
    k='flap_'+tag
    a,b=.63,2.621
    u,v=[w.point(y,.814,0,-.093) for y in (a,b)]
    joint(k,u,v-u,rad(40),'flaps','wing',probe=w.point(a,1),want=(0,0,-1))
    w.solid('Flap',span(a,b,28),.812,1,'white','wing',k,nf=17)
    for y in (1.22,1.559,2.481):
        r=w.point(y,.814,0,-.093)
        rod('Flap hinge',r,w.point(y,.872,0,-.018),.009,'steel','wing',k)
        rod('Flap support',r,w.point(y,.745,0,-.046),.01,'white','wing')
    if side<0:
        for lo,hi,key in ((.13,.789,None),(.82,.995,k)):
            patch('Wing walk',lambda y,f,h:w.point(y,f,1,.004),.641,1.007,lo,hi,'ink','wing',key,ns=12,nt=25)
    k='aileron_'+tag
    a,b=2.649,5.434
    p,q=[w.point(y,.824) for y in (a,b)]
    joint(k,p,q-p,rad(19),'ailerons','wing',probe=w.point(a,1),want=(0,0,side))
    w.solid('Aileron',span(a,b,22),.821,1,'white','wing',k,nf=16)
    # Gap seals stop at the actual hinge lugs. Do not fill the flap slot.
    for a,b,f in [(.629,2.62,.81),(2.649,2.76,.818),(2.803,4.125,.818),
                  (4.171,5.302,.818),(5.349,5.434,.818)]:
        strip('Spar lip',[[w.point(y,u) for u in (.797,f)] for y in span(a,b,24)],'trim','wing')
    for y in (2.781,4.147,5.327):
        rod('Pivot tube',w.point(y,.774),w.point(y,.816),.008,'steel','wing')
        rod('Aileron bearing',w.point(y,.81),w.point(y,.877),.008,'trim','wing',k)
    w.solid('Tip block',span(5.448,5.64,8),.798,1,'white','wing')
    tip=[(5.64,le(5.64),te(5.64),.067),(5.792,2.557,3.546,.063),
         (5.855,2.599,3.49,.044),(5.875,2.663,3.43,.011)]
    strip('Rounded cap',[[P((l+r)/2-(r-l)*cos(u)/2,y*side,height(y)+z*sin(u))
          for u in span(0,tau,48)[:-1]] for y,l,r,z in c.sampled(tip,.008)],'wine','wingtip',closed=True,caps=True)
    oval('Lens',P(2.608,side*5.814,1.352),(.064,.041,.042),'red' if side>0 else 'green','wingtip')
    oval('Landing light',P(2.509,side*5.146,height(5.146)),(.049,.089,.038),'ice','wingtip')
    if side>0:
        tube('Pitot',[w.point(3.532,.261,-1),P(2.788,3.532,.874),P(2.572,3.532,.874)],.011,'steel','wing')

def tail():
    # All-moving slab on a transverse spindle. The anti-servo movement
    # and pilot trim are consecutive rotations about the tab hinge.
    station=7.902
    z0=2.352
    rod('Pitch spindle',P(station,-.197,z0),P(station,.197,z0),.023,'steel','hstab')
    for side,tag in SIDES:
        w=d.Surface(lambda y:7.695,lambda y:L,lambda y:z0,lambda y:.113,(0,1,0),(0,0,1),side)
        key='stabilator_'+tag
        joint(key,P(station,0,z0),(0,1,0),rad(13),'elevators','hstab')
        w.solid('Stabilator',span(.094,1.366,23),0,.689,'white','hstab',key,nf=32)
        w.solid('Outboard end',span(1.366,1.424,5),0,1,'white','hstab',key,nf=32)
        rod('Pitch sleeve',P(station,.103*side,z0),P(station,.224*side,z0),.025,'steel','hstab',key)
        tip=[(1.424,.355,.039),(1.472,.319,.034),(1.508,.247,.024),(1.524,.136,.011)]
        strip('Stabilator tip',[[P(8.052-r*cos(t),y*side,z0+z*sin(t)) for t in span(0,tau,32)[:-1]]
              for y,r,z in c.sampled(tip,.009)],'white','hstab',key,True,True)
        follow='pitch_link_'+tag
        axis=w.point(.14,.707)
        joint(follow,axis,(0,1,0),rad(7),'elevators','hstab',key)
        rod('Tab shaft',axis,w.point(1.31,.707),.005,'ink','hstab',follow)
        joint('trim_'+tag,axis,(0,1,0),rad(12),'trim','hstab',follow)
        w.solid('Trim tab',span(.136,1.349,29),.716,1,'control','hstab','trim_'+tag,nf=13)
        w.solid('Hinge plug',span(.098,.126,5),.689,1,'white','hstab',key,nf=12)
        for y in (.282,.728,1.226):
            rod('Arm',w.point(y,.667),w.point(y,.703),.005,'steel','hstab',key)

    def fr(z):return c.profile([(.978,5.207),(1.343,5.904),(1.379,6.516),(1.438,6.665),
                         (1.598,6.785),(2.333,7.309),(2.492,7.435),(2.534,7.565)],z)[0]
    def edge(z):return 7.524+.301*(z-.886)
    def half(z):return .103-.029*(z-.886)
    def point(z,f,side,h=0):
        front=fr(z)
        w=half(z)*(.38+.62*sin(pi*f)**.64)*min(1,f**.5*4.5)
        return P(front+(edge(z)-.031-front)*f,side*(w+h),z)
    def outline(z):
        return [point(z,u,sign) for sign,us in [(1,ease(0,1,28)),(-1,ease(1,0,28)[:-1])] for u in us]
    strip('Fin',[outline(z) for z in span(.978,2.534,96)],'white','vstab',closed=True,caps=True)
    for side,tag in SIDES:
        for lo,hi,mat in [(0,.067,'ink'),(.085,1,'wine')]:
            def emblem(u,r,h):
                q=1.584+.489*u**.81
                return point(q+(2.534-q)*r,u,side,.003)
            patch('Fin sweep',emblem,.001,1,lo,hi,mat,'vstab',ns=48,nt=31)
    # The swept fin terminates in a fixed cap above the horn of the rudder.
    strip('Tailcone',[[P(edge(h)-.071+t*(8.223-edge(h)+.071),
                   y*(.051-.043*t),h) for y,ts in ((1,[0,1]),(-1,[1,0])) for t in ts]
          for h in span(2.171,2.519,21)],'wine','vstab',closed=True,caps=True)
    oval('Beacon',P(7.729,0,2.543),(.038,.022,.048),'red','vstab')
    z1,z2=.908,2.158
    p,q=[P(edge(z),0,z) for z in (z1,z2)]
    joint('rudder',p,q-p,rad(37),'rudder','vstab')
    rod('Rudder shaft',p,q,.012,'ink','vstab')
    strip('Hinge seal',[[P(edge(h)+u,0,h) for u in (-.037,-.009)]
                     for h in span(.986,2.147,36)],'ink','vstab')
    def rud_pt(z,f,h):return P(edge(z)+.489*f,h*half(z)*(.322-.272*f),z)
    for lo,hi,width,mat in [(z1,1.221,1,'white'),(1.221,1.951,.691,'white'),
                       (1.951,2.078,1,'white'),(2.078,2.138,1,'ink'),(2.138,z2,1,'wine')]:
        strip('Rudder',[[rud_pt(z,u,v) for v,fs in [(1,[.009,width]),(-1,[width,.009])] for u in fs]
                        for z in span(lo,hi,15)],mat,'vstab','rudder',True,True)
    a,b=[rud_pt(z,.722,0) for z in (1.234,1.933)]
    joint('rudder_link',a,b-a,rad(8),'rudder','vstab','rudder')
    rod('Tab shaft',a,b,.005,'ink','vstab','rudder_link')
    joint('yawtab',a,b-a,rad(16),'yaw_trim','vstab','rudder_link')
    strip('Rudder trim',[[rud_pt(z,u,v) for v,fs in [(1,[.733,1]),(-1,[1,.733])] for u in fs]
                        for z in span(1.234,1.933,17)],'control','vstab','yawtab',True,True)
    tube('Tail skid',[P(7.223,0,.859),P(7.293,0,.781),P(7.344,0,.786),P(7.348,0,.846)],.012,'steel','fuselage')

def powerplant(side,tag):
    y=side*1.92
    z=1.153
    def local(s,t,h):return P(s,y+t,z+h)
    center=local(1.136,0,0)
    key='prop_'+tag
    # At top dead centre both tips advance toward the fuselage.
    spin(key,center,(side,0,0),265,'engine')
    strip('Polished spinner',[[local(s,r*cos(f),r*sin(f)) for f in span(0,tau,48)[:-1]]
        for s,r in c.sampled([(.861,.005),(.921,.055),(1.029,.111),(1.143,.141),(1.232,.145)],.013)],
        'steel','engine',key,True,True)
    rod('Drive shaft',local(1.218,0,0),local(1.447,0,0),.062,'steel','engine',key,32)
    for i in range(2):
        theta=rad(65*side)+pi*i
        u,v=cos(theta),sin(theta)
        ax=Vector((0,u,v))
        k=key+'_'+str(i)
        joint(k,center,ax,rad(65*side),'pitch','engine',key)
        rod('Pitch collar',center+ax*.124,center+ax*.172,.032,'steel','engine',k,20)
        def section(r):
            frac=r/.9398
            beta=side*rad(11+29*(1-frac)**1.6)
            w=(.032+.041*sin(frac*pi*.85))*(1-.29*frac**6)
            row=[]
            for t in span(0,tau,22)[:-1]:
                dx=-w*(cos(t)*sin(beta)+.134*sin(t)*cos(beta))
                dt=w*(cos(t)*cos(beta)-.134*sin(t)*sin(beta))-side*.057*frac**4
                row.append(local(1.136+dx,u*r-v*dt,v*r+u*dt))
            return row
        for lo,hi,hue in [(.15,.841,'smoke'),(.841,.87,'white'),(.87,.899,'smoke'),(.899,.938,'white')]:
            strip('Scimitar',[section(r) for r in span(lo,hi,26 if lo<.2 else 4)],hue,'engine',k,True,True)

    sections=[(1.253,.218,.141,.0),(1.284,.335,.196,.006),(1.344,.397,.236,.014),
              (1.481,.431,.26,.006),(1.823,.441,.286,-.016),(2.162,.433,.324,-.058),
              (2.331,.426,.332,-.079),(2.744,.405,.313,-.092),(3.13,.368,.238,-.069),
              (3.416,.319,.125,.011),(3.727,.243,.059,.024),(3.905,.123,.033,.034),(4.028,.012,.009,.037)]
    def cow(s,t,h=0):
        def f(t):return math.copysign(abs(t)**.788,t)
        w,r,a=c.profile(sections,s)
        return local(s,(w+h)*f(sin(t)),a+(r+h)*f(cos(t)))
    def cover(name,x1,x2,a,b,mat,key=None):
        strip(name,[[cow(s,t) for t in span(a,b,27)]+[cow(s,t,-.009) for t in span(b,a,27)]
                    for s in span(x1,x2,19)],mat,'engine',key,True,True)
    # A quarter-turn fastener removable upper half, not butterfly doors.
    k='lid_'+tag
    slide(k,'engine_access','engine',(0,0,.542))
    # Connect each half of the spinner aperture to a rounded inlet.
    # The cowling curves over a real duct rather than a decal on a solid cap.
    strip('Nose bowl',[[cow(s,t) for t in span(0,tau,168)[:-1]]
          for s in span(1.407,1.458,5)],'white','engine',closed=True)
    for sign in (-1,1):
        rim=[cow(1.407,sign*a) for a in span(0,pi,84)]
        rim.extend(local(s,0,-v) for s,v in [(1.33,.189),(1.274,.116)])
        rim.extend(local(1.254,sign*.085*cos(a),.085*sin(a)) for a in span(-pi/2,pi/2,40))
        rim.extend(local(s,0,v) for s,v in [(1.274,.127),(1.33,.197)])
        def inlet(p,h,scale=1):
            u=(p.y-y)*sign-.254
            v=p.z-z-.045
            f=scale/max(1e-4,(abs(u/.091)**5+abs(v/.041)**5)**.2)
            return local(1.275+.166*u*f+h,(.254+u*f)*sign,.045+v*f)
        def bow(p,t):
            q=inlet(p,0,1.092).lerp(p,t)
            q.x+=.038*sin(t*pi)*max(0,min(1,(.5*L-p.x-1.273)/.135))
            return q
        strip('Intake fairing',[[bow(p,t) for p in rim] for t in ease(0,1,15)],'white','engine',closed=True)
        strip('Duct lip',[[inlet(p,h,f) for p in rim] for h,f in
             [(0,1.092),(.003,1),(.016,.951),(.035,.946)]],'steel','engine',closed=True)
        strip('Duct',[[inlet(p,h,f) for p in rim] for h,f in [(.035,.946),(.158,.965),
              (.158,.012)]],'dark','engine',closed=True)
        for i in (-1,0,1):
            rod('Baffle',local(1.372,.201*sign,.045+.017*i),
                local(1.372,.307*sign,.045+.017*i),.003,'trim','engine')
    # IPC fig. 46. Give the independently operated lower exit flaps a
    # real recess and folded side cheeks. Keep the exhaust outboard.
    cover('Lower bowl',1.458,1.785,1.583,tau-1.583,'white')
    cover('Lower return',2.194,2.304,1.583,tau-1.583,'white')
    for a,b in [(1.583,pi-.315),(pi+.315,tau-1.583)]:
        cover('Bottom shell',1.785,2.194,a,b,'white')
    exit_key='outlet_'+tag
    joint(exit_key,local(1.791,0,-.319),(0,1,0),rad(-26),'cooling_'+tag,'engine')
    cover('Cowl flap',1.796,2.181,pi-.292,pi+.292,'white',exit_key)
    for sign in (-1,1):
        strip('Side cheek',[[cow(s,pi+sign*.279)+Vector((0,0,up*(s-1.796))) for up in (0,.141)]
                             for s in span(1.802,2.175,17)],'trim','engine',exit_key)
    rod('Outlet crank',local(1.845,0,-.22),local(2.039,0,-.363),.009,'steel','engine',exit_key)
    rod('Outlet spindle',local(1.791,-.132,-.319),local(1.791,.132,-.319),.006,'trim','engine',exit_key)
    rod('Exit hinge',local(1.791,-.163,-.319),local(1.791,.163,-.319),.008,'steel','engine')
    cover('Top shell',1.467,2.294,-1.559,1.559,'white',k)
    strip('Dorsal fairing',[[cow(s,t) for t in span(0,tau,48)[:-1]]
          for s in span(2.304,4.129,72)],'white','engine',closed=True,caps=True)
    # Body-colour lip with two separated, low-aspect cooling slots.
    for sign in (-1,1):
        for s in (1.48,1.763,2.02,2.264):
            rod('Quarter turn',cow(s,1.455*sign),cow(s,1.455*sign,.008),.009,'steel','engine',k)
        patch('Cowl stripe',lambda s,t,h:cow(s,t*sign,.004),1.485,2.266,.059,1.089,'wine','engine',k,ns=21,nt=21)
        for i in range(2):
            s=1.641+.295*i+sign*.035
            rod('Cylinder',local(s,.077*sign,0),local(s,.336*sign,0),.078,'trim','engine',None,24)
            for dy in span(.121,.295,11):
                rod('Cylinder fin',local(s,dy*sign,0),local(s,(dy+.007)*sign,0),.104,'steel','engine',None,22)
            oval('Rocker box',local(s,.325*sign,0),(.091,.047,.098),'ink','engine')
            for ds in (-.045,.045):
                rod('Push rod',local(s+ds,.062*sign,.108),local(s+ds,.334*sign,.086),.009,'steel','engine')
            tube('Ignition lead',[local(s,.336*sign,.037),local(s+.05,.352*sign,.093),
                 local(s+.085,.211*sign,.151),local(s+.088,.074*sign,.101)],.008,'coral','engine')
            tube('Exhaust runner',[local(s,.282*sign,-.041),local(s,.267*sign,-.153),
                 local(2.016,.21*sign,-.192)],.024,'steel','engine')
    rod('IO360 case',local(1.414,0,0),local(2.204,0,0),.121,'trim','engine',None,24)
    rod('Firewall',local(2.221,0,-.042),local(2.251,0,-.042),.272,'bay','engine',None,36)
    for i in (-1,1):
        rod('Mount',local(1.973,i*.079,.031),local(2.238,i*.223,.096),.018,'steel','engine')
    rod('Exhaust',local(1.992,.211*side,-.192),local(2.106,.239*side,-.435),.038,'steel','engine',None,24)
    rod('Outlet',local(2.106,.239*side,-.435),local(2.11,.24*side,-.444),.031,'dark','engine',None,24)
    oval('Oil hatch',cow(1.878,side*.422,.004),(.087,.059,.016),'steel','engine',k)
    oval('Fuel cap',cow(2.703,0,.003),(.058,.058,.009),'steel','engine')

LABELS={
'gear':('起落架','Landing gear','降着装置'),'wheels':('機輪','Wheels','車輪'),
'steer':('前輪偏轉','Nosewheel steering','前輪操向'),
'cabin_doors':('右前座艙門','Cabin door','右搭乗扉'),
'cargo_aft':('後行李門','Baggage door','後部荷物室扉'),
'flaps':('襟翼','Flaps','フラップ'),'ailerons':('副翼','Ailerons','補助翼'),
'elevators':('全動平尾','Stabilator','全遊動式水平尾翼'),'rudder':('方向舵','Rudder','方向舵'),
'trim':('俯仰配平','Pitch trim','ピッチトリム'),
'yaw_trim':('方向舵配平','Rudder trim','ラダートリム'),
'cooling_L':('左發冷卻襟翼','Left cowl flap','左カウルフラップ'),
'cooling_R':('右發冷卻襟翼','Right cowl flap','右カウルフラップ'),
'engine_access':('拆卸上整流罩','Remove upper cowls','上部カウル取外し'),
'pitch':('槳距至順槳','Pitch to feather','プロペラピッチ・フェザー')}

def build():
    reset(L,'white')
    for mat,rgb in dict(wine=(.558,.008,.106),control=(.808,.854,.892),steel=(.468,.532,.591),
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
        tail()
        nosegear()
    finally:d.X=save
    for ob in d.OBJECTS:ob['modelLabel']=True
    prepare_skin()
    ctrl=[(k,tr(*name),-1 if k in ('ailerons','elevators','steer','rudder','trim','yaw_trim') else 0)
          for k,name in LABELS.items()]
    opts=dict(batch=312,revision=3,wheelRadius=.22*12/L,wheelCycleTurns=5,engines=2,
              propellerBlades=2,takeoffFlaps=0,viewExtent=round(6.1*B/L,3),fixedGear=False,tailwheel=False,concept=False)
    anchors=dict(cockpit=P(2.827,.51,1.451),windshield=P(2.114,.267,1.535),
                 fuselage=P(4.615,.511,1.161),gear=P(MAIN,1.606,.22),
                 engine=P(1.596,1.92,1.417),wing=P(3.09,3.939,1.211),wingtip=P(2.702,5.817,1.344),
                 vstab=P(7.597,.063,1.992),hstab=P(8.055,1.12,2.388))
    d.export_model('seminole','seminole','SKY ARCHIVE / Piper PA-44-180 / VB-2636 fig. 1-1',
                   ctrl,anchors,animate,takeoff=opts)

if __name__=='__main__':build()
