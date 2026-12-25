"""Antonov An-148-100. Geometry in metres, relative to the radome.
Station layout from the 2004 RLE 1.1-1 / specification 53-01, 56-01.
The aircraft is a visual reconstruction, not a dimensioned repair drawing.
"""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from functools import lru_cache
import an148_gear as g
import an148_wing as w
import an148_power as engine
from an148_gear import *
from build_an72 import contour, rounded

# Structural frames, including the crown over the rectangular centre section.
FORE=3.941
TANGENT=1.539
AFT=21.944
LO=1.762
HI=3.738
PROFILE=[
    (0,.014,1.561,1.544,1.576),(.021,.127,1.562,1.477,1.649),
    (.096,.254,1.594,1.384,1.753),(.338,.446,1.659,1.271,1.953),
    (.661,.614,1.722,1.158,2.164),(1.073,.789,1.786,1.049,2.413),
    (N0,.867,1.889,.991,2.521),(TANGENT,.953,2.01,.964,2.659),
    (2.026,1.141,2.185,.934,3.139),(2.558,1.323,2.308,.907,3.54),
    (3.019,1.445,2.395,.877,3.752),(3.516,1.542,2.461,.851,3.891),
    (FORE,1.601,2.488,.836,3.994),(4.74,1.652,CENTRE,.823,4.111),
    (5.843,1.675,CENTRE,BELLY,4.167),(16.114,1.675,CENTRE,BELLY,4.167),
    (17.537,1.66,2.504,.842,4.153),(18.902,1.603,2.53,.965,4.135),
    (20.306,1.503,2.597,1.17,4.099),(21.944,1.306,2.695,1.496,4.026),
    (23.462,1.035,2.845,1.881,3.871),(24.525,.763,2.933,2.178,3.742),
    (25.74,.395,3.064,2.677,3.458),(25.934,.305,3.093,2.788,3.398)]

@lru_cache(None)
def section(s):return c.profile(PROFILE,s)

def PZ(s,z,j,h=0):
    w,m,b,t=section(s)
    return P(s,j*(w*math.sqrt(max(0,1-((z-m)/(t-m if z>m else m-b))**2))+h),z)

def ring(s,phi,j,h=0):
    w,m,b,t=section(s)
    return P(s,j*(w+h)*sin(phi),m+((t-m if phi<pi/2 else m-b)+h)*cos(phi))

def box(name,s1,s2,y1,y2,z1,z2,m,k=None,part='fuselage'):
    strip(name,[[P(s,y,z) for y,z in [(y1,z1),(y2,z1),(y2,z2),(y1,z2)]] for s in (s1,s2)],m,part,k,True,True)

def stripe(a,b,j,k=None):
    for dy,width,m in [(0,.052,'ocean'),(.081,.018,'sky')]:
        strip('Cheatline',[[PZ(s,z,j,.004) for z in (2.086+dy,2.086+dy+width)] for s in span(a,b,12)],m,'fuselage',k)

