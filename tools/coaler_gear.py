"""An-72 production transport undercarriage, reconstructed in metres.
X toward the nose, s aft of nose, Y to port, Z up. The An-74-200 ground
dimensions guide the geometry. Links and timing are visual estimates.
See models/blender/README.md for photographic sources and limitations.
"""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from airframe_parts import *
from build_an8 import rail, SIDES, XAX, YAX, ZAX, LABELS
from transport_parts import animate
from fleet44 import TYPES

L,B,H=TYPES['an72'].size
NOSE=3.80
MAIN=NOSE+8.12
TRACK=2.075
PITCH=1.38
M0=MAIN-PITCH-.208
M1=MAIN+PITCH
MY,MZ=1.796,1.120
KY,KZ=.449,.594
SY,SZ=1.568,1.395
R=SZ-KZ
N0,N1=NOSE-.355,NOSE+1.296
NW=.463
NZ=1.198
NP=NOSE-.048
FLOOR=1.172
QA=Path(__file__).resolve().parents[1]/'models_src/qa317/coaler'
def X(s):return L*.5-s
def P(s,y,z):return Vector((X(s),y,z))
def phase(a,b):
    return [(i/60,t*t*(3-2*t)) for i in range(a,b+1) for t in ((i-a)/(b-a),)]
def sample(schedule,time):
    for (t,a),(u,b) in zip(schedule,schedule[1:]):
        if time<=u:return a+(b-a)*max(0,(time-t)/(u-t))
    return schedule[-1][1]
def back(a,b):return [(t,1-v) for t,v in phase(a,b)]
def smooth(a,b):return [(0,0),*phase(a,b),(1,1)]
def pair(a,b,c0,e):
    return [*([(0,0)] if a else []),*phase(a,b),*back(c0,e),*([(1,0)] if e!=60 else [])]

# Compress the trailing arm before the trunnions start to turn. Release it
# inside the bay, then close the weight-bearing keel doors beneath the wheels.
FOLD=smooth(12,49)
FLEX=pair(2,13,39,49)
GATES=pair(0,10,50,60)
ARC=[(0,1),*back(49,60)]
DRAW=rad(29.5)
ROLL=rad(71)
CHOKE=rad(15.6)
AFT=rad(90)
def pin(name,p,q,r,mat='steel',key=None,n=16):
    return rod(name,p,q,r,mat,'gear',key,n)

def boss(name,p,axis,size,w,mat='steel',key=None):
    v=Vector(axis)*w*.5
    pin(name,p-v,p+v,size,mat,key,24)

def panel(name,fn,a,b,t0,t1,mat,key,n=16,depth=.014):
    # Surface positions on the outside, return lips and a recessed inner skin.
    us=span(a,b,4)
    vs=span(t0,t1,n)
    for h,m,suffix in [(0,mat,''),(depth,'liner',' inner')]:
        strip(name+suffix,[[fn(u,t,h) for t in vs] for u in us],m,'gear',key)
    for s in (a,b):
        strip(name+' rib',[[fn(s,t,h) for h in (0,depth)] for t in vs],mat,'gear',key)
    for t in (t0,t1):
        strip(name+' lip',[[fn(u,t,h) for h in (0,depth)] for u in us],mat,'gear',key)

