"""Wheeled AW169 and AW189.
Coordinates in metres from the nose radome. AW169 short nose and original
3.21 m stabilizer. AW189 standard tank, 16 places in the passenger cabin.
References and unmeasured interior dimensions: models/blender/README.md.
"""
from bell_singles import *

# Nose, half beam, low and high waterline, curvature exponent. The AW189
# has a distinctly flatter belly and a taller upswept fin root.
SHORT=[(0,.021,.955,1.004,2),(.074,.261,.877,1.092,2.019),(.316,.518,.771,1.21,2.267),
 (.772,.746,.693,1.357,2.48),(1.129,.849,.664,1.484,2.74),(1.577,.927,.644,1.919,3.11),
 (2.112,1.015,.614,2.316,3.551),(2.553,1.055,.59,2.461,3.87),(3.111,1.073,.554,2.533,4.099),
 (3.78,1.075,.541,2.552,4.107),(4.541,1.069,.525,2.569,4.109),(5.272,1.041,.506,2.503,4.111),
 (6.141,1.004,.569,2.431,4.013),(6.786,.899,.837,2.419,3.674),(7.539,.551,1.113,2.338,2.96),
 (7.863,.43,1.234,2.299,2.657),(8.973,.311,1.412,2.226,2.218),(10.267,.222,1.601,2.148,2.108),
 (10.846,.19,1.677,2.157,2.045),(11.216,.167,1.78,2.203,2.036),(11.757,.102,1.923,2.058,2.01),
 (11.982,.009,1.979,2.014,2)]
LONG=[(0,.015,.912,.938,2),(.043,.246,.832,1.023,2.072),(.236,.496,.733,1.151,2.192),
 (.683,.747,.659,1.31,2.542),(1.107,.865,.649,1.407,2.644),(1.52,.926,.63,1.818,2.906),
 (2.136,1.041,.606,2.398,3.307),(2.613,1.143,.587,2.547,3.613),(3.153,1.21,.569,2.678,3.983),
 (3.926,1.228,.546,2.756,4.281),(4.719,1.232,.535,2.774,4.337),(5.842,1.229,.515,2.759,4.339),
 (6.711,1.193,.541,2.693,4.282),(7.34,1.138,.707,2.653,4.109),(8.109,.86,1.156,2.659,3.405),
 (8.911,.567,1.411,2.599,2.838),(9.368,.501,1.487,2.537,2.705),(10.668,.396,1.653,2.502,2.61),
 (11.853,.307,1.843,2.43,2.3),(12.703,.248,1.951,2.496,2.286),(13.293,.21,2.065,2.61,2.102),
 (13.575,.146,2.146,2.568,2.06),(13.932,.114,2.238,2.381,2.014),(14.029,.013,2.289,2.314,2)]

# AW139 long nose. Doorposts and intermediate frames are fitted estimates.
AW139=[(0,.018,.891,.923,2),(.093,.289,.797,1.015,2.11),(.377,.567,.693,1.127,2.24),
 (.813,.754,.642,1.238,2.46),(1.207,.865,.612,1.465,2.68),(1.61,.928,.602,1.899,2.914),
 (2.072,1.013,.589,2.285,3.32),(2.568,1.076,.575,2.491,3.644),(3.168,1.118,.553,2.596,3.938),
 (3.723,1.13,.53,2.631,3.998),(4.613,1.13,.509,2.648,4.102),(5.592,1.118,.507,2.622,4.04),
 (6.139,1.092,.524,2.579,3.88),(6.766,1.041,.665,2.497,3.605),(7.421,.861,1.021,2.514,3.29),
 (8.111,.536,1.306,2.473,2.808),(8.75,.414,1.419,2.409,2.474),(9.719,.337,1.578,2.33,2.32),
 (11.257,.246,1.761,2.34,2.18),(12.024,.211,1.857,2.402,2.103),(12.642,.162,1.982,2.501,2.05),
 (13.036,.079,2.122,2.351,2.02),(13.194,.012,2.224,2.251,2)]

