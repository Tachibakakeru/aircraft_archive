"""Airbus light twin installations. Measured stations in metres from the nose.
H140: Airbus Rotor 137, pp. 4–17 (development configuration).
H145: MBB-BK117 D-3 low skid option, Airbus 3061-S-00 rev.1 p. 4.
Common topology helpers do not rescale a fuselage between aircraft.
"""
from functools import lru_cache
from airframe_parts import *
from h125_frame import F,Y,U,quad,sheet,edge,sill,facing,hang,rail,pad,boom_text,SIDES
from h135_frame import setup
from h125_frame import glazed as curved_window

def glazed(name,*args,**kw):
    # The large windscreen needs more sections than the near-flat windows.
    curved_window(name,*args,**kw,edge_steps=14 if name=='Windscreen' else 8,rings=11)

def latch(fn,u,v,part,key):
    rail('Door pull',[fn(u+t,v,.01+.021*sin(pi*t/.118)) for t in span(0,.118,9)],.009,'steel',part,key)
    rod('Lock',fn(u-.014,v,.002),fn(u-.014,v,.014),.012,'silvergrey',part,key,12)

# station, semibeam, keel, roof, superellipse exponent
PROTOTYPE=[(0,.012,1.208,1.243,2),(.064,.182,1.131,1.296,2.15),(.242,.376,1.037,1.454,2.43),
 (.518,.596,.934,1.693,2.56),(.822,.717,.827,1.934,2.712),
 (1.134,.761,.727,2.127,2.886),(1.481,.797,.638,2.258,3.116),
 (1.944,.835,.558,2.328,3.583),(2.639,.846,.514,2.378,3.981),
 (3.554,.836,.486,2.418,3.94),(4.297,.803,.514,2.418,3.56),(4.471,.772,.566,2.419,3.287)]
D3=[(0,.019,1.241,1.308,2),(.028,.236,1.184,1.416,2.03),(.155,.439,1.056,1.601,2.232),
 (.445,.629,.923,1.838,2.392),(.761,.734,.846,2.049,2.566),(.969,.792,.763,2.151,2.751),
 (1.361,.849,.698,2.292,3.15),(1.807,.865,.643,2.391,3.57),
 (2.549,.862,.563,2.392,3.75),(3.196,.859,.507,2.359,3.59),
 (3.874,.845,.476,2.323,3.316),(4.267,.812,.45,2.287,3.128),(4.558,.793,.469,2.242,3.06)]