def rolling(p,key,front=False,sign=0,dimensions=None):
    """Four rain grooves, shoulder, beads, rim well, outer cover and nuts."""
    r,w=dimensions or ((.360,.310) if front else (.525,.400))
    side=[(.47,.423),(.56,.468),(.69,.5),(.778,.496),(.853,.47),(.927,.42),(.973,.366),(.993,.302)]
    profile=[(u,-v) for u,v in side]
    for v in (-.232,-.077,.077,.232):
        profile.extend([(1,v-.019),(.981,v-.012),(.981,v+.012),(1,v+.019)])
    profile+=side[::-1]+[profile[0]]
    def lathe(name,rows,mat):
        strip(name,[[p+Vector((r*u*cos(t),w*v,r*u*sin(t))) for t in span(0,tau,64)[:-1]]
                 for u,v in rows],mat,'gear',key,True)
    lathe('Nose tyre' if front else 'Main tyre',profile,'rubber')
    for j in [-1,1]:
        for f in (.62,.648,.818):
            lathe('Sidewall bead',[(f-.009,j*.49),(f,j*.503),(f+.006,j*.489)],'graphite')
    boss('Hub',p,YAX,r*.468,w*.797,'alloy',key)
    def face(u,t,f):return p+Vector((r*u*cos(t),sign*w*f,r*u*sin(t)))
    lathe('Rim',[(u,sign*v) for u,v in ((.47,-.474),(.494,-.474),(.494,.464),(.473,.485),
          (.437,.485),(.423,.416),(.28,.412),(.234,.466),(.162,.466),(.161,.39))],'control')
    boss('Hub recess',face(0,0,.421),YAX,.412*r,.011,'steel',key)
    boss('Hub cap',face(0,0,.467),YAX,.198*r,.024,'control',key)
    boss('Centre nut',face(0,0,.495),YAX,.132*r,.02,'dusk',key)
    if front:
        for a in span(0,tau,6)[:-1]:
            # Curved vents, inset into the ivory wheel face.
            for m,h,w0 in [('gasket',.442,.056),('steel',.451,.041)]:
                strip('Arcuate vent',[[face(.326+u*w0,t,h) for u in (-1,1)]
                      for t in span(a-.394,a+.394,10)],m,'gear',key)
            boss('Nut',face(.168,a,.507),YAX,.016*r,.009,'chrome',key)
    else:
        for t in span(0,tau,16)[:-1]:
            boss('Recess',face(.398,t,.441),YAX,.021*r,.007,'dusk',key)
            boss('Stud',face(.395,t,.446),YAX,.012*r,.007,'chrome',key)
        for t in span(0,tau,8)[:-1]:
            boss('Nut',face(.168,t,.492),YAX,.015*r,.009,'dusk',key)

def cylinder(tag,ch,axis,base,end,schedule,rad0=.022,barrel=.58):
    """Solved cylinder + sliding ram. The second eye follows the other
    attachment in the plane normal to the hinge, even between keyframes."""
    u=Vector(axis).normalized()
    initial=end(0)-base
    span0=initial.length
    direction=initial.normalized()
    rot=[]
    lengths=[]
    for t,f in schedule:
        v=end(f)-base
        assert abs(u.dot(v))<1e-5,tag
        rot.append((t,math.atan2(u.dot(initial.cross(v)),initial.dot(v))))
        lengths.append((t,v.length-span0))
    key='jack_'+tag
    ram='rod_'+tag
    joint(key,base,axis,1,ch,'gear',motion=rot)
    joint(ram,base,axis,0,ch,'gear',key,motion=lengths)
    d.RIG[ram]['travel']=tuple(direction)
    def q(l):return base+direction*l
    length=barrel*min(x+span0 for _,x in lengths)
    reach=max(x+span0 for _,x in lengths)-length+.022
    assert reach<min(x+span0 for _,x in lengths), (tag,reach)
    pin('Hydraulic barrel',q(.027),q(length),rad0,'steel',key)
    for delta in (.05,length-.02):
        pin('Jack gland',q(delta-.009),q(delta+.009),rad0*1.21,'alloy',key)
    boss('Jack eye',base,axis,.031,.06,'steel',key)
    pin('Chrome shaft',q(span0-reach),q(span0),rad0*.63,'chrome',ram)
    boss('Rod end',q(span0),axis,.028,.052,'steel',ram)

def stay(tag,j,s,a):
    # Folding stay on the forward face of each leg. Solve the elbow as
    # the intersection of two equal-radius circles in the bay end plane.
    pv=P(s-.691,j*MY,MZ)
    lug=Vector((MY,MZ-.165))
    foot=Vector((1.428,1.326))
    axis=(j,0,0)
    def pos(v):return P(s-.691,j*v.x,v.y)
    def solve(f):
        pt=Vector((MY-.165*sin(pi/2*f),MZ-.165*cos(pi/2*f)))
        side=pt-foot
        return .5*(pt+foot)+Vector((-side.y,side.x))*(.2665**2/side.length_squared-.25)**.5,pt
    kn=solve(0)[0]
    pin('Stay bracket',pos(foot),pos(foot)+Vector((0,0,.305)),.032)
    pin('Knee lug',P(s-.55,j*MY,MZ-.121),pos(lug),.026,'steel','gear_'+tag)
    for i,base in enumerate((foot,lug)):
        path=[]
        for t,f in FOLD:
            knee,end=solve(f)
            u=kn-base
            v=knee-(end if i else base)
            path.append((t,math.atan2(u.x*v.y-u.y*v.x,u.dot(v))+(pi/2*f if i else 0)))
        key='stay_'+tag+str(i)
        joint(key,pos(base),axis,1,'gear','gear','gear_'+tag if i else None,motion=path)
        pin('Lock strut',pos(base),pos(kn),.023,'alloy',key)
        boss('Stay eye',pos(base),XAX,.036,.056,'steel',key)
        if not i:
            boss('Knee',pos(kn),XAX,.034,.062,'chrome',key)
            pin('Lock spring',pos(foot.lerp(kn,.21))+Vector((.026,0,0)),
                pos(foot.lerp(kn,.76))+Vector((.026,0,0)),.012,'gold',key)

