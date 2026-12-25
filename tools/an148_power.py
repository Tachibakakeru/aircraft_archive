"""D-436-148 installation, standard specification 06-12, 71-01.
Casing, accessory distribution, intake and fixed cascade drawn from the
UR-NTA, Antonov Jets and Redstar photos. Count and twist of the fan row,
pipe routings and opening angles are visual estimates, not shop data.
"""
from an148_gear import *
from build_an8 import rail

INTAKE=6.467
HEIGHT=2.449
CENTRES=4.19
R=.679
DISK=.82
BLADES=36
PROFILE=[(.191,.883,.896,-.914),(.457,.921,.919,-.989),
         (.913,.944,.925,-1.039),(1.34,.957,.917,-1.051),
         (1.85,.954,.896,-1.045),(2.513,.932,.851,-.987),
         (2.992,.901,.792,-.884),(3.39,.828,.731,-.819),
         (3.993,.705,.621,-.699)]
RANGE=.558

class D436:
    def __init__(self,j,side):
        self.side=side
        self.Y=j*CENTRES

    def loc(self,x,y=0,z=0):
        return P(INTAKE+x,self.Y+y,HEIGHT+z)

    def p(self,x,r,t):return self.loc(x,r*sin(t),r*cos(t))

    def skin(self,x,t,dz=0):
        r,top,low=c.profile(PROFILE,x)
        return self.loc(x,(r+dz)*sin(t),.5*(top+low)+(.5*(top-low)+dz)*cos(t))

    def lathe(self,name,steps,m,k=None,count=76):
        strip(name,[[self.p(x,r,t) for t in span(0,tau,count)[:-1]] for x,r in steps],m,'engine',k,True)

    def cap(self,name,a,b,lo,hi,m,k=None,gap=0,n=14,cnt=32):
        strip(name,[[self.skin(x,t,gap) for t in span(lo,hi,cnt)] for x in span(a,b,n)],m,'engine',k)

    def lip(self):
        # Rounded, continuous intake, anodised lip and absorbing wall.
        self.lathe('Inlet liner',[(.05,.699),(.113,.684),(.195,.677),
             (.326,.674),(.541,.684),(.764,.691),(.846,.692)],'dusk')
        def lip(t,f):
            u=.5-.5*cos(f*pi)
            v=self.p(.051,.699,t).lerp(self.skin(.191,t),u)
            v.x+=.103*sin(f*pi)
            return v
        strip('Inlet rim',[[lip(t,f) for t in span(0,tau,94)[:-1]] for f in span(0,1,26)],'alloy','engine',None,True)
        self.cap('Inlet outer barrel',.191,.623,0,tau,'white',cnt=80)
        self.cap('Cowl break',.618,.631,0,tau,'slate',gap=-.009,cnt=80)
        for j in (-1,1):
            self.cap('Intake stripe',.191,.623,j*1.44,j*1.494,'ocean',gap=.002,n=6,cnt=3)
        for i in range(24):
            t=tau*i/24
            rod('Lip rivet',self.skin(.211,t,-.002),self.skin(.211,t,.003),.004,'steel','engine',None,8)

    def fan(self):
        k='d436_'+self.side
        c.rotor(k,self.loc(DISK),137)
        self.lathe('D436 cone',[(.307+.547*f,.004+.201*(1-(1-f)**1.53))
                   for f in span(0,1,27)],'steel',k)
        self.lathe('Cone rim',[(.785,.199),(.804,.206),(.864,.208)],'slate',k)
        self.lathe('Fan hub',[(.854,.197),(.897,.212),(1.026,.236),(1.033,.005)],'blade',k)
        for t in span(0,tau,12)[:-1]:
            rod('Hub screw',self.p(.829,.206,t),self.p(.829,.213,t),.006,'graphite','engine',k,9)
        # Swept, twisted foils with separate bright leading edges.
        def blade(i,r,f,v):
            t=tau/BLADES*(i+.218*r**1.9+(.827-.108*r)*f+.078*sin(pi*f))
            x=DISK+.057-.127*r+.057*r*r+(.123+.047*r)*f-.016*sin(pi*f)
            return self.p(x+v*(.0011+.008*sin(pi*f)),mix(.194,R,r),t)
        for name,m,a,b,n in [('Fan edge','alloy',0,.065,2),('Fan blade','slate',.065,1,9)]:
            vs,fs=[],[]
            for i in range(BLADES):
                ofs=len(vs)
                vs.extend(blade(i,r,f,v) for r in span(0,1,12) for v in (0,1)
                   for f in span(a,b,n)[::1-2*v])
                fs.extend(tuple(ofs+h for h in quad) for quad in grid_faces(13,2*(n+1)))
            mesh(name,vs,fs,m,'engine',k)
        self.lathe('Midspan shroud',[(.86,.467),(.88,.466),(.88,.473),(.86,.473),(.86,.467)],'steel',k)
        self.lathe('Splitter',[(1.062,.001),(1.064,.233),(1.184,.289),(1.713,.341),
                (2.016,.363),(2.635,.365),(3.194,.362)],'graphite')
        for t in span(0,tau,47)[:-1]:
            strip('Stator',[[self.p(x,r,t+a) for x,a in [(1.076,.038),(1.113,.013),(1.208,-.02)]]
                  for r in (.235,.707)],'blade','engine')
        self.lathe('Duct baffle',[(1.461,.286),(1.466,.71)],'gasket')

    def accessories(self):
        # Fixed engine case below both half-barrels. These internal parts
        # stay in place when lifting a maintenance panel.
        self.lathe('Powerplant fan housing',[(.662,.705),(.81,.723),(.907,.737),
                     (1.239,.721),(1.416,.718),(1.783,.719)],'steel')
        for a,b in [(.715,.751),(.832,.869),(1.216,1.244),(1.414,1.442),(1.72,1.751)]:
            self.lathe('Powerplant flange',[(a,.71),(a,.752),(b,.752),(b,.71)],'alloy')
        self.lathe('Powerplant gearbox ring',[(1.36,.722),(1.392,.759),(1.624,.776),
                   (1.734,.747)],'turquoise')
        for i in range(42):
            t=i*tau/42
            rod('Powerplant fastener',self.p(.815,.744,t),self.p(.837,.744,t),.007,'graphite','engine',None,8)
        for j in (-1,1):
            for i in range(4):
                x=1.004+i*.085
                path=[self.p(x+.025*sin(t*3),.767+i*.006,t*j) for t in span(.224,2.753,35)]
                rail('Powerplant feed',path,.008,'brass' if i==1 else 'alloy','engine')
            for i in range(3):
                t=j*(1.214+.043*i)
                rail('Powerplant pipe',[self.p(x,r,t+q*j) for x,r,q in
                    [(.794,.746,.23),(.918,.83,.184),(1.186,.842,.192),
                     (1.228,.841,.143),(1.296,.846,.037),(1.365,.841,0),(1.606,.789,0)]],.011,'chrome','engine')
            for a,b,t,r in [(.945,1.623,2.851,.088),(1.207,1.669,2.588,.071),
                    (1.336,1.594,1.767,.036),(.96,1.29,1.925,.049),(1.438,1.635,.927,.042)]:
                point=lambda x:self.p(x,.819,t*j)
                rod('Powerplant accessory',point(a),point(b),r,'turquoise','engine',None,24)
                rod('Powerplant cap',point(a-.014),point(a+.019),r*1.047,'steel','engine')
                rod('Powerplant pipe union',point(b),self.p(b,.74,t*j),.016,'alloy','engine')
            for t in (.84,1.92,2.97):
                rod('Powerplant harness',self.p(1.51,.794,j*t),self.p(1.517,.826,j*t),.018,'red','engine')
        for j in (-1,1):
            self.cap('Fixed hinge beam',.623,1.843,0,.228*j,'ice',cnt=9)
            self.cap('Lower latches',.623,1.843,3.076*j,pi*j,'ice',cnt=4)
            k='access_'+self.side+('a' if j==1 else 'b')
            hinge=self.skin(1.184,j*.236,.023)
            joint(k,hinge,XAX,rad(78*j),'engine_access','engine')
            for h,m in [(0,'white'),(-.016,'liner')]:
                self.cap('Fan cowl',.634,1.836,j*.236,j*3.066,m,k,h,cnt=46)
            self.cap('Cowl stripe',.634,1.836,1.44*j,1.494*j,'ocean',k,.002,cnt=3)
            for t in (.236,3.066):
                strip('Cowl edge',[[self.skin(x,t*j,h) for h in (0,-.016)]
                      for x in span(.634,1.836,17)],'alloy','engine',k)
            for x in (.634,1.836):
                strip('Barrel rib',[[self.skin(x,t*j,h) for h in (0,-.016)]
                       for t in span(.236,3.066,46)],'alloy','engine',k)
            for x in (.791,1.224,1.67):
                rod('Link pin',self.skin(x-.06,.236*j,.011),self.skin(x+.06,.236*j,.011),.013,'alloy','engine',k)
                rod('Quick release',self.skin(x-.042,j*2.919,.006),self.skin(x+.042,j*2.919,.006),.015,'steel','engine',k)


    def reverse(self):
        # The movable barrel reveals a fixed annular grid. Twelve blocker
        # doors pivot in the bypass stream, not through the core nozzle.
        s='sleeve_'+self.side
        joint(s,self.loc(1.85),XAX,0,'reverse','engine')
        d.RIG[s]['travel']=(-RANGE,0,0)
        for h,m in [(0,'white'),(-.025,'dusk')]:
            self.cap('Reverser shell',1.864,3.383,.272,tau-.272,m,s,h,21,76)
        for x in (1.864,3.383):
            strip('Sleeve lip',[[self.skin(x,t,h) for h in (0,-.025)]
                      for t in span(.272,tau-.272,76)],'alloy','engine',s)
        for j in (-1,1):
            strip('Sleeve tongue',[[self.skin(x,j*.272,h) for h in (0,-.025)]
                for x in span(1.864,3.383,21)],'steel','engine',s)
            self.cap('Sleeve stripe',1.864,3.383,j*1.44,j*1.494,'ocean',s,.002,16,3)
        self.cap('Pylon rail',1.843,3.396,-.256,.256,'ice',cnt=12)
        # Close the annular frame behind the forward doors; opening
        # the reverser should not expose the accessory case through it.
        strip('Frame web',[[self.p(1.848,.787,t),self.skin(1.848,t,-.004)]
              for t in span(0,tau,92)[:-1]],'slate','engine',None,True)
        strip('Forward bulkhead',[[self.p(.625,.688,t),self.skin(.625,t,-.006)]
              for t in span(0,tau,92)[:-1]],'alloy','engine',None,True)
        self.cap('Reverser break',1.843,1.852,0,tau,'alloy',gap=-.008,n=2,cnt=78)
        self.lathe('Hot nozzle',[(3.107,.045),(3.117,.369),(3.538,.387),(4.102,.366),
                      (4.584,.307),(4.584,.282),(4.17,.324),(3.65,.316)],'steel')
        self.lathe('Tail pipe',[(3.655,.324),(3.652,.008)],'gasket')
        self.lathe('Cone',[(3.65,.162),(4.002,.153),(4.349,.035),(4.382,.008)],'dusk')
        self.lathe('Bypass nozzle',[(2.613,.686),(3.135,.694),(3.383,.681),
                  (3.882,.636),(3.911,.618),(3.835,.59),(3.118,.649),(2.61,.677)],'alloy')
        self.lathe('Tail collar',[(2.715,.68),(2.769,.783),(3.169,.738),(3.346,.702),(3.394,.664)],'dusk')
        self.lathe('Bypass leading wall',[(1.749,.691),(1.819,.714),(1.868,.744),(1.874,.803),(1.813,.836)],'dusk')
        self.lathe('Collector lip',[(2.514,.69),(2.56,.784),(2.564,.794),(2.655,.794),
                        (2.704,.784),(2.722,.691)],'steel')
        # Vane rings, axial dividers and pressure doors.
        for x in span(1.92,2.51,17):
            self.lathe('Cascade louvre',[(x,.725),(x-.014,.77),(x-.029,.811),(x-.026,.818)],
                     'zinc',count=84)
        for t in span(0,tau,48)[:-1]:
            strip('Cascade rib',[[self.p(x,r,t+u) for (u,r) in [(-.006,.73),(-.006,.818),(.006,.818),(.006,.73)]]
                  for x in (1.876,2.537)],'zinc','engine',None,True,True)
        for i in range(12):
            t=tau*(i+.5)/12
            k='blocker_'+self.side+str(i)
            axis=Vector((0,cos(t),-sin(t)))
            p=self.p(2.555,.682,t)
            joint(k,p,axis,rad(63),'reverse','engine')
            def ring(x,r,w):
                return [self.p(x,r+h,t+u*w) for h,sg in ((0,1),(-.009,-1)) for u in span(-1,1,9)[::sg]]
            strip('Blocker door',[ring(x,.68,mix(.25,.135,(2.551-x)/.321))
                  for x in span(2.232,2.551,11)],'control','engine',k,True,True)
            rod('Blocker axle',p-.071*axis,p+.071*axis,.011,'steel','engine',k)
            strip('Duct shield',[ring(x,.701,.257) for x in (1.827,2.228)],'steel','engine',None,True,True)
    def pylon(self):
        # Two suspension stations tied into the forward spar. The shallow
        # after fairing follows the pressure surface below the wing.
        profile=[(.229,.014,.915,.934),(.396,.104,.903,1.056),(.686,.147,.889,1.181),
                 (1.286,.18,.884,1.254),(2.23,.191,.837,1.304),(2.72,.173,.806,1.306),(3.295,.169,.703,1.328),
                 (3.916,.153,.66,1.383),(4.413,.142,.774,1.37),(5.235,.075,1.012,1.323),
                 (5.556,.017,1.186,1.262)]
        def rib(x):
            w,b,a=c.profile(profile,x)
            return [self.loc(x,w*math.copysign(abs(sin(t))**.68,sin(t)),.5*(a+b)+.5*(a-b)*math.copysign(abs(cos(t))**.66,cos(t))) for t in span(0,tau,40)[:-1]]
        strip('Pylon',[rib(x) for x in span(.229,5.556,73)],'white','engine',None,True,True)
        for x in (1.833,3.488):
            line=rib(x)
            rail('Pylon seam',line+[line[0]],.005,'alloy','engine')

def install(engine_type=D436):
    d.M['zinc']=c.material('Grid primer',(.505,.487,.159),.315)
    d.M['turquoise']=c.material('Case paint',(.094,.288,.366),.26)
    for j,t in SIDES:
        fan=engine_type(j,t)
        fan.lip()
        fan.fan()
        fan.accessories()
        fan.reverse()
        fan.pylon()
