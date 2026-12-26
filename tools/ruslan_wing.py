"""An-124-100 loft, high-lift devices and track fairings. Metres.
Ulyanovsk training manual ch. 1 and Antonov's three-view. P185 sections
are approximations based on the published thickness, curvature and twist.
"""
from airframe_parts import *
from functools import lru_cache
from ruslan_gear import X,P,B,rail,YAX,ZAX
from build_an70 import track,rail_socket

OUT=B/2
ROOT=.09*OUT
KINK=.39*OUT
EDGE=.93*OUT
ROOT_CHORD=13.285
TIP_CHORD=ROOT_CHORD/4.15
# Theoretical full-wing area including the centre section, before
# trimming the rounded tip. Solve for the chord at the outer join.
KINK_CHORD=(628-ROOT_CHORD*(KINK+ROOT)-TIP_CHORD*(OUT-KINK))/(OUT-ROOT)
SPAR=.717
SLAT=.132
SPLIT=25.522

def frac(y,a,b):return max(0,min(1,(y-a)/(b-a)))
def lerp(a,b,x):return a+(b-a)*x

@lru_cache(None)
def section(y):
    a=frac(y,ROOT,KINK)
    b=frac(y,KINK,OUT)
    c=frac(y,KINK,EDGE)
    chord=lerp(ROOT_CHORD,KINK_CHORD,a)+(TIP_CHORD-KINK_CHORD)*b
    x=23.648+max(y-ROOT,0)*math.tan(rad(27.5))
    z=9.226-(KINK-ROOT)*a*math.tan(rad(6))-(OUT-KINK)*b*math.tan(rad(5))
    tc=.137-.0155*a-.0315*c
    return chord,x,z,tc,a,c

# Half-thickness scaled to one at the point of maximum thickness.
# Flattened crown, leading-edge radius, undercut aft lower surface.
FOIL=[(0,.003),(.001,.069),(.004,.14),(.012,.238),(.025,.351),(.05,.51),(.1,.688),
      (.18,.856),(.26,.948),(.34,.991),(.406,1),(.48,.977),(.58,.902),
      (.69,.754),(.785,.548),(.856,.347),(.924,.153),(.971,.048),(1,.009)]
CAMBER=[(0,0,0,0),(.04,.0032,.0049,.0055),(.126,.004,.0076,.011),(.235,.0032,.0064,.0144),
        (.42,.0007,.0022,.016),(.534,-.0006,.0014,.017),(.661,.0006,.0048,.016),
        (.812,.0038,.0084,.0126),(.895,.0032,.0072,.0092),(.962,.0017,.0034,.0052),(1,0,0,0)]
@lru_cache(None)
def ordinates(f):
    f=max(0,min(f,1))
    return c.profile(FOIL,f)[0]*.5,c.profile(CAMBER,f)

def knots(a,b,n):
    return sorted(set(span(a,b,n)+[v for v in (ROOT,KINK,EDGE) if a<v<b]))