def main_leg(tag,j,s):
    g='gear_'+tag
    low='link_'+tag
    wheel='wheel_'+tag
    a=P(s-.55,j*MY,MZ)
    b=P(s-.545,j*MY,.912)
    w=P(s,j*TRACK,.525)
    axis=(j,0,0)
    joint(g,a,axis,-pi/2,'gear','gear',motion=FOLD)
    joint(low,b,YAX,CHOKE,'gear','gear',g,motion=FLEX)
    joint(wheel,w,YAX,tau,'wheels','gear',low)
    boss('Main trunnion',a,XAX,.048,.18)
    for r in (-1,1):
        p=a+Vector((r*.074,0,0))
        pin('Trunnion bracket',p,p+Vector((0,0,.457)),.028)
    boss('Pivot sleeve',a,XAX,.074,.124,'steel',g)
    def leg(u):return a.lerp(b,u)
    for u,v,r,m in [(0,.426,.061,'control'),(.074,.114,.07,'steel'),
                (.402,.456,.069,'steel'),(.445,.81,.047,'chrome'),(.74,1,.059,'steel')]:
        pin('Main upright',leg(u),leg(v),r,m,g,28)
    boss('Bottom swivel',b,YAX,.057,.131,'steel',g)
    # Oleo, crank and main hydraulic actuator on different planes.
    start=P(s-.125,j*MY,MZ-.006)
    pivot=P(s-.278,j*MY,.82)
    rail("Oleo mount",[leg(.478),P(s-.374,j*(MY-.084),MZ-.045),P(s-.16,j*(MY-.086),MZ-.018),start],.029,"alloy","gear",g)
    def strut(f):
        return b+Matrix.Rotation(CHOKE*f,3,'Y')@(pivot-b)
    # In the rotating leg frame, the shock only follows trailing arm angle.
    cylinder('oil'+tag,'gear',YAX,start,strut,FLEX,.034,.659)
    k='jack_oil'+tag
    d.RIG[k]['parent']=g
    d.RIG[k]['object'].parent=d.RIG[g]['object']
    d.RIG[k]['object'].matrix_parent_inverse=d.RIG[g]['object'].matrix_world.inverted()
    foot=P(s-.777,j*1.402,1.294)
    post=P(s-.777,j*1.999,MZ-.126)
    pin('Actuator bracket',foot,foot+Vector((0,0,.303)),.025)
    rail('Crank',[leg(.44),P(s-.593,j*1.99,MZ-.125),post],.029,'steel','gear',g)
    def drive(f):return a+Matrix.Rotation(-j*f*pi/2,3,'X')@(post-a)
    cylinder('fold'+tag,'gear',axis,foot,drive,FOLD,.024,.85)
    stay(tag,j,s,a)
    ankle=P(s,j*MY,.525)
    rail('Swing arm',[b,b.lerp(ankle,.2)+Vector((0,0,-.011)),ankle],.049,'steel','gear',low)
    pin('Shock lug',pivot,P(s-.278,j*MY,.72),.037,'steel',low)
    for u in (b,pivot,ankle):
        boss('Trailing eye',u,YAX,.058,.12,'steel',low)
    pin('Stub axle',ankle,w,.052,'steel',low)
    boss('Brake drum',w-Vector((0,j*.229,0)),YAX,.166,.089,'dusk',low)
    for v in (0,.018,.036):
        boss('Disc',w-Vector((0,j*(.218+v),0)),YAX,.171,.008,'steel',low)
    for sign in (-1,1):
        boss('Caliper',w+Vector((.136*sign,-j*.232,0)),YAX,.034,.078,'alloy',low)
    rail('Brake pipe',[b+Vector((0,-j*.043,0)),b+Vector((-.11,-j*.051,-.129)),
         ankle+Vector((.172,-j*.027,.079)),ankle+Vector((.143,j*.024,-.04))],.008,'gasket','gear',low)
    rolling(w,wheel,False,j)