# Rail intersections, in metres, from the side and plan views. The
# upright posts break the windscreen into a front, quarter and vent pane.
SILL=[(1.575,0,2.671),(1.909,.905,2.618),(2.583,1.229,2.608),(2.986,1.362,2.609)]
BROW=[(2.062,0,3.169),(2.329,.688,3.169),(2.584,.882,3.169),(2.986,1.047,3.169)]
ANG=[0,.463,.711,.997]
def nose(j,bands=((0,.052,'ocean'),(.081,.099,'sky'))):
    def chin(s,u):
        w,m,b,t=section(s)
        y=w*sin(u)
        f=ease01((s-.813)/(N0-.813))*(1-ease01((s-N1)/(FORE-N1)))
        z=m-(m-b)*cos(u)
        return P(s,j*y,mix(z,g.nose_bottom(s,y),f*(1-ease01((y-NW)/.311))))
    for a,b,n in [(0,.096,18),(.096,1.073,45),(1.073,N0,12),(N0,N1,56),(N1,FORE,34)]:
        def row(s):
            phi=math.asin(NW/section(s)[0]) if a==N0 else 0
            return [chin(s,u) for u in span(phi,pi/2,52)]
        strip('Radome keel' if a<N0 else 'Chin',[row(s) for s in span(a,b,n)],'white','fuselage')
    for a,b,n in [(0,.096,18),(.096,1.073,45),(1.073,TANGENT,21)]:
        strip('Radome',[[ring(s,u,j) for u in span(0,pi/2,52)] for s in span(a,b,n)],'white','fuselage')
    pts=[ring(0,u,j) for u in span(0,pi,64)]
    mesh('Nose cap',pts,[tuple(range(len(pts)))],'white','fuselage',None,False)
    rail('Radome band',[chin(1.073,u) for u in span(0,pi/2,50)]+[ring(1.073,u,j) for u in span(pi/2,0,50)[1:]],.005,'slate')
    def at(row,i,t):
        s,y,z=Vector(row[i]).lerp(Vector(row[i+1]),t)
        if i==0:s-=.055*4*t*(1-t)
        return P(s,j*y,z)
    def pane(i,u,v,h=0):
        q=at(SILL,i,u).lerp(at(BROW,i,u),v)
        return q+Vector([(.861,.306*j,.432),(.467,.84*j,.317),(.165,.895*j,.424)][i])*h
    def flank(s):return P(s,j*section(s)[0],section(s)[1])
    for i in range(3):
        def start(t):
            if i<2:return ring(TANGENT,mix([0,1.084][i],[1.084,pi/2][i],t),j)
            return flank(mix(TANGENT,SILL[3][0],t))
        def cheek(t,u):
            q=start(t).lerp(at(SILL,i,t),u)
            if i==0:return q
            # Blend the tangent of the chin ellipse into the narrowing
            # deck sill. Avoid a flat bevel along the lower cheek.
            def delta(pt):
                return PZ(X(pt.x),pt.z,j).y-pt.y
            v=delta(q)-(1-u)*delta(start(t))-u*u*delta(at(SILL,i,t))
            q.y+=v*(ease01(t) if i==1 else 1)
            return q
        strip('Sill cowl',[[cheek(t,u) for u in span(0,1,26)]
                          for t in span(0,1,42)],'white','cockpit')
        edge=[.032,.055,.054][i]
        for a,b,l,h in [(0,edge,0,1),(1-edge,1,0,1),(edge,1-edge,0,.06),(edge,1-edge,.939,1),(edge,1-edge,.06,.939)]:
            view=l>0 and h<1
            strip('Windscreen' if view else 'Deck mullion',[[pane(i,u,v) for v in span(l,h,6)]
                for u in span(a,b,28 if i==0 else 10)],'deckglass' if view else 'white','windshield')
        rail('Windscreen seal',[pane(i,u,v,.004) for u,v in rounded(edge,1-edge,.058,.942,.045)],.014,'graphite','windshield')
        if not i:
            rail('Wiper blade',[pane(i,t,.122+.023*t,.032) for t in span(.118,.891,19)],.012,'gasket','windshield')
            rail('Wiper arm',[pane(i,.935,.01,.017),pane(i,.592,.125,.046),pane(i,.46,.134,.04)],.008,'steel','windshield')
        def roof(t,u):
            a=at(BROW,i,t)
            b=ring(FORE,mix(ANG[i],ANG[i+1],t),j)
            v=a.lerp(b,u)
            v.z=mix(a.z,b.z,1-(1-u)**2.31)-.004*u*(1-u)
            return v
        strip('Deck arch',[[roof(t,u) for t in span(0,1,32)] for u in span(0,1,33)],'white','cockpit')
    s0=SILL[-1][0]
    def side(u,t):
        f=flank(s0).lerp(pane(2,1,clamp((t-.297)/.703)),clamp(t/.297))
        q=ring(FORE,mix(pi/2,ANG[-1],t),j)
        v=(f.lerp(q,u)+(1-t)*(flank(mix(s0,FORE,u))-flank(s0).lerp(flank(FORE),u))
                +t*(roof(1,u)-at(BROW,2,1).lerp(ring(FORE,ANG[-1],j),u)))
        if t<.297:
            p=pane(2,1,0)
            lam=t/.297
            v.y+=lam*(1-lam)*(PZ(SILL[-1][0],p.z,j).y-p.y)*(1-u)
        return v
    strip('Quarter pillar',[[side(u,t) for t in span(0,.297,12)+span(.297,1,32)[1:]] for u in span(0,1,31)],'white','cockpit')
    for y0,y1,m in bands:
        strip('Nose stripe',[[PZ(s,mix(1.704,2.086,ease01((s-1.074)/2.865))+h,j,.005)
                 for h in (y0,y1)] for s in span(1.074,FORE,64)],m,'fuselage')
    for s,r in [(2.869,.031),(2.973,.022)]:
        rod('Static port',PZ(s,2.191,j,-.013),PZ(s,2.191,j,.016),r,'steel','cockpit')
    for s,z in [(2.432,2.058),(2.89,1.866)]:
        pt=PZ(s,z,j,-.018)
        q=pt+Vector((.034,.171*j,.01))
        rail('Pitot',[pt,q,q+Vector((.19,0,0))],.011,'chrome','cockpit')
    for dx,dy in [(.024,.125),(0,.339)]:
        q=P(.937+dx,j*dy,1.265)
        rod('Taxi light body',q,P(1.188,j*dy,1.288),.084,'steel','cockpit',None,32)
        rod('Taxi lens',q+Vector((.01,0,0)),q,.073,'lamp','cockpit',None,32)

# Lower skin. The wheel pod replaces the pressure shell at the bay opening.
HOLD_F=(7.195,8.745,.904)
HOLD_R=(16.594,17.594,.966)
POD0,POD1=10.447,16.54

def bottom(s,u,j,h=0):
    w,m,b,t=section(s)
    a=u*math.acos((m-LO)/(m-b))
    return P(s,j*(w+h)*sin(a),m-(m-b+h)*cos(a))

def hold_lift(key,ch,s,j,u,hinge,angle,lift):
    # Door link = first release the latches, then swing on the two eyes.
    # The rams run in vertical planes alongside the baggage opening.
    arm='lift_'+key
    joint(arm,hinge,XAX,0,ch,'fuselage',motion=[(0,0),(.072,1),(1,1)])
    d.RIG[arm]['travel']=tuple(lift)
    joint(key,hinge,XAX,angle,ch,'fuselage',arm,motion=[(0,0),(.072,0),(1,1)])
    for i,x in enumerate(s):
        pos=P(x,hinge.y,hinge.z)
        rod('Hatch hinge',pos-Vector(XAX)*.031,pos+Vector(XAX)*.031,.011,'steel','fuselage',arm)
        tip=bottom(x,u-.09,j,-.05)
        mount=bottom(x,u-.09,j,-.019)
        rod('Lift fork',mount,tip,.009,'control','fuselage',key)
        base=P(x,hinge.y+.728,hinge.z-.225)
        rod('Cylinder shoe',base,base+Vector((.104 if i==0 else -.104,0,0)),.018,'alloy','fuselage')
        def end(t):
            return pos+Matrix.Rotation(angle*clamp((t-.072)/.928),3,'X')@(tip-pos)+lift*clamp(t/.072)
        v=(tip-base).normalized()
        seq=[(t,end(t)-base) for t in [0,*span(.072,1,84)]]
        first=seq[0][1].length
        cyl='barrel_'+key+str(i)
        piston='piston_'+key+str(i)
        joint(cyl,base,XAX,1,ch,'fuselage',motion=[(t,math.atan2(v.cross(p).x,v.dot(p))) for t,p in seq])
        joint(piston,base,XAX,0,ch,'fuselage',cyl,motion=[(t,p.length-first) for t,p in seq])
        d.RIG[piston]['travel']=tuple(v)
        size=.834*min(p.length for _,p in seq)
        r=max(p.length for _,p in seq)-size+.024
        assert r<first-.04
        rod('Cylinder eye',base-Vector(XAX)*.023,base+Vector(XAX)*.023,.017,'alloy','fuselage',cyl)
        def bore(distance,r):
            return [base+distance*v+Vector((r*cos(t),-v.z*r*sin(t),v.y*r*sin(t))) for t in span(0,tau,20)[:-1]]
        strip('Hatch jack',[bore(l,d) for l,d in ((.021,.017),(size-.016,.017),(size-.016,.020),
              (size,.020),(size,.012),(.021,.012))],'steel','fuselage',cyl,True)
        rod('Baggage piston',tip-r*v,tip-.009*v,.009,'chrome','fuselage',piston)
        rod('Hatch bearing',tip-Vector(XAX)*.016,tip+Vector(XAX)*.016,.011,'alloy','fuselage',piston)

