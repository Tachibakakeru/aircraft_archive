"""PA-28 legacy singles. Blender background -P tools/build_piper_classics.py -- warrior2 | dakota | arrow3
Stations in metres from spinner. See models/blender/piper-classics.md for drawing revisions and approximations.
"""
import sys
from pathlib import Path
from math import cos,sin,pi,tau,radians as rad,sqrt
from typing import NamedTuple
import bpy
from mathutils import Vector,Matrix
sys.path.insert(0,str(Path(__file__).resolve().parent))
import build_dreamlifter_blender as d
from build_dreamlifter_blender import c,mesh,joint,grid_faces,tr
from engine_bay import powerplant

class Ship(NamedTuple):
    title:str
    length:float;span:float;height:float;track:float;base:float;tail:float
    nose:float;firewall:float;axis:float;diameter:float;belly:float;roof:float
    le:float;chord:float;breakpoint:float;tip:float;fin:float
    paint:str;pin:str

TYPES={
    # Principal dimensions and wheel bases in inches. Stations fitted to each side elevation.
    'warrior2':Ship('PA-28-161 Warrior II',285.5,420,87.6,120,78,154.44,
                    1.01,1.49,1.107,74,.545,1.81,1.98,1.638,2.224,.61,5.26,'wine','sand'),
    'dakota':Ship('PA-28-236 Dakota',295.77,425.11,88.02,120,78.32,154.48,
                  1.14,1.63,1.185,80,.584,1.846,2.16,1.647,2.19,.60,5.34,'navy','gold'),
    'arrow3':Ship('PA-28R-201 Arrow III',296.25,425.11,94.22,125.64,94.32,154.44,
                  .828,1.66,1.21,74,.624,1.885,2.27,1.641,2.193,.60,5.37,'teal','slate')
}
k=sys.argv[-1]
a=TYPES[k]
arrow=k=='arrow3'
dak=k=='dakota'
war=k=='warrior2'
L,B,H,T,WB,HT=[x*.0254 for x in a[1:7]]
B/=2
P=lambda s,y,z: Vector((L/2-s,y,z))
W=.567
F=a.firewall
Z=a.axis
D=a.belly
R=a.roof
# Screen / rear frame stations fitted to the individual three-views.
S=F+(.535 if war else .572 if dak else .592)
E=S+(1.922 if war else 1.894 if dak else 1.926)
main=a.nose+WB
paint=a.paint
sides=((1,'L'),(-1,'R'))
c.SCALE=12/L
bpy.ops.wm.read_factory_settings(use_empty=True)
for m,col in dict(white=(.925,.954,.98),pearl=(.665,.72,.78),glass=(.026,.096,.148),
        ink=(.009,.015,.027),slate=(.13,.184,.247),red=(.8,.014,.022),green=(.023,.56,.15),
        navy=(.017,.063,.18),wine=(.428,.032,.052),gold=(.81,.441,.095),sand=(.66,.47,.282),
        teal=(.012,.236,.248),chrome=(.62,.69,.73),rubber=(.027,.029,.032),light=(1,.91,.67)).items():
    d.M[m]=c.material(m,col,.63 if m in ('glass','chrome') else .06)

def seq(a,b,n):
    return [a+(b-a)*i/n for i in range(n+1)]
def strip(n,rows,m,part='fuselage',j=None,closed=False,cap=False):
    return mesh(n,sum(rows,[]),grid_faces(len(rows),len(rows[0]),closed,cap),m,part,j,True)
def rod(n,x,y,r,m='chrome',part='fuselage',j=None):
    c.rod(n,x,y,r,d.M[m],part,j,12)
def line(n,pts,r,m,part='fuselage',j=None):
    for x,y in zip(pts,pts[1:]):rod(n,x,y,r,m,part,j)
def block(n,p,sz,m,part='fuselage',j=None):
    x,y,z=p;u,v,w=[i/2 for i in sz]
    d.extrude(n,[(x+i*u,y+h*v,z)for i,h in ((1,1),(-1,1),(-1,-1),(1,-1))],(0,0,2*w),m,part,j)
def oval(n,p,sz,m,part='fuselage',j=None):
    x,y,z=p;u,v,w=sz
    strip(n,[[(x+u*sin(t),y+v*cos(t)*cos(vv),z+w*cos(t)*sin(vv))for vv in seq(0,tau,24)[:-1]]
             for t in seq(-1.55,1.55,15)],m,part,j,True,True)
def power(x,e):return (1 if x>=0 else -1)*abs(x)**e
sideBand={
    'warrior2':[(.413,.027,paint),(.451,.008,a.pin)],
    'dakota':[(.409,.033,paint),(.45,.012,a.pin),(.47,.007,paint)],
    'arrow3':[(.415,.021,paint),(.447,.012,a.pin),(.471,.006,paint)]
}

# Propeller with twist and a continuous painted tip.
hub=.37 if dak else .296 if war else .335
lip=hub+.145
rot=c.rotor('propeller',P(hub,0,Z),-146)
d.revolve('Spun nose cone',P(0,0,Z),[(hub*s,r) for s,r in ((0,.004),(.04,.033),(.14,.063),(.36,.096),(.72,.131),(1,.142),(1.24,.145))],
          'white' if war else 'chrome','engine',rot,56,True)
for i in (0,1):
    t=i*pi+(.37 if arrow else .62 if dak else .155)
    out=Vector((0,-sin(t),cos(t)))
    tan=Vector((0,cos(t),sin(t)))
    j=rot;center=P(hub,0,Z)
    if not war:
        j='blade_'+str(i)
        # TCDS 2A13: 80 in Hartzell for the Dakota, 74 in F7666A-2R for Arrow.
        joint(j,center,out,rad(15.75 if dak else 15),'pitch','engine',rot)
    def section(r):
        pivot=center+out*(a.diameter*.0127*r)-tan*.024*r*r
        twist=45-36*r if war else (16.25 if dak else 14)+36*(60/a.diameter-r)
        mat=Matrix.Rotation(rad(twist),3,out)
        width=(.054 if war else .071)*(.62+.44*sin(pi*r))*(1-.87*r**44)
        return [pivot+mat@(tan*cos(u)+Vector((.17*sin(u),0,0)))*width for u in seq(0,tau,20)[:-1]]
    for l,h,m,n in [(.118,.913,'ink',19),(.913,.951,'light',2),(.951,1,paint,6)]:
        strip('Airfoil blade',[section(v) for v in seq(l,h,n)],m,'engine',j,True,h==1)