def keel(j,s,y,h=0):
    return P(s,j*y,KZ+h)

def arch(j,s,t,h=0):
    return P(s,j*(SY+(R-h)*sin(t)),SZ-(R-h)*cos(t))

def arch_top(j,s):
    return [arch(j,s,t,-.016) for t in span(pi/2,pi/2+ROLL+.035,28)]

def capsule(j,s):
    return ([keel(j,s,KY),keel(j,s,SY)]+[arch(j,s,t) for t in span(0,pi/2,32)[1:]]
        +[*arch_top(j,s),P(s,j*1.43,2.228),P(s,j*1.43,1.574),P(s,j*1.056,1.15),P(s,j*KY,1.15)])

def bay(j,side,skin='control'):
    out=lambda s,t,h:arch(j,s,t,h)
    body=lambda s,y,h:keel(j,s,y,h)
    a,b=M0,M1
    key='keel_'+side
    joint(key,body(a,KY,0),XAX,-j*DRAW,'gear','gear',motion=GATES)
    panel('Keel door',body,a+.002,b-.002,KY+.001,SY-.0008,skin,key,8)
    for i in [a+.102,MAIN-.037,b-.109]:
        pin('Sill stiffener',body(i,KY+.038,.019),body(i,SY-.037,.019),.008,'alloy',key)
        boss('Sill bearing',body(i,KY,.014),XAX,.021,.072,'steel',key)
    for idx,s in enumerate((a+.048,b-.055)):
        anchor=P(s,j*1.063,1.067)
        base=body(s,KY,0)
        point=body(s,.97,.047)
        def end(f):return base+Matrix.Rotation(-j*DRAW*f,3,'X')@(point-base)
        pin('Gate bracket',anchor,P(s,j*1.063,1.163),.019)
        pin('Gate lug',point,body(s,.97,.01),.02,'steel',key)
        cylinder('gate'+side+str(idx),'gear',XAX,anchor,end,GATES,.017,.903)
    # Two scalloped covers ride around the outboard radius, leaving
    # room for each leg and the internal load-bearing door to move.
    cuts=[a,MAIN-.636,MAIN-.246,MAIN+.748,b]
    for i,(sa,sb) in enumerate(zip(cuts,cuts[1:])):
        key='hood_'+side+str(i)
        seq=ARC if not i%2 else [(t,.866+.134*u) for t,u in phase(0,10)]+back(49,60)
        joint(key,P(sa,j*SY,SZ),XAX,j*ROLL,'gear','gear',motion=seq)
        panel('Outer hood',out,sa+.001,sb-.001,.001,pi/2,skin,key,32)
        if i:
            strip('Joggle',[[out(s,t,.018) for t in span(.004,pi/2,32)]
                  for s in (sa-.008,sa+.009)],'liner','gear',key)
    for i in range(2):
        main_leg(side+str(i),j,MAIN+PITCH*(i-.5))
    for s in [a,b]:
        wall=capsule(j,s)
        mesh('Bay frame',wall,[tuple(range(len(wall)))],'liner','gear',smooth=False)
    for i in range(-4,0):
        strip('Well ceiling',[[capsule(j,s)[i],capsule(j,s)[i+1] if i!=-1 else capsule(j,s)[0]]
            for s in (a,b)],'liner','gear')
    # Flare the fixed return outward. A lip turned down to radius R
    # nicks all four moving leaves as their edges pass the joint.
    # The recessed seal below bridges the sliding clearance.
    strip('Bay arch',[[arch(j,s,pi/2-.004,-.012)]+arch_top(j,s)+[P(s,j*1.43,2.228)]
          for s in (a,b)],skin,'gear')
    strip('Seal strip',[[arch(j,s,t,.025) for t in span(pi/2-.07,pi/2+.087,7)] for s in [a,b]],'liner','gear')


def chin(s,y,h=0):
    return P(s,y,.798+.325*y*y+h)

