"""UR-EXP cargo opening. Demonstration kinematics from Antonov brochure p.5."""
from an178_gear import *

CARGO=5.252
DECK=1.623
CEILING=DECK+2.73
SILL=CARGO+13.2
BETA=rad(17)
OPEN=rad(-10)
SWING=OPEN-BETA
LENGTH=3.34/cos(BETA)
LIP=SILL+3.34
PORT=1.481
HINGE=27.20
LIFT=DECK+(HINGE-SILL)*math.tan(BETA)
LOWER=smooth(3,43)
PANEL=smooth(13,39)
EXTEND=smooth(43,59)
TREAD=.058
# Solve for the lower corner of the tip, using the nose axle as origin.
DROP=NR+(DECK-NR)*cos(ANGLE)+(SILL-NOSE)*sin(ANGLE)
LADDER=(DROP-TREAD*cos(OPEN+ANGLE)-.003)/-sin(OPEN+ANGLE)
SLIDE=LADDER-LENGTH+.081
def opening(s):
    return PORT-1.037*ease01((s-22.21)/(HINGE-22.21))
def sill(s):return DECK+(s-SILL)*math.tan(BETA)
def base(y):return (2.824-.932)*math.sqrt(1-(y/1.95)**2)-(2.824-DECK)
def ramp(u,y,h=0,a=BETA):
    return P(SILL+u*cos(a)-h*sin(a),y,DECK+u*sin(a)+h*cos(a))
def line(n,p,q,r,col,k):
    rod(n,p,q,r,col,'fuselage',k,12)
def block(n,pt,a,b,l,r,z,h,col,k):
    strip(n,[[pt(t,y,w) for y,w in ((l,z),(r,z),(r,h),(l,h))] for t in (a,b)],col,'fuselage',k,True,True)

def table(pt,a,b,k):
    # Black lanes with inset rollers, lashing sockets and yellow edge marks.
    for j,_ in SIDES:
        for y,w in [(.013,.009),(.192,.008),(.622,.026),(.799,.008),(1.052,.015),(1.285,.012)]:
            block('Guide stripe',pt,a,b,j*y-w,j*y+w,0,.001,'sun',k)
        for y in (.347,1.173):
            y*=j
            block('Roller trough',pt,a,b,y-.054,y+.054,-.014,.003,'graphite',k)
            for t in span(a+.12,b-.12,int((b-a)/.262)):
                line('Floor roller',pt(t,y-.046,-.006),pt(t,y+.046,-.006),.017,'alloy',k)
        for y in (.454,.894):
            for t in span(a+.11,b-.11,int((b-a)/.461)):
                line('Pallet lock',pt(t,j*y,0),pt(t,j*y,.002),.028,'nose',k)
                line('Lock stud',pt(t,j*y,.002),pt(t,j*y,.005),.014,'steel',k)

def radius(y):
    return math.hypot(.175,base(y))

def threshold():
    # Rounded fixed shoe just inside the arc swept by the belly of the ramp.
    def edge(y,t):
        r=radius(y)-.011
        a=mix(-pi/2,rad(-60),t)
        return P(SILL+r*cos(a),y,DECK+r*sin(a))
    for j,_ in SIDES:
        strip('Threshold seal',[[edge(j*y,f) for y in span(0,PORT,45)] for f in span(0,1,23)],'fog','fuselage')
        strip('Rear web',[[edge(y,1),P(SILL,y,DECK-.019)] for y in span(0,j*PORT,45)],'fog','fuselage')
        strip('Sill closure',[[P(SILL,y,DECK-base(y)),edge(y,0)] for y in span(0,j*PORT,45)],'dove','fuselage')
    line('Hinge pin',P(SILL,-PORT,DECK-.019),P(SILL,PORT,DECK-.019),.021,'slate',None)

