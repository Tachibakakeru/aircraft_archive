"""Agusta A109S with Trekker kit, and A119 Mk II (Kx cockpit).

Section stations measured independently from A109S Trekker fig.7-1 C
and AW119 Mk II RFM fig.1. S runs aft from the nose, not from STA 0.
Cabin equipment, colours and exact hinge offsets are illustrative.
"""
from bell_singles import *

TREK=[(0,.014,.772,.805,2),(.028,.169,.731,.854,2.06),(.192,.362,.679,.956,2.24),
      (.596,.585,.624,1.112,2.446),(.933,.666,.613,1.226,2.674),(1.443,.723,.609,1.642,2.863),
      (1.808,.779,.607,1.936,3.224),(2.098,.826,.609,2.076,3.592),(2.679,.871,.613,2.173,3.798),
      (3.279,.881,.632,2.223,3.841),(4.125,.877,.674,2.234,3.777),(4.644,.866,.706,2.145,3.625),
      (5.201,.824,.736,2.014,3.364),(5.874,.739,.765,1.939,3.107),(6.362,.642,.844,1.932,2.691),
      (7.244,.409,1.136,2.133,2.354),(7.391,.375,1.172,2.159,2.251),(8.485,.28,1.448,2.204,2.188),
      (9.503,.172,1.732,2.261,2.049),(10.615,.109,1.993,2.332,2.06),(11.216,.014,2.138,2.202,2)]
KX=[(0,.009,.869,.898,2),(.034,.166,.815,.963,2.08),(.212,.398,.711,1.084,2.129),
    (.549,.574,.631,1.239,2.316),(.764,.633,.608,1.318,2.438),(1.226,.699,.589,1.705,2.781),
    (1.54,.754,.589,1.962,2.928),(1.921,.795,.595,2.093,3.192),(2.263,.823,.602,2.16,3.219),
    (2.973,.833,.61,2.186,3.39),(3.711,.829,.613,2.182,3.301),(4.317,.806,.62,2.092,3.179),
    (4.76,.771,.642,1.986,3.022),(5.236,.689,.729,1.971,2.779),(6.138,.546,.953,2.024,2.387),
    (6.892,.348,1.134,2.087,2.223),(7.709,.266,1.383,2.144,2.084),(8.411,.213,1.539,2.181,2.052),
    (9.012,.189,1.711,2.23,2.03),(9.832,.154,1.972,2.317,2.031),(10.703,.114,2.11,2.353,2.066),
    (11.144,.009,2.211,2.269,2)]

