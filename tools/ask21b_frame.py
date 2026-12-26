"""ASK 21 B trainer, Schleicher three-view 21B-3SA and MM §§1.4, 2.3, 3.
Design attitude corrected about the 380 mm wheel for nose wheel contact.
"""
from glider_structure import *

class Trainer(Glider):
    original=False
    L,span=8.35,17.
    # nose station, half width, lower skin, canopy crown, canopy sill
    body=[(0,.027,.344,.408,.369),(.037,.067,.316,.451,.373),
          (.142,.117,.283,.523,.425),(.347,.182,.245,.631,.511),
          (.628,.237,.211,.766,.644),(.714,.25,.202,.8,.612),
          (.898,.27,.182,.857,.541),(1.14,.299,.164,.943,.559),
          (1.447,.323,.137,1.036,.606),(1.805,.346,.126,1.112,.666),
          (2.02,.35,.132,1.145,.695),(2.325,.348,.153,1.165,.727),
          (2.552,.337,.183,1.172,.784),(2.995,.306,.257,1.153,.832),
          (3.543,.282,.337,1.098,.831),(4.13,.244,.437,1.027,.794),
          (4.8,.203,.498,.986,.799),(5.75,.165,.574,.966,.784),
          (6.666,.134,.645,.946,.798),(7.006,.121,.667,.94,.809),
          (7.387,.114,.691,.963,.811),(7.719,.105,.709,.981,.847),
          (7.926,.073,.737,.976,.868),(7.95,.051,.758,.936,.866)]
    def fuselage(self):
        p=self.p
        self.hull(0,.636,True,24)
        self.hull(2.518,7.95,True,112)
        self.hull(0,.72,False,28)
        self.hull(1.121,2.789,False,35)
        self.hull(3.656,7.598,False,78)
        self.hull(7.9,7.95,False,4)
        for s in [0,7.95]:
            mesh('End wall',[self.shell(s,t) for t in span(0,tau,64)[:-1]],[tuple(range(64))],'white','fuselage')
        rod('Pitot inlet',p(.025,0,.371),p(-.002,0,.371),.029,'sole','fuselage',None,24)
        rod('Tow release',p(.228,0,.306),p(.212,0,.253),.026,'steel','fuselage')
        self.anchor['fuselage']=p(4.681,-.208,.801)
        for j in (-1,1):
            for a,b,x,h,col in [(.713,2.524,-.33,.083,'scarlet'),(.81,2.535,-.21,.037,'scarlet')]:
                strip('Training flash',[[self.shell(s,(pi if j<0 else 0)+j*t,.0026)
                      for t in [x,x+h*min((s-a)/.886,1)]] for s in span(a,b,55)],col,'fuselage')
            def legend(u,v):
                return self.shell(1.859+j*.765*(u-.5),(pi if j<0 else 0)+j*(-.157+.123*v),.004)
            self.mark('ASK 21' if self.original else 'ASK 21 B',legend,'charcoal')
            # Mark the type without borrowing a real registration.
            self.mark('21' if self.original else '21 B',lambda u,v:self.shell(5.013+j*.518*(u-.5),(pi if j<0 else 0)+j*(-.39+.575*v),.004),'scarlet')

    def cabin_pair(self):
        p=self.p
        self.hood('hood_0',.638,1.764,p(.63,0,.785),Y,61,vent=(1.223,1.481))
        self.hood('hood_1',1.789,2.511,p(2.52,0,1.186),Y,-66,vent=(2.106,2.345))
        # Let the front bow clear the instructor's hood before it rises.
        d.RIG['hood_0']['motion']=[(0,0),(.56,1),(1,1)]
        d.RIG['hood_1']['motion']=[(0,0),(.445,0),(1,1)]
        for k,s,h in [('hood_0',.63,.785),('hood_1',2.52,1.186)]:
            for j in [-1,1]:
                y=.048*j
                o=p(s,y,h)
                strut('Hood shaft',o-.018*Y,o+.018*Y,.006,'steel','cockpit')
                strut('Hood tang',o+.002*U,p(s+(.021 if k=='hood_0' else -.021),y,h-.023),.005,'steel','cockpit',k)
                strut('Hood bearing',o,p(s+(-.019 if k=='hood_0' else .019),y,h-.051),.011,'white','cockpit')
        self.cabin(.637,2.517,.338,.131)
        self.seat(1.331,.361,.169,.302)
        self.seat(2.142,.419,.177,.335)
        self.panel(.909,.633,.166,'hood_0')
        self.panel(1.894,.787,.164)
        for j in (-1,1):
            rail('Instrument stay',[p(s,j*y,z) for s,y,z in
                 [(.72,.211,.639),(.811,.19,.672),(.864,.139,.687)]],.012,'slate','cockpit','hood_0')
            rail('Grab handle',[p(s,j*y,z) for s,y,z in
                 [(1.805,.128,.737),(1.85,.196,.745),(1.892,.195,.827),(1.869,.136,.858)]],.011,'steel','cockpit')
            strut('Pedal',p(.736,.062*j,.395),p(.736,.135*j,.395),.014,'steel','cockpit')
            strut('Pedal arm',p(.736,.098*j,.395),p(.833,.098*j,.334),.008,'steel','cockpit')
        pad('Panel post',p(1.799,0,.53),F,Y,U,.047,.094,.193,'slate','cockpit')
        self.anchor.update(cockpit=p(1.914,-.294,.71),windshield=p(1.32,0,.994))

    def wheels(self):
        p=self.p
        self.well(.72,1.121,.069,.323)
        self.well(2.789,3.656,.105,.455,[(2.789,.216,.117),(3.071,.144,.183),
                 (3.377,.185,.173),(3.656,.342,.119)])
        self.well(7.598,7.9,.047,.822)
        for k,s,r,w,h,y in [('nosewheel',.913,.151,.099,.151,.061),('wheel',3.189,.19,.15,.19,.096),
                              ('tailwheel',7.75,.105,.065,.709,.042)]:
            o=p(s,0,h)
            self.wheel(k,o,r,w,4 if k!='nosewheel' else 5)
            for j in [-1,1]:
                if self.original:
                    # Leave room for the outer fasteners on the rotating hubs.
                    width={'wheel':.098,'nosewheel':.065,'tailwheel':.044}[k]
                    a=p(s,j*width,h)
                    strut('Axle end',p(s,j*w*.58,h),a,.011,'steel','gear')
                else:a=p(s,j*y,h)
                strut('Fork',a,a+.061*F+U*(r+.024),.008 if k!='wheel' else .01,'steel','gear')
            if k=='wheel':
                rod('Disc',o+.081*Y,o+.084*Y,.081,'steel','gear',k,36)
        self.anchor['gear']=p(3.189,-.063,.103)

    # The 4-degree dihedral is referenced to the section centreline.
    plan=[(0,2.556,1.495),(.43,2.556,1.454),(3.344,2.556,1.16821),
          (5.168,2.561,.997),(7.986,2.597,.592),(8.373,2.616,.531),
          (8.448,2.649,.481),(8.49,2.729,.36),(8.5,2.789,.24)]
    @lru_cache(maxsize=4096)
    def section_at(self,y):
        l,ch=c.profile(self.plan,y)
        return l,ch,.756+math.tan(rad(4))*y,.196-.077*(y/8.5)**1.44,.028,.034-.032*y/8.5

    def wings(self):
        for j,tag in SIDES:
            le=lambda y:self.section_at(y)[0]
            te=lambda y:sum(self.section_at(y)[:2])
            bx=lambda y:3.039-.038*(y-2.731)
            start,end=2.713,4.215
            ys=span(.223,5.186,52)
            self.braked_box(j,tag,ys,start,end,bx,.032,56,.119,te)
            k='aileron_'+tag
            a,b=5.194,7.991
            def hinge(y):return 3.335-.117*(y-a)
            def hinge_p(y):return self.section(y,hinge(y),j,0)
            axis=(hinge_p(b)-hinge_p(a)).normalized()*j
            # Aft edge of the left aileron rises for positive command.
            joint(k,hinge_p(a),axis,rad(33.9),'ailerons','wing',
                  motion=[(-1,-12.4/33.9 if j>0 else 1),(0,0),(1,1 if j>0 else -12.4/33.9)])
            ys=span(a,b,45)
            self.panel_strip('Aileron spar',j,ys,le,lambda y:hinge(y)-.016,n=24)
            self.panel_strip('Differential aileron',j,ys,lambda y:hinge(y)+.012,te,'white',k,n=14)
            self.panel_strip('Outer rib',j,span(b+.006,8.28,9),le,te)
            self.panel_strip('Signal band',j,dense(8.28,8.5,self.plan,18),le,te,'scarlet',part='wingtip')
            # The training wing ends in a downturned rubbing shoe.
            anchor=self.section(8.444,2.771,j,-.57)
            rows=[]
            for q in span(0,pi/2,21):
                center=anchor+Vector((-.019*sin(q),j*.048*sin(q),-.131*(1-cos(q))))
                w=.241-.099*q/(pi/2)
                rows.append((center,w))
            foil('Wing skid',rows,(-1,0,0),(0,j,0),'scarlet','wingtip',tc=.099)
            nut(rows[-1][0],Y,.018,'rubber','wingtip')
            # Fairing paths follow the wing upper and lower surfaces.
            for side in [-1,1]:
                strip('Root fillet',[[self.section(.26+.17*v,le(0)+f*self.section_at(.26+.17*v)[1],j,
                      side*(1+.14*(1-v)**3)) for f in span(0,1,46)] for v in span(0,1,9)],'white','wing')
        self.anchor.update(wing=self.section(3.112,3.136,-1,1),wingtip=self.section(8.392,2.86,-1,1))

    def tail(self):
        p=self.p
        z0=.815
        high=z0+1.37
        pivot=lambda t:7.984+.102*t
        j='rudder'
        joint(j,p(pivot(0),0,z0),p(pivot(1),0,high)-p(pivot(0),0,z0),rad(27.8),'rudder','vstab')
        def rib(t):
            ch=(.811-.258*t+.162*(1-t)**12)
            return pivot(t)-.009-ch,ch
        foil('Fin',[(p(rib(t)[0]+.25*rib(t)[1],0,z0+t*(high-z0)),rib(t)[1]) for t in span(.014,1,49)],
              (-1,0,0),(0,1,0),'white','vstab',tc=.158)
        for u in [.12,.52,.866]:
            o=p(pivot(u),0,z0+u*1.37)
            strut('Rudder hinge',o-.004*F,o+.014*F,.006,'steel','vstab')
            strut('Rudder link',o,o-.031*F,.005,'steel','vstab','rudder')
        def rs(t):
            ch=.36-.105*t-.096*max(0,1-(t+.074)*8)**2-.055*t**36
            return p(pivot(t)+.008+.25*ch,0,z0+t*(high-z0)),ch
        foil('Rudder',[rs(t) for t in span(-.074,1,52)],(-1,0,0),(0,1,0),'white','vstab',j,tc=.149)
        for u in (-1,1):
            def writing(x,v):
                t=.307+.258*v+u*(x-.5)*.198
                a,ch=rib(t)
                f=.477+.64*(x-.5)*u
                return p(a+f*ch,u*(ch*d.naca(f,.158)+.003),z0+t*1.37)
            self.mark('21' if self.original else '21 B',writing,'scarlet','vstab')
            strip('Red rudder',[[p(pivot(t)+.008+rs(t)[1]*f,
                  u*(rs(t)[1]*d.naca(f,.149)+.002),z0+t*1.37)
                  for f in span(.117+.778*abs(t-.497)/.273,.988,16)]
                 for t in span(.226,.767,23)],'scarlet','vstab',j)
        # The T-tail has a swept leading edge and a straight elevator line.
        z=high-.038
        x=7.985
        joint('elevator',p(x,0,z),Y,rad(22.6),'elevators','hstab',
              motion=[(-1,-16.2/22.6),(0,0),(1,1)])
        for j,tag in SIDES:
            rows=[]
            for t in span(0,1,49):
                ch=.532-.206*t-.046*t**39
                rows.append((p(x-.009-.75*ch,j*t*1.55,z),ch))
            foil('Stabilizer',rows,(-1,0,0),(0,0,1),'white','hstab',tc=.15)
            rows=[]
            for t in span(.077,1,48):
                ch=.227-.097*t-.014*t**36
                rows.append((p(x+.007+.25*ch,j*t*1.55,z),ch))
            foil('Elevator',rows,(-1,0,0),(0,0,1),'white','hstab','elevator',tc=.121)
        self.anchor.update(hstab=p(7.788,.854,z),vstab=p(7.678,0,1.526))

def build(stage,original=False):
    g=Trainer(stage)
    g.original=original
    if original:g.tyre_segments=56
    g.fuselage()
    g.wheels()
    g.cabin_pair()
    g.wings()
    g.tail()
    if original:
        # Analogue tandem trainer, tow releases and brake handles.
        for s,z in [(1.18,.497),(2.027,.554)]:
            for side in [-1,1]:
                a=g.p(s,side*.176,z)
                for dx in (-.074,.086):
                    strut('Console saddle',a+dx*F,a+dx*F-.044*U,.008,'slate','cockpit')
                for i in range(5):
                    pos=a+(.013+i*.012)*F
                    strut('Gate detent',pos,pos+.012*U,.002,'white','cockpit')
                strut('Cockpit rail',a-.096*F,a+.11*F,.006,'steel','cockpit')
                strut('Lever',a,a+.048*U,.005,'steel','cockpit')
                strut('Grip',a+.048*U,a+.048*U+.046*F,.011,'scarlet' if side==1 else 'charcoal','cockpit')
        return g.finish('ask21','Alexander Schleicher ASK 21',fixedGear=True)
    g.finish('ask21b','Alexander Schleicher ASK 21 B',fixedGear=True)