def lower(j,centre=0,extra=0):
    pod0,pod1=POD0+centre,POD1+centre
    m0,m1=M0+centre,M1+centre
    aft=AFT+extra
    hold_f=(HOLD_F[0]+centre,HOLD_F[1]+centre,HOLD_F[2])
    hold_r=(HOLD_R[0]+extra,HOLD_R[1]+extra,HOLD_R[2])
    def lid(s,u):
        a=P(s,j*ARCH,TOP)
        b=bottom(s,1,j)
        # The fixed shoulder finishes just above the outer door.
        q=a.lerp(b,u)
        q.z+=.026*sin(pi*u)
        return q
    def row(s):
        f=ease01((s-pod0)/(m0-pod0))*(1-ease01((s-m1)/(pod1-m1)))
        # Rounded fore and aft ends, smooth run into the cylinder.
        f=1-(1-f)**1.75
        pts=[bottom(s,.522*u,j).lerp(P(s,j*RIM*u,BOTTOM),f) for u in span(0,1,24)]
        pts.extend(bottom(s,.522+u*.379,j).lerp(P(s,j*y,z),f)
                   for u in span(0,1,44)[1:] for y,z in [g.curve(u)])
        pts.extend(bottom(s,.901+u*.099,j).lerp(lid(s,u),f) for u in span(0,1,14)[1:])
        return pts
    # Keep the narrow hinge seam free around the spindle.
    strip('Pod shoulder',[[lid(s,u) for u in span(.266,1,11)] for s in span(m0,m1,12)],'ice','fuselage')
    for a,b,n in [(FORE,hold_f[0],24),(hold_f[1],pod0,6),(pod0,m0,36),(m1,pod1,48),(pod1,hold_r[0],2),(hold_r[1],aft,48)]:
        if a==m1 or b==m0:
            strip('Belly fairing',[row(s) for s in span(a,b,n)],'ice','fuselage')
        else:
            strip('Lower lobe',[[bottom(s,u,j) for u in span(0,1,60)] for s in span(a,b,n)],'white','fuselage')
    for k,(a,b,z),ch in [('fore_hold',hold_f,'cargo_fwd'),('rear_hold',hold_r,'cargo_aft')]:
        if j==1:
            strip('Keel barrel',[[bottom(s,u,j) for u in span(0,1,60)] for s in span(a,b,16)],'white','fuselage')
            continue
        # Each hatch measures one metre around the skin; projected height
        # in side view is smaller. Two metal lugs carry the opening leaf.
        w,m,bot,top=section((a+b)/2)
        div=math.acos((m-LO)/(m-bot))
        u0=math.acos((m-z)/(m-bot))/div
        u1=u0+1/(w*div)
        for lo,hi in [(0,u0),(u1,1)]:
            strip('Baggage surround',[[bottom(s,u,j) for u in span(lo,hi,27)] for s in span(a,b,14)],'white','fuselage')
        for u in [u0,u1]:
            strip('Hold lining',[[bottom(s,u,j),P(s,0,bottom(s,u,j).z)] for s in span(a,b,14)],'slate','fuselage')
        for s in (a,b):
            strip('Cargo bulkhead',[[bottom(s,u,j),P(s,0,bottom(s,u,j).z)] for u in span(u0,u1,34)],'liner','fuselage')
        box('Cargo stop',a,b,-.029,.019,z,bottom(a,u1,j).z,'dusk')
        for s in span(a+.126,b-.126,5):
            rod('Floor runner',P(s,-.468,z+.012),P(s,-.017,z+.012),.009,'alloy','fuselage')
        hinge=bottom(a,u1,j,.021)
        hold_lift(k,ch,[a+.087,b-.087],j,u1,hinge,-rad(138),Vector((0,.006,.006)))
        a+=.008
        b-=.008
        u0+=.012
        u1-=.023
        for h,m in [(0,'white'),(-.027,'ice')]:
            strip('Hold hatch',[[bottom(s,u,j,h) for u in span(u0,u1,28)] for s in span(a,b,12)],m,'fuselage',k)
        for s in (a,b):
            strip('Bag hatch side',[[bottom(s,u,j,h) for h in (0,-.027)] for u in span(u0,u1,28)],'ice','fuselage',k)
        for u in (u0,u1):
            strip('Bag hatch lip',[[bottom(s,u,j,h) for h in (0,-.027)] for s in span(a,b,12)],'ice','fuselage',k)
        for x in (a+.172,b-.172):
            rod('Hold handle',bottom(x-.067,u0+.091,j,.01),bottom(x+.067,u0+.091,j,.01),.012,'slate','fuselage',k)
            rod('Hold lug',bottom(x-.038,u1-.006,j,.01),bottom(x+.038,u1-.006,j,.01),.016,'steel','fuselage',k)
            rail('Hold stiffener',[bottom(x,u,j,-.037) for u in span(u0+.036,u1-.046,14)],.015,'alloy','fuselage',k)
    for s in [11.578+centre,11.829+centre]:
        far=max(row(s),key=lambda v:j*v.y)
        rod('Shoulder bezel',far-Vector((0,j*.03,0)),far+Vector((0,j*.017,0)),.069,'steel','fuselage',None,32)
        rod('Side light',far+Vector((0,j*.017,0)),far+Vector((0,j*.02,0)),.058,'lamp','fuselage',None,32)
    for s in [11.176+centre,11.764+centre,15.069+centre]:
        path=row(s)
        rail('Fairing seam',path,.004,'steel','fuselage')