rod('Drive shaft',P(hub,0,Z),P(lip+.1,0,Z),.077,'slate','engine',rot)

# The narrow crown is straight between the ends of the hinge. Retain
# the rounded, rising profile towards the shoulders of each cowl.
def crown(s):
    return D+.882-(D+.882-Z-.214)*((F-s)/(F-lip))**2
hood_fore,hood_aft=lip+.112,F-.04
def spine(s):
    return crown(hood_fore)+(s-hood_fore)*(crown(hood_aft)-crown(hood_fore))/(hood_aft-hood_fore)

def barrel(s,t):
    u=(s-lip)/(F-lip)
    w=W*(1-(.255 if dak else .29 if war else .234)*(1-u)**3)
    top=crown(s)
    if hood_fore<=s<=hood_aft and sin(t)>0:top+=(spine(s)-top)*sin(t)**12
    base=D+(.165*max(0,1-u*5)**3 if arrow else .145*(1-u)**3)
    return P(s,w*power(cos(t),.80),(base+top)/2+(top-base)/2*power(sin(t),.81))
def surface(name,fun,s0,s1,t0,t1,m,part,j=None,ns=12,nt=16):
    strip(name,[[fun(s,t) for t in seq(t0,t1,nt)]for s in seq(s0,s1,ns)],m,part,j)
for side,tag in sides:
    # Centre spine hinge, each bonnet opens clear of the crankcase.
    b='cowl_'+tag
    pivot=P(hood_fore,side*.012,spine(hood_fore)+.003)
    rear=P(hood_aft,side*.012,spine(hood_aft)+.003)
    joint(b,pivot,pivot-rear,side*rad(89),'engine_access','engine')
    def cover(s,t):
        pt=barrel(s,t);pt.y*=side
        if t>pi/2-.01:pt.y=side*.0157
        return pt
    for s0,s1,j in [(lip,lip+.109,None),(hood_fore,hood_aft,b),(F-.036,F,None)]:
        surface('Cowl '+tag,cover,s0,s1,.013,pi/2-.009,'white','engine',j,14,20)
    rod('Hood pivot',pivot,rear,.004,'chrome','engine')
    for s in seq(hood_fore+.022,hood_aft-.022,12):
        rod('Hood rivet',P(s,side*.029,spine(s)-.003),P(s,side*.029,spine(s)+.002),.0036,'chrome','engine',b)
    def match_band(a0,width):
        def angle(v):
            # Match the corresponding skin stripe height at the firewall.
            height=(R-D)*.5*(1+power(sin(pi*(v-.5)),.76))
            l,r=-1,.21
            for _ in range(20):
                mid=(l+r)/2
                if barrel(F,mid).z<D+height:l=mid
                else:r=mid
            return (l+r)*.5
        lo=angle(a0)
        return lo,angle(a0+width)-lo
    bands0,bands1=[match_band(v,w)for v,w,m in sideBand[k][:2]]
    for h,w,m in ((.14,.088,paint),(.257,.016,a.pin)):
        # Narrow coachlines taper to the intake lip along the curvature of the fixed pan.
        def fillet(s,t):
            u=(s-lip)/(F-lip)
            edge=u*.05-.32+h+t*w*(.42+.58*u)
            target=bands0 if m==paint else bands1
            final=target[0]+t*target[1]
            return cover(s,edge+(final-edge)*u*u)+Vector((0,side*.005,0))
        surface('Cowl pinstripe',fillet,lip+.09,F,0,1,m,'engine',ns=21,nt=2)
    for pos in (lip+.16,F-.084):
        rod('Camlock',cover(pos,.13),cover(pos,.13)+Vector((0,side*.009,0)),.014,'chrome','engine',b)
    for pos in seq(F-.27,F-.1,4 if dak else 2):
        line('Cooling louvre',[cover(pos,t)+Vector((0,side*.004,0))for t in seq(-.48,-.15,3)],.009,'slate','engine')
    for s0,s1,end in ([(lip,.658,pi/2),(.658,1.62,1.33),(1.62,F,pi/2)] if arrow else [(lip,F,pi/2)]):
        surface('Lower pan',cover,s0,s1,-end,.007,'white','engine',None,16,24)
    # Rounded lip with an open centre. Previously the nearly coincident
    # ellipsoids overlapped, leaving most of the air passage white.
    ix,iw,ih,skew=(.274,.116,.072,.014) if war else (.28,.132,.085,.007) if dak else (.287,.129,.064,.021)
    def intake(scale,depth,t):
        dy=power(cos(t),.72)
        return P(lip-depth,side*(ix+dy*iw*scale),Z+.009+skew*dy+ih*scale*power(sin(t),.74))
    def throat(name,profile,m,fill=False):
        strip(name,[[intake(r,z,t) for t in seq(0,tau,48)[:-1]] for r,z in profile],m,'engine',None,True)
        if fill:
            mesh('Intake shadow',[intake(*profile[-1],t) for t in seq(0,tau,48)[:-1]],[tuple(range(48))],'ink','engine',smooth=False)
    throat('Intake rim',[(1.07,-.005),(1.04,.016),(.96,.028),(.89,.031),(.84,.027)],'white')
    throat('Intake passage',[(.84,.027),(.81,.019),(.79,.005)],'ink',True)
    for x in (-.047,.047):
        rod('Inlet divider',P(lip-.012,side*ix+x,Z-.047),P(lip-.012,side*ix+x,Z+.068),.003,'slate','engine')
for station in (lip,F):
    mesh('Front plate' if station==lip else 'Firewall',[barrel(station,t)for t in seq(0,tau,80)[:-1]],[tuple(range(80))],'white' if station==lip else 'slate','engine',smooth=False)
powerplant(k,lambda s:L/2-s,lip+.091,F-.074,.527 if dak else .504,Z-.019)
strip('Hinge rail',[[P(s,w,(spine(s) if hood_fore<=s<=hood_aft else crown(s))+h)
       for w,h in ((-.015,-.012),(.015,-.012),(.015,0),(-.015,0))]
       for s in (lip,hood_fore,hood_aft,F)],'pearl','engine',closed=True,cap=True)