def nose(skin='control'):
    a=P(NP,0,NZ)
    b=P(NOSE,0,.36)
    g='gear_N'
    steer='steer_N'
    wheel='wheel_N'
    joint(g,a,YAX,AFT,'gear','gear',motion=FOLD)
    joint(steer,P(NP,0,.684),ZAX,rad(42),'steer','gear',g)
    joint(wheel,b,YAX,tau,'wheels','gear',steer)
    boss('Front bearing',a,YAX,.056,.452)
    boss('Trunnion drum',a,YAX,.072,.133,'steel',g)
    for j,t in SIDES:
        pin('Chin bracket',a+Vector((0,j*.178,0)),P(NP,j*.178,1.693),.041)
        p=b+Vector((0,.217*j,0))
        rolling(p,wheel,True,j)
    def z(h):return P(NP,0,h)
    pin('Front upright',a,z(.849),.071,'control',g)
    pin('Boot',z(.882),z(.831),.081,'steel',g)
    pin('Chrome tube',z(.831),z(.672),.046,'chrome',g)
    pin('Swivel',z(.693),z(.581),.055,'steel',steer)
    # Tapered central fork and forward torque links.
    rail('Fork',[z(.601),P(NP+.022,0,.435),b],.047,'steel','gear',steer)
    boss('Axle',b,YAX,.048,.48,'steel',steer)
    for j,t in SIDES:
        u=Vector((0,j*.034,0))
        rail('Scissors',[z(.68)+u,P(NP+.181,0,.54)+u,P(NP+.041,0,.409)+u],
             .016,'alloy','gear',steer)
    pin('Scissor pin',P(NP+.181,-.046,.54),P(NP+.181,.046,.54),.031,'steel',steer)
    # Rear-facing bell crank carries the eye out of the fork sweep.
    high=P(NP+.168,.105,1.598)
    tip=P(NP+.076,.105,NZ-.091)
    pin('Ram clevis',high,P(NP+.168,.105,1.693),.022)
    pin('Front crank',z(NZ-.149),tip,.024,'steel',g)
    cylinder('nose','gear',YAX,high,lambda f:a+Matrix.Rotation(AFT*f,3,'Y')@(tip-a),FOLD,.02,.86)
    # Split closing doors, the small curtains around the trunnion only
    # close after the aft-retracting pair has cleared them.
    for j,t in SIDES:
        def surf(s,v,h=0):return chin(s,j*v,h)
        for i,(u,v,schedule) in enumerate([(N0,NP-.11,GATES),(NP-.11,NP+.114,ARC),(NP+.114,NOSE+.377,GATES),(NOSE+.377,N1,pair(9,15,50,60))]):
            key='cover_N'+t+str(i)
            w=.122 if i==1 else NW
            if i==1:
                strip('Inner sill',[[surf(x,y,-.003) for y in (w-.007,w+.014)] for x in (u-.009,v+.009)],'gasket','gear')
                panel('Trunnion fairing',surf,u+.001,v-.001,w+.010,NW,skin,None,10)
            # Cammed hinge clears the curved centre seam before folding
            # inwards. The aft leaves open outwards under the stowed pair.
            hinge=None
            if i!=3:
                hinge='cam_'+key
                drift=[(t,sin(pi*q)**.58) for t,q in schedule]
                joint(hinge,surf(u,w,.015),XAX,0,'gear','gear',motion=drift)
                d.RIG[hinge]['travel']=(0,j*(.019 if i!=1 else .005),0)
                pin('Hinge spindle',surf(u+.017,w,.015),surf(v-.017,w,.015),.004,'steel',hinge)
            joint(key,surf(u,w,.015 if i!=3 else 0),XAX,j*rad(92 if i==3 else -93.5),'gear','gear',hinge,motion=schedule)
            panel('Nose door',surf,u+.0015,v-.0015,.0003,w-.0008,skin,key,10)
            for ss in (u+.033,v-.033):
                pin('Door stiffener',surf(ss,.04,.022),surf(ss,w-.095 if i!=1 else w-.055,.019),.009,'alloy',key)
        strip('Chin shoulder',[[surf(s,NW-.001,-.0014),surf(s,NW+.022,-.009),surf(s,NW+.032)] for s in (N0,NOSE+.377)],skin,'gear')
        strip('Aft shoulder',[[surf(s,NW+.0005),surf(s,NW+.032)] for s in (NOSE+.377,N1)],skin,'gear')
        strip('Front wall',[[surf(s,NW+.032),P(s,j*(NW+.032),1.692)] for s in (N0,N1)],'liner','gear')
    for s in (N0,N1):
        sec=[chin(s,y) for y in span(-NW-.032,NW+.032,22)]+[P(s,NW+.032,1.692),P(s,-NW-.032,1.692)]
        mesh('Front wall',sec,[tuple(range(len(sec)))],'liner','gear',smooth=False)
    strip('Front roof',[[P(s,y,1.692) for y in (-NW-.032,NW+.032)] for s in (N0,N1)],'liner','gear')