def aft(j,bands=((0,.052,'ocean'),(.081,.018,'sky'))):
    for a,b in [(AFT,23.49),(23.49,25.934)]:
        strip('APU cowl',[[ring(s,t,j) for t in span(0,pi,92)] for s in span(a,b,40)],'white','fuselage')
        for dy,w,m in bands:
            def line(s,z):
                w,m,b,t=section(s)
                f=(s-AFT)/(25.934-AFT)
                return PZ(s,m+mix(2.086-PROFILE[-4][2],-.141,f)+(1-f*.7)*z,j,.004)
            strip('Tail stripe',[[line(s,z) for z in (dy,dy+w)] for s in span(a,b,40)],m,'fuselage')
    for s in (24.122,25.174):
        rail('APU panel joint',[ring(s,t,j,.001) for t in span(0,pi,61)],.004,'slate')
    for s in span(24.435,24.798,11):
        strip('APU grille',[[ring(x,t,j,.006) for t in span(1.45,1.794,8)] for x in (s,s+.022)],'graphite','fuselage')
    for s0,s1,r0,r1,m in [(25.934,26.036,.305,.267,'steel'),(26.036,26.11,.267,.204,'chrome'),(26.11,25.729,.204,.174,'graphite')]:
        strip('APU exhaust',[[P(s,j*r*sin(t),3.093+r*cos(t)) for t in span(0,pi,46)] for s,r in [(s0,r0),(s1,r1)]],m,'fuselage')
    if j==1:
        rod('APU throat',P(25.715,0,3.093),P(25.731,0,3.093),.176,'gasket','fuselage',None,48)
    else:
        rail('Inspection port',[PZ(24.069+.108*cos(t),3.192+.108*sin(t),j,.006) for t in span(0,tau,44)],.009,'alloy')
        strip('Stabilizer viewing port',[[PZ(24.069+r*cos(t),3.192+r*sin(t),j,.007) for t in span(0,tau,44)[:-1]]
               for r in (.101,.081,.049,.021,.006)],'port','fuselage',None,True,True)

# The 21 regularly spaced windows follow frames 12 to 33. The remaining
# windows are interrupted by the two vestibules and are asymmetric.
ENTRY=(4.072,4.885,1.785,3.615)
EXIT=(17.873,18.686,1.819,3.649)
GALLEY=(4.966,5.576,1.784,3.004)
SERVICE=(19.247,19.857,1.826,3.046)
BULK=(20.783,21.533,1.885,2.885)

def sheet(j,a,b,lo,hi,name='Cabin skin',mat='white',k=None,h=0):
    if b-a<1e-6 or hi-lo<1e-6:return
    strip(name,[[PZ(s,z,j,h) for z in span(lo,hi,max(2,int((hi-lo)*26)))] for s in span(a,b,max(2,int((b-a)*10)))],mat,'fuselage',k)

def corners(j,a,b,lo,hi,r,k=None):
    # Fill the four corners between the curved cutout and its bounding
    # rectangle. No opaque skin lies behind the window glass or open doors.
    for i,(s,z) in enumerate([(b-r,hi-r),(a+r,hi-r),(a+r,lo+r),(b-r,lo+r)]):
        tip=PZ(b if i in (0,3) else a,hi if i in (0,1) else lo,j)
        arc=[PZ(s+r*cos(t),z+r*sin(t),j) for t in span(i*pi/2,(i+1)*pi/2,12)]
        mesh('Corner fillet',[tip]+arc,[(0,l+1,l+2) for l in range(12)],'white','fuselage',k,True)

def window(j,s,z,w=.25,h=.35,k=None):
    a,b=s-w/2,s+w/2
    lo,hi=z-h/2,z+h/2
    rim=rounded(a,b,lo,hi,min(.077,w*.45))
    def ring(f,q):
        return [PZ(s+(x-s)*f,z+(y-z)*f,j,q) for x,y in rim]
    corners(j,a,b,lo,hi,min(.077,w*.45),k)
    strip('Rubber seal',[ring(f,q) for f,q in [(1,0),(.967,.003),(.917,-.002),(.902,-.029),(.97,-.038)]],'graphite','fuselage',k,True)
    strip('Cabin glazing',[ring(f,-.008+.012*(1-f*f)) for f in (.918,.78,.61,.4,.18,.01)],'deckglass','fuselage',k,True,True)

def paneled(j,a,b,lo,hi,s,z,w=.25,h=.35,k=None):
    x,y=s-w/2,s+w/2
    for u,v,o,p in [(a,x,lo,hi),(y,b,lo,hi),(x,y,lo,z-h/2),(x,y,z+h/2,hi)]:
        sheet(j,u,v,o,p,k=k)
    window(j,s,z,w,h,k)