oval('Induction scoop',P(lip+.156,0,Z-.318),(.124,.16,.084),'white','engine')
oval('Air filter',P(lip+.041,0,Z-.313),(.015,.115,.054),'ink','engine')
ex=P(F-.145,-.454,D+.13)
rod('Exhaust',ex,P(F+.012,-.49,D-.038),.035,'chrome','engine')
rod('Exhaust bore',P(F+.012,-.49,D-.038),P(F+.018,-.491,D-.044),.027,'ink','engine')

# A single continuous hull, split in (station, meridian) coordinates.
# Each door occupies a real opening and carries its own part of the pinstripe.
def hull(s,u,side,offset=0):
    t=min(1,max(0,(s-E+.88)/(L-.20-E+.88)))
    dz=(.47 if war else .499)*t**1.53
    apex=R-(R-D-.694)*t**1.14
    if s<S:
        # Lower screen edge starts on the cowling. Ease the brow into the
        # roof without the near-vertical bulge of a quarter ellipse.
        a0=(s-F)/(S-F)
        apex=D+.882+(R-D-.882)*(a0+.77*a0*a0*(1-a0))
    h=(apex-D-dz)/2
    w=W*(1-.90*t**1.45)
    exp=.71+.19*t
    ang=pi*(u-.5)
    y=w*power(cos(ang),exp)*(1-.117*max(sin(ang),0)**2)
    z=D+dz+h*(1+power(sin(ang),.76+.14*t))
    pt=P(s,side*y,z)
    if s<S:
        nose=barrel(F,ang if side>0 else pi-ang)
        fall=(1-(s-F)/(S-F))**3
        nose.z+=(apex-D-.882)*max(sin(ang),0)**2
        pt=nose.lerp(pt,1-fall);pt.x=L/2-s
    return pt+Vector((0,side*offset*cos(ang),offset*sin(ang)))

tail=L-.2
entry=S+(.773 if war else .789 if dak else .80)
bag=E-(.536 if war else .536 if dak else .558)
def wall_at(s,h):
    """Half-beam inside the curved shell at a given height above datum D."""
    lo,hi=0.,1.
    for _ in range(20):
        u=(lo+hi)/2
        if hull(s,u,1).z < D+h:lo=u
        else:hi=u
    return hull(s,u,1).y-.014

def flooring(name,s0,s1,z0,z1,material):
    def section(s):
        low,high=wall_at(s,z0),wall_at(s,z1)
        return [P(s,u,D+z)for u,z in ((-low,z0),(low,z0),(high,z1),(-high,z1))]
    strip(name,[section(s)for s in seq(s0,s1,23)],material,closed=True,cap=True)

glassLo=.529
glassHi=.744
def bands(x):
    t=max(0,(x-E+.25)/(tail-E+.25))
    return [(u+(.077 if dak else -.04 if war else .113)*t,v*(1-.64*t),m)for u,v,m in sideBand[k]]