class Wing(d.Surface):
    def __init__(self,j,tag):
        self.j=self.side=j
        self.tag=tag
    def point(self,y,f,where=0,lift=0):
        chord,x,z,tc,a,b=section(y)
        th,(inb,base,tip)=ordinates(f)
        # Interpolate absolute coordinates of the three defining profiles
        # for straight swept hinge axes through each sub-panel.
        def h(c,t,alpha,cam):
            return c*(where*t*th+cam+(.25-f)*math.tan(rad(alpha)))
        zr=h(ROOT_CHORD,.137,3.5,inb)
        zk=h(KINK_CHORD,.1215,2.23,base)
        ze=h(section(EDGE)[0],.09,.18,tip)
        dh=(lerp(zr,zk,a) if not b else lerp(zk,ze,b)) if y<=EDGE else (
            lerp(ze,h(TIP_CHORD,.09,0,tip),frac(y,EDGE,OUT)))
        return P(x+(f-.25)*chord,y*self.j,z+dh+lift)

    def well_depth(self,y,f):
        # Keep the outer Fowler guide below the floor of the spoiler pocket.
        return min(.242,.56*(self.point(y,f,1)-self.point(y,f)).length)
    def main_box(self):
        self.solid('Centre wing box',span(0,ROOT,14),0,1,'white','wing',nf=58)
        self.solid('Root shoulder',span(ROOT,3.607,5),0,1,'white','wing',nf=58)
        self.solid('Fixed leading root',span(3.607,4.372,7),0,SLAT,'white','wing',nf=25)
        # Inboard, glide and roll sections. Leave a deep tray and its
        # stiffeners visible rather than a second top skin under each leaf.
        limits=(4.401,7.909,11.243,KINK,18.03,21.755,25.37)
        bays=[(a+.024,b-.024) for a,b in zip(limits,limits[1:])]
        self.spar=self.spoiler_box('Wing torsion box',knots(3.607,SPLIT,72),SLAT,SPAR,'white',bays,.558,.706)
        for i,(a,b) in enumerate(bays):
            key='spoiler_'+self.tag+str(i)
            self.spoiler(key,a+.013,b-.013,.564,.702,(45,45,60,60,45,45)[i],'Interceptor')
        for y in (4.335,7.901,9.91,11.242,KINK,16.152,17.724,21.746,25.36,28.772,31.46,34.093):
            rail('Fuel access break',[self.point(y,f,1,.004) for f in span(.138,.547,31)],.006,'alloy','wing')
        for f in (.301,.526):
            rail('Box joint',[self.point(y,f,1,.003) for y in knots(3.699,34.03,58)],.004,'alloy','wing')

    def slats(self):
        # Split leading edge at the two pylon bridges, each pair of
        # telescoping carriers translates with the hinge pivot.
        limits=[(4.372,9.236),(10.564,KINK),(KINK,17.04),
                (18.36,23.938),(23.938,29.542),(29.542,EDGE)]
        for y in (9.9,17.7):
            self.solid('Pylon bridge',span(y-.66,y+.66,12),0,SLAT,'white','wing',nf=38)
        for i,(lo,hi) in enumerate(limits):
            a=lo+(.114,.096,.021,.074,.021,.021)[i]
            b=hi-(.093,.021,.073,.021,.021,.062)[i]
            k='slat_'+self.tag+str(i)
            f=SLAT-.0019
            p,q=self.point(a,f),self.point(b,f)
            joint(k,p,q-p,rad(17),'slats','wing',probe=self.point(a,0),want=(0,0,-1))
            move=.051*section((a+b)*.5)[0]
            d.RIG[k]['travel']=(move,0,-move*.204)
            self.solid('Slat',knots(a,b,22),0,f,'control','wing',k,nf=33)
            track(k,[p.lerp(q,t) for t in (.201,.799)],'slats',1)
            for h in (1,-1):
                strip('Slat leading cuff',[[self.point(y,f1,h,h*.003)
                     for f1 in span(.00001,.042,23)] for y in knots(a,b,14)],'silver','wing',k)

    def carriage(self,key,joints):
        # Two piston stages with a bore matched to the local stroke.
        travel=Vector(d.RIG[key]['travel'])
        k='rail_'+key
        u=travel.normalized()
        v=Vector((u.y,-u.x,0)).normalized()
        h=v.cross(u)
        half=travel.length/2
        slide(k,'flaps','wing',tuple(travel))
        slide('sleeve_'+key,'flaps','wing',tuple(.5*travel))
        for axis in joints:
            p=axis-Vector((0,0,.066))
            rail_socket(self.spar,p,u,half,large=True)
            rod('Track piston',p,p-u*(half+.167),.022,'chrome','wing',k,18)
            rod('Track bracket',axis,p,.027,'steel','wing',k)
            rod('Track pin',axis-v*.074,axis+v*.074,.031,'steel','wing',k,18)
            rings=[(.066,.038),(half+.163,.038),(half+.163,.027),(.066,.027),(.066,.038)]
            strip('Track sleeve',[[p-u*s+(v*cos(t)+h*sin(t))*r for t in span(0,tau,18)[:-1]]
                        for s,r in rings],'dusk','wing','sleeve_'+key,True)

    def fairing(self,key,y):
        # The fore and aft parts are separate streamlined shells. Reference
        # UR-82029, left wing photographed under the opened nose at Linz.
        def skin(name,rings,parent):
            strip(name,[[self.point(y+r*width*cos(a),f,-1,z+height*r*sin(a))
                  for a in span(0,tau,34)[:-1]]
                  for f,z,r in c.sampled(rings,.012)],'control','wing',parent,True,True)
        width=lerp(.206,.151,frac(y,4,26))
        height=lerp(.362,.245,frac(y,4,26))
        skin('Fixed track nose',[(.423,-.004,.035),(.513,-.042,.739),
             (.623,-.061,1),(.702,-.085,.902)],None)
        skin('Moving track boat',[(.733,-.106,.874),(.774,-.139,.88),
             (.86,-.179,.681),(.95,-.202,.404),(1.018,-.204,.077)],key)
        rod('Fairing lug',self.point(y,.773,-1,-.218),self.point(y,.773,-1,.044),.064,'alloy','wing',key)
        rail('Track cover seam',[self.point(y+width*.854*cos(t),.741,-1,-.113+height*.906*sin(t))
             for t in span(pi,tau,23)],.008,'steel','wing',key)

    def flaps(self):
        for i,(lo,hi) in enumerate([(3.607,KINK),(KINK,19.84),(19.84,SPLIT)]):
            a=lo+(.082 if i==0 else .026)
            b=hi-(.049 if i==2 else .026)
            k='flap_'+self.tag+str(i)
            f=SPAR+.0017
            p,q=self.point(a,f),self.point(b,f)
            joint(k,p,q-p,rad(40),'flaps','wing',probe=self.point(a,1),want=(0,0,-1))
            d.RIG[k]['travel']=(-.859,.091*self.j,-.168)
            # Airfoil-shaped shoulder sliding under the fixed aft lip.
            # Without this overlap, the full stroke showed a broad slot
            # and the front of the flap was a square slab.
            def profile(y):
                path=[]
                for h in (1,-1):
                    nose=[self.point(y,f+.074*(1-cos(v)),h*(.503+.497*sin(v)))
                          for v in span(0,pi/2,21)]
                    tail=[self.point(y,x,h) for x in span(f+.074,1,25)[1:]]
                    path+=(nose+tail)[::h]
                return path
            strip('Fowler leaf',[profile(y) for y in knots(a,b,33)],'control','wing',k,True,True)
            strip('Flap shroud',[[self.point(y,x,1,h) for h in (.005,-.008)
                 for x in span(SPAR-.001,f+.043,13)[::1 if h>0 else -1]]
                 for y in knots(lo,hi,31)],'white','wing',closed=True,caps=True)
            ys=([5.17,8.814,12.837],[15.677,18.698],[21.276,24.488])[i]
            self.carriage(k,[p.lerp(q,(y-a)/(b-a)) for y in ys])
            for y in ys:self.fairing(k,y)
            for y in span(a+.116,b-.126,9):
                rail('Flap rib',[self.point(y,x,-1,-.003)
                     for x in span(.756,.976,14)],.005,'alloy','wing',k)
            for x in (.799,.943):
                rail('Flap seam',[self.point(y,x,1,.005) for y in span(a,b,26)],.006,'alloy','wing',k)

    def roll(self):
        # Fixed lip wrapping the circular nose of the outer controls.
        F=.772
        def hinge(y,t,gap=0):
            r=(self.point(y,F,1)-self.point(y,F)).length+gap
            return self.point(y,F)+Vector((r*cos(t)*1.10,0,r*sin(t)))
        def fixed(y):
            return ([self.point(y,f,1) for f in span(SLAT,F-.02,41)]+
                   [hinge(y,v,.017) for v in span(1.115,-1.115,21)]+
                   [self.point(y,f,-1) for f in span(F-.02,SLAT,41)])
        strip('Outboard spar',[fixed(y) for y in span(SPLIT,EDGE,47)],
              'white','wing',closed=True,caps=True)
        for i,(lo,hi) in enumerate([(SPLIT,30.21),(30.21,EDGE)]):
            a,b=lo+(.17 if not i else .019),hi-(.019 if not i else .079)
            key='aileron_'+self.tag+str(i)
            p,q=self.point(a,F),self.point(b,F)
            joint(key,p,q-p,rad(22),'ailerons','wing',probe=self.point(a,1),want=(0,0,self.j))
            def section(y):
                return ([self.point(y,x,1) for x in span(1,F,24)[:-1]]+
                    [hinge(y,v) for v in span(pi/2,-pi/2,32)]+
                    [self.point(y,x,-1) for x in span(F,1,24)[1:]])
            strip('Split aileron',[section(y) for y in span(a,b,26)],'control','wing',key,True,True)
            for f in (.799,.947):
                rail('Aileron seam',[self.point(y,f,1,.005) for y in span(a,b,24)],.005,'steel','wing',key)
            for y in span(a+.375,b-.086,6):
                rod('Static wick',self.point(y,1),self.point(y,1)+Vector((-.256,0,-.014)),.009,'graphite','wing',key)

    def tip(self):
        # Fixed annular navigation lamp and the red, swept, rounded cap.
        def point(x,y,h):
            u=frac(y,EDGE,OUT)
            # Rounded leading corner and almost-straight trailing edge
            # in plan view, with a blunt end on the narrow tip chord.
            shift=.357*(1-math.sqrt(max(0.,1-u**3)))
            v=x+shift*(1-x)
            t=max(.095,math.sqrt(max(0,1-u**11)))
            return self.point(y,v,h*t)
        def ring(y):
            return [point((1-cos(v))*.5,y,h) for h in (1,-1) for v in span(0,pi,40)[::h]]
        u=.5*(EDGE+OUT)+.654
        strip('Tip rib',[ring(y) for y in span(EDGE,u,20)],'white','wingtip',closed=True,caps=True)
        strip('Vermilion tip',[ring(y) for y in span(u+.0002,OUT,24)],'red','wingtip',closed=True,caps=True)
        p=point(.013,u-.015,0)
        oval('Navigation lamp',p,(.151,.13,.075),'red' if self.j==1 else 'green','wingtip')
        oval('Strobe',point(.977,u+.417,0),(.089,.079,.036),'lamp','wingtip')
        for y in span(EDGE+.15,u+.396,6):
            rod('Static wick',point(1,y,0),point(1,y,0)+Vector((-.26,0,0)),.009,'graphite','wingtip')

    def build(self):
        self.main_box()
        self.slats()
        self.flaps()
        self.roll()
        self.tip()