def frame(j,dims,k,paint=stripe,opaque=('entry','bulk')):
    a,b,lo,hi=dims
    r=.128 if j==1 else .105
    corners(j,a,b,lo,hi,r)
    def rim(margin,depth):
        return [PZ(x,z,j,depth) for x,z in rounded(a+margin,b-margin,lo+margin,hi-margin,r-margin)]
    strip('Door jamb',[rim(0,0),rim(0,-.088)],'graphite','fuselage',None,True)
    strip('Door gasket',[rim(-.011,.003),rim(.002,.004)],'steel','fuselage',None,True)
    strip('Door edge',[rim(.012,0),rim(.012,-.036)],'control','fuselage',k,True)
    sheet(j,a,b,LO,lo)
    sheet(j,a,b,hi,HI)
    a+=.012
    b-=.012
    lo+=.012
    hi-=.012
    r-=.012
    for high in (False,True):
        z=hi-r if high else lo+r
        strip('Rounded door',[[PZ(s,z+(1 if high else -1)*r*sin(t),j)
            for s in span(a+r-r*cos(t),b-r+r*cos(t),12)] for t in span(0,pi/2,12)],'white','fuselage',k)
    if k in opaque:
        sheet(j,a,b,lo+r,hi-r,k=k)
    else:
        paneled(j,a,b,lo+r,hi-r,(a+b)/2,2.792,.191,.206,k)
    paint(a,b,j,k)
    sign=-1 if k in ('rear_service','bulk') else 1
    s,z=(a+b)/2+sign*.104,2.389
    rod('Handle recess',PZ(s-.081,z,j,.01),PZ(s+.081,z,j,.01),.022,'slate','fuselage',k)
    rod('Grip',PZ(s-.067,z,j,.029),PZ(s+.067,z,j,.029),.014,'chrome','fuselage',k)
    if k in ('front_service','rear_service'):
        rod('Exit light',PZ(a+.103,2.854,j,-.006),PZ(a+.103,2.854,j,.01),.04,'lamp','fuselage',k)

def swing(j,k,dims,sign,ch):
    # Positive sign parks a leaf toward the nose. The first lever carries
    # the leaf clear, then the short torque arm turns it round the frame.
    a,b,lo,hi=dims
    anchor=a if sign>0 else b
    z=2.473
    arm='carrier_'+k
    A=anchor-.283*sign
    B=anchor+.047*sign
    y=j*max(abs(PZ(s,z,j).y)+.061 for s in (A,B))
    p=P(A,y,z)
    q=P(B,y,z)
    delta=-j*sign*rad(47)
    seq=[(0,0),(.075,-.054),(.43,1),(1,1)]
    joint(arm,p,ZAX,delta,ch,'fuselage',motion=seq)
    d.RIG[arm]['travel']=(0,0,.004)
    # A very short lift accompanies unlatching. The outer arm carries it
    # during the initial parallel displacement, before the swing starts.
    rot=-j*sign*rad(143)
    joint(k,q,ZAX,1,ch,'fuselage',arm,motion=[(0,0),(.075,.054*delta),(.43,-delta),(1,rot-delta)])
    for h in (z-.179,z+.179):
        x=P(A,y,h)
        z1=P(B,y,h)
        rod('Frame knuckle',x,PZ(A,h,j,-.005),.022,'control','fuselage')
        rod('Torque arm',x,z1,.012,'steel','fuselage',arm)
        rod('Handle knuckle',z1,PZ(B,h,j,-.006),.021,'alloy','fuselage',k)

def doors():
    swing(1,'rear_entry',EXIT,1,'crew_door')
    swing(-1,'front_service',GALLEY,1,'service_door')
    swing(-1,'rear_service',SERVICE,-1,'service_door')
    # Parallel guides let the upper aft baggage door clear the curved
    # sidewall before sliding aft, independently of the two belly hatches.
    a,b,_,_=BULK
    key='bulk'
    v=PZ(b,2.46,-1)
    joint('bulk_slide',v,ZAX,0,'lower_hold','fuselage',motion=[(0,0),(.29,0),(1,1)])
    d.RIG['bulk_slide']['travel']=(-.806,0,0)
    joint(key,v,ZAX,0,'lower_hold','fuselage','bulk_slide',motion=[(0,0),(.29,1),(1,1)])
    d.RIG[key]['travel']=(0,-.164,0)
    for h in (2.01,2.718):
        y=PZ(b+.068,h,-1,.015).y
        rod('Guide track',P(b+.048,y,h),P(b+.952,y,h),.012,'alloy','fuselage')
        for u in (b+.09,b+.415,b+.883):
            rod('Track mount',P(u,y+.006,h),PZ(u,h,-1,-.002),.011,'control','fuselage')
        rod('Track carriage',PZ(b+.068,h,-1,.025),PZ(b+.068,h,-1,.226),.02,'steel','fuselage','bulk_slide')
        rod('Cargo roller',PZ(b-.097,h,-1,.019),PZ(b+.068,h,-1,.056),.017,'control','fuselage',key)
    stairs()

def barrel(j):
    wins=span(6.268,17.331,20)+([5.167,5.637,19.557] if j==1 else [4.464,5.798])
    cuts={'entry':ENTRY,'rear_entry':EXIT} if j==1 else {'front_service':GALLEY,'rear_service':SERVICE,'bulk':BULK}
    skin_bays(j,wins,cuts,AFT)