def tailgate():
    k='cargo_ramp'
    joint(k,P(SILL,0,DECK),YAX,SWING,'loading','fuselage',motion=LOWER)
    # Slip runners are housed between the deck and its lower shell.
    block('Ramp top',ramp,.033,LENGTH,-1.449,1.449,-.023,0,'walk',k)
    table(ramp,.064,LENGTH-.038,k)
    def section(u,y):
        f=(u-.175)/(LENGTH-.175)
        depth=mix(base(y),.389*math.sqrt(1-(y/1.468)**2),f)
        return ramp(u,y,-depth)
    Y=1.464
    strip('Ramp skin',[[section(u,y) for y in span(-Y,Y,94)] for u in span(.175,LENGTH,16)],'dove','fuselage',k)
    def curve(y,t):
        a=mix(rad(-62),BETA-math.atan2(base(y),.175),t)
        return P(SILL+radius(y)*cos(a),y,DECK+radius(y)*sin(a))
    strip('Ramp knuckle',[[curve(y,t) for y in span(-Y,Y,94)] for t in span(0,1,28)],'dove','fuselage',k)
    strip('Ramp end',[ [section(LENGTH,y) for y in span(-Y,Y,94)],
        [ramp(LENGTH,y,-.105 if abs(y)<.89 else -.026) for y in span(-Y,Y,94)]],'olive','fuselage',k)
    for j,t in SIDES:
        strip('Rim',[[section(u,j*Y),ramp(u,j*Y,-.022),ramp(u,j*1.445,0)] for u in span(.175,LENGTH,17)],'olive','fuselage',k)
        for y in (.958,1.069,1.186,1.281,1.368,1.425):
            line('Web',section(LENGTH,j*y),ramp(LENGTH,j*y,-.02),.011,'liner',k)
        line('Tie rail',ramp(.059,j*1.332,.012),ramp(LENGTH-.017,j*1.332,.012),.014,'steel',k)
    e='runners'
    slide(e,'loading','fuselage',(-SLIDE*cos(BETA),0,SLIDE*sin(BETA)),k,EXTEND)
    for j,t in SIDES:
        a,b=.264,LENGTH-.081
        block('Slip runner',ramp,a,b,j*.008,j*.81,-TREAD,-.032,'leaf',e)
        for y in (.123,.326,.522,.701):
            block('Grip strip',ramp,a+.031,b,j*y-.074,j*y+.074,-.032,-.03,'walk',e)
        for f in span(a+.041,b-.041,38):
            line('Tread',ramp(f,j*.02,-.029),ramp(f,j*.8,-.029),.003,'olive',e)
    lifts(k)

def lifts(k):
    # Attachments sit outside the roller bed. Use the very same rotation
    # samples for the two attachment eyes and the cylinder stroke.
    for j,t in SIDES:
        for i,(x,u,y) in enumerate([(.316,2.27,1.378),(.721,3.016,1.427)]):
            q=P(SILL+x,j*y,sill(SILL+x)+.93)
            def end(f):return ramp(u,j*y,.062,BETA+SWING*f)
            line('Lift clevis',end(0),ramp(u,j*y,-.004),.029,'steel',k)
            line('Anchor',q,P(SILL+x,j*1.665,q.z),.034,'graphite',None)
            tag='gate'+t+str(i)
            cylinder(tag,'loading',YAX,q,end,LOWER,.018,.71)
            for name in ['jack_'+tag,'rod_'+tag]:
                d.RIG[name]['part']='fuselage'
                for ob in d.OBJECTS:
                    if ob.get('joint')==name:ob['partId']='fuselage'

def lid():
    k='cargo_lid'
    joint(k,P(HINGE,0,LIFT),YAX,-rad(17.63),'loading','fuselage',motion=PANEL)
    def profile(s,y):
        w=opening(s)-.055
        p=1-ease01((s-LIP)/(HINGE-LIP))
        return P(s,y*w,sill(s)-.029-(.112+.261*p)*math.sqrt(1-.987*y*y))
    def top(s,y):
        return P(s,(opening(s)-.055)*y,sill(s)-.023)
    a,b=LIP+.138,HINGE-.034
    for method,color in [(profile,'dove'),(top,'liner')]:
        strip('Upper cargo hatch',[[method(s,y) for y in span(-1,1,52)] for s in span(a,b,51)],color,'fuselage',k)
    for s in (a,b):
        strip('Upper cap',[[profile(s,y),top(s,y)] for y in span(-1,1,52)],'olive','fuselage',k)
    for j,t in SIDES:
        strip('Hatch edge',[[profile(s,j),top(s,j)] for s in span(a,b,55)],'olive','fuselage',k)
        for y in (.24,.54,.83):
            rail('Hatch stringer',[top(s,j*y) for s in span(a,b,30)],.013,'liner','fuselage',k)
    for s in span(a+.12,b-.074,13):
        line('Quilt seam',top(s,.988),top(s,-.988),.016,'fog',k)
    # Recessed pivot, at the base of the cone.
    line('Top hinge',P(HINGE,-.41,LIFT),P(HINGE,.41,LIFT),.029,'slate',None)