# Distinct fore landing-light cheek and tapering APU fairing. The flat
# bottom is built with an actual opening for the telescopic tail prop.
FORE,AFT_END=8.01,17.87
S0,S1=14.04,14.945
J0,J1=1.257,1.495
JACK=14.203
JY=1.381
JZ=.934
JLEN=.577
EXT=JZ-JLEN-.027

def breadth(s):
    if s<M0:
        u=(M0-s)/(M0-FORE)
        return max(0,1-u*u)**.48
    u=max(0,(s-M1)/(AFT_END-M1))
    return max(0,1-u*u)**.927

def shape(v,s,j):
    # Close at two different stations along the pressure shell, avoiding
    # a near-zero last ring/cap at the tips.
    rho=breadth(s)
    y=1.124+(abs(v.y)-1.124)*rho
    if s<M0:
        # The front tip disappears into the pressure shell, but must stop
        # outside the side lining and the cargo floor all the way down.
        u=min(1,rho/.67)
        y+=.226*(1-u**3)**2+.109*sin(pi*u)**2
    if s>S1:
        # Roll the inboard edge into the loading sill. The APU and lamp
        # recesses use this same mapping so the aperture lips stay sewn.
        k=min(1,(s-S1)/1.135)
        u=k*k*(3-2*k)
        # At the tip all points meet on the same cheek, outboard of the ramp.
        a=1.124+(KY-1.124)*rho
        target=1.347-.112*rho
        y+=u*(target+(y-a)*(.35+.35*rho)-y)
    return P(s,j*y,1.524+(v.z-1.524)*rho)

def jfloor(s,y,h=0):
    return P(s,y,1.524+(KZ-1.524)*breadth(s)+h)

