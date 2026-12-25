"""Honda HA-420 Elite II, T7-VRF. Stations in metres from nose.
Production dimensions and POM take precedence over the 2004 prototype.
"""
from bizjet_parts import *

class Elite(Jet):
    L,span,H=12.99,12.12,4.54
    r=.23
    labels=dict(Jet.labels,trim=Turbine.labels['trim'],
        spoilers=('尾錐減速板','Tailcone speed brake','尾部スピードブレーキ'),
        cargo_fwd=('機鼻行李艙','Nose baggage door','前部荷物扉'),
        cargo_aft=('後行李艙','Aft baggage door','後部荷物扉'))
    body=[(.001,.012,1.087,1.123,2),(.028,.061,1.054,1.155,2),
          (.161,.143,.993,1.226,2),(.438,.249,.914,1.332,2),
          (.713,.343,.854,1.417,2.04),(1.129,.464,.785,1.533,2.06),
          (1.554,.572,.749,1.642,2.07),(1.91,.643,.727,1.742,2.084),
          (2.229,.695,.718,1.911,2.1),(2.647,.765,.708,2.183,2.113),
          (3.067,.817,.707,2.326,2.135),(3.637,.858,.707,2.357,2.157),
          (4.739,.87,.707,2.366,2.169),(6.27,.87,.707,2.365,2.169),
          (7.329,.839,.714,2.356,2.154),(8.095,.786,.812,2.336,2.149),
          (8.879,.684,1.031,2.305,2.147),(9.647,.561,1.311,2.257,2.142),
          (10.489,.41,1.594,2.209,2.119),(10.994,.27,1.763,2.16,2.057),
          (11.206,.176,1.863,2.131,2.014),(11.316,.11,2.011,2.105,2)]
    def paint(self):
        self.base_paint(obsidian=(.031,.037,.053),ember=(.951,.059,.011),
              basalt=(.056,.061,.082),black=(.005,.007,.012))
    def flight_deck(self,s,z):
        self.display_well(s,z+.704,[(v,0,.142,.093) for v in (-.322,0,.322)])
        for j in (-1,0,1):
            self.garmin(s+.084,.148*j,z+.482,.063,.047)
    def band(self,j,a,b,key=None):
        def h(s):
            return c.profile([(.001,1.112),(1.317,1.155),(2.064,1.208),
                  (3.467,1.381),(4.334,1.576),(4.98,1.796),
                  (5.278,1.954),(5.779,2.158),(6.447,2.324),
                  (6.993,2.362)],s)[0]
        a=max(a,.018)
        b=min(b,6.993)
        for x,y in ((.018,4.673),(4.954,5.361 if j>0 else 5.364),(5.666,5.874)):
            if min(b,y)<=max(a,x):continue
            self.trim_band(j,max(a,x),min(b,y),lambda s:h(s)-min(.049,s*.015),
                 lambda s:h(s)+min(.048,s*.015),'ember',key,.006,nu=19)
        if a<6.798 and b>5.874:
            def sweep(x):return min(1,(x-5.874)/.899)
            def edge(u,v):
                x=max(a,5.874)+(min(6.798,b)-max(a,5.874))*u
                t=sweep(x)
                tilt=(1-t)*self.vert(5.874,h(5.874)-.049+.097*v)+t*pi/2
                return self.sk(j,x,tilt,.006)
            sheet('Livery',edge,'ember','fuselage',key,18,5)
    def nose(self):
        p=self.p
        for j,tag in SIDES:
            def t0(s):return self.vert(s,self.belly(s,.155))
            a,b=.995,1.871
            for s,e in ((.001,.527),(.527,a),(a,1.741),(1.741,b),(b,1.893)):
                lo=t0 if .527<=s<1.741 else -pi/2
                hi=(lambda s:self.vert(s,.974)) if j>0 and a<=s<b else pi/2
                self.section_band(j,s,e,lo,hi,'obsidian',14,29 if hi==pi/2 else 5)
            if j>0:
                self.section_band(j,a,b,lambda s:self.vert(s,1.437),pi/2,'obsidian',19,13)
                opening=self.wall(j,a,b,.974,1.437)
                self.nosehold(opening,self.wall(j,a+.023,b-.024,.987,1.415))
                self.band(j,.001,a)
                self.band(j,a+.027,b-.027,'nose_hatch')
                self.band(j,b,1.893)
            else:self.band(j,.001,1.893)
            rail('Radome seam',[self.sk(j,.951,t,.002) for t in span(t0(.951),pi/2,25)],.003,'basalt','fuselage')
            # A narrow centre post and the curved, strongly swept side panes.
            self.section_band(j,1.893,3.71,-pi/2,lambda s:self.vert(s,self.dims(1.893)[2]),'obsidian',20,26)
            def station(v):
                s=1.893+1.193*v
                return s,2.652+.541*v,self.dims(s)[2]
            def pane(u,v,o=0):
                s,m,z=station(v)
                x=s+(m-s)*u*u
                return self.sk(j,x,self.vert(x,z),o)
            def side(u,v,o=0):
                s,m,z=station(v)
                x=m+(3.71-m)*u-.001
                return self.sk(j,x,self.vert(x,z),o)
            glazed('Windscreen',pane,[(.053,.071),(.925,.087),(.802,.88),(.107,.83)],
                   'obsidian',r=.174,edge_steps=13,rings=12,border_steps=5)
            glazed('Side light',side,[(.098,.096),(.543,.18),(.858,.692),(.094,.832)],
                   'obsidian',r=.279,edge_steps=10,rings=12)
            self.section_band(j,3.086,3.71,lambda s:self.vert(s,station(1)[2]),pi/2,'obsidian',11,8)
            self.band(j,1.893,3.71)
            for s,z in ((2.328,1.514),(2.704,1.271)):
                t=self.sk(j,s,self.vert(s,z),.005)
                rod('Pressure probe',t,t+Y*.077*j,.013,'silver','cockpit')
                rod('Probe head',t+Y*.077*j,t+Y*.077*j+.121*F,.008,'alloy','cockpit')
            foil('Lower aerial',[(p(3.581,.102*j,.736),.198),(p(3.692,.102*j,.498),.098)],
                  -F,Y,'basalt','fuselage')
        self.bulk(.005,'obsidian')
        self.bulk(1.889,'carbon')
        self.anchor.update(cockpit=p(3.022,-.678,1.835),windshield=p(2.486,-.375,2.056))

    def nosehold(self,opening,f):
        # The luggage sill is above and outboard of the retracted wheel.
        k='nose_hatch'
        p=self.p
        sill(opening,'Jamb','fuselage',None)
        a=f(.05,1)+.026*Y+.018*U
        b=f(.95,1)+.026*Y+.018*U
        joint(k,a,a-b,rad(106),'cargo_fwd','fuselage')
        sill(f,'Door seal','fuselage',k)
        sheet('Nose luggage lid',f,'obsidian','fuselage',k,21,14)
        sheet('Nose lining',lambda u,v:f(u,v,-.014),'basalt','fuselage',k)
        for i in (.163,.829):
            o=a.lerp(b,i)
            q=(a-b).normalized()*.026
            rod('Hinge barrel',o-q,o+q,.009,'silvergrey','fuselage')
            rail('Gooseneck',[o,f(i,.972,-.035),f(i,.842,-.031),f(i,.817,-.014)],.007,'chrome','fuselage',k)
            rod('Lock',f(i,.082,.008),f(i+.069,.082,.008),.013,'basalt','fuselage',k)
        # Lined hold follows the sloping skin to the right of the opening.
        def inside(u,v):
            s=1.018+.823*u
            return p(s,.173,1.014+.382*v)
        self.baggage(opening,inside,.052)
    def baggage(self,opening,inside,rim):
        def lip(u,v):return opening(u,v,-rim)
        strip('Luggage bay',[loop(opening,-.02),loop(lambda u,v,o:lip(u,v)),loop(lambda u,v,o:inside(u,v))],'basalt','fuselage',None,True)
        sheet('Hold liner',inside,'black')
        for i in (.16,.33,.5,.67,.84):
            rail('Cargo webbing',[inside(i,v)+Y*(.021+.024*sin(pi*v)) for v in span(.04,.963,7)],.006,'slate','fuselage')
            rail('Cargo webbing',[inside(u,i)+Y*(.021+.024*sin(pi*i)) for u in span(.04,.963,7)],.006,'slate','fuselage')
        for i in (.144,.482,.87):
            rod('Wear strip',lip(i,.021),inside(i,.021),.007,'steel','fuselage')
    def nosegear(self):
        p=self.p
        start,split,end=.527,1.333,1.741
        w=.155
        a=p(1.548,0,.932)
        b=p(1.392,0,.193)
        def z(s):return .723+.134*max(0,split-s)
        def cap(s,t):return p(s,t,min(1.391,self.dims(s)[2]-.027-.123*(t/w)**2))
        xs=span(start,end,31)
        for j,tag in SIDES:
            strip('Nose bay',[[p(s,j*w,self.belly(s,w)),p(s,j*w,z(s)),cap(s,w*j)]
                  for s in xs],'basalt','gear')
            key='nose_leaf_'+tag
            axis=F+U*.134
            pin=p(split,j*.15,z(split))
            joint(key,pin,axis,rad(j*89),'gear','gear',motion=[(0,0),(.179,1),(.815,1),(1,0)])
            def face(s,y,dz=0):return p(s,j*y,z(s)+dz+.004*(y/.15)**2)
            strip('Forward door',[[face(s,u,v) for u,v in ((.001,0),(.142,0),(.142,.008),(.001,.008))]
                  for s in span(start+.006,split-.007,10)],'obsidian','gear',key,True,True)
            if j==1:
                strip('Door lip',[[face(s,u,.011) for u in (-.007,.012)]
                  for s in (start+.009,split-.009)],'rubber','gear',key)
            for t in (.105,.686):
                o=pin+axis*t
                rod('Door pin',o-.031*axis,o+.031*axis,.006,'alloy','gear')
                rod('Door tang',o,face(split-t,.129,.006),.004,'alloy','gear',key)
        strip('Bay ceiling',[[cap(x,t) for t in span(-w,w,14)] for x in xs],'jet','gear')
        for s in (start,end):
            strip('Bay web',[[cap(s,t),p(s,t,z(s))] for t in span(-w,w,14)],'slate','gear')
        joint('aft_nose',p(end,0,.715),Y,rad(114),'gear','gear',motion=[(0,1),(.553,1),(.953,0),(1,0)])
        strip('Aft leaf',[[p(s,y,.721+v) for y,v in ((-.147,0),(.147,0),(.147,.012),(-.147,.012))]
                  for s in (split+.005,end-.008)],'obsidian','gear','aft_nose',True,True)
        k='leg_N'
        joint(k,a,Y,rad(-91),'gear','gear',motion=[(0,0),(.197,0),(.806,1),(1,1)])
        rod('Trunnion',a-.167*Y,a+.167*Y,.026,'silvergrey','gear')
        def mid(f):return a.lerp(b,f)
        rod('Cylinder',a,mid(.452),.037,'white','gear',k)
        rod('Seal',mid(.419),mid(.459),.043,'steel','gear',k)
        rod('Ram',mid(.449),mid(.602),.031,'chrome','gear',k)
        joint('fork',a,b-a,rad(60),'steer','gear',k)
        rod('Kingpin',mid(.583),mid(.661),.042,'white','gear','fork')
        for j,tag in SIDES:
            rail('Torque arms',[mid(.262)+.036*j*Y,mid(.355)+.04*j*Y-F*.092,
                mid(.428)+.038*j*Y],.009,'alloy','gear',k)
            rail('Fork',[mid(.65),mid(.68)+Y*.094*j,mid(.79)+Y*.092*j+.046*F,
                b+Y*.109*j],.016,'white','gear','fork')
            rod('Fork pin',b+Y*.067*j,b+Y*.118*j,.021,'steel','gear','fork')
        lamp=mid(.502)+F*.049
        rod('Landing light',lamp,lamp+F*.054,.04,'slate','gear',k)
        rod('Reflector',lamp+F*.054,lamp+F*.057,.036,'whiteblue','gear',k)
        self.wheel('wheel_N',b,.193,.124,self.cycles,'fork')

    def stair(self,f):
        p=self.p
        k='airstair'
        a=p(4.043,.738,.967)
        joint(k,a,F,-rad(131),'cabin_doors','fuselage')
        sheet('Passenger door',f,'obsidian','fuselage',k,7,28)
        sheet('Liner',lambda u,v:f(u,v,-.023),'basalt','fuselage',k,6,24)
        rod('Handle',f(.217,.64,.009),f(.478,.64,.009),.016,'satin','fuselage',k)
        for j in (-1,1):
            o=a+F*j*.198
            rod('Hatch pin',o+F*.039,o-F*.039,.012,'chrome','fuselage')
            rod('Hatch lug',o,f(.5-.342*j,.033,-.012),.01,'alloy','fuselage',k)
            rail('Stringer',[f(.5+j*.409,u,-.062) for u in span(.031,.979,20)],
                 .017,'silvergrey','fuselage',k)
        m=Matrix.Rotation(rad(131),3,F)
        for v in (.178,.393,.603,.851):
            o=f(.5,v,-.147)
            pad('Step',o,F,m@Y,m@U,.224,.09,.014,'silver','fuselage',k)
            pad('Mat',o+m@U*.015,F,m@Y,m@U,.21,.079,.003,'black','fuselage',k)
            for j in (-1,1):
                rod('Step foot',o+F*.179*j,f(.5-j*.332,v,-.036),.018,'satin','fuselage',k)
    def aft_hold(self,f,opening):
        # Forward edge fittings carry the shell clear before the slide.
        key='baggage'
        slide('carrier','cargo_aft','fuselage',.388*Y,motion=[(0,0),(.31,1),(1,1)])
        slide('slider','cargo_aft','fuselage',.542*F,'carrier',motion=[(0,0),(.31,0),(1,1)])
        slide(key,'cargo_aft','fuselage',.505*F,'slider',motion=[(0,0),(.31,0),(1,1)])
        sheet('Baggage door',f,'obsidian','fuselage',key,14,19)
        sheet('Panel lining',lambda u,v:f(u,v,-.025),'basalt','fuselage',key)
        for v in (.383,.583):
            a=f(.044,v)
            u=self.p(8.693,.496,a.z)
            rod('Runner',u-.047*U,u-.011*U,.016,'alloy','fuselage','carrier')
            rod('Support rod',u-.425*Y-.036*U,u-.036*U,.009,'steel','fuselage','carrier')
            rod('Runner tube',u-.52*Y-.036*U,u-.065*Y-.036*U,.016,'alloy','fuselage')
            rod('Telescopic rail',u,u-.637*F,.012,'silvergrey','fuselage','slider')
            rod('Linkage',f(.642,v,-.02),u-.563*F+.009*U,.007,'satin','fuselage',key)
            for u in (.167,.862):
                rod('Latch',f(u,v+.046,.004),f(u+.05,v+.046,.004),.008,'steel','fuselage',key)
        rod('Pull',f(.172,.45,.013),f(.172,.523,.013),.011,'silver','fuselage',key)
        self.baggage(opening,lambda u,v:self.p(8.623+.831*u,-.209,1.497+.573*v),.043)
    def cabin(self):
        p=self.p
        self.club(.951,[(3.286,1),(4.769,-1),(6.29,1)],.389,.191,2.905,(2.536,7.034))
        self.bulk(7.687,'basalt')
        self.bulk(8.372,'charcoal')
        for j,tag in SIDES:
            # Two roof lights in the aft lavatory. Service exit on the
            # starboard side has a moving window at the centre station.
            lo=lambda s:-pi/2 if s<4.431 else -.61
            for a,b,k,win in ((3.71,4.381,'airstair' if j>0 else '',0),
                (4.381,4.431,'',0),(4.431,5.187,'',4.807),
                (5.187,5.827,'exit_R' if j<0 else '',5.515),
                (5.827,6.805,'',6.267),(6.805,7.461,'',0),
                (7.461,8.524,'',0),(8.524,9.513,'baggage' if j>0 else '',0)):
                floor=lo(a) if a<8.524 else -pi/2
                low,hi={'airstair':(.963,2.243),'exit_R':(1.445,2.243),
                       'baggage':(1.415,2.129)}.get(k,(1.728,2.194))
                self.section_band(j,a,b,floor,lambda s:self.vert(s,low),'obsidian',7,17)
                if a==6.805:
                    def roof(u,v,o=0):
                        s=a+u*(b-a)
                        t=self.vert(s,hi)
                        return self.sk(j,s,t+(pi/2-t)*v,o)
                    glazed('Skylight',roof,[(.19,.371),(.75,.372),(.69,.67),(.209,.66)],
                        'obsidian','fuselage',None,.33,edge_steps=5,rings=5)
                else:self.section_band(j,a,b,lambda s:self.vert(s,hi),pi/2,'obsidian',7,11)
                opening=self.wall(j,a,b,low,hi)
                f=opening
                if k:
                    sill(opening,'Jamb','fuselage',None)
                    f=self.wall(j,a+.015,b-.015,low+.016,hi-.017)
                if k=='airstair':self.stair(f)
                elif k=='baggage':self.aft_hold(f,opening)
                elif win:
                    if k:
                        pin=p(5.497,-.809,1.479)
                        joint(k,pin,F,-rad(77),'service_door','fuselage')
                        for s in (5.361,5.698):
                            control_bearing(p(s,-.809,1.479),F,-Y,k,'fuselage',r=.005)
                        rod('Release',f(.416,.91,.007),f(.61,.91,.007),.012,'scarlet','fuselage',k)
                    x=(win-a)/(b-a)
                    w=.143/(b-a)
                    bottom=(1.779-low)/(hi-low)
                    top=(2.135-low)/(hi-low)
                    glazed('Cabin light',f,[(x-w,bottom),(x+w,bottom),(x+w,top),(x-w,top)],'obsidian',
                        'fuselage',k or None,.329,edge_steps=4,border_steps=5,rings=6)
                else:sheet('Sidewall',f,'obsidian')
                if k:sill(f,'Door seal','fuselage',k)
                self.band(j,a+(.018 if k else 0),b-(.018 if k else 0),k or None)
            for s in (6.187,7.411):
                if j<0:continue
                foil('Blade aerial',[(p(s,0,2.33),.252),(p(s+.131,0,2.571),.153)],
                       -F,Y,'satin','fuselage',tc=.07)
            self.mark('HondaJet',lambda u,v:self.sk(j,4.488+.679*(u if j>0 else 1-u),
               self.vert(4.914,1.482+.079*v),.008),'silver','fuselage')
        self.anchor.update(fuselage=p(5.317,-.814,1.594),gear=p(1.392,-.057,.193))

    def underbody(self):
        p=self.p
        fore,end=6.241,7.238
        def width(s):return .654
        def floor(s,v):
            z=c.profile([(4.431,.707),(5.24,.577),(5.891,.479),(6.241,.454),(7.238,.454),
                         (7.488,.495),(8.089,.734),(8.524,self.dims(8.524)[1])],s)[0]
            t=max(0,(5.84-s)/1.409,(s-7.238)/1.286)
            return p(s,j*v,z+(1-t)*.124*v*v+t*(self.belly(s,v)-self.dims(s)[1]))
        for j,tag in SIDES:
            for a,b in [(4.431,fore),(fore,end),(end,8.524)]:
                xs=span(a,b,21)
                strip('Keel',[[floor(s,v) for v in span(0,width(s),12)] for s in xs],'obsidian','fuselage')
                def side(s,t):
                    e=self.sk(j,s,-.61)
                    low=floor(s,width(s))
                    if s<fore:
                        bulge=sin(.5*pi*(s-4.431)/(fore-4.431))**1.55
                    else:bulge=1 if s<=end else sin(.5*pi*(8.524-s)/(8.524-end))**1.65
                    start=low.lerp(p(s,j*1.029,.978),bulge)
                    return start.lerp(e,t)+(j*Y*.122+U*.006)*sin(pi*t)*bulge
                strip('Wheel shoulder',[[side(s,t) for t in span(0,1,17)] for s in xs],'obsidian','fuselage')
                if a!=fore:
                    strip('Lower fillet',[[floor(s,width(s)).lerp(side(s,0),t) for t in span(0,1,8)] for s in xs],
                          'obsidian','fuselage')
                else:
                    for s in (fore,end):
                        strip('Wheel bay web',[[p(s,j*v,.512+.134*(v-.654)),p(s,j*v,.955)]
                              for v in span(.653,1.793,8)],'basalt','gear')
                    strip('Well side',[[floor(s,.654),p(s,j*.654,.954)] for s in xs],'slate','gear')
                    strip('Well liner',[[p(s,j*.654,.949),p(s,j*1.812,.978)] for s in xs],'basalt','gear')
                    strip('Outer spar',[[p(s,j*1.806,.683),p(s,j*1.806,.976)] for s in xs],'slate','gear')
            # Swept scallop beneath the wing: fair the rectangular housing
            # into the airfoil without extending skin underneath the door.
            def ramp(s,v):
                return p(s,j*v,.509+.136*(v-.654))
            def tangent(s,v):
                return self.section(v,s,j,-1,.011)
            outer=1.806
            def blend(s,v,t,delta):
                start=ramp(s,v)
                dest=tangent(s+delta,v)
                f=.24*t+.76*t*t*(3-2*t)
                return start.lerp(dest,f)+F*(f-t)*delta
            for x,dist in ((fore,-.566),(end,.259)):
                strip('Sponson',[[blend(x,v,t,dist) for v in span(.653,outer,16)]
                    for t in span(0,1,14)],'obsidian','wing')
            def round_edge(x,t):
                q=ramp(x,outer)
                end=self.section(1.97,x,j,-1,.008)
                return q.lerp(end,t)+.029*sin(pi*t)*(U+j*Y*.743)
            strip('Outboard lip',[[round_edge(x,t) for t in span(0,1,12)]
                  for x in span(fore,end,11)],'obsidian','wing')
            for x,dist in ((fore,-.566),(end,.259)):
                strip('Sponson corner',[[blend(x,outer,t,dist).lerp(round_edge(x,t),u) for u in span(0,1,9)]
                      for t in span(.003,1,14)],'obsidian','wing')
            self.main(j,tag,fore,end)
            o=p(5.247,.769*j,.732)
            oval('Recess',o,(.181,.053,.064),'black','fuselage')
            for x in (-.048,.048):
                oval('Turnoff light',o+F*x+j*.046*Y,(.032,.013,.028),'whiteblue','fuselage')

    def main(self,j,tag,x1,x2):
        # Wing-mounted single wheel with a trailing link and two doors.
        p=self.p
        k='leg_'+tag
        a=p(6.417,j*1.622,.804)
        b=p(6.939,j*1.622,self.r)
        joint(k,a,F,-j*rad(90),'gear','gear',motion=[(0,0),(.192,0),(.801,1),(1,1)])
        pivot=p(6.492,1.622*j,.306)
        low=p(6.647,1.622*j,.259)
        top=a-.148*F-.077*U
        rod('Trunnion',a+F*.115,a-F*.224,.033,'gunmetal','gear')
        rod('Cylinder',a,pivot,.047,'white','gear',k)
        rod('Trailing link',pivot,low,.036,'satin','gear',k)
        rod('Knuckle',pivot-.061*Y,pivot+.061*Y,.041,'white','gear',k)
        rod('Shock mount',a,top,.03,'alloy','gear',k)
        damper=top.lerp(low,.541)
        rod('Shock',top,damper,.043,'white','gear',k)
        rod('Collar',damper-.012*U,damper+.013*U,.05,'steel','gear',k)
        rod('Oleo',damper,low,.027,'chrome','gear',k)
        for sign in (-1,1):
            q=pivot-.061*F+.119*sign*Y
            rod('Fork',pivot,q,.013,'alloy','gear',k)
            rod('Arm',q,b+.119*sign*Y,.014,'white','gear',k)
            rod('Axle spindle',b+.116*sign*Y,b+.083*sign*Y,.019,'silvergrey','gear',k)
        self.wheel('wheel_'+tag,b,self.r,.163,self.cycles,k)
        rail('Hydraulic tube',[a+.045*j*Y,pivot+.057*j*Y,q,b+.127*Y],.006,'basalt','gear',k)
        for side,lo,hi,y,ang,curve in [
             ('inner',.676,1.392,.663,-86,[(0,0),(.17,1),(.812,1),(1,0)]),
             ('outer',1.404,1.774,1.787,124,[(0,1),(.177,1),(.809,.211),(.975,0),(1,0)])]:
            def pt(s,y,h=0):return p(s,j*y,.509+(y-.654)*.136+h)
            q=side+'_'+tag
            joint(q,pt(6.731,y),F,j*rad(ang),'gear','gear',motion=curve)
            strip('Gear door',[[pt(s,u,z) for s,z in ((x1+.012,0),(x2-.013,0),(x2-.013,.012),(x1+.012,.012))]
                   for u in span(lo,hi,8)],'obsidian','gear',q,True,True)
            for x in (6.341,7.082):
                o=pt(x,y)
                rod('Door pin',o-F*.031,o+F*.031,.008,'gunmetal','gear')
                rod('Door tang',o,pt(x,lo+.022 if side=='inner' else hi-.022,.006),.005,'steel','gear',q)
                rod('Door rib',pt(x,lo+.018,.015),pt(x,hi-.018,.015),.006,'alloy','gear',q)
            if side=='inner':
                strip('Door overlap',[[pt(x,y,.016) for y in (1.379,1.411)] for x in (6.266,7.218)],
                       'black','gear',q)

    def engines(self):
        # Each pod stands on a swept pylon behind the wheel bay, not on
        # the fuselage. The lower line of the pod rises at the exhaust.
        p=self.p
        sections=[(7.041,.286,1.788),(7.055,.311,1.784),(7.105,.326,1.778),
             (7.268,.361,1.758),(7.798,.408,1.745),(8.114,.411,1.756),
             (8.459,.381,1.791),(8.839,.299,1.825),(9.087,.221,1.863),
             (9.233,.156,1.883)]
        y=1.699
        for j,tag in SIDES:
            def at(s,t,o=0):
                r,h=c.profile(sections,s)
                return p(s,j*(y+(r+o)*cos(t)),h+(r+o)*sin(t))
            a,b=7.374,8.391
            for x,z,m,col in [(7.041,7.216,9,'chrome'),(7.216,a,4,'obsidian'),
                    (b,9.067,14,'obsidian'),(9.067,9.233,5,'obsidian')]:
                part_ring('HF120 nacelle',at,span(x,z,m),col)
            for n,l,col in [('Intake',[(7.041,.286),(7.052,.271),(7.088,.257)],'chrome'),
                ('Diffuser',[(7.088,.257),(7.231,.249),(7.427,.251)],'gunmetal')]:
                strip(n,[[p(x,j*(y+r*cos(t)),1.788+r*sin(t)) for t in span(0,tau,40)[:-1]]
                      for x,r in l],col,'engine',None,True)
            self.fan_stage(tag,p(7.372,j*y,1.788),.246,16,542,cone=.322,sweep=.342)
            self.cowl_access(tag,j,a,b,at,p((a+b)/2,j*(y+.204),2.139),.078,'obsidian',76)
            for x in (a,b):
                part_ring('Gasket',lambda s,t:at(s,t,-.001),[x-.004,x+.004],'black')
            def curve(x):return .11+.336*sin(pi*(x-7.216)/1.679)
            for x0,x1,key in [(7.216,a,None),(a+.013,b-.013,'cover_'+tag),(b,8.892,None)]:
                def motif(u,v):
                    x=x0+u*(x1-x0)
                    return at(x,curve(x)+(v-.5)*.243*((8.893-x)/1.677)**.694,.007)
                sheet('Livery',motif,'ember','engine',key,13,4)
            strip('Hot section',[[p(s,j*(y+r*cos(t)),h+r*sin(t)) for t in span(0,tau,33)[:-1]]
                 for s,r,h in [(9.233,.156,1.883),(9.233,.142,1.883),(9.018,.148,1.848),
                         (8.781,.147,1.833)]],'gunmetal','engine',None,True)
            rod('Turbine',p(8.784,j*y,1.833),p(8.723,j*y,1.833),.152,'black','engine',None,28)
            part_ring('Exhaust plug',lambda u,t:p(8.789+.338*u,j*(y+.089*(1-u)*cos(t)),
                        1.833+.017*u+.089*(1-u)*sin(t)),span(0,.943,6),'titanium',None,24,True)
            # Stationary lobed exhaust mixer inside the rolled aft lip.
            def mixer(x,t):
                radius=.098+.028*sin(22*t)*x
                return p(8.875+.243*x,j*(y+radius*cos(t)),1.855+.013*x+radius*sin(t))
            part_ring('Mixer',mixer,[0,.6,.89,1],'titanium',steps=176)
            part_ring('Mixer rim',mixer,[.98,1.012],'silvergrey',steps=176)
            part_ring('Exhaust rim',lambda u,t:p(9.233+.004*sin(pi*u),j*(y+(.142+.014*u)*cos(t)),
                      1.883+(.142+.014*u)*sin(t)),[0,.5,1],'alloy')
            foil('Lower strake',[(p(8.604,j*v,1.548+.064*(v-1.7)),.464-.788*(v-1.69))
                  for v in span(1.701,2.09,5)],-F,U,'obsidian','engine',tc=.047)
            def neck(z):
                w,x=c.profile([(.922,1.074,6.341),(1.03,1.039,6.461),
                    (1.345,.963,7.169),(1.51,1.037,7.424),(1.714,1.157,7.591)],z)
                return p(x+.25*w,j*(1.692+.013*z),z),w
            foil('Overwing mount',[neck(z) for z in span(.922,1.714,17)],-F,Y,'obsidian','engine',tc=.179)
        self.anchor['engine']=p(7.247,-1.883,1.911)

    def section_at(self,y):
        le=5.078+.233*y
        te=7.633-.052*y
        return le,te-le,.894+.026*(y-1.224),.105+.06*max(0,min(1,(2.381-y)/.628)),.009,.006

    def wing(self):
        p=self.p
        def le(y):return self.section_at(y)[0]
        def te(y):return sum(self.section_at(y)[:2])
        def notch(y):return le(y)*.30+te(y)*.70
        def spoiler(y):return notch(y)-.252+.032*(y-2)
        for j,tag in SIDES:
            # Carry-through above the well. Leave a real opening on the bottom.
            ys=span(.736,1.812,9)
            self.panel_strip('Forward spar',j,ys,le,6.241,'obsidian',n=15)
            self.panel_strip('Crown',j,ys,6.241,7.238,'obsidian',base=.838,n=12)
            self.panel_strip('Rear spar',j,ys,7.238,te,'obsidian',n=9)
            self.panel_strip('Wing root',j,span(1.812,1.985,6),le,te,'obsidian',n=18)
            self.panel_strip('Main spar',j,span(1.985,4.024,16),le,spoiler,'obsidian',n=20)
            self.jet_spoiler(j,tag,2.014,3.988,spoiler,notch,'brake_'+tag,'ground',46,'obsidian')
            for y in (1.99,4.004):
                self.panel_strip('Web',j,[y,y+.016],spoiler,notch,'silver',n=5)
            a,b=2.038,3.975
            def hinge(y):return self.section(y,notch(y),j,0)
            axis=j*(hinge(b)-hinge(a)).normalized()
            k=self.linkage(j,tag,hinge(a),axis)
            # Cambered fixed vane on the forward face of the Fowler panel.
            def vane(y):
                w=.091-.012*(y-a)
                return hinge(y)-F*(.025+.25*w)+.023*U,w
            foil('Slot vane',[vane(y) for y in span(a,b,13)],-F,U,'obsidian','wing',k,tc=.196)
            self.panel_strip('Main flap',j,span(a,b,14),lambda y:notch(y)+.128-.012*(y-a),te,'obsidian',k,n=14)
            for y in (2.175,3.052,3.913):
                ell=hinge(y)
                rod('Vane bracket',ell-.065*F+.023*U,ell-.057*F-.04*U,.009,'slate','wing',k)
                rod('Bridge',ell-.057*F-.04*U,ell-.179*F,.012,'basalt','wing',k)
            self.outer(j,tag,le,te)
        self.anchor.update(wing=p(6.36,-3.019,1.009),wingtip=p(7.173,-5.907,1.54))

    def outer(self,j,tag,le,te):
        p=self.p
        def slot(y):return te(y)-.284+.048*(y-4)
        self.panel_strip('Outer wing',j,span(4.024,5.653,13),le,slot,'obsidian',n=22)
        def pivot(y):return self.section(y,slot(y)+.009,j,0)
        ax=(pivot(5.628)-pivot(4.064)).normalized()*j
        k='aileron_'+tag
        joint(k,pivot(4.064),ax,rad(21*j),'ailerons','wing')
        for y in (4.182,5.513):control_bearing(pivot(y),ax,F,k,'wing',r=.0038)
        def edge(y):return te(y)-.061
        for x,z in ((4.064,4.384),(4.384,4.958),(4.958,5.628)):
            self.panel_strip('Aileron',j,span(x,z,5),lambda y:slot(y)+.019,
                edge if x==4.384 else te,'obsidian',k,n=9)
        def pin(y):return self.section(y,edge(y)+.005,j,0)
        ax=pin(4.944)-pin(4.398)
        q='tab_'+tag
        joint(q,pin(4.398),ax,rad(-11),'roll_trim','wing',k)
        self.panel_strip('Tab',j,span(4.398,4.944,5),lambda y:edge(y)+.011,te,'obsidian',q,n=5)
        for y in (4.453,4.895):control_bearing(pin(y),ax,F,q,'wing',k,.002)
        for y in span(4.21,5.527,14):
            r=self.section(y,slot(y)-.116,j,-1,.002)
            bars('Vortex generator',[r,r-.046*F+.014*j*Y,r-.046*F+.014*j*Y-.023*U],'steel','wing')
        for y in (4.882,):
            r=self.section(y,le(y)+.031,j,-1)
            bars('Vortilon',[r+.04*F,r-.146*F,r-.091*F-.054*U],'obsidian','wing')
        for y in (2.045,2.867):
            rod('Stall strip',self.section(y,le(y),j,0),self.section(y+.273,le(y+.273),j,0),
                .008,'steel','wing',None,5)
        r=self.section(4.355,6.611,j,1)
        oval('Bump',r,(.18,.068,.021),'obsidian','wing')
        self.panel_strip('Tip',j,span(5.653,5.749,4),le,te,'obsidian',part='wingtip',n=15)
        def winglet(t,x,o=0):
            s,y,h,w=c.profile([(0,6.423,5.687,1.015,.916),(.089,6.539,5.797,1.052,.772),
                  (.217,6.665,5.865,1.171,.659),(.91,7.061,6.021,1.941,.308),
                  (1,7.157,6.051,2.019,.197)],t)
            return p(s+w*x,j*(y+o),h)
        def fin(t):
            return winglet(t,.25),winglet(t,0).x-winglet(t,1).x
        foil('Winglet',[fin(t) for t in span(0,1,22)],-F,j*Y,'obsidian','wingtip',tc=.093)
        def sash(u,v):
            t=.477+.079*v-.078*cos(pi*u)
            return winglet(t,u,.004+fin(t)[1]*d.naca(u,.093))
        sheet('Livery',sash,'ember','wingtip',None,14,3)
        foil('Winglet fence',[(winglet(.096,.241,o),.511) for o in (-.044,.062)],-F,U,'basalt','wingtip',tc=.032)
        for t in (.189,.24):
            v=winglet(t,0)
            bars('Triangle',[v,v-.11*F,v-.015*F+j*.029*Y],'basalt','wingtip')
        oval('Navigation light',winglet(.066,.027),(.086,.051,.042),'red' if j>0 else 'green','wingtip')

    def tailcone(self):
        p=self.p
        a,b=10.397,11.286
        for j,tag in SIDES:
            self.section_band(j,9.513,a,-pi/2,pi/2,'obsidian',18,26)
            self.section_band(j,a,b,-pi/2,-1.243,'obsidian',14,8)
            self.section_band(j,a,b,.992,pi/2,'obsidian',14,10)
            self.section_band(j,b,11.316,-pi/2,pi/2,'obsidian',4,18)
            def clamshell(u,v,o=0):
                return self.sk(j,a+.017+(b-a-.031)*u,-1.222+v*2.196,o)
            k='bucket_'+tag
            pivot=p(a,j*.43,1.94)
            joint(k,pivot,U,-j*rad(55),'spoilers','fuselage')
            sheet('Tail bucket',clamshell,'obsidian','fuselage',k,16,23)
            sill(clamshell,'Stiffener','fuselage',k)
            for x in (.22,.51,.776):
                rail('Bucket rib',[clamshell(x,v,-.015) for v in span(.03,.97,16)],.008,'slate','fuselage',k)
            for h in (-.131,.101):
                pt=pivot+h*U
                rod('Brake hinge',pt-.036*U,pt+.036*U,.009,'steel','fuselage')
                rod('Brake bracket',pt,clamshell(.079,.573+h*1.617,-.014),.006,'basalt','fuselage',k)
            strip('Rear frame',[[p(x,v*j,z) for v,z in ((.011,self.dims(x)[1]+.037),
                    (.102,self.dims(x)[2]-.072))] for x in span(a,b,19)],'gunmetal','fuselage')
            rod('Drag link',p(a+.014,j*.124,1.891),p(a+.327,j*.126,1.877),.029,'alloy','fuselage')
        self.bulk(a,'gunmetal')
        self.bulk(11.316,'obsidian')
        oval('Tail light',p(11.317,0,2.044),(.012,.038,.021),'whiteblue','fuselage')

    def tail(self):
        self.tailcone()
        p=self.p
        def front(h):
            return c.profile([(2.044,8.111),(2.284,8.344),(2.379,9.081),
                     (2.559,9.483),(3.606,10.806),(4.382,11.803),
                     (4.497,11.971),(4.54,12.137)],h)[0]
        def pivot(h):return 10.506+.792*(h-2.19)
        def edge(h):return 11.334+.701*(h-2.19)
        def skin(h,u,j,o=0):
            w=pivot(h)-front(h)-.013
            return p(front(h)+u*w,j*(min(.156,w*d.naca(u,.129))+.002+o),h)
        strip('Fin',[[skin(h,.5-.5*cos(t),1 if t<pi else -1) for t in span(0,tau,53)[:-1]]
               for h in span(2.044,4.54,42)],'obsidian','vstab',None,True,True)
        ax=U-.792*F
        joint('rudder',p(pivot(2.269),0,2.269),ax,rad(26),'rudder','vstab')
        for lo,hi,cut in ((2.244,2.511,0),(2.511,3.43,.166),(3.43,3.948,0)):
            def form(h):
                w=edge(h)-pivot(h)-.017-cut
                return p(pivot(h)+.017+w*.25,0,h),w
            foil('Rudder',[form(h) for h in span(lo,hi,7)],-F,Y,'obsidian','vstab','rudder',tc=.127)
        for h in (2.351,2.867,3.567,3.927):
            control_bearing(p(pivot(h),0,h),ax,F,'rudder','vstab',r=.005)
        def pin(h):return p(edge(h)-.156,0,h)
        ax=U-.701*F
        joint('yawtab',pin(2.53),ax,rad(14),'yaw_trim','vstab','rudder')
        foil('Trim tab',[(pin(h)-F*.048,.143) for h in span(2.532,3.416,5)],-F,Y,'basalt','vstab','yawtab')
        for h in (2.624,3.318):control_bearing(pin(h),ax,F,'yawtab','vstab','rudder',.003)
        foil('Heel',[(p(10.337,0,2.068),1.151),(p(10.453,0,2.219),1.124)],-F,Y,'obsidian','vstab')
        def cap(h):
            x=pivot(h)-.177
            end=c.profile([(3.976,12.625),(4.463,12.987),(4.502,12.99),(4.54,12.908)],h)[0]
            return p(x+.25*(end-x),0,h),end-x
        foil('Fin cap',[cap(h) for h in span(3.976,4.54,16)],-F,Y,'obsidian','vstab',tc=.116)
        for j,tag in SIDES:
            def letters(u,v):
                h=2.839+v*.288
                x=(.182+.677*(u if j==1 else 1-u))
                return skin(h,x,j,.009)
            self.mark('T7-VRF',letters,'silver','vstab')
            def band(u,v):return 3.353+.351*sin(u*1.263)+.071*u*u+.134*v
            sheet('Livery',lambda u,v:skin(band(u,v),u,j,.007),'ember','vstab',None,21,4)
            def moving(u,v):
                h=band(1,v)+.029*u
                w=edge(h)-pivot(h)-.017
                return p(pivot(h)+.017+w*u,(w*d.naca(u,.127)+.006)*j,h)
            sheet('Livery',moving,'ember','vstab','rudder',10,4)
            self.tailplane(j,tag)
        self.anchor.update(vstab=p(11.037,-.073,3.261),hstab=p(12.388,-1.179,4.177))

    def tailplane(self,j,tag):
        p=self.p
        h=4.181
        def front(y):return 11.391+.381*y+.056*max(0,(y-2.15)/.225)**2
        def rear(y):return 12.756+.062*y
        def hinge(y):return 12.211+.184*y
        def st(y):
            w=hinge(y)-front(y)-.009
            return p(front(y)+.25*w,j*y,h),w
        foil('Stabilizer',[st(y) for y in span(0,2.375,28)],-F,U,'obsidian','hstab',tc=.119)
        rail('Leading lip',[p(front(y),j*y,h) for y in span(.067,2.355,29)],.006,'chrome','hstab')
        def pin(y):return p(hinge(y),j*y,h)
        ax=Y-j*.184*F
        k='elevator_'+tag
        joint(k,pin(.114),ax,rad(-24),'elevators','hstab')
        for y0,y1,gap in ((.166,.637,0),(.637,1.528,.094),(1.528,2.353,0)):
            def point(y):
                x=hinge(y)+.013
                w=rear(y)-x-gap
                return p(x+w/4,j*y,h),w
            foil('Elevator',[point(y) for y in span(y0,y1,7)],-F,U,'obsidian','hstab',k,tc=.117)
        for y in (.288,1.129,2.214):control_bearing(pin(y),ax,F,k,'hstab',r=.005)
        q='pitchtab_'+tag
        def tab(y):return p(rear(y)-.088,j*y,h)
        ax=Y-.062*j*F
        joint(q,tab(.649),ax,rad(12),'trim','hstab',k)
        foil('Pitch tab',[(tab(y)-.025*F,.083) for y in span(.652,1.513,5)],-F,U,'basalt','hstab',q)
        for y in (.766,1.408):control_bearing(tab(y),ax,F,q,'hstab',k,.0027)

def build(stage,id):
    g=Elite(stage)
    g.paint()
    g.nose()
    g.nosegear()
    g.cabin()
    g.underbody()
    g.engines()
    g.wing()
    g.tail()
    g.finish_aircraft(id,'HondaJet Elite II / T7-VRF',fixed=False,engines=2,clock=jet_clock,
        takeoffFlaps=15.7/50)