def cheeks():
    for j,t in SIDES:
        def cross(s):
            f=ease01((s-SILL)/(HINGE-SILL))
            w=opening(s)
            p=P(s,j*w,sill(s))
            # Match the forward ellipsoid to the sloped aperture. Move
            # the crown from the wide hold to the tail fairing.
            a=math.acos((DECK-2.824)/(2.824-.932))
            def station(phi):
                mat=2.824+(2.033 if phi<pi/2 else 1.892)*cos(phi)
                crown=4.857+.332*f
                z=sill(s)+(mat-DECK)*(crown-sill(s))/(4.857-DECK)
                y=1.95*sin(phi)*w/PORT
                return P(s,j*y,z)
            ring=[station(phi) for phi in span(0,a,60)]
            # Cross section has a flared mouth at the structural beam.
            ring[-1]=p
            return ring
        stations=span(SILL,HINGE,106)
        strip('Tail cheeks',[cross(s) for s in stations],'mist','fuselage')
        strip('Rear jamb',[[P(s,j*(opening(s)+.002),sill(s)),P(s,j*(opening(s)+.003),sill(s)+.053),
              P(s,j*(opening(s)+.08),sill(s)+.1)] for s in stations],'olive','fuselage')
        for s in span(SILL+.18,24.766,19):
            y=j*(opening(s)-.002)
            a=P(s,y,sill(s)+.042)
            line('Hatch latch',a,a+Vector((0,-j*.011,.074)),.015,'steel',None)
        rail('Drip strip',[P(s,j*(opening(s)+.001),sill(s)+.014) for s in stations],.014,'graphite','fuselage')
        # Tailcone starts with exactly the last cross-section of the cheeks.
        r=cross(HINGE)+[P(HINGE,j*y,LIFT-.123*math.sqrt(1-(y/opening(HINGE))**2)) for y in span(opening(HINGE),0,25)[1:]]
        strip('Stern',[[P(s,p.y*f,m+(p.z-4.722)*f) for p in r] for s in span(HINGE,29.922,48)
            for f,m in [c.profile([(HINGE,1,4.722),(28.344,.874,4.752),(29.444,.424,4.777),(29.922,.039,4.81)],s)]],'dove','fuselage')
    oval('Stern light',P(29.919,0,4.813),(.027,.036,.034),'lamp','fuselage')

def hold():
    block('Cargo deck',P,CARGO,SILL-.012,-1.365,1.365,DECK-.093,DECK,'walk',None)
    table(lambda s,y,h:P(s,y,DECK+h),CARGO+.052,SILL-.05,None)
    def envelope(s,z):
        # The forward transition narrows and drops into the crew vestibule.
        w,m,b,h=c.profile([(5.1,1.701,2.533,.848,4.158),(5.936,1.823,2.648,.859,4.441),
                           (7.325,1.935,2.781,.884,4.758),(8.649,1.95,2.829,.885,4.819)],min(8.649,s))
        return w*math.sqrt(max(.001,1-((z-m)/(h-m if z>=m else m-b))**2))-.052
    strip('Forward partition',[[P(x,j*envelope(x,z),z) for j in (1,-1) for z in span(DECK-.112,4.103,54)[::j]]
          for x in (CARGO-.07,CARGO)],'fog','fuselage',None,True,True)
    block('Inner door',P,CARGO,CARGO+.01,-.444,.282,DECK,3.562,'liner',None)
    for j,t in SIDES:
        def hoop(s,h):
            f=ease01((s-CARGO)/2.727)
            def p(y,z):
                w=z-.366*(1-f)
                return P(s,j*(min(y,envelope(s,w))-h),min(CEILING-h,w))
            return [P(s,j*(1.365-h),DECK),p(1.448,1.991),p(1.654,2.234),p(1.73,2.762),
                p(1.706,3.42),p(1.51,3.7),p(1.234,4.121),p(.837,CEILING),p(0,CEILING)]
        for a,b in [(CARGO,9.285),(9.579,17.102),(17.396,SILL-.102)]:
            strip('Cabin walls',[hoop(s,0) for s in span(a,b,25)],'liner','fuselage')
        for s in span(CARGO+.128,SILL-.219,27):
            ring=hoop(s,.018)
            rail('Quilt rib',ring,.017,'dove','fuselage')
            line('Tie rod',ring[3],ring[5],.012,'slate',None)
            line('Ceiling lamp',ring[6],ring[7],.023,'lamp',None)
        block('Overhead track',P,6.477,SILL-.07,j*.482,j*.529,CEILING-.113,CEILING-.066,'steel',None)
        for s in span(CARGO+1.6,SILL-.4,9):
            line('Conduit',P(s,.92*j,CEILING-.118),P(s,1.412*j,3.788),.01,'nose',None)

def install():
    d.M['leaf']=c.material('Track primer',(.026,.291,.112),.41)
    d.M['olive']=c.material('Primer',(.199,.332,.047),.24)
    threshold()
    tailgate()
    lid()
    cheeks()
    hold()