def skin_bays(j,wins,cuts,end,paint=stripe,opaque=('entry','bulk')):
    bays=[(s-.202,s+.202,None) for s in wins]
    bays.extend((dims[0],dims[1],key) for key,dims in cuts.items())
    a=FORE
    for b,x,k in sorted(bays):
        assert a<=b,(a,b,k)
        sheet(j,a,b,LO,HI)
        paint(a,b,j)
        if k:frame(j,cuts[k],k,paint,opaque)
        else:
            paneled(j,b,x,LO,HI,(b+x)/2,2.865)
            paint(b,x,j)
        a=x
    sheet(j,a,end,LO,HI)
    paint(a,end,j)
    def hoop(s):
        w,m,b,t=section(s)
        return [ring(s,u,j) for u in span(0,math.acos((HI-m)/(t-m)),36)]
    strip('Crown',[hoop(s) for s in span(FORE,end,115)],'white','fuselage')


def stair_stays(k,pivot,theta):
    # Spec 52-11. One articulated stay per jamb. Stroke and telescoping
    # tubes are an approximation of the visible struts, not their internals.
    a,b,lo,hi=ENTRY
    for i,x in enumerate([a+.022,b-.022]):
        side=1 if not i else -1
        p=P(x,1.492,2.241)
        q=P(x,1.151,3.054)
        rod('Stay shoe',P(x-side*.017,p.y,p.z),P(x-side*.061,p.y+.055,p.z),.012,'alloy','fuselage')
        rod('Step eye',P(x+side*.017,q.y,q.z),P(x+side*.071,1.101,3.042),.014,'steel','fuselage',k)
        def at(t):
            def rate(key):
                seq=d.RIG[key]['motion']
                return next(mix(f,g,(t-a)/(b-a)) for (a,f),(b,g) in zip(seq,seq[1:]) if a<=t<=b)
            return pivot+Matrix.Rotation(-theta*rate(k),3,'X')@(q-pivot)+Vector(d.RIG['stair_link']['travel'])*rate('stair_link')
        v=(q-p).normalized()
        values=[(t,at(t)-p) for t in sorted(set(span(0,1,120)+[.034,.196,.994]))]
        t0=(q-p).length
        rot=[]
        for t,r in values:
            phi=math.atan2(v.cross(r).x,v.dot(r))
            if rot:phi+=tau*round((rot[-1][1]-phi)/tau)
            rot.append((t,phi))
        name='stair_stay'+str(i)
        joint(name,p,XAX,1,'cabin_doors','fuselage',motion=rot)
        length=min(r.length for t,r in values)*.944
        delta=max(r.length for t,r in values)-length
        count=math.ceil(delta/(length*.92))
        assert 1<=count<=3,(length,delta)
        rod('Jamb pin',p-Vector(XAX)*(.009*side),p+Vector(XAX)*(.019*side),.014,'steel','fuselage',name)
        rod('Stay neck',p+v*.009,p+v*.029,.008,'steel','fuselage',name)
        for n in range(count+1):
            group=name
            if n:
                group=name+'_'+str(n)
                joint(group,p,XAX,0,'cabin_doors','fuselage',name,motion=[(t,(r.length-t0)*n/count) for t,r in values])
                d.RIG[group]['travel']=tuple(v)
            l=.024+(t0-length)*n/count
            def ring(x,h):return [p+x*v+Vector((h*cos(u),v.z*h*sin(u),-v.y*h*sin(u))) for u in span(0,tau,14)[:-1]]
            r=.014-.0027*n
            strip('Door stay',[ring(t,h) for t,h in [(l,r),(l+length-.047,r),(l+length-.047,r-.0018),(l,r-.0018)]],
                  'alloy' if not n else 'chrome','fuselage',group,True)
            if n==count:
                rod('Stay end',q-v*.03,q-v*.01,.005,'alloy','fuselage',group)
                rod('Toe pin',q-Vector(XAX)*(.022*side),q+Vector(XAX)*(.009*side),.012,'alloy','fuselage',group)

