"""Robinson later empennage. Stations measured from nose, in metres.
POH section 1, 1-3 and 1-4. Cadet retains the R44 airframe but uses a
two-place cabin, hold behind the seats and a different engine installation.
"""
from bell_singles import *

BETA=[(0,.006,.79,.813,2),(.016,.129,.704,.947,2),(.08,.262,.602,1.097,2),
 (.176,.364,.523,1.235,2.07),(.358,.469,.462,1.427,2.173),(.632,.528,.417,1.605,2.327),
 (.882,.551,.403,1.708,2.763),(1.091,.56,.4,1.748,3.02),(1.317,.56,.416,1.75,3.18),
 (1.632,.54,.441,1.722,3.08),(1.974,.49,.481,1.664,2.85),(2.327,.327,.539,1.572,2.17)]
RAVEN=[(0,.005,.843,.866,2),(.018,.153,.73,.997,2),(.081,.287,.598,1.147,2.004),
 (.234,.441,.497,1.35,2.174),(.494,.553,.437,1.553,2.401),(.779,.613,.414,1.695,2.604),
 (1.158,.637,.412,1.791,2.912),(1.531,.64,.435,1.825,3.13),(1.962,.639,.465,1.829,3.24),
 (2.453,.625,.487,1.801,3.1),(2.936,.564,.52,1.747,2.776),(3.48,.489,.596,1.666,2.47),
 (3.921,.433,.716,1.581,2.249),(4.161,.354,.812,1.549,2.12)]
TURBINE=[(0,.006,.827,.849,2),(.017,.149,.72,.991,2.018),(.091,.326,.583,1.158,2.061),
 (.244,.496,.482,1.348,2.211),(.476,.624,.433,1.518,2.446),(.761,.705,.418,1.667,2.727),
 (1.126,.729,.41,1.791,3.017),(1.562,.735,.412,1.83,3.44),(2.119,.734,.43,1.822,3.34),
 (2.489,.719,.456,1.76,3.141),(2.999,.677,.486,1.655,2.807),(3.61,.59,.524,1.529,2.474),
 (4.091,.507,.636,1.435,2.409),(4.265,.462,.688,1.403,2.276)]

