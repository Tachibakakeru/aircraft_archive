"""Schleicher AS 33 Me, 18 m self-launcher, 35 kW electric drive.
AS 33 three-view + AS 33 Me flight pictures and TCDS EASA.A.656 issue 5.
"""
from racing_glider import *

class AS33(Racer):
    moving_panel=True
    area=10.
    L,span,tiers=6.5,18.,4
    wheels=(1.933,.175,5.971,.084)
    tailz,tailw=.566,.034
    leg=(1.697,2.542,.123,1.959,.533,104)
    deck=.827
    body=[(0,.023,.518,.565,.54),(.045,.077,.481,.602,.548),
          (.167,.142,.426,.664,.582),(.371,.207,.361,.749,.662),
          (.461,.229,.337,.781,.649),(.586,.253,.305,.821,.606),
          (.773,.285,.274,.88,.577),(1.042,.318,.248,.955,.585),
          (1.301,.332,.249,1.008,.606),(1.577,.328,.27,1.039,.661),
          (1.813,.308,.31,1.049,.753),(1.982,.28,.343,1.044,.792),
          (2.256,.256,.4,1.011,.802),(2.689,.214,.453,.95,.773),
          (3.013,.188,.471,.896,.721),(3.522,.167,.481,.827,.683),
          (3.86,.165,.482,.798,.66),(4.143,.161,.493,.774,.652),
          (4.516,.147,.52,.752,.628),(4.954,.103,.546,.711,.631),
          (5.46,.075,.561,.698,.628),(5.825,.069,.567,.742,.631),
          (6.1,.065,.57,.756,.631),(6.166,.052,.581,.717,.631)]
    plan=[(0,1.855,.699),(.388,1.855,.69),(2.468,1.874,.668),
          (4.967,1.92,.583),(6.4,1.982,.487),(7.534,2.043,.38),
          (8.61,2.118,.251),(8.833,2.148,.192),(9.0,2.453,.058)]
    @lru_cache(maxsize=5000)
    def section_at(self,y):
        le,ch=c.profile(self.plan,y)
        d=.00634*min(1,(9-y)/.45)
        return le-d,ch+d,.798+.0541*y,.143-.029*(y/9)**2,.0185,.031-.033*(y/9)**2
    def wing_pair(self):
        for j,tag in SIDES:
            a,b,h=.315,4.996,8.823
            def jointx(y):
                return 2.384+.0005*y if y<=b else 2.384+.0005*b-.023*(y-b)
            def back(y):return jointx(y)-(.013 if y<=b else .007)
            le=lambda y:self.section_at(y)[0]
            bx=lambda y:2.149+.018*(y-1.818)
            self.braked_box(j,tag,span(.205,b,63),1.861,3.64,bx,.033,62,.044,back)
            self.panel_strip('Wing root',j,span(.209,a-.004,5),back,lambda y:sum(self.section_at(y)[:2]))
            self.panel_strip('Outer spar',j,span(b,h,52),le,back,n=28)
            self.flaperon(j,tag,0,a,b,jointx,48,6,3)
            self.flaperon(j,tag,1,b,h,jointx,12,21,12,True)
            # Neutral through the first part of positive camber, then the
            # inboard panel accelerates to the high-drag landing position.
            d.RIG['camber_'+tag+'0']['motion']=[(0,0),(.62,.125),(1,1)]
            d.RIG['camber_'+tag+'1']['motion']=[(0,0),(.62,.5),(1,1)]
            x,ch,z,*_=self.section_at(h)
            self.winglet(j,[(0,h,x,ch,z),(.069,8.901,2.162,.182,z+.014),
                        (.155,8.957,2.186,.169,z+.054),(.201,8.97,2.192,.166,z+.102),
                        (.411,8.98,2.244,.149,z+.321),(.59,8.991,2.346,.104,z+.498),
                        (.654,8.995,2.408,.058,z+.561),(.693,8.998,2.475,.013,z+.589)])
            strip('Root cuff',[[self.section(y,le(y)+self.section_at(y)[1]*q,j,
                     (1+.362*(1-v)**3)) for q in span(.012,.696,33)]
                     for v in span(0,1,9) for y in [.242+.211*v]],'white','wing')
        self.anchor.update(wing=self.section(3.31,2.096,-1,1),wingtip=self.p(2.278,-8.974,1.61))

    def cabin_shell(self):
        self.pod(.395,1.812,6.166,(2.552,4.563,.139))
        p=self.p
        self.hood('hood_0',.399,1.805,p(.397,0,.765),Y,79,vent=(.801,1.072))
        self.cabin(.396,1.812,.382,.13)
        self.seat(1.32,.414,.177,.704)
        self.panel(.734,.671,.164,'hood_0',True)
        for j in (-1,1):
            strut('Instrument stay',p(.509,j*.209,.65),p(.701,j*.138,.703),.009,'slate','cockpit','hood_0')
            strut('Pedal',p(.479,.065*j,.433),p(.479,.125*j,.433),.012,'steel','cockpit')
        self.anchor.update(fuselage=p(3.958,-.154,.639),cockpit=p(1.216,-.278,.684),
                           windshield=p(.862,0,.9))
        d.M['emerald']=c.material('emerald',(.035,.291,.195),.16)
        for j in (-1,1):
            def at(s,t):return self.shell(s,j*t+(pi if j<0 else 0),.002)
            for v,h,col in [(-.169,.077,'emerald'),(-.241,.029,'emerald')]:
                strip('Pinstripe',[[at(s,v+d*h*min(1,(s-.131)/.6)-.198*math.exp(-((s-.423)/.315)**2))
                     for d in (0,1)] for s in span(.131,1.855,52)],col,'fuselage')
            self.mark('AS 33 Me',lambda u,v:at(1.527+.392*(u-.5)*j,.116*v-.12),'white')
            strip('Arrowhead',[[at(1.827+.16*u,-.17+(1-u)*h) for h in [0,.31]] for u in span(0,1,14)],'emerald','fuselage')

    def tail(self):
        fin,_=self.empennage(.662,1.732,6.179,6.252,.586,.407,.309,.244,2.259,
                              6.15,27,.331,.196,.112)
        for j in (-1,1):
            def mark(u,v):
                h=.326+.211*v
                q,ch=fin(h)
                f=.501+.718*(u-.5)*j
                return q+F*((.25-f)*ch)+j*Y*(ch*d.naca(f,.14)+.002)
            self.mark('33',mark,'charcoal','vstab')

    def electric(self):
        # AS 33 Me flight photo DSC02679 and AS 34 Me shared system:
        # a short ventilated motor supported at the head of a twin yoke.
        o=self.p(2.786,0,.686)
        m=o+1.135*U
        joint('mast',o,Y,rad(-94),'mast','engine',motion=[(0,0),(.774,1),(1,1)])
        def cylinder(name,a,b,r,mat,j='mast',n=36):
            rod(name,m+F*a,m+F*b,r,mat,'engine',j,n)
        rod('Pedestal',o-.121*Y,o+.121*Y,.021,'steel','engine','mast',22)
        for j in [-1,1]:
            foot=o+j*Y*.09
            top=m-.061*F+Y*(.022*j)-U*.055
            rail('Drive support',[foot,foot+.469*U-.017*F,foot+.871*U-.047*F,
                  top-.069*U-Y*(.022*j),top],.013,'silver','engine','mast')
            strut('Brace',foot+.364*U-.014*F,foot+.344*U-.043*F,.008,'steel','engine','mast')
            strut('Pedestal plinth',foot+j*.025*Y,foot+j*.062*Y,.023,'slate','engine')
            rail('Supply',[m+F*x+j*Y*y+U*z for x,y,z in
                          [(-.041,.031,.028),(-.059,.04,.021),(-.065,.042,.008),
                           (-.069,.028,-.027),(-.055,.012,-.071)]],.005,'orange','engine','mast')
            strut('Vent support',foot,foot+.245*U-F*.009,.008,'steel','engine','mast')
        rod('Crossbar',o+.433*U-.017*F-Y*.093,o+.433*U-.017*F+Y*.093,.011,'silvergrey','engine','mast')
        cylinder('End bell',-.071,-.023,.041,'rubber')
        cylinder('Cooling plate',-.043,.019,.092,'charcoal',n=52)
        cylinder('Front ring',.019,.036,.096,'steel',n=52)
        for angle in span(0,tau,36)[:-1]:
            r=Y*cos(angle)+U*sin(angle)
            strut('Cooling fin',m+r*.048-F*.042,m+r*.089-F*.042,.003,'sole','engine','mast')
            for x in (-.027,-.009,.009):
                nut(m+r*.092+F*x,r,.0027,'rubber','engine','mast')
        cylinder('Shaft',.036,.085,.022,'silvergrey')
        p=m+.102*F
        joint('prop',p,F,0,None,'engine','mast')
        d.RIG['prop']['rpm']=3750
        cylinder('Flange',.074,.132,.054,'silver','prop')
        oval('Spinner',p+F*.028,(.042,.052,.052),'white','engine','prop')
        for j in [-1,1]:
            rows=[]
            for a in span(0,1,38):
                r=.029+.571*a
                chord=.041+.079*sin(a*pi*.806)**.73
                if a>.79:chord*=math.sqrt(max(.001,1-((a-.79)/.21)**2))
                b=rad(54-37*a**.563)
                v=j*Y*cos(b)+F*sin(b)
                n=F*cos(b)-j*Y*sin(b)
                q=p+j*(U*r-Y*(.009*a*a))
                rows.append([q+v*(chord*(f-.49))+n*chord*h for t in span(0,tau,26)[:-1]
                       for f in [(1-cos(t))*.5] for h in [(1 if t<pi else -1)*d.naca(f,.137)]])
            strip('AS2F1 blade',rows,'white','engine','prop',True,True)
        self.anchor['engine']=m

def build(stage):
    g=AS33(stage)
    g.cabin_shell()
    g.electric()
    g.wing_pair()
    g.tail()
    opts=g.park()
    g.finish('as33me','Schleicher AS 33 Me / 18 m',engines=1,propellerBlades=2,**opts)