for side,tag in sides:
    def skin(s,u):return hull(s,u,side)
    def panel(n,s0,s1,u0,u1,mat='white',j=None,part='fuselage',ns=10):
        surface(n,skin,s0,s1,u0,u1,mat,part,j,ns,max(4,round(52*(u1-u0))))
        for idx,(u,v,m) in enumerate(bands(s0)):
            if u0<u<u1:
                def stripe(s,t):
                    y,w,_=bands(s)[idx]
                    v=y+t*w
                    if s<S:
                        wanted=hull(S,v,side).z
                        low,high=.08,.62
                        for _ in range(16):
                            mid=(low+high)*.5
                            if hull(s,mid,side).z<wanted:low=mid
                            else:high=mid
                        v=(low+high)/2
                    return hull(s,v,side,.004)
                surface('Coach line '+tag,stripe,s0,s1,0,1,m,'fuselage',j,ns,3)
    def window(x0,x1,j,taper):
        # Nearly rectangular forward lights and a tapered rear quarter window.
        # Fit the curved rubber lip and glazing to the same meridians.
        def at(x,y,r=0):
            return hull(x0+(x1-x0)*x,glassLo+(glassHi-glassLo)*y,side,r)
        panel('Glazed opening',x0,x1,glassLo,glassHi-(.002 if j else 0),'white',j)
        # Raised rubber surround and conformal glass, tessellated in both directions.
        def patch(name,m,mx,my,pad):
            result=[]
            for v in seq(0,1,22):
                b=.073*(1-sqrt(max(0,1-(max(0,abs(2*v-1)-.72)/.28)**2)))
                row=[]
                for u in seq(0,1,16):
                    x=(mx+b)+(1-2*(mx+b))*u
                    y=my+(1-2*my)*v
                    if taper=='aft':
                        x=.064+x*(.824 if war else .797 if dak else .785)
                        y=.029+y*((.818 if war else .79 if dak else .754)-.37*x)
                    elif taper=='rear':
                        y*=1-(.121 if war else .142 if dak else .162)*x
                        x=x*.943+.018
                    else:
                        x+=(.207 if war else .245 if dak else .203)*y*(1-x)
                        y*=1-.085*x*x
                    row.append(at(x,y,pad))
                result.append(row)
            strip(name,result,m,'fuselage',j)
        patch('EPDM window rim','ink',.036,.041,.009)
        patch('Side window '+taper,'glass',.064,.08,.014)
        if j:
            patch('Inner window bead','ink',.043,.047,-.009)
            patch('Inner window light','glass',.068,.083,-.014)
        if taper=='front' and side>0:
            line('Storm window',[at(x,y,.022) for x,y in ((.18,.18),(.42,.18),(.42,.58),(.25,.58),(.18,.18))],.006,'chrome')
            rod('Latch',at(.37,.34,.023),at(.407,.34,.024),.013,'ink')
    # The windshield base follows the engine deck, its centre has a narrow mullion.
    # Sweep back the corner of the front windscreen, just above the
    # storm window sill. Use the same boundary on both sides of the joint.
    def corner(s):
        u=(s-F)/(S-F)
        return .716-(.174 if arrow else .16 if dak else .17)*u**.77
    def wrap(s,t):
        return skin(s,corner(s)+(1-corner(s))*t)
    def glass_side(s,t):
        # The lower ends of the windscreen pillars sit forward of the
        # upper ends. Keep a real painted pillar between screen and door.
        sf=s-(s-F)/(S-F)*(.136 if war else .158 if dak else .172)*(1-t)**2.8
        return wrap(sf,t)
    panel('Sill',F,S,0,.516,ns=24)
    surface('Cheek',lambda s,t:skin(s,.516+(corner(s)-.516)*t),F,S,0,1,'white','fuselage',ns=24,nt=14)
    surface('Windshield',glass_side,F,S,0,1,'glass','windshield',ns=24,nt=28)
    surface('Screen pillar',lambda u,t:glass_side(S,t).lerp(wrap(S,t),u),0,1,0,.94,'white','windshield',ns=3,nt=24)
    for s in (F,S-.01):
        line('Windshield trim',[glass_side(s,t) for t in seq(0,1,28)],.014,'pearl','windshield')
    line('Lower windshield rail',[skin(x,corner(x))for x in seq(F,S,24)],.012,'white','windshield')
    if side>0:line('Centre post',[skin(x,1) for x in seq(F,S,16)],.013,'white','windshield')
    door=None
    if side<0:
        door='entry'
        joint(door,P(S,-W-.011,D+.7),(0,0,1),rad(62),'cabin_doors','fuselage')
    eps=.012 if door else 0
    panel('Entry sill',S,entry,0,.396)
    panel('Door lower',S+eps,entry-eps,.396+eps/2,glassLo,'white',door)
    window(S+eps,entry-eps,door,'front')
    panel('Cantrail',S,entry,glassHi,1)
    if door:
        bar=[hull(entry+ds,.522,-1,.028)for ds in (-.178,-.071)]
        rod('Door lever',*bar,.013,'chrome','fuselage',door)
        for u in (.436,.587):
            rod('Hinge',skin(S-.006,u-.019),skin(S-.006,u+.019),.008,'slate')
        # Inset door faces and reveals stop daylight showing through the
        # closed joints. Each inside edge leaves the aperture with the door.
        for pos,dx in ((S,eps),(entry,-eps)):
            surface('Door return',lambda u,r:hull(pos+dx,u,side,-.016*r),.402,.742,0,1,'pearl','fuselage',door,24,2)
        for u in (.402,.742):
            surface('Door lip',lambda s,r:hull(s,u,side,-.016*r),S+eps,entry-eps,0,1,'pearl','fuselage',door,16,2)
        surface('Inside door card',lambda s,u:hull(s,u,side,-.020),S+.02,entry-.02,.402,.527,
                'sand' if dak else 'slate','fuselage',door,16,12)
        line('Door pull',[hull(S+x,.489,side,r)for x,r in ((.23,-.021),(.29,-.046),(.46,-.046),(.52,-.021))],.011,'chrome','fuselage',door)
        def step(s):
            edge=hull(s,.396,-1)
            return [edge+Vector((0,u,v)) for u,v in ((.015,-.021),(.068,-.021),(.068,0),(.015,0))]
        strip('Threshold',[step(s) for s in seq(S+.016,entry-.016,14)],'slate',closed=True,cap=True)
        for u in (.024,.037,.05):
            line('Sill tread',[hull(s,.396,-1)+Vector((0,u,.001)) for s in seq(S+.041,entry-.041,6)],.002,'chrome')
    panel('Rear fuselage',entry,bag,0,glassLo)
    window(entry,bag,None,'rear')
    panel('Rear crown',entry,bag,glassHi,1)
    if side<0:
        joint('luggage',skin(bag,.524),skin(bag,.524)-skin(E,.524),rad(-88),'cargo_aft','fuselage')
        panel('Shoe',bag,E,0,.294)
        panel('Baggage door',bag+.005,E-.005,.297,.519,'white','luggage')
        panel('Baggage header',bag,E,.523,glassLo)
        for pos in (bag+.005,E-.005):
            surface('Luggage edge',lambda u,r:hull(pos,u,side,-r*.016),.297,.519,0,1,'pearl','fuselage','luggage',12,2)
        for u in (.297,.519):
            surface('Luggage rim',lambda s,r:hull(s,u,side,-r*.016),bag+.005,E-.005,0,1,'pearl','fuselage','luggage',10,2)
        rod('Baggage lock',hull(E-.092,.349,-1,.006),hull(E-.092,.349,-1,.021),.022,'chrome','fuselage','luggage')
        flooring('Baggage shelf',bag+.003,E+.041,.17,.204,'slate')
        for s in (bag+.047,E-.056):
            block('Cargo tie-down',P(s,0,D+.209),(.02,.729,.009),'chrome')
        # The flight bag and document wallet on the independent cabin stage
        # should also be visible through the real opening in the outer mesh.
        st=(bag+E)/2
        def bag_section(u,r):
            return [P(st+.122*r*power(cos(t),.32),.119+.189*r*power(sin(t),.32),D+u)
                    for t in seq(0,tau,32)[:-1]]
        strip('Flight case',[bag_section(*t) for t in ((.204,.87),(.217,.97),(.244,1),(.367,1),
              (.386,.95),(.394,.86))],'navy',closed=True,cap=True)
        for off in (-.123,.123):
            line('Case webbing',[P(st+x,.119+off,D+h) for x,h in
                 ((-.121,.229),(-.124,.366),(-.107,.39),(-.081,.396),(.081,.396),(.107,.39),(.124,.366),(.121,.229))],.009,'ink')
        line('Bag handle',[P(st,.119+v,D+z)for v,z in ((-.071,.394),(-.052,.436),(-.042,.441),
             (.042,.441),(.052,.436),(.071,.394))],.009,'ink')
        for i,col in enumerate(('wine','pearl','wine')):
            block('Bag contents',P(st,-.233,D+.211+.014*i),(.225,.215,.013),col)
    else:panel('Port side',bag,E,0,glassLo)
    window(bag,E,None,'aft')
    panel('Quarter crown',bag,E,glassHi,1)
    panel('Tapered tailcone',E,tail,0,1,ns=58)
    for s in (entry+.007,E,E+.92,E+1.71):
        line('Frame joint',[hull(s,u,side,.002) for u in seq(.061,.956,34)],.0024,'pearl')
    for s in seq(E+.055,E+.64,7):
        oval('Frame fastener',hull(s,.578,side,.002),(.004,.003,.004),'chrome')
    for seat,s in enumerate((S+.422,entry+.315)):
        col='sand' if dak else 'navy' if war else 'slate'
        def pad(height,dx,dy):
            return [P(s+.125+.16*height+dx*power(cos(t),.52),side*.235+dy*power(sin(t),.54),
                      D+.302+height) for t in seq(0,tau,28)[:-1]]
        strip('Upholstered back',[pad(*row)for row in ((0,.027,.15),(.05,.064,.197),(.38,.056,.194),(.454,.042,.176),(.47,.02,.147))],col,'cockpit',None,True,True)
        oval('Cushion',P(s,.235*side,D+.312),(.24,.208,.074),col,'cockpit')
        if not seat:
            for x in (-.061,.061):
                rod('Headrest post',P(s+.194,.235*side+x,D+.763),P(s+.194,.235*side+x,D+.848),.007,'chrome','cockpit')
            oval('Headrest',P(s+.202,.235*side,D+.85),(.06,.135,.075),col,'cockpit')
        for t in (-1,1):
            rod('Seat rail',P(s-.16,side*.235+t*.137,D+.157),P(s+.179,side*.235+t*.137,D+.157),.016,'chrome','cockpit')
        block('Seat base',P(s,.235*side,D+.203),(.272,.276,.102),'slate','cockpit')
    if side<0:
        rod('Boarding step support',P(E-.088,-.41,D+.084),P(E+.063,-.724,D-.105),.026,'chrome')
        block('Non-slip tread',P(E+.063,-.727,D-.103),(.102,.213,.021),'ink')