class Robinson(Ranger):
    lo,hi=-.622,.862
    def __init__(self,id):
        self.id=id
        self.beta,self.jet,self.cadet=id=='r22',id=='r66',id=='r44cadet'
        if self.beta:
            self.rows=BETA
            self.D,self.R,self.M,self.H,self.TR=8.76,3.835,1.594,2.72,.535
            self.track=(-.061,2.341,.748,2.03,.965,.029)
            self.col,self.trim=(.982,.74,.016),'sea'
        elif self.jet:
            self.rows=TURBINE
            self.D,self.R,self.M,self.H,self.TR=11.66,5.03,2.36,3.48,.76
            self.track=(.767,3.411,1.678,3.169,1.145,.04)
            self.col,self.trim=(.048,.074,.121),'sunset'
        else:
            self.rows=RAVEN
            self.D,self.R,self.M,self.H,self.TR=11.66,5.03,2.34,3.28,.735
            self.track=(.688,3.391,1.626,3.036,1.09,.036)
            self.col,self.trim=((.865,.897,.925),'sea') if self.cadet else ((.142,.046,.063),'cream')
        self.end=self.rows[-1][0]
        self.tail=self.M+self.D-self.R-self.TR
        self.half=self.rows[5][1]
    def skin(self,j,s,t,d=0):
        p=super().skin(j,s,t,d)
        if not self.beta:
            # The rear cowl terminates on a sloping plane below the boom.
            p.x+=facing(0,.263,3.521,self.end,s)*(1-sin(t))*.5
        return p
    def post(self,t):
        return facing(.461 if self.beta else .481,1.001 if self.beta else 1.092,self.lo,self.hi,t)
    def divider(self,t):
        if self.beta:return facing(1.322,1.612,self.lo,self.hi,t)
        return facing(1.332,1.682 if self.jet else 1.676,self.lo,self.hi,t)
    def aft(self,t):
        return facing(2.097 if self.jet else 2.053,2.286 if self.jet else 2.191,self.lo,self.hi,t)
    def front(self,j):
        # Wraparound bubble with its lower edge rising out of the nose lamp
        # fairing and a narrow metal divider along the centreline.
        L=-.351
        def screen(u,v,d=0):
            t=L+(pi/2-L)*(1-(1-v)**1.47)
            return self.skin(j,.014+(self.post(t)-.014)*u,t,d)
        sheet('Nose light surround',self.panel(j,0,.014,-pi/2,0),'coat','windshield',nu=7,nv=24)
        sheet('Divider',self.panel(j,0,.014,0,pi/2),'sole','windshield',nu=7,nv=24)
        sheet('Nose cap',lambda u,v:self.skin(j,0,pi*(v-.5)).lerp(self.P(0,0,.812 if self.beta else .844),u),
              'ink','windshield',nu=3,nv=16)
        curved_window('Windscreen',screen,[(.001,.031),(.982,.047),(.973,.86),(.004,.995)],
                      'coat',r=.061,edge_steps=28,rings=24)
        sheet('Chin',self.panel(j,.014,self.post,-pi/2,L),'coat',nu=37,nv=24)
        sheet('Roof',self.panel(j,self.post,self.divider if self.beta else self.aft,self.hi,pi/2),'sunset' if self.jet else 'coat',nu=36,nv=26)
        sheet('Belly',self.panel(j,self.post,self.divider if self.beta else self.aft,-pi/2,self.lo),'coat',nu=29,nv=19)
        self.fillet(j,.081,self.post,0,.65)
        if self.beta and j==1:
            self.fillet(j,self.divider,2.254,1.5,2.2)
        p=self.P(.053,j*.061,.766 if self.beta else .799)
        rod('Recess',p,p+.045*F,.061,'sole','cockpit',None,30)
        rod('Landing lamp',p+.044*F,p+.047*F,.046,'silver','cockpit',None,32)
        oval('Lens',p+.047*F,(.004,.041,.041),'ice','cockpit')
    def rebate(self,fn,part):
        # Inset flange behind all four sides blocks daylight through
        # the seam, while the centre of each aperture remains open.
        strip('Rebate',[loop(fn,-.021),loop(quad(fn,.061,.939,.064,.939),-.043)],'sole',part,closed=True)
    def passengers(self,j,side):
        for rear in range(1 if self.beta else 2):
            a,b=(self.divider,self.aft) if rear else (self.post,self.divider)
            part='fuselage' if rear else 'cockpit'
            key=('passenger_' if rear else 'pilot_')+side
            f=self.panel(j,a,b,self.lo,self.hi)
            leaf=quad(f,.036,.966,.041,.975)
            door_axis(leaf,j,key,False,part,'cabin_doors' if rear else 'crew_door',69,.032,-.024 if rear else .021)
            self.rebate(f,part)
            sill(f,'Aperture',part,None,'sole')
            sill(leaf,'Inner lip '+key,part,key,'seal')
            curved_window('Rear side' if rear else 'Pilot side',leaf,
                  [(.059,.299),(.943,.391 if rear else .359),(.931,.95),(.064,.938)],
                  'coat',part,key,r=.146,edge_steps=13,rings=16)
            latch(leaf,.713,.278 if rear else .232,part,key)
            if not rear:
                port=quad(leaf,.093,.346,.354,.534)
                rail('Vent',loop(port,.009),.005,'steel',part,key)
                rod('Vent knob',port(.884,.5),port(.891,.5,.021),.014,'sole',part,key)
            self.fillet(j,a,b,0,1,key,part)
    def fillet(self,j,a,b,sa=0,sb=1,key=None,part='fuselage'):
        # Swept coach line, segmented at the actual door edges.
        if self.jet:
            # Paint on each individual leaf. The white sweep starts behind
            # the front seat. Clip it to the sill and to the aft cowl.
            def band(u,v,light=False):
                if key:u=(.044 if part=='engine' else .041)+u*(.919 if part=='engine' else .919)
                s=facing(sa,sb,0,1,u)
                for _ in range(5):
                    top=-.398+.113*s+.237*max(0,s-2)**1.44
                    top=min(.284,top)
                    dark=top-min(.241,.06+.132*s)
                    if not key and a==.081:dark=max(-.711,dark)
                    if key:dark=max(-.547,dark)
                    low=max(-.544,dark-.405*facing(.024,1.,1.421,2.433,s))
                    t=low+(dark-low)*v if light else dark+(top-dark)*v
                    x=a(t) if callable(a) else a
                    y=b(t) if callable(b) else b
                    s=x+u*(y-x)
                return self.skin(j,s,t,.0024)
            sheet('Riviera',band,self.trim,part,key,34,8)
            if sb>1.35 or key:
                sheet('Ice sweep',lambda u,v:band(u,v,True),'glacier',part,key,32,7)
            return
        for off,w in ((0,.063),(-.079,.013)):
            if off and self.beta:continue
            def path(u,v):
                s=facing(sa,sb,0,1,u)
                for _ in range(4):
                    t=-.458+s*(.222 if self.beta else .108)+off+w*v
                    x=a(t) if callable(a) else a
                    y=b(t) if callable(b) else b
                    s=x+(y-x)*u
                return self.skin(j,s,t,.0022)
            sheet('Livery',quad2d(path,.034 if key else .003,.969 if key else .997),self.trim,part,key,24,2)
    def skids(self,j):
        tip,end,a,b,y,r=self.track
        P=self.P
        y-=r
        def point(s):
            lift=facing(1,0,tip,tip+.313,s)
            return P(s,j*y,r+.143*lift**2)
        sections=[]
        for s in span(tip,end,70):
            v=U if s==tip else (point(s+.002)-point(s-.002)).normalized().cross(Y)
            rr=r*max(.02,min(1,(end-s)/.312))
            sections.append([point(s)+rr*(Y*cos(t)+v*sin(t)) for t in span(0,tau,28)[:-1]])
        strip('Runner',sections,'ink','gear',closed=True,caps=True)
        for i,x in enumerate((a,b)):
            endleg=P(x-(.087 if self.jet else .018),j*(.355 if self.beta else .42),
                     (.425 if i and self.beta else .563)+.067*i)
            start=P(x,j*y,r)
            rod('Cross member',endleg,endleg-Y*endleg.y,.043,'steel','gear')
            rod('Leg',start,endleg,.032 if self.beta else .046,'steel' if self.beta else 'coat','gear',None,22)
            rod('Bracket',start-F*.047,start+F*.047,r-.001,'silvergrey','gear')
            rod('Socket',endleg,start.lerp(endleg,.835),.043 if self.beta else .056,'kevlar','gear')
        x=b-.167
        p=P(x,j*y,1.92*r)
        rod('Wheel mount',p-U*.009,p+U*.047,.012,'silvergrey','gear')
        rod('Wheel mount pin',p+U*.039-Y*.018,p+U*.039+Y*.018,.012,'silver','gear')

    def cabin(self):
        P=self.P
        z=.493 if self.beta else .553
        x=.981 if self.beta else 1.052
        end=1.335 if self.beta else (2.25 if self.jet else 2.161)
        pad('Floor',P((end+.415)/2,0,z-.021),F,Y,U,(end-.415)/2,.344,.019,'fabric','fuselage')
        # Bulkhead just behind the last seat row.
        def wall(v):
            t=-1.231+v*2.65
            s=(self.divider(t)+.069 if self.beta else end+.063)
            a=self.skin(1,s,t,-.041)
            return [a,a-a.y*Y*2]
        strip('Firewall',[wall(u) for u in span(0,1,43)],'seal','fuselage')
        n=.234 if self.beta else .274 if not self.jet else .332
        for j in (-1,1):
            seating(P,x,j*n,z,1,'cockpit','calf' if not self.cadet else 'fabric')
            for k in (-1,1):
                e=P(.424,n*j+k*.072,z+.096)
                rod('Pedal pivot',e,e+F*.047-U*.082,.012,'sole','cockpit')
                rod('Pedal',e-Y*.049,e+Y*.049,.014,'silvergrey','cockpit')
            p=P(.741,n*j,z+.458)
            rod('T bar',P(.741,0,z+.434),p,.013,'ink','cockpit')
            rod('Cyclic grip',p,p-F*.04+U*.103,.019,'sole','cockpit')
            rod('PTT',p-F*.042+U*.102,p-F*.041+U*.119,.007,'ruby','cockpit')
            pt=P(x,.028 if j<0 else n+.18,z+.138)
            rod('Collective',pt,pt+.419*F+.211*U,.014,'seal','cockpit')
            rod('Throttle',pt+.263*F+.133*U,pt+.419*F+.211*U,.02,'sole','cockpit')
        rail('Cyclic column',[P(.661,0,z+.092),P(.706,0,z+.123),P(.741,0,z+.434)],.019,'silvergrey','cockpit')
        pad('Radio console',P(.505,0,z+.104),F,Y,U,.168,.105,.11,'kevlar','cockpit')
        for i in range(4):
            pad('Radio',P(.392+.061*i,0,z+.222),F,Y,U,.017,.083,.01,'silvergrey','cockpit')
        rod('Instrument support',P(.379,0,z+.167),P(.425,0,z+.52),.098,'sole','cockpit')
        a=P(.421,0,z+.492)
        pad('Glareshield',a,F,Y,U,.109,.206,.129,'kevlar','cockpit')
        if self.jet:
            pad('Flight display',a-F*.112-Y*.065,F,Y,U,.007,.11,.092,'hems','cockpit')
            pad('Terrain',a-F*.121+Y*0-U*.041-Y*.065,F,Y,U,.002,.11,.049,'hazel','cockpit')
            pad('Horizon',a-F*.123-Y*.065+.007*U,F,Y,U,.002,.094,.002,'cream','cockpit')
            pad('Engine display',a-F*.111+Y*.123,F,Y,U,.006,.055,.093,'dark','cockpit')
            for j in (-1,1):
                for i in range(3):
                    pt=a-F*.119+Y*(.123+.024*j)+U*(.062-i*.062)
                    rail('Arc',[pt+.018*(sin(t)*Y+cos(t)*U) for t in span(-1.43,1.38,10)],.002,'green','cockpit')
            pad('Navigator',P(.624,0,z+.247),F,Y,U,.034,.1,.085,'kevlar','cockpit')
            pad('Map',P(.66,0,z+.247),F,Y,U,.004,.092,.073,'screen','cockpit')
            for j in [-1,1]:
                for i in range(-2,3):
                    q=a-F*.115+U*.044*i+Y*.174*j
                    rod('Menu key',q,q-F*.008,.011,'silver','cockpit',None,10)
        else:
            for i in range(-2,3):
                for j in range(-1,2):
                    p=a-F*.106+Y*.078*i+U*.078*j
                    rod('Bezel',p,p-F*.014,.036,'steel','cockpit',None,20)
                    rod('Dial',p-F*.013,p-F*.017,.03,'dark','cockpit',None,20)
                    rod('Needle',p-F*.018,p-F*.018+.024*(cos(i+j)*Y+sin(i+j)*U),.002,'white','cockpit',None,6)
        if self.cadet:
            pad('Cargo deck',P(1.814,0,.724),F,Y,U,.334,.452,.029,'fabric','fuselage')
            for j in (-1,1):
                p=P(1.828,j*.233,.868)
                pad('Kit',p,F,Y,U,.24,.177,.116,'calf','fuselage')
                for k in (-1,1):
                    pad('Webbing',p+F*.165*k,F,Y,U,.014,.18,.119,'saffron','fuselage')
        elif not self.beta:
            for j in ([-1,0,1] if self.jet else [-1,1]):
                seating(P,end-.303,j*(.411 if self.jet else .279),z+.023,1,'fuselage','calf')
    def access(self,j,a,b,l,h,key,part='engine',channel='engine_access'):
        fn=self.panel(j,a,b,l,h)
        pane=quad(fn,.041,.971,.044 if key=='drive_R' else .024,.96)
        p,q=pane(0,1),pane(1,1)
        p.y=q.y=j*(max(abs(pane(t,1).y) for t in span(0,1,19))+.031)
        p.z+=.015
        q.z+=.015
        joint(key,p,p-q,rad(69*j),channel,part)
        self.rebate(fn,part)
        sill(fn,'Sill',part,None)
        sill(pane,'Inner lip pilot hatch',part,key,'seal')
        sheet('Engine cover' if part=='engine' else 'Baggage hatch',pane,'coat',part,key,27,23)
        for u in (.156,.827):
            pt=p.lerp(q,u)
            rod('Piano hinge',pt-.032*(p-q).normalized(),pt+.032*(p-q).normalized(),.008,'steel',part,key)
            rod('Hinge strap',pt,pane(u,.972,.005),.009,'seal',part,key)
            rod('Lock',pane(u,.088),pane(u,.088,.013),.013,'silver',part,key)
        return pane
    def stern(self,j,side):
        P=self.P
        if self.beta:
            a=self.divider
            # The Beta has a large open motor bay below the cowl lip.
            sheet('Belly',self.panel(j,a,1.543,-pi/2,-.13),'coat',nu=15,nv=22)
            sheet('Roof',self.panel(j,a,self.end,.463,pi/2),'coat',nu=25,nv=21)
            if j==-1:
                self.access(j,a,self.end,-.13,.463,'drive_R')
                self.fillet(j,a,self.end,1.6,self.end,'drive_R','engine')
            else:sheet('Tank',self.panel(j,a,self.end,-.13,.463),'coat',nu=24,nv=13)
            return
        a=self.aft
        b=3.161 if self.jet else 2.762
        l,h=-.578,.332 if self.jet else .266
        if self.jet and j<0:
            self.access(j,2.352,b,l,h,'hold_R','fuselage','cargo_aft')
            self.fillet(j,2.352,b,2.35,b,'hold_R')
            self.fillet(j,a,2.352,2,2.352)
            sheet('Pillar',self.panel(j,a,2.352,l,h),'coat',nu=12,nv=17)
            for s in (2.376,3.129):
                pad('Locker wall',P(s,-.201,1.02),F,Y,U,.014,.356,.344,'linen','fuselage')
            pad('Locker floor',P(2.744,-.216,.779),F,Y,U,.383,.32,.013,'seal','fuselage')
            pad('Luggage',P(2.721,-.322,.875),F,Y,U,.277,.172,.103,'hazel','fuselage')
            for q in (2.534,2.903):
                pad('Strap',P(q,-.322,.875),F,Y,U,.014,.176,.106,'kevlar','fuselage')
        else:
            sheet('Tank',self.panel(j,a,b,l,h),'coat',nu=22,nv=22)
            self.fillet(j,a,b,2,b)
        stop=3.911 if self.jet else 3.681
        k='cowl_'+side
        pane=self.access(j,b,stop,l,h,k)
        if j==1 and self.jet:
            glazedstep=quad(pane,.14,.678,.633,.859)
            sheet('Recessed step',lambda u,v:glazedstep(u,v,.004),'ink','engine',k,14,6)
            rail('Lip',edge(glazedstep,0,0,1,0,15,.01),.008,'steel','engine',k)
        self.fillet(j,b,stop,b,stop,k,'engine')
        self.fillet(j,stop,self.end,stop,self.end)
        if not self.jet and j<0:
            self.access(j,2.452,3.482,.369,.861,'drive_R')
            sheet('Longeron',self.panel(j,2.452,3.482,h,.369),'coat',nu=16,nv=4)
            sheet('Cheek',self.panel(j,a,2.452,h,.861),'coat',nu=11,nv=13)
            sheet('Rear deck',self.panel(j,3.482,self.end,h,.861),'coat',nu=14,nv=13)
            sheet('Roof',self.panel(j,a,self.end,.861,pi/2),'coat',nu=32,nv=16)
        else:sheet('Roof',self.panel(j,a,self.end,h,pi/2),'sunset' if self.jet else 'coat',nu=40,nv=31)
        sheet('Belly',self.panel(j,a,self.end,-pi/2,l),'coat',nu=36,nv=21)
        sheet('Rear deck',self.panel(j,stop,self.end,l,h),'coat',nu=15,nv=23)
        if not self.jet:
            for t in span(.127,.62,5):
                rail('Louvre',[self.skin(j,s,t,.007) for s in span(3.709,self.end,12)],.021,'kevlar','engine')
        # Short angled aft end, interrupted by the cooling fan or exhaust.
        def annulus(t,u):
            q=self.skin(j,self.end,t)
            if self.jet:
                a=P(self.end-.09+.036*sin(t),j*.244*cos(t),1.247+.119*sin(t))
            else:a=P(self.end-.116+.069*sin(t),j*.215*cos(t),1.042+.22*sin(t))
            return a.lerp(q,u)
        sheet('Exit rim',lambda u,v:annulus((v-.5)*pi,u),'coat',nu=13,nv=42)
    def model(self,stage,pod):
        setup(stage,self.D)
        d.M['coat']=c.material('coat',self.col,.25)
        if self.jet:
            d.M['sunset']=c.material('sunset',(.989,.185,.008),.236)
            d.M['glacier']=c.material('glacier',(.655,.731,.834),.42)
        d.M['cream']=c.material('cream',(.957,.797,.548),.18)
        for j,side in SIDES:
            self.front(j)
            self.passengers(j,side)
            self.stern(j,side)
            from build_an124 import stencil
            lab,kind={'r22':('R22','Beta II'),'r44':('R44','Raven II'),'r44cadet':('R44','CADET'),'r66':('R66','N X G')}[self.id]
            for label,t,w in ((lab,.267 if self.beta else .48,.183 if self.beta else .225),
                               (kind,.163 if self.beta else .369,.167 if self.beta else .207)):
                if j<0 and not self.jet:continue
                s=1.838 if self.beta else 2.493
                stencil(label,lambda u,v:self.skin(j,s+j*(u-.5)*w,t+v*(.094 if label==lab else .057),.004),
                        'sea' if self.cadet or self.beta else 'cream')
            self.skids(j)
        self.cabin()
        P=self.P
        if self.jet:
            for lab,z,w,ht in [('R66',.946,.317,.081),('N X G',.904,.206,.024)]:
                def mark(u,v):
                    # Project onto the sloped lower region of the exhaust panel.
                    y=(.5-u)*w
                    r=(z+v*ht-.687)/.442
                    a=math.asin(min(.979,abs(y)/.316))
                    for _ in range(6):
                        t=a-pi/2
                        q=self.skin(1,self.end,t)
                        t0=P(self.end-.09+.036*sin(t),.244*cos(t),1.247+.119*sin(t))
                        r=(z+v*ht-q.z)/(t0.z-q.z)
                        a+=2.56*(abs(y)-q.lerp(t0,r).y)
                    return Vector((q.lerp(t0,r).x-.005,y,z+v*ht))
                stencil(lab,mark,'glacier')
        a=dict(fuselage=P(1.668 if self.beta else 2.321,self.half,1.376),
               windshield=P(.32,.281,1.19),cockpit=P(1.027,self.half,1.154),
               gear=P(self.track[2],self.track[4]-.068,.121))
        if not pod:
            from robinson_drive import fit
            fit(self,a)
        return a

def quad2d(fn,l,h):
    return lambda u,v:fn(l+(h-l)*u,v)