def pod_skin(j,lo,hi,ss,section,skin):
    """Real apertures in the cheek loft. Build the lips and recesses on
    the same parametric section; a flat decal cannot carry the silhouette."""
    lamp=lo<M0
    apu=not lamp and j<0
    pos,arc,dx,dh=(8.947,1.307,.116,.176) if lamp else (16.363,2.012,.23,.35)
    def fn(s,a,h=0):
        off=.016 if a>pi/2 else 0
        return shape(arch(j,s,a,(-h)/breadth(s)-off),s,j)
    def contour(name,x,y,w,h,mat='slate',roundness=.26):
        def sup(k):return math.copysign(abs(k)**roundness,k)
        vs=[(w*sup(cos(t)),h*sup(sin(t))) for t in span(0,tau,54)[:-1]]
        strip(name,[[fn(x+u*r,y+v*r,.0032) for u,v in vs] for r in (1,1-.003/min(w,h))],
            mat,'gear',closed=True)
    def dot(x,y,r,m):
        pin('Flush fastener',fn(x,y,.002),fn(x,y,.005),r,m,None,12)
    if lamp or apu:
        a,b=pos-dx*1.16,pos+dx*1.16
        ss=sorted(set([s for s in ss if s<a or s>b]+span(a,b,14)))
        # Leave the quarter-circle tangency at a common row index.
        # The APU intake straddles a step in the outer radius, so place
        # it above the circumferential seam.
        t0,t1=arc-1.16*dh,arc+1.16*dh
        def row(s):
            ps=section(s)
            if lamp:
                lower=[fn(s,t) for t in span(0,t0,23)]
                upper=[fn(s,t) for t in span(t1,pi/2,3)]+ps[33:]
            else:
                lower=ps[:33]+[fn(s,t) for t in span(pi/2+.00001,t0,5)]
                upper=[fn(s,t) for t in span(t1,pi/2+ROLL+.035,17)]+ps[-1:]
            return lower,upper
        for k in (0,1):
            strip('Pod cheek',[row(s)[k] for s in ss],skin,'gear')
        for end in ([s for s in ss if s<=a],[s for s in ss if s>=b]):
            strip('Pod cheek',[[fn(s,t) for t in span(t0,t1,14)] for s in end],skin,'gear')
        sides=56
        def ring(r,h,square=False):
            out=[]
            for n in range(sides):
                u=(n+7)%56
                c=u%14/7-1
                x,y=[(1,c),(-c,1),(-1,-c),(c,-1)][u//14]
                if not square:
                    f=math.hypot(x,y)
                    x,y=x/f,y/f
                out.append(fn(pos+r*dx*x,arc+r*dh*y,h))
            return out
        strip('Light bezel' if lamp else 'APU lip',
              [ring(1.16,0,True),ring(1.075,.002),ring(1,.008),ring(.95,.008),ring(.91,.002)],
              skin,'gear',closed=True)
        if lamp:
            strip('Lamp reflector',[ring(.915,.002),ring(.89,-.01),ring(.875,-.061),ring(.681,-.105),ring(.36,-.125)],
                  'chrome','gear',closed=True)
            strip('Lens rim',[ring(.918,.002),ring(.832,.005)],'gasket','gear',closed=True)
            strip('Lamp rim',[ring(.835,-.002),ring(.75,-.027),ring(.72,-.038)],'dusk','gear',closed=True)
            for index in range(14):
                strip('Lamp facet',[ring(k,h)[4*index:4*index+4]+[ring(k,h)[(4*index+4)%56]]
                    for k,h in ((.737,-.037),(.603,-.047),(.397,-.060),(.193,-.066))],
                    ['chrome','alloy','steel','control','slate'][index%5],'gear')
            oval('Bulb',fn(pos,arc,-.046),(.027,.039,.024),'lamp','gear')
            pin('Bulb shade',fn(pos,arc,-.008),fn(pos,arc,-.005),.016,'steel')
            for t in span(0,tau,9)[:-1]:dot(pos+dx*1.063*cos(t),arc+dh*1.063*sin(t),.005,'steel')
            contour('Lamp surround',pos,arc,.151,.226,roundness=.87)
            contour('Wiring access',9.442,1.257,.234,.23)
            contour('Flush cover',9.936,1.112,.124,.163,roundness=1)
            for x in (9.256,9.632):
                for z in (1.118,1.391):dot(x,z,.012,'dusk')
            for x in (9.712,9.787):
                rail('Cooling slit',[fn(x,v,.003) for v in span(.912,1.029,6)],.007,'ink','gear')
        else:
            strip('APU intake throat',[ring(.918,.002),ring(.89,-.028),ring(.774,-.146),
                  ring(.67,-.265),ring(.01,-.31)],'graphite','gear',closed=True)
            strip('Inlet ring',[ring(.9,-.018),ring(.85,-.055)],'steel','gear',closed=True)
            contour('Intake panel',pos,arc,.313,.47)
            contour('Service hatch',15.536,2.11,.286,.213)
    else:strip('Pod cheek',[section(s) for s in ss],skin,'gear')
    if apu:
        for a,b in [(13.744,1.877),(14.194,1.846),(14.554,1.19),(15.217,1.266)]:
            contour('APU panel',a,b,.135,.159,roundness=.95)
        for base in (13.535,14.949):
            for i in range(6):
                t=1.79+i*.047
                rail('APU louvre',[fn(s,t,.004) for s in span(base-.089,base+.089,4)],.009,'gasket','gear')
                rail('Louvre blade',[fn(s,t+.014,.005) for s in span(base-.091,base+.088,4)],.007,'alloy','gear')
        for i in range(6):
            u=14.061+.04*i
            rail('Louvre',[fn(u+.019*(t-1.02),t,.005) for t in span(.982,1.073,7)],.007,'dusk','gear')
    if not lamp:
        for s in (13.945,15.861):
            rail('Cowl seam',[fn(s,t,.002) for t in span(.13,pi/2-.001,28)],.003,'steel','gear')
            rail('Cowl seam',[fn(s,t,.002) for t in span(pi/2+.001,2.58,21)],.003,'steel','gear')

def endcaps(j,tag,skin):
    for lo,hi in [(FORE+.002,M0),(M1,AFT_END-.003)]:
        ss=sorted(set([lo+(hi-lo)*(.5-.5*cos(t)) for t in span(0,pi,56)] +
                      ([S0,S1] if lo==M1 else [])))
        def section(s):
            rim=capsule(j,s)
            return [shape(v,s,j) for v in rim[1:34]]+[
                shape(v,s,j) for v in arch_top(j,s)]+[shape(P(s,j*1.43,2.228),s,j)]
        # Lower and upper skins meet a little step over the sliding leaves.
        pod_skin(j,lo,hi,ss,section,skin)
        for s in [ss[0],ss[-1]]:
            if s in (M0,M1):continue
            ring=section(s)
            mesh('Pod tip',ring,[tuple(range(len(ring)))],skin,'gear',smooth=False)
        def q(s,x):return shape(keel(j,s,x),s,j)
        def span_floor(seq):
            strip('Pod belly',[[q(s,KY),q(s,SY)] for s in seq],skin,'gear')
        if lo==M1:
            span_floor([s for s in ss if s<=S0])
            span_floor([s for s in ss if s>=S1])
            def closure(s):
                bottom,top=q(s,KY),section(s)[-1]
                # Turn the skin up along the outboard face of the sill,
                # instead of drawing a diagonal through the cabin.
                t=max(0,min(1,(s-15.729)/.337))
                t=t*t*(3-2*t)
                elbow=P(s,j*1.304,1.096).lerp(bottom.lerp(top,.394),t)
                return [bottom,elbow,top]
            strip('Pod return',[closure(s) for s in ss if s>=S1],skin,'gear')
            run=[s for s in ss if S0<=s<=S1]
            strip('Prop surround',[[q(s,KY),jfloor(s,j*J0)] for s in run],skin,'gear')
            strip('Prop surround',[[jfloor(s,j*J1),q(s,SY)] for s in run],skin,'gear')
        else:span_floor(ss)

def equivalent(path):
    return [(-t,v) for t,v in reversed(path) if t>0]+path

def jack(j,side,skin):
    """Tail prop in the pod heel. Deploy and telescope in two steps.
    Ground support shown with either the hinged or sliding ramp position.
    """
    channel='cargo_aft'
    a=P(JACK,j*JY,JZ)
    outer='prop_'+side
    piston='foot_'+side
    lid='tailgate_'+side
    def q(s,y,h=0):return jfloor(s,j*y,h)
    def m(lo,hi):
        return equivalent(smooth(lo,hi))
    axis=q(S1,J0)-q(S0,J0)
    joint(lid,q(S0,J0,-.011),axis,j*rad(91),channel,'gear',motion=m(1,12))
    panel('Prop door',q,S0+.004,S1-.004,J0+.004,J1-.004,skin,lid,6,.011)
    for s in (S0,S1):
        strip('Prop well',[[q(s,y),P(s,j*y,1.147)] for y in (J0,J1)],'liner','gear')
    for y in (J0,J1):
        strip('Prop well',[[q(s,y),P(s,j*y,1.147)] for s in span(S0,S1,14)],'liner','gear')
    strip('Prop roof',[[P(s,j*y,1.147) for s in (S0,S1)] for y in (J0,J1)],'liner','gear')
    boss('Jack mount',a,YAX,.027,.28)
    joint(outer,a,YAX,-pi/2,channel,'gear',motion=m(13,31))
    joint(piston,a,YAX,0,channel,'gear',outer,motion=m(32,45))
    d.RIG[piston]['travel']=(-EXT,0,0)
    def pt(u):return a-Vector((u,0,0))
    boss('Prop swivel',a,YAX,.054,.105,'steel',outer)
    pin('Prop housing',pt(0),pt(.456),.043,'control',outer,24)
    for t in (.076,.38,.444):
        pin('Prop ring',pt(t-.014),pt(t+.014),.049,'steel',outer,24)
    pin('Prop rod',pt(.082),pt(JLEN),.029,'chrome',piston,24)
    pin('Pad neck',pt(JLEN-.042),pt(JLEN),.042,'steel',piston)
    pin('Foot pad',pt(JLEN),pt(JLEN+.018),.087,'dusk',piston,32)
    pin('Tread',pt(JLEN+.018),pt(JLEN+.024),.083,'rubber',piston,32)

def geometry(skin='control'):
    d.X=X
    c.SCALE=12/L
    d.M['liner']=c.material('liner',(.234,.296,.186),.19)
    nose(skin)
    for j,t in SIDES:
        bay(j,t,skin)
        endcaps(j,t,skin)
        jack(j,t,skin)

def fixture():
    from build_an70 import configure
    configure()
    d.ROOT=QA
    (d.ROOT/'models/blender').mkdir(exist_ok=True,parents=True)
    geometry()
    for ob in d.OBJECTS:ob['modelLabel']=True
    prepare_skin()
    ctrls=[(k,tr(*LABELS[k]),-1 if k in ('steer','cargo_aft') else 0) for k in ('gear','wheels','steer','cargo_aft')]
    d.export_model('an72','an72','An-72 gear study',ctrls,dict(gear=P(MAIN,TRACK,.61)),animate)

if __name__=='__main__':fixture()