flooring('Carpet',S-.39,bag,.112,.158,'ink')
strip('Rear bulkhead',[[P(s,sign*wall_at(s,h),D+h)for s,sign in
     ((E+.043,-1),(E+.075,-1),(E+.075,1),(E+.043,1))]for h in seq(.17,.903,28)],
     'slate',closed=True,cap=True)
# The windscreen curls inwards at the firewall. Follow the measured
# section rather than extending a square panel through its front corners.
def dash(s):
    return [P(s,sign*min(limit,wall_at(s,z)-.012),D+z)
            for sign in (-1,1) for z,limit in ([(.472,.444),(.681,.477),(.745,.464),
              (.792,.438),(.809,.393),(.814,.332)][::(-sign)])]
strip('Dashboard',[dash(s)for s in seq(F+.043,F+.307,16)],'slate','cockpit',closed=True,cap=True)
for y in [-.236,.236]:
    centre=P(F+.501,y,D+.55)
    rod('Column',P(F+.305,y,D+.55),centre,.019,'chrome','cockpit')
    rod('Yoke hub',centre,centre+Vector((-.027,0,0)),.041,'ink','cockpit')
    line('Control wheel',[centre+Vector((-.023,u,v))for u,v in
        ((-.127,.072),(-.121,-.009),(-.081,-.025),(0,0),(.081,-.025),(.121,-.009),(.127,.072))],.015,'ink','cockpit')
for y in (.124,.202,.280,.358) + ((-.319,-.235) if arrow else (-.351,) if dak else ()):
    for z in (.64,.72):
        rod('Instrument rim',P(F+.305,y,D+z),P(F+.318,y,D+z),.037,'chrome','cockpit')
        rod('Dial',P(F+.318,y,D+z),P(F+.323,y,D+z),.033,'ink','cockpit')
        rod('Dial hand',P(F+.324,y,D+z),P(F+.324,y+.02*cos(y*40),D+z+.02*sin(y*40)),.0019,'pearl','cockpit')
for n in range(5 if not war else 4):
    block('Radio face',P(F+.318,0,D+.596+n*.038),(.023,.153,.035),'ink','cockpit')
    for sign in (-1,1):
        rod('Radio knob',P(F+.328,sign*.064,D+.596+n*.038),P(F+.341,sign*.064,D+.596+n*.038),.01,'slate','cockpit')
for s in ([E-.154,E+.807] if arrow else [E-.393] if war else [S+.803,E+.541]):
    p=hull(s,1,1)
    rod('VHF whip',p,p+Vector((-.119,0,.223)),.008,'white')
    oval('Aerial base',p,(.057,.036,.023),'pearl')
# Close the tailcone at its actual oval perimeter and blend into the lamp.
rim=[hull(tail,u,1) for u in seq(0,1,52)[:-1]]+[hull(tail,u,-1) for u in seq(1,0,52)[:-1]]
bulb=P(tail+.085,0,(rim[0].z+rim[52].z)/2)
strip('Tailcone cap',[[v.lerp(bulb,t)+Vector((-.03*t*(1-t),0,0))for v in rim]
                      for t in (0,.28,.57,.82,.96)],'pearl','fuselage',None,True,False)
oval('Tail light',bulb,(.034,.027,.029),'light','vstab')

# Wing loft with openings on the underside for the Arrow. Surface coordinates are
# chord fractions. The flap is a rigid panel with a straight hinge in the tapered region.
def section(y):
    t=max(0,(y-a.breakpoint)/(B-a.breakpoint))
    tip=max(0,(y-B+.144)/.144)
    chord=a.chord*(1-(1-a.tip)*t)
    fillet=1-sqrt(max(0,1-tip*tip*.997))
    return a.le+.595*(a.chord-chord)+.116*fillet,chord-.252*fillet,D+.11+.068*max(0,y-.4)
def wing(side,y,t,face=0):
    lead,ch,z=section(y)
    f=(.006+.074*sin(pi*t**.704)**.86)*ch
    return P(lead+ch*t,side*y,z+face*f+.013*ch*sin(pi*t)-.023*t)
ymin=.615
split=B*.612
cap=B-.169
def foil(n,fn,spans,t0,t1,m,part,j=None):
    ts=[t0+(1-cos(pi*i/32))*.5*(t1-t0)for i in range(33)]
    rows=[[fn(s,t,1)for t in ts]+[fn(s,t,-1)for t in reversed(ts)]for s in spans]
    verts=sum(rows,[])
    width=2*len(ts)
    faces=grid_faces(len(rows),width,True,False)
    # Close each profile with short chordwise quads. A single long n-gon
    # on the linear aileron faces triangulates to zero-area edge triangles.
    for section in (rows[0],rows[-1]):
        # Dedicated cap vertices keep the end face normal out of the
        # adjoining smooth airfoil. The boundary coordinates still match.
        base=len(verts)
        verts.extend(section)
        for i in range(len(ts)-1):
            faces.append((base+i,base+i+1,base+width-i-2,base+width-i-1))
    mesh(n,verts,faces,m,part,j,True)