def stairs():
    a,b,lo,hi=ENTRY
    k='entry'
    pivot=P(a,1.249,lo+.042)
    theta=rad(157)
    # Lowers on two sill fittings. The upper and lower steps fold late
    # in the stroke. The five intermediate treads are integral to the door.
    joint('stair_link',pivot,XAX,0,'cabin_doors','fuselage',motion=[(0,0),(.034,-.021),(.196,1),(1,1)])
    d.RIG['stair_link']['travel']=(0,.512,.004)
    joint(k,pivot,XAX,-theta,'cabin_doors','fuselage','stair_link',motion=[(0,0),(.196,0),(.994,1),(1,1)])
    stair_stays(k,pivot,theta)
    for s in (a+.093,b-.093):
        rod('Sill hinge',P(s-.029,1.249,lo+.042),P(s+.029,1.249,lo+.042),.015,'steel','fuselage','stair_link')
        rod('Stair beam',P(s,1.101,1.904),P(s,1.101,3.444),.032,'alloy','fuselage',k)
        rod('Sill link',P(s,1.249,lo+.042),P(s,1.101,1.904),.021,'steel','fuselage',k)
        for z in [1.978,2.44,2.989,3.351]:
            rod('Step backing',P(s,1.105,z),PZ(s,z,1,-.015),.022,'ice','fuselage',k)
    for s in (a+.193,b-.193):
        rod('Slide guide',P(s,.613,lo+.042),P(s,1.207,lo+.042),.029,'steel','fuselage')
        rod('Sill rod',P(s,.744,lo+.042),P(s,1.249,lo+.042),.018,'chrome','fuselage','stair_link')
    rod('Threshold pivot',P(a+.093,1.249,lo+.042),P(b-.093,1.249,lo+.042),.018,'steel','fuselage','stair_link')
    for i in range(7):
        z=3.47 if i==6 else 2.123+i*.242
        y=.906 if i==6 else 1.11
        origin=P(a,y,z)
        alpha=theta-pi/2
        link=k
        if i in (0,6):
            carrier=k
            if i==6:
                carrier='toe'
                joint(carrier,origin,XAX,0,'cabin_doors','fuselage',k,motion=[(0,0),(.755,0),(.987,1),(1,1)])
                d.RIG[carrier]['travel']=(0,0,.219)
                for s in [a+.138,b-.138]:
                    rod('Toe sleeve',P(s,y,3.083),P(s,y,3.427),.024,'alloy','fuselage',k)
                    for t in (3.102,3.407):
                        rod("Toe cleat",P(s,1.101,t),P(a+.093 if s<(a+b)/2 else b-.093,1.101,t),.016,"steel","fuselage",k)
                        p=s
                        rod('Toe strut',P(s,y,t),P(p,1.101,t),.014,'steel','fuselage',k)
                    rod('Toe slide',P(s,y,3.096),P(s,y,z),.015,'chrome','fuselage',carrier)
            link=f'step{i}'
            joint(link,origin,XAX,alpha,'cabin_doors','fuselage',carrier,motion=[(0,0),(.59,0),(.946,1),(1,1)])
            alpha=0
            rod('Moving step pin',P(a+.069,y,z),P(b-.069,y,z),.012,'steel','fuselage',carrier)
        def tread(x,dz,dy):
            return P(x,y+dy*cos(alpha)-dz*sin(alpha),z+dy*sin(alpha)+dz*cos(alpha))
        if i not in (0,6):
            strip('Riser',[[tread(x,zz,yy) for zz,yy in [(.081,.01),(.081,.23),(.094,.23),(.094,.01)]]
                           for x in (a+.16,b-.16)],'ice','fuselage',k,True,True)
            for s in [a+.168,b-.168]:
                rod('Tread lug',tread(s,-.061,0),P(a+.093 if s<(a+b)/2 else b-.093,1.101,z),.019,'steel','fuselage',k)
        for low,high,col in [(-.098,.083,'slate'),(.083,.108,'gold')]:
            strip('Step',[[tread(x,zz,yy) for zz,yy in [(low,-.014),(high,-.014),(high,.014),(low,.014)]]
                  for x in ((a+.17,b-.17) if i==6 else (a+.129,b-.129))],col,'fuselage',link,True,True)
    # Aft handrail runs on a parallel pair of rotating struts.
    s=b-.097
    for i,z in enumerate([2.581,3.414]):
        name='handpost'+str(i)
        y=.985
        motion=[(0,0),(.444,0),(.916,1),(1,1)]
        joint(name,P(s,y,z),XAX,theta-pi,'cabin_doors','fuselage',k,motion=motion)
        rod('Rail elbow',P(s+.01,y,z),P(s-.027,y,z),.016,'alloy','fuselage',k)
        rod('Rail support',P(s-.007,y,z),P(s-.007,1.108,z),.014,'alloy','fuselage',k)
        rod('Rail post',P(s,y,z),P(s,y,z-.67),.015,'chrome','fuselage',name)
        rod('Rail pin',P(s,y,z-.67),P(s+.036,y,z-.67),.011,'alloy','fuselage',name)
        if not i:
            joint('toprail',P(s,y,z-.67),XAX,pi-theta,'cabin_doors','fuselage',name,motion=motion)
            rod('Handrail',P(s+.036,y,z-.678),P(s+.036,y,z+.194),.017,'graphite','fuselage','toprail')

LABEL=dict(LABELS,slats=('前緣下偏與縫翼','Droop nose & slats','前縁ドループとスラット'),
    reverse=('格柵式反推','Cascade reversers','カスケード式逆噴射装置'),
    ailerons=('副翼','Ailerons','補助翼'),spoilers=('擾流板','Spoilers','スポイラー'),cabin_doors=('前登機梯','Forward airstair','前部タラップ扉'),
    crew_door=('後登機門','Rear entry','後部乗降扉'),service_door=('前後服務門','Galley doors','前後サービス扉'),
    cargo_fwd=('前行李艙','Forward hold','前方手荷物室'), cargo_aft=('後行李艙','Rear hold','後方手荷物室'),
    lower_hold=('後部側滑貨門','Aft sliding hatch','後部スライド扉'))

def interior(cabin=None):
    # 15 rows of five, offset aisle. Each group has its own seat rails.
    def pad(name,s,y,z,w,h,depth,tilt,m='ocean',pt='fuselage'):
        r=min(.046,h*.55,w*.55,depth*.65)
        def hoop(x,q):
            return [P(s+x+tilt*(v-z),y+u,v) for u,v in contour(-w+q,w-q,z-h+q,z+h-q,r-q,4)]
        strip(name,[hoop(x,q) for x,q in [(-depth,r*.72),(-depth*.85,0),(depth*.85,0),(depth,r*.72)]],m,pt,None,True,True)
    def seat(s,y,z,part='fuselage'):
        pad('Seat pan',s-.187,y,z+.423,.216,.053,.22,0,'slate',part)
        pad('Seat back',s,y,z+.726,.219,.348,.049,.126,'ocean',part)
        pad('Head cover',s+.04,y,z+1.115,.189,.091,.071,.125,'ice',part)
        rod('Mount',P(s-.239,y,z),P(s-.18,y,z+.392),.03,'steel',part)
    if cabin is None:
        short_cabin(seat,pad)
    else:
        cabin(seat,pad)
    # Spec 31-01 to 31-05, 15 degree pitch. KPI / MFI each side, KISS centre.
    def deck(n,a,b,y,v,z,h,m):box(n,a,b,y,v,z,h,m,None,'cockpit')
    deck('Deck',2.235,3.892,-.946,.946,1.941,1.975,'graphite')
    deck('Instrument hood',2.129,2.556,-.979,.979,2.564,2.594,'graphite')
    def panel(n,y,w,z,h,d1,d2,m):
        strip(n,[[P(2.481+.26795*(2.565-t)+x,q,t) for q,t in [(y-w,z-h),(y+w,z-h),(y+w,z+h),(y-w,z+h)]]
               for x in [d1,d2]],m,'cockpit',None,True,True)
    panel('Instrument panel',0,.94,2.4,.166,-.262,0,'slate')
    for i in range(-2,3):
        y=i*.271
        panel('Display',y,.123,2.426,.107,0,.017,'gasket')
        if abs(i)==2:
            panel('Attitude',y,.101,2.471,.042,.017,.02,'sky')
            panel('Horizon',y,.101,2.39,.039,.017,.02,'brass')
        else:
            for row in range(5):
                panel('Indicators',y-.02,.035+row*.009,2.486-row*.03,.004,.017,.019,'lamp' if row%2 else 'sky')
    deck('Centre pedestal',2.574,3.472,-.193,.193,1.976,2.31,'slate')
    deck('Overhead panel',2.501,3.422,-.318,.318,3.264,3.318,'graphite')
    for j,side in SIDES:
        y=j*.543
        rod('Yoke column',P(2.889,y,1.975),P(2.944,y,2.405),.029,'steel','cockpit')
        rail('Yoke',[P(2.944,y+v,2.408+q) for v,q in [(-.151,.077),(-.147,-.016),(-.13,-.068),(0,-.024),(.13,-.068),(.147,-.016),(.151,.077)]],.017,'graphite','cockpit')
        deck('Side console',2.744,3.767,j*.821,j*1.076,1.976,2.324,'slate')
        p=P(2.813,.048*j,2.31)
        q=p+Vector((.049,0,.147))
        rod('Throttle lever',p,q,.012,'steel','cockpit')
        rod('Throttle knob',q-Vector((0,.039,0)),q+Vector((0,.039,0)),.023,'graphite','cockpit')


