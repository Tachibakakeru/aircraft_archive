"""Pipistrel Explorer. POH-121A-00-40-050 §1.4, 1.5, 7.2-7.5.
Stations measured on the general arrangement and Pipistrel studio side view.
"""
from tourer_parts import *

class Explorer(Tourer):
    L,span,area=6.42,10.70,9.51
    r=.174
    cycles=13
    signed=(*SIGNED,'flaps','steer')
    labels=dict(flaps=('襟副翼彎度 −5°／0°／9.5°／20°','Flaperons −5° / 0° / 9.5° / 20°','フラッペロン −5°／0°／9.5°／20°'),
        ailerons=('襟副翼差動','Differential flaperons','フラッペロン差動'),
        cabin_doors=('鷗翼艙門','Gull-wing doors','ガルウィングドア'))
    tiers=2
    body=[(.306,.207,.886,1.289,2.08),(.357,.248,.842,1.311,2.15),
        (.513,.311,.758,1.354,2.28),(.702,.36,.704,1.381,2.49),
        (.913,.411,.667,1.406,2.47),(1.034,.463,.642,1.433,2.415),
        (1.25,.526,.614,1.566,2.39),(1.602,.574,.599,1.704,2.48),
        (1.89,.578,.609,1.736,2.53),(2.17,.554,.626,1.724,2.5),
        (2.466,.49,.666,1.657,2.36),(2.87,.343,.74,1.481,2.12),
        (3.33,.23,.847,1.35,2.046),(3.991,.15,.925,1.266,2.018),
        (4.803,.11,.989,1.215,2),(5.542,.081,1.02,1.19,2),
        (5.97,.064,1.042,1.174,2),(6.04,.017,1.085,1.117,2)]
    def nose(self):
        p=self.p
        self.prop(.215,1.09,1.7,2)
        def ring(s):
            r=c.profile([(0,.006),(.015,.032),(.053,.077),(.115,.123),
                          (.204,.165),(.292,.191)],s)[0]
            return [p(s,r*cos(t),1.09+r*sin(t)) for t in span(0,tau,52)[:-1]]
        strip('Spinner',[ring(s) for s in span(0,.292,30)],'white','engine','propeller',True,True)
        rod('Backplate',p(.293,0,1.09),p(.302,0,1.09),.19,'rubber','engine','propeller',44)
        self.rotax(.324,1.09)
        self.bulk(.306,'sole','engine')
        self.bulk(.929,'slate')
        slide('upper_cowl','engine_access','engine',U*.469)
        for j,tag in SIDES:
            def body(u,v,o=0):
                s=.306+.615*u
                return self.sk(j,s,v+(.081+.047*u)*cos(v),o)
            sheet('Lower cowl',quad(body,0,1,-pi/2,-.007),'white','engine',None,32,24)
            sheet('Engine cover',quad(body,0,1,.015,pi/2),'white','engine','upper_cowl',32,24)
            rail('Split line',[body(u,-.009) for u in span(0,1,27)],.0028,'sole','engine')
            for u in [.1,.38,.675,.936]:
                nut(body(u,-.022),Y,.005,'silvergrey','engine')
            rail('Fire break',[self.sk(j,.924,t) for t in span(-pi/2,pi/2,46)],.003,'slate','engine')
            for t in span(.32,1.44,4):
                nut(self.sk(j,.892,t),Y*cos(t)*j+U*sin(t),.005,'slate','engine','upper_cowl')
        # Duct and exhaust under the front cowling.
        oval('Radiator chin',p(.658,0,.718),(.241,.184,.099),'white','engine')
        oval('Ram air',p(.504,0,.688),(.073,.146,.05),'sole','engine')
        rail('Exhaust',[p(.694,.081,.869),p(.791,.135,.748),p(.906,.167,.619)],.021,'slate','engine')
        self.anchor.update(engine=p(.551,.286,1.19),fuselage=p(3.52,.184,1.107))

    def cabin_shell(self):
        # Split the shell into station-aligned regions. The glass itself
        # spans the windscreen and door apertures, with no solid skin below.
        P=self.p
        lo=-.623
        hi=.691
        b0,b1=2.502,2.921
        front=lambda v:1.239+.371*v-.098*math.sin(pi*v)
        back=lambda v:2.039+.38*v-.014*math.sin(pi*v)
        for j,tag in SIDES:
            f=lambda s,t,o=0:self.sk(j,s,t,o)
            def aft(u,v,o=0):return f(b0+(b1-b0)*u,lo+(hi-lo)*v,o)
            sheet('Keel',quad(f,.926,b1,-pi/2,lo),'white','fuselage',None,55,19)
            sheet('Crown',quad(f,2.341,b1,hi,pi/2),'white','fuselage',None,22,18)
            for start,end,n in [(b1,4.02,35),(4.02,6.04,50)]:
                sheet('Tail cone',quad(f,start,end,-pi/2,pi/2),'white','fuselage',None,n,52)
            def before(u,v,o=0):return f(.926+(front(v)-.926)*u,lo+(hi-lo)*v,o)
            sheet('Windshield post',before,'white','fuselage',None,23,31)
            def after(u,v,o=0):return f(back(v)+(b0-back(v))*u,lo+(hi-lo)*v,o)
            sheet('Door jamb',after,'white','fuselage',None,18,32)
            def door(u,v,o=0):
                return f(front(v)+(back(v)-front(v))*u,lo+(hi-lo)*v,o)
            Key='entry_'+tag
            q0=P(1.61,j*.516,1.546)
            axis=F
            joint(Key,q0,axis,rad(78*j),'cabin_doors','cockpit')
            leaf=quad(door,.011,.981,.012,.97)
            sill(door,'Cabin return','fuselage',None,'silvergrey')
            strip('Door seat',[loop(fn,-.023) for fn in (door,quad(door,.025,.964,.03,.958))],'rubber','fuselage',None,True)
            strip('Door lip',[loop(leaf,z) for z in (0,-.003,-.007)],'sole','cockpit',Key,True)
            for u in (.151,.763):
                a=q0-axis*(u*.809)
                rod('Hinge pin',a-F*.045,a+F*.045,.007,'steel','cockpit')
                rod('Hinge base',a+.028*F,door(u,1,-.008)+.028*F,.009,'silvergrey','cockpit')
                rod('Hinge tang',a,leaf(u,1),.006,'silvergrey','cockpit',Key)
            glazed('Pilot door',leaf,[(.027,.019),(.974,.038),(.965,.949),(.043,.973)],'white',
                   'cockpit',Key,.243)
            a=leaf(.903,.474,.008)
            rod('Handle boss',a,a+Y*(j*.027),.017,'silvergrey','cockpit',Key)
            rod('Handle',a+Y*(j*.026),a+Y*(j*.026)-F*.062,.008,'sole','cockpit',Key)
            # Upper light between the overhead lever and trailing spar.
            if j==1:
                sill(quad(aft,0,1,.225,.765),'Luggage return','fuselage',None)
                strip('Hatch seat',[loop(quad(aft,*args),-.023) for args in [(0,1,.225,.765),(.038,.962,.251,.737)]],'sole','fuselage',None,True)
                for a,b in [(0,.225),(.765,1)]:
                    sheet('Luggage post',quad(aft,0,1,a,b),'white')
                q=P(b0,.498,1.021)
                joint('luggage',q,U,rad(-73),'cargo_aft','fuselage')
                hatch=quad(aft,.015,.983,.237,.751)
                sheet('Baggage hatch',hatch,'white','fuselage','luggage',18,21)
                strip('Hatch lip',[loop(hatch,z) for z in (0,-.003,-.007)],'sole','fuselage','luggage',True)
                nut(aft(.935,.54,.008),Y,.019,'steel','fuselage','luggage')
                for v in [.312,.643]:
                    a=q+U*(aft(0,v).z-q.z)
                    rod('Hatch pin',a-.018*U,a+.018*U,.005,'steel','fuselage')
                    rod('Hatch base',a+.012*U,aft(0,v,-.008)+.012*U,.006,'steel','fuselage')
                    rod('Hatch tang',a,aft(.049,v),.004,'silvergrey','fuselage','luggage')
            else:sheet('Tail cone',aft,'white','fuselage',None,19,23)
            # Livery uses continuous anatomical stations across the port baggage door.
            for start,end in [(b0,b1),(b1,3.149),(3.149,3.764),(3.764,4.363)]:
                def band(s,a,b,v):return a+(b-a)*v
                for color,z1,z2,x0,x1 in [('petrol',-.476,-.018,-.048,-.002),('turq',.347,.616,.325,.347)]:
                    def line(s,up):
                        t=min(1,(s-b0)/(1.23 if color=='turq' else 1.86))
                        return (1-t)*(z2 if up else z1)+t*(x1 if up else x0)
                    if color=='turq' and start>3.75:continue
                    def stripe(u,v,o=0):
                        s=start+(end-start)*u
                        return f(s,band(s,line(s,0),line(s,1),v),.003)
                    if start==b0 and j==1:
                        for t0,t1,mid,key in [(0,.225,False,None),(.237,.751,True,'luggage'),(.765,1,False,None)]:
                            def clipped(u,v,o=0):
                                s=start+(end-start)*(.015+u*.968 if mid else u)
                                z=band(s,line(s,0),line(s,1),v)
                                return f(s,min(lo+(hi-lo)*t1,max(lo+(hi-lo)*t0,z)),.0035)
                            if (color=='petrol' and t0==.765) or (color=='turq' and t0==0):continue
                            sheet('Livery',clipped,color,'fuselage',key,19,14)
                    else:sheet('Livery',stripe,color,'fuselage',None,19,8)
            self.mark('EXPLORER',lambda u,v:f(3.012+.843*(u if j==1 else 1-u),.014+.267*v,.004),'petrol')
            for a,b,h1,h2,col in [(.94,2.016,-.569,-.832,'orange'),(.966,1.126,-.447,-.549,'turq')]:
                sheet('Flash',lambda u,v:f(a+u*(b-a),h1+(1-u)*v*(h2-h1)-u*.1,.004),col,'fuselage',None,24,7)
        self.bulk(6.04,'white')
        def wind(u,v,o=0):
            t=hi+(pi-2*hi)*u
            return self.sk(1,.926+(1.865-.926)*v,t,o) if t<=pi/2 else self.sk(-1,.926+(1.865-.926)*v,pi-t,o)
        glazed('Windscreen',wind,[(.034,.094),(.966,.094),(.937,.942),(.063,.942)],'white','windshield',r=.27,edge_steps=23)
        def roof(u,v,o=0):
            t=hi+(pi-2*hi)*u
            return self.sk(1 if t<=pi/2 else -1,1.865+.476*v,min(t,pi-t),o)
        glazed('Skylight',roof,[(.082,.186),(.918,.186),(.918,.681),(.082,.681)],'white','windshield',r=.185)
        self.anchor.update(windshield=P(1.367,-.274,1.533),cockpit=P(1.829,-.546,1.14))

    def interior(self):
        p=self.p
        self.bulk(2.428,'charcoal','cockpit')
        self.bulk(2.943,'slate','fuselage')
        squash('Deck',p(1.794,0,.779),.621,.346,.012,'charcoal')
        squash('Hold deck',p(2.674,0,.903),.243,.231,.014,'slate','fuselage')
        squash('Centre tunnel',p(1.76,0,.827),.314,.05,.072,'slate')
        squash('Panel',p(1.28,0,1.19),.054,.425,.175,'charcoal')
        squash('Stack',p(1.34,0,1.163),.022,.087,.188,'sole')
        for h in (1.057,1.113,1.169,1.225,1.281):
            squash('Radio',p(1.365,0,h),.004,.065,.021,'screen')
            for j in [-1,1]:
                nut(p(1.376,j*.071,h),F,.006,'silver','cockpit')
        for j in (-1,1):
            self.garmin(1.363,.223*j,1.175,.112,.142)
            if j==1:self.panel(1.347,1.345,.098)
            y=.246*j
            a=p(1.895,y,.839)
            f=F*.94+U*.341
            v=U*.94-F*.341
            squash('Seat',a,.191,.174,.05,'sole')
            for side in [-1,1]:
                squash('Pad',a+Y*side*.074+U*.039,.181,.068,.037,'merlot')
            b=a-F*.139+v*.263
            pad('Seat back',b,f,Y,v,.048,.167,.271,'charcoal','cockpit')
            pad('Headrest',b+.253*v,f,Y,v,.039,.12,.094,'merlot','cockpit')
            pad('Head cushion',b+.253*v+.034*f,f,Y,v,.018,.09,.07,'sole','cockpit')
            for dx in [-1,1]:
                pad('Seat insert',b+Y*dx*.065+.042*f-.064*v,f,Y,v,.016,.061,.211,'merlot','cockpit')
                pad('Shoulder belt',b+Y*dx*.099+.061*f-.048*v,f,Y,v,.005,.021,.212,'rubber','cockpit')
                pad('Buckle',a+Y*dx*.093+U*.088-F*.068,F,Y,U,.024,.014,.009,'steel','cockpit')
            a=p(1.61,y,.786)
            rail('Stick',[a,a+.123*U,a+.158*U-.063*F,a+.241*U-.08*F],.012,'steel','cockpit')
            rod('Grip',a+.16*U-.063*F,a+.255*U-.08*F,.02,'sole','cockpit')
            nut(a+.257*U-.081*F,U,.012,'scarlet','cockpit')
        rod('Flap handle',p(1.857,0,.853),p(1.685,0,.996),.012,'steel','cockpit')
        rod('Airbrake handle',p(1.93,0,1.705),p(1.93,0,1.57),.011,'slate','cockpit')
        rod('Airbrake grip',p(1.93,0,1.57),p(2.05,0,1.57),.013,'ink','cockpit')
    def legs(self):
        p=self.p
        for j,tag in SIDES:
            o=p(2.191,j*.8,self.r)
            self.wheel('wheel_'+tag,o,self.r,.106,self.cycles)
            self.spat(o,self.r)
            pts=[p(2.094+.08*t,j*(.298+.416*t),.705-.512*t+.038*sin(pi*t)) for t in span(0,1,22)]
            foil('Laminated spring',[(q,.146-.033*i/22) for i,q in enumerate(pts)],-F,(0,j*.7,.71),'white','gear',tc=.295)
            rail('Brake hose',[q-.069*F for q in pts],.005,'slate','gear')
            rod('Inner spindle',o-Y*j*.118,o-Y*j*.0698,.019,'silvergrey','gear')
        nose=p(.611,0,.151)
        top=p(.735,0,.722)
        h=(top-nose).normalized()
        joint('fork',nose,h,rad(45),'steer','gear')
        self.wheel('wheel_N',nose,.151,.104,15,'fork')
        self.spat(nose,.151,'fork')
        rod('Oleo',nose+h*.216,top,.034,'silvergrey','gear')
        rod('Plunger',nose+h*.168,nose+h*.233,.022,'silver','gear','fork')
        foil('Oleo fairing',[(nose+h*i,.167) for i in [.242,.537]],-F,Y,'white','gear',tc=.462)
        for j,tag in SIDES:
            rail('Fork',[nose+j*Y*k+h*u for k,u in [(.081,.008),(.081,.111),(.058,.163),(0,.176)]],.012,'silvergrey','gear','fork')
        self.anchor['gear']=p(2.191,-.862,.254)
    @lru_cache(maxsize=14000)
    def section_at(self,y):
        u=max(0,(y-2.977)/(5.35-2.977))
        le=1.589+.235*u+.051*u**18
        ch=.95265-.293*u-.029*u**18
        if y>5.16:ch+=.145*((y-5.16)/.19)**1.9
        return le,ch,1.666+.024*y-.126*(max(0,(y-5.179)/.171))**2.48,.143-.023*u,.014,.028-.024*u
    def wings(self):
        p=self.p
        for j,tag in SIDES:
            # Carry the two spar stubs across the cabin, on the opaque
            # rails ahead of and behind the skylight. Blend the lower
            # root back onto the door header, clear of the hinge ears.
            for station,z,w in ((1.892,1.696,.041),(2.257,1.674,.036)):
                squash('Carry through',p(station,j*.297,z),w,.318,.038,'charcoal','wing')
                rod('Wing bolt',p(station,j*.2,z-.028),p(station,j*.2,z+.032),.013,'steel','wing')
            def shoulder(u,v):
                s=1.611+.783*u
                y=.317+.221*v
                q=self.section(y,s,j,1)
                q.z+=.004*(1-v)
                return q
            def lower(u,v):
                s=1.611+.783*u
                q=self.section(.538,s,j,-1)
                b=self.sk(j,s,.737,-.005)
                return b.lerp(q,math.sin(v*pi/2))
            strip('Wing root fairing',[[shoulder(u,v) for v in span(0,1,17)]+
                   [lower(u,v) for v in span(1,0,17)] for u in span(0,1,37)],'white','fuselage',None,True,True)
            hinge=lambda y:2.361-.0024*y
            bx=lambda y:2.047-.002*y
            self.braked_box(j,tag,span(.46,5.104,61),1.80,3.046,bx,.028,65,.085,lambda y:hinge(y)-.013)
            a,b=.56,5.104
            self.flaperon(j,tag,0,a,b,hinge,20,17,10,True)
            p0=self.section(a,hinge(a),j,0)
            line=(self.section(b,hinge(b),j,0)-p0)/(b-a)
            for y in [.661,2.091,3.96,4.96]:
                control_bearing(p0+line*(y-a),line,F,'roll_'+tag+'0','wing',r=.0036)
            d.RIG['camber_'+tag+'0']['motion']=[(-1,-.25),(0,0),(.475,.475),(1,1)]
            self.panel_strip('Tip shell',j,span(5.11,5.35,31),lambda y:self.section_at(y)[0],
                lambda y:sum(self.section_at(y)[:2]),part='wingtip',n=26)
            o=self.section(5.313,self.section_at(5.313)[0]+.02,j,0)
            oval('LED',o,(.043,.021,.023),'red' if j==1 else 'green','wingtip')
            filler=self.section(.981,1.856,j,1)
            rod('Fuel cap',filler-U*.006,filler+U*.004,.036,'silver','wing',None,28)
        rail('Pitot',[p(1.802,2.078,1.679),p(1.802,2.078,1.533),p(1.474,2.078,1.533)],.006,'silver','wing')
        self.anchor.update(wing=p(1.954,-2.231,1.772),wingtip=p(2.016,-5.236,1.775))

    def tail(self):
        p=self.p
        def leading(z):return 5.46+.336*(z-1.06)-.124*max(0,1-(z-1.06)*5)**2
        def edge(z):return 6.402+.018*(z-1.0)/1.08-.119*max(0,1-(z-.997)*7.4)
        def pivot(z):return 6.055+.072*(z-1.07)
        q=p(pivot(1.051),0,1.051)
        joint('rudder',q,p(pivot(2.08),0,2.08)-q,rad(26),'rudder','vstab')
        for key,a,b,low,high in [(None,leading,lambda z:pivot(z)-.009,1.056,2.037),
                              ('rudder',lambda z:pivot(z)+.008,edge,1.003,2.08)]:
            def pt(j,u,z,o=0):
                ch=b(z)-a(z)
                y=ch*d.naca(u,.188 if not key else .142)
                return p(a(z)+ch*u,j*(y+o),z)
            strip('Fin' if not key else 'Rudder',[[pt(1 if t<pi else -1,(1-cos(t))*.5,z) for t in span(0,tau,44)[:-1]]
                for z in span(low,high,45)],'white','vstab',key,True,True)
            for j,tag in SIDES:
                for l,h,col in [(1.485,1.784,'petrol'),(1.798,1.979,'turq')]:
                    sheet('Livery',lambda u,v:pt(j,u,l+v*(h-l)+(-.01 if key else .015)*(u-(0 if key else 1)),.002),
                          col,'vstab',key,36,8)
                if not key:
                    sheet('Tail stripe',lambda u,v:pt(j,u,1.79+(.014+v*.061)*(1-u),.004),
                          'orange','vstab',key,28,7)
        # Both halves of the elevator share one torque tube and one pivot.
        q=p(6.01,0,2.019)
        joint('elevator',q,Y,rad(22),'elevators','hstab')
        for j in [-1,1]:
            rows=[]
            for t in span(0,1,47):
                ch=.595-.135*t-.08*t**15-.121*t**84
                rows.append((q+j*1.09*t*Y+F*(.75*ch+.006),ch))
            foil('Stabilizer',rows,-F,U,'white','hstab',tc=.135)
            rows=[]
            for t in span(.074,1,37):
                ch=.221-.083*t-.053*t**24-.049*max(0,1-(t-.074)*14)
                rows.append((q+j*1.09*t*Y-F*(.006+.25*ch),ch))
            foil('Single elevator',rows,-F,U,'white','hstab','elevator',tc=.123)
        rod('Elevator spindle',q-.118*Y,q+.118*Y,.0035,'silvergrey','hstab','elevator')
        for z in [1.296,1.875]:
            control_bearing(p(pivot(z),0,z),U-F*.072,F,'rudder','vstab',r=.004)
        for j in [-1,1]:
            for y in [.241,.936]:control_bearing(q+j*y*Y,Y,F,'elevator','hstab',r=.003)
        self.anchor.update(hstab=p(5.786,.667,2.04),vstab=p(5.986,0,1.48))

def build(stage):
    g=Explorer(stage)
    g.coat()
    g.nose()
    g.cabin_shell()
    g.interior()
    g.legs()
    g.wings()
    g.tail()
    g.finish_aircraft('explorer','Pipistrel Explorer · Virus SW 121A',takeoffFlaps=.475,flaperons=True,propellerBlades=2)