class Medium(Ranger):
    def __init__(self,id):
        self.aw139=id=='heli'
        self.big=b=id in ('heli','aw189')
        self.rows=LONG if b else SHORT
        self.D,self.R,self.M,self.tr=(17.57,7.3,5.096,1.45) if b else (14.65,6.06,4.372,1.2)
        self.T=self.M+self.D-self.R-self.tr
        self.N,self.G,self.track=(1.801,6.591,1.4) if b else (1.489,5.719,1.166)
        self.well=(6.108,7.543,.84,1.121) if b else (5.294,6.648,.742,1.008)
        if self.aw139:
            self.rows=AW139
            self.D,self.R,self.M,self.tr=16.66,6.90,4.755,1.35
            self.T=self.M+self.D-self.R-self.tr
            self.N,self.G,self.track=1.716,6.056,1.41
            self.well=(5.574,7.012,.803,1.121)
        self.nose=(self.N-.304,self.N+.866,.317,1.031)
        self.lo,self.hi=(-.581,.756) if b else (-.583,.706)

    def belly(self,j):
        # The cut extends through the flank under the side pod. End caps
        # and the inboard web form a rigid well, not a painted shadow.
        P=self.P
        ng,m=self.nose,self.well
        def edge(s):
            w,base,top,n=self.dims(s)
            return w*(1-abs(sin(self.lo))**n)**(1/n)
        def belly(s,t):
            w,base,top,n=self.dims(s)
            return P(s,t*j,base+(top-base)*.5*(1-(1-abs(t/w)**n)**(1/n)))
        for a,b,l,r in [(0,ng[0],0,None),(ng[0],ng[1],ng[2],None),(ng[1],m[0],0,None),
                        (m[0],m[1],0,m[2]),(m[1],self.rows[-1][0],0,None)]:
            strip('Belly',[[belly(s,t) for t in span(l,r or edge(s),13)]
                  for s in span(a,b,24 if b-a<3 else 45)],'lower','fuselage')
        # Nose wheel pocket ends at the port and starboard light wells.
        a,b,w,z=ng
        for x in (a,b):
            strip('Nose rib',[[belly(x,t),P(x,t*j,z)] for t in span(0,w,14)],'seal','gear')
        strip('Side wall',[[belly(s,w),P(s,j*w,z)] for s in span(a,b,17)],'graphite','gear')
        pad('Nose shelf',P((a+b)/2,j*w/2,z),F,Y,U,(b-a)/2,w*.5,.011,'graphite','gear')
        rail('Nose lip',[belly(s,w) for s in span(a,b,19)],.009,'kevlar','gear')
        a,b,w,z=m
        side=self.track+(.11 if self.big else .099)
        # Skin above the lateral cutaway starts at the top of the gear
        # pocket. The braces and axle stay inside the skin at all times.
        strip('Well side',[[belly(s,w),P(s,j*w,z)] for s in span(a,b,17)],'graphite','gear')
        for s in (a,b):
            strip('Rib',[[belly(s,y),P(s,j*y,z)] for y in span(w,edge(s),12)],'seal','gear')
        # A separate painted shell wraps around each wheel on three sides.
        for x in span(a+.039,b-.039,6):
            rod('Stiffener',P(x,j*w,z),P(x,j*(side-.031),z),.012,'silvergrey','gear')
        pad('Back plate',P((a+b)/2,(side+w)*j/2,z+.018),F,Y,U,(b-a)/2,(side-w)/2,.018,'kevlar','gear')
        for s in (a,b):
            pad('Wheelhouse',P(s,j*(side+w)/2,(z+.524)/2),F,Y,U,.022,(side-w)*.5,(z-.524)/2,'silvergrey','gear')
        self.sponson(j,side)

    def sponson(self,j,side):
        a,b,w,z=self.well
        P=self.P
        # Return the outer fairing inward at the nose and rear of the bay.
        if self.big:
            curve=[(4.771,1.189,.709,.866),(5.689,1.301,.619,1.031),(5.932,1.479,.561,1.139),
                   (6.131,side,.543,1.173),(7.468,side,.567,1.174),(7.587,1.496,.582,1.143),
                   (7.747,1.285,.823,1.128),(7.886,.868,.967,1.13)]
        else:
            curve=[(4.613,1.041,.685,.718),(5.061,1.166,.537,.902),(5.287,side,.51,1.018),
                   (5.764,side,.543,1.071),(6.441,side,.552,1.069),(6.68,side,.584,1.037),
                   (6.849,1.157,.691,1.018),(6.996,.827,.907,1.011)]
        if self.aw139:
            curve=[(4.38,1.061,.694,.795),(5.046,1.217,.616,.945),(5.417,1.43,.552,1.114),
                   (5.617,side,.527,1.174),(6.877,side,.537,1.166),(7.039,1.483,.603,1.137),
                   (7.179,1.227,.791,1.115),(7.442,.82,.987,1.071)]
        def q(s,t):
            width,bot,top=c.profile(curve,s)
            if self.aw139:width=min(width,side)
            def shape(u):return math.copysign(abs(u)**(.399 if self.big else .542),u)
            return P(s,j*(.993*width+.007*width*shape(cos(t))), (bot+top)*.5+(top-bot)*.5*shape(sin(t)))
        strip('Fairing',[[q(s,t) for t in span(-pi/2,pi/2,16)] for s in span(curve[0][0],curve[-1][0],38)],
              'coat' if self.big else 'accent','gear')
        for p,r in ((curve[0][0],a),(a,b),(b,curve[-1][0])):
            for m in (-1,1):
                if m<0 and a==p:continue
                t=pi/2*m
                def inner(x):
                    v=q(x,t)
                    v.y=w*j
                    if m<0:v.z=max(v.z,self.dims(x)[1])
                    return v
                strip('Fairing shell',[[q(x,t),inner(x)] for x in span(p,r,18)],'coat' if self.big else 'accent','gear')
        for x in (curve[0][0],curve[-1][0]):
            strip('End cap',[[q(x,t),P(x,w*j,q(x,t).z)] for t in span(-pi/2,pi/2,14)],'coat','gear')
        # Close the curved return where the rear float crosses the fuselage upsweep.
        for left,right in [(curve[0][0],a),(b,curve[-1][0])]:
            strip('Float return',[[P(x,w*j,q(x,t).z) for t in [-pi/2,pi/2]]
                  for x in span(left,right,18)],'lower','gear')
        for x in (a+.261,b-.223):
            rail('Seam',[q(x,t)-j*.001*Y for t in span(-pi/2,pi/2,14)],.003,'steel','gear')
        # Anti-collision lamp and float alongside the boarding step.
        mid=q(a+.198,.11)+j*.008*Y
        rod('Nav light',mid-j*.031*Y,mid-j*.009*Y,.031,'ruby' if j>0 else 'green','gear')
        if self.big:
            rail('Float housing',[P(s,j*y,.711) for s,y in (
                [(2.699,1.0),(3.189,1.112),(4.997,1.105),(5.431,1.073)] if self.aw139 else
                [(2.719,1.033),(3.267,1.203),(5.438,1.197),(5.87,1.122)])],
                 .082,'coat','gear')

    def landing(self):
        P=self.P
        big=self.big
        # Main struts rotate aft inside the individual sponsons. The
        # wheels stay vertical throughout the movement.
        for j,tag in [(0,'N'),*SIDES]:
            key='leg_'+tag
            w='wheel_'+tag
            r=((.258 if big else .222) if j else (.194 if big else .173))
            y=self.track*j
            axle=P(self.G if j else self.N,y,r)
            pin=P(self.G-(.221 if big else .207),y-j*.151,.786 if big else .75) if j else P(self.N-.024,0,.743)
            angle=(54.2 if big else 65.57) if j else 87
            joint(key,pin,Y,rad(angle),'gear','gear',motion=[(0,0),(.029,0),(.963,1),(1,1)])
            rod('Trunnion',pin-.071*Y,pin+.071*Y,.048,'steel','gear',key,21)
            for e in (-1,1):
                p=pin+e*.068*Y
                rod('Socket',p,p+.054*e*Y,.064,'seal','gear',None,21)
                rod('Support',p+e*.039*Y,p+e*.039*Y+U*(self.well[3]-pin.z if j else .286),.031,'steel','gear')
            root=axle-j*.154*Y
            knee=root.lerp(pin,.431)+F*.056
            rod('Oleo',pin,knee,.047,'graphite','gear',key,21)
            rod('Collar',knee,knee.lerp(pin,.089),.052,'steel','gear',key)
            rod('Piston',knee,root,.031,'silver','gear',key)
            rod('Fork',root,root.lerp(knee,.597),.041,'kevlar','gear',key)
            tip=knee-F*.124
            for pt in [pin.lerp(knee,.493),root.lerp(knee,.219)]:
                rod('Drag link',pt,tip,.016,'silvergrey','gear',key)
            if j:
                rod('Stub axle',root-Y*j*.011,axle-Y*j*.043,.034,'steel','gear',key)
                rail('Oil line',[pin+F*.047,knee+F*.063,root+F*.051,root+.04*j*Y],.009,'ink','gear',key)
            else:
                rod('Stub axle',axle-.085*Y,axle+.085*Y,.031,'silver','gear',key)
                rod('Taxi light',knee+F*.034,knee+F*.089,.039,'ice','gear',key)
            joint(w,axle,Y,4*tau,'wheels','gear',key)
            for e in ([j] if j else [-1,1]):
                center=axle if j else axle+Y*.13*e
                width=(.139 if big else .126) if j else .104
                tire('Tyre',center,r,width,w)
                face=center+Y*e*width*.52
                rod('Alloy rim',face-Y*e*.009,face+Y*e*.006,r*.49,'pewter','gear',w,23)
                rod('Bearing',face,face+Y*e*.016,r*.159,'steel','gear',w,16)
                for t in span(0,tau,8)[:-1]:
                    v=face+r*.341*(U*sin(t)+F*cos(t))
                    rod('Nut',v,v+.012*e*Y,.01,'kevlar','gear',w,8)

    def post(self,t):
        if self.aw139:return facing(1.746,2.218,-.44,.689,t)
        return facing(1.791,2.278,-.438,.687,t) if self.big else facing(1.632,2.097,-.47,.642,t)

    def noseglass(self,j):
        b=self.big
        P=self.P
        def a(t):return facing(1.222 if b else 1.207,1.055 if b else 1.148,.068,pi/2,t)
        def z(t):return self.post(t)+facing(0,.368 if b else .231,self.hi,pi/2,t)
        for lo,hi,col in [(self.lo,-.058,'lower'),(-.058,pi/2,'nose')]:
            sheet('Radome',self.panel(j,0,a,lo,hi),col,'cockpit',nu=24,nv=19)
        rail('Radome break',[self.skin(j,a(t),t,.003) for t in span(self.lo,pi/2,29)],.007,'kevlar','cockpit')
        fn=self.panel(j,a,self.post,self.lo,-.122)
        if b:
            glazed('Chin window',fn,[(.103,.079),(.884,.046),(.899,.912),(.017,.769)],'lower',r=.265)
        else:
            glazed('Chin window',fn,[(.062,.218),(.724,.158),(.827,.8),(.233,.807)],'accent',r=.348)
        def glass(u,v,d=0):
            t=-.122+(pi/2+.122)*(1-(1-v)**1.542)
            return self.skin(j,a(t)+(z(t)-a(t))*u,t,d)
        q=[(.043,.424),(.874,.028),(.964,.978),(.037,.984)] if b else [
            (.089,.324),(.741,.017),(.947,.981),(.041,.977)]
        curved_window('Windscreen',glass,q,'coat' if b else 'accent',r=.143,edge_steps=16)
        rail('Wiper',edge(glass,.249,.496,.807,.665,21,.017),.011,'kevlar','windshield')
        rail('Blade arm',edge(glass,.091,.747,.526,.581,15,.025),.016,'graphite','windshield')
        def top(u,v,d=0):
            t=self.hi+(pi/2-self.hi)*v
            return self.skin(j,z(t)+u*(.815 if b else .757),t,d)
        glazed('Skylight',top,[(.097,.056),(.886,.046),(.844,.596),(.105,.848)],'coat',r=.277)
        sheet('Crown',self.panel(j,lambda t:z(t)+(.815 if b else .757),self.back,self.hi,pi/2),
              'coat',nu=54,nv=14)
        for y in (.03,.079):
            rod('Probe',P(2.497,j*(y+.065),2.376),P(2.311,j*(y+.065),2.632),.012,'steel','cockpit')
        pos=P(.783,.33*j,.711 if b else .752)
        rod('Lamp',pos+F*.089-U*.063,pos-F*.059+U*.047,.068,'steel','cockpit')
        rod('Light',pos+F*.087-U*.062,pos+F*.102-U*.071,.059,'white','cockpit')

    def doors(self,j,tag):
        b=self.big
        P=self.P
        lo,hi=self.lo,self.hi
        def rear(t):return facing(2.736 if b else 2.558,2.853 if b else 2.745,lo,hi,t)
        door,end,hold,back=(3.627,5.204,6.346,7.411) if self.aw139 else (3.893,5.581,6.848,7.918) if b else (rear,4.678,6.212,7.134)
        fn=self.panel(j,self.post,rear,lo,hi)
        pane=quad(fn,.024,.98,.041,.979)
        k='pilot_'+tag
        door_axis(pane,j,k,False,'cockpit','crew_door',72,.053,.05)
        sill(fn,'Post','cockpit',None)
        sill(pane,'Seal','cockpit',k,'sole')
        latch(pane,.673,.132,'cockpit',k)
        top=quad(pane,0,1,.292,1) if b else pane
        if b:
            glazed('Lower window',quad(pane,0,1,0,.292),[(.061,.076),(.657,.068),(.853,.879),(.084,.943)],'accent','cockpit',k)
        pts=([(.07,.17),(.929,.091),(.931,.927),(.083,.956)] if b else
             [(.068,.229),(.884,.24),(.922,.947),(.177,.931)])
        curved_window('Pilot pane',top,pts,'coat' if b else 'accent','cockpit',k,r=.251,edge_steps=11,rings=14)
        if b:
            glazed('Forward cabin',self.panel(j,rear,door,lo,hi),
                   [(.157,.259),(.882,.225),(.827,.897),(.086,.884)],'coat','fuselage',r=.235)
        low=-.392 if b else -.464
        sheet('Sill',self.panel(j,door,end,lo,low),'coat')
        fn=self.panel(j,door,end,low,hi)
        k='passenger_'+tag
        slide('runner_'+tag,'cabin_doors','fuselage',(0,j*(.192 if b else .164),0),motion=[(0,0),(.163,1),(1,1)])
        slide(k,'cabin_doors','fuselage',(-1.566 if b else -1.928,0,0),'runner_'+tag,
              motion=[(0,0),(.169,0),(1,1)])
        pane=quad(fn,.011,.988,.018,.979)
        sill(fn,'Post','fuselage',None)
        sill(pane,'Seal','fuselage',k,'sole')
        for t in (.083,.934):
            rod('Slide bearing',pane(.59,t,-.071),pane(.814,t,-.071),.014,'silvergrey','fuselage','runner_'+tag)
        for t in (low-.056,hi+.079):
            rail('Guide',[self.skin(j,s,t,.011) for s in span(end-.13,hold+.745,19)],.018,'steel','fuselage')
        for i in range(2):
            window=quad(pane,i*.5,i*.5+.5,0,1)
            q=[(.081,.104),(.934,.101),(.919,.897),(.071,.899)] if b else [
               (.133,.255),(.939,.248),(.924,.869),(.124,.862)]
            glazed('Cabin light',window,q,'coat', 'fuselage',k,.199)
        latch(pane,.056,.063 if b else .126,'fuselage',k)
        q=([(.151,.252),(.691,.226),(.709,.853),(.135,.872)] if b else
            [(.08,.439),(.367,.497),(.395,.837),(.119,.856)])
        glazed('Porthole',self.panel(j,end,hold,lo,hi),q,'coat','fuselage',r=.309)
        pos=self.skin(j,hold-(.192 if b else .456),.41,.003)
        rod('Tank cap',pos,pos+Y*j*.017,.067,'steel','fuselage',None,23)
        if j>0:
            sheet('Hatch rim',self.panel(j,hold,back,lo,-.239),'coat')
            sheet('Hatch rim',self.panel(j,hold,back,.603,hi),'coat')
            self.luggage(j,self.panel(j,hold,back,-.239,.603))
        else:
            sheet('Skin',self.panel(j,hold,back,lo,hi),'coat',nu=18,nv=17)
        sheet('Tailcone',self.panel(j,back,self.back,lo,hi),'coat',nu=17,nv=18)
        start=self.back
        sheet('Boom',self.panel(j,start,self.rows[-1][0],lo,pi/2),'upper',nu=34,nv=22)
        def sweep(u,v,d=0):
            x=back+.039+(start-back-.039)*u
            t=lo+(pi/2-lo)*u**1.781
            return self.skin(j,x,lo+(t-lo)*v,d)
        sheet('Sweep',lambda u,v:sweep(u,v,.005),'upper',nu=23,nv=12)
        rail('Trim',[sweep(t,1,.006) for t in span(0,1,31)],.023,'band','fuselage')
        if b:
            for left,right in ((rear,door),(door,end),(end,hold),(hold,back)):
                clip=self.panel(j,left,right,-.521,-.468)
                sheet('Waterline',lambda u,v:clip(u,v,.006),'accent',nu=24,nv=3)
        for i,col in [(.074,'accent'),(-.036,'band')]:
            sheet('Boom stripe',lambda u,v:self.skin(j,start+(self.rows[-1][0]-start)*u,i+.088*v+.048*sin(pi*u),.006),
                  col,'fuselage',nu=35,nv=3)
        mid=3.829 if self.aw139 else 4.072 if b else 3.214
        f=P(mid,1.292*j if b else 1.121*j,.383 if b else .419)
        rail('Step',[f+F*t+U*z for t,z in [(1.253,.172),(1.183,.048),(1.11,0),(-.969,0),(-1.211,.087),(-1.253,.241)]],
             .027,'graphite','gear')
        for x in (-1.146,-.104,1.141):
            p=f+F*x
            rail('Bracket',[p,p+U*.216,p+U*.468-Y*.401*j],.024,'steel','gear')

    def inside(self):
        P,b=self.P,self.big
        seat,end,floor=(2.531,6.721,1.167) if b else (2.318,5.583,1.053)
        if self.aw139:seat,end,floor=2.452,6.244,1.116
        w=.954 if self.aw139 else 1.05 if b else .924
        pad('Deck',P((seat+end-.864)/2,0,floor-.022),F,Y,U,(end-seat+.864)/2,w,.02,'graphite')
        pad('Bulkhead',P(end,0,(floor+2.293)/2),F,Y,U,.023,w,(2.293-floor)/2,'linen')
        rows=[(3.309,-1),(4.467,1),(5.396,1),(6.287,1)] if b else [(3.053,-1),(4.816,1)]
        if self.aw139:
            rows=[(3.157,-1),(4.62,1),(5.774,1)]
            for j in [-1,1]:
                for y in (.242,.697):
                    rail('Seat runner',[P(x,j*y,floor+.005) for x in (2.91,6.181)],.014,'pewter','fuselage')
                rail('Overhead grip',[P(x,.72*j,z) for x,z in [(3.68,2.477),(3.83,2.394),(5.012,2.394),(5.15,2.477)]],.017,'silver','fuselage')
        for station,face in rows:
            for y in (-3,-1,1,3):
                seating(P,station,y*(.231 if self.aw139 else .251 if b else .216),floor,face,'fuselage','hems' if b else 'calf')
        for j,_ in SIDES:
            y=.463*j
            seating(P,seat,y,floor,1,'cockpit','sole')
            p=P(seat-.52,y*.751,floor+.451)
            pad('Coaming',p,F,Y,U,.156,.348,.175,'kevlar','cockpit')
            for i in (-1,1):
                q=p+Y*i*.167-F*.17
                pad('Display',q,F,Y,U,.017,.154,.144,'screen','cockpit')
                pad('Sky',q-.018*F+.058*U,F,Y,U,.002,.13,.066,'hems','cockpit')
                for e in (-1,1):
                    r=q-.017*F-.116*U+Y*.13*e
                    rod('Dial',r,r-.024*F,.013,'silver','cockpit')
            base=P(seat-.314,y,floor)
            rail('Cyclic',[base,base+.261*U,base+.383*U-.059*F],.02,'graphite','cockpit')
            rod('Grip',base+.379*U-.059*F,base+.496*U-.101*F,.031,'sole','cockpit')
            for e in (-1,1):
                pad('Pedal',base+.206*F+U*.108+e*Y*.096,F,Y,U,.018,.052,.066,'steel','cockpit')
            rail('Collective',[base-F*.424+Y*.229,base+.263*U+Y*.229],.023,'sole','cockpit')
        pad('Console',P(seat-.191,0,floor+.134),F,Y,U,.404,.169,.147,'graphite','cockpit')
        for i in range(6):
            pad('Radio',P(seat+.073-.101*i,0,floor+.284),F,Y,U,.04,.133,.008,'steel','cockpit')
        return dict(fuselage=P(4.232 if b else 3.306,w,1.483),cockpit=P(seat,w,1.777),
                    windshield=P(seat-.925,.401,1.642),gear=P(self.G,self.track,.25))

    def model(self,stage,pod):
        self.back=8.516 if self.aw139 else 9.25 if self.big else 7.731
        setup(stage,self.D)
        for k,v in dict(coat=(.93,.947,.963),accent=(.01,.172,.569) if self.big else (.857,.12,.016),
                       band=(.025,.442,.799) if self.big else (.583,.019,.011),lower=(.253,.274,.315),
                       nose=(.911,.939,.96),upper=(.006,.038,.131) if self.big else (.903,.913,.925),
                       graphite=(.058,.076,.097),pewter=(.351,.407,.464)).items():
            d.M[k]=c.material(k,v,.193)
        if self.aw139:
            d.M['band']=c.material('rescue',(.99,.456,.021),.19)
            d.M['upper']=c.material('arctic',(.851,.113,.033),.18)
        for j,tag in SIDES:
            self.belly(j)
            self.noseglass(j)
            self.doors(j,tag)
        self.landing()
        anchors=self.inside()
        if not pod:
            from leonardo_drive import fit
            fit(self,anchors)
        return anchors