def short_cabin(seat,pad):
    for j,side in SIDES:
        rows=2 if j==1 else 3
        for i in range(15):
            s=6.277+i*.782
            for n in range(rows):
                seat(s,j*(1.256-.466*n),FLOOR)
            for n in range(rows+1):
                y=j*(1.489-.466*n)
                pad('Arm rest',s-.189,y,2.429,.022,.026,.195,.086,'graphite')
            box('Seat rail',s-.275,s-.184,j*(1.456-.466*rows),j*1.354,2.146,2.175,'alloy')
        for i in range(8):
            u=5.883+i*1.464
            def rack(s):
                return [P(s,j*y,z) for y,z in [(.712,3.656),(.695,3.54),(.739,3.412),(.826,3.367),
                           (.966,3.347),(1.275,3.338),(1.216,3.464),(1.097,3.657)]]
            strip('Overhead bin',[rack(u),rack(u+1.455)],'ice','fuselage',None,True,True)
            rod('Bin handle',P(u+.627,j*.731,3.428),P(u+.825,j*.731,3.428),.012,'control','fuselage')
        seat(3.474,j*.543,1.975,'cockpit')
    def floor(s,z):
        return min(1.436,abs(PZ(s,z,1).y)-.089,1.43-.023*ease01((s-12)/.4))
    strip('Cabin floor',[[P(s,j*floor(s,z),z) for z,j in [(FLOOR,1),(FLOOR,-1),(1.754,-1),(1.754,1)]]
            for s in span(FORE,21.716,129)],'dusk','fuselage',None,True,True)
    box('Aisle',4.074,19.965,-.127,.561,FLOOR,FLOOR+.006,'slate')
    # Follow the inward taper of the after cabin, especially at the floor.
    for a,b,kind in [(3.893,3.951,'Flight deck bulkhead'),(20.033,20.086,'Aft divider'),(21.688,21.719,'Hold wall')]:
        strip(kind,[[PZ(s,z,j,-.058) for j in (1,-1) for z in span(FLOOR,3.661,36)[::j]] for s in [a,b]],'ice','fuselage',None,True,True)
    box('Flight deck door',3.875,3.963,-.319,.319,FLOOR,3.562,'slate')
    box('Galley',18.154,18.843,-1.015,-.208,FLOOR,3.54,'alloy')
    for a in [18.213,18.546]:
        box('Trolley',a,a+.285,-.208,-.181,1.799,2.656,'steel')
        rod('Grab bar',P(a+.041,-.17,2.558),P(a+.24,-.17,2.558),.012,'control','fuselage')
    box('Luggage floor',20.146,21.633,-.777,.803,FLOOR,1.843,'slate')
    for s in span(20.241,21.481,6):
        rod('Roller',P(s,-.753,1.851),P(s,.761,1.851),.009,'chrome','fuselage')

def deck_glass():
    gl=c.material('Deck glass',(.008,.04,.067),.21)
    d.M['deckglass']=gl
    gl.diffuse_color[3]=.7
    gl.node_tree.nodes.get('Principled BSDF').inputs['Alpha'].default_value=.7

def body():
    deck_glass()
    doors()
    interior()
    for j,_ in SIDES:
        nose(j)
        lower(j)
        barrel(j)
        aft(j)

def build():
    setup('--stage' in sys.argv)
    g.gear()
    body()
    w.tail()
    for j,t in SIDES:
        w.spar(j,t)
        w.leading(j,t)
        w.spoilers(j,t)
        w.flaps(j,t)
    engine.install()
    anchors=dict(cockpit=P(2.56,0,3.66),windshield=P(2.005,.619,2.897),fuselage=P(7.243,1.671,2.55),gear=P(MAIN,TRACK,.651),
                 wing=w.skin(1,6.045,.324,1),wingtip=w.pt(1,14.273,.451),engine=P(7.633,5.14,2.47),
                 hstab=P(26.884,2.406,8.134),vstab=P(24.583,.249,6.075))
    finish(anchors,LABEL)

if __name__=='__main__':build()
