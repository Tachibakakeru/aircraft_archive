"""An-124-100, D-18T installation. X points forward, Z up.
The intake station, outer shell, mount and reverser travel are reconstructed
from photographs and the three-view. Not maintenance data.
"""
from airframe_parts import *
from ruslan_gear import X,P,XAX,rail

# Centre distances from §1.2, approximate lip stations from Antonov.
PODS=[(9.90,20.116,3.655),(17.70,24.541,2.89)]
LIP=.884
JOINT=2.793
OUTER=1.474
CUT=1.244
CYLINDER=[(.224,1.401),(.449,1.434),(.884,1.46),(1.912,1.474),(2.793,1.465)]
BYPASS=[(2.817,1.464),(3.212,1.456),(3.81,1.399),(4.231,1.329),(4.477,1.274)]
class D18:
    def __init__(self,j,tag,i):
        self.j=j
        self.name=tag+str(i)
        self.y,self.s,self.z=PODS[i]
        self.y*=j
    def polar(self,x,r,t):
        return P(self.s+x,self.y+r*cos(t),self.z+r*sin(t))
    def centre(self,x):
        return P(self.s+x,self.y,self.z)
    def shell(self,name,profile,m,key=None,n=72):
        strip(name,[[self.polar(x,r,t) for t in span(0,tau,n)[:-1]]
                   for x,r in profile],m,'engine',key,True)
    def fan(self):
        k='d18_'+self.name
        c.rotor(k,self.centre(1.19),129)
        self.shell('Spinner nose',[(.496,.004),(.512,.019),(.578,.046),(.775,.145),
                  (.989,.246),(1.086,.269)],'alloy',k)
        self.shell('Spinner drum',[(1.085,.269),(1.11,.282),(1.176,.292),
                 (1.258,.348),(1.442,.371),(1.483,.362),(1.483,.008)],'blade',k)
        self.shell('Spinner fasteners',[(1.126,.288),(1.136,.291)],'silver',k)
        # One solid, twisted airfoil per blade. Combine strips sharing
        # a material to keep the black shadow behind the rotating row.
        step=tau/33
        def at(i,b,c0,back=0):
            r=.299+.866*b
            pitch=.185*b**1.783+(.806-b*.132)*c0+.084*sin(pi*c0)
            x=1.195-b*.179+c0*(.224+.087*b)+.056*b*b-.047*sin(pi*c0)
            return self.polar(x+back*(.0028+.0135*sin(pi*c0)),r,(i+pitch)*step)
        for front in (False,True):
            verts,faces=[],[]
            for i in range(33):
                ids=len(verts)
                for b in span(0,1,10):
                    for h in (0,1):
                        for u in (span(0,.078,2) if front else span(.078,1,8))[::1 if h==0 else -1]:
                            verts.append(at(i,b,u,h))
                faces.extend(tuple(ids+v for v in f) for f in grid_faces(11,6 if front else 18))
            mesh('Blade leading edge' if front else 'D18 fan airfoil',verts,faces,
                   'silver' if front else 'blade','engine',k)
        self.shell('Blade snubber',[(1.148,.857),(1.219,.857),(1.22,.868),(1.148,.868),(1.148,.857)],'steel',k)
        # Fixed exit guide vanes, masked at the centre by the rotor.
        verts,faces=[],[]
        for a in span(0,tau,42)[:-1]:
            i=len(verts)
            for r in (.349,1.188):
                for x,t in ((1.56,0),(1.813,.106),(1.832,.11),(1.558,.015)):
                    verts.append(self.polar(x,r,a+t+.031*r*r))
            faces.extend(tuple(i+v for v in f) for f in grid_faces(2,4))
        mesh('Bypass stator',verts,faces,'graphite','engine')
        self.shell('Inner diffuser',[(1.50,.004),(1.51,.389),(1.712,.486),(2.173,.658),
                   (2.65,.685),(3.234,.646),(4.11,.627),(4.84,.505)],'graphite')
        self.shell('Compressor shadow',[(1.857,.486),(1.86,1.197)],'dark')
    def inlet(self):
        # A toroidal lip leads to the throat, the fan has a 2.33 m diameter.
        self.shell('Rolled intake lip',[(.365,1.203),(.197,1.224),(.102,1.242),
            (.041,1.257),(.009,1.277),(0,1.302),(.005,1.333),(.027,1.355),
            (.06,1.372),(.131,1.387),(.224,1.401)],'chrome',n=96)
        self.shell('Air inlet',c.sampled(CYLINDER[:3],.046),'white',n=96)
        self.shell('Acoustic lining',[(.362,1.204),(.72,1.19),(1.011,1.181),(1.522,1.184),
                  (1.923,1.186),(2.394,1.147),(2.872,1.042)],'steel',n=96)
        for x,r in ((.403,1.202),(.739,1.19),(.987,1.18)):
            self.shell('Acoustic joint',[(x,r-.002),(x+.01,r-.002)],'slate')
        self.shell('Lip flange',[(.883,1.46),(.883,1.237),(.734,1.203)],'steel')
        self.shell('Fan casing',[(.89,1.25),(1.17,1.263),(1.608,1.243),
                (2.212,1.214),(2.664,1.177),(2.79,1.183)],'steel')
        for u,h in [(1.01,1.282),(1.338,1.283),(1.601,1.267),(1.917,1.256),
                    (2.104,1.253),(2.401,1.242),(2.561,1.212)]:
            self.shell('Case band',[(u-.02,h-.041),(u-.015,h),(u+.014,h),(u+.02,h-.041)],'chrome',n=48)
        for i in range(16):
            t=(i+.45)*tau/16
            r=1.294-i%3*.017
            rail('Service pipe',[self.polar(x,h,t+v) for x,h,v in
              [(.918,1.226,0),(.99,1.303,0),(1.277,1.328,0),(1.542,1.306,.145),
               (1.807,1.302,.166),(2.11,r+.027,.22),(2.514,r+.008,.243),
               (2.713,r-.012,.267),(2.777,1.205,.311)]],
               .022 if i%3 else .015,('chrome','dusk','steel','gold')[i%4],'engine')
            p,q=self.polar(1.632,1.304,t+.151),self.polar(1.699,1.304,t+.159)
            rod('Line coupling',p,q,.037,'slate','engine',n=10)
        for t in (.25,pi-.25):
            body=self.polar(2.233,1.264,t)
            oval('Starter casing',body,(.22,.094,.108),'dusk','engine')
        for side in (1,-1):
            # Auxiliary harness, clamps and inspection ports below the oil lines.
            def port(u,r,t):
                return self.polar(u,r,t if side>0 else pi-t)
            for a in (-.56,-.65):
                rail('D18 return pipe',[port(u,r,a+dt) for u,r,dt in
                    [(1.23,1.26,0),(1.36,1.349,0),(1.89,1.352,-.10),(2.44,1.319,-.10),(2.52,1.19,0)]],
                    .017,'gold','engine')
                for u in (1.94,2.254):
                    rod('Return union',port(u,1.344,a-.10),port(u+.076,1.338,a-.10),.029,'slate','engine')
            for a in (.64,.76,.88):
                rod('Service plug',port(1.71,1.22,a),port(1.71,1.34,a),.061,'chrome','engine')
                rod('Plug hex',port(1.71,1.34,a),port(1.71,1.357,a),.039,'seal','engine',n=6)
    def stripe(self,side,lo,hi,key=None,profile=CYLINDER):
        # Historic blue cheat line follows each moving panel separately.
        for d0,d1,m in [(-.053,.053,'letters'),(.069,.091,'decal'),(-.091,-.069,'decal')]:
            strip('Pod stripe',[[self.polar(x,c.profile(profile,x)[0]+.008,
                  a if side==1 else pi-a) for a in span(d0,d1,4)] for x in span(lo,hi,20)],m,'engine',key)

    def door(self,j):
        a,b=LIP+.011,JOINT-.009
        mn=-pi/2+.012
        mx=CUT-.013
        def coord(x,t,h=0):
            return self.polar(x,c.profile(CYLINDER,x)[0]+h,t if j==1 else pi-t)
        pivot=self.polar(a,1.497,mx if j==1 else pi-mx)
        k='cowl_'+self.name+('P' if j==1 else 'S')
        joint(k,pivot,XAX,rad(62)*j,'fan_cowl','engine')
        arc=span(mn,mx,45)
        strip('Fan cowl',[[coord(x,t) for t in arc]+[coord(x,t,-.031) for t in reversed(arc)]
                for x in span(a,b,16)],'white','engine',k,True,True)
        for x in (1.031,1.655,2.531):
            rail('Acoustic rib',[coord(x,t,-.037) for t in span(mn+.022,mx-.027,32)],.017,'alloy','engine',k)
        for x in (.981,1.42,2.143,2.541):
            rod('Cowl latch',coord(x,mn+.069,.003),coord(x+.104,mn+.069,.003),
                .019,'steel','engine',k,n=12)
        self.stripe(j,.271,.879)
        self.stripe(j,a,b,k)
        for x in (1.026,1.731,2.31):
            rod('Cowl hinge',pivot+Vector((a-x,0,0)),pivot+Vector((a-x-.17,0,0)),
                .021,'alloy','engine',k)
        rail('Cowl seam',[coord(1.585,t,.005) for t in arc],.006,'alloy','engine',k)
        for i in range(6):
            x=2.401+.04*i
            rail('Cowl vent',[coord(x+.015*v,-.371+.061*v,.002) for v in (0,1)],.011,'dusk','engine',k)

    def exhaust(self):
        # Concentric sliding fan duct and a fixed grille. In the open
        # state the cascade is seen from the sides, not the hot core.
        rev='cascade_'+self.name
        amount=.586
        slide(rev,'reverse','engine',(-amount,0,0))
        self.shell('Fan rear frame',[(JOINT,1.139),(JOINT,1.465),(2.81,1.465),(2.81,1.351)],'steel')
        self.shell('Cascade throat',[(2.779,1.041),(2.835,1.266),(3.687,1.243),
                   (3.926,1.212),(4.433,1.177)],'graphite')
        for i in range(10):
            x=2.858+.062*i
            self.shell('Reverse guide',[(x+.047,1.249),(x,1.329),(x+.017,1.329),
                     (x+.059,1.249)],'steel',n=56)
        for t in span(0,tau,36)[:-1]:
            rod('Cascade web',self.polar(2.806,1.309,t),self.polar(3.506,1.309,t),
                .021,'alloy','engine',n=8)
        # Translating sleeve leaves a fixed bridge at the pylon.
        arc=span(1.836,2*pi+1.305,91)
        profile=c.sampled(BYPASS,.088)+[(4.477,1.243),(4.141,1.277),
                    (3.779,1.318),(3.53,1.36),(3.338,1.366),(2.817,1.395)]
        strip('Reverse sleeve',[[self.polar(x,r,t) for x,r in profile] for t in arc],'white','engine',rev,True,True)
        for j in (-1,1):self.stripe(j,2.818,4.434,rev,BYPASS)
        strip('Cold nozzle',[[self.polar(x,r,u) for u in arc]
               for x,r in [(4.38,1.303),(4.48,1.277),(4.483,1.247)]],'steel','engine',rev)
        self.shell('Mixer liner',[(2.815,1.053),(3.101,1.061),(3.619,1.11),
                   (4.061,1.167),(4.439,1.172),(4.443,1.207)],'slate')
        self.shell('Core nozzle',[(3.835,.617),(4.228,.618),(4.674,.566),(4.948,.527),
                   (5.439,.462),(5.492,.433),(5.491,.411),(5.147,.442)],'dusk')
        self.shell('Hot rim',[(5.456,.455),(5.502,.434),(5.502,.412)],'steel')
        self.shell('Turbine cone',[(5.184,.443),(5.184,.217),(5.349,.19),
                   (5.621,.114),(5.896,.018),(5.896,.001)],'blade')
        for a in span(0,tau,12)[:-1]:
            rod('Nozzle strut',self.polar(3.95,.588,a),self.polar(4.19,1.196,a),.022,'dusk','engine',n=9)

    def mount(self,w):
        # The movable sleeve wraps around the keel. The upper fairing
        # continues aft to the lower wing skin, following the anhedral.
        strip('Fixed pylon saddle',[[self.polar(x,r,t) for t in span(CUT,pi-CUT,29)]
              for x,r in c.sampled(CYLINDER+[(2.812,1.461)],.094) if x>=.82],'white','engine')
        strip('Upper reverser beam',[[self.polar(x,r,t) for t in span(1.313,1.828,18)]
              for x,r in [(2.82,1.464),(3.441,1.437),(4.25,1.336),(4.485,1.266),
                          (5.143,1.193)]],'white','engine')
        le=X(w.point(abs(self.y),0).x)-self.s
        z0=w.point(abs(self.y),.096,-1).z-self.z
        tip=w.point(abs(self.y),.33,-1).z-self.z
        web=[(1.095,1.351,1.429,.045),(1.876,1.325,1.603,.162),
           (2.842,1.329,2.073,.216),(le-.643,1.312,z0-.296,.302),
           (le+.161,1.312,z0+.223,.331),(le+.783,1.25,z0+.283,.332),
           (le+1.692,1.13,tip+.253,.315),(le+2.484,1.643,tip+.192,.277),
           (le+3.386,tip-.366,tip+.102,.189),(le+3.867,tip-.011,tip+.053,.024)]
        def rib(x,low,hi,b):
            return [P(self.s+x,self.y+b*math.copysign(abs(cos(t))**.733,cos(t)),
                     self.z+.5*(low+hi+(hi-low)*math.copysign(abs(sin(t))**.817,sin(t))))
                     for t in span(0,tau,46)[:-1]]
        strip('Swept pylon',[rib(*row) for row in c.sampled(web,.123)],'white','engine',closed=True,caps=True)
        for x in (le-.791,le+1.74,le+2.535):
            rail('Mount break',rib(x,*c.profile(web,x)),.007,'steel','engine')
    def build(self,w):
        self.inlet()
        self.fan()
        for j in (-1,1):self.door(j)
        self.exhaust()
        self.mount(w)