class Twin:
    def __init__(self,id):
        self.new=id=='h140'
        self.R=5.4
        if self.new:
            self.D,self.M,self.H=13.30,3.785,3.89
            self.shape=PROTOTYPE
            self.post,self.end,self.rear=1.926,3.184,4.471
            self.lo,self.hi=-.704,.698
            self.paint,self.cap,self.trim='enamel','marine','carbon'
        else:
            self.D,self.M,self.H=13.54,3.55,4.
            self.shape=D3
            self.post,self.end,self.rear=1.795,3.048,4.558
            self.lo,self.hi=-.722,.728
            self.paint,self.cap,self.trim='enamel','marine','ruby'
    def p(self,s,y,z):return Vector((self.D/2-self.R+self.M-s,y,z))
    @lru_cache(maxsize=8192)
    def sample(self,s):return c.profile(self.shape,s)
    def skin(self,j,s,t,d=0):
        w,b,h,n=self.sample(s)
        a=sin(t)
        q=(1-abs(a)**n)**(1/n) if abs(t)<pi/2-.000001 else 0
        return self.p(s,j*q*(w+d),(b+h)/2+a*((h-b)/2+d))
    def slice(self,j,a,b,lo,hi):
        def pt(u,v,d=0):
            t=lo+(hi-lo)*v
            l=a(t) if callable(a) else a
            h=b(t) if callable(b) else b
            return self.skin(j,l+(h-l)*u,t,d)
        return pt
    def nose(self,j):
        t3=self.new
        cowl='carbon' if t3 else 'enamel'
        l,h=self.lo,self.hi
        a,b=(.791,1.411) if t3 else (.577,1.342)
        sill_t=-.22 if t3 else -.142
        first=lambda t:facing(a,b,l,h,t)
        centre=lambda t:facing(.128 if t3 else .038,.004,-.25,1.31,t)
        for low,high in ((-pi/2,l),(l,sill_t),(sill_t,pi/2)):
            sheet('Nose radome',self.slice(j,0,centre,low,high),'enamel',nu=17,nv=17)
        sheet('Belly bow',self.slice(j,centre,first,-pi/2,l),'enamel',nu=19,nv=18)
        glazed('Footlight',self.slice(j,centre,first,l,sill_t),
               [(.014,.521),(.884,.017),(.992,.942),(.011,.889)] if t3 else
               [(.086,.305),(.836,.049),(.912,.904),(.031,.953)],cowl,r=.269)
        crown=.428 if t3 else .355
        def split(t):return first(t)+crown*max(0,t-h)/(pi/2-h)
        def main(u,v,d=0):
            t=sill_t+v*(pi/2-sill_t)
            if t>h:
                x=(t-h)/(pi/2-h)
                t=h+(pi/2-h)*(1-(1-x)**1.46*(1+.46*x))
            return self.skin(j,centre(t)+(split(t)-centre(t))*u,t,d)
        glazed('Windscreen',main,[(.018,.053),(.965,.018),(.929,.981),(.021,.985)]
               if t3 else [(.016,.013),(.961,.056),(.926,.973),(.013,.989)],cowl,r=.151 if t3 else .209)
        rail('Wiper motor',edge(main,.091,.199,.409,.137,d=.024),.009,'steel','windshield')
        rail('Wiper blade',edge(main,.115,.164,.918,.055,d=.014),.009,'kevlar','windshield')
        if t3:
            rail('Pier',edge(main,.973,.079,.937,.873,d=.009),.014,'carbon','windshield')
        else:
            # D-3 roof lights have their own cut-out.
            glazed('Skylight',self.slice(j,split,2.765,h,pi/2),[(.143,.084),(.928,.112),(.894,.749),(.035,.713)],'enamel',r=.225)
        sheet('Crown',self.slice(j,split if t3 else 2.765,self.rear,h,pi/2),'enamel',nu=43,nv=25)
        return first

    def flank(self,j,tag):
        a=self.nose(j)
        b,e,r=self.post,self.end,self.rear
        for start,stop,crew in ((a,b,True),(b,e,False)):
            key=('pilot_' if crew else 'passenger_')+tag
            part='cockpit' if crew else 'fuselage'
            sheet('Belly',self.slice(j,start,stop,-pi/2,self.lo),'enamel',nu=14,nv=18)
            fn=self.slice(j,start,stop,self.lo,self.hi)
            sill(fn,'Margin '+key,part,None)
            def panel(u,v,d=0):
                bevel=max(0,1-u/.206)**2*max(0,1-v/.169)**2 if crew else 0
                return fn(.018+.965*u,.016+.963*v+.075*bevel,d)
            if crew:hang(panel,key,j,'crew_door',angle=65 if self.new else 72)
            else:
                channel='cabin_doors'
                carriage='runner_'+tag
                slide(carriage,channel,part,(0,j*(.151 if self.new else .187),0),
                      motion=[(0,0),(.183,1),(1,1)])
                rod('Truck',panel(.819,.183,-.073),panel(.912,.183,-.073),.012,'steel',part,carriage)
                slide(key,channel,part,(b-e+.023,0,0),carriage,motion=[(0,0),(.191,0),(1,1)])
                for t in [self.lo-.036,self.hi+.069]:
                    rail('Slide rail',[self.skin(j,s,t,.014) for s in span(e,r-.057,24)],.012,'seal',part)
            sill(panel,'Door edge',part,key,'seal')
            if self.new:
                glass=[(.052,.031),(.936,.071),(.907,.907),(.061,.946)] if crew else [
                    (.055,.084),(.943,.072),(.908,.867),(.039,.943)]
                sheet('Livery',quad(panel,0,1,0,.319),'enamel',part,key,18,9)
                glazed('Panorama',quad(panel,0,1,.319,1),glass,'carbon',part,key,.184)
                sheet('Livery',lambda u,v:panel(u,.292+.031*v,.005),'marine',part,key,21,2)
            else:
                glass=[(.054,.323),(.921,.345),(.946,.928),(.118,.829)] if crew else [
                    (.054,.406),(.923,.363),(.941,.896),(.061,.938)]
                glazed('Pilot' if crew else 'Cabin light',panel,glass,'enamel',part,key,.186)
                for t,col in [(.119,'ruby'),(.163,'saffron'),(.206,'marine')]:
                    sheet('Stripe',lambda u,v:panel(u,t+.031*v,.004),col,part,key,17,2)
            if crew:
                for v in (.486,.802):
                    rail('Runner',edge(panel,.222,v,.819,v,d=-.021),.005,'silvergrey',part,key)
                for u in (.432,.809):rail('Hatch',edge(panel,u,.486,u,.802,d=-.012),.005,'steel',part,key)
                rail('Pilots armrest',edge(panel,.246,.303,.777,.308,d=-.058),.018,'calf',part,key)
            latch(panel,.722 if crew else .059,.255,part,key)
            if not crew:
                rail('Slide grip',edge(panel,.055,.294,.596,.291,d=.02),.016,'seal',part,key)
        sheet('Belly',self.slice(j,e,r,-pi/2,self.lo),'enamel',nu=17,nv=19)
        wall=self.slice(j,e,r,self.lo,self.hi)
        if self.new:
            sheet('Livery',quad(wall,0,1,0,.33),'enamel')
            glazed('Aft wedge',quad(wall,0,1,.33,1),[(.073,.095),(.584,.106),(.812,.774),(.064,.932)],'carbon',r=.22)
            sheet('Livery',lambda u,v:wall(.063+.937*u,.309+.059*v,.004),'marine',nu=22,nv=3)
        else:
            glazed('Square port',quad(wall,0,.637,0,1),[(.134,.483),(.872,.454),(.911,.858),(.119,.902)],'enamel',r=.159)
            glazed('Aft port',quad(wall,.637,1,0,1),[(.081,.454),(.518,.46),(.915,.806),(.061,.838)],'enamel',r=.162)
            for t,col in [(.119,'ruby'),(.163,'saffron'),(.206,'marine')]:
                sheet('Stripe',lambda u,v:wall(u,t+.031*v,.005),col,nu=17,nv=2)
        rod('Filler ring',wall(.766,.239),wall(.766,.239,.025),.059,'seal','fuselage',None,24)
        rod('Filler cap',wall(.766,.239,.025),wall(.766,.239,.027),.048,'steel','fuselage',None,24)

    def gate(self,j,tag):
        # The H140 loading ramp is longer and the upper return meets its
        # elevated boom. D-3: narrow glazed tailgate and a lower threshold.
        p=self.p
        r=self.rear
        k='shell_'+tag
        foot,head,x0,x1,z0,z1=((-.722,.332,4.931,6.224,.852,1.954) if self.new else
                               (-.721,.297,5.103,6.144,.754,1.774))
        def leaf(u,v,d=0):
            a=u*pi/2
            side=self.skin(j,r,foot+(head-foot)*v,d)
            s=x0+(x1-x0)*v
            pole=p(s+d,0,z0+(z1-z0)*v)
            q=side.lerp(pole,sin(a))
            q.y=side.y*max(0,1-sin(a)**(3.833-1.014*v))**.449
            return q
        for t,phi,edgepoint,clr in [(1,head,pi/2,'enamel'),(0,foot,-pi/2,'marine' if self.new else 'enamel')]:
            def surround(u,v):
                w=self.skin(j,r,phi+v*(edgepoint-phi))
                b=leaf(u,t)
                base=leaf(0,t)
                dz=(1-.46*u**2) if t else 1-u*u
                return Vector((b.x,w.y*b.y/base.y,b.z+(w.z-base.z)*dz))
            sheet('Boom mount' if t else 'Belly plinth',surround,clr,nu=34,nv=22)
        def window(u,v,d=0):
            return leaf(.021+.976*u,.024+v*.959,d)
        hinge=p(r-.01,j*(self.shape[-1][1]+.073),z0+.366)
        joint(k,hinge,U,rad(-j*(95 if self.new else 93)),'cargo_aft','fuselage')
        sheet('Gate frame',quad(leaf,0,.008,0,1),'seal',nu=3,nv=18)
        for a,b in [(0,.011),(.991,1)]:sheet('Return',quad(leaf,0,1,a,b),'seal',nu=23,nv=3)
        if self.new:
            sheet('Rear panel',window,'enamel','fuselage',k,36,26)
            sheet('Rear lining',lambda u,v:window(u,v,-.021),'linen','fuselage',k,24,17)
            for aa,bb,mat in [(0,.32,'marine'),(.32,.753,'ink')]:
                sheet('Livery',lambda u,v:window(aa+(bb-aa)*u,.279+.472*(aa+(bb-aa)*u)+v*.093,.005),
                      mat,'fuselage',k,21,4)
        else:
            glazed('Clamshell light',window,[(.295,.317),(.673,.365),(.66,.908),(.291,.907)],'enamel','fuselage',k,.207)
        sill(window,'Gate seal', 'fuselage',k,'seal')
        for v in (.182,.745):
            a=Vector((hinge.x,hinge.y,window(.01,v).z))
            rod('Pin',a-U*.039,a+U*.039,.014,'silvergrey','fuselage',k)
            rod('Biscuit',a,window(.093,v,.008),.013,'steel','fuselage',k)
        for v in (.144,.564):latch(window,.788,v,'fuselage',k)
        for v in (.092,.94):
            rail('Inner rim',edge(window,.029,v,.966,v,31,-.033),.012,'seal','fuselage',k)
        rail('Hoop',[window(.769,t,z) for t,z in ((.291,-.026),(.316,-.083),(.571,-.081),(.587,-.027))],.012,'steel','fuselage',k)
        if j>0:
            rod('Lock bar',window(.917,.513,-.049),window(.917,.719,-.049),.012,'ruby','fuselage',k)

    def runner(self,j):
        p=self.p
        # D-3 low skids: four square shoe packs. The H140 demonstrator
        # uses taller, raked supports and the tubular step outside the hull.
        r=.042
        y=(1.125 if self.new else 1.2)-r
        front,back,x0,x1=(1.506,4.875,1.899,4.197) if self.new else (1.486,4.68,2.069,3.96)
        pts=[p(front+t*.416,j*y,r+(.191 if self.new else .114)*(1-t)**1.7) for t in span(0,1,17)]
        pts.extend([p(back,j*y,r),p(back+.069,j*y,.06)])
        rail('Runner',pts,r,'kevlar','gear')
        for s in (x0,x1):
            def brace(t):
                return p(s+(.128*t if self.new else .016*t),j*(.56+(y-.56)*sin(t*1.57)),.053+.614*cos(t*1.57))
            rail('Bow',[brace(t) for t in span(0,1,16)],.038,'kevlar' if self.new else 'steel','gear')
            rod('Shoe strap',p(s-.048,j*y,.061),p(s+.194,j*y,.061),.042,'silvergrey','gear',None,18)
            pad('Heel',p(s+.073,j*y,.018),F,Y,U,.149,.034,.018,'sole','gear')
            rod('Step carrier',brace(.642),p(s,j*(y+.102),.387),.026,'steel','gear')
        pad('Step',p((x0+x1)/2,y*j,.415),F,Y,U,(x1-x0)/2+.354,.132,.023,'kevlar','gear')
        for s in (x0-.21,x0+.821,x1+.211):
            pad('Non slip',p(s,y*j,.437),F,Y,U,.116,.121,.005,'seal','gear')

    def model(self,stage,pod):
        setup(stage,self.D)
        for k,v in dict(marine=(.017,.045,.176),carbon=(.008,.013,.025),polar=(.217,.673,.89),
                         graphite=(.137,.169,.195)).items():d.M[k]=c.material(k,v,.15)
        p=self.p
        for j,tag in SIDES:
            self.flank(j,tag)
            self.gate(j,tag)
            self.runner(j)
        self.cabin()
        anchors=dict(fuselage=p(2.619,.845,1.095),windshield=p(.719,.526,1.799),
                     cockpit=p(1.577,.789,1.847),gear=p(3.825,1.137,.066))
        if not pod:
            from twin_drive import drive
            drive(self,anchors)
        return anchors

    def cabin(self):
        p=self.p
        z=.883 if self.new else .794
        pad('Deck',p(2.939,0,z-.023),F,Y,U,1.881,.637,.022,'graphite','fuselage')
        def chair(s,y,direction,part):
            v=p(s,y,z+.302)
            x=F*direction
            pad('Seat',v,F,Y,U,.203,.199,.057,'calf',part)
            pad('Box',v-U*.165,F,Y,U,.172,.162,.117,'kevlar',part)
            a=Matrix.Rotation(rad(-7*direction),3,Y)
            pad('Back',v-x*.213+U*.297,a@F,Y,a@U,.049,.197,.278,'calf',part)
            pad('Head',v-x*.258+U*.619,F,Y,U,.064,.144,.079,'kevlar',part)
            for j in (-1,1):
                rail('Seatbelt',[v-x*.184+U*.546+j*Y*.137,v-x*.109+U*.186+j*Y*.103,
                                 v+U*.057],.012,'graphite',part)
        for j in (-1,1):
            y=.378*j
            chair(1.552,y,1,'cockpit')
            rail('Cyclic',[p(1.209,y,z+.021),p(1.241,y,z+.434),p(1.322,y,z+.519)],.014,'sole','cockpit')
            rod('Collective',p(1.569,y+.213,z+.18),p(1.275,y+.213,z+.41),.019,'kevlar','cockpit')
            for h in [-.081,.081]:rod('Pedal',p(.999,y+h,z+.105),p(.953,y+h,z+.213),.022,'steel','cockpit')
        pad('Panel base',p(.923,0,z+.481),F,Y,U,.177,.493,.189,'sole','cockpit')
        pad('Pedestal',p(1.371,0,z+.187),F,Y,U,.394,.11,.178,'kevlar','cockpit')
        for y in [-.311,0,.311]:
            base=p(1.11,y,z+.508)
            pad('LCD',base,F,Y,U,.017,.144,.131,'graphite','cockpit')
            pad('Glass',base-F*.018,F,Y,U,.006,.122,.113,'screen','cockpit')
            for k in range(3):
                rod('Scale',base-F*.027+Y*(-.11+k*.044),base-F*.027+Y*(-.089+k*.044),.006,'ice','cockpit')
        if not self.new:
            # Manufacturer's illustrated eight-seat option. Two opposite
            # rows and an offset pair with one seat facing the other way.
            for y in (-.456,0,.456):
                chair(2.155,y,-1,'fuselage')
                chair(4.129,y,1,'fuselage')
            chair(3.131,.444,-1,'fuselage')
            chair(3.125,0,1,'fuselage')
            for y in (-.552,.552):
                rod('Rail',p(2.013,y,z+.008),p(4.489,y,z+.008),.009,'steel','fuselage')
            return
        chair(2.168,-.384,-1,'fuselage')
        chair(3.95,-.384,1,'fuselage')
        # Medical pallet with raised back, I.V. rack and wheeled underframe.
        for y in (.081,.533):
            line=y+(-.052 if y<.3 else .052)
            rod('Guide',p(1.978,line,z+.009),p(4.611,line,z+.009),.009,'steel','fuselage')
            for s in (2.676,4.123):
                rod('Roller',p(s,y-.028,z+.081),p(s,y+.028,z+.081),.078,'kevlar','fuselage',None,20)
                rod('Frame',p(s,y,z+.081),p(6.799-s,y,z+.299),.017,'silvergrey','fuselage')
            rod('Stretcher rail',p(2.284,y,z+.296),p(4.604,y,z+.296),.022,'stripe','fuselage')
        pad('Stretcher',p(3.503,.305,z+.366),F,Y,U,1.061,.241,.055,'ruby','fuselage')
        a=Matrix.Rotation(rad(-21),3,Y)
        pad('Head pad',p(2.552,.306,z+.526),a@F,Y,a@U,.291,.221,.071,'linen','fuselage')
        for s in (3.064,3.511,4.169):
            pad('Strap',p(s,.305,z+.429),F,Y,U,.025,.243,.012,'sole','fuselage')
        pad('Rack',p(3.503,-.664,z+.449),F,Y,U,.254,.067,.43,'linen','fuselage')
        for s in (3.397,3.623):
            rod('Bottle',p(s,-.539,z+.06),p(s,-.539,z+.679),.085,'hems','fuselage',None,26)
            rod('Valve',p(s,-.539,z+.669),p(s,-.539,z+.731),.037,'steel','fuselage')
        pad('Monitor',p(3.509,-.532,z+.917),F,Y,U,.217,.091,.144,'graphite','fuselage')
        pad('Display',p(3.509,-.433,z+.917),F,Y,U,.171,.011,.107,'screen','fuselage')
