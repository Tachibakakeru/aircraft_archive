"""Super Puma long cabin. AS332 L1 (H215) and EC225 LP (H225).
Stations in metres aft of the equipped nose; the rotating envelope rather
than the roof or bottom of the sponsons defines the flight dimensions.
See models/blender/README.md for configuration differences and estimates.
"""
from light_twins import *
from h125_frame import loop, outline

class Puma:
    def __init__(self,id):
        self.longdeck=lp=id=='h225'
        self.id=id
        self.R,self.tail,self.D=(8.10,1.575,19.50) if lp else (7.80,1.525,18.70)
        self.M=5.39
        self.x0=self.D/2-self.R+self.M
        self.N=1.919
        self.G=self.N+(5.28 if lp else 5.25)
        self.hub=15.215 if lp else 14.765
        self.hull=[
         (0,.014,1.337,1.357,2),(.057,.243,1.186,1.539,2.07),
         (.207,.469,1.017,1.691,2.34),(.463,.682,.868,1.832,2.58),
         (.807,.799,.773,1.95,2.73),(1.141,.914,.694,2.341,2.939),
         (1.449,.97,.632,2.613,3.205),(1.87,.999,.566,2.764,3.774),
         (2.433,1,.505,2.834,4.116),(3.172,1,.471,2.879,4.48),
         (4.816,1,.459,2.862,4.487),(6.326,1,.487,2.869,4.409),
         (7.91,.993,.532,2.866,4.198),(8.478,.971,.646,2.848,3.792),
         (9.388,.836,.978,2.8,3.034),(10.485,.617,1.449,2.732,2.426),
         (11.678,.552,1.529,2.638,2.256),(13.066,.411,1.635,2.532,2.114),
         (13.984,.322,1.681,2.444,2.189),(14.326,.239,1.828,2.418,2.381)]
        if not lp:
            self.hull[:6]=[(0,.011,1.319,1.338,2),(.053,.218,1.104,1.552,2),
              (.225,.405,.922,1.727,2.05),(.444,.613,.836,1.796,2.272),
              (.744,.811,.773,1.91,2.573),(1.153,.922,.681,2.311,2.884)]
    def P(self,s,y,z):return Vector((self.x0-s,y,z))
    @lru_cache(maxsize=8192)
    def dims(self,s):return c.profile(self.hull,s)
    LO,HI=-.751,.792
    def skin(self,j,s,t,d=0):
        w,b,h,n=self.dims(s)
        a=sin(t)
        q=max(0,1-abs(a)**n)**(1/n) if abs(t)<pi/2-.000001 else 0
        return self.P(s,j*q*(w+d),.5*(b+h)+a*(.5*(h-b)+d))
    def sector(self,j,l,r,t0=LO,t1=HI):
        def section(u,v,d=0):
            t=t0+(t1-t0)*v
            a=l(t) if callable(l) else l
            b=r(t) if callable(r) else r
            return self.skin(j,a+(b-a)*u,t,d)
        return section
    def bottom(self,j):
        P=self.P
        def keel(s,r):
            w,b,h,n=self.dims(s)
            u=r*(1-abs(sin(self.LO))**n)**(1/n)
            return P(s,j*w*u,b+.5*(h-b)*(1-(1-abs(u)**n)**(1/n)))
        for a,b,v in [(0,1.603,0),(1.603,2.827,.323),(2.827,8.198,0),(8.198,14.326,0)]:
            strip('Belly',[[keel(s,t) for t in span(v,1,19)] for s in span(a,b,24)],'paint','fuselage')
            if v:
                def roof(s,t):
                    z=keel(s,t)
                    z.z=1.124
                    return z
                strip('Wheelhouse',[[roof(s,t) for t in (0,v)] for s in span(a,b,14)],'sole','gear')
                for s in [a,b]:
                    strip('Well lip',[[fn(s,t) for t in span(0,v,11)] for fn in (keel,roof)],'seal','gear')
                strip('Bay liner',[[keel(s,v),roof(s,v)] for s in span(a,b,12)],'graphite','gear')
                for s in (1.688,2.181,2.705):rod('Cross rib',roof(s,0),roof(s,v),.021,'steel','gear')
        # Inflatable pack, foot stirrups, grab steps.
        rail('Flotation pack',[self.skin(j,s,-.99,.059) for s in span(.866,2.449,19)],.087,'linen','gear')
        for s in (1.218,1.814,2.329):
            pt=self.skin(j,s,-.99,.059)
            rod('Float strap',pt-.021*F,pt+.021*F,.091,'silvergrey','gear')
        rail('Access step',[P(s,y*j,z) for s,y,z in [(4.501,.924,.741),(4.501,1.214,.477),
             (4.531,1.233,.417),(5.913,1.233,.417),(5.94,1.227,.48),(5.94,.914,.741)]],.022,'steel','gear')
        for s in [4.952,5.427]:
            rod('Stirrup',P(s,.891*j,.728),P(s,1.232*j,.422),.014,'silvergrey','gear')
    def tank(self,j):
        P=self.P
        # Rectangular well with an ogival forward lip and rounded shoulders.
        w=1.98 if self.longdeck else 1.895
        front,rear=(6.027,8.548) if self.longdeck else (6.035,8.178)
        sections=[(front,1.069,.878,.947),(6.182,1.442,.681,1.143),
                (6.41,w-.129,.537,1.264),(6.698,w-.029,.506,1.357),
                (7.179,w,.493,1.374),(7.865,w-.006,.503,1.333),(rear,w-.064,.546,1.253)]
        def hull(s,phi):
            W,b,h=c.profile(sections,s)
            def shape(n):return math.copysign(abs(n)**.532,n)
            return P(s,j*(.817+(W-.817)*max(0,sin(phi))**.503),(b+h)*.5+(h-b)*.5*shape(cos(phi)))
        def level(s,u):
            W,b,h=c.profile(sections,s)
            return P(s,j*u,b+(h-b)*.5*(1-(1-((u-.817)/(W-.817))**(2/.503))**.266))
        p,q=6.535,7.952
        for a,b,m in [(front,p,pi),(p,q,pi/2),(q,rear,pi)]:
            strip('Sponson',[[hull(s,t) for t in span(0,m,23)] for s in span(a,b,11)],'trim','gear')
        for lo,hi in [(1.036,1.217),(1.71,1.769)]:
            def phi(s):
                W=c.profile(sections,s)[0]
                return pi-math.asin(((hi-.817)/(W-.817))**(1/.503))
            def done(s):return pi if lo<1.2 else pi/2
            def start(s):return phi(s) if lo<1.2 else pi-math.asin(((lo-.817)/(c.profile(sections,s)[0]-.817))**(1/.503))
            strip('Well lip',[[hull(s,t) for t in span(start(s),done(s),13)] for s in span(p,q,18)],'trim','gear')
        for y in (1.217,1.71):
            strip('Bay liner',[[level(s,y),P(s,j*y,1.169)] for s in span(p,q,21)],'sole','gear')
        for s in [p,q]:
            strip('Bay liner',[[level(s,y),P(s,j*y,1.169)] for y in span(1.217,1.71,14)],'graphite','gear')
        pad('Wheelhouse',P((p+q)*.5,1.464*j,1.184),F,Y,U,(q-p)*.5,.261,.017,'graphite','gear')
        for s in (front,rear):
            strip('Sponson end',[[hull(s,t) for t in span(0,pi,24)],[P(s,.819*j,.926)]*25],'trim','gear')
        for s in (6.619,7.591):
            pt=hull(s,1.354)
            rod('Recess',pt-Y*j*.021,pt+Y*j*.009,.048,'sole','gear',None,16)
        rail('Float cover',[hull(s,1.969) for s in span(6.655,rear-.13,24)],.09,'seal','gear')

    def landing(self):
        P=self.P
        # The main wheels run on trailing arms, not a sideways-folding
        # transport bogie. Keep the tread partly visible below each fairing.
        for j,tag in [(0,'N'),*SIDES]:
            key='leg_'+tag
            w='wheel_'+tag
            r=.319 if j else .23
            axle=P(self.G if j else self.N,1.5*j,r)
            pivot=P(self.G-.374,1.319*j,.812) if j else P(self.N-.058,0,.734)
            joint(key,pivot,Y,rad(39.5 if j else 91),'gear','gear',motion=[(0,0),(.037,0),(.962,1),(1,1)])
            rod('Trunnion',pivot-Y*.067,pivot+Y*.067,.056,'steel','gear',key)
            for sign in [-1,1]:
                q=pivot+Y*.064*sign
                rod('Socket',q+Y*.001*sign,q+Y*.046*sign,.069,'sole','gear',None,16)
                rod('Mount',q+Y*.036*sign,q+Y*.036*sign+U*(.36 if j else .394),.023,'steel','gear')
            stem=axle-j*.181*Y
            knee=stem.lerp(pivot,.37)+F*(.048 if j else .061)
            rod('Fork',stem,knee,.045 if j else .034,'silvergrey','gear',key)
            rod('Trailing arm' if j else 'Oleo',pivot,knee,.051,'graphite','gear',key)
            rod('Chrome piston',knee,knee.lerp(stem,.527),.037,'silver','gear',key,18)
            rod('Seal ring',knee,knee.lerp(pivot,.082),.058,'steel','gear',key)
            tip=knee+F*(.112 if j else -.092)
            for u in (.41,.941):rod('Torque links',stem.lerp(pivot,u),tip,.013,'silvergrey','gear',key)
            if j:
                rod('Stub axle',stem-j*.02*Y,axle-j*.058*Y,.039,'steel','gear',key)
                rail('Hydraulic line',[pivot+F*.046,knee+F*.064,stem+F*.048,stem+j*.048*Y],.011,'seal','gear',key)
            else:
                rod('Stub axle',stem-Y*.081,stem+Y*.081,.029,'steel','gear',key)
                rod('Sensor',knee+.023*F,knee+.056*F,.032,'ice','gear',key)
            joint(w,axle,Y,4*tau,'wheels','gear',key)
            for e in ([j] if j else [-1,1]):
                center=axle if j else axle+Y*.131*e
                width=.193 if j else .115
                tire('Tyre',center,r,width,w)
                face=center+Y*width*.526*e
                rod('Alloy rim',face-Y*.009*e,face+Y*.004*e,r*.476,'whiteblue','gear',w,23)
                for t in span(0,tau,8)[:-1]:
                    k=face+(F*cos(t)+U*sin(t))*r*.351
                    rod('Rim vent',k,k+Y*.011*e,.012,'ink','gear',w,8)

    def glasshouse(self,j):
        P=self.P
        # Three levels of glazing follow the tilted nose frame. Split the
        # front into central panes and quarter lights in surface coordinates.
        A=lambda t:facing(1.672,1.886,-.063,.65,t)
        B=lambda t:facing(.255,.448,-.554,.119,t)+facing(0,.307,.119,.945,t)
        sheet('Nose',self.sector(j,0,B,self.LO,pi/2),'paint',nu=21,nv=22)
        sheet('Chin',self.sector(j,B,A,self.LO,-.471),'paint')
        glazed('Observation',self.sector(j,B,A,-.471,.119),[(.059,.087),(.973,.043),(.957,.956),(.145,.938)],
               'paint',r=.107)
        def post(t):return A(t)+facing(0,.354,.83,pi/2,t)
        # Vary angle near the centre mullion so the broad screens face forward.
        def screen(u,v,d=0):
            # Define the transverse rails by stations and heights so the
            # roof lights do not merge into the two flat front screens.
            a=.119+(pi/2-.119)*(1-(1-v)**1.566)
            bot=self.skin(j,B(a),a,d)
            top=self.skin(j,post(a),a,d)
            if v<.301:
                t=v/.301
                low=self.skin(j,.727,.119,d).lerp(P(1.081,j*(.691+d),1.888+d),t)
                high=self.skin(j,1.429,.119,d).lerp(P(1.591,j*(.58+d),2.425+d),t)
                low.y+=j*.113*sin(pi*t)
                high.y+=j*.071*sin(pi*t)
            else:
                t=(v-.301)/.699
                low=P(1.081-.209*t,j*(.691+d)*(1-t),1.888+d+.036*t)
                high=P(1.591-.185*t,j*(.58+d)*(1-t),2.425+d+.027*t)
            if u<.221:return bot.lerp(low,u/.221)
            if u<.772:
                f=(u-.221)/.551
                return low.lerp(high,f)+.019*sin(pi*f)*(F+Y*j*(1-v))
            return high.lerp(top,(u-.772)/.228)
        glazed('Quarter',quad(screen,0,.802,0,.301),[(.202,.074),(.956,.073),(.971,.926),(.256,.943)],'paint',r=.084)
        glazed('Windscreen',quad(screen,0,.802,.301,1),[(.263,.031),(.957,.036),(.962,.946),(.254,.946)],'paint',r=.081)
        glazed('Skylight',quad(screen,.802,1,0,1),[(.124,.066),(.779,.09),(.819,.951),(.062,.952)],'paint',r=.162)
        rail('Wiper arm',edge(screen,.191,.839,.417,.623,15,.031),.012,'sole','windshield')
        rail('Blade',edge(screen,.411,.353,.43,.891,18,.027),.016,'seal','windshield')
        if self.longdeck:
            if j>0:
                rod('Gimbal support',P(.511,0,1.242),P(.511,0,.818),.238,'seal','cockpit',None,24)
                oval('Sensor',P(.506,0,.765),(.264,.235,.224),'steel','cockpit')
                for y in [-.113,.085]:rod('Optics',P(.335,y,.762),P(.241,y,.761),.07,'sole','cockpit',None,22)
        else:
            if j>0:oval('Radome',P(.321,0,1.352),(.325,.568,.491),'kevlar','cockpit')
        # Low visibility and service markings follow the two individual
        # cheek panels, independent of the main windshield.
        for s in (1.023,1.35):
            pt=self.skin(j,s,-.556,.012)
            rod('Beam bezel',pt-.014*j*Y,pt+.014*j*Y,.042,'sole','cockpit',None,16)
            rod('Lamp',pt+.014*j*Y,pt+.021*j*Y,.034,'ice','cockpit',None,16)
        rail('Pitot',[self.skin(j,.806,.021,.012),P(.71,.967*j,1.492),P(.476,.965*j,1.473)],.014,'steel','cockpit')
        sheet('Crown',self.sector(j,post,4.967,self.HI,pi/2),'paint',nu=26,nv=17)
        sheet('Roof',self.sector(j,4.967,9.31,self.HI,pi/2),'paint',nu=18,nv=17)
        sheet('Tail roof',self.sector(j,9.31,14.326,self.HI,pi/2),'trim',nu=26,nv=17)
        return A

    def flank(self,j,tag):
        A=self.glasshouse(j)
        B=2.58
        part='fuselage'
        lo,hi=self.LO,self.HI
        cuts=[A,B,3.125,4.51,5.934,7.42,7.834,8.606,9.31,11.545,14.326]
        for i,(l,r) in enumerate(zip(cuts,cuts[1:])):
            door=i in (0,3,6)
            part='cockpit' if not i else 'fuselage'
            paint='trim' if i>7 else 'paint'
            key=None
            if not i:low,high=-.594,.778
            elif i==3:low,high=-.569,.758
            elif i==6:low,high=-.066,.701
            else:low,high=lo,hi
            if door:
                for a,b in [(lo,low),(high,hi)]:
                    if b-a>.001:sheet('Skirt',self.sector(j,l,r,a,b),paint,nu=13,nv=6)
            fn=self.sector(j,l,r,low,high)
            if i>=7 or i==5:
                sheet('Tail cone',fn,paint,nu=19,nv=19)
                continue
            if door:
                key=('pilot_' if i==0 else 'passenger_' if i==3 else 'hold_')+tag
                panel=quad(fn,.035 if i==0 else .017,.984,.031 if i==0 else .018,.976)
                sill(fn,'Sill',part,None)
                if i==3:
                    runner='runner_'+tag
                    slide(runner,'cabin_doors',part,(0,.131*j,0),motion=[(0,0),(.143,1),(1,1)])
                    rod('Roller',panel(.126,.112,-.061),panel(.284,.112,-.061),.016,'steel',part,runner)
                    slide(key,'cabin_doors',part,(1.396,0,0),runner,motion=[(0,0),(.155,0),(1,1)])
                    for t in (-.509,.723):
                        rail('Rail',[self.skin(j,s,t,.011) for s in span(3.109,4.49,14)],.015,'steel',part)
                elif not i:
                    pin=panel(0,.131)
                    pin.y=j*1.038
                    axis=panel(0,.878)-panel(0,.131)
                    axis.y=0
                    joint(key,pin,axis,rad(-76*j),'crew_door',part)
                    for t in (.09,.934):
                        q=pin+axis*t
                        rod('Pivot knuckle',q-.037*U,q+.037*U,.016,'silvergrey',part,key)
                        rod('Door strap',q,panel(.109,.131+t*.747,.01),.014,'steel',part,key)
                else:hang(panel,key,j,'cargo_aft',aft=True,angle=74,part=part)
                latch(panel,.141 if i else .791,.173 if i else .329,part,key)
                sill(panel,'Weather seal',part,key,'sole')
            else:panel=fn
            if i<5:
                z=.203 if i==3 else .286
                if i==0:z=.051
                if self.longdeck and i in (2,3):
                    # White double diagonal over the SAR slider, split at
                    # the pane seals. No decals hiding the actual glass.
                    for x in (0,.5):
                        sheet('Livery',lambda u,v:panel(x+.016+.176*u+.261*v,.107+.374*v,.007),
                              'enamel',part,key,7,11)
                        sheet('Livery',lambda u,v:panel(x+.252+.179*u+.044*v,.923+.062*v,.008),
                              'enamel',part,key,6,3)
                if not self.longdeck and i!=0:
                    sheet('Livery',lambda u,v:panel(u,z+.026*v,.007),'orange',part,key,18,3)
                for t in [.13,.861]:
                    if i==0:continue
                    pt=panel(t,.066,.005)
                    rod('Fastener',pt,pt+Y*j*.006,.013,'silvergrey',part,key,8)
            if i==0:
                glazed('Pilot lower',quad(panel,0,1,0,.444),[(.052,.207),(.638,.211),(.723,.969),(.057,.961)],paint,part,key,r=.098)
                glazed('Pilot pane',quad(panel,0,.591,.444,1),[(.063,.087),(.926,.082),(.815,.929),(.082,.928)],paint,part,key,r=.109)
                glazed('Pilot vent',quad(panel,.591,1,.444,1),[(.088,.078),(.94,.083),(.842,.915),(.132,.927)],paint,part,key,r=.146)
                rail('Arm rest',edge(panel,.1,.467,.92,.467,8,-.055),.018,'sole',part,key)
                continue
            if i==1:
                sheet('Pillar',panel,paint,nu=9,nv=14)
                for h in [.176,.316]:
                    rail('Service step',edge(panel,.213,h,.608,h,7,.013),.023,'silvergrey','gear')
                continue
            f=.437 if i==3 else .45
            if i!=6:
                sheet('Slide skirt',quad(panel,0,1,0,f),paint,part,key,10,6)
            if i in (2,3):
                for u in [0,.5]:
                    sub=quad(panel,u,u+.5,f,1)
                    pts=[(.125,.178),(.925,.17),(.91,.878),(.133,.886)] if not u and i==2 else [
                         (.164,.208),(.886,.219),(.916,.857),(.161,.867)]
                    glazed('Sliding light' if i==3 else 'Exit',sub,pts,paint,part,key,r=.277)
            elif i==4:
                glazed('Aft observer',quad(panel,0,1,f,1),[(.379,.198),(.699,.192),(.72,.853),(.372,.861)],
                       paint,part,key,r=.307)
            else:
                glazed('Baggage hatch',panel,[(.192,.211),(.778,.189),(.797,.859),(.183,.87)],
                       paint,part,key,r=.26)
                rail('Door bar',edge(panel,.095,.097,.909,.097,9,-.034),.014,'kevlar',part,key)
        if not self.longdeck:
            for a,b in [(B,3.125),(3.125,4.51),(4.51,5.934),(5.934,7.36),(7.36,9.31)]:
                sheet('Livery',lambda u,v:self.skin(j,a+(b-a)*u,-.745+.118*v,.006),'trim',nu=19,nv=6)
        for s in [8.614,9.307,10.836,12.804,13.957]:
            rail('Frame',[self.skin(j,s,t,.005) for t in span(lo,pi/2,21)],.005,'silvergrey','fuselage')
        for a in ([10.134,10.823] if self.longdeck else [9.576]):
            sheet('Livery',lambda u,v:self.skin(j,a+.38*u+.38*v,lo+2.322*v,.007),
                  'enamel' if self.longdeck else 'orange',nu=8,nv=18)
        boom_text(self.id.upper(),lambda u,v:self.skin(j,11.532+.929*(u if j>0 else 1-u),-.247+.531*v,.011),'enamel')
    def model(self,stage,pod):
        setup(stage,self.D)
        for k,v in dict(trim=(.997,.138,.016) if self.longdeck else (.006,.238,.179),
                  marine=(.012,.028,.041),graphite=(.071,.085,.112),orange=(1,.17,.017)).items():
            d.M[k]=c.material(k,v,.12)
        d.M['paint']=d.M['trim'] if self.longdeck else d.M['enamel']
        for j,tag in SIDES:
            self.bottom(j)
            self.tank(j)
            self.flank(j,tag)
        self.landing()
        self.inside()
        P=self.P
        hooks=dict(cockpit=P(2.271,1.003,1.937),windshield=P(1.111,.615,2.154),
                    fuselage=P(4.857,1.002,1.61),gear=P(self.G,1.581,.348))
        if not pod:
            from puma_drive import fit
            fit(self,hooks)
        return hooks

    def inside(self):
        P=self.P
        # Four staggered seat rows for the transport version. SAR has a
        # longitudinal stretcher, equipment cabinet and observer seats.
        def seat(s,y,z,part,face=1):
            base=P(s,y,z+.317)
            tilt=Matrix.Rotation(rad(-6*face),3,Y)
            def cushion(o,w,d,h,mat):
                def a(x):return math.copysign(abs(x)**.416,x)
                strip('Seat',[[base+o+tilt@Vector((w*f*a(cos(t)),d*f*a(sin(t)),h*u))
                    for t in span(0,tau,14)[:-1]] for f,u in [(.781,-1),(1,-.71),(.993,.815),(.787,1)]],
                    mat,part,closed=True,caps=True)
            cushion(U*0,.182,.198,.066,'calf')
            cushion(-F*.191*face+U*.258,.043,.191,.263,'calf')
            cushion(-F*.216*face+U*.584,.062,.135,.086,'kevlar')
            for side in [-1,1]:
                mid=base+Y*.131*side
                rod('Harness',mid-F*.127*face+U*.498,base+U*.063,.017,'gold',part,None,7)
                rod('Chair bracket',mid-U*.339,mid-U*.047,.029,'silvergrey',part,None,7)
        pad('Deck',P(5.367,0,.818),F,Y,U,2.449,.876,.021,'seal')
        pad('Bulkhead',P(7.729,0,1.641),F,Y,U,.031,.87,.766,'linen')
        if self.longdeck:
            for s in [3.394,6.412,7.233]:seat(s,-.539,.836,'fuselage',-1 if s<4 else 1)
            pad('Medical locker',P(3.497,.554,1.359),F,Y,U,.352,.267,.541,'hems')
            for z in [1.027,1.386,1.735]:
                pad('Drawer',P(3.844,.554,z),F,Y,U,.021,.24,.149,'linen')
                rod('Drawer handle',P(3.88,.493,z),P(3.88,.621,z),.015,'sole','fuselage')
            pad('Patient bed',P(5.849,.567,1.224),F,Y,U,1.104,.287,.076,'hems')
            pad('Head rest',P(6.657,.566,1.326),F,Y,U,.179,.224,.059,'linen')
            for j in [-1,1]:
                y=.566+.289*j
                rod('Bed rail',P(4.704,y,1.236),P(6.964,y,1.236),.021,'steel','fuselage')
                for s in (5.007,6.678):rod('Bracket',P(s,y,.83),P(s,y,1.203),.024,'silver','fuselage')
            for s in [5.31,5.969,6.34]:
                pad('Restraint',P(s,.567,1.224),F,Y,U,.031,.293,.083,'sole')
        else:
            for i,s in enumerate([3.285,4.551,5.294,6.169,7.024]):
                for y in ([-.617,-.201,.216,.637] if i else [-.522,0,.522]):
                    seat(s,y,.84,'fuselage',-1 if not i else 1)
        pad('Aft deck',P(8.47,0,1.387),F,Y,U,.684,.759,.034,'graphite')
        for y in [-.469,0,.469]:
            pad('Dry bag',P(8.312,y,1.591),F,Y,U,.29,.188,.178,'hems')
            for s in (8.135,8.51):pad('Strap',P(s,y,1.595),F,Y,U,.02,.19,.181,'sole')
        pad('Crew deck',P(2.124,0,1.163),F,Y,U,.784,.822,.023,'graphite','cockpit')
        pad('Cockpit liner',P(2.358,0,2.548),F,Y,U,.243,.529,.023,'seal','cockpit')
        pad('Panel',P(1.59,0,1.635),F,Y,U,.16,.773,.221,'sole','cockpit')
        pad('Centre console',P(2.149,0,1.365),F,Y,U,.511,.162,.188,'ink','cockpit')
        for y in [-.49,.49]:
            seat(2.414,y,1.194,'cockpit')
            rail('Cyclic',[P(2.149,y,1.18),P(2.051,y,1.42),P(2.173,y,1.615)],.021,'sole','cockpit')
            rod('Collective',P(2.511,y+.216,1.256),P(2.122,y+.216,1.495),.02,'seal','cockpit')
        n=5 if self.longdeck else 4
        for i in range(n):
            pt=P(1.753,(i-(n-1)/2)*.299,1.65)
            pad('Display bezel',pt,F,Y,U,.02,.143,.137,'kevlar','cockpit')
            pad('Display',pt-F*.021,F,Y,U,.004,.121,.118,'screen' if i%2 else 'blue','cockpit')
            for h in [-.073,-.043,.034]:rod('Tape',pt-F*.025+U*h-Y*.103,pt-F*.025+U*h-Y*.046,.006,'ice','cockpit',None,7)
