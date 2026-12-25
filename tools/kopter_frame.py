"""Kopter AW09 development aircraft, training illustration. Dimensions and
door angles from Leonardo THI 01/2025 sections 3.2, 3.3. Shape and colours
draw on their PS4 photographs. Station 0 is the forward tip of the bubble.
"""
from bell_singles import *

class Kopter(Ranger):
    D,R,M=13.10,5.48,3.42
    S=3.854
    rows=[(0,.012,1.213,1.253,2),(.046,.218,1.126,1.334,2.074),
        (.18,.403,1.036,1.481,2.208),(.421,.586,.961,1.676,2.218),(.786,.725,.887,1.967,2.404),
        (1.137,.818,.801,2.171,2.658),(1.584,.887,.723,2.368,2.856),
        (2.12,.934,.634,2.51,2.994),(2.71,.965,.589,2.639,3.11),
        (3.19,.954,.58,2.791,3.019),(3.556,.901,.583,2.824,2.823),
        (S,.853,.649,2.853,2.777)]
    lo,hi=-.917,.689

    def glass(self,j):
        P=self.P
        # Upper and lower glazing meet along the anti-glare belt.
        def bubble(u,v,d=0,lower=False):
            a=-pi/2 if lower else -.021
            b=-.021 if lower else pi/2
            t=a+(b-a)*(v**1.474 if lower else 1-(1-v)**1.474)
            s=self.jamb(t)
            return self.skin(j,.016+(s-.016)*u,t,d)
        for lo,hi in ((-pi/2,-.021),(-.021,pi/2)):
            sheet('Nose tip',self.panel(j,0,.016,lo,hi),'sole','windshield',nu=8,nv=22)
        curved_window('Windscreen',bubble,[(.022,.03),(.977,.042),(.962,.87),(.04,.982)],
                      'sole',r=.104,edge_steps=21)
        curved_window('Observation',lambda u,v,d=0:bubble(u,v,d,True),
                      [(.181,.087),(.936,.23),(.978,.951),(.056,.932)],'sole',r=.198,edge_steps=15,rings=18)
        rail('Windshield arm',edge(bubble,.204,.244,.674,.68,31,.017),.009,'kevlar','windshield')
        rail('Wiper',edge(bubble,.41,.698,.864,.591,34,.021),.009,'ink','windshield')
        fn=self.panel(j,self.jamb,2.764,self.hi,pi/2)
        glazed('Skylight',fn,[(.078,.118),(.651,.106),(.814,.866),(.137,.919)],'flame','windshield',r=.271)
        sheet('Nose pan',self.panel(j,self.jamb,self.S,-pi/2,self.lo),'coat',nu=40,nv=13)
        sheet('Roof',self.panel(j,2.764,self.S,self.hi,pi/2),'flame',nu=14,nv=13)
        center=P(.371,.121*j,1.163)
        rod('Lamp',center+F*.241,center+F*.314,.049,'steel','cockpit')
        rod('Filament',center+F*.308,center+F*.318,.037,'ice','cockpit')
    def jamb(self,t):
        return facing(.817,.921,self.lo,-.011,t)+facing(0,.687,-.011,self.hi,t)+facing(0,.342,self.hi,pi/2,t)
    def doors(self,j,tag):
        H,K=self.hi,self.lo
        def front(t):return facing(1.807,2.157,K,H,t)
        def rear(t):return facing(2.714,2.986,K,H,t)
        for crew,m,n in ((True,self.jamb,front),(False,front,rear)):
            ch='crew_door' if crew else 'cabin_doors'
            part='cockpit' if crew else 'fuselage'
            k=('pilot_' if crew else 'passenger_')+tag
            fn=self.panel(j,m,n,K,H)
            pane=quad(fn,.019,.981,.036,.98)
            if crew:
                door_axis(pane,j,k,False,part,ch,70,.063,.067)
            else:
                slide('runner_'+tag,ch,part,(0,.179*j,0),motion=[(0,0),(.152,1),(1,1)])
                slide(k,ch,part,(-.949,0,0),'runner_'+tag,motion=[(0,0),(.161,0),(1,1)])
                for v in (.058,.985):
                    t0=pane(.129,v,-.071)
                    t1=pane(.303,v,-.079)
                    rod('Runner',t0,t1,.012,'pewter',part,'runner_'+tag)
            sill(fn,'Frame',part,None)
            sill(pane,'Gasket',part,k,'sole')
            # Two glazed levels as shown in THI Fig. 10, with the lower visibility kit.
            belt=.45 if crew else .513
            lower=quad(pane,0,1,0,belt)
            upper=quad(pane,0,1,belt,1)
            points=[(.067,.081),(.935,.159),(.955,.911),(.053,.945)] if crew else [
                (.068,.085),(.941,.074),(.941,.943),(.058,.948)]
            curved_window('Pilot pane' if crew else 'Cabin pane',upper,points,'sole',part,k,
                          r=.19 if crew else .117,edge_steps=13,rings=16)
            glazed('Observation',lower,[(.062,.147),(.857,.133),(.926,.81),(.099,.833)],
                'enamel' if crew else 'flame',part,k,r=.186)
            latch(pane,.706 if crew else .157,belt-.026,part,k)
            if crew:
                for u in (.33,.739):
                    rail('Vent',edge(upper,u,.269,u,.586,9,-.014),.005,'steel',part,k)
                for v in (.269,.586):
                    rail('Vent',edge(upper,.33,v,.739,v,9,-.014),.005,'steel',part,k)
        panel=self.panel(j,rear,self.S,K,H)
        glazed('Quarter',quad(panel,0,1,.512,1),[(.073,.101),(.606,.121),(.706,.912),(.078,.943)],
             'flame',r=.153)
        sheet('Waist',quad(panel,0,1,0,.512),'coat')
        for v in (.011,.99):
            rail('Slide guide',edge(panel,0,v,1,v,17,.016),.016,'pewter','fuselage')
        for i in range(3):
            def peak(u,v,d=0):
                x=(i+u)/3
                high=.157+.153*abs(2*u-1)+.123*x
                return panel(x,high+v*(.513-high),.006)
            sheet('Peak',peak,'flame',nu=8,nv=5)
            rail('Pinstripe',edge(peak,0,0,1,0,10),.009,'pewter','fuselage')
        p=panel(.822,.431,.005)
        rod('Fuel cap',p,p+Y*j*.018,.055,'steel','fuselage')

    def stern(self,j,tag):
        # The split doors hinge along the inclined lower longerons. Their
        # free edges travel down and out before lifting clear of the opening.
        P=self.P
        A=P(self.S,.649*j,.836)
        B=P(5.312,.649*j,1.816)
        axis=(B-A).normalized()
        N=Vector((-axis.z,0,axis.x))
        def seam(v):return A.lerp(B,v)
        def rear(u,v,d=0):
            p=seam(v)
            a=sin(u*pi/2)
            return p-j*Y*(.649*u)+N*(d+(.118+.052*sin(v*pi))*a)
        # Use the same door boundary for the edge of the aft cabin skin,
        # then ease from the bulbous shoulder to the tail boom root.
        split=-.964
        def shoulder(u,v):
            a=self.skin(j,self.S,split+(pi/2-split)*u)
            a+=(A-self.skin(j,self.S,split))*(1-u)**3
            r=cos(pi/2*u)
            b=P(5.312+.124*sin(pi/2*u),j*.649*r**.783,1.816+.691*sin(pi/2*u))
            p=a.lerp(b,v)+Vector((0,.057*j,.117))*sin(v*pi)*sin(u*pi/2)
            # The roof under the inspection opening is also the engine bed.
            p.z-=min(1,v*8.3)*min(1,(1-v)*5)*.323*facing(0,1,.416,.96,u)
            return p
        for l,r,col in [(0,.304,'coat'),(.304,.452,'flame'),(.452,1,'flame')]:
            sheet('Aft section',lambda u,v:shoulder(l+(r-l)*u,v),col,nu=18,nv=21)
        def deck(u,v):
            p=rear(u,1)
            q=shoulder(1-(1-u)**1.393,1)
            return p.lerp(q,v)+F*(-.289)*sin(pi*v)*u
        sheet('Ramp roof',deck,'flame',nu=25,nv=19)
        def bottom(u,v):
            p=rear(u,0)
            q=self.skin(j,self.S,split-(pi/2+split)*u)
            return p.lerp(q,v)-U*.019*sin(pi*v)
        sheet('Ramp lip',bottom,'coat',nu=22,nv=12)
        strip('Sill web',[[P(3.82,j*.649*(1-u),.862),rear(u,0)] for u in span(0,1,21)],
              'pewter','fuselage')
        # Continue the fixed sill around all three edges of the cutout.
        for a,b,z,w in ((0,.022,0,1),(.022,1,0,.013),(.022,1,.987,1)):
            sheet('Flange',quad(rear,a,b,z,w),'coat',nu=17,nv=13)
        key='shell_'+tag
        def door(u,v,d=0):return rear(.038+.958*u,.026+.948*v,d)
        pin=seam(.097)+j*.043*Y+N*.041
        joint(key,pin,axis,rad(-j*140),'cargo_aft','fuselage')
        sheet('Ramp',door,'coat','fuselage',key,28,32)
        sheet('Inner ramp',lambda u,v:door(u,v,-.028),'linen','fuselage',key,25,24)
        strip('Gasket',[loop(door,z) for z in (0,-.028)],'seal','fuselage',key,True)
        for t in (.107,.867):
            p=pin+axis*((B-A).length*t-.161)
            rod('Hinge',p-axis*.068,p+axis*.068,.015,'pewter','fuselage',key)
            rod('Hinge arm',p,door(.079,t,.012),.014,'silvergrey','fuselage',key)
            seat=p-.092*axis
            rod('Socket',seat-.024*axis,seat+.023*axis,.021,'steel','fuselage')
            rod('Stay',seat-.014*axis,shoulder(.057,t-.049),.019,'silvergrey','fuselage')
        for t in (.167,.767):
            rail('Stiffener',edge(door,.034,t,.962,t,16,-.037),.014,'seal','fuselage',key)
        rail('Handle',edge(door,.828,.321,.831,.431,8,.024),.017,'graphite','fuselage',key)
        for u in (.39,.819):
            rail('Latch',edge(door,u-.039,.954,u+.053,.954,7,-.038),.011,'steel','fuselage',key)

    def skids(self,j):
        P=self.P
        y=j*1.119
        q=lambda x,z:P(x,y,z)
        rail('Runner',[q(1.317+.594*t,.045+.371*(1-t)**1.704) for t in span(0,1,18)]
             +[q(4.417,.045),q(4.562,.068)],.045,'sole','gear')
        for x in [2.227,3.927]:
            curve=[P(x-(.331*cos(t) if x>3 else 0),j*(.279+.84*sin(t)),.082+.669*cos(t)) for t in span(0,pi/2,23)]
            rail('Saddle',curve,.041,'sole','gear')
            rod('Clamp',q(x-.109,.056),q(x+.125,.056),.046,'pewter','gear')
            pad('Skid shoe',q(x,.019),F,Y,U,.142,.036,.019,'steel','gear')
            if x>3:
                foil('Rear spat',[(p+.113*F,.413+.032*i/23) for i,p in enumerate(curve)],-F,Y,'coat','gear',tc=.199)
            rail('Bracket',[P(x,j*1.041,.476),P(x-.139 if x>3 else x,j*.966,.469),curve[14]],.026,'steel','gear')
        rail('Step',[P(x,j*1.046,.478) for x in (2.12,4.116)],.018,'silvergrey','gear')
        pad('Boarding tread',P(3.129,j*1.007,.486),F,Y,U,1.014,.085,.018,'graphite','gear')

    def cabin(self):
        P=self.P
        pad('Level floor',P(2.366,0,.855),F,Y,U,1.46,.662,.021,'pewter')
        for y in (-.525,-.204,.204,.525):
            rail('Tie rail',[P(.97,y,.88),P(3.817,y,.88)],.013,'silvergrey','fuselage')
        for j,tag in SIDES:
            y=j*.371
            seating(P,1.699,y,.885,1,'cockpit','graphite')
            for c1 in (-1,1):seating(P,3.231,j*.437+.216*c1,.885,1,'fuselage','calf')
            q=P(1.426,y,.887)
            rail('Cyclic',[q,q+.327*U,q+.41*U-.126*F],.018,'graphite','cockpit')
            rod('Grip',q+.383*U-.095*F,q+.53*U-.162*F,.028,'sole','cockpit')
            rail('Collective',[q+Y*.229-F*.388,q+Y*.229+U*.289],.022,'sole','cockpit')
        pad('Pedestal',P(1.131,0,1.082),F,Y,U,.372,.124,.206,'kevlar','cockpit')
        pad('Hood',P(.975,0,1.451),F,Y,U,.22,.464,.157,'sole','cockpit')
        for i in [-1,0,1]:
            q=P(1.196,i*.297,1.455)
            pad('G3000H',q,F,Y,U,.011,.137,.121,'screen','cockpit')
            pad('PFD',q-.013*F+.057*U,F,Y,U,.003,.128,.047,'hems' if i else 'sea','cockpit')
            for j in (-1,1):
                p=q-U*.112+j*.113*Y
                rod('Encoder',p,p-F*.021,.009,'silver','cockpit',None,10)
        for i in range(5):
            pad('Radio',P(1.223+.059*i,0,1.29),F,Y,U,.022,.112,.007,'steel','cockpit')

    def model(self,stage,pod):
        setup(stage,self.D)
        for k,v in dict(coat=(.936,.947,.953),pewter=(.317,.373,.422),graphite=(.06,.08,.103)).items():
            d.M[k]=c.material(k,v,.202)
        for j,tag in SIDES:
            self.glass(j)
            self.doors(j,tag)
            self.stern(j,tag)
            self.skids(j)
        self.cabin()
        P=self.P
        a=dict(cockpit=P(1.511,.866,1.793),windshield=P(.621,.52,1.711),
               fuselage=P(2.482,.957,1.426),gear=P(3.808,1.097,.348))
        if not pod:
            from kopter_drive import fit
            fit(self,a)
        return a
