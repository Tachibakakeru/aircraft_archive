"""Sling 2. Stationing follows DC-MAM-002-X-B-2.9 pp 2-4 and 23.
Short cowling, aft-sliding canopy on straight rails, twin quarter windows,
a single leaf spring and a left electric elevator tab. No in-flight pitch
axis for the three-blade ground-adjustable DUC FLASH installation.
"""
from tourer_parts import *

class Sling(Tourer):
    L,span,area=6.675,9.165,11.845
    r=.1905
    cycles=11
    signed=(*SIGNED,'steer','trim')
    labels=dict(canopy=('後滑座艙罩','Sliding canopy','後方スライド式キャノピー'),
        trim=('左升降舵電動配平片','Electric left elevator tab','左昇降舵電動トリムタブ'))
    body=[(.302,.152,.977,1.314,2.05),(.364,.228,.937,1.333,2.11),
        (.447,.289,.893,1.355,2.326),(.706,.343,.786,1.391,2.52),
        (1.158,.427,.689,1.421,2.64),(1.445,.49,.674,1.433,2.641),
        (1.658,.547,.665,1.572,2.715),(1.967,.588,.66,1.711,2.873),
        (2.323,.59,.66,1.798,2.97),(2.573,.585,.68,1.805,2.942),
        (2.922,.566,.703,1.751,2.934),(3.166,.538,.717,1.689,2.923),
        (3.721,.464,.784,1.608,2.79),(4.237,.367,.851,1.527,2.73),
        (5.132,.235,.94,1.389,2.633),(5.673,.167,.998,1.327,2.537),
        (6.013,.12,1.044,1.29,2.405),(6.212,.074,1.087,1.242,2.164),
        (6.277,.016,1.128,1.185,2)]
    def bonnet(self):
        p=self.p
        self.prop(.204,1.17,1.762,3,'white',0)
        strip('Spinner',[[p(.289*(1-cos(t)),.143*sin(t)*cos(u),1.17+.143*sin(t)*sin(u)) for u in span(0,tau,42)[:-1]]
              for t in span(.013,pi/2,19)],'silver','engine','propeller',True,True)
        rod('Backplate',p(.289,0,1.17),p(.296,0,1.17),.141,'sole','engine','propeller',36)
        self.bulk(.302,'sole','engine')
        self.bulk(1.163,'ink')
        self.rotax(.399,1.17,True)
        rod('Extended boss',p(.285,0,1.17),p(.384,0,1.17),.033,'silvergrey','engine','propeller')
        slide('upper_cowl','engine_access','engine',U*.532)
        for j,tag in SIDES:
            def cowl(s,a,o=0):return self.sk(j,s,a,o)
            sheet('Engine cover',quad(cowl,.302,1.156,.129,pi/2),'white','engine','upper_cowl',38,22)
            sheet('Lower cowl',quad(cowl,.302,1.156,-pi/2,.107),'white','engine',None,38,22)
            rail('Cowl seam',[cowl(s,.104) for s in span(.302,1.156,46)],.0023,'ink','engine')
            rail('Firewall flange',[cowl(1.16,t) for t in span(-pi/2,pi/2,55)],.003,'steel','engine')
            for u in span(.498,1.101,7):nut(cowl(u,.145),Y*j,.0055,'steel','engine','upper_cowl')
            for t in span(.22,1.492,4):nut(cowl(1.134,t),Y*cos(t)*j+U*sin(t),.0052,'steel','engine','upper_cowl')
            # Recessed cheeks, radiator inlet and induction NACA scoops.
            def mouth(u,v,o=0):return cowl(.316+u*.143,.177+v*.559,o+.004)
            sheet('Duct',lambda u,v:mouth(u,.5+(.5-v)*max(0,sin(pi*u))**.51),'sole','engine','upper_cowl',27,10)
            rail('Intake lip',[mouth(u,.5+.5*max(0,sin(pi*u))**.51) for u in span(0,1,24)],.007,'steel','engine','upper_cowl')
            sheet('NACA scoop',lambda u,v:cowl(.711+.23*u,-.502+u**2*.186*(2*v-1),.003),'slate','engine')
            sheet('Cowl flash',lambda u,v:cowl(.336+.822*u,-.212+.112*u*v,.004),'green','engine')
        oval('Chin lip',p(.71,0,.824),(.327,.196,.126),'white','engine')
        oval('Radiator grille',p(.502,0,.784),(.109,.143,.062),'dark','engine')
        for y in span(-.105,.105,6):
            rod('Grille',p(.397,y,.771),p(.397,y,.829),.003,'steel','engine')
        rail('Exhaust stack',[p(.802,-.062,.93),p(.969,-.187,.802),p(1.103,-.218,.603)],.021,'steel','engine')
        self.anchor['engine']=p(.729,-.326,1.244)

    def cabin(self):
        p=self.p
        # Straight sill between stations 1.45 and 3.16. Use a tangent
        # crown surface so the canopy clears the aft deck on its rails.
        def sill_t(s):
            w,b,h,n=self.dims(s)
            return math.asin((2*1.192-b-h)/(h-b))
        for j,tag in SIDES:
            for a,b,n in [(1.164,1.446,13),(1.446,3.758,59),(3.758,6.277,63)]:
                def hull(u,v,o=0):
                    s=a+u*(b-a)
                    return self.sk(j,s,-pi/2+v*((sill_t(s) if a==1.446 else pi/2)+pi/2),o)
                sheet('Keel' if a<3 else 'Tail cone',hull,'white','fuselage',None,n,46 if a>3 else 26)
            def side(v):return 3.147-.218*sin(v*pi/2)
            def rear(u,v,o=0):
                a=side(v)
                s=a+u*(3.758-a)
                return self.sk(j,s,sill_t(s)*(1-v)+pi*.5*v,o)
            glazed('Observation port',rear,[(.129,.081),(.694,.112),(.699,.486),(.152,.52)],
                   'white','windshield',r=.249,edge_steps=18,rings=15)
            for y,h,col in [(-.027,.118,'sole'),(-.01,.074,'leaf')]:
                for a,b in [(1.163,3.756),(3.756,5.975)]:
                    def band(u,v):
                        s=a+u*(b-a)
                        t=(s-1.163)/4.812
                        return self.sk(j,s,-.152-.18*sin(t*pi)+.602*t*t+(y+h*v)*(1+t),.003+(col=='leaf')*.003)
                    sheet('Livery',band,col,'fuselage',None,47,7)
            self.mark('SLING 2',lambda u,v:self.sk(j,4.213+.852*(u if j==1 else 1-u),.07+.444*v,.003),'sole')
            rail('Slider bed',[p(s,j*.593,1.185) for s in [1.955,2.6,3.213]],.013,'slate','fuselage')
            rail('Guide',[p(s,j*.613,1.191) for s in [1.955,2.6,3.158]],.006,'steel','fuselage')
            for s in [1.959,2.14,2.421,2.774,3.086]:
                rod('Guide foot',p(s,j*.613,1.181),p(s,j*.526,1.161),.011,'slate','fuselage')
        self.bulk(6.277,'steel')
        def forward(u,v,o=0):
            a=min(u,1-u)*2
            s=1.446+v*(.467+.206*sin(a*pi/2))
            return self.sk(1 if u<=.5 else -1,s,sill_t(s)*(1-a)+pi*.5*a,o)
        glazed('Windscreen',forward,[(.015,.046),(.985,.046),(.992,.976),(.008,.976)],
               'white','windshield',r=.217,edge_steps=26)
        rail('Roll bar',edge(forward,0,1,1,1,54,-.022),.017,'sole','cockpit')
        slide('bubble','canopy','cockpit',-F*.697)
        def bubble(u,v,o=0):
            a=min(u,1-u)*2
            rise=sin(a*pi/2)
            s=1.926+.206*rise+v*(side(a)-1.931-.206*rise)
            # Bulged rail skirt passes outside the fixed quarter windows.
            pt=self.sk(1 if u<=.5 else -1,s,sill_t(s)*(1-a)+pi*.5*a,.02+o)
            pt.z+=.046*(1-rise)+.058*rise*(1-v)
            return pt
        glazed('Slide',bubble,[(.008,.017),(.992,.017),(.991,.961),(.009,.961)],
               'white','cockpit','bubble',.119,edge_steps=26,rings=27)
        rail('Canopy bow',edge(bubble,0,1,1,1,50,.002),.009,'steel','cockpit','bubble')
        for u in (0,1):
            rail('Canopy rail',edge(bubble,u,0,u,1,26),.018,'white','cockpit','bubble')
            for v in [.102,.398]:
                t=bubble(u,v)
                t.y=math.copysign(.613,t.y)
                t.z=1.202
                rod('Runner',t,bubble(u,v),.007,'silvergrey','cockpit','bubble')
                rod('Roller',t-.008*Y,t+.008*Y,.006,'sole','cockpit','bubble')
        a=bubble(.5,.049,.009)
        rod('Latch',a-F*.071,a+F*.025,.012,'sole','cockpit','bubble')
        rail('Aerial',[self.sk(1,4.149,pi/2),p(4.651,0,2.054)],.009,'charcoal')
        self.anchor.update(cockpit=p(2.45,-.506,1.376),windshield=p(1.862,.29,1.62),fuselage=p(3.976,-.399,1.27))
    def seats(self):
        p=self.p
        squash('Deck',p(2.327,0,.793),.94,.374,.013,'charcoal')
        squash('Floor tunnel',p(2.24,0,.87),.622,.058,.092,'slate')
        squash('Cargo shelf',p(3.296,0,1.001),.411,.354,.016,'charcoal')
        squash('Section divider',p(3.213,0,1.133),.022,.397,.127,'slate')
        squash('Panel',p(1.799,0,1.284),.082,.483,.17,'rubber')
        squash('Glare shield',p(1.812,0,1.447),.132,.44,.012,'charcoal')
        squash('Power pedestal',p(1.838,0,1.104),.056,.135,.217,'ink')
        self.garmin(1.896,.207,1.295,.161,.124)
        self.garmin(1.896,-.174,1.295,.128,.119)
        for n in range(9):
            a=p(1.896,-.102+n*.026,1.098)
            rod('Breaker',a,a-F*.02,.009,'slate' if n<6 else 'scarlet','cockpit')
        for j,tag in SIDES:
            y=.257*j
            v=U*.93969-F*.342
            f=F*.93969+U*.342
            a=p(2.443,y,.858)
            t=a-.178*F+v*.31
            squash('Seat',a,.231,.184,.06,'charcoal')
            pad('Back',t,f,Y,v,.048,.192,.302,'slate','cockpit')
            pad('Headrest',t+v*.308,f,Y,v,.046,.129,.09,'charcoal','cockpit')
            for k in [-1,1]:
                pad('Leather',t+f*.034+Y*k*.073,f,Y,v,.022,.076,.257,'rubber','cockpit')
                pad('Harness',t+f*.054+Y*k*.104-v*.011,f,Y,v,.006,.024,.284,'belt','cockpit')
                squash('Latch',a-F*.034+U*.072+Y*k*.149,.025,.024,.013,'scarlet')
                squash('Rudder pedal',p(1.574,y+k*.093,.929),.013,.054,.077,'steel','cockpit',None,.25)
            a=p(2.123,y,.803)
            rail('Stick',[a,a+.183*U,a+.263*U-.031*F],.012,'steel','cockpit')
            rod('Hand grip',a+.22*U-.014*F,a+.334*U-.052*F,.019,'rubber','cockpit')
            nut(a+.335*U-.052*F,U,.012,'scarlet','cockpit')
        a=p(2.216,0,.952)
        rod('Throttle',a,a+.089*U+.031*F,.009,'silver','cockpit')
        rod('Throttle grip',a+.089*U+.031*F-Y*.04,a+.089*U+.031*F+Y*.04,.016,'sole','cockpit')

    def legs(self):
        p=self.p
        for j,tag in SIDES:
            o=p(2.315,j*.975,self.r)
            rows=[]
            for t in span(0,1,27):
                y=.234+.591*t+.025*t**18
                z=.739-.524*t-.053*t**8
                q=p(2.324-.033*sin(pi*t),j*y,z)
                rows.append((q-F*.035,.142-.052*t))
            foil('Glass spring',rows,-F,(0,.735*j,.678),'white','gear',tc=.277)
            rail('Hose',[q-F*(w*.709) for q,w in rows],.004,'silvergrey','gear')
            rod('Inner spindle',o-Y*j*.14,o-Y*j*.098,.018,'steel','gear')
            self.wheel('wheel_'+tag,o,self.r,.152,self.cycles)
            self.spats(o,self.r,.152)
        o=p(.905,0,.175)
        axis=(p(1.051,0,.852)-o).normalized()
        joint('fork',o,axis,rad(26),'steer','gear')
        rod('Leg',o+axis*.235,o+axis*.638,.042,'steel','gear')
        foil('Nose leg fairing',[(o+axis*r-F*.054,.206) for r in (.286,.568)],-F,Y,'white','gear',tc=.464)
        rod('Piston',o+axis*.194,o+axis*.234,.023,'silver','gear','fork')
        for j,tag in SIDES:
            rail('Fork',[o+j*Y*w+axis*h for w,h in [(.099,.005),(.098,.134),(.074,.186),(0,.206)]],.013,'steel','gear','fork')
        self.spats(o,.175,.127,'fork')
        self.wheel('wheel_N',o,.175,.127,12,'fork')
        self.anchor['gear']=p(2.315,-.975,.312)

    def spats(self,o,r,w,key=None):
        # Distinctively short, angled rear lip visible in the Sling drawings.
        for j,tag in SIDES:
            sections=[]
            for t in span(-1.223,2.036,43):
                width,b,h=c.profile([(-1.223,.041,.157,.369),(-.97,.842,-.325,.814),
                    (-.446,1.001,-.472,1.071),(0,1.064,-.457,1.16),(.39,1.031,-.294,1.106),
                    (1.218,.866,-.067,.921),(2.036,.116,.021,.63)],t)
                def sample(u):
                    y=.5*w+.035
                    z=r*(b+h+(h-b)*sin(u))*.5
                    return o+j*Y*(y*width*cos(u))-F*(r*t+z*.164)+U*z
                sections.append([sample(u) for u in span(-.468,pi/2,23)])
            strip('Wheel spat',sections,'white','gear',key)
            rail('Spat seam',[a[0] for a in sections],.004,'slate','gear',key)
            for a in [sections[0],sections[-1]]:
                strip('Spat closure',[[pt,Vector((pt.x,o.y,pt.z))] for pt in a],'white','gear',key)
            a=o+Y*j*(.5*w+.034)
            rod('Access plug',a,a+Y*j*.01,.017,'slate','gear',key)
        for j,tag in SIDES:
            a=o+Y*j*(.5*w+.024)
            rod('Axle boss',a,a+Y*j*.034,.023,'steel','gear',key)

    @lru_cache(maxsize=8192)
    def section_at(self,y):
        u=max(0,(y-.59)/(4.29-.59))
        cut=max(0,(y-4.285)/.2975)
        le=1.665+.097*u+.351*cut**3
        ch=1.475-.37914*u-.269*cut**3
        return le,ch,.794+max(0,y-.47)*math.tan(rad(5))+.072*cut**2,.15-.029*u-.115*cut**4,.038,rad(3-u*2)
    def wings(self):
        for j,tag in SIDES:
            le=lambda y:self.section_at(y)[0]
            te=lambda y:sum(self.section_at(y)[:2])
            hinge=lambda y:2.839-.0612*(y-.59)
            self.panel_strip('Main spar',j,span(.433,4.285,64),le,lambda y:hinge(y)-.016,n=34)
            self.panel_strip('Wing root',j,span(.43,.803,9),lambda y:hinge(y)-.016,te,n=13)
            for k,a,b,angle,ch in [('flap_',.815,2.86,-30,'flaps'),('aileron_',2.877,4.278,22*j,'ailerons')]:
                key=k+tag
                def pin(y):return self.section(y,hinge(y),j,0)
                joint(key,pin(a),(pin(b)-pin(a))*j,rad(angle),ch,'wing')
                self.panel_strip('Flap' if k=='flap_' else 'Aileron',j,span(a,b,34),lambda y:hinge(y)+.013,te,'white',key,n=18)
                for y in [a+.173,b-.179]:
                    shaft=pin(y)
                    rod('Hinge shaft',shaft-.046*Y,shaft+.046*Y,.008,'silvergrey','wing')
                    rod('Hinge fixed',shaft+.037*Y,shaft+.037*Y+.048*F,.007,'steel','wing')
                    rod('Hinge link',shaft,shaft-.031*F,.007,'steel','wing',key)
            self.panel_strip('Bevelled tip',j,span(4.289,4.5825,26),le,te,'leaf',part='wingtip',n=28)
            self.panel_strip('Tip rib',j,[4.285,4.289],le,lambda y:hinge(y)-.016,'steel',part='wingtip')
            q=self.section(4.461,le(4.461)+.049,j,0)
            oval('Tip light',q,(.062,.039,.037),'red' if j==1 else 'green','wingtip')
            q=self.section(2.177,1.923,j,1)
            rod('Fuel cap',q-U*.005,q+U*.007,.041,'silvergrey','wing',None,20)
            k=self.section(3.487,le(3.487)+.023,j,0)
            oval('Landing lamp',k,(.041,.087,.033),'silver','wing')
            for y in (1.091,1.752,2.239,3.424,3.962):
                rail('Rib seam',[self.section(y,s,j,1) for s in span(le(y)+.014,hinge(y)-.031,28)],.0009,'steel','wing')
            sheet('Walkway',lambda u,v:self.section(.589+u*.201,1.909+.977*v,j,1,.003),'slate','wing',None,6,34)
        self.anchor.update(wing=self.p(2.093,-2.315,1.131),wingtip=self.p(2.099,-4.391,1.225))

    def tail(self):
        p=self.p
        origin=p(6.041,0,1.175)
        joint('elevator',origin,Y,rad(28),'elevators','hstab',motion=[(-1,-20/28),(0,0),(1,1)])
        def tip(y):return 6.478-.097*y
        def profile(y):return .468-.064*y
        for j,tag in SIDES:
            foil('Stabilizer',[(origin+j*y*Y+F*(.75*profile(y)+.009),profile(y)) for y in span(.078,1.278,31)],
                 -F,U,'white','hstab',tc=.138)
            foil('Horn',[(origin+j*y*Y+F*(.75*profile(y)-.007),profile(y)+.044) for y in span(1.288,1.4125,9)],
                 -F,U,'white','hstab','elevator',tc=.127)
            def surface(a,b,end):
                def rib(y):
                    ch=end(y)-6.052
                    return origin+j*y*Y-F*(.011+.25*ch),ch
                foil('Elevator',[rib(y) for y in span(a,b,17)],-F,U,'white','hstab','elevator',tc=.133)
            if j==1:
                surface(.245,.297,tip)
                surface(.297,.907,lambda y:tip(y)-.101)
                surface(.907,1.4125,tip)
                def hinge(y):return p(tip(y)-.095,y,1.175)
                joint('trim_tab',hinge(.305),hinge(.899)-hinge(.305),rad(-25),'trim','hstab','elevator',
                      motion=[(-1,-.2),(0,0),(1,1)])
                foil('Trim tab',[(hinge(y)-F*.028,.088) for y in span(.306,.898,21)],-F,U,'white','hstab','trim_tab',tc=.109)
            else:surface(.245,1.4125,tip)
            for y in [.361,.761,1.218]:
                control_bearing(origin+Y*j*y,Y,F,'elevator','hstab')
        for y in [.372,.816]:
            control_bearing(hinge(y),hinge(.899)-hinge(.305),F,'trim_tab','hstab','elevator',.003)
        def pin(z):return 6.012+.216*(z-1.16)
        joint('rudder',p(pin(1.107),0,1.107),p(pin(2.5),0,2.5)-p(pin(1.107),0,1.107),rad(25),'rudder','vstab')
        for k in (None,'rudder'):
            def a(z):
                return pin(z)+.007+max(0,min(.268,(1.319-z)*3.731)) if k else 5.312+.541*(z-1.234)-.543*max(0,1-(z-1.205)*3.03)**2
            def b(z):
                return 6.422+.1775*(z-1.075) if k else pin(z)-.008
            def point(z,u,j,o=0):
                ch=b(z)-a(z)
                return p(a(z)+ch*u,j*(ch*d.naca(u,.148)+o),z)
            strip('Rudder' if k else 'Fin',[[point(z,.5-.5*cos(t),1 if t<=pi else -1) for t in span(0,tau,42)[:-1]]
                for z in span(1.113 if k else 1.205,2.5,63)],'white','vstab',k,True,True)
            for j in (1,-1):
                def flash(u,v):
                    z=1.407+.994*v
                    x=pin(z)+.164*sin(tau*v)-.026
                    s=min(b(z),max(a(z),x+(.171+.052*v)*(u-.5)))
                    return point(z,(s-a(z))/(b(z)-a(z)),j,.004)
                sheet('Tail swoosh',flash,'leaf','vstab',k,10,52)
        for z in (1.431,1.986,2.365):
            control_bearing(p(pin(z),0,z),U-.216*F,F,'rudder','vstab')
        self.anchor.update(hstab=origin+.943*Y,vstab=p(5.941,0,1.893))

def build(stage):
    g=Sling(stage)
    g.coat()
    d.M['leaf']=c.material('leaf',(.042,.536,.093),.16)
    g.bonnet()
    g.cabin()
    g.seats()
    g.legs()
    g.wings()
    g.tail()
    g.finish_aircraft('sling2','Sling 2 · 912 iS · DUC FLASH',propellerBlades=3,takeoffFlaps=1/3)