class Agusta(Ranger):
    R=5.415
    def __init__(self,name):
        self.trek=a=name=='aw109'
        # The distance between the rotor axes follows the rotor-turning
        # envelope, independent of the forward pitch of the static aircraft.
        self.D,self.M,self.rows=(12.96,4.066,TREK) if a else (12.92,3.586,KX)
        self.T=self.M+self.D-self.R-.97
        self.low,self.hi=(-.614,.822) if a else (-.739,.763)
        self.breaks=(2.522,4.104,5.508,6.521) if a else (2.135,3.415,4.971,5.982)
        self.sill=-.515 if a else -.537

    def post(self,t):
        return facing(1.509,2.09,-.554,.751,t) if self.trek else facing(1.278,1.709,-.526,.757,t)

    def nose(self,j):
        a=self.trek
        lo,b=self.low,self.hi
        P=self.P
        def rear(t):return self.post(t)+facing(0,.325 if a else .231,b,pi/2,t)
        def brow(t):return facing(.946 if a else .69,.838 if a else .615,.051,pi/2,t)
        # The windscreen side edge sweeps well back and the shoulder frame
        # is continuous with the sloping front door post.
        sheet('Radome',self.panel(j,0,brow,lo,pi/2),'coat','cockpit',nu=24,nv=29)
        fn=self.panel(j,brow,self.post,lo,-.104)
        glazed('Chin light',fn,[(.179,.143),(.93,.152),(.947,.941),(.381,.86)],'coat',r=.239)
        # Arc mapping avoids the pinched upper inboard corners of a
        # rectangular projection onto a superelliptic canopy.
        def screen(u,v,d=0):
            t=-.104+(pi/2+.104)*(1-(1-v)**1.529)
            return self.skin(j,brow(t)+(rear(t)-brow(t))*u,t,d)
        q=[(.102,.316),(.816,.036),(.937,.978),(.026,.985)] if a else [(.091,.237),(.803,.033),(.894,.98),(.033,.983)]
        curved_window('Windscreen',screen,q,'coat',r=.174,edge_steps=17)
        rail('Wiper',edge(screen,.111,.614,.814,.739,22,.022),.01,'sole','windshield')
        rail('Wiper arm',edge(screen,.987,.878,.468,.648,13,.026),.013,'steel','windshield')
        if a:
            p=P(.893,j*.494,.951)
            rod('Air data',p,p+.12*F+.19*j*Y,.017,'steel','cockpit')
        if a:
            sheet('Anti-glare',lambda u,v:self.skin(j,.162+.668*u,1.023+.546*v,.007),
                  'graphite','cockpit',nu=19,nv=8)
        lamp=P(.614,j*.177,.643)
        rod('Search lamp',lamp+.119*F-.043*U,lamp-.057*F,.068,'graphite','cockpit')
        rod('Light',lamp+.127*F-.046*U,lamp+.113*F-.042*U,.058,'ice','cockpit')
        def skylight(u,v,d=0):
            t=b+(pi/2-b)*v
            s=rear(t)+(.657 if a else .581)*u
            return self.skin(j,s,t,d)
        glazed('Skylight',skylight,[(.099,.07),(.764,.086),(.982,.678),(.087,.794)],'coat',r=.31)
        sheet('Crown',self.panel(j,lambda t:rear(t)+(.657 if a else .581),7.84,b,pi/2),'coat',nu=42,nv=16)
        if not a:
            rail('Probe',[P(.541,.092*j,1.225),P(.563,.092*j,1.433),P(.296,.108*j,1.375)],.013,'steel','cockpit')

    def doors(self,j,tag):
        a=self.trek
        lo,b=self.low,self.hi
        _,second,hold,end=self.breaks
        def jamb(t):return self.breaks[0]+facing(-.071,.167,self.sill,b,t)
        def aft(t):return second+facing(-.084,.151,self.sill,b,t)
        sheet('Threshold',self.panel(j,self.post,aft,lo,self.sill),'coat',nu=28,nv=8)
        for front,l,r in [(True,self.post,jamb),(False,jamb,aft)]:
            opening=self.panel(j,l,r,self.sill,b)
            fn=quad(opening,.019,.984,.029 if front else .026,.978)
            part='cockpit' if front else 'fuselage'
            key=('pilot_' if front else 'passenger_')+tag
            if front:
                door_axis(fn,j,key,False,part,'crew_door',71,.046,.055)
            else:
                slide('runner_'+tag,'cabin_doors',part,(0,.16*j,0),motion=[(0,0),(.166,1),(1,1)])
                slide(key,'cabin_doors',part,(-1.487 if a else -1.151,0,0),'runner_'+tag,
                      motion=[(0,0),(.185,0),(1,1)])
                for t in (.093,.941):
                    rod('Trolley',fn(.71,t,-.103),fn(.876,t,-.103),.013,'steel',part,'runner_'+tag)
                for t in (self.sill-.049,b+.036):
                    rail('Door slide',[self.skin(j,s,t,.008) for s in span(jamb(t),hold+.1,28)],
                         .014,'graphite',part)
            sill(opening,'Reveal',part,None)
            sill(fn,'Door lip',part,key,'sole')
            latch(fn,.707,.179 if front and a else .107,part,key)
            if front:
                if not a:
                    glazed('Lower pane',quad(fn,0,1,0,.293),[(.067,.202),(.896,.214),(.937,.822),(.113,.932)],'coat',part,key,r=.258)
                glass=fn if a else quad(fn,0,1,.293,1)
                q=[(.117,.294),(.941,.31),(.94,.957),(.157,.956)] if a else [(.089,.112),(.901,.113),(.918,.932),(.109,.939)]
                curved_window('Pilot pane',glass,q,'coat',part,key,edge_steps=12,rings=14,r=.202)
                if not a:
                    rail('Vent frame',edge(glass,.132,.512,.884,.512,12,.012),.008,'sole',part,key)
                    rail('Vent frame',edge(glass,.576,.137,.576,.512,9,.012),.008,'sole',part,key)
            else:
                for n in range(2 if a else 1):
                    glass=quad(fn,.5*n,.5*n+.5,0,1) if a else fn
                    q=[(.071,.301),(.913,.313),(.939,.874),(.091,.9)] if a else [(.072,.349),(.904,.388),(.888,.906),(.059,.917)]
                    curved_window('Cabin pane',glass,q,'coat',part,key,r=.254,edge_steps=11,rings=14)
        fn=self.panel(j,aft,hold,lo,b)
        if not a:
            glazed('Quarter light',quad(fn,0,.279,0,1),[(.076,.396),(.835,.423),(.827,.848),(.098,.844)],'coat',r=.317)
            fn=quad(fn,.279,1,0,1)
        sheet('Turning frame',fn,'coat',nu=22,nv=19)
        cap=fn(.597,.638)
        rod('Cap',cap,cap+Y*.017*j,.083 if a else .069,'graphite','fuselage',None,22)
        for ang in (0,pi):
            p=cap+U*.043*cos(ang)
            rod('Cap bolt',p+Y*.014*j,p+Y*.023*j,.008,'steel','fuselage',None,9)
        # Port-only access to the compartment behind the cabin.
        if j==1:
            sheet('Baggage sill',self.panel(j,hold,end,lo,-.314),'coat')
            sheet('Hatch rim',self.panel(j,hold,end,.438,b),'coat')
            self.luggage(j,self.panel(j,hold,end,-.314,.438))
        else:
            sheet('Starboard skin',self.panel(j,hold,end,lo,b),'coat',nu=15,nv=16)
        sheet('Tail cone',self.panel(j,end,7.84,lo,b),'coat',nu=24,nv=15)
        sheet('Boom',self.panel(j,7.84,self.rows[-1][0],lo,pi/2),'trim',nu=37,nv=23)
        for s in (7.39,8.473,9.655):
            rail('Splice',[self.skin(j,s,t,.004) for t in span(lo,pi/2,18)],.008,'silvergrey','fuselage')

    def keel(self,j):
        a=self.trek
        tip=self.rows[-1][0]
        sheet('Belly',self.panel(j,0,tip,-pi/2,self.low),'trim',nu=107,nv=18)
        sheet('Cheatline',lambda u,v:self.skin(j,tip*u,self.low-.079+.064*v,.004),
              'stripe','fuselage',nu=124,nv=4)
        # Sweep up from the lower body to the tailcone aft of the luggage hatch.
        start=self.breaks[3]+.041
        def band(u,v,d):
            x=start+(7.84-start)*u
            e=self.low+(pi/2-self.low)*u**1.668
            return self.skin(j,x,self.low+(e-self.low)*v,d)
        sheet('Sweep',lambda u,v:band(u,v,.006),'trim',nu=26,nv=17)
        rail('Piping',[band(t,1,.009) for t in span(0,1,32)],.009,'stripe','fuselage')
        P=self.P
        w=1.05
        s=1.682 if a else 1.39
        z=.046
        def x(t):return P(s+t,j*w,z)
        # Two inclined, faired struts and the smaller steps welded to them.
        mid=3.74 if a else 3.523
        rail('Runner',[x(t)+U*b for t,b in [(0,.163),(.079,.098),(.158,.053),(.269,.018),(.406,0),(mid-.108,0),(mid,.017)]],
             z,'kevlar','gear')
        for u in [.603 if a else .566,mid-.379 if a else mid-.42]:
            f=x(u)
            p=f+U*.035
            midline=[p,f-j*.061*Y-F*.03+U*.284,f-.318*j*Y-.064*F+U*.599,f-.546*j*Y-.11*F+U*.74]
            rail('Strut',midline,.04,'silvergrey','gear')
            rail('Shoe',[f-.149*F,f+.162*F],.046,'graphite','gear')
            rail('Footstep',[midline[1],midline[1]+F*.248],.023,'graphite','gear')
            rod('Gusset',midline[1],midline[1]+.07*U,.047,'steel','gear')
        if not a:
            # The Kx brochure and RFM show a boarding step below the slider.
            p=P(3.012,.812*j,.437)
            rail('Cabin step',[p+.194*F+U*.313-Y*j*.327,p+.194*F+U*.16,p+.194*F,
                p-.231*F,p-.231*F+U*.16,p-.231*F+U*.313-Y*j*.327],.022,'steel','gear')
        else:
            for t in (1.341,2.417):
                rod('Step support',x(t)-Y*.096*j+U*.44,x(t)-Y*.38*j+U*.708,.014,'steel','gear')
            rail('Cabin step',[x(t)-Y*.096*j+U*.44 for t in (1.21,2.565)],.022,'graphite','gear')

    def inside(self):
        a=self.trek
        P=self.P
        end=4.797 if a else 4.38
        seat=2.307 if a else 1.934
        pad('Cabin floor',P((end+1.317)/2,0,.864),F,Y,U,(end-1.317)/2,.693,.016,'graphite')
        pad('Firewall',P(end,0,1.404),F,Y,U,.043,.679,.542,'linen')
        for x,face in [(seat+.663,-1),(end-.413,1)]:
            for y in (-.451,0,.451):
                seating(P,x,y,.887,face,'fuselage','calf')
        for j,_ in SIDES:
            seating(P,seat,.384*j,.887,1,'cockpit','kevlar')
            p=P(seat-.531,.309*j,1.364)
            pad('Glare shield',p,F,Y,U,.148,.285,.162,'sole','cockpit')
            for t in ((-.145,.128) if a else (0,)):
                q=p+Y*t-F*.162
                w=.119 if a else .212
                pad('Display',q,F,Y,U,.018,w,.138,'screen','cockpit')
                pad('Horizon',q-F*.019+U*.066,F,Y,U,.002,w*.771,.048,'hems','cockpit')
                for i in (1,-1):
                    rod('Dial',q-.027*F+Y*i*(w-.021)-U*.112,q-.037*F+Y*i*(w-.021)-U*.112,
                        .012,'silver','cockpit',None,12)
            rail('Cyclic',[P(seat-.328,.39*j,.889),P(seat-.332,.39*j,1.159),
                P(seat-.239,.396*j,1.324),P(seat-.218,.403*j,1.396)],.018,'steel','cockpit')
            rod('Grip',P(seat-.237,.394*j,1.31),P(seat-.202,.41*j,1.445),.025,'graphite','cockpit')
            rail('Collective',[P(seat+.111,.385*j+.221,.893),P(seat-.29,.385*j+.221,1.218)],.021,'sole','cockpit')
        pad('Avionics pedestal',P(seat-.362,0,1.063),F,Y,U,.29,.119,.198,'kevlar','cockpit')
        for i in range(4):
            pad('Radio',P(seat-.469+.097*i,0,1.265),F,Y,U,.036,.094,.009,'steel','cockpit')
        return dict(gear=P(2.409,1.048,.092),cockpit=P(seat,.794,1.604),
                    windshield=P(seat-.921,.461,1.542),fuselage=P(seat+1.196,.824,1.485))

    def model(self,stage,pod):
        setup(stage,self.D)
        for k,v in dict(coat=(.931,.943,.964),trim=(.924,.473,.006) if self.trek else (.008,.043,.135),
                        graphite=(.052,.064,.082),pewter=(.302,.361,.412)).items():
            d.M[k]=c.material(k,v,.193)
        for j,tag in SIDES:
            self.nose(j)
            self.doors(j,tag)
            self.keel(j)
        anchors=self.inside()
        if not pod:
            from agusta_drive import fit
            fit(self,anchors)
        return anchors