for side,tag in sides:
    def air(y,t,b):return wing(side,y,t,b)
    def fixed(y0,y1,t0,t1):
        base=sorted(set(seq(y0,y1,24)+[v for v in (a.breakpoint,)if y0<v<y1]))
        foil('Wing '+tag,air,base,t0,t1,'white','wing')
    # Follow the real straight hinge instead of leaving a fixed percentage
    # gap that grows towards the wing root and changes at the taper break.
    for y0,y1,t,end in ((ymin+.009,split-.007,.744,.715),(split+.007,cap-.008,.758,.729)):
        p,q=air(y0,t,0),air(y1,t,0)
        def lip_section(y,u,f):
            tail=p.lerp(q,(y-y0)/(y1-y0))
            tail.x+=.017
            tail.z+=f*(.040-.006*u)
            return air(y,end,f).lerp(tail,u)
        for face in (-1,1):
            surface('Hinge cove',lambda y,u:lip_section(y,u,face),y0,y1,0,1,'white','wing',ns=38,nt=3)
        surface('Cove web',lambda y,u:lip_section(y,1,u),y0,y1,-1,1,'slate','wing',ns=38,nt=1)
    fixed(.38,ymin,0,1)
    if arrow:
        fixed(ymin,.775,0,.715)
        fixed(.775,1.775,0,.392)
        fixed(.775,1.775,.714,.719)
        fixed(1.775,split,0,.715)
        surface('Wheel well roof',lambda y,t:air(y,t,1),.775,1.775,.392,.714,'white','wing')
        surface('Recess liner',lambda y,t:air(y,t,.89),.775,1.775,.392,.714,'slate','gear')
        # Rounded inboard lip transitions into the shallower leg channel.
        def flange(y,q):
            half=sqrt(max(0,.234**2-(y-1.066)**2))/a.chord
            return air(y,.392+(min(.448,.581-half)-.392)*q,-1)
        surface('Well shoulder',flange,.775,1.22,0,1,'white','wing',ns=26,nt=3)
        for y in (.775,1.775):
            surface('Bay end rib',lambda t,z:air(y,t,z),.392,.714,-1,1,'slate','gear',ns=10,nt=2)
    else:fixed(ymin,split,0,.715)
    fixed(split,cap,0,.729)
    foil('Rounded wingtip',air,seq(cap,B,36),0,1,paint,'wingtip')
    oval('Position lamp',air(B-.031,.142,0),(.062,.031,.036),'red' if side==1 else 'green','wingtip')
    for name,ch,y0,y1,t,deg in [('flap','flaps',ymin+.009,split-.007,.744,-40*side),('aileron','ailerons',split+.007,cap-.008,.758,-25)]:
        j=name+'_'+tag
        p,q=[air(y,t,0) for y in (y0,y1)]
        # Right stick: starboard aileron up 25 deg, port down 12.5 deg.
        differential=[(-1,-1 if side>0 else -.5),(0,0),(1,.5 if side>0 else 1)]
        joint(j,p,q-p,rad(deg),ch,'wing',motion=differential if ch=='ailerons' else None)
        def aft(y,v,b):
            u=(y-y0)/(y1-y0)
            start=p.lerp(q,u)
            end=air(y,1,0)
            # Radius at the control nose clears the cove even at full
            # travel, without notching the upper skin or hiding the joint.
            arc=sqrt(max(0,1-max(0,1-v/.127)**2))
            return start.lerp(end,v)+Vector((0,0,b*(.005+.033*(1-v))*(1-.32*u)*(.085+.915*arc)))
        foil(name.title()+' '+tag,aft,seq(y0,y1,30),0,1,'white','wing',j)
        for y in seq(y0+.109,y1-.132,2):
            pivot=p.lerp(q,(y-y0)/(y1-y0))
            rod('Hinge knuckle',pivot+Vector((0,-.034,0)),pivot+Vector((0,.034,0)),.014,'chrome','wing')
            rod('Hinge bracket',air(y,.652,0),pivot,.012,'slate','wing')
        for y in seq(y0+.095,y1-.078,15 if name=='flap' else 12):
            strip('Pressed rib',[[aft(y+b,t,1)+Vector((0,0,.002)) for t in (.15,.82)]for b in (-.005,0,.005)],'pearl','wing',j)
    for y in (1.07,1.786,2.14,B-1.202):
        line('Butt joint',[air(y,t,1)for t in seq(.03,.668,21)],.0019,'pearl','wing')
    for t in (.12,.471):
        line('Fuel tank perimeter',[air(y,t,1)for y in seq(.929,2.147,6)],.0022,'pearl','wing')
    fill=air(1.94,.272,1)
    rod('Filler cap',fill,fill+Vector((0,0,.011)),.057,'chrome','wing')
    rod('Cap tab',fill+Vector((.034,0,.013)),fill+Vector((-.034,0,.013)),.006,'ink','wing')
    if side==-1:
        surface('Wing walk',lambda y,t:air(y,t,1)+Vector((0,0,.005)),.6,.93,.236,.685,'ink','wing')
    else:
        p=air(2.36,.16,-1)
        line('Pitot mast',[p,p+Vector((0,0,-.121)),p+Vector((.145,0,-.121))],.012,'chrome','wing')
    # Stabilator with a separately hinged, nested anti-servo tab.
    axis=D+.53
    hs='stabilator_'+tag
    up=14 if war else 16
    pivot=P(L-.151,0,axis)
    joint(hs,P(L-.555,0,axis),(0,1,0),rad(up),'elevators','hstab',
          motion=[(-1,-2/up),(0,0),(1,1)])
    # Carrier follows the main plane with a small additional anti-servo travel.
    # Diagrammatic gain only. The tab limits are measured with the tail neutral.
    link='tab_link_'+tag
    joint(link,pivot,(0,1,0),rad(.20*up),'elevators','hstab',hs,
          motion=[(-1,-2/up),(0,0),(1,1)])
    for y in (.329,.923,1.55):
        rod('Tab journal',P(L-.151,side*y-.028,axis),P(L-.151,side*y+.028,axis),.004,'chrome','hstab',link)
    joint('tab_'+tag,pivot,(0,1,0),rad(12),'trim','hstab',link,
          motion=[(-1,-1),(0,0),(1,.25)])
    def htail(y,t,b):
        r=max(0,(y-HT/2+.094)/.094)
        return P(L-.814+.657*t+.061*r**3*(1-2*t),side*y,axis+b*(.006+.049*sin(pi*(.05+.88*t)**.7))*(1-.84*r**3))
    foil('Stabilator',htail,seq(.205,HT/2,44),0,1,'white','hstab',hs)
    def tab(y,t,b):return P(L-.145+.145*t,side*y,axis+b*(.012-.008*t))
    foil('Anti-servo tab',tab,seq(.25,HT/2-.16,10),0,1,paint,'hstab','tab_'+tag)

zf=D+.749
def edge(z):return L-.689+.428*(z-zf)/(H-zf)
def fin(z,t,b):
    h=(z-zf)/(H-zf)
    chord=(L-.711-a.fin-.474)*max(0,1-h/.80)**2.65+.474-.078*h**10
    return P(edge(z)-.005-chord*(1-t),b*(.006+.065*sin(pi*t**.65)+.035*t**6)*(1-.46*h),z)
foil('Dorsal fairing',fin,seq(zf,H,49),0,1,'white','vstab')
for side,tag in sides:
    for off,w,m in ((.107,.102,paint),(.259,.028,a.pin)):
        surface('Fin ribbon',lambda t,u:fin(H-off-u*w-.128*(1-t),t,side)+Vector((0,side*.004,0)),.036,.99,0,1,m,'vstab')
p0=P(edge(zf),0,zf)
p1=P(edge(H),0,H)
joint('rudder',p0,p1-p0,rad(28),'rudder','vstab')
def rud(z,t,b):
    h=(z-zf)/(H-zf)
    return P(edge(z)+.015+t*(.306-.12*h-.046*h**18),
             b*(.042-.036*t)*(1-.40*h)*(.1+.90*sqrt(1-max(0,1-t/.11)**2)),z)
foil('Rudder',rud,seq(zf+.06,H-.017,32),0,1,'white','vstab','rudder')
for z in seq(zf+.142,H-.158,2):
    rod('Rudder pin',P(edge(z),0,z),P(edge(z+.061),0,z+.061),.018,'chrome','vstab')
for side,tag in sides:
    # Continue the two bands onto the separate moving rudder skin.
    for off,width,m in ((.107,.102,paint),(.259,.028,a.pin)):
        surface('Rudder ribbon',lambda t,u:rud(H-off-u*width+.058*t,t,side)+Vector((0,side*.003,0)),
                .046,.986,0,1,m,'vstab','rudder',21,3)
    for z in seq(zf+.19,H-.18,6):
        surface('Swaged rudder bead',lambda t,u:rud(z+u,t,side)+Vector((0,side*.0018,0)),
                .19,.93,-.004,.004,'pearl','vstab','rudder',8,2)
oval('Anti-collision beacon',P(edge(H)-.241,0,H-.018),(.046,.038,.018),'red','vstab')

# Separate retract, steering and rolling axes. The Arrow's main tyres remain
# visible in the wells (manual Fig 2-5); the short outer panels follow the legs.
if arrow:
    for sign,tag in sides:
        j='nose_door_'+tag
        joint(j,P(.658,sign*.19,D+.011),(1,0,0),-sign*rad(86),'gear','gear',
              motion=[(0,0),(.77,0),(1,1)])
        def leaf(s,t):
            x,y,z=barrel(s,-1.343-.223*t)
            pivot=P(.658,sign*.19,D+.011)
            return pivot+Matrix.Rotation(sign*rad(86),3,'X')@(Vector((x,sign*y,z-.017))-pivot)
        surface('Nose wheel door',leaf,.664,1.614,0,1,'white','gear',j,24,7)
    block('Nose bay rear rib',P(1.635,0,D+.157),(.027,.341,.297),'slate','gear')

for side,tag in (*sides,(0,'N')):
    nose=not side
    s=a.nose if nose else main
    y=side*T/2
    r=(.163 if arrow else .176) if nose else .203
    p=P(s,y,r)
    upper=P(s-.048 if nose else s,0 if nose else side*(T/2-.018),D+(.134 if nose else .093))
    leg=None
    if arrow:
        leg='strut_'+tag
        joint(leg,upper,(0,1,0) if nose else (1,0,0),rad(90 if nose else -90*side),'gear','gear',
              motion=[(0,0),(.74 if nose else 1,1)])
        if not nose:
            for m,dy in [('white',.14),('pearl',.131)]:
                strip('Main leg door',[[P(s+x,side*(T/2+dy-.017*u),.237+.48*u) for x in (-.178+.064*u,.181)] for u in seq(0,1,4)],m,'gear',leg)
            for z in (.463,.536):
                rod('Door link',P(s,y,z),P(s,y+side*.134,z),.009,'chrome','gear',leg)
    j=leg
    if nose:
        j='fork'
        joint(j,upper,(0,0,1),rad(20 if war else 30),'steer','gear',leg)
        for sign in (-1,1):
            line('Cast fork',[p+Vector((0,sign*.099,0)),P(s-.028,sign*.116,r+.118),P(s-.048,0,r+.231)],.017,'pearl','gear',j)
        foot=P(s-.048,0,r+.231)
        rod('Axle',P(s,.104,r),P(s,-.104,r),.019,'chrome','gear',j)
    else:
        foot=p+Vector((0,-side*.124,0))
        rod('Axle',foot,p,.028,'chrome','gear',leg)
        rod('Disc brake',p+Vector((0,-side*.083,0)),p+Vector((0,-side*.091,0)),.071,'chrome','gear',leg)
    if not nose:
        knuckle=foot+Vector((0,0,.242))
        rod('Trailing fork',foot,knuckle,.021,'pearl','gear',leg)
        foot=knuckle
    lower=foot.lerp(upper,.53)
    rod('Oleo piston',foot,upper,.028,'chrome','gear',j)
    rod('Cylinder',lower,upper,.049,'pearl','gear',leg)
    if not arrow:
        rod('Strut socket',upper,upper+Vector((0,0,.123 if nose else .031)),.055,'slate','gear',leg)
    elbow=lower+Vector((-.105,0,-.059))
    line('Scissors',[foot.lerp(upper,.31),elbow,foot.lerp(upper,.69)],.011,'slate','gear',j)
    rod('Lock pin',elbow+Vector((0,-.024,0)),elbow+Vector((0,.024,0)),.011,'chrome','gear',j)
    if not nose:
        line('Brake line',[upper+Vector((.042,0,0)),lower+Vector((.055,0,0)),foot+Vector((.036,0,.035)),foot],.006,'ink','gear',leg)
    if dak:
        # Split section fairings open on the underside, not a solid wheel.
        for dx,m in [(0,'white'),(.004,paint),(.005,a.pin)]:
            def spat(u,t):
                # Rounded front, high crown over the axle and long upswept
                # trail. The smaller nose spat swivels with the fork.
                v=(1-cos(u))*.5
                b=sin(u)**.73*(1.34-.75*v)
                front,back=(.286,.504) if nose else (.319,.604)
                return p+Vector((front-(front+back)*v,(.155+dx)*b*sin(t),
                                 .047+.119*v**3+(.207+dx+(.019 if not nose else 0))*b*cos(t)))
            if dx:
                lo,hi=(1.246,1.37) if m==paint else (1.407,1.444)
                for face in (-1,1):
                    surface('Spat stripe',spat,.10,pi-.08,face*lo,face*hi,m,'gear',j,44,3)
            else:
                surface('Wheel spat',spat,.003,pi-.003,-2.16,2.16,m,'gear',j,46,44)
    key='wheel_'+tag
    joint(key,p,(0,1,0),tau*(6 if nose else 5),'wheels','gear',j)
    def tyre(n,profile,m):
        strip(n,[[p+Vector((r*w*cos(t),v*r,r*w*sin(t))) for t in seq(0,tau,48)[:-1]] for v,w in profile],m,'gear',key,True)
    tyre('Tyre',[(v,w) for v,w in [(-.32,.476),(-.35,.68),(-.31,.864),(-.235,.961),(-.145,.998),(-.093,1),(-.083,.97),(-.064,.97),(-.056,1),(.056,1),(.064,.97),(.083,.97),(.093,1),(.145,.998),(.235,.961),(.31,.864),(.35,.68),(.32,.476)]],'rubber')
    tyre('Cast rim',[(-.353,.23),(-.366,.47),(-.31,.496),(.31,.496),(.366,.47),(.353,.23)],'white')
    for sign in (-1,1):
        rod('Grease cap',p+Vector((0,sign*r*.32,0)),p+Vector((0,sign*r*.384,0)),r*.234,'chrome','gear',key)
        for u in seq(0,tau,6)[:-1]:
            q=p+Vector((r*.339*cos(u),sign*r*.35,r*.339*sin(u)))
            rod('Lug',q,q+Vector((0,sign*.006,0)),.008,'ink','gear',key)

names=dict(flaps='手動襟翼|Manual flaps|手動フラップ',ailerons='副翼|Ailerons|補助翼',
           elevators='全動平尾|Stabilator|全遊動式水平尾翼',trim='反伺服配平片|Anti-servo tab|アンチサーボタブ',
           rudder='方向舵|Rudder|方向舵',pitch='槳距|Propeller pitch|プロペラピッチ',
           gear='起落架|Landing gear|脚',steer='前輪轉向|Nose steering|前輪操向',wheels='機輪旋轉|Wheel rotation|車輪の回転',
           engine_access='引擎上罩|Upper cowls|上部カウル',cabin_doors='右側登機門|Right entry door|右乗降口',
           cargo_aft='行李艙門|Baggage door|荷物室扉')
controls=[(key,tr(*n.split('|')),-1 if key in ('ailerons','elevators','trim','rudder','steer') else 0)for key,n in names.items() if any(v['channel']==key for v in d.RIG.values())]
anchors=dict(engine=P(lip+.29,.334,Z+.19),wing=wing(1,2.46,.43,1),wingtip=wing(1,B-.04,.33,1),fuselage=hull(E,.5,1),
             cockpit= P(S+.32,W,D+.82),windshield=hull(F+.27,.853,1),gear=P(main,T/2,.2),
             vstab=P(edge(H-.24)-.25,0,H-.24),hstab=P(L-.55,HT*.31,axis))
def demo():
    # Door and cowl demonstration follows the propeller stop. Use the
    # same staged gear travel as the viewer, not unrelated Bezier arcs.
    for r in d.RIG.values():
        ob=r['object']
        ob.animation_data_clear()
        ch=r['channel']
        for t in range(241):
            if 'rpm' in r:
                angle=tau*min(t,118)*r['rpm']/(24*60)
            else:
                if ch in ('ailerons','elevators','rudder','trim'):
                    value=sin(tau*t/120) if t<120 else 0
                    if ch=='trim':value*=-1
                elif ch=='steer':value=-sin(tau*t/30) if t<30 else 0
                elif ch=='wheels':value=min(1,t/66)
                elif ch in ('pitch','flaps','gear'):
                    value=sin(pi*(t-30)/90)**2 if 30<t<120 else 0
                else:value=sin(pi*(t-123)/117)**2 if t>123 else 0
                if 'motion' in r:
                    for (x,y),(z,w) in zip(r['motion'],r['motion'][1:]):
                        if x<=value<=z:
                            value=y+(w-y)*(value-x)/(z-x)
                            break
                angle=r['angle']*value
            ob.rotation_axis_angle=(angle,*r['axis'])
            ob.keyframe_insert('rotation_axis_angle',frame=1+t)
    return 241

for ob in d.OBJECTS:ob['modelLabel']=True
d.recalc_normals()
lo,hi=d.export_model(k,k,'SKY ARCHIVE / Piper '+a.title,controls,anchors,demo,takeoff=dict(
    wheelRadius=.203*c.SCALE,wheelCycleTurns=5,fixedGear=not arrow,propellerBlades=2,
    takeoffFlaps=0,pedalSteering=True,rigidBatches=True,viewExtent=round(1.05*B*c.SCALE,3)))
assert max(abs(hi[0]-lo[0]-L),abs(hi[1]-lo[1]-2*B),abs(hi[2]-H),abs(lo[2]))<.005,(lo,hi)
